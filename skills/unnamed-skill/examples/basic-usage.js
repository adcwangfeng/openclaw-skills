// 示例：基本用法
const skillSystem = require('../index.js');

async function basicExample() {
  console.log('=== 技能推荐引擎基本用法示例 ===\n');
  
  // 模拟用户ID
  const userId = 'example_user_123';
  
  // 初始请求：描述需要的技能
  const description = '自动化数据备份系统';
  
  console.log(`📝 用户描述: ${description}\n`);
  
  try {
    // 处理初始请求
    const result = await skillSystem.handleInitialRequest(userId, description);
    
    console.log(`🎯 场景类型: ${result.sceneType}`);
    console.log(`❓ 问题数量: ${result.questions.length}`);
    console.log('📋 问题列表:');
    result.questions.forEach((q, i) => {
      console.log(`   ${i + 1}. ${q.question}`);
    });
    console.log('');
    
    // 模拟用户回答
    const mockAnswers = {
      q1: '每天自动备份服务器上的重要数据',
      q2: '中等复杂度，需要支持多种文件格式',
      q3: '每天凌晨2点执行'
    };
    
    console.log('✅ 模拟用户回答:');
    Object.entries(mockAnswers).forEach(([qid, answer]) => {
      console.log(`   ${qid}: ${answer}`);
    });
    console.log('');
    
    // 处理用户答案
    const skillResult = await skillSystem.handleUserAnswers(userId, mockAnswers);
    
    console.log(`💡 推荐技能数量: ${skillResult.skills.length}`);
    console.log('🏆 推荐的技能方案:');
    skillResult.skills.forEach((skill, index) => {
      console.log(`   ${index + 1}. ${skill.name}`);
      console.log(`      描述: ${skill.description}`);
      console.log(`      类别: ${skill.category}`);
      console.log(`      复杂度: ${skill.complexity}`);
      console.log(`      预估时间: ${skill.estimatedTime}`);
      console.log('');
    });
    
    console.log('🎉 示例执行完成！');
    
  } catch (error) {
    console.error('❌ 示例执行失败:', error.message);
  }
}

// 运行示例
basicExample();