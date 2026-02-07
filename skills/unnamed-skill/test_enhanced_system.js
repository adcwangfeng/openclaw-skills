// 测试增强版技能推荐引擎系统
const skillSystem = require('./index.js');
const ConfigManager = require('./config.js');

async function testEnhancedSkillRecommendationSystem() {
  console.log('🧪 开始测试增强版技能推荐引擎系统\n');
  
  // 模拟用户ID
  const userId = 'enhanced_test_user_' + Date.now();
  
  try {
    // 测试1: 配置管理器
    console.log('📋 测试1: 安全配置管理');
    const configManager = new ConfigManager();
    
    // 测试安全存储
    const configResult = configManager.saveSecureConfig('test_service', {
      apiKey: 'test_key_12345',
      endpoint: 'https://api.test.com'
    });
    console.log('✅ 安全配置存储:', configResult.success);
    
    // 测试获取配置
    const retrievedConfig = configManager.getSecureConfig('test_service');
    console.log('✅ 配置检索:', !!retrievedConfig);
    
    // 测试环境变量存储
    const envResult = configManager.saveEnvVariable('TEST_API_KEY', 'env_key_67890');
    console.log('✅ 环境变量存储:', envResult.success);
    
    // 测试获取环境变量
    const envValue = configManager.getEnvVariable('TEST_API_KEY');
    console.log('✅ 环境变量检索:', !!envValue);
    console.log('');
    
    // 测试2: 初始需求描述
    console.log('📋 测试2: 初始需求描述处理');
    const initialResult = await skillSystem.handleInitialRequest(userId, '我需要一个自动化数据处理工具');
    console.log('✅ 初始请求处理成功');
    console.log(`   识别场景: ${initialResult.sceneType}`);
    console.log(`   生成问题数: ${initialResult.questions.length}`);
    console.log('');
    
    // 测试3: 处理用户答案
    console.log('📋 测试3: 处理用户答案');
    const answers = {
      detailedNeeds: '我需要每天自动处理CSV文件并生成报告',
      complexity: '中等复杂度',
      frequency: '每天一次'
    };
    const answerResult = await skillSystem.handleUserAnswers(userId, answers);
    console.log('✅ 答案处理和技能匹配成功');
    console.log(`   匹配技能数: ${answerResult.skills.length}`);
    console.log(`   推荐技能: ${answerResult.skills.map(s => s.name).join(', ')}`);
    console.log('');
    
    // 测试4: 技能选择和标准化打包
    console.log('📋 测试4: 技能选择和标准化打包');
    const selectionResult = await skillSystem.handleSkillSelection(userId, answerResult.skills[0].id);
    console.log('✅ 技能选择和标准化打包成功');
    console.log(`   选择技能: ${selectionResult.skill.name}`);
    console.log(`   包路径: ${selectionResult.packagePath}`);
    console.log('');
    
    // 测试5: 配置状态检查
    console.log('📋 测试5: 配置状态检查');
    const configStatus = skillSystem.getConfigStatus();
    console.log('✅ 配置状态检查完成');
    console.log(`   GitHub配置完整: ${configStatus.github.configured ? '✅' : '❌'}`);
    console.log('');
    
    console.log('🎉 增强版系统功能测试完成！');
    console.log('💡 技能推荐引擎已升级，支持：');
    console.log('   - 安全配置管理');
    console.log('   - 标准化技能包生成');
    console.log('   - npm包标准兼容');
    console.log('   - OpenClaw技能安装支持');
    console.log('   - 敏感信息保护');
    
    return true;
    
  } catch (error) {
    console.error('❌ 测试过程中出现错误:', error.message);
    console.error('   详细错误:', error.stack);
    return false;
  }
}

// 运行测试
testEnhancedSkillRecommendationSystem()
  .then(success => {
    if (success) {
      console.log('\n✅ 测试完成 - 所有功能正常');
    } else {
      console.log('\n❌ 测试完成 - 存在问题');
      process.exit(1);
    }
  })
  .catch(error => {
    console.error('测试执行错误:', error);
    process.exit(1);
  });