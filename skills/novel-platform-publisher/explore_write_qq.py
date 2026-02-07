#!/usr/bin/env python3
"""
深入探索腾讯文学平台(write.qq.com)的登录和发布功能
"""

import requests
import json
from bs4 import BeautifulSoup
import re


def explore_login_page():
    """探索登录页面结构"""
    print("探索登录页面结构...")
    
    session = requests.Session()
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
        # 访问登录页面
        response = session.get("https://write.qq.com/portal/login", timeout=15)
        print(f"登录页面状态码: {response.status_code}")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 查找登录表单
            login_form = soup.find('form', attrs={'action': True})
            if login_form:
                print("\n发现登录表单:")
                print(f"  Action: {login_form.get('action', 'N/A')}")
                print(f"  Method: {login_form.get('method', 'N/A')}")
                
                # 查找所有输入字段
                inputs = login_form.find_all('input')
                print("  输入字段:")
                for inp in inputs:
                    inp_type = inp.get('type', 'text')
                    name = inp.get('name', '')
                    placeholder = inp.get('placeholder', '')
                    required = inp.get('required', False)
                    print(f"    - type:{inp_type}, name:'{name}', placeholder:'{placeholder}', required:{required}")
                
                # 查找隐藏字段（可能包含CSRF token等）
                hidden_inputs = login_form.find_all('input', attrs={'type': 'hidden'})
                if hidden_inputs:
                    print("  隐藏字段:")
                    for inp in hidden_inputs:
                        name = inp.get('name', '')
                        value = inp.get('value', '')
                        print(f"    - name:'{name}', value:'{value}'")
            else:
                print("未找到标准登录表单")
                
                # 查找登录相关的JS代码或数据属性
                scripts = soup.find_all('script')
                for script in scripts:
                    if script.string and ('login' in script.string.lower() or 'signin' in script.string.lower()):
                        print("  发现登录相关JS代码")
                        
        return session
        
    except Exception as e:
        print(f"探索登录页面时出错: {e}")
        return None


def explore_article_page(session):
    """探索文章发布页面结构"""
    print("\n探索文章发布页面结构...")
    
    try:
        # 访问文章页面
        response = session.get("https://write.qq.com/portal/article", timeout=15)
        print(f"文章页面状态码: {response.status_code}")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 查找页面中的JavaScript代码，可能包含API端点
            scripts = soup.find_all('script')
            api_endpoints = []
            
            for script in scripts:
                if script.string:
                    # 查找API端点
                    api_matches = re.findall(r'(?:\'|\")(/api/[^\'\"]+|/user/[^\'\"]+|/chapter/[^\'\"]+|/article/[^\'\"]+|/portal/[^\'\"]+)(?:\'|\")', script.string)
                    for match in api_matches:
                        if match not in api_endpoints:
                            api_endpoints.append(match)
            
            if api_endpoints:
                print("  发现API端点:")
                for endpoint in api_endpoints:
                    print(f"    - {endpoint}")
            
            # 查找发布相关按钮或链接
            publish_links = soup.find_all(text=re.compile(r'发布|新建|写|投稿|创作', re.I))
            if publish_links:
                print("  发现发布相关元素:")
                for elem in publish_links[:10]:  # 只显示前10个
                    parent = elem.parent
                    tag_name = parent.name
                    class_name = parent.get('class', [])
                    href = parent.get('href', '')
                    onclick = parent.get('onclick', '')
                    print(f"    - 标签:{tag_name}, 类:{class_name}, 链接:{href}, 点击事件:{onclick}, 文本:'{elem.strip()}'")
            
            # 查找可能的AJAX请求配置
            ajax_patterns = [
                r'axios\.(?:post|get|put|delete)\([\'\"]([^\'\"]+)',
                r'fetch\([\'\"]([^\'\"]+)',
                r'\$\.ajax\([^}]*url[\'\"]?\s*:[\'\"]([^\'\"]+)'
            ]
            
            for script in scripts:
                if script.string:
                    for pattern in ajax_patterns:
                        matches = re.findall(pattern, script.string)
                        for match in matches:
                            if '/api/' in match or '/portal/' in match:
                                print(f"  发现AJAX请求端点: {match}")
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"探索文章页面时出错: {e}")
        return False


def main():
    print("深入探索腾讯文学平台")
    print("=" * 50)
    
    # 探索登录页面
    session = explore_login_page()
    
    if session:
        print("\n" + "="*50)
        # 探索文章发布页面
        article_ok = explore_article_page(session)
        
        if article_ok:
            print("\n探索完成！以下是关键发现:")
            print("- 登录URL: https://write.qq.com/portal/login")
            print("- 文章管理URL: https://write.qq.com/portal/article")
            print("- 可能需要先登录才能访问文章发布功能")
            print("- 表单字段结构需要在登录后进一步分析")
        else:
            print("\n未能访问文章发布页面，可能需要先登录")
    else:
        print("无法访问登录页面")


if __name__ == "__main__":
    main()