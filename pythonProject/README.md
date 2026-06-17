# AI 模拟面试系统 - FastAPI 后端

## 📋 项目简介

基于 FastAPI 的 AI 模拟面试系统后端。

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`，根据需要修改配置：

```bash
cp .env.example .env
```

### 3. 启动服务

```bash
python main.py
```

或者使用 uvicorn 直接启动：

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问服务

- API 文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health
- 服务发现: http://localhost:8000/api/service-discovery

---

## 🏗️ 项目结构

```
pythonProject/
├── .env                    # 环境变量配置
├── .env.example            # 环境变量示例
├── config.py               # 配置管理
├── consul_client.py        # Consul 服务发现
├── redis_client.py         # Redis 客户端
├── main.py                # 主程序入口
├── requirements.txt        # 依赖包
└── README.md              # 本文档
```

---

## ⚙️ 功能特性

- ✅ FastAPI 框架
- ✅ Redis 连接
- ✅ Consul 服务发现（自动注册）
- ✅ 健康检查端点
- ✅ CORS 支持
- ✅ 优雅退出

---

## 🔧 配置说明

### Redis 配置

在 `.env` 文件中配置：

```env
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_PASSWORD=jiangxingyu2005
REDIS_DB=1
```

### Consul 配置

```env
CONSUL_HOST=localhost
CONSUL_PORT=8500
CONSUL_ENABLED=true
```

---

## 📡 API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 根路径 |
| `/health` | GET | 健康检查 |
| `/health/live` | GET | 存活检查 |
| `/health/ready` | GET | 就绪检查 |
| `/api/service-discovery` | GET | 服务发现信息 |
| `/api/redis/set` | POST | 设置 Redis 键值 |
| `/api/redis/get/{key}` | GET | 获取 Redis 值 |
| `/api/redis/delete/{key}` | DELETE | 删除 Redis 键 |
| `/api/redis/ping` | GET | Redis 健康检查 |

---

## 🚀 启动说明

### 自动服务发现

启动后会自动尝试：

1. 连接 Redis
2. 连接并注册到 Consul（如果启用）
3. 启动 API 服务

关闭时自动从 Consul 注销

### Consul UI

访问 http://localhost:8500 查看服务状态

---

## 📝 Redis 测试

```bash
# 测试 Redis 连接
curl http://localhost:8000/api/redis/ping

# 设置值
curl -X POST "http://localhost:8000/api/redis/set?key=test&value=hello"

# 获取值
curl http://localhost:8000/api/redis/get/test
```
