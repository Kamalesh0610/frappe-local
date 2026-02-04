# Frappe ERPNext Desktop Application

## Overview

A complete Windows desktop application that bundles Frappe Bench, ERPNext, POS (POSNext), and India Compliance into a single installable system. The application runs entirely offline with all dependencies embedded.

## Features

- **Self-Contained**: All dependencies (Python, MariaDB, Redis) bundled in installer
- **Offline-First**: Full functionality without internet connection
- **Native Experience**: Electron-based UI with system tray integration
- **Auto-Start**: Services start automatically on app launch
- **Multi-User**: Full MariaDB server supporting LAN-based access
- **Complete ERP**: ERPNext + POS + India Compliance included
- **Easy Management**: Built-in backup, restore, and service management

## System Requirements

### Minimum Requirements
- **OS**: Windows 10 (64-bit) or Windows 11
- **RAM**: 4 GB (8 GB recommended)
- **Storage**: 5 GB free space
- **Processor**: Dual-core 2.0 GHz or better

### Recommended Requirements
- **OS**: Windows 11
- **RAM**: 8 GB or more
- **Storage**: 10 GB free space (for data and backups)
- **Processor**: Quad-core 2.5 GHz or better
- **Display**: 1920x1080 or higher

## Quick Start

1. **Download** the installer (`FrappeERPNext-Setup-1.0.0.exe`)
2. **Run** the installer with administrator privileges
3. **Wait** for installation (10-15 minutes for first setup)
4. **Launch** from desktop shortcut or Start Menu
5. **Login** with default credentials:
   - Username: `Administrator`
   - Password: `admin`

## Installation Process

### What Gets Installed

```
C:\Program Files\Frappe ERPNext Desktop\
├── electron-app/           # Main application
├── resources/              # Embedded runtimes
│   ├── python/            # WinPython (embedded)
│   ├── mariadb/           # MariaDB portable
│   ├── redis/             # Redis for Windows
│   ├── frappe-bench/      # Frappe workspace
│   └── data/              # Application data
│       ├── mariadb/       # Database files
│       ├── redis/         # Redis data
│       └── backups/       # Backup storage
└── scripts/               # Setup scripts
```

### Installation Steps

1. **Extraction**: Installer extracts all files
2. **Configuration**: Sets up MariaDB and Redis configs
3. **Bench Setup**: Initializes Frappe bench
4. **App Installation**: Installs ERPNext, POSNext, India Compliance
5. **Site Creation**: Creates default site "erp.local"
6. **Shortcuts**: Creates desktop and Start Menu entries

## Usage

### Starting the Application

- Double-click desktop shortcut
- Or search "Frappe ERPNext" in Start Menu
- Services start automatically in background

### System Tray Icon

The application runs in the system tray with these options:

- **Show App**: Open main window
- **Services Status**: Check MariaDB, Redis, Frappe status
- **Restart Services**: Restart all services
- **Quit**: Stop all services and exit

### First-Time Setup

1. **Company Setup**: Configure your company details
2. **Chart of Accounts**: Select India or custom
3. **Financial Year**: Set your accounting period
4. **Currency**: Default INR for India Compliance
5. **POS Setup**: Configure Point of Sale settings

### Accessing from Other Devices (LAN)

To access from other devices on your network:

1. Get your PC's IP address: `ipconfig` in CMD
2. On other devices, browse to: `http://<YOUR_IP>:8000`
3. Login with same credentials

## Key Features

### ERPNext Modules

- **Accounting**: Invoicing, payments, taxes
- **Inventory**: Stock management, warehouses
- **Sales**: Quotations, orders, delivery
- **Purchase**: Supplier management, orders
- **HR**: Employee records, payroll
- **Manufacturing**: BOM, production planning
- **CRM**: Leads, opportunities, customers

### POS (POSNext)

- **Offline Mode**: Continue sales without internet
- **Quick Billing**: Fast checkout process
- **Payment Methods**: Cash, card, UPI
- **Receipt Printing**: Thermal printer support
- **Inventory Sync**: Real-time stock updates

### India Compliance

