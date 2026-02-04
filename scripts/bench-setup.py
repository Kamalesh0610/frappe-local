#!/usr/bin/env python3
"""
Frappe Bench Initialization Script for Windows Desktop App
This script sets up a new Frappe bench with ERPNext, POS, and India Compliance
"""

import os
import sys
import subprocess
import json
from pathlib import Path


class BenchSetup:
    def __init__(self, base_path):
        self.base_path = Path(base_path)
        self.bench_path = self.base_path / 'frappe-bench'
        self.python_path = self.base_path / 'python' / 'python.exe'
        self.sites_path = self.bench_path / 'sites'
        
    def log(self, message):
        print(f"[BENCH-SETUP] {message}")
        sys.stdout.flush()
    
    def run_command(self, command, cwd=None, env=None):
        """Execute a shell command and return output"""
        self.log(f"Executing: {command}")
        
        process = subprocess.Popen(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=cwd or self.bench_path,
            env=env or os.environ.copy(),
            text=True
        )
        
        stdout, stderr = process.communicate()
        
        if process.returncode != 0:
            self.log(f"Error: {stderr}")
            raise Exception(f"Command failed: {command}\n{stderr}")
        
        return stdout
    
    def install_bench_cli(self):
        """Install Frappe Bench CLI"""
        self.log("Installing Frappe Bench CLI...")
        
        commands = [
            f'"{self.python_path}" -m pip install --upgrade pip',
            f'"{self.python_path}" -m pip install frappe-bench'
        ]
        
        for cmd in commands:
            self.run_command(cmd)
        
        self.log("Bench CLI installed successfully")
    
    def initialize_bench(self):
        """Initialize a new Frappe bench"""
        self.log("Initializing Frappe bench...")
        
        if self.bench_path.exists():
            self.log("Bench directory already exists, skipping initialization")
            return
        
        # Create bench with Frappe framework
        command = (
            f'"{self.python_path}" -m bench init '
            f'--frappe-branch version-15 '
            f'--python "{self.python_path}" '
            f'--no-backups '
            f'"{self.bench_path}"'
        )
        
        self.run_command(command, cwd=self.base_path)
        self.log("Bench initialized successfully")
    
    def create_site(self, site_name="erp.local", admin_password="admin"):
        """Create a new site"""
        self.log(f"Creating site: {site_name}...")
        
        site_path = self.sites_path / site_name
        if site_path.exists():
            self.log(f"Site {site_name} already exists, skipping")
            return
        
        # Create new site
        command = (
            f'"{self.python_path}" -m bench new-site {site_name} '
            f'--admin-password {admin_password} '
            f'--db-host localhost '
            f'--db-port 3306 '
            f'--mariadb-root-password "" '
            f'--force'
        )
        
        self.run_command(command)
        self.log(f"Site {site_name} created successfully")
    
    def get_app(self, app_name, repo_url, branch=None):
        """Get a Frappe app from repository"""
        self.log(f"Getting app: {app_name}...")
        
        apps_path = self.bench_path / 'apps' / app_name
        if apps_path.exists():
            self.log(f"App {app_name} already exists, skipping")
            return
        
        command = f'"{self.python_path}" -m bench get-app {repo_url}'
        if branch:
            command += f' --branch {branch}'
        
        self.run_command(command)
        self.log(f"App {app_name} downloaded successfully")
    
    def install_app(self, app_name, site_name="erp.local"):
        """Install app on a site"""
        self.log(f"Installing {app_name} on {site_name}...")
        
        command = f'"{self.python_path}" -m bench --site {site_name} install-app {app_name}'
        self.run_command(command)
        
        self.log(f"{app_name} installed successfully")
    
    def configure_site(self, site_name="erp.local"):
        """Configure site settings for offline operation"""
        self.log("Configuring site settings...")
        
        # Enable developer mode and disable auto-update
        site_config = self.sites_path / site_name / 'site_config.json'
        
        config = {}
        if site_config.exists():
            with open(site_config, 'r') as f:
                config = json.load(f)
        
        config.update({
            'developer_mode': 0,
            'disable_auto_update': 1,
            'serve_default_site': 1,
            'default_site': site_name,
            'maintenance_mode': 0,
            'pause_scheduler': 0,
            'socketio_port': 9000,
            'webserver_port': 8000,
            'db_host': 'localhost',
            'db_port': 3306,
            'redis_cache': 'redis://localhost:6379',
            'redis_queue': 'redis://localhost:6379',
            'redis_socketio': 'redis://localhost:6379'
        })
        
        with open(site_config, 'w') as f:
            json.dump(config, f, indent=2)
        
        self.log("Site configured successfully")
    
    def setup_desktop_defaults(self, site_name="erp.local"):
        """Set up desktop-specific defaults"""
        self.log("Setting up desktop defaults...")
        
        # Create Python script to run via bench console
        setup_script = '''
import frappe

frappe.connect()

# Enable POS for default user
frappe.db.set_value('User', 'Administrator', 'enable_pos', 1)

# Set default company
frappe.db.set_value('Global Defaults', None, 'default_company', 'My Company')

# Enable offline POS
try:
    frappe.db.set_value('POS Settings', None, 'use_offline_pos', 1)
except:
    pass

frappe.db.commit()
print("Desktop defaults configured")
'''
        
        script_path = self.bench_path / 'setup_defaults.py'
        with open(script_path, 'w') as f:
            f.write(setup_script)
        
        try:
            command = f'"{self.python_path}" -m bench --site {site_name} console < setup_defaults.py'
            self.run_command(command)
        except:
            self.log("Some defaults could not be set (this is normal for fresh install)")
        
        self.log("Desktop defaults applied")
    
    def run_full_setup(self):
        """Run complete bench setup"""
        try:
            self.log("Starting full bench setup...")
            
            # Step 1: Install Bench CLI
            self.install_bench_cli()
            
            # Step 2: Initialize bench
            self.initialize_bench()
            
            # Step 3: Create default site
            self.create_site()
            
            # Step 4: Get ERPNext
            self.get_app('erpnext', 'https://github.com/frappe/erpnext', branch='version-15')
            
            # Step 5: Get POSNext
            self.get_app('posnext', 'https://github.com/BrainWise-DEV/POSNext.git')
            
            # Step 6: Get India Compliance
            self.get_app('india_compliance', 'https://github.com/resilient-tech/india-compliance', branch='version-15')
            
            # Step 7: Install apps on site
            self.install_app('erpnext')
            self.install_app('posnext')
            self.install_app('india_compliance')
            
            # Step 8: Configure site
            self.configure_site()
            
            # Step 9: Setup desktop defaults
            self.setup_desktop_defaults()
            
            self.log("Bench setup completed successfully!")
            return True
            
        except Exception as e:
            self.log(f"Setup failed: {str(e)}")
            return False


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python bench-setup.py <resources_path>")
        sys.exit(1)
    
    resources_path = sys.argv[1]
    setup = BenchSetup(resources_path)
    
    success = setup.run_full_setup()
    sys.exit(0 if success else 1)
