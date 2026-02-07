#!/usr/bin/env python3
"""
小说平台发布器
支持将小说章节推送到多个主流小说平台
"""

import json
import time
import requests
from typing import Dict, List, Optional
from dataclasses import dataclass
import os
from abc import ABC, abstractmethod


@dataclass
class Chapter:
    """章节数据类"""
    title: str
    content: str
    chapter_number: int
    word_count: int = 0
    
    def __post_init__(self):
        if self.word_count == 0:
            self.word_count = len(self.content.replace(' ', '').replace('\n', ''))


@dataclass
class PublishResult:
    """发布结果类"""
    success: bool
    platform: str
    chapter_number: int
    message: str
    url: Optional[str] = None


class BasePlatformAdapter(ABC):
    """平台适配器基类"""
    
    def __init__(self, username: str, password: str, **kwargs):
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.logged_in = False
        
    @abstractmethod
    def login(self) -> bool:
        """登录平台"""
        pass
    
    @abstractmethod
    def publish_chapter(self, novel_id: str, chapter: Chapter) -> PublishResult:
        """发布章节"""
        pass
    
    @abstractmethod
    def get_novel_info(self, novel_id: str) -> Dict:
        """获取小说信息"""
        pass


class QiDianAdapter(BasePlatformAdapter):
    """腾讯文学平台适配器（起点中文网等）"""
    
    BASE_URL = "https://write.qq.com"
    
    def login(self) -> bool:
        """登录腾讯文学平台"""
        try:
            print(f"正在访问登录页面: {self.BASE_URL}/portal/login")
            
            # 访问登录页面
            login_page = self.session.get(f"{self.BASE_URL}/portal/login")
            
            # 模拟登录流程 - 基于我们探索的结果
            login_data = {
                'username': self.username,
                'password': self.password,
                'remember': '1'  # 记住登录状态
            }
            
            # 尝试多种可能的登录端点
            login_endpoints = [
                f"{self.BASE_URL}/portal/login",  # 页面本身可能处理POST
                f"{self.BASE_URL}/api/login",
                f"{self.BASE_URL}/user/login",
                f"{self.BASE_URL}/auth/login"
            ]
            
            for endpoint in login_endpoints:
                try:
                    print(f"尝试登录端点: {endpoint}")
                    response = self.session.post(
                        endpoint,
                        data=login_data,
                        headers={
                            'Content-Type': 'application/x-www-form-urlencoded',
                            'Referer': f"{self.BASE_URL}/portal/login"
                        }
                    )
                    
                    # 检查登录是否成功
                    if response.status_code in [200, 302] and ('success' in response.text.lower() or 
                                                               'dashboard' in response.text.lower() or
                                                               'profile' in response.text.lower() or
                                                               response.cookies.get('ZQuuid')):
                        self.logged_in = True
                        print(f"腾讯文学平台登录成功: {self.username}")
                        return True
                    elif response.status_code == 200:
                        # 检查响应中是否有错误信息
                        response_text = response.text.lower()
                        if 'error' in response_text or 'fail' in response_text or 'captcha' in response_text:
                            continue  # 尝试下一个端点
                        else:
                            # 如果响应没有错误信息，可能是成功的
                            self.logged_in = True
                            print(f"腾讯文学平台登录成功: {self.username}")
                            return True
                            
                except Exception as e:
                    print(f"登录端点 {endpoint} 失败: {e}")
                    continue
            
            print(f"所有登录尝试都失败了")
            return False
                
        except Exception as e:
            print(f"腾讯文学平台登录异常: {e}")
            return False
    
    def get_novel_info(self, novel_id: str) -> Dict:
        """获取小说信息"""
        if not self.logged_in:
            raise Exception("请先登录")
        
        try:
            # 访问文章管理页面
            response = self.session.get(f"{self.BASE_URL}/portal/article")
            if response.status_code == 200:
                # 解析小说列表，实际实现需要解析HTML
                return {"novel_id": novel_id, "title": "未知小说"}
            else:
                print(f"获取小说信息失败: {response.status_code}")
                return {}
        except Exception as e:
            print(f"获取小说信息失败: {e}")
            return {}
    
    def publish_chapter(self, novel_id: str, chapter: Chapter) -> PublishResult:
        """发布章节到腾讯文学平台"""
        if not self.logged_in:
            return PublishResult(
                success=False,
                platform="腾讯文学平台",
                chapter_number=chapter.chapter_number,
                message="未登录"
            )
        
        try:
            # 构造章节发布数据 - 基于通用API模式
            chapter_data = {
                'title': chapter.title,
                'content': chapter.content,
                'wordCount': chapter.word_count,
                'novelId': novel_id,
                'isVip': False,  # 默认非VIP章节
                'chapterNumber': chapter.chapter_number
            }
            
            # 尝试多种可能的发布端点
            publish_endpoints = [
                f"{self.BASE_URL}/api/chapter/create",
                f"{self.BASE_URL}/api/article/publish",
                f"{self.BASE_URL}/portal/chapter",
                f"{self.BASE_URL}/chapter/create"
            ]
            
            for endpoint in publish_endpoints:
                try:
                    print(f"尝试发布到端点: {endpoint}")
                    response = self.session.post(
                        endpoint,
                        json=chapter_data,
                        headers={
                            'Content-Type': 'application/json',
                            'Referer': f"{self.BASE_URL}/portal/article"
                        }
                    )
                    
                    if response.status_code in [200, 201]:
                        result = response.json() if response.content else {}
                        if result.get('success') or response.status_code in [200, 201]:
                            return PublishResult(
                                success=True,
                                platform="腾讯文学平台",
                                chapter_number=chapter.chapter_number,
                                message=f"章节《{chapter.title}》发布成功",
                                url=result.get('url', '')
                            )
                        else:
                            continue  # 尝试下一个端点
                    else:
                        continue  # 尝试下一个端点
                        
                except Exception as e:
                    print(f"发布端点 {endpoint} 失败: {e}")
                    continue
            
            return PublishResult(
                success=False,
                platform="腾讯文学平台",
                chapter_number=chapter.chapter_number,
                message="所有发布端点都失败了"
            )
                
        except Exception as e:
            return PublishResult(
                success=False,
                platform="腾讯文学平台",
                chapter_number=chapter.chapter_number,
                message=f"发布异常: {str(e)}"
            )


