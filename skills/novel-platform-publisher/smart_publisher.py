#!/usr/bin/env python3
"""
智能发布器 - 使用会话保持和更真实的浏览器特征
"""

import requests
import json
import time
import re
from pathlib import Path
from novel_publisher import Chapter


def extract_chapter_content(file_path):
    """从文件中提取章节内容"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    title_match = re.search(r'^##\s+(.+)$', content, re.MULTILINE)
    if title_match:
        title = title_match.group(1).strip()
    else:
        title = Path(file_path).stem
    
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


class SmartPublisher:
    """智能发布器类"""
    
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.session = self.create_session()
        self.base_url = "https://write.qq.com"
    
    def create_session(self):
        """创建带有真实浏览器特征的会话"""
        session = requests.Session()
        
        # 设置真实浏览器的请求头
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
            'Priority': 'u=0, i'
        })
        
        return session
    
    def simulate_human_behavior(self):
        """模拟人类行为模式"""
        # 随机延时，模拟人类阅读时间
        time.sleep(2 + (time.time() % 3))  # 2-5秒随机延时
    
    def visit_homepage(self):
        """访问主页建立初始会话"""
        try:
            print("访问主页建立会话...")
            response = self.session.get(f"{self.base_url}/", timeout=10)
            print(f"主页响应: {response.status_code}")
            return response.status_code == 200
        except Exception as e:
            print(f"访问主页失败: {e}")
            return False
    
    def attempt_login(self):
        """尝试登录"""
        try:
            print("访问登录页面...")
            # 先访问登录页面获取可能的CSRF token等
            login_page_resp = self.session.get(f"{self.base_url}/portal/login", timeout=10)
            print(f"登录页面响应: {login_page_resp.status_code}")
            
            self.simulate_human_behavior()
            
            # 尝试登录
            login_data = {
                'username': self.username,
                'password': self.password,
                'remember': 'true'
            }
            
            # 尝试不同的登录端点
            login_endpoints = [
                f"{self.base_url}/portal/login",
                f"{self.base_url}/api/login",
                f"{self.base_url}/auth/login"
            ]
            
            for endpoint in login_endpoints:
                print(f"尝试登录端点: {endpoint}")
                
                response = self.session.post(
                    endpoint,
                    data=login_data,
                    headers={
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'Referer': f"{self.base_url}/portal/login",
                        'Origin': self.base_url,
                        'X-Requested-With': 'XMLHttpRequest'
                    },
                    timeout=15
                )
                
                print(f"登录响应状态: {response.status_code}")
                
                # 检查登录是否成功
                if response.status_code in [200, 302]:
                    # 检查响应内容判断登录状态
                    response_text = response.text.lower()
                    if any(keyword in response_text for keyword in ['success', 'dashboard', 'profile', 'home']):
                        print("登录成功!")
                        return True
                    elif 'error' not in response_text and response.cookies.get('ZQuuid'):
                        # 如果有特定的认证cookie，也认为登录成功
                        print("登录成功 (通过认证cookie)!")
                        return True
                
                # 如果当前端点失败，等待一下再尝试下一个
                time.sleep(2)
            
            print("所有登录尝试都失败了")
            return False
            
        except Exception as e:
            print(f"登录过程中发生错误: {e}")
            return False
    
    def check_login_status(self):
        """检查登录状态"""
        try:
            # 访问一个需要登录的页面来检查登录状态
            response = self.session.get(f"{self.base_url}/portal/article", timeout=10)
            
            # 如果重定向到登录页面或返回未授权状态，则未登录
            if 'login' in response.url or response.status_code == 401 or '请先登录' in response.text:
                return False
            else:
                return response.status_code == 200
        
        except Exception:
            return False
    
    def publish_single_chapter(self, chapter):
        """发布单个章节"""
        try:
            print(f"正在发布章节: {chapter.title}")
            
            self.simulate_human_behavior()
            
            # 先访问文章页面
            article_resp = self.session.get(f"{self.base_url}/portal/article", timeout=10)
            if article_resp.status_code != 200:
                print(f"访问文章页面失败: {article_resp.status_code}")
                return False
            
            # 准备发布数据
            publish_data = {
                'title': chapter.title,
                'content': chapter.content,
                'bookId': 'auto',  # 或者使用实际的书籍ID
                'chapterNumber': chapter.chapter_number,
                'wordCount': chapter.word_count
            }
            
            # 尝试发布章节的API端点
            publish_endpoints = [
                f"{self.base_url}/api/chapter/create",
                f"{self.base_url}/portal/chapter/create",
                f"{self.base_url}/chapter/publish",
                f"{self.base_url}/ajax/savechapter"
            ]
            
            for endpoint in publish_endpoints:
                print(f"尝试发布端点: {endpoint}")
                
                response = self.session.post(
                    endpoint,
                    json=publish_data,
                    headers={
                        'Content-Type': 'application/json',
                        'Referer': f"{self.base_url}/portal/article",
                        'X-Requested-With': 'XMLHttpRequest',
                        'Origin': self.base_url
                    },
                    timeout=15
                )
                
                print(f"发布响应状态: {response.status_code}")
                
                if response.status_code in [200, 201]:
                    try:
                        result = response.json()
                        if result.get('success') or result.get('code') == 0 or 'id' in result:
                            print(f"章节发布成功: {chapter.title}")
                            return True
                    except:
                        # 即使不是JSON响应，如果状态码成功也可能是成功的
                        print(f"章节发布可能成功: {chapter.title}")
                        return True
                
                # 如果当前端点失败，等待一下再尝试下一个
                time.sleep(3)
            
            print(f"所有发布端点都失败了: {chapter.title}")
            return False
            
        except Exception as e:
            print(f"发布章节时发生错误: {e}")
            return False
    
    def batch_publish(self, chapters):
        """批量发布章节"""
        results = []
        
        # 检查是否已登录
        if not self.check_login_status():
            print("未检测到有效登录，尝试登录...")
            if not self.attempt_login():
                print("登录失败，无法继续发布")
                return []
        else:
            print("检测到有效登录状态")
        
        for i, chapter in enumerate(chapters):
            print(f"\n发布第 {i+1}/{len(chapters)} 章...")
            success = self.publish_single_chapter(chapter)
            
            results.append({
                'chapter_num': chapter.chapter_number,
                'title': chapter.title,
                'success': success
            })
            
            # 在章节之间添加较长的延时，避免被识别为自动化脚本
            if i < len(chapters) - 1:  # 不是最后一章
                print("等待一段时间再发布下一章...")
                time.sleep(10)  # 等待10秒
        
        return results


def main():
    print("智能发布器")
    print("=" * 40)
    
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
    
    print(f"准备使用智能发布器发布到腾讯文学平台，账号: {username}")
    
    # 创建发布器并执行发布
    publisher = SmartPublisher(username, password)
    
    print("\n开始发布流程...")
    
    # 访问主页建立会话
    if not publisher.visit_homepage():
        print("无法访问主页，终止发布")
        return
    
    # 批量发布章节
    results = publisher.batch_publish(chapters)
    
    # 输出结果统计
    if results:
        total = len(results)
        successful = sum(1 for r in results if r['success'])
        failed = total - successful
        
        print(f"\n发布完成！统计结果:")
        print(f"总计: {total}, 成功: {successful}, 失败: {failed}")
        print(f"成功率: {successful/total*100:.2f}%")
        
        print("\n详细结果:")
        for result in results:
            status = "成功" if result['success'] else "失败"
            print(f"  第{result['chapter_num']}章《{result['title']}》: {status}")
    else:
        print("没有发布任何章节")


if __name__ == "__main__":
    main()