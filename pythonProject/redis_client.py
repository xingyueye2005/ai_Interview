#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redis 客户端
"""

import redis
from typing import Optional
from config import Config


class RedisClient:
    """Redis 客户端管理"""

    _instance: Optional['RedisClient'] = None
    _client: Optional[redis.Redis] = None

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
        """连接 Redis"""
        try:
            print(f"🔌 正在连接 Redis: {Config.REDIS_HOST}:{Config.REDIS_PORT}/{Config.REDIS_DB}")
            self._client = redis.Redis(
                host=Config.REDIS_HOST,
                port=Config.REDIS_PORT,
                password=Config.REDIS_PASSWORD if Config.REDIS_PASSWORD else None,
                db=Config.REDIS_DB,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
            )
            # 测试连接
            self._client.ping()
            print("✅ Redis 连接成功！")
            return True
        except Exception as e:
            print(f"❌ Redis 连接失败: {e}")
            return False

    def get_client(self) -> Optional[redis.Redis]:
        """获取 Redis 客户端"""
        if not self._client:
            if not self.connect():
                return None
        return self._client

    def set(self, key: str, value: str, expire: Optional[int] = None) -> bool:
        """设置键值"""
        try:
            client = self.get_client()
            if client:
                if expire:
                    client.setex(key, expire, value)
                else:
                    client.set(key, value)
                return True
            return False
        except Exception as e:
            print(f"❌ Redis set 失败: {e}")
            return False

    def get(self, key: str) -> Optional[str]:
        """获取值"""
        try:
            client = self.get_client()
            if client:
                return client.get(key)
            return None
        except Exception as e:
            print(f"❌ Redis get 失败: {e}")
            return None

    def delete(self, key: str) -> bool:
        """删除键"""
        try:
            client = self.get_client()
            if client:
                client.delete(key)
                return True
            return False
        except Exception as e:
            print(f"❌ Redis delete 失败: {e}")
            return False

    def exists(self, key: str) -> bool:
        """检查键是否存在"""
        try:
            client = self.get_client()
            if client:
                return bool(client.exists(key))
            return False
        except Exception as e:
            print(f"❌ Redis exists 失败: {e}")
            return False

    def flushdb(self) -> bool:
        """清空当前数据库"""
        try:
            client = self.get_client()
            if client:
                client.flushdb()
                return True
            return False
        except Exception as e:
            print(f"❌ Redis flushdb 失败: {e}")
            return False


# 全局实例
redis_client = RedisClient()


def init_redis():
    """初始化 Redis 连接"""
    print("🚀 初始化 Redis 连接...")
    success = redis_client.connect()
    if success:
        print("✅ Redis 初始化完成！")
    else:
        print("⚠️  Redis 初始化失败，但应用将继续运行")
    return success
