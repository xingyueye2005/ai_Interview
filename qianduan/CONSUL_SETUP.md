# Consul 服务发现集成指南

## 概述

现在前端项目已集成 Consul 服务发现！启动 `npm run dev` 时，服务会自动注册到 Consul。

## 快速开始

### 1. 安装并启动 Consul

```powershell
# 安装（Windows）
choco install consul

# 或从官网下载
# https://developer.hashicorp.com/consul/downloads

# 启动开发模式
consul agent -dev
```

### 2. 启动前端（含自动注册）

```powershell
cd d:\liemian\qianduan
npm run dev
```

### 3. 完成！

服务会自动注册，你可以在 Consul UI 查看：
- **Consul UI**: http://localhost:8500
- **健康检查**: http://localhost:5173/health

## 功能特性

### ✅ 自动注册
- 启动 `npm run dev` 时自动注册服务
- 服务名: `ai-interview-frontend`
- 地址: `localhost:5173`

### ✅ 健康检查
- `/health` - 主健康检查端点
- `/health/live` - 存活检查
- `/health/ready` - 就绪检查
- `/api/service-discovery` - 服务信息

### ✅ 优雅关闭
- Ctrl+C 时自动从 Consul 注销
- 健康检查失败时自动移除

### ✅ 降级模式
- 如果 Consul 未运行，会显示警告但继续启动
- 也可以使用 `npm run dev:no-consul` 完全跳过 Consul

## 健康检查端点

### 获取健康状态

```powershell
# 主健康检查
curl http://localhost:5173/health

# 存活检查
curl http://localhost:5173/health/live

# 就绪检查
curl http://localhost:5173/health/ready

# 服务信息
curl http://localhost:5173/api/service-discovery
```

### 响应示例

```json
{
  "status": "pass",
  "version": "1.0.0",
  "service": "ai-interview-frontend",
  "timestamp": "2024-05-09T08:30:00.000Z",
  "checks": {
    "service": "healthy",
    "dependencies": "ok"
  }
}
```

## 查看 Consul 服务

打开浏览器访问: http://localhost:8500

你会看到:
- 已注册的 `ai-interview-frontend` 服务
- 健康检查状态
- 节点和服务信息

## Consul 服务管理

### 查看服务列表（API）

```powershell
# 所有服务
curl http://localhost:8500/v1/catalog/services

# 前端服务详情
curl http://localhost:8500/v1/health/service/ai-interview-frontend
```

### 手动注销服务

```powershell
curl -X PUT http://localhost:8500/v1/agent/service/deregister/ai-interview-frontend-xxx
```

## 配置选项

在 `vite.config.ts` 中可以配置：

```typescript
vitePluginConsul({
  consulHost: 'localhost',        // Consul 地址
  consulPort: 8500,               // Consul 端口
  serviceName: 'ai-interview-frontend',  // 服务名
  servicePort: 5173,              // 服务端口
  enableHealthCheckServer: true   // 是否启用独立健康检查
})
```

## 故障排查

### 问题: 连接 Consul 失败

**症状**
```
❌ 服务注册失败: 连接 Consul 失败: connect ECONNREFUSED 127.0.0.1:8500
```

**解决**
```powershell
# 启动 Consul
consul agent -dev

# 或使用不包含 Consul 的模式
npm run dev:no-consul
```

### 问题: 健康检查失败

**症状**
服务在 Consul 中显示为 `critical`

**解决**
- 检查前端服务是否在 5173 端口运行
- 访问 http://localhost:5173/health 验证
- 检查防火墙设置

### 问题: 端口被占用

**症状**
端口 5173 或 5174 被占用

**解决**
- 修改 `vite.config.ts` 中的端口
- 或使用 `npm run dev:no-consul`

## 目录结构

```
qianduan/
├── scripts/
│   └── consul.js              # Consul 客户端模块
├── vite-plugin-consul.js      # Vite Consul 插件
├── vite.config.ts             # 主配置（含 Consul）
├── vite.config.no-consul.ts   # 备用配置（无 Consul）
├── CONSUL_SETUP.md            # 本文档
└── package.json
```

## 脚本说明

| 命令 | 说明 |
|------|------|
| `npm run dev` | 启动 + 自动注册到 Consul |
| `npm run dev:no-consul` | 仅启动，跳过 Consul |
| `npm run build` | 构建生产版本 |
| `npm run preview` | 预览构建结果 |

## 生产部署

对于生产环境，建议：

1. 使用 Consul 集群而不是单节点开发模式
2. 配置适当的健康检查和超时
3. 使用服务发现进行负载均衡
4. 配置访问控制和安全策略

详细说明请参考 [Consul 官方文档](https://developer.hashicorp.com/consul/docs)
