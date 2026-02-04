# System Architecture

## Overview

The Frappe ERPNext Desktop Application is a Windows-native application that bundles a complete ERP system into a single installable package. It uses Electron for the UI wrapper and manages embedded Python, MariaDB, and Redis services.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Windows Desktop                          │
│  ┌───────────────────────────────────────────────────────┐  │
│  │              Electron Application                     │  │
│  │  ┌─────────────────┐    ┌──────────────────────┐     │  │
│  │  │  Main Process   │    │  Renderer Process    │     │  │
│  │  │  (Node.js)      │◄───┤  (Chromium)          │     │  │
│  │  │                 │    │                      │     │  │
│  │  │  - Service Mgr  │    │  - Frappe UI         │     │  │
│  │  │  - IPC Handler  │    │  - WebView           │     │  │
│  │  │  - Tray Icon    │    │                      │     │  │
│  │  └────────┬────────┘    └──────────────────────┘     │  │
│  └───────────┼──────────────────────────────────────────┘  │
│              │ Controls                                     │
│  ┌───────────▼──────────────────────────────────────────┐  │
│  │           Service Manager (Node.js)                  │  │
│  │  ┌──────────┐  ┌──────────┐  ┌────────────────┐     │  │
│  │  │ MariaDB  │  │  Redis   │  │ Frappe Bench   │     │  │
│  │  │ Manager  │  │ Manager  │  │  Manager       │     │  │
│  │  └────┬─────┘  └────┬─────┘  └───────┬────────┘     │  │
│  └───────┼─────────────┼─────────────────┼──────────────┘  │
│          │             │                 │                 │
│  ┌───────▼─────┐ ┌─────▼──────┐  ┌──────▼──────────────┐  │
│  │  MariaDB    │ │   Redis    │  │  Python + Frappe    │  │
│  │  Portable   │ │  Windows   │  │  ┌──────────────┐   │  │
│  │             │ │            │  │  │ Frappe Bench │   │  │
│  │  Port:3306  │ │ Port:6379  │  │  │              │   │  │
│  └─────────────┘ └────────────┘  │  │  ┌────────┐  │   │  │
│                                   │  │  │ERPNext │  │   │  │
│                                   │  │  ├────────┤  │   │  │
│                                   │  │  │POSNext │  │   │  │
│                                   │  │  ├────────┤  │   │  │
│                                   │  │  │India   │  │   │  │
│                                   │  │  │Comp.   │  │   │  │
│                                   │  │  └────────┘  │   │  │
│                                   │  │  Port: 8000  │   │  │
│                                   │  └──────────────┘   │  │
│                                   └─────────────────────┘  │
│                                                            │
│  Data Storage                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────┐  │
│  │   Database   │  │  Redis Data  │  │    Backups     │  │
│  │    Files     │  │    Files     │  │                │  │
│  └──────────────┘  └──────────────┘  └────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Component Architecture

### 1. Electron Layer

#### Main Process (main.js)
**Responsibilities:**
- Application lifecycle management
- Window creation and management
- System tray integration
- IPC communication handling
- Service orchestration

**Key Features:**
- Runs in Node.js environment
- Full access to operating system APIs
- Manages child processes for services
- Handles app startup/shutdown sequences

#### Renderer Process
**Responsibilities:**
- Display Frappe web interface
- Handle user interactions
- Show splash screen during startup
- Display error messages

**Key Features:**
- Chromium-based browser
- Isolated from main process (security)
- Communicates via IPC
- Loads Frappe UI from localhost:8000

#### Preload Script (preload.js)
**Responsibilities:**
- Bridge between main and renderer
- Expose safe APIs to renderer
- Implement security boundaries

**Security Model:**
```javascript
// Only expose specific, safe APIs
contextBridge.exposeInMainWorld('electronAPI', {
  getServiceStatus: () => ipcRenderer.invoke('get-service-status'),
  // No direct file system or process access
});
```

### 2. Service Manager Layer

#### ServiceManager Class (ServiceManager.js)

**Architecture:**
```javascript
class ServiceManager extends EventEmitter {
  constructor(resourcePath)
  
  // Service Control
  async startMariaDB()
  async startRedis()
  async startFrappe()
  async startAll()
  
  async stop(serviceName)
  async stopAll()
  
  async restart(serviceName)
  async restartAll()
  
  // Status & Monitoring
  getStatus()
  
  // Data Management
  async createBackup()
  
  // Events
  emit('status', { service, status })
  emit('error', { service, message })
}
```

**Service Startup Sequence:**

