# Deployment & Build Guide

## Prerequisites

Before building the installer, you need to gather all the required components:

### 1. Download Portable Runtimes

#### Python (WinPython)
```bash
# Download WinPython 3.11.x from:
https://winpython.github.io/

# Extract to: /app/resources/python/
# Ensure python.exe is at: /app/resources/python/python.exe
```

#### MariaDB Portable
```bash
# Download MariaDB 10.11.x (Windows ZIP) from:
https://mariadb.org/download/

# Extract to: /app/resources/mariadb/
# Ensure mysqld.exe is at: /app/resources/mariadb/bin/mysqld.exe
```

#### Redis for Windows
```bash
# Option 1: Microsoft's fork
https://github.com/microsoftarchive/redis/releases

# Option 2: Memurai (Redis-compatible, better for production)
https://www.memurai.com/get-memurai

# Extract to: /app/resources/redis/
# Ensure redis-server.exe is at: /app/resources/redis/redis-server.exe
```

### 2. Prepare Frappe Bench

```bash
cd /app/resources

# Initialize bench with embedded Python
./python/python.exe -m pip install frappe-bench
./python/python.exe -m bench init frappe-bench \
  --frappe-branch version-15 \
  --python ./python/python.exe

cd frappe-bench

# Get apps
../python/python.exe -m bench get-app erpnext --branch version-15
../python/python.exe -m bench get-app https://github.com/BrainWise-DEV/POSNext.git
../python/python.exe -m bench get-app india-compliance --branch version-15

# Create site
../python/python.exe -m bench new-site erp.local \
  --admin-password admin \
  --db-host localhost \
  --mariadb-root-password ""

# Install apps
../python/python.exe -m bench --site erp.local install-app erpnext
../python/python.exe -m bench --site erp.local install-app posnext
../python/python.exe -m bench --site erp.local install-app india_compliance

# Build production assets
../python/python.exe -m bench build --production
```

### 3. Resource Directory Structure

Your `/app/resources/` should look like:

```
resources/
├── python/
│   ├── python.exe
│   ├── pythonw.exe
│   ├── Lib/
│   ├── Scripts/
│   └── ...
├── mariadb/
│   ├── bin/
│   │   ├── mysqld.exe
│   │   └── mysql.exe
│   ├── lib/
│   ├── share/
│   └── my.ini
├── redis/
│   ├── redis-server.exe
│   ├── redis-cli.exe
│   └── redis.conf
├── frappe-bench/
│   ├── apps/
│   │   ├── frappe/
│   │   ├── erpnext/
│   │   ├── posnext/
│   │   └── india_compliance/
│   ├── sites/
│   │   ├── erp.local/
│   │   └── common_site_config.json
│   ├── env/
│   ├── config/
│   └── logs/
└── data/  (created at runtime)
    ├── mariadb/
    ├── redis/
    └── backups/
```

## Building with Electron Builder

### 1. Install Dependencies

```bash
cd /app/electron-app
yarn install
```

### 2. Create Assets

Create app icons:

```bash
mkdir assets

# Create icon files (or use existing ones)
# assets/icon.ico    (256x256, Windows icon)
# assets/icon.png    (512x512, PNG for tray)
# assets/tray-icon.png (32x32, for system tray)
```

### 3. Build Installer

```bash
# Build for Windows x64
yarn build

# Output will be in: /app/electron-app/dist/
# - FrappeERPNext-Setup-1.0.0.exe  (NSIS installer)
# - FrappeERPNext-1.0.0-win.exe    (Portable version)
```

### 4. Build Configuration (electron-builder)

The `package.json` already contains the build configuration:

```json
{
  "build": {
    "appId": "com.frappe.erpnext.desktop",
    "productName": "Frappe ERPNext Desktop",
    "win": {
      "target": ["nsis", "portable"],
      "icon": "assets/icon.ico"
    },
    "nsis": {
      "oneClick": false,
      "allowToChangeInstallationDirectory": true,
      "createDesktopShortcut": true,
      "createStartMenuShortcut": true
    },
    "extraResources": [
      {
        "from": "../resources/",
        "to": "resources",
        "filter": ["**/*"]
      }
    ]
  }
}
```

## Alternative: NSIS Script

For more control, use a custom NSIS script:

### installer.nsi

