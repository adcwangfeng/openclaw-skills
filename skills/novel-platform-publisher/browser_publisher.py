#!/usr/bin/env python3
"""
使用浏览器自动化发布小说到平台
"""

import json
import time
from pathlib import Path
import re


def load_novel_from_directory(directory_path):
    """从目录加载小说章节"""
    directory = Path(directory_path)
    chapters = []
    
    # 按文件名排序章节
    chapter_files = sorted(directory.glob("*.txt"))
    
    for i, file_path in enumerate(chapter_files, 1):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取章节标题
        title_match = re.search(r'^##\s+(.+)$', content, re.MULTILINE)
        if title_match:
            title = title_match.group(1).strip()
        else:
            title = Path(file_path).stem
        
        # 清理内容，移除markdown标记
        lines = content.split('\n')
        cleaned_lines = []
        for line in lines:
            # 移除标题行
            if not (line.startswith('# ') or line.startswith('## ')):
                cleaned_lines.append(line)
        
        cleaned_content = '\n'.join(cleaned_lines).strip()
        
        from novel_publisher import Chapter
        chapter = Chapter(
            title=title,
            content=cleaned_content,
            chapter_number=i
        )
        chapters.append(chapter)
        print(f"加载章节 {i}: {title}")
    
    return chapters


def generate_manual_instructions():
    """生成手动发布指南"""
    guide = """
# 起点中文网手动发布指南

由于自动发布可能受到反爬虫机制限制，以下是手动发布步骤：

## 1. 登录起点作家专区
- 访问：https://writer.qidian.com
- 使用您的账号登录

## 2. 选择要发布的小说
- 在作家专区找到您要发布小说的书籍
- 点击进入书籍管理页面

## 3. 发布章节步骤
- 点击"发布新章节"或"新建章节"
- 输入章节标题：{章节标题}
- 粘贴章节内容：{章节内容}
- 选择章节属性（是否VIP、收费等）
- 点击"发布"或"保存并发布"

## 4. 按顺序发布以下章节：

"""
    return guide


def create_browser_automation_guide():
    """创建浏览器自动化发布指南"""
    guide = """
# 浏览器自动化发布指南

如果您希望通过浏览器自动化来发布小说，请按以下步骤操作：

## 1. 准备工作
- 确保Chrome浏览器已安装
- 安装Chrome扩展（如我们之前创建的小红书API监控工具）
- 登录起点作家专区

## 2. 发布流程
1. 打开起点作家专区
2. 进入您的书籍管理页面
3. 准序逐章发布以下内容：

"""
    return guide


def main():
    print("浏览器自动化发布准备")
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
    
    print(f"\n共加载 {len(chapters)} 个章节")
    print("\n章节列表:")
    for chapter in chapters:
        print(f"  {chapter.chapter_number}. {chapter.title} ({len(chapter.content)} 字)")
    
    # 生成发布指南
    manual_guide = generate_manual_instructions()
    print("\n" + manual_guide)
    
    for i, chapter in enumerate(chapters, 1):
        print(f"\n### 第{i}章: {chapter.title} ###")
        print(f"标题: {chapter.title}")
        print(f"内容预览: {chapter.content[:200]}...")
        print(f"字数: {chapter.word_count}")
        print("-" * 40)
    
    # 提供浏览器自动化选项
    print("\n" + "="*50)
    print("浏览器自动化选项:")
    print("1. 手动复制粘贴发布（推荐，可绕过反爬虫）")
    print("2. 使用浏览器扩展进行自动化发布")
    print("3. 等待网络环境改善后尝试API发布")
    
    print("\n建议使用手动发布方式，因为文学网站通常有较强的反爬虫机制。")
    print("发布时请注意遵守平台的发布规范和频率限制。")


if __name__ == "__main__":
    main()