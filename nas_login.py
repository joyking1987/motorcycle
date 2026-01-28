#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
飞牛NAS自动登录脚本
"""

import requests
import json
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# NAS配置
NAS_URL = "http://192.168.1.212"  # 改为端口80（默认HTTP端口）
USERNAME = "admin"
PASSWORD = "admin888"

def create_session():
    """创建带重试机制的会话"""
    session = requests.Session()
    retry = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=(500, 502, 504)
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session

def test_connection():
    """测试NAS连接"""
    try:
        response = requests.get(NAS_URL, timeout=5)
        print(f"✓ NAS服务器连接成功 (状态码: {response.status_code})")
        return True
    except requests.exceptions.ConnectionError:
        print("✗ 无法连接到NAS服务器")
        return False
    except Exception as e:
        print(f"✗ 连接错误: {e}")
        return False

def login_nas():
    """登录飞牛NAS"""
    session = create_session()
    
    try:
        # 方式1: 尝试标准表单登录
        login_data = {
            'username': USERNAME,
            'password': PASSWORD
        }
        
        print(f"\n正在尝试登录 {NAS_URL}...")
        print(f"用户名: {USERNAME}")
        
        # 尝试POST登录
        response = session.post(
            f"{NAS_URL}/login",
            data=login_data,
            timeout=10
        )
        
        print(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("✓ 登录请求已发送")
            
            # 尝试解析响应
            try:
                result = response.json()
                if 'success' in result and result['success']:
                    print("✓ 登录成功!")
                    return True
                else:
                    print(f"登录失败或响应格式不同: {result}")
            except:
                print(f"响应内容: {response.text[:200]}")
        else:
            print(f"登录失败: {response.status_code}")
            print(f"响应: {response.text[:200]}")
            
    except requests.exceptions.Timeout:
        print("✗ 请求超时")
    except Exception as e:
        print(f"✗ 登录错误: {e}")
    
    return False

def get_nas_info(session):
    """获取NAS信息"""
    try:
        response = session.get(f"{NAS_URL}/api/system/info", timeout=10)
        if response.status_code == 200:
            info = response.json()
            print("\n✓ 系统信息:")
            print(json.dumps(info, indent=2, ensure_ascii=False))
            return info
    except Exception as e:
        print(f"获取系统信息失败: {e}")
    return None

if __name__ == "__main__":
    print("=" * 50)
    print("飞牛NAS自动登录工具")
    print("=" * 50)
    
    # 测试连接
    if not test_connection():
        print("\n无法连接到NAS，请检查网络和地址")
        exit(1)
    
    # 登录
    if login_nas():
        print("\n登录成功！")
    else:
        print("\n登录失败或需要检查API端点")
    
    print("\n提示: 如果上述方式失败，可能需要:")
    print("1. 检查飞牛NAS的实际登录API端点")
    print("2. 在浏览器开发者工具(F12)查看Network标签中的登录请求")
    print("3. 检查登录表单字段名称")
