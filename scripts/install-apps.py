#!/usr/bin/env python3
"""
App Installation Script
Installs additional apps on an existing Frappe site
"""

import os
import sys
import subprocess
from pathlib import Path


def log(message):
    print(f"[APP-INSTALL] {message}")
    sys.stdout.flush()


def run_command(command, cwd):
    """Execute a shell command"""
    log(f"Executing: {command}")
    
    process = subprocess.Popen(
        command,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=cwd,
        text=True
    )
    
    stdout, stderr = process.communicate()
    
    if process.returncode != 0:
        log(f"Error: {stderr}")
        return False
    
    log(stdout)
    return True


def install_app(bench_path, app_repo, app_name, site_name="erp.local", branch=None):
    """Install a single app"""
    log(f"Installing {app_name}...")
    
    # Get app
    get_cmd = f'bench get-app {app_repo}'
    if branch:
        get_cmd += f' --branch {branch}'
    
    if not run_command(get_cmd, bench_path):
        return False
    
    # Install app on site
    install_cmd = f'bench --site {site_name} install-app {app_name}'
    if not run_command(install_cmd, bench_path):
        return False
    
    log(f"{app_name} installed successfully")
    return True


if __name__ == '__main__':
    if len(sys.argv) < 4:
        print("Usage: python install-apps.py <bench_path> <app_repo> <app_name> [branch] [site_name]")
        sys.exit(1)
    
    bench_path = sys.argv[1]
    app_repo = sys.argv[2]
    app_name = sys.argv[3]
    branch = sys.argv[4] if len(sys.argv) > 4 else None
    site_name = sys.argv[5] if len(sys.argv) > 5 else "erp.local"
    
    success = install_app(bench_path, app_repo, app_name, site_name, branch)
    sys.exit(0 if success else 1)
