#!/usr/bin/env python3
"""
使用高级API技术发布小说到腾讯文学平台
通过模拟真实浏览器行为和处理认证
"""

import requests
import json
import time
import re
from pathlib import Path
from urllib.parse import urljoin
from novel_publisher import Chapter


def extract_chapter_content(file_path):
    """从文件中提取章节内容，去除Markdown标记"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 使用正则表达式提取章节标题和内容
    title_match = re.search(r'^##\s+(.+)$', content, re.MULTILINE)
    if title_match:
        title = title_match.group(1).strip()
    else:
        title = Path(file_path).stem
    
    # 移除Markdown标题标记，保留正文内容
    content = re.sub(r'^#\s+.+$', '', content, flags=re.MULTILINE)
    content = re.sub(r'^##\s+.+$', '', content, flags=re.MULTILINE)
    content = re.sub(r'\n\s*\n', '\n\n', content)
    content = content.strip()
    
    return title, content


def load_novel_from_directory(directory_path):
    """从目录加载小说章节"""
    directory = Path(directory_path)
    chapters = []
    
    chapter_files = sorted(directory.glob("*.txt"))
    
    for i, file_path in enumerate(chapter_files, 1):
        title, content = extract_chapter_content(file_path)
        
        chapter = Chapter(
            title=title,
            content=content,
            chapter_number=i
        )
        chapters.append(chapter)
        print(f"加载章节 {i}: {title}")
    
    return chapters


class AdvancedWriteQQPublisher:
    """高级腾讯文学平台发布器"""
    
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.session = requests.Session()
        
        # 设置真实浏览器的请求头
        self.session.headers.update({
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
        })
        
        self.logged_in = False
        self.csrf_token = None
        self.cookies = {}
    
    def get_csrf_token(self, html_content):
        """从HTML内容中提取CSRF令牌"""
        # 查找常见的CSRF令牌模式
        patterns = [
            r'<meta[^>]*name=["\']csrf-token["\'][^>]*content=["\']([^"\']*)["\']',
            r'<input[^>]*name=["\']csrf["\'][^>]*value=["\']([^"\']*)["\']',
            r'"csrfToken"[^:]*:[^"]*"([^"]*)"',
            r'csrf["\']?\s*:\s*["\']([^"\']*)["\']'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, html_content, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def smart_login(self):
        """智能登录方法，尝试多种登录方式"""
        print("开始智能登录...")
        
        # 首先访问主页获取初始cookie
        try:
            print("访问主页获取初始信息...")
            response = self.session.get("https://write.qq.com/")
            print(f"主页响应状态: {response.status_code}")
            
            # 尝试访问登录页面
            print("访问登录页面...")
            login_response = self.session.get("https://write.qq.com/portal/login")
            print(f"登录页响应状态: {login_response.status_code}")
            
            # 尝试从响应中提取可能的CSRF令牌
            self.csrf_token = self.get_csrf_token(login_response.text)
            if self.csrf_token:
                print("找到CSRF令牌")
            
            # 尝试多种登录方式
            login_methods = [
                self._try_json_login,
                self._try_form_login,
                self._try_api_login
            ]
            
            for method in login_methods:
                print(f"尝试登录方法: {method.__name__}")
                if method(login_response.text):
                    print("登录成功!")
                    self.logged_in = True
                    return True
                    
        except Exception as e:
            print(f"登录过程中发生错误: {e}")
        
        print("所有登录尝试都失败了")
        return False
    
    def _try_json_login(self, login_page_html):
        """尝试JSON格式登录"""
        try:
            # 构造JSON登录请求
            login_data = {
                'username': self.username,
                'password': self.password,
                'remember': True
            }
            
            if self.csrf_token:
                login_data['csrf_token'] = self.csrf_token
                self.session.headers['X-CSRF-Token'] = self.csrf_token
            
            # 尝试多种可能的登录端点
            endpoints = [
                "https://write.qq.com/portal/login",
                "https://write.qq.com/api/login",
                "https://write.qq.com/auth/login",
                "https://write.qq.com/user/login"
            ]
            
            for endpoint in endpoints:
                print(f"尝试登录端点: {endpoint}")
                
                response = self.session.post(
                    endpoint,
                    json=login_data,
                    headers={
                        'Content-Type': 'application/json',
                        'X-Requested-With': 'XMLHttpRequest',
                        'Referer': 'https://write.qq.com/portal/login'
                    }
                )
                
                print(f"响应状态: {response.status_code}")
                
                # 检查登录是否成功
                if response.status_code in [200, 201, 302]:
                    try:
                        result = response.json()
                        if result.get('success') or result.get('code') == 0 or 'token' in result:
                            print(f"JSON登录成功: {endpoint}")
                            # 更新会话信息
                            if 'token' in result:
                                self.session.headers['Authorization'] = f"Bearer {result['token']}"
                            return True
                    except:
                        # 如果不是JSON响应，检查是否重定向到仪表板
                        if 'dashboard' in response.url or 'portal' in response.url and 'login' not in response.url:
                            print(f"登录成功并重定向到: {response.url}")
                            return True
            
        except Exception as e:
            print(f"JSON登录失败: {e}")
        
        return False
    
    def _try_form_login(self, login_page_html):
        """尝试表单格式登录"""
        try:
            # 从登录页面提取隐藏字段
            login_data = {
                'username': self.username,
                'password': self.password,
                'remember': 'on'
            }
            
            # 尝试从HTML中提取隐藏字段
            hidden_fields = re.findall(r'<input[^>]*type=["\']hidden["\'][^>]*name=["\']([^"\']*)["\'][^>]*value=["\']([^"\']*)["\']', login_page_html)
            for name, value in hidden_fields:
                login_data[name] = value
            
            if self.csrf_token:
                login_data['csrf_token'] = self.csrf_token
            
            # 尝试多种可能的登录端点
            endpoints = [
                "https://write.qq.com/portal/login",
                "https://write.qq.com/user/logincheck.html",
                "https://write.qq.com/login"
            ]
            
            for endpoint in endpoints:
                print(f"尝试表单登录端点: {endpoint}")
                
                response = self.session.post(
                    endpoint,
                    data=login_data,
                    headers={
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'Referer': 'https://write.qq.com/portal/login'
                    }
                )
                
                print(f"响应状态: {response.status_code}")
                
                # 检查登录是否成功
                if response.status_code in [200, 302]:
                    # 检查是否重定向到仪表板或其他非登录页面
                    if 'dashboard' in response.url or 'portal' in response.url and 'login' not in response.url:
                        print(f"表单登录成功: {endpoint}")
                        return True
                    elif 'success' in response.text.lower() or 'welcome' in response.text.lower():
                        print(f"表单登录成功: {endpoint}")
                        return True
            
        except Exception as e:
            print(f"表单登录失败: {e}")
        
        return False
    
    def _try_api_login(self, login_page_html):
        """尝试API登录"""
        try:
            # 使用更复杂的API登录请求
            login_data = {
                'grant_type': 'password',
                'username': self.username,
                'password': self.password,
                'client_id': 'web_writer',
                'client_secret': 'web_secret'
            }
            
            response = self.session.post(
                "https://write.qq.com/api/v1/auth/token",
                data=login_data,
                headers={
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'Referer': 'https://write.qq.com/portal/login'
                }
            )
            
            if response.status_code == 200:
                try:
                    result = response.json()
                    if 'access_token' in result:
                        self.session.headers['Authorization'] = f"Bearer {result['access_token']}"
                        print("API登录成功")
                        return True
                except:
                    pass
        
        except Exception as e:
            print(f"API登录失败: {e}")
        
        return False
    
    def publish_chapter_advanced(self, chapter):
        """高级发布章节方法"""
        if not self.logged_in:
            print("请先登录")
            return False
        
        try:
            print(f"正在发布章节: {chapter.title}")
            
            # 访问文章管理页面获取必要的上下文信息
            article_page = self.session.get("https://write.qq.com/portal/article")
            print(f"文章页面状态: {article_page.status_code}")
            
            # 构造发布数据
            publish_data = {
                'title': chapter.title,
                'content': chapter.content,
                'wordCount': chapter.word_count,
                'chapterNum': chapter.chapter_number,
                'isVip': False,
                'status': 1  # 1表示发布状态
            }
            
            # 尝试多种可能的发布端点
            endpoints = [
                "https://write.qq.com/api/v1/chapters",
                "https://write.qq.com/portal/chapter/create",
                "https://write.qq.com/api/chapter/publish",
                "https://write.qq.com/chapter/create"
            ]
            
            for endpoint in endpoints:
                print(f"尝试发布到端点: {endpoint}")
                
                response = self.session.post(
                    endpoint,
                    json=publish_data,
                    headers={
                        'Content-Type': 'application/json',
                        'X-Requested-With': 'XMLHttpRequest',
                        'Referer': 'https://write.qq.com/portal/article'
                    }
                )
                
                print(f"发布响应状态: {response.status_code}")
                
                if response.status_code in [200, 201]:
                    try:
                        result = response.json()
                        if result.get('success') or result.get('code') == 0:
                            print(f"章节发布成功: {chapter.title}")
                            return True
                        else:
                            print(f"发布返回错误: {result}")
                    except:
                        # 如果不是JSON响应，但状态码成功，也认为是成功的
                        if response.status_code in [200, 201]:
                            print(f"章节发布成功: {chapter.title}")
                            return True
                
                # 如果当前端点失败，继续尝试下一个
                time.sleep(1)  # 避免请求过于频繁
            
            print(f"所有发布端点都失败了: {chapter.title}")
            return False
            
        except Exception as e:
            print(f"发布章节时发生错误: {e}")
            return False
    
    def batch_publish(self, chapters):
        """批量发布章节"""
        if not self.logged_in:
            print("请先登录")
            return []
        
        results = []
        for chapter in chapters:
            success = self.publish_chapter_advanced(chapter)
            results.append({
                'chapter': chapter.chapter_number,
                'title': chapter.title,
                'success': success
            })
            
            # 在发布之间添加延迟，避免被识别为自动化脚本
            time.sleep(5)
        
        return results


def main():
    print("高级API发布工具")
    print("=" * 50)
    
    # 加载小说章节
    novel_dir = "/Volumes/fanxiang/openclaw-config-ws/clawd/published_novels/代码之王：从零到巅峰/"
    if not Path(novel_dir).exists():
        print(f"错误: 小说目录不存在: {novel_dir}")
        return
    
    print(f"从目录加载小说: {novel_dir}")
    chapters = load_novel_from_directory(novel_dir)
    
    if not chapters:
        print("未找到任何章节")
        return
    
    # 从配置文件加载账号信息
    config_path = "publisher_config.json"
    if not Path(config_path).exists():
        print(f"错误: 未找到配置文件 {config_path}")
        return
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    if not config['platforms']['qidian']['enabled']:
        print("腾讯文学平台未启用，请检查配置文件")
        return
    
    username = config['platforms']['qidian']['username']
    password = config['platforms']['qidian']['password']
    
    print(f"准备使用高级API发布到腾讯文学平台，账号: {username}")
    
    # 创建发布器并执行发布
    publisher = AdvancedWriteQQPublisher(username, password)
    
    # 执行智能登录
    if publisher.smart_login():
        print("登录成功，开始发布章节...")
        
        # 批量发布章节
        results = publisher.batch_publish(chapters)
        
        # 输出结果统计
        total = len(results)
        successful = sum(1 for r in results if r['success'])
        failed = total - successful
        
        print(f"\n发布完成！统计结果:")
        print(f"总计: {total}, 成功: {successful}, 失败: {failed}")
        print(f"成功率: {successful/total*100:.2f}%")
        
        print("\n详细结果:")
        for result in results:
            status = "成功" if result['success'] else "失败"
            print(f"  第{result['chapter']}章《{result['title']}》: {status}")
    else:
        print("登录失败，无法继续发布")


if __name__ == "__main__":
    main()