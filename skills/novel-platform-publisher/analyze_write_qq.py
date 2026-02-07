#!/usr/bin/env python3
"""
分析腾讯文学平台(write.qq.com)的登录和发布流程
"""

import requests
import json
from bs4 import BeautifulSoup
import re


def analyze_write_qq():
    """分析write.qq.com网站结构"""
    print("分析腾讯文学平台(write.qq.com)...")
    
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
    }
    
    session.headers.update(headers)
    
    try:
        # 访问首页
        print("1. 访问write.qq.com首页...")
        response = session.get("https://write.qq.com/", timeout=15)
        print(f"   响应状态码: {response.status_code}")
        print(f"   响应长度: {len(response.text)}")
        
        # 解析页面内容
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找登录相关元素
        login_elements = soup.find_all(['a', 'button'], href=re.compile(r'/login|/auth|/account', re.I))
        print(f"2. 发现 {len(login_elements)} 个登录相关链接:")
        for elem in login_elements:
            href = elem.get('href', '')
            text = elem.get_text(strip=True)
            print(f"   - {href} : {text}")
        
        # 查找表单元素
        forms = soup.find_all('form')
        print(f"3. 发现 {len(forms)} 个表单:")
        for i, form in enumerate(forms):
            action = form.get('action', '')
            method = form.get('method', 'get')
            print(f"   表单 {i+1}: action='{action}', method='{method}'")
            
            inputs = form.find_all('input')
            print(f"     包含 {len(inputs)} 个输入字段:")
            for inp in inputs:
                inp_type = inp.get('type', 'text')
                name = inp.get('name', '')
                placeholder = inp.get('placeholder', '')
                print(f"       - type:{inp_type}, name:'{name}', placeholder:'{placeholder}'")
        
        # 查找JavaScript变量和API端点
        scripts = soup.find_all('script')
        api_endpoints = []
        for script in scripts:
            if script.string:
                # 查找可能的API端点
                api_matches = re.findall(r'(?:\'|\")(/api/[^\'\"]+|/user/[^\'\"]+|/chapter/[^\'\"]+)(?:\'|\")', script.string)
                for match in api_matches:
                    if match not in api_endpoints:
                        api_endpoints.append(match)
        
        if api_endpoints:
            print(f"4. 发现 {len(api_endpoints)} 个潜在API端点:")
            for endpoint in api_endpoints[:10]:  # 只显示前10个
                print(f"   - {endpoint}")
        
        # 查找登录框
        login_forms = soup.find_all('form', attrs={'action': re.compile(r'/login|/auth', re.I)})
        if login_forms:
            print("5. 发现登录表单结构:")
            for form in login_forms:
                print(f"   Action: {form.get('action', 'N/A')}")
                inputs = form.find_all('input')
                for inp in inputs:
                    inp_type = inp.get('type', 'text')
                    name = inp.get('name', '')
                    print(f"     输入字段: type={inp_type}, name={name}")
        
        # 查找可能的发布相关元素
        publish_elements = soup.find_all(text=re.compile(r'发布|新建|写作|文章|章节', re.I))
        print(f"6. 发现 {len(publish_elements)} 个发布相关元素:")
        for elem in publish_elements[:5]:  # 只显示前5个
            parent = elem.parent
            tag_name = parent.name
            class_name = parent.get('class', [])
            href = parent.get('href', '')
            print(f"   - 标签:{tag_name}, 类:{class_name}, 链接:{href}, 文本:'{elem.strip()}'")
        
        return {
            'session': session,
            'soup': soup,
            'login_elements': login_elements,
            'forms': forms,
            'api_endpoints': api_endpoints,
            'publish_elements': publish_elements
        }
        
    except requests.exceptions.RequestException as e:
        print(f"请求错误: {e}")
        return None
    except Exception as e:
        print(f"分析错误: {e}")
        return None


def main():
    print("腾讯文学平台分析工具")
    print("=" * 50)
    
    result = analyze_write_qq()
    
    if result:
        print("\n分析完成！以下是关键发现:")
        print("-" * 30)
        
        # 总结关键信息
        api_endpoints = result['api_endpoints']
        login_elements = result['login_elements']
        publish_elements = result['publish_elements']
        
        print(f"API端点数量: {len(api_endpoints)}")
        print(f"登录相关链接: {len(login_elements)}")
        print(f"发布相关元素: {len(publish_elements)}")
        
        if api_endpoints:
            print("\n发现的API端点:")
            for endpoint in api_endpoints[:5]:
                print(f"  - {endpoint}")
        
        print("\n建议的登录流程:")
        print("1. 访问 https://write.qq.com/")
        print("2. 查找登录按钮或链接")
        print("3. 提交用户名和密码")
        print("4. 获取认证token")
        print("5. 使用认证信息访问发布页面")
        
        print("\n注意: 实际实现需要根据页面具体结构进行调整")
    else:
        print("分析失败，请检查网络连接")


if __name__ == "__main__":
    main()