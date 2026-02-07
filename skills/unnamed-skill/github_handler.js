// GitHub自动托管功能
const fs = require('fs');
const path = require('path');
const { exec } = require('child_process');
const util = require('util');
const execPromise = util.promisify(exec);
const ConfigManager = require('./config.js');

class GithubHandler {
  constructor() {
    this.configManager = new ConfigManager();
    this.githubConfig = {
      username: '',
      token: '',
      email: ''
    };
  }

  // 从安全配置中加载GitHub配置
  async loadConfig() {
    const config = this.configManager.getSecureConfig('github');
    if (config) {
      this.githubConfig = {
        username: config.username || '',
        token: config.token || this.configManager.getEnvVariable('GITHUB_TOKEN') || '',
        email: config.email || ''
      };
    }
  }

  // 设置GitHub配置（安全存储）
  async setConfig(username, token, email) {
    // 保存到安全配置
    const configResult = this.configManager.saveSecureConfig('github', {
      username,
      email
    });
    
    // 保存token到环境变量
    const tokenResult = this.configManager.saveEnvVariable('GITHUB_TOKEN', token);
    
    if (!configResult.success || !tokenResult.success) {
      throw new Error('Failed to save configuration securely');
    }
    
    // 加载配置
    await this.loadConfig();
    
    // 配置git
    if (username && email) {
      try {
        await execPromise(`git config --global user.name "${username}"`);
        await execPromise(`git config --global user.email "${email}"`);
        console.log('✅ Git配置已更新');
      } catch (error) {
        console.error('❌ Git配置失败:', error.message);
      }
    }
    
    return { success: true, message: 'GitHub配置已安全保存' };
  }

  // 检查GitHub配置是否完整
  isConfigComplete() {
    return this.githubConfig.username && this.githubConfig.token && this.githubConfig.email;
  }

  // 创建GitHub仓库
  async createRepo(repoName, description = '') {
    if (!this.isConfigComplete()) {
      throw new Error('GitHub配置不完整，请先设置用户名、令牌和邮箱');
    }

    const { username, token } = this.githubConfig;
    
    try {
      // 使用GitHub API创建仓库
      const response = await fetch('https://api.github.com/user/repos', {
        method: 'POST',
        headers: {
          'Authorization': `token ${token}`,
          'Accept': 'application/vnd.github.v3+json',
          'User-Agent': 'OpenClaw-Skill-Manager'
        },
        body: JSON.stringify({
          name: repoName,
          description: description || `OpenClaw Skill: ${repoName}`,
          private: false,
          auto_init: true,
          gitignore_template: 'Node',
          license_template: 'mit'
        })
      });

      if (!response.ok) {
        throw new Error(`GitHub API错误: ${response.status} ${response.statusText}`);
      }

      const repoData = await response.json();
      console.log(`✅ GitHub仓库已创建: ${repoData.html_url}`);
      
      return {
        success: true,
        repoUrl: repoData.html_url,
        cloneUrl: repoData.clone_url,
        message: `仓库 ${repoName} 创建成功`
      };
    } catch (error) {
      console.error('❌ 创建GitHub仓库失败:', error.message);
      throw error;
    }
  }

  // 将技能包上传到GitHub
  async uploadSkillToGithub(skillDir, repoName, description = '') {
    if (!this.isConfigComplete()) {
      throw new Error('GitHub配置不完整，请先设置用户名、令牌和邮箱');
    }

    try {
      // 创建仓库
      const repoResult = await this.createRepo(repoName, description);
      
      // 克隆仓库到临时目录
      const tempDir = path.join('/tmp', `openclaw_${repoName}_${Date.now()}`);
      const cloneUrl = repoResult.cloneUrl;
      
      console.log('📦 克隆仓库...');
      await execPromise(`git clone ${cloneUrl} "${tempDir}"`);
      
      // 复制技能文件到仓库
      console.log('📁 复制技能文件...');
      await execPromise(`cp -r "${skillDir}/." "${tempDir}/"`);
      
      // 进入仓库目录并提交
      console.log(' committing files...');
      await execPromise(`cd "${tempDir}" && git add .`);
      await execPromise(`cd "${tempDir}" && git config user.name "${this.githubConfig.username}"`);
      await execPromise(`cd "${tempDir}" && git config user.email "${this.githubConfig.email}"`);
      await execPromise(`cd "${tempDir}" && git commit -m "Initial commit: ${repoName} skill package"`);
      await execPromise(`cd "${tempDir}" && git push origin main`);
      
      console.log(`✅ 技能包已上传到GitHub: ${repoResult.repoUrl}`);
      
      // 清理临时目录
      setTimeout(() => {
        execPromise(`rm -rf "${tempDir}"`).catch(console.error);
      }, 5000); // 延迟清理，确保操作完成
      
      return {
        success: true,
        repoUrl: repoResult.repoUrl,
        message: `技能包已成功上传到GitHub仓库`
      };
    } catch (error) {
      console.error('❌ 上传到GitHub失败:', error.message);
      throw error;
    }
  }

  // 检查GitHub连接
  async checkConnection() {
    if (!this.githubConfig.token) {
      return { success: false, message: '未配置GitHub令牌' };
    }

    try {
      const response = await fetch('https://api.github.com/user', {
        headers: {
          'Authorization': `token ${this.githubConfig.token}`,
          'User-Agent': 'OpenClaw-Skill-Manager'
        }
      });

      if (!response.ok) {
        return { success: false, message: `认证失败: ${response.status}` };
      }

      const userData = await response.json();
      return {
        success: true,
        username: userData.login,
        message: `已连接到GitHub用户: ${userData.login}`
      };
    } catch (error) {
      return { success: false, message: `连接失败: ${error.message}` };
    }
  }
}

module.exports = GithubHandler;