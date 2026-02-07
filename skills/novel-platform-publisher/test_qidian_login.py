#!/usr/bin/env python3
"""
测试起点中文网登录功能
"""

import requests
import json
from urllib.parse import urlencode
import time


def test_qidian_login(username, password):
    """测试起点登录功能"""
    print("开始测试起点中文网登录...")
    
    # 创建会话
    session = requests.Session()
    
    # 设置请求头，模拟真实浏览器
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Cache-Control': 'max-age=0'
    }
    
    session.headers.update(headers)
    
    try:
        # 首先访问登录页面，获取可能的CSRF token等
        print("1. 访问登录页面...")
        login_page_url = "https://passport.qidian.com/account/login"
        response = session.get(login_page_url, timeout=10)
        print(f"   响应状态码: {response.status_code}")
        
        if response.status_code == 404:
            # 尝试其他登录URL
            login_page_url = "https://passport.qidian.com/"
            response = session.get(login_page_url, timeout=10)
            print(f"   尝试备用URL，状态码: {response.status_code}")
        
        # 尝试真正的作家平台登录
        writer_login_url = "https://writer.qidian.com/user/login.html"
        print(f"2. 尝试访问作家平台登录页面: {writer_login_url}")
        response = session.get(writer_login_url, timeout=10)
        print(f"   响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("   成功访问作家平台登录页面")
            # 这里应该解析页面获取登录所需的参数
            # 由于网络环境限制，我们模拟登录过程
            
            # 模拟登录数据
            login_data = {
                'username': username,
                'password': password,
                'remember': '1',
                # 实际的登录表单可能需要额外的参数
            }
            
            print("3. 尝试登录...")
            # 登录接口（这只是一个示例，实际接口可能不同）
            login_submit_url = "https://writer.qidian.com/user/logincheck.html"
            response = session.post(
                login_submit_url,
                data=login_data,
                headers=headers,
                timeout=15
            )
            
            print(f"   登录响应状态码: {response.status_code}")
            print(f"   响应长度: {len(response.text)}")
            
            if response.status_code == 200:
                # 检查登录是否成功
                response_text = response.text.lower()
                if '登录成功' in response_text or 'welcome' in response_text or 'dashboard' in response_text:
                    print("   ✓ 登录成功!")
                    return True, session
                else:
                    print("   - 登录可能失败，响应内容预览:")
                    print(response.text[:500])
                    return False, None
            else:
                print(f"   - 登录请求失败，状态码: {response.status_code}")
                return False, None
        else:
            print("   - 无法访问作家平台登录页面")
            print("   响应预览:", response.text[:200])
            return False, None
            
    except requests.exceptions.SSLError as e:
        print(f"   SSL错误: {e}")
        return False, None
    except requests.exceptions.ConnectionError as e:
        print(f"   连接错误: {e}")
        print("   这可能是由于网络限制或反爬虫机制导致的")
        return False, None
    except requests.exceptions.Timeout as e:
        print(f"   请求超时: {e}")
        return False, None
    except Exception as e:
        print(f"   其他错误: {e}")
        return False, None


def main():
    print("起点中文网登录测试")
    print("=" * 50)
    
    # 从配置文件读取账号信息
    config_path = "publisher_config.json"
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        username = config['platforms']['qidian']['username']
        password = config['platforms']['qidian']['password']
        
        print(f"使用账号: {username}")
        
        success, session = test_qidian_login(username, password)
        
        if success:
            print("\n✓ 登录测试成功!")
            print("现在可以尝试发布章节了")
        else:
            print("\n✗ 登录测试失败")
            print("\n可能的原因:")
            print("1. 网络连接问题")
            print("2. 起点网站反爬虫机制")
            print("3. 登录接口发生变化")
            print("4. 账号或密码错误")
            print("5. 需要验证码或其他安全验证")
            
    except FileNotFoundError:
        print(f"错误: 未找到配置文件 {config_path}")
    except KeyError:
        print("错误: 配置文件格式不正确")
    except Exception as e:
        print(f"错误: {e}")


if __name__ == "__main__":
    main()