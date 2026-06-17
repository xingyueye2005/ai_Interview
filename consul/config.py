#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块
"""

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """应用配置"""
    
    # Consul 配置
    CONSUL_HOST = os.getenv('CONSUL_HOST', 'localhost')
    CONSUL_PORT = int(os.getenv('CONSUL_PORT', 8500))
    
    # 前端服务配置
    FRONTEND_SERVICE_NAME = os.getenv('FRONTEND_SERVICE_NAME', 'ai-interview-frontend')
    FRONTEND_HOST = os.getenv('FRONTEND_HOST', 'localhost')
    FRONTEND_PORT = int(os.getenv('FRONTEND_PORT', 5173))
    
    # 环境配置
    ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')
    REGION = os.getenv('REGION', 'local')
    
    # 健康检查配置
    HEALTH_CHECK_INTERVAL = os.getenv('HEALTH_CHECK_INTERVAL', '10s')
    HEALTH_CHECK_TIMEOUT = os.getenv('HEALTH_CHECK_TIMEOUT', '3s')
    DEREGISTER_AFTER = os.getenv('DEREGISTER_AFTER', '1m')
    
    @classmethod
    def get_health_check_url(cls):
        """获取健康检查URL"""
        return f'http://{cls.FRONTEND_HOST}:{cls.FRONTEND_PORT}/health'
    
    @classmethod
    def get_service_id(cls):
        """生成服务ID"""
        import time
        return f'{cls.FRONTEND_SERVICE_NAME}-{int(time.time())}'
    
    @classmethod
    def get_tags(cls):
        """获取服务标签"""
        return ['frontend', 'vue3', 'vite', cls.ENVIRONMENT]
    
    @classmethod
    def get_meta(cls):
        """获取服务元数据"""
        return {
            'version': '1.0.0',
            'environment': cls.ENVIRONMENT,
            'region': cls.REGION,
            'description': 'AI 模拟面试系统前端'
        }

