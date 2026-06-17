#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 模拟面试系统 - FastAPI 后端
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import Config
from redis_client import redis_client, init_redis
from consul_client import init_consul, shutdown_consul
from agent import agent_router  # AI 模拟面试 agent
import uvicorn
import signal
import sys
import atexit

app = FastAPI(
    title=Config.API_NAME,
    version=Config.API_VERSION,
    description="AI 模拟面试系统后端 API"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载 agent 路由（访问路径前缀：/agent）
app.include_router(agent_router)


@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    print("\n" + "=" * 60)
    print("🚀 " + Config.API_NAME)
    print("=" * 60)

    # 初始化 Redis
    init_redis()

    # 初始化 Consul
    init_consul()

    print("=" * 60)
    print("✅ 应用启动完成！")
    print("📍 API 文档: http://localhost:8000/docs")
    print("=" * 60 + "\n")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时的清理"""
    print("\n👋 应用正在关闭...")
    shutdown_consul()
    print("✅ 应用已关闭")


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": Config.API_NAME,
        "version": Config.API_VERSION,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查 - Consul 使用"""
    return {
        "status": "pass",
        "version": Config.API_VERSION,
        "service": Config.API_NAME,
        "timestamp": "ok"
    }


@app.get("/health/live")
async def liveness_check():
    """存活检查"""
    return {
        "status": "alive"
    }


@app.get("/health/ready")
async def readiness_check():
    """就绪检查"""
    return {
        "status": "ready",
        "components": {
            "redis": "ready",
            "api": "ready"
        }
    }


@app.get("/api/service-discovery")
async def service_discovery():
    """服务发现信息"""
    return {
        "service": Config.API_NAME,
        "version": Config.API_VERSION,
        "consul": {
            "enabled": Config.CONSUL_ENABLED,
            "health_check": "/health"
        },
        "meta": {
            "environment": "development",
            "region": "local"
        }
    }


# API 端点：Redis 操作示例
@app.post("/api/redis/set")
async def set_key(key: str, value: str, expire: int = None):
    """设置 Redis 键值"""
    success = redis_client.set(key, value, expire)
    return {
        "success": success,
        "key": key,
        "message": "Set successfully" if success else "Set failed"
    }


@app.get("/api/redis/get/{key}")
async def get_key(key: str):
    """获取 Redis 值"""
    value = redis_client.get(key)
    return {
        "key": key,
        "value": value
    }


@app.delete("/api/redis/delete/{key}")
async def delete_key(key: str):
    """删除 Redis 键"""
    success = redis_client.delete(key)
    return {
        "success": success,
        "key": key
    }


@app.get("/api/redis/ping")
async def ping_redis():
    """Redis 健康检查"""
    try:
        client = redis_client.get_client()
        if client:
            client.ping()
            return {"status": "success", "message": "Redis is connected"}
        return {"status": "error", "message": "Redis client not available"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def handle_exit(signum, frame):
    """处理退出信号"""
    print("\n👋 收到退出信号")
    shutdown_consul()
    sys.exit(0)


# 注册信号处理
signal.signal(signal.SIGINT, handle_exit)
signal.signal(signal.SIGTERM, handle_exit)

# 注册退出时的清理
atexit.register(shutdown_consul)

if __name__ == "__main__":
    print(f"\n🚀 启动 {Config.API_NAME}...")
    print(f"📍 服务端口: {Config.API_PORT}")
    uvicorn.run(
        "main:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True
    )