```
1. MariaDB
   ├─ Check data directory
   ├─ Initialize if needed
   ├─ Start mysqld.exe
   ├─ Wait for "ready for connections"
   └─ Emit 'running' status
   
2. Redis
   ├─ Load configuration
   ├─ Start redis-server.exe
   ├─ Wait for "Ready to accept"
   └─ Emit 'running' status
   
3. Frappe
   ├─ Set environment variables
   ├─ Start bench serve
   ├─ Wait for HTTP 200 on port 8000
   └─ Emit 'running' status
```

**Process Management:**
- Uses Node.js `child_process.spawn()`
- Non-detached processes (die with parent)
- Stdout/stderr captured for logging
- Graceful shutdown with SIGTERM

### 3. Embedded Services Layer

#### MariaDB (Portable)
**Configuration:**
- Embedded 10.x or 11.x version
- Portable mode (no system service)
- Skip grant tables for single-user mode
- Data directory in app resources

**Storage:**
```
resources/
├── mariadb/
│   ├── bin/
│   │   ├── mysqld.exe
│   │   └── mysql.exe
│   └── my.ini            # Custom config
└── data/
    └── mariadb/          # Database files
        ├── ibdata1
        ├── mysql/
        └── erp_local/    # Site database
```

**Configuration (my.ini):**
```ini
[mysqld]
port=3306
character-set-server=utf8mb4
default-storage-engine=InnoDB
innodb_buffer_pool_size=256M
max_allowed_packet=256M
```

#### Redis (Windows Fork)
**Options:**
- Microsoft's Windows port
- Or Memurai (Redis-compatible)

**Configuration (redis.conf):**
```conf
bind 127.0.0.1
port 6379
databases 16
save 900 1      # Persistence
```

**Data Persistence:**
- RDB snapshots enabled
- AOF optional for durability
- Data saved to resources/data/redis/

#### Python (Embedded)
**Distribution:**
- WinPython (recommended)
- Or Python embeddable package

**Structure:**
```
resources/
└── python/
    ├── python.exe
    ├── pythonw.exe
    ├── Lib/
    ├── Scripts/
    └── site-packages/
```

**Environment:**
- Isolated from system Python
- All dependencies included
- No PATH modification needed

### 4. Frappe Bench Layer

#### Directory Structure
```
frappe-bench/
├── apps/                # Installed apps
│   ├── frappe/         # Framework
│   ├── erpnext/        # ERP
│   ├── posnext/        # POS
│   └── india_compliance/
├── sites/              # Sites
│   ├── erp.local/      # Default site
│   │   ├── site_config.json
│   │   ├── private/
│   │   └── public/
│   └── common_site_config.json
├── config/             # Nginx, supervisor configs
├── env/                # Python virtual env
└── logs/               # Application logs
```

#### Site Configuration
**common_site_config.json:**
```json
{
  "db_host": "localhost",
  "db_port": 3306,
  "redis_cache": "redis://localhost:6379",
  "redis_queue": "redis://localhost:6379",
  "redis_socketio": "redis://localhost:6379",
  "webserver_port": 8000,
  "serve_default_site": true,
  "disable_auto_update": true
}
```

**site_config.json (per site):**
```json
{
  "db_name": "erp_local",
  "db_password": "...",
  "developer_mode": 0,
  "maintenance_mode": 0,
  "pause_scheduler": 0
}
```

## Data Flow

### 1. Application Startup Flow

```
User Launches App
      │
      ▼
┌─────────────────┐
│ main.js starts  │
└────────┬────────┘
         │
         ▼
┌─────────────────────┐
│ Create Main Window  │
│ Load splash.html    │
└────────┬────────────┘
         │
         ▼
┌──────────────────────────┐
│ Initialize ServiceManager│
└────────┬─────────────────┘
         │
         ▼
┌──────────────────┐
│ Start MariaDB    │──► Wait 3s for ready
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Start Redis      │──► Wait 2s for ready
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Start Frappe     │──► Wait for HTTP 200
└────────┬─────────┘
         │
         ▼
┌──────────────────────┐
│ Load Frappe UI       │
│ http://localhost:8000│
└──────────────────────┘
```

### 2. HTTP Request Flow

```
User Action in Browser
         │
         ▼
┌────────────────────┐
│ Renderer Process   │
│ (Chromium)         │
└─────────┬──────────┘
          │ HTTP Request
          ▼
http://localhost:8000/api/...
          │
          ▼
┌─────────────────────┐
│  Frappe Web Server  │
│  (Werkzeug/Gunicorn)│
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Frappe Framework   │
│  - Route Handler    │
│  - Controller       │
│  - DocType Logic    │
└─────────┬───────────┘
          │
          ▼
┌──────────────────┐     ┌─────────────┐
│   MariaDB        │◄────┤   Redis     │
│   Database       │     │   Cache     │
└──────────────────┘     └─────────────┘
```