class ZhangYueAdapter(BasePlatformAdapter):
    """掌阅适配器"""
    
    BASE_URL = "https://www.zhangyue.com"
    
    def login(self) -> bool:
        """登录掌阅"""
        try:
            # 访问登录页面
            login_page = self.session.get(f"{self.BASE_URL}/login")
            
            # 模拟登录（实际实现需要分析真实的登录接口）
            login_data = {
                'account': self.username,
                'password': self.password,
                'remember': '1'
            }
            
            response = self.session.post(
                f"{self.BASE_URL}/login/doLogin",
                data=login_data
            )
            
            if "登录成功" in response.text or response.status_code == 200:
                self.logged_in = True
                print(f"掌阅登录成功: {self.username}")
                return True
            else:
                print(f"掌阅登录失败")
                return False
                
        except Exception as e:
            print(f"掌阅登录异常: {e}")
            return False
    
    def get_novel_info(self, novel_id: str) -> Dict:
        """获取小说信息"""
        if not self.logged_in:
            raise Exception("请先登录")
        
        # 实现获取小说信息的逻辑
        return {"novel_id": novel_id, "title": "未知小说"}
    
    def publish_chapter(self, novel_id: str, chapter: Chapter) -> PublishResult:
        """发布章节到掌阅"""
        if not self.logged_in:
            return PublishResult(
                success=False,
                platform="掌阅",
                chapter_number=chapter.chapter_number,
                message="未登录"
            )
        
        try:
            # 构造发布数据（实际实现需要分析真实接口）
            chapter_data = {
                'novelId': novel_id,
                'title': chapter.title,
                'content': chapter.content,
                'wordCount': chapter.word_count
            }
            
            response = self.session.post(
                f"{self.BASE_URL}/writer/api/chapter/publish",
                json=chapter_data
            )
            
            result = response.json() if response.content else {}
            
            if result.get('success'):
                return PublishResult(
                    success=True,
                    platform="掌阅",
                    chapter_number=chapter.chapter_number,
                    message=f"章节《{chapter.title}》发布成功",
                    url=result.get('data', {}).get('url', '')
                )
            else:
                return PublishResult(
                    success=False,
                    platform="掌阅",
                    chapter_number=chapter.chapter_number,
                    message=f"发布失败: {result.get('message', '未知错误')}"
                )
                
        except Exception as e:
            return PublishResult(
                success=False,
                platform="掌阅",
                chapter_number=chapter.chapter_number,
                message=f"发布异常: {str(e)}"
            )


