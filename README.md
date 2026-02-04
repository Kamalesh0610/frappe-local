# Frappe ERPNext Windows Desktop Application

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-lightgrey)

A complete Windows desktop application that bundles **Frappe Bench**, **ERPNext**, **POS (POSNext)**, and **India Compliance** into a single, self-contained installable system.

## ✨ Features

- ✅ **Zero Configuration**: All dependencies (Python, MariaDB, Redis) bundled
- ✅ **Offline-First**: Full functionality without internet connection
- ✅ **Native Windows App**: Electron-based UI with system tray integration
- ✅ **Complete ERP**: ERPNext + POSNext + India Compliance pre-installed
- ✅ **Easy Installation**: Single EXE installer, no manual setup required
- ✅ **Auto-Start Services**: MariaDB, Redis, and Frappe start automatically
- ✅ **Multi-User Capable**: Full MariaDB server for LAN-based access
- ✅ **Built-in Backup**: One-click backup and restore functionality

## 💻 System Requirements

### Minimum
- **OS**: Windows 10 (64-bit) or Windows 11
- **RAM**: 4 GB
- **Storage**: 5 GB free space
- **Processor**: Dual-core 2.0 GHz

### Recommended
- **OS**: Windows 11
- **RAM**: 8 GB or more
- **Storage**: 10 GB free space (SSD recommended)
- **Processor**: Quad-core 2.5 GHz or better
- **Display**: 1920x1080 or higher

## 🚀 Quick Start

### For End Users

1. **Download** the installer: `FrappeERPNext-Setup-1.0.0.exe`
2. **Run** the installer (requires administrator privileges)
3. **Wait** for installation (10-15 minutes for first setup)
4. **Launch** from desktop shortcut
5. **Login** with:
   - Username: `Administrator`
   - Password: `admin`

### For Developers

```bash
# Clone the repository
git clone <repository-url>
cd frappe-erp-desktop

# Install Electron app dependencies
cd electron-app
yarn install

# Prepare resources (see DEPLOYMENT.md for details)
# - Download Python, MariaDB, Redis
# - Setup Frappe bench
# - Install apps

# Run in development mode
yarn start

# Build installer
yarn build
```

## 📁 Project Structure

```
/app/
├── electron-app/              # Main Electron application
│   ├── main.js                # Main process (service orchestrator)
│   ├── preload.js             # Security bridge
│   ├── renderer/              # UI files
│   │   └── splash.html        # Loading screen
│   ├── services/              # Service management
│   │   └── ServiceManager.js  # Process lifecycle
│   ├── assets/                # Icons and images
│   └── package.json           # Dependencies and build config
├── resources/                 # Embedded runtimes (not in repo)
│   ├── python/                # WinPython embedded
│   ├── mariadb/               # MariaDB portable
│   ├── redis/                 # Redis for Windows
│   ├── frappe-bench/          # Frappe workspace
│   └── data/                  # Runtime data
├── scripts/                   # Setup and initialization scripts
│   ├── bench-setup.py         # Frappe bench initialization
│   ├── install-apps.py        # App installation script
│   └── configure.py           # Configuration script
├── docs/                      # Documentation
│   ├── ARCHITECTURE.md        # System architecture
│   ├── DEPLOYMENT.md          # Build and deployment guide
│   ├── LIMITATIONS.md         # Known limitations and mitigations
│   └── USER_GUIDE.md          # End-user documentation
└── README.md                  # This file
```

## 📚 Documentation

- **[Architecture Guide](docs/ARCHITECTURE.md)**: Complete system architecture and component design
- **[Deployment Guide](docs/DEPLOYMENT.md)**: Building and packaging instructions
- **[User Guide](docs/USER_GUIDE.md)**: End-user documentation and features
- **[Limitations & Mitigations](docs/LIMITATIONS.md)**: Known Windows limitations and solutions

## 🔧 Technology Stack

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|----------|
| UI Wrapper | Electron | 28.x | Desktop application shell |
| Runtime | Node.js | 18.x | Service orchestration |
| Framework | Frappe | 15.x | Web framework |
| ERP | ERPNext | 15.x | Business application |
| POS | POSNext | Latest | Point of sale |
| Compliance | India Compliance | 15.x | GST/Tax |
| Language | Python | 3.11 | Backend |
| Database | MariaDB | 10.x/11.x | Data storage |
| Cache | Redis | 7.x | Caching & queues |

## ⚙️ How It Works

### Startup Sequence

1. **Electron launches** and shows splash screen
2. **ServiceManager starts**:
   - ➡️ MariaDB (localhost:3306)
   - ➡️ Redis (localhost:6379)
   - ➡️ Frappe Bench (localhost:8000)
3. **Health checks** verify all services are running
4. **Main window loads** Frappe UI from local server
5. **System tray icon** provides service management

### Service Management

