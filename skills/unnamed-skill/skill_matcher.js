// 技能匹配算法
class SkillMatcher {
  constructor() {
    // 预定义的技能模板库
    this.skillTemplates = [
      {
        id: 'automation-workflow',
        name: '自动化工作流',
        category: 'automation',
        description: '创建自动化任务流程，提高工作效率',
        keywords: ['automate', 'workflow', 'task', 'schedule', 'repeat', '自动', '流程', '任务', '定时', '重复'],
        components: ['scheduler', 'executor', 'logger', 'notifier'],
        complexity: 'medium',
        estimatedTime: '几天到几周'
      },
      {
        id: 'data-analyzer',
        name: '数据分析器',
        category: 'data',
        description: '处理和分析数据，生成可视化报告',
        keywords: ['analyze', 'data', 'report', 'visualize', 'insight', '分析', '数据', '报告', '可视化', '洞察'],
        components: ['parser', 'processor', 'visualizer', 'reporter'],
        complexity: 'high',
        estimatedTime: '几周到几个月'
      },
      {
        id: 'chat-bot',
        name: '智能聊天机器人',
        category: 'communication',
        description: '创建智能对话系统，支持多渠道交互',
        keywords: ['chat', 'bot', 'conversation', 'dialogue', '聊天', '机器人', '对话', '交互'],
        components: ['nlp', 'response-generator', 'channel-integration', 'memory'],
        complexity: 'high',
        estimatedTime: '几周到几个月'
      },
      {
        id: 'system-monitor',
        name: '系统监控器',
        category: 'monitoring',
        description: '监控系统性能和业务指标，提供预警通知',
        keywords: ['monitor', 'track', 'alert', 'performance', '监控', '追踪', '预警', '性能'],
        components: ['collector', 'analyzer', 'alerter', 'dashboard'],
        complexity: 'medium',
        estimatedTime: '几天到几周'
      },
      {
        id: 'task-manager',
        name: '任务管理系统',
        category: 'management',
        description: '管理任务分配、进度跟踪和团队协作',
        keywords: ['manage', 'task', 'project', 'track', 'organize', '管理', '任务', '项目', '跟踪', '组织'],
        components: ['scheduler', 'tracker', 'collaborator', 'reporter'],
        complexity: 'high',
        estimatedTime: '几周到几个月'
      },
      {
        id: 'api-integrator',
        name: 'API集成器',
        category: 'integration',
        description: '连接不同系统，实现数据同步和功能集成',
        keywords: ['integrate', 'api', 'connect', 'sync', 'link', '集成', '接口', '连接', '同步'],
        components: ['connector', 'mapper', 'validator', 'sync-engine'],
        complexity: 'high',
        estimatedTime: '几周到几个月'
      },
      {
        id: 'notification-center',
        name: '通知中心',
        category: 'communication',
        description: '统一管理多渠道通知，确保信息及时传达',
        keywords: ['notify', 'alert', 'message', 'notification', '通知', '提醒', '消息'],
        components: ['dispatcher', 'channel-manager', 'template-engine', 'tracker'],
        complexity: 'low',
        estimatedTime: '几天'
      },
      {
        id: 'file-processor',
        name: '文件处理器',
        category: 'automation',
        description: '自动处理各种格式的文件，执行转换或分析',
        keywords: ['file', 'process', 'convert', 'document', '文件', '处理', '转换', '文档'],
        components: ['parser', 'converter', 'validator', 'organizer'],
        complexity: 'medium',
        estimatedTime: '几天到几周'
      },
      {
        id: 'report-generator',
        name: '报告生成器',
        category: 'data',
        description: '自动化生成各类业务报告，支持多种格式',
        keywords: ['report', 'generate', 'document', 'summary', '报告', '生成', '文档', '总结'],
        components: ['data-source', 'template-engine', 'formatter', 'exporter'],
        complexity: 'low',
        estimatedTime: '几天'
      },
      {
        id: 'event-tracker',
        name: '事件追踪器',
        category: 'monitoring',
        description: '追踪业务事件，生成统计数据和趋势分析',
        keywords: ['track', 'event', 'log', 'analytics', '追踪', '事件', '日志', '分析'],
        components: ['logger', 'aggregator', 'analyzer', 'visualizer'],
        complexity: 'medium',
        estimatedTime: '几天到几周'
      }
    ];
  }

  // 根据描述匹配最相关的技能
  matchSkills(description, answers = []) {
    const allText = (description + ' ' + answers.join(' ')).toLowerCase();
    
    // 计算每个技能的匹配分数
    const scoredSkills = this.skillTemplates.map(skill => {
      let score = 0;
      
      // 关键词匹配
      skill.keywords.forEach(keyword => {
        if (allText.includes(keyword)) {
          score += 2;
        }
      });
      
      // 类别匹配
      if (this.categoryMatch(description, skill.category)) {
        score += 1;
      }
      
      return { ...skill, score };
    });
    
    // 按分数排序，取前三名
    const topSkills = scoredSkills
      .filter(skill => skill.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, 3);
    
    // 如果没有匹配到高分技能，返回通用选项
    if (topSkills.length === 0) {
      return this.skillTemplates.slice(0, 3);
    }
    
    // 如果匹配到的技能不足3个，补充相关技能
    if (topSkills.length < 3) {
      const remainingSkills = this.skillTemplates
        .filter(skill => !topSkills.find(top => top.id === skill.id))
        .sort((a, b) => b.score - a.score)
        .slice(0, 3 - topSkills.length);
      
      return [...topSkills, ...remainingSkills];
    }
    
    return topSkills;
  }

  // 辅助函数：类别匹配
  categoryMatch(description, category) {
    const desc = description.toLowerCase();
    
    switch(category) {
      case 'automation':
        return desc.includes('automat') || desc.includes('自动') || desc.includes('repeat') || desc.includes('重复');
      case 'data':
        return desc.includes('data') || desc.includes('数据') || desc.includes('analy') || desc.includes('分析');
      case 'communication':
        return desc.includes('chat') || desc.includes('聊天') || desc.includes('communicat') || desc.includes('沟通');
      case 'monitoring':
        return desc.includes('monitor') || desc.includes('监控') || desc.includes('track') || desc.includes('追踪');
      case 'management':
        return desc.includes('manag') || desc.includes('管理') || desc.includes('organiz') || desc.includes('组织');
      case 'integration':
        return desc.includes('integrat') || desc.includes('整合') || desc.includes('connect') || desc.includes('连接');
      default:
        return false;
    }
  }

  // 获取技能详细信息
  getSkillDetails(skillId) {
    return this.skillTemplates.find(skill => skill.id === skillId);
  }
}

module.exports = SkillMatcher;