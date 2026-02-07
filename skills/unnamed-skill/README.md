# 技能推荐引擎

智能技能推荐系统，根据用户场景自动推荐最合适的3个技能方案，并支持自动打包和GitHub托管。

## Install

```bash
npx openclaw-skills add https://github.com/adcwangfeng/skill-recommendation-engine
```

或者通过 OpenClaw:

```bash
openclaw skills add https://github.com/adcwangfeng/skill-recommendation-engine
```

## Usage

```bash
# 启动技能推荐引擎
node index.js

# 运行测试
npm test

# 初始化配置
npm run setup
```

## Example

```javascript
const skillSystem = require('openclaw-skill-recommendation-engine');

// 处理用户初始请求
const result = await skillSystem.handleInitialRequest(userId, description);

// 处理用户答案
const answersResult = await skillSystem.handleUserAnswers(userId, answers);

// 处理技能选择
const selectionResult = await skillSystem.handleSkillSelection(userId, skillId);

// 处理GitHub上传
const uploadResult = await skillSystem.handleGithubUpload(userId, githubInfo);
```

## Safety

⚠️ **重要安全说明**:

- 该技能会创建本地文件和目录用于技能包生成
- 该技能会连接GitHub进行仓库创建和文件上传
- 所有敏感配置（如GitHub token）都通过安全配置管理器处理
- 不会删除或修改用户现有文件，仅在指定目录中创建新文件
- 所有网络操作都需要用户显式确认

## License

MIT License

## Contributing

欢迎贡献！请随时提交 Pull Request。

## Support

如果遇到任何问题，请在 GitHub 仓库中提交 issue。