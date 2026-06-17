# Consul 服务发现与健康检测

为 AI 模拟面试系统前端提供服务发现和健康检测功能。

## 📁 目录结构

```
consul/
├── requirements.txt          # Python 依赖
├── config.py                # 配置管理
├── service_discovery.py     # 服务发现主模块
├── health_check.py          # 健康检查服务
├── start.bat                # Windows 启动脚本
└── .env.example            # 环境变量模板
```

## 🚀 快速开始

### 前置要求

1. **Consul 服务器** - 确保 Consul 已安装并运行
2. **Python 3.8+** - 确保 Python 已安装

#### 安装 Consul (Windows)

```powershell
# 使用 Chocolatey
choco install consul

# 或从官网下载
# https://developer.hashicorp.com/consul/downloads
```

#### 启动 Consul

```powershell
# 开发模式启动
consul agent -dev
```

### 启动服务

#### 方法1: 使用启动脚本 (Windows)

```powershell
cd d:\liemian\consul
start.bat
```

#### 方法2: 手动启动

```powershell
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活虚拟环境
venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 复制环境变量配置
copy .env.example .env

# 5. 启动健康检查服务
python health_check.py

# 6. 在另一个终端启动服务发现
python service_discovery.py
```

## 🌐 API 端点

### 健康检查端点

| 端点 | 方法 | 描述 |
|------|------|------|
| `/health` | GET | 主健康检查 (Consul 使用) |
| `/health/live` | GET | 存活检查 |
| `/health/ready` | GET | 就绪检查 |
| `/api/service-discovery` | GET | 服务发现信息 |

## 📊 服务信息

### 服务元数据

```json
{
  "service_name": "ai-interview-frontend",
  "version": "1.0.0",
  "tags": ["frontend", "vue3", "vite", "development"],
  "meta": {
    "version": "1.0.0",
    "environment": "development",
    "description": "AI 模拟面试系统前端"
  }
}
```

### 健康检查配置

- **检查间隔**: 10秒
- **超时时间**: 3秒
- **自动注销**: 1分钟 (当服务不健康时)

## 🔧 配置说明

### 环境变量

复制 `.env.example` 为 `.env` 并根据需要修改：

```bash
# Consul 配置
CONSUL_HOST=localhost
CONSUL_PORT=8500

# 前端服务配置
FRONTEND_SERVICE_NAME=ai-interview-frontend
FRONTEND_HOST=localhost
FRONTEND_PORT=5173

# 环境配置
ENVIRONMENT=development
REGION=local

# 健康检查配置
HEALTH_CHECK_INTERVAL=10s
HEALTH_CHECK_TIMEOUT=3s
DEREGISTER_AFTER=1m
```

## 🖥️ Consul UI

启动后，可以在浏览器中访问 Consul UI：

```
http://localhost:8500
```

在 UI 中可以查看：
- 已注册的服务
- 健康检查状态
- 服务发现信息
- 节点信息

## 📋 使用流程

1. **启动 Consul 服务器**
2. **启动健康检查服务** (`health_check.py`)
3. **启动服务发现** (`service_discovery.py`)
4. **启动前端应用** (在 `qianduan` 目录中 `npm run dev`)
5. **访问 Consul UI** 查看服务状态

## 🔍 验证服务

### 检查健康状态

```powershell
# 直接调用健康检查端点
curl http://localhost:5173/health
```

### 通过 Consul 查看

```powershell
# 查看所有服务
curl http://localhost:8500/v1/catalog/services

# 查看特定服务健康状态
curl http://localhost:8500/v1/health/service/ai-interview-frontend
```

## 🛠️ 功能特性

- ✅ **服务注册与发现** - 自动注册前端服务到 Consul
- ✅ **健康检查** - HTTP 健康检查端点，自动检测服务状态
- ✅ **自动注销** - 不健康服务自动从注册中心移除
- ✅ **配置管理** - 支持环境变量配置
- ✅ **优雅关闭** - 支持 Ctrl+C 优雅注销服务

## 📝 注意事项

1. 确保 Consul 服务在启动前已运行
2. 前端应用和健康检查服务使用相同端口 (5173)
3. 健康检查服务需要先于服务发现启动
4. 生产环境建议使用非开发模式的 Consul

## 🐛 故障排查

### 问题: 无法连接到 Consul

**解决方案**: 确保 Consul 已在 localhost:8500 运行

### 问题: 健康检查失败

**解决方案**: 检查健康检查服务是否正常运行，访问 http://localhost:5173/health

### 问题: 服务没有显示在 Consul UI

**解决方案**: 检查服务注册日志，确认没有错误信息

## 🔄 与前端集成

前端可以通过 Consul API 发现其他服务：

```javascript
// 前端中调用 Consul 服务发现的示例
async function discoverService(serviceName) {
  const response = await fetch(`http://localhost:8500/v1/health/service/${serviceName}`);
  const services = await response.json();
  return services;
}
```