- **GST**: Complete GST compliance
- **E-Invoicing**: Generate e-invoices
- **E-Way Bill**: Generate transport documents
- **GSTR Reports**: GSTR-1, GSTR-3B
- **TDS**: Tax deduction at source

## Backup & Restore

### Creating Backups

**Method 1: Via UI**
1. Go to `Settings > Backup`
2. Click "Create Backup"
3. Backup saved to `resources/data/backups/`

**Method 2: Via System Tray**
1. Right-click tray icon
2. Select "Create Backup"

### Restoring Backups

```bash
# Navigate to bench directory
cd "C:\Program Files\Frappe ERPNext Desktop\resources\frappe-bench"

# Restore database
resources\python\python.exe -m bench --site erp.local restore backup_file.sql.gz

# Restore files
resources\python\python.exe -m bench --site erp.local restore --with-public-files backup_files.tar
```

## Service Management

### Checking Service Status

- **Via Tray**: Right-click tray icon > Services Status
- **Via Logs**: Check `resources/logs/` directory

### Restarting Services

- **Via Tray**: Right-click > Restart Services
- **Manual**: Close app completely, then restart

### Service Ports

- **Frappe Web**: `http://localhost:8000`
- **MariaDB**: `localhost:3306`
- **Redis**: `localhost:6379`
- **SocketIO**: `localhost:9000`

## Troubleshooting

### Application Won't Start

1. Check if ports are available (8000, 3306, 6379)
2. Run as administrator
3. Check Windows Firewall settings
4. Review logs in `resources/logs/`

### Database Connection Errors

1. Ensure MariaDB service is running
2. Check `resources/mariadb/my.ini` configuration
3. Verify data directory permissions

### Frappe Not Loading

1. Wait 30-60 seconds after launch
2. Check Redis is running
3. Restart services from tray menu
4. Clear browser cache (Electron uses Chromium)

### Performance Issues

1. Close unnecessary applications
2. Increase RAM allocation in MariaDB config
3. Disable Windows background services
4. Use SSD for installation

## Advanced Configuration

### MariaDB Settings

Edit `resources/mariadb/my.ini`:

```ini
[mysqld]
innodb_buffer_pool_size=512M  # Increase for better performance
max_connections=500            # For more concurrent users
```

### Frappe Site Config

Edit `resources/frappe-bench/sites/erp.local/site_config.json`:

```json
{
  "background_workers": 2,        // Increase for faster jobs
  "maintenance_mode": 0,
  "pause_scheduler": 0
}
```

### Network Access

1. Open Windows Firewall
2. Add inbound rule for port 8000
3. Edit `site_config.json`, add:
   ```json
   "host_name": "http://<YOUR_IP>:8000"
   ```

## Updates & Maintenance

### Updating ERPNext

```bash
cd "C:\Program Files\Frappe ERPNext Desktop\resources\frappe-bench"
resources\python\python.exe -m bench update --pull
resources\python\python.exe -m bench update --patch
resources\python\python.exe -m bench update --build
```

### Installing Additional Apps

```bash
cd "C:\Program Files\Frappe ERPNext Desktop\resources\frappe-bench"
resources\python\python.exe -m bench get-app <app_repo_url>
resources\python\python.exe -m bench --site erp.local install-app <app_name>
```

## Uninstallation

1. Run uninstaller from Control Panel
2. Or use `uninstall.exe` in installation directory
3. Delete data directory if you want to remove all data

## Support & Resources

- **ERPNext Documentation**: https://docs.erpnext.com
- **Frappe Framework**: https://frappeframework.com
- **POSNext**: https://github.com/BrainWise-DEV/POSNext
- **India Compliance**: https://github.com/resilient-tech/india-compliance

## License

- **ERPNext**: GNU General Public License v3.0
- **Frappe Framework**: MIT License
- **This Desktop App**: MIT License

## Credits

Built with:
- Frappe Framework by Frappe Technologies
- ERPNext by Frappe Technologies
- POSNext by BrainWise DEV
- India Compliance by Resilient Tech
- Electron by OpenJS Foundation
