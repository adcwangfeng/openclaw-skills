#!/usr/bin/env node

const fs = require('fs');
const path = require('path');
const readline = require('readline');

// 导入技能推荐系统
const skillSystem = require('./index.js');

// 创建命令行接口
const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

// 解析命令行参数
const args = process.argv.slice(2);
const command = args[0];

async function run() {
  switch(command) {
    case 'recommend':
      await handleRecommendCommand(args.slice(1));
      break;
    case 'info':
      await handleInfoCommand();
      break;
    case 'setup':
      await handleSetupCommand();
      break;
    case '--help':
    case 'help':
      showHelp();
      break;
    default:
      if (!command) {
        await startInteractiveMode();
      } else {
        console.log(`❌ 未知命令: ${command}`);
        showHelp();
        process.exit(1);
      }
  }
  
  rl.close();
}

async function startInteractiveMode() {
  console.log("🤖 欢迎使用技能推荐引擎！");
  console.log("💡 请描述您需要的技能或功能：");
  
  const description = await question(">");
  
  try {
    const userId = `cli_${Date.now()}`;
    const result = await skillSystem.handleInitialRequest(userId, description);
    
    console.log(`\n${result.message}\n`);
    
    for (let i = 0; i < result.questions.length; i++) {
      const q = result.questions[i];
      console.log(`${i + 1}. ${q.question}`);
      const answer = await question("您的回答: ");
      result.answers = result.answers || {};
      result.answers[q.id] = answer;
    }
    
    // 处理答案并获取技能推荐
    const skillResult = await skillSystem.handleUserAnswers(userId, result.answers);
    console.log(`\n${skillResult.message}\n`);
    
    skillResult.skills.forEach((skill, index) => {
      console.log(`${index + 1}. ${skill.name}`);
      console.log(`   描述: ${skill.description}`);
      console.log(`   复杂度: ${skill.complexity}`);
      console.log(`   预估时间: ${skill.estimatedTime}\n`);
    });
    
    const choice = await question("请选择一个技能 (输入数字): ");
    const selectedSkill = skillResult.skills[parseInt(choice) - 1];
    
    if (selectedSkill) {
      console.log("\n📦 正在为您创建技能包...");
      const packageResult = await skillSystem.handleSkillSelection(userId, selectedSkill.id);
      console.log(`\n${packageResult.message}`);
      
      const confirm = await question("是否要上传到GitHub? (y/N): ");
      if (confirm.toLowerCase() === 'y' || confirm.toLowerCase() === 'yes') {
        console.log("\n🔗 请提供GitHub信息以便上传:");
        const username = await question("GitHub用户名: ");
        const token = await question("GitHub Token: ", true); // 隐藏输入
        const email = await question("GitHub邮箱: ");
        const repoName = await question("仓库名称 (回车使用默认): ") || selectedSkill.id;
        
        const uploadResult = await skillSystem.handleGithubUpload(userId, {
          username,
          token,
          email,
          repoName
        });
        
        console.log(`\n${uploadResult.message}`);
      }
    }
  } catch (error) {
    console.error(`❌ 错误: ${error.message}`);
    process.exit(1);
  }
}

async function handleRecommendCommand(args) {
  if (args.length === 0) {
    console.log("❌ 请提供技能描述");
    console.log("用法: skill-recommendation-engine recommend \"<技能描述>\"");
    process.exit(1);
  }
  
  const description = args.join(' ');
  const userId = `cli_${Date.now()}`;
  
  try {
    const result = await skillSystem.handleInitialRequest(userId, description);
    console.log(`场景类型: ${result.sceneType}`);
    console.log(`问题数量: ${result.questions.length}`);
    console.log("问题列表:");
    result.questions.forEach((q, i) => {
      console.log(`  ${i + 1}. ${q.question}`);
    });
  } catch (error) {
    console.error(`❌ 错误: ${error.message}`);
    process.exit(1);
  }
}

async function handleInfoCommand() {
  try {
    const info = skillSystem.getInfo();
    console.log("=== 技能推荐引擎信息 ===");
    console.log(`名称: ${info.name}`);
    console.log(`版本: ${info.version || 'N/A'}`);
    console.log(`支持技能数: ${info.totalSkills}`);
    console.log("核心能力:");
    info.capabilities.forEach(cap => {
      console.log(`  - ${cap}`);
    });
    
    const configStatus = skillSystem.getConfigStatus();
    console.log("\n=== 配置状态 ===");
    console.log(`GitHub配置完整: ${configStatus.github.configured ? '✅' : '❌'}`);
  } catch (error) {
    console.error(`❌ 错误: ${error.message}`);
    process.exit(1);
  }
}

async function handleSetupCommand() {
  console.log("🔧 启动配置向导...");
  console.log("💡 请运行: node setup_config.js");
  // 这里只是提示用户运行现有的配置向导
}

function showHelp() {
  console.log(`
🤖 技能推荐引擎 CLI

用法:
  skill-recommendation-engine [command]

命令:
  recommend "<description>"    根据描述推荐技能
  info                        显示系统信息
  setup                       启动配置向导
  help                        显示帮助信息

示例:
  skill-recommendation-engine recommend "自动化任务管理工具"
  skill-recommendation-engine info
  skill-recommendation-engine

交互模式:
  直接运行命令进入交互模式，系统将引导您完成技能推荐和创建过程。
  `);
}

// 辅助函数：获取用户输入
function question(prompt, hideInput = false) {
  return new Promise((resolve) => {
    if (hideInput) {
      // 隐藏输入模式（用于密码等敏感信息）
      process.stdin.setRawMode(true);
      process.stdin.setEncoding('utf8');
      process.stdout.write(prompt);
      
      let input = '';
      process.stdin.on('data', (chunk) => {
        const char = chunk.toString();
        if (char === '\n' || char === '\r') {
          process.stdin.setRawMode(false);
          process.stdout.write('\n');
          resolve(input);
        } else if (char === '\u0003') { // Ctrl+C
          process.exit();
        } else if (char === '\u007f') { // Backspace
          if (input.length > 0) {
            input = input.slice(0, -1);
            process.stdout.write('\b \b');
          }
        } else {
          input += char;
          process.stdout.write('*');
        }
      });
    } else {
      rl.question(prompt, (answer) => {
        resolve(answer);
      });
    }
  });
}

// 运行程序
run().catch(error => {
  console.error(`❌ 程序执行错误: ${error.message}`);
  process.exit(1);
});