#!/usr/bin/env node
/**
 * 独立的 Consul 服务注册脚本
 */

const http = require('http');

let serviceId = null;
let isRegistered = false;

function consulRequest(method, path, data) {
  return new Promise((resolve, reject) => {
    const options = {
      hostname: 'localhost',
      port: 8500,
      path: path,
      method: method,
      headers: { 'Content-Type': 'application/json' }
    };

    const req = http.request(options, (res) => {
      let body = '';
      res.on('data', (chunk) => body += chunk);
      res.on('end', () => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          try {
            resolve(body ? JSON.parse(body) : {});
          } catch {
            resolve(body);
          }
        } else {
          reject(new Error(`Consul API 错误: ${res.statusCode} ${body}`));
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

async function registerService() {
  console.log('\n🤖 ========================================');
  console.log('🤖 注册服务到 Consul...');
  console.log('🤖 ========================================\n');

  serviceId = `ai-interview-frontend-${Date.now()}`;
  const service = {
    Name: 'ai-interview-frontend',
    ID: serviceId,
    Address: 'localhost',
    Port: 5173,
    Tags: ['frontend', 'vue3', 'vite', 'development'],
    Meta: {
      version: '1.0.0',
      environment: 'development',
      description: 'AI 模拟面试系统前端'
    },
    Check: {
      HTTP: 'http://localhost:5173/health',
      Interval: '10s',
      Timeout: '3s',
      DeregisterCriticalServiceAfter: '1m'
    }
  };

  try {
    await consulRequest('PUT', '/v1/agent/service/register', service);
    isRegistered = true;
    console.log('\n✅ ========================================');
    console.log('✅ 服务已成功注册到 Consul!');
    console.log('✅ ========================================');
    console.log('📍 服务名: ai-interview-frontend');
    console.log('📍 端口: 5173');
    console.log('📍 健康检查: http://localhost:5173/health');
    console.log('📍 Consul UI: http://localhost:8500\n');
  } catch (error) {
    console.error('❌ 服务注册失败:', error.message);
    console.log('💡 提示: 请确保 Consul 正在运行');
    console.log('💡 启动命令: consul agent -dev\n');
  }
}

async function deregisterService() {
  if (!isRegistered || !serviceId) {
    return;
  }

  try {
    await consulRequest('PUT', `/v1/agent/service/deregister/${serviceId}`);
    console.log('\n👋 服务已从 Consul 注销');
  } catch (error) {
    console.error('❌ 注销服务失败:', error.message);
  }
}

process.on('SIGINT', async () => {
  await deregisterService();
  process.exit(0);
});

process.on('SIGTERM', async () => {
  await deregisterService();
  process.exit(0);
});

registerService();
