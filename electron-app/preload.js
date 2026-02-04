const { contextBridge, ipcRenderer } = require('electron');

// Expose protected methods that allow the renderer process to use
// the ipcRenderer without exposing the entire object
contextBridge.exposeInMainWorld('electronAPI', {
  // Service management
  getServiceStatus: () => ipcRenderer.invoke('get-service-status'),
  restartService: (serviceName) => ipcRenderer.invoke('restart-service', serviceName),
  
  // File operations
  openBenchDirectory: () => ipcRenderer.invoke('open-bench-directory'),
  createBackup: () => ipcRenderer.invoke('create-backup'),
  
  // Event listeners
  onServiceStatus: (callback) => {
    ipcRenderer.on('service-status', (event, data) => callback(data));
  },
  onServiceError: (callback) => {
    ipcRenderer.on('service-error', (event, data) => callback(data));
  },
  onAppQuitting: (callback) => {
    ipcRenderer.on('app-quitting', () => callback());
  }
});
