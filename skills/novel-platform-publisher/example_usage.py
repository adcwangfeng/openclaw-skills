#!/usr/bin/env python3
"""
小说平台发布器使用示例
"""

from novel_publisher import NovelPublisher, Chapter, QiDianAdapter, ZhangYueAdapter
import json
import os


def load_credentials():
    """从配置文件加载凭证"""
    config_path = "publisher_config.json"
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def example_publish_single_chapter():
    """发布单章示例"""
    print("=== 单章发布示例 ===")
    
    # 创建发布器
    publisher = NovelPublisher()
    
    # 从配置加载账号信息（示例中使用假数据）
    config = load_credentials()
    if config:
        if config.get('platforms', {}).get('qidian', {}).get('enabled'):
            qidian_creds = config['platforms']['qidian']
            qidian_adapter = QiDianAdapter(
                username=qidian_creds['username'],
                password=qidian_creds['password']
            )
            publisher.add_platform("起点中文网", qidian_adapter)
        
        if config.get('platforms', {}).get('zhangyue', {}).get('enabled'):
            zhangyue_creds = config['platforms']['zhangyue']
            zhangyue_adapter = ZhangYueAdapter(
                username=zhangyue_creds['username'],
                password=zhangyue_creds['password']
            )
            publisher.add_platform("掌阅", zhangyue_adapter)
    else:
        print("未找到配置文件，使用示例数据...")
        # 示例账号（实际使用时请替换为真实账号）
        qidian_adapter = QiDianAdapter(
            username="example_user",
            password="example_pass"
        )
        publisher.add_platform("起点中文网", qidian_adapter)
    
    # 创建章节
    chapter = Chapter(
        title="第一章 测试章节",
        content="这是一个测试章节的内容。\n\n这里是一些正文内容。\n\n章节结束。",
        chapter_number=1
    )
    
    # 发布到指定平台
    results = publisher.batch_publish(
        novel_id="test_novel_123",
        chapters=[chapter],
        platforms=["起点中文网"]  # 只发布到起点
    )
    
    # 输出结果
    for result in results:
        status = "✓ 成功" if result.success else "✗ 失败"
        print(f"{status} | {result.platform} | 第{result.chapter_number}章: {result.message}")


def example_batch_publish():
    """批量发布示例"""
    print("\n=== 批量发布示例 ===")
    
    # 创建发布器和适配器
    publisher = NovelPublisher()
    
    # 示例适配器（实际使用时请配置真实账号）
    qidian_adapter = QiDianAdapter(
        username="example_user",
        password="example_pass"
    )
    publisher.add_platform("起点中文网", qidian_adapter)
    
    # 创建多个章节
    chapters = []
    for i in range(1, 4):  # 创建3章
        content = f"第{i}章的内容如下：\n\n这是第{i}章的正文内容。\n\n内容继续...\n\n第{i}章完。"
        chapter = Chapter(
            title=f"第{i}章 章节标题",
            content=content,
            chapter_number=i,
            word_count=len(content)
        )
        chapters.append(chapter)
    
    # 批量发布
    results = publisher.batch_publish(
        novel_id="batch_test_novel",
        chapters=chapters
    )
    
    # 输出结果统计
    stats = publisher.get_publish_stats()
    print(f"\n发布统计:")
    print(f"总计: {stats['total']}, 成功: {stats['success']}, 失败: {stats['failed']}")
    print(f"成功率: {stats['success_rate']:.2%}")


def example_create_config():
    """创建配置文件示例"""
    print("\n=== 创建配置文件示例 ===")
    
    config = {
        "platforms": {
            "qidian": {
                "enabled": True,
                "username": "your_actual_username",
                "password": "your_actual_password",
                "custom_settings": {
                    "auto_timing": False,
                    "timing_hours": [9, 15, 21],
                    "word_count_check": True
                }
            }
        },
        "default_settings": {
            "request_interval": 3,
            "retry_times": 3,
            "retry_delay": 5
        }
    }
    
    with open("publisher_config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    print("配置文件 'publisher_config.json' 已创建，请填入真实账号信息")


def main():
    """主函数"""
    print("小说平台发布器使用示例")
    print("=" * 50)
    
    # 创建配置文件示例
    example_create_config()
    
    # 单章发布示例
    example_publish_single_chapter()
    
    # 批量发布示例
    example_batch_publish()
    
    print("\n=== 使用说明 ===")
    print("1. 首先编辑 publisher_config.json 文件，填入平台账号信息")
    print("2. 运行发布器进行章节发布")
    print("3. 检查发布结果和统计信息")
    print("4. 根据需要调整发布策略")


if __name__ == "__main__":
    main()