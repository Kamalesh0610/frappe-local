#!/usr/bin/env python3
"""
Configuration Script
Sets up default configurations for the desktop app
"""

import os
import sys
import json
from pathlib import Path


def log(message):
    print(f"[CONFIGURE] {message}")
    sys.stdout.flush()


def configure_mariadb(resources_path):
    """Create MariaDB configuration file"""
    log("Configuring MariaDB...")
    
    mariadb_path = Path(resources_path) / 'mariadb'
    config_path = mariadb_path / 'my.ini'
    data_path = Path(resources_path) / 'data' / 'mariadb'
    
    config_content = f"""[mysqld]
port=3306
datadir={data_path.as_posix()}
character-set-server=utf8mb4
collation-server=utf8mb4_unicode_ci
default-storage-engine=InnoDB
innodb_file_per_table=1
innodb_buffer_pool_size=256M
max_allowed_packet=256M
max_connections=200

[client]
port=3306
default-character-set=utf8mb4
"""
    
    with open(config_path, 'w') as f:
        f.write(config_content)
    
    log(f"MariaDB config created at {config_path}")


def configure_redis(resources_path):
    """Create Redis configuration file"""
    log("Configuring Redis...")
    
    redis_path = Path(resources_path) / 'redis'
    config_path = redis_path / 'redis.conf'
    
    config_content = """bind 127.0.0.1
port 6379
timeout 0
tcp-keepalive 300
loglevel notice
databases 16
save 900 1
save 300 10
save 60 10000
stop-writes-on-bgsave-error yes
rdbcompression yes
dbfilename dump.rdb
dir ./
"""
    
    with open(config_path, 'w') as f:
        f.write(config_content)
    
    log(f"Redis config created at {config_path}")


def create_bench_config(resources_path):
    """Create default bench configuration"""
    log("Creating bench config...")
    
    bench_path = Path(resources_path) / 'frappe-bench'
    config_path = bench_path / 'sites' / 'common_site_config.json'
    
    config = {
        'db_host': 'localhost',
        'db_port': 3306,
        'redis_cache': 'redis://localhost:6379',
        'redis_queue': 'redis://localhost:6379',
        'redis_socketio': 'redis://localhost:6379',
        'webserver_port': 8000,
        'socketio_port': 9000,
        'file_watcher_port': 6787,
        'serve_default_site': True,
        'restart_supervisor_on_update': False,
        'restart_systemd_on_update': False,
        'background_workers': 1,
        'shallow_clone': True,
        'disable_auto_update': True
    }
    
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    log(f"Bench config created at {config_path}")


def setup_directory_structure(resources_path):
    """Create necessary directory structure"""
    log("Setting up directory structure...")
    
    directories = [
        Path(resources_path) / 'data',
        Path(resources_path) / 'data' / 'mariadb',
        Path(resources_path) / 'data' / 'redis',
        Path(resources_path) / 'data' / 'backups',
        Path(resources_path) / 'logs',
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        log(f"Created {directory}")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python configure.py <resources_path>")
        sys.exit(1)
    
    resources_path = sys.argv[1]
    
    try:
        setup_directory_structure(resources_path)
        configure_mariadb(resources_path)
        configure_redis(resources_path)
        create_bench_config(resources_path)
        
        log("Configuration completed successfully!")
        sys.exit(0)
        
    except Exception as e:
        log(f"Configuration failed: {str(e)}")
        sys.exit(1)
