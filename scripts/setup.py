#!/usr/bin/env python3
"""
Quick Setup Script
Automatically sets up the development environment
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}")
    print(f"{text}")
    print(f"{'='*60}{Colors.END}\n")


def print_step(text):
    print(f"{Colors.BLUE}➡️  {text}{Colors.END}")


def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")


def print_error(text):
    print(f"{Colors.RED}✗ {text}{Colors.END}")


def print_warning(text):
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.END}")


def check_system():
    """Check if running on Windows"""
    print_step("Checking system...")
    
    if platform.system() != 'Windows':
        print_warning("This application is designed for Windows.")
        print_warning("You can still run it, but some features may not work.")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(0)
    
    print_success("System check passed")


def check_node():
    """Check if Node.js is installed"""
    print_step("Checking Node.js...")
    
    try:
        result = subprocess.run(['node', '--version'], 
                              capture_output=True, text=True)
        version = result.stdout.strip()
        print_success(f"Node.js {version} found")
        return True
    except FileNotFoundError:
        print_error("Node.js not found")
        print("Please install Node.js from: https://nodejs.org/")
        return False


def check_yarn():
    """Check if Yarn is installed"""
    print_step("Checking Yarn...")
    
    try:
        result = subprocess.run(['yarn', '--version'], 
                              capture_output=True, text=True)
        version = result.stdout.strip()
        print_success(f"Yarn {version} found")
        return True
    except FileNotFoundError:
        print_warning("Yarn not found, installing...")
        subprocess.run(['npm', 'install', '-g', 'yarn'])
        return True


def install_electron_deps():
    """Install Electron app dependencies"""
    print_step("Installing Electron dependencies...")
    
    electron_dir = Path('electron-app')
    if not electron_dir.exists():
        print_error(f"Directory {electron_dir} not found")
        return False
    
    os.chdir(electron_dir)
    
    try:
        subprocess.run(['yarn', 'install'], check=True)
        print_success("Electron dependencies installed")
        os.chdir('..')
        return True
    except subprocess.CalledProcessError:
        print_error("Failed to install dependencies")
        os.chdir('..')
        return False


def create_resources_dir():
    """Create resources directory structure"""
    print_step("Creating resources directory...")
    
    directories = [
        'resources',
        'resources/python',
        'resources/mariadb',
        'resources/redis',
        'resources/frappe-bench',
        'resources/data',
        'resources/data/mariadb',
        'resources/data/redis',
        'resources/data/backups',
        'resources/logs'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print_success("Resources directory created")


def create_readme_resources():
    """Create README in resources directory with download instructions"""
    content = """# Resources Directory

This directory should contain the embedded runtimes for the application.

## Required Components

### 1. Python (WinPython)
- Download from: https://winpython.github.io/
- Version: 3.11.x
- Extract to: `resources/python/`
- Ensure `python.exe` is at: `resources/python/python.exe`

### 2. MariaDB Portable
- Download from: https://mariadb.org/download/
- Version: 10.11.x (Windows ZIP)
- Extract to: `resources/mariadb/`
- Ensure `mysqld.exe` is at: `resources/mariadb/bin/mysqld.exe`

### 3. Redis for Windows
- Option 1: https://github.com/microsoftarchive/redis/releases
- Option 2 (Recommended): https://www.memurai.com/get-memurai
- Extract to: `resources/redis/`
- Ensure `redis-server.exe` is at: `resources/redis/redis-server.exe`

## Setting Up Frappe Bench

After downloading the above components:

```bash
cd resources

# Install Frappe Bench
.\\python\\python.exe -m pip install frappe-bench

# Initialize bench
.\\python\\python.exe -m bench init frappe-bench --frappe-branch version-15

cd frappe-bench

# Get ERPNext
..\\python\\python.exe -m bench get-app erpnext --branch version-15

# Get POSNext
..\\python\\python.exe -m bench get-app https://github.com/BrainWise-DEV/POSNext.git

# Get India Compliance
..\\python\\python.exe -m bench get-app india-compliance --branch version-15

# Create site
..\\python\\python.exe -m bench new-site erp.local --admin-password admin

# Install apps
..\\python\\python.exe -m bench --site erp.local install-app erpnext
..\\python\\python.exe -m bench --site erp.local install-app posnext
..\\python\\python.exe -m bench --site erp.local install-app india_compliance
```

## Directory Structure

After setup, your structure should look like:

```
resources/
├── python/
│   ├── python.exe
│   └── ...
├── mariadb/
│   ├── bin/
│   │   └── mysqld.exe
│   └── ...
├── redis/
│   ├── redis-server.exe
│   └── ...
├── frappe-bench/
│   ├── apps/
│   ├── sites/
│   └── env/
└── data/
    ├── mariadb/
    ├── redis/
    └── backups/
```

## See Also

- [DEPLOYMENT.md](../docs/DEPLOYMENT.md) - Complete deployment guide
- [ARCHITECTURE.md](../docs/ARCHITECTURE.md) - System architecture
"""
    
    readme_path = Path('resources/README.md')
    with open(readme_path, 'w') as f:
        f.write(content)
    
    print_success("Created resources/README.md with setup instructions")


def print_next_steps():
    """Print next steps for the user"""
    print_header("Setup Complete!")
    
    print(f"{Colors.GREEN}Next steps:{Colors.END}\n")
    
    print("1. Download required runtimes:")
    print("   - WinPython 3.11.x")
    print("   - MariaDB 10.11.x Portable")
    print("   - Redis for Windows (or Memurai)")
    print("   See: resources/README.md for download links\n")
    
    print("2. Extract runtimes to resources/ directory\n")
    
    print("3. Setup Frappe Bench:")
    print("   cd resources")
    print("   Follow instructions in resources/README.md\n")
    
    print("4. Run the application:")
    print("   cd electron-app")
    print("   yarn start\n")
    
    print("5. Build installer:")
    print("   cd electron-app")
    print("   yarn build\n")
    
    print(f"{Colors.BLUE}Documentation:{Colors.END}")
    print("- docs/ARCHITECTURE.md  - System architecture")
    print("- docs/DEPLOYMENT.md    - Build and deployment")
    print("- docs/USER_GUIDE.md    - User documentation")
    print("- docs/LIMITATIONS.md   - Known limitations\n")


def main():
    """Main setup function"""
    print_header("Frappe ERPNext Desktop - Quick Setup")
    
    # Check system
    check_system()
    
    # Check Node.js
    if not check_node():
        sys.exit(1)
    
    # Check Yarn
    if not check_yarn():
        sys.exit(1)
    
    # Install Electron dependencies
    if not install_electron_deps():
        sys.exit(1)
    
    # Create resources directory
    create_resources_dir()
    
    # Create resources README
    create_readme_resources()
    
    # Print next steps
    print_next_steps()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Setup cancelled by user{Colors.END}")
        sys.exit(0)
    except Exception as e:
        print_error(f"Setup failed: {str(e)}")
        sys.exit(1)
