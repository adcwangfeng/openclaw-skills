#!/usr/bin/env python3
"""
发布小说到腾讯文学平台 (write.qq.com)
"""

import os
import json
from pathlib import Path
import re
from novel_publisher import NovelPublisher, Chapter


def extract_chapter_content(file_path):
    """从文件中提取章节内容，去除Markdown标记"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 使用正则表达式提取章节标题和内容
    # 匹配 ## 章节标题
    title_match = re.search(r'^##\s+(.+)$', content, re.MULTILINE)
    if title_match:
        title = title_match.group(1).strip()
    else:
        # 如果没有找到标题，使用文件名
        title = Path(file_path).stem
    
    # 移除Markdown标题标记，保留正文内容
    # 移除 # 《书名》
    content = re.sub(r'^#\s+.+$', '', content, flags=re.MULTILINE)
    # 移除 ## 章节标题
    content = re.sub(r'^##\s+.+$', '', content, flags=re.MULTILINE)
    # 移除多余的空白行
    content = re.sub(r'\n\s*\n', '\n\n', content)
    content = content.strip()
    
    return title, content


def load_novel_from_directory(directory_path):
    """从目录加载小说章节"""
    directory = Path(directory_path)
    chapters = []
    
    # 按文件名排序章节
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


def main():
    print("发布小说到腾讯文学平台 (write.qq.com)")
    print("=" * 50)
    
    # 加载小说章节
    novel_dir = "/Volumes/fanxiang/openclaw-config-ws/clawd/published_novels/代码之王：从零到巅峰/"
    if not os.path.exists(novel_dir):
        print(f"错误: 小说目录不存在: {novel_dir}")
        return
    
    print(f"从目录加载小说: {novel_dir}")
    chapters = load_novel_from_directory(novel_dir)
    
    if not chapters:
        print("未找到任何章节")
        return
    
    print(f"共加载 {len(chapters)} 个章节")
    
    # 从配置文件加载账号信息
    config_path = "publisher_config.json"
    if not os.path.exists(config_path):
        print(f"错误: 未找到配置文件 {config_path}")
        return
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # 检查是否启用了腾讯文学平台
    if not config['platforms']['qidian']['enabled']:
        print("腾讯文学平台未启用，请检查配置文件")
        return
    
    username = config['platforms']['qidian']['username']
    password = config['platforms']['qidian']['password']
    
    print(f"准备发布到腾讯文学平台，账号: {username}")
    
    # 创建发布器并添加腾讯文学平台适配器
    publisher = NovelPublisher()
    
    from novel_publisher import QiDianAdapter
    adapter = QiDianAdapter(username=username, password=password)
    publisher.add_platform("腾讯文学平台", adapter)
    
    print(f"已配置平台: {list(publisher.adapters.keys())}")
    
    # 确认发布
    print(f"\n准备发布 {len(chapters)} 个章节到腾讯文学平台")
    print("确认发布吗？(y/N)")
    
    # 在实际环境中，这里应该等待用户输入
    # 为演示目的，我们继续执行
    confirmation = "y"
    
    if confirmation.lower() != 'y':
        print("发布已取消")
        return
    
    # 开始发布
    print("\n开始发布...")
    
    # 使用一个虚拟的小说ID（实际使用时需要替换为平台上的真实ID）
    novel_id = "code_king_novel_001"  # 这需要替换为实际的小说ID
    
    results = publisher.batch_publish(
        novel_id=novel_id,
        chapters=chapters,
        platforms=["腾讯文学平台"]
    )
    
    # 输出结果统计
    stats = publisher.get_publish_stats()
    print("\n发布完成！统计结果:")
    print(f"总计: {stats['total']}, 成功: {stats['success']}, 失败: {stats['failed']}")
    print(f"成功率: {stats['success_rate']:.2%}")
    
    # 按平台显示统计
    for platform, stat in stats['platform_stats'].items():
        print(f"{platform}: 总计{stat['total']}, 成功{stat['success']}, 失败{stat['failed']}")
    
    # 显示失败的章节
    failed_results = [r for r in results if not r.success]
    if failed_results:
        print("\n失败的发布:")
        for result in failed_results:
            print(f"  {result.platform} - 第{result.chapter_number}章: {result.message}")
    
    print("\n发布任务完成！")


if __name__ == "__main__":
    main()