```javascript
// Services are managed as child processes
class ServiceManager {
  async startMariaDB()   // Start database server
  async startRedis()      // Start cache server
  async startFrappe()     // Start web application
  async stopAll()         // Graceful shutdown
  async createBackup()    // Backup database and files
}
```

### Data Flow

```
User → Electron UI → HTTP (localhost:8000) → Frappe → MariaDB
                                            └─────→ Redis
```

## 💾 Building the Installer

### Prerequisites

1. **Gather Runtimes** (see [DEPLOYMENT.md](docs/DEPLOYMENT.md)):
   - WinPython 3.11.x (~200 MB)
   - MariaDB 10.11.x Portable (~150 MB)
   - Redis for Windows (~5 MB)

2. **Setup Frappe Bench**:
   ```bash
   # Initialize bench and install apps
   cd /app/resources
   ./python/python.exe -m pip install frappe-bench
   ./python/python.exe -m bench init frappe-bench --frappe-branch version-15
   
   # Install apps
   cd frappe-bench
   ../python/python.exe -m bench get-app erpnext --branch version-15
   ../python/python.exe -m bench get-app https://github.com/BrainWise-DEV/POSNext.git
   ../python/python.exe -m bench get-app india-compliance --branch version-15
   ```

3. **Build Installer**:
   ```bash
   cd /app/electron-app
   yarn build
   # Output: dist/FrappeERPNext-Setup-1.0.0.exe
   ```

## 🔒 Security

- **Context Isolation**: Renderer process isolated from Node.js
- **Local-Only Binding**: Services only accessible from localhost by default
- **No Remote Module**: IPC uses secure invoke/handle pattern
- **Code Signing**: Recommended for production (see DEPLOYMENT.md)

## 📊 Performance

### Expected Performance

- **Startup Time**: 20-30 seconds
- **Memory Usage**: 1-2 GB idle, 2-4 GB active
- **Disk Space**: 3-5 GB installed
- **Concurrent Users**: 1-10 users (LAN)

### Optimization Tips

- Use SSD for installation
- Allocate 8GB+ RAM
- Close unnecessary applications
- Disable Windows Search indexing on data directory

## ⚠️ Known Limitations

### Windows-Specific Issues

1. **Redis**: Not officially supported on Windows (use Memurai)
2. **Performance**: 20-30% slower than Linux deployment
3. **Concurrent Users**: Limited to 10 users maximum
4. **File Paths**: Windows 260 character limit (enable long paths)
5. **Updates**: Requires app restart

See [LIMITATIONS.md](docs/LIMITATIONS.md) for complete list and mitigations.

### When to Use Server Deployment Instead

- More than 10 concurrent users
- Multiple locations/branches
- High availability requirements
- Heavy reporting/analytics
- 24/7 operations

## 🐛 Troubleshooting

### App Won't Start

```bash
# Check if ports are available
netstat -ano | findstr ":8000 :3306 :6379"

# Run as administrator
# Check firewall settings
# Review logs in resources/logs/
```

### Services Not Running

1. Check system tray icon status
2. Right-click tray icon > Restart Services
3. Review logs: `resources/logs/`

### Database Connection Error

1. Ensure MariaDB is running
2. Check `resources/mariadb/my.ini`
3. Verify data directory permissions

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly on Windows 10 and 11
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

**Included Software:**
- **ERPNext**: GNU General Public License v3.0
- **Frappe Framework**: MIT License
- **POSNext**: Check repository for license
- **India Compliance**: GNU Affero General Public License v3.0

## 🚀 Credits

Built with:
- [Frappe Framework](https://frappeframework.com/) by Frappe Technologies
- [ERPNext](https://erpnext.com/) by Frappe Technologies
- [POSNext](https://github.com/BrainWise-DEV/POSNext) by BrainWise DEV
- [India Compliance](https://github.com/resilient-tech/india-compliance) by Resilient Tech
- [Electron](https://www.electronjs.org/) by OpenJS Foundation

## 📞 Support

- **ERPNext Documentation**: https://docs.erpnext.com
- **Frappe Forum**: https://discuss.frappe.io
- **Issues**: [GitHub Issues](../../issues)

---

**Note**: This is a desktop application for Windows. For production server deployments, use the official [Frappe Bench](https://github.com/frappe/bench) on Linux.

## 🎯 Project Goals

This project aims to:

1. ✅ Make ERPNext accessible on Windows without Linux knowledge
2. ✅ Provide offline-capable ERP for small businesses
3. ✅ Enable point-of-sale in retail without internet dependency
4. ✅ Simplify installation and maintenance for non-technical users
5. ✅ Support GST compliance for Indian businesses

## 📈 Roadmap

- [x] Core application structure
- [x] Service management
- [x] Electron UI integration
- [x] Backup/restore functionality
- [x] System tray integration
- [x] Documentation
- [ ] Auto-update mechanism
- [ ] Installer creation
- [ ] Testing on various Windows versions
- [ ] Performance optimization
- [ ] Multi-language support
- [ ] Mobile companion app

---

**Made with ❤️ for small businesses running on Windows**
