#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Consul 服务发现和健康检测模块
用于前端服务的服务注册、发现和健康检查
"""

import consul
import time
import requests
from typing import Dict, List, Optional
import json
from datetime import datetime
import sys
import os

# 添加当前目录到路径，以便导入config模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from config import Config
except ImportError:
    print("⚠️  无法导入 config.py，使用默认配置")
    class Config:
        CONSUL_HOST = 'localhost'
        CONSUL_PORT = 8500
        FRONTEND_SERVICE_NAME = 'ai-interview-frontend'
        FRONTEND_HOST = 'localhost'
        FRONTEND_PORT = 5173
        ENVIRONMENT = 'development'
        HEALTH_CHECK_INTERVAL = '10s'
        HEALTH_CHECK_TIMEOUT = '3s'
        DEREGISTER_AFTER = '1m'
        
        @classmethod
        def get_health_check_url(cls):
            return f'http://{cls.FRONTEND_HOST}:{cls.FRONTEND_PORT}/health'
        
        @classmethod
        def get_service_id(cls):
            return f'{cls.FRONTEND_SERVICE_NAME}-{int(time.time())}'
        
        @classmethod
        def get_tags(cls):
            return ['frontend', 'vue3', 'vite', cls.ENVIRONMENT]
        
        @classmethod
        def get_meta(cls):
            return {
                'version': '1.0.0',
                'environment': cls.ENVIRONMENT,
                'description': 'AI 模拟面试系统前端'
            }


class ConsulServiceDiscovery:
    def __init__(self, host=Config.CONSUL_HOST, port=Config.CONSUL_PORT):
        self.host = host
        self.port = port
        try:
            self.client = consul.Consul(host=host, port=port)
            print(f"✅ 成功连接到 Consul: {host}:{port}")
        except Exception as e:
            print(f"❌ 连接 Consul 失败: {e}")
            self.client = None

    def register_service(
        self,
        service_name: str,
        service_id: str,
        address: str,
        port: int,
        tags: Optional[List[str]] = None,
        meta: Optional[Dict] = None,
        health_check_url: Optional[str] = None,
        health_check_interval: str = '10s',
        health_check_timeout: str = '5s'
    ):
        """
        注册服务到 Consul
        """
        if self.client is None:
            print("❌ Consul 客户端未连接")
            return False

        tags = tags or Config.get_tags()
        meta = meta or Config.get_meta()

        service = {
            'Name': service_name,
            'ID': service_id,
            'Address': address,
            'Port': port,
            'Tags': tags,
            'Meta': meta
        }

        if health_check_url:
            service['Check'] = {
                'HTTP': health_check_url,
                'Interval': health_check_interval,
                'Timeout': health_check_timeout,
                'DeregisterCriticalServiceAfter': Config.DEREGISTER_AFTER
            }

        try:
            self.client.agent.service.register(**service)
            print(f"✅ 服务已注册: {service_name} ({service_id}) - {address}:{port}")
            return True
        except Exception as e:
            print(f"❌ 服务注册失败: {e}")
            return False

    def deregister_service(self, service_id: str):
        """
        注销服务
        """
        if self.client is None:
            return False

        try:
            self.client.agent.service.deregister(service_id)
            print(f"✅ 服务已注销: {service_id}")
            return True
        except Exception as e:
            print(f"❌ 服务注销失败: {e}")
            return False

    def discover_service(self, service_name: str, tag: Optional[str] = None) -> List[Dict]:
        """
        发现服务
        """
        if self.client is None:
            return []

        try:
            index, services = self.client.health.service(service_name, tag=tag, passing=True)
            return services
        except Exception as e:
            print(f"❌ 服务发现失败: {e}")
            return []

    def get_all_services(self) -> Dict:
        """
        获取所有服务
        """
        if self.client is None:
            return {}

        try:
            index, services = self.client.catalog.services()
            return services
        except Exception as e:
            print(f"❌ 获取服务列表失败: {e}")
            return {}

    def check_health(self, service_name: str) -> Dict:
        """
        检查服务健康状态
        """
        if self.client is None:
            return {}

        try:
            index, checks = self.client.health.service(service_name, passing=True)
            return {
                'service': service_name,
                'healthy_instances': len(checks),
                'checks': checks
            }
        except Exception as e:
            print(f"❌ 健康检查失败: {e}")
            return {}


def register_frontend_service():
    """
    注册前端服务
    """
    service_discovery = ConsulServiceDiscovery()

    service_name = Config.FRONTEND_SERVICE_NAME
    service_id = Config.get_service_id()
    address = Config.FRONTEND_HOST
    port = Config.FRONTEND_PORT
    health_check_url = Config.get_health_check_url()

    service_discovery.register_service(
        service_name=service_name,
        service_id=service_id,
        address=address,
        port=port,
        tags=Config.get_tags(),
        meta=Config.get_meta(),
        health_check_url=health_check_url,
        health_check_interval=Config.HEALTH_CHECK_INTERVAL,
        health_check_timeout=Config.HEALTH_CHECK_TIMEOUT
    )

    return service_discovery, service_id


if __name__ == '__main__':
    print("=" * 60)
    print("🤖 Consul 服务发现 - AI 模拟面试系统前端")
    print("=" * 60)
    
    service_discovery, service_id = register_frontend_service()
    
    try:
        while True:
            print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')] 健康状态检查...")
            health = service_discovery.check_health(Config.FRONTEND_SERVICE_NAME)
            if health:
                print(f"✅ 健康实例数量: {health.get('healthy_instances', 0)}")
            
            services = service_discovery.get_all_services()
            print(f"📋 所有服务: {list(services.keys())}")
            
            time.sleep(30)
    except KeyboardInterrupt:
        print("\n👋 正在注销服务...")
        service_discovery.deregister_service(service_id)
        print("✅ 完成!")

