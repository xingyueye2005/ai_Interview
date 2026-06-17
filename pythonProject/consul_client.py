#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Consul 服务发现客户端
"""

import consul
import time
import atexit
from typing import Optional
from config import Config


class ConsulClient:
    """Consul 客户端"""

    _instance: Optional['ConsulClient'] = None
    _client: Optional[consul.Consul] = None
    _service_id: Optional[str] = None
    _registered: bool = False

    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """初始化"""
        if not hasattr(self, '_initialized'):
            self._initialized = False

    def connect(self) -> bool:
        """连接 Consul"""
        if not Config.CONSUL_ENABLED:
            print("ℹ️  Consul 已禁用")
            return False

        try:
            print(f"🔌 正在连接 Consul: {Config.CONSUL_HOST}:{Config.CONSUL_PORT}")
            self._client = consul.Consul(
                host=Config.CONSUL_HOST,
                port=Config.CONSUL_PORT
            )
            print("✅ Consul 连接成功！")
            return True
        except Exception as e:
            print(f"❌ Consul 连接失败: {e}")
            return False

    def register_service(self) -> bool:
        """注册服务到 Consul"""
        if not Config.CONSUL_ENABLED:
            return False

        if not self._client:
            if not self.connect():
                return False

        try:
            self._service_id = f"{Config.API_NAME}-{int(time.time())}"
            service = {
                'Name': Config.API_NAME,
                'ID': self._service_id,
                'Address': 'localhost',
                'Port': Config.API_PORT,
                'Tags': ['backend', 'fastapi', 'ai-interview'],
                'Meta': {
                    'version': Config.API_VERSION,
                    'environment': 'development',
                    'description': 'AI 模拟面试系统后端'
                },
                'Check': {
                    'HTTP': f'http://localhost:{Config.API_PORT}/health',
                    'Interval': '10s',
                    'Timeout': '3s',
                    'DeregisterCriticalServiceAfter': '1m'
                }
            }

            self._client.agent.service.register(**service)
            self._registered = True
            print("✅ 服务已成功注册到 Consul！")
            print(f"📍 服务名: {Config.API_NAME}")
            print(f"📍 端口: {Config.API_PORT}")
            print(f"📍 健康检查: http://localhost:{Config.API_PORT}/health")
            print(f"📍 Consul UI: http://{Config.CONSUL_HOST}:{Config.CONSUL_PORT}")
            return True
        except Exception as e:
            print(f"❌ 服务注册失败: {e}")
            return False

    def deregister_service(self) -> bool:
        """从 Consul 注销服务"""
        if not self._registered or not self._service_id or not self._client:
            return False

        try:
            self._client.agent.service.deregister(self._service_id)
            print("👋 服务已从 Consul 注销")
            self._registered = False
            return True
        except Exception as e:
            print(f"❌ 服务注销失败: {e}")
            return False


# 全局实例
consul_client = ConsulClient()


def init_consul():
    """初始化 Consul"""
    print("🚀 初始化 Consul 服务发现...")
    success = consul_client.register_service()
    if success:
        print("✅ Consul 初始化完成！")
        # 注册退出时自动注销
        atexit.register(consul_client.deregister_service)
    else:
        print("⚠️  Consul 初始化失败，但应用将继续运行")
    return success


def shutdown_consul():
    """关闭 Consul 连接"""
    consul_client.deregister_service()
