// 测试技能推荐引擎系统
const skillSystem = require('./index.js');

async function testSkillRecommendationSystem() {
  console.log('🧪 开始测试技能推荐引擎系统\n');
  
  // 模拟用户ID
  const userId = 'test_user_' + Date.now();
  
  try {
    // 测试1: 初始需求描述
    console.log('📋 测试1: 初始需求描述处理');
    const initialResult = await skillSystem.handleInitialRequest(userId, '我需要一个自动化任务管理工具');
    console.log('✅ 初始请求处理成功');
    console.log(`   识别场景: ${initialResult.sceneType}`);
    console.log(`   生成问题数: ${initialResult.questions.length}`);
    console.log('');
    
    // 测试2: 处理用户答案
    console.log('📋 测试2: 处理用户答案');
    const answers = {
      detailedNeeds: '我需要每天自动检查邮件并生成报告',
      complexity: '中等复杂度',
      frequency: '每天一次'
    };
    const answerResult = await skillSystem.handleUserAnswers(userId, answers);
    console.log('✅ 答案处理和技能匹配成功');
    console.log(`   匹配技能数: ${answerResult.skills.length}`);
    console.log(`   推荐技能: ${answerResult.skills.map(s => s.name).join(', ')}`);
    console.log('');
    
    // 测试3: 技能选择
    console.log('📋 测试3: 技能选择和打包');
    const selectionResult = await skillSystem.handleSkillSelection(userId, answerResult.skills[0].id);
    console.log('✅ 技能选择和打包成功');
    console.log(`   选择技能: ${selectionResult.skill.name}`);
    console.log(`   包路径: ${selectionResult.packagePath}`);
    console.log('');
    
    console.log('🎉 系统功能测试完成！');
    console.log('💡 技能推荐引擎已准备就绪，可以处理真实的用户请求。');
    
  } catch (error) {
    console.error('❌ 测试过程中出现错误:', error.message);
    console.error('   详细错误:', error.stack);
  }
}

// 运行测试
testSkillRecommendationSystem().catch(error => {
  console.error('测试执行错误:', error);
});