#!/usr/bin/env node
/**
 * 自动启动脚本：先注册 Consul，再启动 Vite
 */

const { spawn } = require('child_process');
const path = require('path');

console.log('\n🚀 ========================================');
console.log('🚀 AI 模拟面试系统 - 启动中...');
console.log('🚀 ========================================\n');

// 第一步：尝试注册到 Consul
console.log('📡 尝试注册服务到 Consul...\n');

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
          reject(new Error(`Consul API 错误: ${res.statusCode}`));
        }
      });
    });

    req.on('error', (e) => {
      reject(e);
    });

    if (data) {
      req.write(JSON.stringify(data));
    }
    req.end();
  });
}

async function registerService() {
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
    console.log('✅ ========================================');
    console.log('✅ 服务已成功注册到 Consul!');
    console.log('✅ ========================================');
    console.log('📍 服务名: ai-interview-frontend');
    console.log('📍 端口: 5173');
    console.log('📍 健康检查: http://localhost:5173/health');
    console.log('📍 Consul UI: http://localhost:8500\n');
    return true;
  } catch (error) {
    console.log('⚠️ ========================================');
    console.log('⚠️ Consul 不可用，跳过服务注册');
    console.log('⚠️ ========================================');
    console.log('💡 提示: 如果需要使用 Consul，请先运行: consul agent -dev\n');
    return false;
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
    // 忽略错误
  }
}

// 优雅退出
process.on('SIGINT', async () => {
  await deregisterService();
  process.exit(0);
});

process.on('SIGTERM', async () => {
  await deregisterService();
  process.exit(0);
});

// 主流程
async function main() {
  // 先尝试注册
  await registerService();

  // 然后启动 Vite
  console.log('⚡ 启动 Vite 开发服务器...\n');
  
  const vite = spawn('npx', ['vite'], {
    cwd: path.join(__dirname, '..'),
    stdio: 'inherit',
    shell: true
  });

  vite.on('exit', async (code) => {
    await deregisterService();
    process.exit(code);
  });
}

main();
