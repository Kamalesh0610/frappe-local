# Quick Start Guide - Frappe ERPNext Desktop

Get up and running in under 15 minutes!

## 🚀 For End Users

### Step 1: Download
Download the installer: `FrappeERPNext-Setup-1.0.0.exe` (when available)

### Step 2: Install
```
1. Run the installer as Administrator
2. Choose installation directory (default: C:\Program Files\Frappe ERPNext Desktop)
3. Wait 10-15 minutes for installation
4. Click Finish
```

### Step 3: Launch
```
1. Double-click desktop shortcut: "Frappe ERPNext"
2. Wait 20-30 seconds for services to start
3. Login with:
   - Username: Administrator
   - Password: admin
```

### Step 4: Start Using
```
✅ Create your company
✅ Setup chart of accounts
✅ Add products/services
✅ Start billing!
```

---

## 💻 For Developers

### Prerequisites
- Windows 10/11 (64-bit)
- Node.js 18.x or higher
- Git
- 10GB free disk space

### Step 1: Clone & Setup (5 minutes)

```bash
# Clone the repository
git clone <your-repo-url>
cd frappe-erp-desktop

# Run quick setup
python scripts/setup.py
```

This will:
- ✅ Check Node.js and Yarn
- ✅ Install Electron dependencies
- ✅ Create resources directory structure
- ✅ Generate setup instructions

### Step 2: Download Runtimes (Manual - 30 minutes)

You need to download these separately (not in Git due to size):

#### A. Python (WinPython)
```
Download: https://winpython.github.io/
Version: 3.11.x (200 MB)
Extract to: /app/resources/python/
Verify: resources/python/python.exe exists
```

#### B. MariaDB Portable
```
Download: https://mariadb.org/download/
Version: 10.11.x Windows ZIP (150 MB)
Extract to: /app/resources/mariadb/
Verify: resources/mariadb/bin/mysqld.exe exists
```

#### C. Redis for Windows
```
Download: https://github.com/microsoftarchive/redis/releases
OR (Better): https://www.memurai.com/ (Redis-compatible)
Extract to: /app/resources/redis/
Verify: resources/redis/redis-server.exe exists
```

### Step 3: Initialize Frappe Bench (20 minutes)

```bash
cd resources

# Install Frappe Bench
./python/python.exe -m pip install frappe-bench

# Initialize bench
./python/python.exe -m bench init frappe-bench --frappe-branch version-15 --python ./python/python.exe

cd frappe-bench

# Get ERPNext
../python/python.exe -m bench get-app erpnext --branch version-15

# Get POSNext
../python/python.exe -m bench get-app https://github.com/BrainWise-DEV/POSNext.git

# Get India Compliance
../python/python.exe -m bench get-app india-compliance --branch version-15
```

### Step 4: Create Site (10 minutes)

```bash
# Still in resources/frappe-bench directory

# Create site
../python/python.exe -m bench new-site erp.local --admin-password admin --db-host localhost

# Install apps
../python/python.exe -m bench --site erp.local install-app erpnext
../python/python.exe -m bench --site erp.local install-app posnext
../python/python.exe -m bench --site erp.local install-app india_compliance

# Build assets
../python/python.exe -m bench build --production
```

### Step 5: Run Development Version (Instant!)

```bash
cd /app/electron-app
yarn start
```

The app will:
1. Start Electron window
2. Launch MariaDB (port 3306)
3. Launch Redis (port 6379)
4. Launch Frappe (port 8000)
5. Load UI in Electron

Login: Administrator / admin

### Step 6: Build Installer (When Ready)

```bash
cd /app/electron-app

# Build for Windows
yarn build

# Output: dist/FrappeERPNext-Setup-1.0.0.exe
```

---

## 📁 Project Structure (Quick Reference)

```
frappe-erp-desktop/
├── electron-app/          ← Main application code
│   ├── main.js            ← Entry point
│   ├── services/          ← Service management
│   └── renderer/          ← UI files
│
├── scripts/               ← Setup automation
│   ├── setup.py           ← Quick setup script
│   ├── bench-setup.py     ← Bench initialization
│   └── configure.py       ← Configuration
│
├── resources/             ← Embedded runtimes (you populate this)
│   ├── python/            ← WinPython here
│   ├── mariadb/           ← MariaDB here
│   ├── redis/             ← Redis here
│   ├── frappe-bench/      ← Created by scripts
│   └── data/              ← Runtime data
│
└── docs/                  ← Documentation
    ├── ARCHITECTURE.md    ← System design
    ├── DEPLOYMENT.md      ← Build guide
    ├── USER_GUIDE.md      ← User manual
    └── LIMITATIONS.md     ← Known issues
```

