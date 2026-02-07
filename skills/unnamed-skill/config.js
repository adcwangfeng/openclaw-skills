// 安全配置管理模块
const fs = require('fs');
const path = require('path');

class ConfigManager {
  constructor() {
    this.configDir = path.join(process.env.HOME || '/tmp', '.openclaw');
    this.configFile = path.join(this.configDir, 'skill_configs.json');
    this.envFile = path.join(this.configDir, '.env');
    
    // 确保配置目录存在
    if (!fs.existsSync(this.configDir)) {
      fs.mkdirSync(this.configDir, { recursive: true });
    }
    
    // 初始化配置文件
    if (!fs.existsSync(this.configFile)) {
      fs.writeFileSync(this.configFile, '{}', 'utf8');
    }
    
    // 初始化环境文件
    if (!fs.existsSync(this.envFile)) {
      fs.writeFileSync(this.envFile, '# OpenClaw Skill Environment Variables\n', 'utf8');
    }
  }

  // 保存敏感配置到安全位置
  saveSecureConfig(key, configData) {
    const configs = this.getAllConfigs();
    configs[key] = configData;
    
    fs.writeFileSync(this.configFile, JSON.stringify(configs, null, 2), 'utf8');
    return { success: true, message: `Configuration for ${key} saved securely` };
  }

  // 获取敏感配置
  getSecureConfig(key) {
    const configs = this.getAllConfigs();
    return configs[key] || null;
  }

  // 获取所有配置
  getAllConfigs() {
    try {
      const content = fs.readFileSync(this.configFile, 'utf8');
      return JSON.parse(content);
    } catch (error) {
      return {};
    }
  }

  // 保存环境变量到 .env 文件
  saveEnvVariable(key, value) {
    try {
      let content = fs.readFileSync(this.envFile, 'utf8');
      
      // 检查是否已存在该变量
      const lines = content.split('\n');
      const existingIndex = lines.findIndex(line => line.startsWith(`${key}=`));
      
      if (existingIndex !== -1) {
        // 更新现有变量
        lines[existingIndex] = `${key}="${value}"`;
      } else {
        // 添加新变量
        lines.push(`${key}="${value}"`);
      }
      
      content = lines.join('\n');
      fs.writeFileSync(this.envFile, content, 'utf8');
      
      return { success: true, message: `Environment variable ${key} saved` };
    } catch (error) {
      return { success: false, message: `Failed to save environment variable: ${error.message}` };
    }
  }

  // 从 .env 文件获取环境变量
  getEnvVariable(key) {
    try {
      const content = fs.readFileSync(this.envFile, 'utf8');
      const lines = content.split('\n');
      const line = lines.find(l => l.startsWith(`${key}=`));
      
      if (line) {
        // 提取值（去除引号）
        const value = line.split('=')[1].trim();
        return value.replace(/(^"|"$)/g, ''); // 移除首尾引号
      }
      
      return null;
    } catch (error) {
      return null;
    }
  }

  // 获取 .env 文件路径
  getEnvFilePath() {
    return this.envFile;
  }

  // 验证配置是否完整
  validateConfig(key, requiredFields) {
    const config = this.getSecureConfig(key);
    if (!config) {
      return { valid: false, missing: requiredFields };
    }

    const missing = [];
    for (const field of requiredFields) {
      if (!config[field]) {
        missing.push(field);
      }
    }

    return { valid: missing.length === 0, missing };
  }
}

module.exports = ConfigManager;