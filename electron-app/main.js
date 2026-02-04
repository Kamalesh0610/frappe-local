const { app, BrowserWindow, Tray, Menu, ipcMain, dialog } = require('electron');
const path = require('path');
const ServiceManager = require('./services/ServiceManager');
const Store = require('electron-store');

const store = new Store();
let mainWindow;
let tray;
let serviceManager;
let isQuitting = false;

const FRAPPE_PORT = 8000;
const FRAPPE_URL = `http://localhost:${FRAPPE_PORT}`;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1024,
    minHeight: 768,
    icon: path.join(__dirname, 'assets', 'icon.png'),
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
      webSecurity: true
    },
    show: false,
    backgroundColor: '#1a1a2e'
  });

  // Load splash screen first
  mainWindow.loadFile('renderer/splash.html');

  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
  });

  // Minimize to tray instead of closing
  mainWindow.on('close', (event) => {
    if (!isQuitting) {
      event.preventDefault();
      mainWindow.hide();
      return false;
    }
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

function createTray() {
  const iconPath = path.join(__dirname, 'assets', 'tray-icon.png');
  tray = new Tray(iconPath);
  
  const contextMenu = Menu.buildFromTemplate([
    {
      label: 'Show App',
      click: () => {
        if (mainWindow) {
          mainWindow.show();
        }
      }
    },
    {
      label: 'Services Status',
      submenu: [
        { label: 'MariaDB: Starting...', enabled: false, id: 'mariadb-status' },
        { label: 'Redis: Starting...', enabled: false, id: 'redis-status' },
        { label: 'Frappe: Starting...', enabled: false, id: 'frappe-status' }
      ]
    },
    { type: 'separator' },
    {
      label: 'Restart Services',
      click: async () => {
        await serviceManager.restartAll();
      }
    },
    { type: 'separator' },
    {
      label: 'Quit',
      click: () => {
        isQuitting = true;
        app.quit();
      }
    }
  ]);

  tray.setToolTip('Frappe ERPNext Desktop');
  tray.setContextMenu(contextMenu);

  tray.on('double-click', () => {
    if (mainWindow) {
      mainWindow.show();
    }
  });
}

function updateTrayStatus(service, status) {
  if (!tray) return;
  
  const contextMenu = tray.getContextMenu();
  const statusItem = contextMenu.getMenuItemById(`${service}-status`);
  
  if (statusItem) {
    const statusText = status ? '✓ Running' : '✗ Stopped';
    statusItem.label = `${service}: ${statusText}`;
    tray.setContextMenu(contextMenu);
  }
}

async function initializeServices() {
  try {
    // Determine resource path based on environment
    const isDev = !app.isPackaged;
    const resourcePath = isDev 
      ? path.join(__dirname, '..', 'resources')
      : path.join(process.resourcesPath, 'resources');

    serviceManager = new ServiceManager(resourcePath);

    // Send status updates to renderer
    serviceManager.on('status', (data) => {
      if (mainWindow) {
        mainWindow.webContents.send('service-status', data);
      }
      updateTrayStatus(data.service, data.status === 'running');
    });

    serviceManager.on('error', (data) => {
      if (mainWindow) {
        mainWindow.webContents.send('service-error', data);
      }
      dialog.showErrorBox('Service Error', data.message);
    });

    // Start all services
    await serviceManager.startAll();

    // Wait for Frappe to be ready
    await waitForFrappe();

    // Load Frappe UI
    if (mainWindow) {
      mainWindow.loadURL(FRAPPE_URL);
    }

  } catch (error) {
    console.error('Failed to initialize services:', error);
    dialog.showErrorBox('Initialization Error', `Failed to start services: ${error.message}`);
  }
}

async function waitForFrappe(maxAttempts = 60) {
  const fetch = require('node-fetch');
  
  for (let i = 0; i < maxAttempts; i++) {
    try {
      const response = await fetch(FRAPPE_URL, { timeout: 2000 });
      if (response.ok) {
        return true;
      }
    } catch (error) {
      // Service not ready yet
    }
    
    await new Promise(resolve => setTimeout(resolve, 2000));
  }
  
  throw new Error('Frappe server failed to start within timeout period');
}

// IPC Handlers
ipcMain.handle('get-service-status', async () => {
  if (!serviceManager) return { mariadb: false, redis: false, frappe: false };
  return serviceManager.getStatus();
});

ipcMain.handle('restart-service', async (event, serviceName) => {
  if (!serviceManager) return false;
  return serviceManager.restart(serviceName);
});

ipcMain.handle('open-bench-directory', () => {
  const { shell } = require('electron');
  const benchPath = serviceManager?.getBenchPath() || '';
  if (benchPath) {
    shell.openPath(benchPath);
  }
});

ipcMain.handle('create-backup', async () => {
  if (!serviceManager) return { success: false, error: 'Service manager not initialized' };
  return serviceManager.createBackup();
});

// App lifecycle
app.whenReady().then(async () => {
  createWindow();
  createTray();
  
  // Initialize services after window is created
  await initializeServices();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  // Keep running in background on Windows
  // Don't quit the app
});

app.on('before-quit', async (event) => {
  if (!isQuitting) {
    event.preventDefault();
    isQuitting = true;

    try {
      if (mainWindow) {
        mainWindow.webContents.send('app-quitting');
      }

      // Stop all services gracefully
      if (serviceManager) {
        await serviceManager.stopAll();
      }

      // Give services time to stop
      await new Promise(resolve => setTimeout(resolve, 2000));
      
    } catch (error) {
      console.error('Error during shutdown:', error);
    } finally {
      app.quit();
    }
  }
});

// Handle uncaught exceptions
process.on('uncaughtException', (error) => {
  console.error('Uncaught exception:', error);
  dialog.showErrorBox('Application Error', error.message);
});
