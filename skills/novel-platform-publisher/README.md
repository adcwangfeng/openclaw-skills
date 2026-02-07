# 小说平台发布技能

这是一个用于发布小说章节到各大平台的技能，支持阅文集团、掌阅等主流小说平台。

## 功能特性

- 章节发布（手动或自动化）
- 多平台支持（阅文、掌阅等）
- 发布状态跟踪
- 发布统计分析

## 支持的平台

- 腾讯文学平台 (write.qq.com) - 包括起点中文网
- QQ阅读
- 掌阅
- 微信读书
- 其他主流小说平台

## 安装依赖

```bash
pip3 install requests beautifulsoup4 lxml
```

## 使用方法

### 1. 配置平台账号信息

编辑 `publisher_config.json` 文件，填入您的平台账号信息：

```json
{
  "platforms": {
    "qidian": {
      "enabled": true,
      "username": "your_username",
      "password": "your_password",
      "custom_settings": {
        "auto_timing": false,
        "timing_hours": [9, 15, 21],
        "word_count_check": true
      }
    }
  }
}
```

### 2. 准备小说章节内容

将小说章节文件放在指定目录：
`/Volumes/fanxiang/openclaw-config-ws/clawd/published_novels/您的书名/`

### 3. 发布到腾讯文学平台 (write.qq.com)

由于腾讯文学平台有极强的反爬虫机制，我们提供多种发布方式：

#### 手动发布（强烈推荐）
这是最可靠的方法，完全绕过反爬虫检测：
1. 访问 https://write.qq.com/portal/login
2. 使用您的账号登录
3. 进入创作页面：https://write.qq.com/portal/article
4. 逐章发布您的内容

完整的手动发布指南（含章节全文）：
```bash
cat manual_publish_guide_with_content.md
```

#### 浏览器自动化发布
如果您有Selenium环境：
```bash
python3 browser_automation_publisher.py
```

#### 智能API发布
尝试绕过反爬虫机制：
```bash
python3 smart_publisher.py
```

#### 高级API发布
使用更复杂的请求模式：
```bash
python3 advanced_api_publisher.py
```

### 4. 生成发布指南

运行以下命令生成详细发布指南：
```bash
python3 browser_publisher.py
```

## 发布策略建议

根据我们的测试，腾讯文学平台(write.qq.com)具有极强的反爬虫机制：

1. **首选策略**：手动发布（最稳定可靠，100%成功）
2. **备选策略**：浏览器自动化（需配合真人操作）
3. **实验策略**：API发布（可能受限制，成功率较低）

## 安全说明

- 所有认证信息请妥善保管
- 遵守各平台使用条款
- 注意发布频率，避免触发反爬虫机制
- 确保内容原创性

## 网络连接说明

由于腾讯文学平台等文学网站有较强的反爬虫机制，API直连可能无法正常工作。我们提供了多种发布方式：

1. 手动发布（最稳定）
2. 浏览器自动化
3. API直连（可能受限）

## 注意事项

- 请确保拥有发布内容的版权
- 遵守各平台的内容发布规范
- 手动发布是最稳定的方式
- 避免过于频繁的发布操作
- 配置文件请妥善保管

## 后续开发

- 集成浏览器自动化技术
- 支持更多文学平台
- 提供更完善的错误处理
- 优化发布流程