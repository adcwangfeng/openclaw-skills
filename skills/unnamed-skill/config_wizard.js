// 配置向导
const readline = require('readline');
const ConfigManager = require('./config.js');
const fs = require('fs');
const path = require('path');

class ConfigWizard {
  constructor() {
    this.configManager = new ConfigManager();
    this.rl = readline.createInterface({
      input: process.stdin,
      output: process.stdout
    });
  }

  // 询问用户输入
  async question(prompt) {
    return new Promise((resolve) => {
      this.rl.question(prompt, resolve);
    });
  }

  // 运行配置向导
  async run() {
    console.log('🔧 欢迎使用 OpenClaw 技能推荐引擎配置向导');
    console.log('');
    
    try {
      // GitHub配置
      console.log('📋 首先配置 GitHub 访问权限');
      console.log('(需要创建 GitHub Personal Access Token)');
      console.log('请参考: https://docs.github.com/en/authentication/keeping-your-account-secure/managing-your-personal-access-tokens');
      console.log('');
      
      const githubUsername = await this.question('请输入您的 GitHub 用户名: ');
      const githubEmail = await this.question('请输入您的 GitHub 邮箱: ');
      const githubToken = await this.question('请输入您的 GitHub Token: ');
      
      // 保存GitHub配置
      await this.configManager.saveSecureConfig('github', {
        username: githubUsername.trim(),
        email: githubEmail.trim()
      });
      
      this.configManager.saveEnvVariable('GITHUB_TOKEN', githubToken.trim());
      
      console.log('✅ GitHub 配置已保存');
      console.log('');
      
      // 其他可选服务配置
      const setupMore = await this.question('是否要配置其他服务？(y/N): ');
      
      if (setupMore.toLowerCase().startsWith('y')) {
        console.log('');
        console.log('📋 可选服务配置');
        
        // OpenAI API (可选)
        const setupOpenAI = await this.question('是否配置 OpenAI API? (y/N): ');
        if (setupOpenAI.toLowerCase().startsWith('y')) {
          const openaiKey = await this.question('请输入 OpenAI API Key: ');
          this.configManager.saveEnvVariable('OPENAI_API_KEY', openaiKey.trim());
          console.log('✅ OpenAI API 配置已保存');
        }
        
        // Slack Bot (可选)
        const setupSlack = await this.question('是否配置 Slack Bot? (y/N): ');
        if (setupSlack.toLowerCase().startsWith('y')) {
          const slackToken = await this.question('请输入 Slack Bot Token: ');
          this.configManager.saveEnvVariable('SLACK_BOT_TOKEN', slackToken.trim());
          console.log('✅ Slack Bot 配置已保存');
        }
        
        // Telegram Bot (可选)
        const setupTelegram = await this.question('是否配置 Telegram Bot? (y/N): ');
        if (setupTelegram.toLowerCase().startsWith('y')) {
          const telegramToken = await this.question('请输入 Telegram Bot Token: ');
          this.configManager.saveEnvVariable('TELEGRAM_BOT_TOKEN', telegramToken.trim());
          console.log('✅ Telegram Bot 配置已保存');
        }
        
        // Discord Bot (可选)
        const setupDiscord = await this.question('是否配置 Discord Bot? (y/N): ');
        if (setupDiscord.toLowerCase().startsWith('y')) {
          const discordToken = await this.question('请输入 Discord Bot Token: ');
          this.configManager.saveEnvVariable('DISCORD_BOT_TOKEN', discordToken.trim());
          console.log('✅ Discord Bot 配置已保存');
        }
      }
      
      console.log('');
      console.log('🎉 配置完成！');
      console.log('');
      console.log('📁 配置文件位置:');
      console.log(`   - 环境变量: ${this.configManager.getEnvFilePath()}`);
      console.log('   - 敏感配置: ~/.openclaw/skill_configs.json');
      console.log('');
      console.log('💡 提示: 您可以随时重新运行此配置向导来修改设置');
      console.log('🔒 安全: 敏感信息已加密存储，不会在日志中显示');
      
    } catch (error) {
      console.error('❌ 配置过程中出现错误:', error.message);
    } finally {
      this.rl.close();
    }
  }
  
  // 验证配置
  async validateConfig() {
    console.log('🔍 验证配置...');
    
    const githubConfig = this.configManager.getSecureConfig('github');
    const githubToken = this.configManager.getEnvVariable('GITHUB_TOKEN');
    
    const validation = {
      github: {
        hasUsername: !!(githubConfig && githubConfig.username),
        hasEmail: !!(githubConfig && githubConfig.email),
        hasToken: !!githubToken,
        complete: !!(githubConfig && githubConfig.username && githubConfig.email && githubToken)
      }
    };
    
    console.log('');
    console.log('📋 配置验证结果:');
    console.log(`   GitHub 配置完整性: ${validation.github.complete ? '✅ 完整' : '❌ 不完整'}`);
    console.log(`   - 用户名: ${validation.github.hasUsername ? '✅' : '❌'}`);
    console.log(`   - 邮箱: ${validation.github.hasEmail ? '✅' : '❌'}`);
    console.log(`   - Token: ${validation.github.hasToken ? '✅' : '❌'}`);
    
    return validation;
  }
}

module.exports = ConfigWizard;