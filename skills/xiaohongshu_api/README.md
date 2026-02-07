# 小红书API技能包

这是一个用于分析和调用小红书API的技能包，旨在通过直接API调用替代不稳定的浏览器自动化方案。

## 包含内容

- `SKILL.md`: 技能描述文件
- `IMPLEMENTATION_PLAN.md`: 详细实施计划
- `scripts/capture_api.sh`: API请求捕获分析脚本（基础版本）
- `scripts/monitor_and_capture.sh`: 自动化API监控与捕获脚本（增强版本）
- `xhs_api_analyzer.py`: Python封装的分析器工具
- `config/template.ini`: API配置模板
- `README.md`: 本文件

## 使用方法

### 方式一：基础API分析
1. 运行基础分析脚本：
   ```bash
   bash scripts/capture_api.sh
   ```

2. 按照提示在浏览器中执行操作并记录API请求

3. 将分析结果保存以供后续使用

### 方式二：自动化API监控（推荐）
1. 运行自动化监控脚本：
   ```bash
   bash scripts/monitor_and_capture.sh
   ```

2. 脚本将自动打开小红书网页版

3. 按照提示执行操作并记录API请求

4. 脚本自动生成分析报告

### 方式三：Python工具调用
1. 运行Python封装的分析器：
   ```bash
   python3 xhs_api_analyzer.py
   ```

## 优势

- **自动化**: 自动打开浏览器并指导操作流程
- **稳定性**: 直接API调用，不受UI变化影响
- **效率**: 避免页面加载和DOM操作开销
- **可维护性**: 清晰的API接口定义
- **可扩展性**: 模块化设计，易于添加新功能
- **易用性**: 一键式操作，简化API分析过程

## 注意事项

- 遵守小红书的使用条款和服务协议
- 控制请求频率，避免触发反爬虫机制
- 妥善保管认证信息，避免泄露
- 定期检查API变更，及时更新实现

## 后续计划

- 实现完整的API调用封装
- 添加错误处理和重试机制
- 集成到OpenClaw的工具系统
- 支持更多小红书功能
- 实现自动化的API调用工具集