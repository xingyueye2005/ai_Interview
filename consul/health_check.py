#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
健康检查服务 - 为前端提供健康检测端点
"""

from flask import Flask, jsonify
import time
from datetime import datetime
import os

app = Flask(__name__)

# 服务健康状态
service_status = {
    'status': 'healthy',
    'start_time': datetime.now().isoformat(),
    'version': '1.0.0',
    'service_name': 'ai-interview-frontend'
}

@app.route('/health', methods=['GET'])
def health_check():
    """
    健康检查端点
    Consul 会定期调用此接口检查服务健康状态
    """
    return jsonify({
        'status': 'pass',
        'version': service_status['version'],
        'service': service_status['service_name'],
        'timestamp': datetime.now().isoformat(),
        'uptime': (datetime.now() - datetime.fromisoformat(service_status['start_time'])).total_seconds(),
        'checks': {
            'service': 'healthy',
            'dependencies': 'ok'
        }
    })

@app.route('/health/live', methods=['GET'])
def liveness_check():
    """
    存活检查
    """
    return jsonify({'status': 'alive', 'timestamp': datetime.now().isoformat()})

@app.route('/health/ready', methods=['GET'])
def readiness_check():
    """
    就绪检查
    """
    return jsonify({
        'status': 'ready',
        'timestamp': datetime.now().isoformat(),
        'components': {
            'frontend': 'ready',
            'static_files': 'ready'
        }
    })

@app.route('/api/service-discovery', methods=['GET'])
def service_discovery_info():
    """
    服务发现信息
    """
    return jsonify({
        'service': service_status['service_name'],
        'version': service_status['version'],
        'consul': {
            'enabled': True,
            'health_check': '/health'
        },
        'metadata': {
            'environment': os.getenv('ENVIRONMENT', 'development'),
            'region': os.getenv('REGION', 'local')
        }
    })

def start_health_check_server(port=5173):
    """
    启动健康检查服务器
    """
    print("=" * 60)
    print("🏥 健康检查服务启动中...")
    print("=" * 60)
    print(f"✅ 服务名: {service_status['service_name']}")
    print(f"✅ 版本: {service_status['version']}")
    print(f"✅ 端口: {port}")
    print(f"✅ 健康检查端点: http://localhost:{port}/health")
    print(f"✅ 服务发现端点: http://localhost:{port}/api/service-discovery")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=port, debug=False)


if __name__ == '__main__':
    start_health_check_server()

