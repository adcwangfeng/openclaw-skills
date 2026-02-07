# 技能推荐引擎 - 详细技术参考

## 架构概述

技能推荐引擎采用模块化架构，包含以下核心组件：

### 1. 问题生成器 (Question Generator)
- 根据用户初始描述生成针对性问题
- 支持多种场景类型（自动化、数据、通信、监控等）
- 动态调整问题以获得更多信息

### 2. 技能匹配器 (Skill Matcher)
- 基于语义分析匹配最适合的技能
- 支持复杂需求的多维度匹配
- 提供匹配置信度评分

### 3. 标准化模板 (Skill Template)
- 生成符合npm标准的技能包
- 包含完整的文件结构和文档
- 支持自定义配置选项

### 4. 安全配置管理 (Config Manager)
- 加密存储敏感信息
- 环境变量管理
- 配置验证功能

### 5. GitHub处理器 (Github Handler)
- 自动创建GitHub仓库
- 安全上传技能包
- 支持多种仓库类型

## API接口

### 主要方法
- `handleInitialRequest(userId, description)` - 处理初始需求描述
- `handleUserAnswers(userId, answers)` - 处理用户答案并匹配技能
- `handleSkillSelection(userId, skillId)` - 处理技能选择并打包
- `handleGithubUpload(userId, githubInfo)` - 处理GitHub上传

### 返回格式
```javascript
{
  type: 'questions' | 'skill_options' | 'packaging_complete' | 'upload_complete',
  message: '描述信息',
  // 其他相关字段
}
```

## 配置向导

配置向导负责收集必要的认证信息：

### GitHub配置
- 用户名
- 邮箱
- Personal Access Token (repo权限)

### 可选服务
- OpenAI API Key
- Slack Bot Token
- Telegram Bot Token
- Discord Bot Token

## 安全特性

### 敏感信息保护
- 所有敏感数据存储在本地加密配置文件
- 不在日志或聊天中显示敏感信息
- 环境变量安全管理

### 认证流程
- 使用GitHub Personal Access Token
- 遵循最小权限原则
- 安全的API调用机制

## 最佳实践

### 技能开发
- 遵循npm包标准
- 包含完整的文档和示例
- 提供测试用例
- 清晰的错误处理

### 用户体验
- 提供清晰的引导流程
- 实时进度反馈
- 详细的错误信息
- 成功确认

## 扩展性

系统设计为高度可扩展：
- 新技能模板可轻松添加
- 支持多种输出格式
- 模块化设计便于定制
- 可扩展的匹配算法