```nsis
!include "MUI2.nsh"

Name "Frappe ERPNext Desktop"
OutFile "FrappeERPNext-Setup.exe"
InstallDir "$PROGRAMFILES64\Frappe ERPNext Desktop"
RequestExecutionLevel admin

; Modern UI Configuration
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "LICENSE.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "English"

; Installation Section
Section "Install"
  SetOutPath "$INSTDIR"
  
  ; Extract all files
  File /r "electron-app\*.*"
  File /r "resources\*.*"
  File /r "scripts\*.*"
  
  ; Run configuration script
  ExecWait '"$INSTDIR\resources\python\python.exe" "$INSTDIR\scripts\configure.py" "$INSTDIR\resources"'
  
  ; Create shortcuts
  CreateDirectory "$SMPROGRAMS\Frappe ERPNext"
  CreateShortcut "$SMPROGRAMS\Frappe ERPNext\Frappe ERPNext.lnk" "$INSTDIR\electron-app\FrappeERPNext.exe"
  CreateShortcut "$DESKTOP\Frappe ERPNext.lnk" "$INSTDIR\electron-app\FrappeERPNext.exe"
  
  ; Write uninstaller
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  
  ; Registry keys for Add/Remove Programs
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FrappeERPNext" "DisplayName" "Frappe ERPNext Desktop"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FrappeERPNext" "UninstallString" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FrappeERPNext" "DisplayIcon" "$INSTDIR\electron-app\icon.ico"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FrappeERPNext" "Publisher" "Frappe Technologies"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FrappeERPNext" "DisplayVersion" "1.0.0"
SectionEnd

; Uninstallation Section
Section "Uninstall"
  ; Stop services if running
  DetailPrint "Stopping services..."
  
  ; Remove files
  RMDir /r "$INSTDIR\electron-app"
  RMDir /r "$INSTDIR\scripts"
  
  ; Optionally keep data
  MessageBox MB_YESNO "Do you want to keep your data (database, backups)?" IDYES keepdata
  RMDir /r "$INSTDIR\resources"
  Goto afterdata
  
  keepdata:
  DetailPrint "Keeping data files..."
  
  afterdata:
  
  ; Remove shortcuts
  Delete "$DESKTOP\Frappe ERPNext.lnk"
  RMDir /r "$SMPROGRAMS\Frappe ERPNext"
  
  ; Remove registry keys
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FrappeERPNext"
  
  ; Remove uninstaller
  Delete "$INSTDIR\Uninstall.exe"
  
  ; Remove install directory if empty
  RMDir "$INSTDIR"
SectionEnd
```

Compile with:
```bash
makensis installer.nsi
```

## Testing the Installer

### 1. Test in Clean VM

Always test in a clean Windows environment:

```
- Windows 10/11 VM
- No Python, MariaDB, or Redis installed
- Fresh user account
- Limited privileges (test both admin and user)
```

### 2. Installation Test Checklist

- [ ] Installer runs without errors
- [ ] All files extracted correctly
- [ ] Services start automatically
- [ ] Desktop shortcut created
- [ ] Start Menu entry created
- [ ] App launches and loads Frappe UI
- [ ] Can login with default credentials
- [ ] ERPNext, POS, India Compliance available
- [ ] Tray icon appears and works
- [ ] Can create backup
- [ ] Uninstaller works correctly

### 3. Performance Test

- Launch time: < 30 seconds
- First load: < 60 seconds
- Responsive UI: < 200ms clicks
- Memory usage: < 1GB idle, < 2GB active

### 4. Compatibility Test

- [ ] Windows 10 (1909+)
- [ ] Windows 10 (21H2)
- [ ] Windows 11 (21H2)
- [ ] Windows 11 (22H2)

## Distribution

### 1. Hosting the Installer

**Options:**
- GitHub Releases (recommended for open source)
- Company website download page
- CDN for faster downloads

**Example: GitHub Release**
```bash
# Tag release
git tag -a v1.0.0 -m "Initial release"
git push origin v1.0.0

# Create release on GitHub
# Upload FrappeERPNext-Setup-1.0.0.exe
```

### 2. Auto-Update Setup

For auto-update support, use electron-updater:

```bash
yarn add electron-updater
```

