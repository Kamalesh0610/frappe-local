const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');
const EventEmitter = require('events');

class ServiceManager extends EventEmitter {
  constructor(resourcePath) {
    super();
    this.resourcePath = resourcePath;
    this.services = {
      mariadb: null,
      redis: null,
      frappe: null
    };
    this.status = {
      mariadb: 'stopped',
      redis: 'stopped',
      frappe: 'stopped'
    };
    
    // Paths
    this.pythonPath = path.join(resourcePath, 'python', 'python.exe');
    this.mariadbPath = path.join(resourcePath, 'mariadb', 'bin', 'mysqld.exe');
    this.redisPath = path.join(resourcePath, 'redis', 'redis-server.exe');
    this.benchPath = path.join(resourcePath, 'frappe-bench');
    this.dataPath = path.join(resourcePath, 'data');
    
    // Ensure data directories exist
    this.ensureDirectories();
  }

  ensureDirectories() {
    const dirs = [
      this.dataPath,
      path.join(this.dataPath, 'mariadb'),
      path.join(this.dataPath, 'redis'),
      path.join(this.dataPath, 'backups')
    ];
    
    dirs.forEach(dir => {
      if (!fs.existsSync(dir)) {
        fs.mkdirSync(dir, { recursive: true });
      }
    });
  }

  async startMariaDB() {
    return new Promise((resolve, reject) => {
      this.emit('status', { service: 'mariadb', status: 'starting' });
      
      const dataDir = path.join(this.dataPath, 'mariadb');
      const configPath = path.join(this.resourcePath, 'mariadb', 'my.ini');
      
      const args = [
        `--datadir=${dataDir}`,
        `--port=3306`,
        '--skip-grant-tables',
        '--default-storage-engine=InnoDB'
      ];

      if (fs.existsSync(configPath)) {
        args.push(`--defaults-file=${configPath}`);
      }

      try {
        this.services.mariadb = spawn(this.mariadbPath, args, {
          cwd: path.dirname(this.mariadbPath),
          detached: false,
          stdio: ['ignore', 'pipe', 'pipe']
        });

        this.services.mariadb.stdout.on('data', (data) => {
          console.log(`MariaDB: ${data}`);
          if (data.toString().includes('ready for connections')) {
            this.status.mariadb = 'running';
            this.emit('status', { service: 'mariadb', status: 'running' });
          }
        });

        this.services.mariadb.stderr.on('data', (data) => {
          console.error(`MariaDB Error: ${data}`);
        });

        this.services.mariadb.on('error', (error) => {
          this.status.mariadb = 'error';
          this.emit('error', { service: 'mariadb', message: error.message });
          reject(error);
        });

        this.services.mariadb.on('exit', (code) => {
          this.status.mariadb = 'stopped';
          this.emit('status', { service: 'mariadb', status: 'stopped' });
          if (code !== 0 && code !== null) {
            console.error(`MariaDB exited with code ${code}`);
          }
        });

        // Wait a bit for MariaDB to start
        setTimeout(() => {
          this.status.mariadb = 'running';
          resolve();
        }, 3000);

      } catch (error) {
        reject(error);
      }
    });
  }

  async startRedis() {
    return new Promise((resolve, reject) => {
      this.emit('status', { service: 'redis', status: 'starting' });
      
      const configPath = path.join(this.resourcePath, 'redis', 'redis.conf');
      const args = [];
      
      if (fs.existsSync(configPath)) {
        args.push(configPath);
      }

      try {
        this.services.redis = spawn(this.redisPath, args, {
          cwd: path.dirname(this.redisPath),
          detached: false,
          stdio: ['ignore', 'pipe', 'pipe']
        });

        this.services.redis.stdout.on('data', (data) => {
          console.log(`Redis: ${data}`);
          if (data.toString().includes('Ready to accept connections')) {
            this.status.redis = 'running';
            this.emit('status', { service: 'redis', status: 'running' });
          }
        });

        this.services.redis.stderr.on('data', (data) => {
          console.error(`Redis Error: ${data}`);
        });

        this.services.redis.on('error', (error) => {
          this.status.redis = 'error';
          this.emit('error', { service: 'redis', message: error.message });
          reject(error);
        });

        this.services.redis.on('exit', (code) => {
          this.status.redis = 'stopped';
          this.emit('status', { service: 'redis', status: 'stopped' });
          if (code !== 0 && code !== null) {
            console.error(`Redis exited with code ${code}`);
          }
        });

        // Wait for Redis to start
        setTimeout(() => {
          this.status.redis = 'running';
          resolve();
        }, 2000);

      } catch (error) {
        reject(error);
      }
    });
  }

