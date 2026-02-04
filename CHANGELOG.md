# Changelog

All notable changes to the Frappe ERPNext Desktop application will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Auto-update mechanism
- Multi-language UI support
- Mobile companion app
- Enhanced backup compression
- Cloud backup sync
- Performance monitoring dashboard

## [1.0.0] - 2025-01-XX

### Added
- Initial release of Frappe ERPNext Desktop Application
- Electron-based Windows desktop wrapper
- Embedded Python, MariaDB, and Redis runtimes
- Automatic service management and orchestration
- System tray integration with service status
- One-click backup functionality
- Pre-installed ERPNext version 15
- Pre-installed POSNext for point-of-sale
- Pre-installed India Compliance for GST
- Offline-first architecture
- Splash screen with service status
- Graceful startup and shutdown sequences
- IPC-based secure communication
- Service health monitoring
- Auto-restart on service failure
- Desktop and Start Menu shortcuts
- Comprehensive documentation
  - Architecture guide
  - Deployment guide
  - User guide
  - Limitations and mitigations
- Python setup scripts for bench initialization
- Configuration scripts for services
- NSIS installer configuration
- Development setup script

### Features
- **Zero Configuration**: All dependencies bundled
- **Self-Contained**: No system-wide installations
- **Multi-User**: Full MariaDB server for LAN access
- **Portable Data**: User data in application directory
- **Minimize to Tray**: Continue running in background
- **Quick Access**: System tray menu for common actions

### Technical
- Electron 28.x
- Node.js 18.x
- Frappe Framework 15.x
- ERPNext 15.x
- Python 3.11
- MariaDB 10.x/11.x
- Redis 7.x

### Documentation
- Complete architecture documentation with diagrams
- Step-by-step deployment guide
- End-user manual with screenshots
- Known limitations with mitigation strategies
- Troubleshooting guide
- Contributing guidelines

### Security
- Context isolation in Electron
- Local-only service binding
- No remote module access
- Secure IPC communication
- Sandboxed renderer process

### Known Issues
- Redis on Windows has limited performance compared to Linux
- MariaDB performance 20-30% slower than Linux
- Maximum 10 concurrent users recommended
- Requires Windows long path support for deep nesting
- App restart required for updates

### Limitations
- Windows 10/11 only (64-bit)
- Minimum 4GB RAM (8GB recommended)
- 5GB disk space required
- Not suitable for 24/7 mission-critical operations
- Limited to single-machine deployment

---

## Version History

### Pre-release Development

**[0.3.0] - Development**
- Added installer configuration
- Implemented backup/restore functionality
- Created comprehensive documentation
- Added service health checks
- Implemented graceful shutdown

**[0.2.0] - Development**
- Implemented ServiceManager class
- Added MariaDB, Redis, Frappe orchestration
- Created splash screen
- Added system tray integration
- Implemented IPC handlers

**[0.1.0] - Development**
- Initial Electron app structure
- Basic window management
- Proof of concept for embedded services

---

## Future Roadmap

### Version 1.1.0 (Q2 2025)
- Auto-update mechanism with background downloads
- Enhanced logging and diagnostics
- Performance monitoring dashboard
- Service status notifications
- Backup scheduling
- Cloud backup integration (optional)

### Version 1.2.0 (Q3 2025)
- Multi-language support (Hindi, Spanish, French)
- Enhanced POS features
- Thermal printer integration
- Barcode scanner support
- Mobile companion app for inventory

### Version 2.0.0 (Q4 2025)
- Support for Windows on ARM
- Enhanced security features
- Performance optimizations
- Reduced installer size
- Faster startup time
- Docker container support (for testing)

---

## Migration Guide

### From Manual Installation to Desktop App

1. Backup existing data:
   ```bash
   bench --site [sitename] backup
   ```

2. Install desktop app

3. Copy backup files to:
   ```
   C:\Program Files\Frappe ERPNext Desktop\resources\data\backups\
   ```

4. Restore from backup:
   ```bash
   bench --site erp.local restore [backup-file]
   ```

### From Previous Desktop App Version

1. App will detect existing installation
2. Automatic data migration (if needed)
3. Database schema updates applied automatically
4. No user action required in most cases

---

## Support

For issues, questions, or contributions:
- GitHub Issues: [Link to repository]
- Discussion Forum: https://discuss.frappe.io
- Documentation: See docs/ directory

---

## Contributors

Thanks to all contributors who have helped with code, documentation, testing, and feedback.

---

## License

This project is licensed under the MIT License. See LICENSE file for details.

Included software components are licensed under their respective licenses:
- ERPNext: GPL v3.0
- Frappe Framework: MIT
- India Compliance: AGPL v3.0
- See LICENSE file for complete information
