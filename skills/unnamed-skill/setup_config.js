#!/usr/bin/env node

// 配置向导启动脚本
const ConfigWizard = require('./config_wizard.js');

async function runSetup() {
  console.log('🔧 OpenClaw 技能推荐引擎配置向导');
  console.log('');
  
  const wizard = new ConfigWizard();
  await wizard.run();
}

// 运行配置向导
runSetup().catch(error => {
  console.error('❌ 配置向导运行失败:', error.message);
  process.exit(1);
});