  async startFrappe() {
    return new Promise((resolve, reject) => {
      this.emit('status', { service: 'frappe', status: 'starting' });
      
      const benchScript = path.join(this.benchPath, 'env', 'bin', 'bench');
      const args = ['serve', '--port', '8000'];

      try {
        this.services.frappe = spawn(this.pythonPath, [benchScript, ...args], {
          cwd: this.benchPath,
          detached: false,
          stdio: ['ignore', 'pipe', 'pipe'],
          env: {
            ...process.env,
            PYTHONPATH: path.join(this.benchPath, 'env', 'lib', 'site-packages')
          }
        });

        this.services.frappe.stdout.on('data', (data) => {
          console.log(`Frappe: ${data}`);
          const output = data.toString();
          if (output.includes('Serving on') || output.includes('Application startup complete')) {
            this.status.frappe = 'running';
            this.emit('status', { service: 'frappe', status: 'running' });
          }
        });

        this.services.frappe.stderr.on('data', (data) => {
          console.error(`Frappe Error: ${data}`);
        });

        this.services.frappe.on('error', (error) => {
          this.status.frappe = 'error';
          this.emit('error', { service: 'frappe', message: error.message });
          reject(error);
        });

        this.services.frappe.on('exit', (code) => {
          this.status.frappe = 'stopped';
          this.emit('status', { service: 'frappe', status: 'stopped' });
          if (code !== 0 && code !== null) {
            console.error(`Frappe exited with code ${code}`);
          }
        });

        // Wait for Frappe to start
        setTimeout(() => {
          this.status.frappe = 'running';
          resolve();
        }, 5000);

      } catch (error) {
        reject(error);
      }
    });
  }

  async startAll() {
    try {
      console.log('Starting MariaDB...');
      await this.startMariaDB();
      
      console.log('Starting Redis...');
      await this.startRedis();
      
      console.log('Starting Frappe...');
      await this.startFrappe();
      
      console.log('All services started successfully');
      return true;
    } catch (error) {
      console.error('Failed to start services:', error);
      throw error;
    }
  }

  async stop(serviceName) {
    if (this.services[serviceName]) {
      this.services[serviceName].kill();
      this.services[serviceName] = null;
      this.status[serviceName] = 'stopped';
      this.emit('status', { service: serviceName, status: 'stopped' });
    }
  }

  async stopAll() {
    console.log('Stopping all services...');
    await this.stop('frappe');
    await this.stop('redis');
    await this.stop('mariadb');
    console.log('All services stopped');
  }

  async restart(serviceName) {
    await this.stop(serviceName);
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    switch(serviceName) {
      case 'mariadb':
        return this.startMariaDB();
      case 'redis':
        return this.startRedis();
      case 'frappe':
        return this.startFrappe();
    }
  }

  async restartAll() {
    await this.stopAll();
    await new Promise(resolve => setTimeout(resolve, 2000));
    return this.startAll();
  }

  getStatus() {
    return { ...this.status };
  }

  getBenchPath() {
    return this.benchPath;
  }

  async createBackup() {
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    const backupPath = path.join(this.dataPath, 'backups', `backup-${timestamp}`);
    
    try {
      // Execute bench backup command
      const { execSync } = require('child_process');
      const command = `"${this.pythonPath}" -m bench --site all backup --backup-path "${backupPath}"`;
      
      execSync(command, { cwd: this.benchPath });
      
      return { success: true, path: backupPath };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }
}

module.exports = ServiceManager;
