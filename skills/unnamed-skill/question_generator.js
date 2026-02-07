// 智能提问模块
class QuestionGenerator {
  constructor() {
    // 不同场景类型的典型问题
    this.sceneQuestions = {
      automation: [
        "您希望通过自动化解决什么具体问题？",
        "您期望这个自动化系统有多复杂？",
        "您希望它多久运行一次？"
      ],
      data: [
        "您需要处理什么类型的数据？",
        "您期望得到什么样的分析结果？",
        "数据更新频率如何？"
      ],
      communication: [
        "您希望通过什么渠道进行沟通？",
        "您需要处理什么样的信息？",
        "交互的频率如何？"
      ],
      monitoring: [
        "您需要监控什么指标或服务？",
        "监控的频率和精度要求如何？",
        "出现问题时您希望如何接收通知？"
      ],
      management: [
        "您需要管理哪些资源或任务？",
        "管理的复杂度和规模如何？",
        "您需要哪些报告或可视化功能？"
      ],
      integration: [
        "您需要连接哪些现有系统？",
        "数据流转的方向是怎样的？",
        "集成的实时性要求如何？"
      ],
      general: [
        "您希望这个系统实现什么目标？",
        "您的技术背景如何？",
        "您期望的使用频率如何？"
      ]
    };
  }

  // 根据初步描述判断场景类型
  determineSceneType(description) {
    const desc = description.toLowerCase();
    
    if (desc.includes('automat') || desc.includes('自动')) {
      return 'automation';
    } else if (desc.includes('data') || desc.includes('数据') || desc.includes('分析')) {
      return 'data';
    } else if (desc.includes('chat') || desc.includes('bot') || desc.includes('聊天') || desc.includes('沟通')) {
      return 'communication';
    } else if (desc.includes('monitor') || desc.includes('监控') || desc.includes('track') || desc.includes('追踪')) {
      return 'monitoring';
    } else if (desc.includes('manag') || desc.includes('管理') || desc.includes('organiz') || desc.includes('整理')) {
      return 'management';
    } else if (desc.includes('integrat') || desc.includes('整合') || desc.includes('connect') || desc.includes('连接')) {
      return 'integration';
    } else {
      return 'general';
    }
  }

  // 生成针对场景的三个问题
  generateQuestions(description) {
    const sceneType = this.determineSceneType(description);
    const questions = this.sceneQuestions[sceneType];
    
    // 返回该场景类型的三个问题，格式化为对象数组
    return {
      sceneType,
      questions: questions.slice(0, 3).map((question, index) => ({
        id: `q${index + 1}`,
        question: question,
        type: 'text'
      })),
      description
    };
  }

  // 获取后续细化问题
  getFollowUpQuestions(sceneType, initialAnswers) {
    switch(sceneType) {
      case 'automation':
        return [
          "您有哪些重复性任务可以被自动化？",
          "您希望自动化流程如何触发？",
          "您需要人工审核环节吗？"
        ];
      case 'data':
        return [
          "您的数据源是结构化还是非结构化？",
          "您需要实时分析还是批处理？",
          "您希望结果以何种形式呈现？"
        ];
      case 'communication':
        return [
          "您需要处理文本、语音还是多媒体信息？",
          "您需要多语言支持吗？",
          "您需要与多个用户同时交互吗？"
        ];
      case 'monitoring':
        return [
          "您需要监控系统性能还是业务指标？",
          "您需要历史数据趋势分析吗？",
          "您需要预测性监控功能吗？"
        ];
      case 'management':
        return [
          "您需要分配任务还是跟踪进度？",
          "您需要权限管理功能吗？",
          "您需要协作功能吗？"
        ];
      case 'integration':
        return [
          "您需要双向数据同步还是单向传输？",
          "您需要错误处理和重试机制吗？",
          "您需要数据转换或清洗功能吗？"
        ];
      default:
        return [
          "您的预期完成时间是多久？",
          "您有预算或资源限制吗？",
          "您有现有的系统或工具需要集成吗？"
        ];
    }
  }
}

module.exports = QuestionGenerator;