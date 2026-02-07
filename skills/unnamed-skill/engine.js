// 核心推荐引擎
const QuestionGenerator = require('./question_generator.js');
const SkillMatcher = require('./skill_matcher.js');
const Packager = require('./packager.js');
const GithubHandler = require('./github_handler.js');
const SkillTemplate = require('./skill_template.js');

class SkillRecommendationEngine {
  constructor() {
    this.questionGenerator = new QuestionGenerator();
    this.skillMatcher = new SkillMatcher();
    this.packager = new Packager();
    this.githubHandler = new GithubHandler();
    this.skillTemplate = new SkillTemplate();
    
    // 存储会话状态
    this.sessions = new Map();
  }

  // 开始一个新的推荐会话
  startSession(userId, initialDescription) {
    const sessionId = `${userId}_${Date.now()}`;
    
    this.sessions.set(sessionId, {
      userId,
      initialDescription,
      stage: 'questions', // questions, matching, packaging, github
      questions: this.questionGenerator.generateQuestions(initialDescription),
      answers: { initialDescription },
      selectedSkill: null,
      skillPackage: null,
      createdAt: new Date()
    });
    
    return {
      sessionId,
      sceneType: this.sessions.get(sessionId).questions.sceneType,
      questions: this.sessions.get(sessionId).questions.questions
    };
  }

  // 获取下一轮问题
  getNextQuestions(sessionId) {
    const session = this.sessions.get(sessionId);
    if (!session || session.stage !== 'questions') {
      return null;
    }
    
    // 这里我们可以添加更多的上下文感知问题
    const sceneType = session.questions.sceneType;
    const followUpQuestions = this.questionGenerator.getFollowUpQuestions(
      sceneType, 
      Object.values(session.answers)
    );
    
    // 更新会话阶段
    session.stage = 'matching';
    
    return {
      sceneType: session.questions.sceneType,
      questions: followUpQuestions
    };
  }

  // 收集答案并匹配技能
  collectAnswersAndMatch(sessionId, answers) {
    const session = this.sessions.get(sessionId);
    if (!session) {
      throw new Error('无效的会话ID');
    }
    
    // 合并答案
    Object.assign(session.answers, answers);
    
    // 匹配技能
    const matchedSkills = this.skillMatcher.matchSkills(
      session.initialDescription,
      Object.values(answers)
    );
    
    session.stage = 'matching';
    
    return {
      skills: matchedSkills,
      answers: session.answers
    };
  }

  // 用户选择技能后打包
  async selectAndPackage(sessionId, skillId) {
    const session = this.sessions.get(sessionId);
    if (!session) {
      throw new Error('无效的会话ID');
    }
    
    // 获取选中的技能详情
    const skillInfo = this.skillMatcher.getSkillDetails(skillId);
    if (!skillInfo) {
      throw new Error('无效的技能ID');
    }
    
    session.selectedSkill = skillInfo;
    session.stage = 'packaging';
    
    // 使用标准化模板创建技能包
    const standardizedSkillInfo = {
      id: skillInfo.id,
      name: skillInfo.name,
      description: skillInfo.description,
      version: '1.0.0',
      keywords: [skillInfo.category],
      features: [`Handles ${skillInfo.category} tasks`, 'Automated processing', 'Configurable options'],
      configuration: 'Configurable via config.json',
      className: skillInfo.name.replace(/\s+/g, ''),
      capabilities: [skillInfo.description],
      usage: 'Import and use in OpenClaw environment',
      exampleCommands: [`new ${skillInfo.name.replace(/\s+/g, '')}()`],
      files: ['index.js', 'config.json', 'README.md', 'package.json'],
      setupInstructions: 'Run npm install after cloning'
    };
    
    // 生成标准化技能包
    const packageResult = this.skillTemplate.generateStandardSkill({
      ...standardizedSkillInfo,
      path: `/Users/wangfeng/.openclaw/skills/${skillInfo.id}`,
      author: 'OpenClaw User',
      license: 'MIT',
      repository: `https://github.com/adcwangfeng/${skillInfo.id}`,
      settings: {},
      endpoints: {},
      permissions: []
    });
    
    session.skillPackage = packageResult;
    
    return {
      success: true,
      skill: skillInfo,
      packageResult,
      message: `标准化技能包 "${skillInfo.name}" 已成功创建`
    };
  }

  // 上传到GitHub
  async uploadToGithub(sessionId, githubUsername, githubToken, githubEmail, customRepoName = null) {
    const session = this.sessions.get(sessionId);
    if (!session || !session.skillPackage) {
      throw new Error('无效的会话或未创建技能包');
    }
    
    // 设置GitHub配置（安全存储）
    await this.githubHandler.setConfig(githubUsername, githubToken, githubEmail);
    
    // 确认仓库名称
    const repoName = customRepoName || session.selectedSkill.id;
    
    // 上传到GitHub
    const uploadResult = await this.githubHandler.uploadSkillToGithub(
      session.skillPackage.skillDir,
      repoName,
      `OpenClaw Skill Package: ${session.selectedSkill.name}`
    );
    
    session.stage = 'completed';
    
    return {
      success: true,
      uploadResult,
      packagePath: session.skillPackage.skillDir,
      message: `技能包已成功上传到GitHub仓库`
    };
  }

  // 获取会话状态
  getSessionStatus(sessionId) {
    const session = this.sessions.get(sessionId);
    if (!session) {
      return null;
    }
    
    return {
      sessionId,
      stage: session.stage,
      sceneType: session.questions?.sceneType,
      selectedSkill: session.selectedSkill?.name,
      createdAt: session.createdAt
    };
  }

  // 获取推荐引擎信息
  getInfo() {
    return {
      name: 'Skill Recommendation Engine',
      version: '1.0.0',
      capabilities: [
        '智能提问',
        '技能匹配',
        '标准化打包',
        '安全配置管理',
        'GitHub托管'
      ],
      totalSkills: this.skillMatcher.skillTemplates.length
    };
  }
}

module.exports = SkillRecommendationEngine;