In `main.js`:
```javascript
const { autoUpdater } = require('electron-updater');

app.on('ready', () => {
  autoUpdater.checkForUpdatesAndNotify();
});

autoUpdater.on('update-available', () => {
  dialog.showMessageBox({
    type: 'info',
    title: 'Update Available',
    message: 'A new version is available. It will be downloaded in the background.'
  });
});

autoUpdater.on('update-downloaded', () => {
  dialog.showMessageBox({
    type: 'info',
    title: 'Update Ready',
    message: 'Update downloaded. App will restart to install.'
  }, () => {
    autoUpdater.quitAndInstall();
  });
});
```

### 3. Update Server

Host a JSON file for update checks:

**latest.json:**
```json
{
  "version": "1.0.1",
  "releaseDate": "2025-01-15",
  "url": "https://example.com/FrappeERPNext-Setup-1.0.1.exe",
  "releaseNotes": "Bug fixes and performance improvements"
}
```

## Optimization

### 1. Reduce Installer Size

**Compress Python:**
```bash
# Use UPX to compress executables
upx --best resources/python/python.exe
upx --best resources/mariadb/bin/*.exe
```

**Remove Unnecessary Files:**
```bash
# Remove Python test files
rm -rf resources/python/Lib/test
rm -rf resources/python/Lib/*/test

# Remove docs
rm -rf resources/python/Doc

# Remove pip cache
rm -rf resources/python/Lib/site-packages/pip/_internal
```

**Use Solid Compression:**
- NSIS: Use LZMA compression (best ratio)
- 7-Zip: Create self-extracting archive

### 2. Optimize First Run

**Pre-configure Database:**
- Initialize MariaDB data directory
- Include pre-created database
- Skip first-time setup wizard

**Pre-build Assets:**
- Run `bench build --production` before packaging
- Include built JS/CSS in installer

## Continuous Integration

### GitHub Actions Workflow

**.github/workflows/build.yml:**
```yaml
name: Build Installer

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: windows-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Setup Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'
    
    - name: Install dependencies
      run: |
        cd electron-app
        yarn install
    
    - name: Build installer
      run: |
        cd electron-app
        yarn build
    
    - name: Create Release
      uses: softprops/action-gh-release@v1
      with:
        files: electron-app/dist/*.exe
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

## Troubleshooting Build Issues

### Issue: Installer too large
**Solution:**
- Use compression
- Remove unnecessary files
- Split into multiple installers (base + data)

### Issue: Services won't start after install
**Solution:**
- Check file permissions
- Ensure paths are correct
- Verify config files copied correctly

### Issue: Antivirus flags installer
**Solution:**
- Code sign the installer
- Submit to antivirus vendors
- Use trusted certificate

### Issue: Build fails on CI
**Solution:**
- Ensure all resources present
- Check available disk space
- Increase timeout limits

## Code Signing (Recommended)

For production distribution:

### Get Code Signing Certificate

1. Purchase from: DigiCert, Sectigo, etc.
2. Install certificate on build machine
3. Configure in electron-builder:

```json
{
  "win": {
    "certificateFile": "path/to/cert.pfx",
    "certificatePassword": "password",
    "signingHashAlgorithms": ["sha256"]
  }
}
```

### Sign with SignTool (Manual)

```bash
signtool sign /f cert.pfx /p password /tr http://timestamp.digicert.com /td sha256 FrappeERPNext-Setup.exe
```

## Post-Installation

### First Launch Configuration

On first launch, the app should:

1. Check if bench is initialized
2. If not, run bench setup automatically
3. Show progress to user
4. Create default site if missing
5. Install apps if not installed

### User Data Migration

For updates:

1. Detect existing installation
2. Backup current data
3. Install new version
4. Migrate data if needed
5. Run database migrations

## Checklist Before Release

- [ ] All dependencies tested
- [ ] Installer tested on clean VMs
- [ ] Code signed
- [ ] Documentation complete
- [ ] License files included
- [ ] Version numbers correct
- [ ] Release notes prepared
- [ ] Support resources ready
- [ ] Backup/restore tested
- [ ] Uninstaller tested
- [ ] Performance acceptable
- [ ] Security reviewed
- [ ] Auto-update working (if enabled)

## Support & Maintenance

### Monitoring User Issues

1. Collect logs from users
2. Analyze common problems
3. Release patches
4. Update documentation

### Release Schedule

- **Major versions** (1.0, 2.0): Yearly
- **Minor versions** (1.1, 1.2): Quarterly
- **Patches** (1.0.1, 1.0.2): As needed

### Deprecation Policy

- Support last 2 major versions
- Security updates for 1 year
- Migration guide for upgrades