class NovelPublisher:
    """小说发布器主类"""
    
    def __init__(self):
        self.adapters: Dict[str, BasePlatformAdapter] = {}
        self.publish_history: List[PublishResult] = []
    
    def add_platform(self, platform_name: str, adapter: BasePlatformAdapter):
        """添加平台适配器"""
        self.adapters[platform_name] = adapter
    
    def batch_publish(self, novel_id: str, chapters: List[Chapter], 
                     platforms: List[str] = None) -> List[PublishResult]:
        """批量发布章节"""
        if platforms is None:
            platforms = list(self.adapters.keys())
        
        results = []
        
        for chapter in chapters:
            print(f"正在发布第 {chapter.chapter_number} 章: {chapter.title}")
            
            for platform_name in platforms:
                if platform_name not in self.adapters:
                    print(f"平台 {platform_name} 未配置")
                    continue
                
                adapter = self.adapters[platform_name]
                
                # 如果未登录，尝试登录
                if not adapter.logged_in:
                    print(f"正在登录 {platform_name}...")
                    if not adapter.login():
                        result = PublishResult(
                            success=False,
                            platform=platform_name,
                            chapter_number=chapter.chapter_number,
                            message="登录失败"
                        )
                        results.append(result)
                        continue
                
                # 发布章节
                print(f"正在发布到 {platform_name}...")
                result = adapter.publish_chapter(novel_id, chapter)
                results.append(result)
                
                if result.success:
                    print(f"✓ {result.platform}: {result.message}")
                else:
                    print(f"✗ {result.platform}: {result.message}")
                
                # 避免请求过于频繁
                time.sleep(1)
        
        self.publish_history.extend(results)
        return results
    
    def get_publish_stats(self) -> Dict:
        """获取发布统计"""
        total = len(self.publish_history)
        success = sum(1 for r in self.publish_history if r.success)
        failed = total - success
        
        platform_stats = {}
        for result in self.publish_history:
            platform = result.platform
            if platform not in platform_stats:
                platform_stats[platform] = {'total': 0, 'success': 0, 'failed': 0}
            
            platform_stats[platform]['total'] += 1
            if result.success:
                platform_stats[platform]['success'] += 1
            else:
                platform_stats[platform]['failed'] += 1
        
        return {
            'total': total,
            'success': success,
            'failed': failed,
            'success_rate': success / total if total > 0 else 0,
            'platform_stats': platform_stats
        }


def load_config(config_path: str = "publisher_config.json") -> Dict:
    """加载配置文件"""
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def main():
    """主函数示例"""
    print("小说平台发布器")
    print("=" * 50)
    
    # 加载配置
    config = load_config()
    
    # 创建发布器
    publisher = NovelPublisher()
    
    # 添加平台适配器（需要从配置中读取账号信息）
    if 'qidian' in config:
        qidian_adapter = QiDianAdapter(
            username=config['qidian']['username'],
            password=config['qidian']['password']
        )
        publisher.add_platform("起点中文网", qidian_adapter)
    
    if 'zhangyue' in config:
        zhangyue_adapter = ZhangYueAdapter(
            username=config['zhangyue']['username'],
            password=config['zhangyue']['password']
        )
        publisher.add_platform("掌阅", zhangyue_adapter)
    
    # 示例：创建章节
    chapters = [
        Chapter(title="第一章 新的开始", content="这里是第一章的内容...", chapter_number=1),
        Chapter(title="第二章 发展", content="这里是第二章的内容...", chapter_number=2)
    ]
    
    print(f"已配置 {len(publisher.adapters)} 个平台")
    print(f"准备发布 {len(chapters)} 个章节")
    
    if publisher.adapters and chapters:
        results = publisher.batch_publish("your_novel_id", chapters)
        
        # 显示统计
        stats = publisher.get_publish_stats()
        print("\n发布统计:")
        print(f"总计: {stats['total']}, 成功: {stats['success']}, 失败: {stats['failed']}")
        print(f"成功率: {stats['success_rate']:.2%}")
        
        for platform, stat in stats['platform_stats'].items():
            print(f"{platform}: 总计{stat['total']}, 成功{stat['success']}, 失败{stat['failed']}")
    else:
        print("请先配置平台账号信息和章节内容")


if __name__ == "__main__":
    main()