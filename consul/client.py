#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
服务发现客户端示例
演示如何从 Consul 发现服务
"""

import consul
import requests
import json
from typing import Dict, List, Optional

class ConsulClient:
    """Consul 客户端封装"""
    
    def __init__(self, host='localhost', port=8500):
        self.host = host
        self.port = port
        try:
            self.client = consul.Consul(host=host, port=port)
            print(f"✅ 连接到 Consul: {host}:{port}")
        except Exception as e:
            print(f"❌ 连接失败: {e}")
            self.client = None
    
    def get_service(self, service_name: str, tag: Optional[str] = None) -> List[Dict]:
        """获取服务实例"""
        if not self.client:
            return []
        
        try:
            index, services = self.client.health.service(service_name, tag=tag, passing=True)
            result = []
            for service in services:
                instance = {
                    'id': service['Service']['ID'],
                    'name': service['Service']['Service'],
                    'address': service['Service']['Address'],
                    'port': service['Service']['Port'],
                    'tags': service['Service']['Tags'],
                    'meta': service['Service'].get('Meta', {}),
                    'status': 'healthy' if service['Checks'] else 'unknown'
                }
                result.append(instance)
            return result
        except Exception as e:
            print(f"❌ 获取服务失败: {e}")
            return []
    
    def find_best_instance(self, service_name: str) -> Optional[Dict]:
        """查找最佳服务实例（简单轮询）"""
        services = self.get_service(service_name)
        if services:
            return services[0]  # 返回第一个健康实例
        return None
    
    def get_all_services(self) -> Dict:
        """获取所有服务"""
        if not self.client:
            return {}
        
        try:
            index, services = self.client.catalog.services()
            return services
        except Exception as e:
            print(f"❌ 获取服务列表失败: {e}")
            return {}
    
    def print_service_info(self, service_name: str):
        """打印服务信息"""
        services = self.get_service(service_name)
        if not services:
            print(f"❌ 未找到服务: {service_name}")
            return
        
        print(f"\n📋 服务信息: {service_name}")
        print(f"   实例数量: {len(services)}")
        
        for i, instance in enumerate(services, 1):
            print(f"\n   实例 {i}:")
            print(f"      ID: {instance['id']}")
            print(f"      地址: {instance['address']}:{instance['port']}")
            print(f"      标签: {', '.join(instance['tags'])}")
            print(f"      状态: {instance['status']}")
            print(f"      元数据: {instance['meta']}")

def discover_frontend():
    """发现前端服务示例"""
    print("=" * 60)
    print("🔍 服务发现示例")
    print("=" * 60)
    
    client = ConsulClient()
    
    # 获取所有服务
    all_services = client.get_all_services()
    print(f"\n📦 所有服务: {list(all_services.keys())}")
    
    # 查找前端服务
    frontend = client.find_best_instance('ai-interview-frontend')
    if frontend:
        print(f"\n✅ 找到前端服务:")
        print(f"   地址: {frontend['address']}:{frontend['port']}")
        
        # 尝试调用健康检查
        url = f"http://{frontend['address']}:{frontend['port']}/health"
        try:
            response = requests.get(url, timeout=2)
            print(f"   健康检查: ✅ {response.status_code}")
            print(f"   响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        except Exception as e:
            print(f"   健康检查: ❌ {e}")
    
    # 打印详细信息
    client.print_service_info('ai-interview-frontend')

if __name__ == '__main__':
    discover_frontend()