### 3. Background Jobs Flow

```
┌──────────────────┐
│ Frappe Scheduler │
│ (runs every min) │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Enqueue Job      │──► Redis Queue (rq)
└────────┬─────────┘
         │
         ▼
┌─────────────────────┐
│ Background Workers  │
│ (bench worker)      │
└─────────┬───────────┘
          │
          ▼
┌───────────────────┐
│ Execute Job       │
│ - Email sending   │
│ - Report gen      │
│ - Data import     │
└─────────┬─────────┘
          │
          ▼
┌──────────────────┐
│ Update Database  │
└──────────────────┘
```

## Security Architecture

### 1. Electron Security

**Context Isolation:**
```javascript
webPreferences: {
  nodeIntegration: false,      // No Node in renderer
  contextIsolation: true,      // Isolate contexts
  webSecurity: true,           // Enable web security
  preload: 'preload.js'        // Bridge script
}
```

**IPC Security:**
- All IPC uses `invoke/handle` pattern
- No remote module
- Preload script whitelists allowed APIs
- Renderer cannot access file system directly

### 2. Network Security

**Local-Only Binding:**
- MariaDB: `bind-address=127.0.0.1`
- Redis: `bind 127.0.0.1`
- Frappe: `--bind 127.0.0.1`

**LAN Access (Optional):**
- User must explicitly configure
- Firewall rules required
- Strong passwords enforced

### 3. Database Security

**Single-User Mode:**
- Skip grant tables for simplicity
- No network exposure by default
- Database files owned by user

**Multi-User Mode (Advanced):**
- Enable grant tables
- Set root password
- Configure Frappe db credentials

## Performance Optimization

### 1. MariaDB Tuning

```ini
# For 8GB RAM system
innodb_buffer_pool_size=2G
innodb_log_file_size=512M
max_connections=200
table_open_cache=4000
```

### 2. Redis Configuration

```conf
maxmemory 512mb
maxmemory-policy allkeys-lru
```

### 3. Frappe Optimization

**Site Config:**
```json
{
  "background_workers": 2,
  "gunicorn_workers": 2,
  "enable_frappe_cache": true
}
```

**Bench Config:**
```
# Use production mode
bench --site erp.local set-config developer_mode 0

# Build assets
bench build --production
```

## Monitoring & Logging

### Log Files

```
resources/logs/
├── mariadb.log         # Database logs
├── redis.log           # Redis logs
├── bench.log           # Frappe logs
└── electron.log        # App logs
```

### Service Status

**Via Tray Menu:**
- Real-time status indicators
- Color-coded (green=running, red=stopped)

**Via Code:**
```javascript
const status = await serviceManager.getStatus();
// { mariadb: 'running', redis: 'running', frappe: 'running' }
```

## Deployment Architecture

### Installer Structure (NSIS)

```
FrappeERPNext-Setup.exe
├── electron-app/        [30 MB]
├── resources/
│   ├── python/          [200 MB]
│   ├── mariadb/         [150 MB]
│   ├── redis/           [5 MB]
│   └── frappe-bench/    [300 MB]
└── scripts/             [1 MB]

Total Size: ~700 MB (compressed: ~300 MB)
```

### Installation Flow

```
1. Extract Files        [2 min]
2. Configure Services   [1 min]
3. Initialize Bench     [3 min]
4. Install Apps         [5 min]
5. Create Site          [2 min]
6. Setup Desktop        [1 min]

Total Time: ~15 minutes
```

## Scalability Considerations

### Single User
- Default configuration sufficient
- 4GB RAM, 2 cores adequate

### Small Team (5-10 users)
- Increase MariaDB buffer pool
- Add background workers
- 8GB RAM, 4 cores recommended

### Medium Team (10-50 users)
- Consider server deployment instead
- Desktop app reaches limits
- Network latency becomes factor

## Technology Stack Summary

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|----------|
| UI Wrapper | Electron | 28.x | Desktop app shell |
| Runtime | Node.js | 18.x | Service orchestration |
| Framework | Frappe | 15.x | Web framework |
| ERP | ERPNext | 15.x | Business logic |
| POS | POSNext | Latest | Point of sale |
| Compliance | India Compliance | 15.x | GST/Tax |
| Language | Python | 3.11 | Backend language |
| Database | MariaDB | 10.x/11.x | Data storage |
| Cache | Redis | 7.x | Caching & queues |
| Installer | NSIS / electron-builder | Latest | Packaging |

## Conclusion

This architecture provides:
- **Zero Configuration**: Everything works out of the box
- **Isolation**: No conflicts with system software
- **Portability**: Can be installed anywhere
- **Performance**: Optimized for desktop use
- **Security**: Local-only by default
- **Scalability**: Can grow with business needs