---

## 🐛 Common Issues & Quick Fixes

### Issue: "Node.js not found"
```bash
# Install Node.js from https://nodejs.org/
# Recommended: v18.x LTS
```

### Issue: "Yarn not found"
```bash
npm install -g yarn
```

### Issue: "Python not found in resources"
```bash
# Make sure you downloaded and extracted WinPython to:
# /app/resources/python/python.exe
```

### Issue: "Port 8000 already in use"
```bash
# Find and kill the process
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F
```

### Issue: "MariaDB won't start"
```bash
# Check if port 3306 is free
netstat -ano | findstr :3306

# Make sure mysqld.exe exists
dir resources\mariadb\bin\mysqld.exe
```

### Issue: "Services not starting"
```bash
# Check logs
type resources\logs\*.log

# Restart services via tray menu
# Right-click tray icon → Restart Services
```

---

## 🎯 Development Workflow

### Daily Development

```bash
# 1. Start the app
cd electron-app
yarn start

# 2. Make changes to code
# Edit main.js, ServiceManager.js, etc.

# 3. Restart (Ctrl+C and yarn start again)
# Or use nodemon for auto-restart
```

### Testing Changes

```bash
# 1. Stop the app
# 2. Clear data (if needed)
rd /s resources\data\mariadb
rd /s resources\data\redis

# 3. Restart app
yarn start
```

### Building for Distribution

```bash
# 1. Ensure all resources are in place
dir resources\python\python.exe
dir resources\mariadb\bin\mysqld.exe
dir resources\redis\redis-server.exe
dir resources\frappe-bench

# 2. Build
cd electron-app
yarn build

# 3. Test installer on clean VM
# Install dist/FrappeERPNext-Setup-1.0.0.exe
```

---

## 📚 Next Steps

### After Quick Start

1. **Read Documentation**
   - [ARCHITECTURE.md](docs/ARCHITECTURE.md) - Understand how it works
   - [DEPLOYMENT.md](docs/DEPLOYMENT.md) - Build and packaging
   - [USER_GUIDE.md](docs/USER_GUIDE.md) - Features and usage

2. **Customize**
   - Change app name in package.json
   - Add your own logo/icons
   - Modify splash screen
   - Adjust port numbers

3. **Extend**
   - Add more Frappe apps
   - Create custom DocTypes
   - Add new features
   - Improve performance

4. **Contribute**
   - See [CONTRIBUTING.md](CONTRIBUTING.md)
   - Submit issues and PRs
   - Help with documentation
   - Share your experience

---

## 🆘 Getting Help

### Documentation
- Read the comprehensive guides in `docs/`
- Check [LIMITATIONS.md](docs/LIMITATIONS.md) for known issues

### Community
- Frappe Forum: https://discuss.frappe.io
- ERPNext Docs: https://docs.erpnext.com
- GitHub Issues: Submit bugs and questions

### Logs
```bash
# Check application logs
type resources\logs\electron.log
type resources\logs\bench.log
type resources\logs\mariadb.log
type resources\logs\redis.log
```

---

## ✅ Success Checklist

Before considering setup complete:

- [ ] Node.js and Yarn installed
- [ ] Repository cloned
- [ ] Dependencies installed (yarn install)
- [ ] Resources directory created
- [ ] Python downloaded and extracted
- [ ] MariaDB downloaded and extracted
- [ ] Redis downloaded and extracted
- [ ] Frappe bench initialized
- [ ] ERPNext installed
- [ ] POSNext installed
- [ ] India Compliance installed
- [ ] Default site created
- [ ] App starts successfully
- [ ] Can login to Frappe UI
- [ ] All services show "running" status

---

## 💡 Pro Tips

### Development
- Use Git Bash for Unix-like commands on Windows
- Keep a clean VM for testing installers
- Use SSD for better MariaDB performance
- Allocate 8GB RAM for smooth operation

### Performance
- Close unnecessary applications
- Disable Windows Search indexing on data directory
- Use `bench build --production` for faster UI
- Increase MariaDB buffer pool if you have RAM

### Debugging
- Check browser console (F12 in Electron)
- Monitor Task Manager for resource usage
- Use `bench --verbose` for detailed logs
- Enable developer tools in Electron

---

## 🎉 You're Ready!

Follow these steps, and you'll have a working Frappe ERPNext Desktop app running locally. 

**Time Estimate:**
- Quick Setup: 5 minutes
- Download Runtimes: 30 minutes
- Initialize Bench: 30 minutes
- **Total: ~1 hour**

**Next:** Build the installer and share with your team!

---

**Need help?** Check the docs or create an issue!
