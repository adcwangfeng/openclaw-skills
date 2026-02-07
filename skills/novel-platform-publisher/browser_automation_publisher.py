#!/usr/bin/env python3
"""
使用浏览器自动化发布小说到腾讯文学平台
基于我们在小红书API监控工具中使用的浏览器自动化技术
"""

import time
import json
from pathlib import Path
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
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


def setup_chrome_driver():
    """设置Chrome驱动程序"""
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # 尝试创建WebDriver实例
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        return driver
    except Exception as e:
        print(f"无法创建Chrome WebDriver: {e}")
        return None


def browser_publish_to_write_qq(username, password, chapters):
    """使用浏览器自动化发布到腾讯文学平台"""
    driver = setup_chrome_driver()
    if not driver:
        print("浏览器自动化发布失败：无法启动Chrome驱动")
        return []
    
    try:
        print("正在访问腾讯文学平台登录页面...")
        driver.get("https://write.qq.com/portal/login")
        time.sleep(3)
        
        # 等待页面加载并查找登录表单元素
        print("查找登录表单...")
        
        # 尝试多种可能的用户名输入框定位方式
        username_selectors = [
            (By.NAME, "username"),
            (By.NAME, "email"),
            (By.NAME, "loginName"),
            (By.ID, "username"),
            (By.ID, "email"),
            (By.CSS_SELECTOR, "input[type='text']"),
            (By.CSS_SELECTOR, "input[placeholder*='用户名' i]"),
            (By.CSS_SELECTOR, "input[placeholder*='邮箱' i]"),
            (By.CSS_SELECTOR, "input[placeholder*='账号' i]")
        ]
        
        username_element = None
        for selector in username_selectors:
            try:
                username_element = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located(selector)
                )
                break
            except:
                continue
        
        if not username_element:
            print("未找到用户名输入框")
            return []
        
        # 尝试多种可能的密码输入框定位方式
        password_selectors = [
            (By.NAME, "password"),
            (By.ID, "password"),
            (By.CSS_SELECTOR, "input[type='password']"),
            (By.CSS_SELECTOR, "input[placeholder*='密码' i]")
        ]
        
        password_element = None
        for selector in password_selectors:
            try:
                password_element = driver.find_element(*selector)
                break
            except:
                continue
        
        if not password_element:
            print("未找到密码输入框")
            return []
        
        # 输入用户名和密码
        print("输入登录信息...")
        username_element.clear()
        username_element.send_keys(username)
        
        password_element.clear()
        password_element.send_keys(password)
        
        # 尝试多种可能的登录按钮定位方式
        login_selectors = [
            (By.XPATH, "//button[contains(text(), '登录') or contains(text(), 'Login')]"),
            (By.XPATH, "//input[@type='submit' and (@value='登录' or @value='Login')]"),
            (By.CSS_SELECTOR, "button[type='submit']"),
            (By.CSS_SELECTOR, "[class*='login-btn' i]"),
            (By.CSS_SELECTOR, "[class*='submit' i]"),
            (By.CSS_SELECTOR, "[class*='button' i][class*='primary' i]")
        ]
        
        login_button = None
        for selector in login_selectors:
            try:
                login_button = driver.find_element(*selector)
                if login_button.is_displayed() and login_button.is_enabled():
                    break
            except:
                continue
        
        if login_button:
            print("点击登录按钮...")
            login_button.click()
        else:
            print("未找到登录按钮，尝试提交表单...")
            password_element.submit()
        
        time.sleep(5)
        
        # 检查是否登录成功（通过URL或页面元素判断）
        current_url = driver.current_url
        print(f"当前URL: {current_url}")
        
        if "login" in current_url or "auth" in current_url:
            print("登录可能失败，请检查用户名和密码")
            return []
        
        print("登录成功，进入创作页面...")
        
        # 导航到创作页面
        driver.get("https://write.qq.com/portal/article")
        time.sleep(5)
        
        results = []
        
        # 逐章发布
        for chapter in chapters:
            print(f"正在发布章节: {chapter.title}")
            
            # 尝试找到"新建文章"或"发布新章节"按钮
            new_article_selectors = [
                (By.XPATH, "//a[contains(text(), '新建') or contains(text(), '发布') or contains(text(), '文章')]"),
                (By.XPATH, "//button[contains(text(), '新建') or contains(text(), '发布')]"),
                (By.CSS_SELECTOR, "[class*='new' i]"),
                (By.CSS_SELECTOR, "[class*='create' i]"),
                (By.CSS_SELECTOR, "[class*='publish' i]")
            ]
            
            new_article_button = None
            for selector in new_article_selectors:
                try:
                    new_article_button = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable(selector)
                    )
                    if new_article_button.is_displayed():
                        break
                except:
                    continue
            
            if new_article_button:
                new_article_button.click()
                time.sleep(3)
            else:
                print(f"未找到新建文章按钮，跳过章节: {chapter.title}")
                results.append({
                    'chapter': chapter.chapter_number,
                    'title': chapter.title,
                    'success': False,
                    'message': '未找到新建文章按钮'
                })
                continue
            
            # 查找标题输入框
            title_selectors = [
                (By.NAME, "title"),
                (By.NAME, "articleTitle"),
                (By.ID, "title"),
                (By.ID, "article-title"),
                (By.CSS_SELECTOR, "input[placeholder*='标题' i]"),
                (By.CSS_SELECTOR, "input[type='text']")
            ]
            
            title_element = None
            for selector in title_selectors:
                try:
                    title_element = WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located(selector)
                    )
                    break
                except:
                    continue
            
            if title_element:
                title_element.clear()
                title_element.send_keys(chapter.title)
            else:
                print(f"未找到标题输入框，跳过章节: {chapter.title}")
                results.append({
                    'chapter': chapter.chapter_number,
                    'title': chapter.title,
                    'success': False,
                    'message': '未找到标题输入框'
                })
                continue
            
            # 查找内容输入框（通常是富文本编辑器）
            content_selectors = [
                (By.NAME, "content"),
                (By.NAME, "articleContent"),
                (By.ID, "content"),
                (By.ID, "editor"),
                (By.CLASS_NAME, "editor"),
                (By.TAG_NAME, "textarea"),
                (By.CSS_SELECTOR, "[class*='content' i]"),
                (By.CSS_SELECTOR, "[class*='editor' i]")
            ]
            
            content_element = None
            for selector in content_selectors:
                try:
                    content_element = WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located(selector)
                    )
                    break
                except:
                    continue
            
            if content_element:
                # 清空内容框并输入新内容
                driver.execute_script("arguments[0].value = arguments[1];", content_element, chapter.content)
                driver.execute_script("arguments[0].dispatchEvent(new Event('input'));", content_element)
            else:
                print(f"未找到内容输入框，跳过章节: {chapter.title}")
                results.append({
                    'chapter': chapter.chapter_number,
                    'title': chapter.title,
                    'success': False,
                    'message': '未找到内容输入框'
                })
                continue
            
            # 查找发布按钮
            publish_selectors = [
                (By.XPATH, "//button[contains(text(), '发布') or contains(text(), '保存') or contains(text(), '提交')]"),
                (By.CSS_SELECTOR, "[class*='publish' i]"),
                (By.CSS_SELECTOR, "[class*='save' i]"),
                (By.CSS_SELECTOR, "[class*='submit' i]")
            ]
            
            publish_button = None
            for selector in publish_selectors:
                try:
                    publish_button = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable(selector)
                    )
                    if publish_button.is_displayed():
                        break
                except:
                    continue
            
            if publish_button:
                publish_button.click()
                time.sleep(3)
                
                # 检查发布是否成功（通过URL变化或成功提示）
                success_indicators = [
                    "发布成功",
                    "保存成功",
                    "已发布",
                    "已保存"
                ]
                
                page_source = driver.page_source
                success = any(indicator in page_source for indicator in success_indicators)
                
                results.append({
                    'chapter': chapter.chapter_number,
                    'title': chapter.title,
                    'success': success,
                    'message': '发布成功' if success else '发布可能失败'
                })
            else:
                results.append({
                    'chapter': chapter.chapter_number,
                    'title': chapter.title,
                    'success': False,
                    'message': '未找到发布按钮'
                })
            
            # 返回文章列表页面
            driver.get("https://write.qq.com/portal/article")
            time.sleep(3)
        
        print("浏览器自动化发布完成！")
        return results
        
    except Exception as e:
        print(f"浏览器自动化发布过程中发生错误: {e}")
        return []
    
    finally:
        driver.quit()


def main():
    print("浏览器自动化发布工具")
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
    
    print(f"准备使用浏览器自动化发布到腾讯文学平台，账号: {username}")
    
    # 执行浏览器自动化发布
    results = browser_publish_to_write_qq(username, password, chapters)
    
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
            print(f"  第{result['chapter']}章《{result['title']}》: {status} - {result['message']}")
    else:
        print("没有收到发布结果，请检查浏览器自动化过程")


if __name__ == "__main__":
    main()