/**
 * Consul 服务发现模块 - CommonJS 版本
 * 用于与 Vite 插件兼容
 */

const http = require('http');
const https = require('https');

class ConsulServiceDiscovery {
  constructor(options = {}) {
    this.host = options.host || 'localhost';
    this.port = options.port || 8500;
    this.secure = options.secure || false;
    this.serviceId = null;
    this.httpModule = this.secure ? https : http;
  }

  async register(serviceConfig) {
    const service = {
      Name: serviceConfig.name || 'ai-interview-frontend',
      ID: serviceConfig.id || `ai-interview-frontend-${Date.now()}`,
      Address: serviceConfig.address || 'localhost',
      Port: serviceConfig.port || 5173,
      Tags: serviceConfig.tags || ['frontend', 'vue3', 'vite', 'development'],
      Meta: serviceConfig.meta || {
        version: '1.0.0',
        environment: 'development',
        description: 'AI 模拟面试系统前端'
      }
    };

    if (serviceConfig.healthCheck) {
      service.Check = {
        HTTP: serviceConfig.healthCheck.url || `http://localhost:${service.Port}/health`,
        Interval: serviceConfig.healthCheck.interval || '10s',
        Timeout: serviceConfig.healthCheck.timeout || '3s',
        DeregisterCriticalServiceAfter: serviceConfig.healthCheck.deregisterAfter || '1m'
      };
    }

    this.serviceId = service.ID;

    try {
      await this._request('PUT', '/v1/agent/service/register', service);
      console.log(`✅ 服务已注册: ${service.Name} (${service.ID}) - ${service.Address}:${service.Port}`);
      return service;
    } catch (error) {
      console.error('❌ 服务注册失败:', error.message);
      throw error;
    }
  }

  async deregister() {
    if (!this.serviceId) {
      console.warn('⚠️  没有服务需要注销');
      return;
    }

    try {
      await this._request('PUT', `/v1/agent/service/deregister/${this.serviceId}`);
      console.log(`✅ 服务已注销: ${this.serviceId}`);
    } catch (error) {
      console.error('❌ 服务注销失败:', error.message);
      throw error;
    }
  }

  _request(method, path, data = null) {
    return new Promise((resolve, reject) => {
      const options = {
        hostname: this.host,
        port: this.port,
        path: path,
        method: method,
        headers: {
          'Content-Type': 'application/json'
        }
      };

      const req = this.httpModule.request(options, (res) => {
        let body = '';
        res.on('data', (chunk) => body += chunk);
        res.on('end', () => {
          try {
            if (res.statusCode >= 200 && res.statusCode < 300) {
              resolve(body ? JSON.parse(body) : {});
            } else {
              reject(new Error(`Consul API 错误: ${res.statusCode} ${body}`));
            }
          } catch (e) {
            resolve(body);
          }
        });
      });

      req.on('error', (e) => {
        reject(new Error(`连接 Consul 失败: ${e.message}`));
      });

      if (data) {
        req.write(JSON.stringify(data));
      }
      req.end();
    });
  }
}

function createHealthCheckServer(port = 5174) {
  const server = http.createServer((req, res) => {
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Content-Type', 'application/json');

    if (req.url === '/health') {
      res.writeHead(200);
      res.end(JSON.stringify({
        status: 'pass',
        version: '1.0.0',
        service: 'ai-interview-frontend',
        timestamp: new Date().toISOString(),
        checks: { service: 'healthy', dependencies: 'ok' }
      }));
    } else {
      res.writeHead(404);
      res.end(JSON.stringify({ error: 'Not Found' }));
    }
  });

  return server;
}

module.exports = { ConsulServiceDiscovery, createHealthCheckServer };
