#!/usr/bin/env node

// 技能推荐引擎主入口
const SkillRecommendationEngine = require('./engine.js');
const ConfigManager = require('./config.js');

class SkillRecommendationSystem {
  constructor() {
    this.engine = new SkillRecommendationEngine();
    this.configManager = new ConfigManager();
    this.currentSessions = new Map(); // 存储当前用户会话
    
    // 检查配置完整性
    this.checkConfigSetup();
  }

  // 检查配置设置
  checkConfigSetup() {
    const githubConfig = this.configManager.getSecureConfig('github');
    const githubToken = this.configManager.getEnvVariable('GITHUB_TOKEN');
    
    const isConfigured = githubConfig && githubConfig.username && githubConfig.email && githubToken;
    
    if (!isConfigured) {
      console.log('⚠️  警告: 系统尚未配置，请运行配置向导');
      console.log('💡 运行: node config_wizard.js 进行配置');
      console.log('');
    } else {
      console.log('✅ 配置检查: 所有必需配置项已设置');
    }
  }

  // 验证必需配置
  validateRequiredConfig() {
    const githubConfig = this.configManager.getSecureConfig('github');
    const githubToken = this.configManager.getEnvVariable('GITHUB_TOKEN');
    
    const missing = [];
    
    if (!githubConfig || !githubConfig.username) missing.push('GitHub Username');
    if (!githubConfig || !githubConfig.email) missing.push('GitHub Email');
    if (!githubToken) missing.push('GitHub Token');
    
    if (missing.length > 0) {
      throw new Error(`缺少必需配置: ${missing.join(', ')}. 请运行配置向导进行设置。`);
    }
    
    return true;
  }

  // 处理用户初始请求
  async handleInitialRequest(userId, description) {
    // 验证配置
    this.validateRequiredConfig();
    
    console.log(`🚀 开始处理用户 ${userId} 的技能推荐请求: ${description}`);
    
    // 创建新会话
    const session = this.engine.startSession(userId, description);
    this.currentSessions.set(userId, session.sessionId);
    
    // 返回初始问题
    return {
      type: 'questions',
      sessionId: session.sessionId,
      sceneType: session.sceneType,
      questions: session.questions,
      message: `我识别到您的需求属于"${this.formatSceneType(session.sceneType)}"类别，让我通过几个问题来更好地理解您的具体需求：`
    };
  }

  // 处理用户答案
  async handleUserAnswers(userId, answers) {
    const sessionId = this.currentSessions.get(userId);
    if (!sessionId) {
      throw new Error('未找到活动会话，请重新开始');
    }
    
    console.log(`📝 处理用户 ${userId} 的答案:`, answers);
    
    // 收集答案并匹配技能
    const result = this.engine.collectAnswersAndMatch(sessionId, answers);
    
    // 返回匹配的技能选项
    return {
      type: 'skill_options',
      skills: result.skills.map((skill, index) => ({
        id: skill.id,
        name: skill.name,
        description: skill.description,
        category: skill.category,
        complexity: skill.complexity,
        estimatedTime: skill.estimatedTime,
        ranking: index + 1
      })),
      message: '根据您的需求，我为您推荐以下3个最匹配的技能方案，请选择其中一个：'
    };
  }

  // 处理用户技能选择
  async handleSkillSelection(userId, skillId) {
    const sessionId = this.currentSessions.get(userId);
    if (!sessionId) {
      throw new Error('未找到活动会话，请重新开始');
    }
    
    console.log(`✅ 用户 ${userId} 选择了技能: ${skillId}`);
    
    // 选择技能并打包
    const result = await this.engine.selectAndPackage(sessionId, skillId);
    
    return {
      type: 'packaging_complete',
      skill: result.skill,
      packagePath: result.packageResult.skillDir,
      message: `好的！正在为您创建"${result.skill.name}"技能包...\n✅ 符合最佳实践的标准化技能包已成功创建在: ${result.packageResult.skillDir}\n\n接下来，我需要您提供GitHub账户信息以便自动上传托管：`
    };
  }

  // 处理GitHub上传
  async handleGithubUpload(userId, githubInfo) {
    const sessionId = this.currentSessions.get(userId);
    if (!sessionId) {
      throw new Error('未找到活动会话，请重新开始');
    }
    
    console.log(`🔗 用户 ${userId} 请求上传到GitHub`);
    
    const { username, token, email, repoName } = githubInfo;
    
    // 执行GitHub上传
    const result = await this.engine.uploadToGithub(
      sessionId,
      username,
      token,
      email,
      repoName
    );
    
    // 清理会话
    this.currentSessions.delete(userId);
    
    return {
      type: 'upload_complete',
      repoUrl: result.uploadResult.uploadResult.repoUrl,
      packagePath: result.packagePath,
      message: `🎉 太棒了！您的定制技能包已成功上传到GitHub！\n\n📦 本地路径: ${result.packagePath}\n🌐 GitHub仓库: ${result.uploadResult.uploadResult.repoUrl}\n\n您的专属技能包现在已经在线托管，符合npm包标准，支持通过 'npx openclaw-skills add' 命令安装！`
    };
  }

  // 格式化场景类型为中文
  formatSceneType(sceneType) {
    const mapping = {
      automation: '自动化',
      data: '数据分析',
      communication: '通信交互',
      monitoring: '监控追踪',
      management: '管理协调',
      integration: '系统集成',
      general: '通用'
    };
    return mapping[sceneType] || sceneType;
  }

  // 获取系统信息
  getInfo() {
    return this.engine.getInfo();
  }

  // 获取当前会话状态
  getSessionStatus(userId) {
    const sessionId = this.currentSessions.get(userId);
    if (!sessionId) {
      return null;
    }
    return this.engine.getSessionStatus(sessionId);
  }
  
  // 获取配置状态
  getConfigStatus() {
    const githubConfig = this.configManager.getSecureConfig('github');
    const githubToken = this.configManager.getEnvVariable('GITHUB_TOKEN');
    
    return {
      github: {
        configured: !!(githubConfig && githubConfig.username && githubConfig.email && githubToken),
        hasUsername: !!(githubConfig && githubConfig.username),
        hasEmail: !!(githubConfig && githubConfig.email),
        hasToken: !!githubToken
      }
    };
  }
}

// 创建全局实例
const skillSystem = new SkillRecommendationSystem();

// 导出系统
module.exports = skillSystem;

// 如果直接运行此文件，则启动系统
if (require.main === module) {
  console.log("🚀 技能推荐引擎已启动");
  console.log("💡 系统功能:");
  console.log("   - 智能提问以了解用户需求");
  console.log("   - 匹配最合适的技能方案");
  console.log("   - 生成符合npm标准的技能包");
  console.log("   - 安全配置管理（敏感信息不暴露）");
  console.log("   - 一键上传至GitHub托管");
  console.log("   - 支持通过'npx openclaw-skills add'安装");
  
  const info = skillSystem.getInfo();
  console.log(`\n📊 系统统计:`);
  console.log(`   - 支持技能类型: ${info.totalSkills} 种`);
  console.log(`   - 核心能力: ${info.capabilities.join(', ')}`);
  
  // 显示配置状态
  const configStatus = skillSystem.getConfigStatus();
  console.log(`\n🔐 配置状态:`);
  console.log(`   - GitHub配置完整: ${configStatus.github.configured ? '✅' : '❌'}`);
  if (!configStatus.github.configured) {
    console.log(`   - 提示: 请运行配置向导完成设置`);
    console.log(`   - 命令: node ${__dirname}/config_wizard.js`);
  }
}