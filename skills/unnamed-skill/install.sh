#!/bin/bash

# 技能推荐引擎安装脚本
echo "🔧 安装技能推荐引擎..."

# 检查Node.js依赖
echo "📋 检查Node.js环境..."
if ! [ -x "$(command -v node)" ]; then
  echo "❌ 错误: node 未安装" >&2
  exit 1
else
  echo "✅ Node.js 已安装: $(node --version)"
fi

# 检查npm
if ! [ -x "$(command -v npm)" ]; then
  echo "❌ 错误: npm 未安装" >&2
  exit 1
else
  echo "✅ npm 已安装: $(npm --version)"
fi

# 检查git
if ! [ -x "$(command -v git)" ]; then
  echo "❌ 警告: git 未安装，某些功能可能受限" >&2
else
  echo "✅ Git 已安装: $(git --version)"
fi

# 创建必要的目录
echo "📁 创建目录结构..."
mkdir -p /Users/wangfeng/.openclaw/skills/skill_recommendation_engine

# 检查依赖
echo "📦 检查依赖..."
if [ -f "package.json" ]; then
    npm install
else
    # 创建基本的package.json
    cat > package.json << EOF
{
  "name": "openclaw-skill-recommendation-engine",
  "version": "2.0.0",
  "description": "Intelligent skill recommendation system for OpenClaw with secure config management and standardized skill packages",
  "main": "index.js",
  "scripts": {
    "start": "node index.js",
    "test": "node test_enhanced_system.js",
    "setup": "node setup_config.js",
    "lint": "eslint ."
  },
  "keywords": [
    "openclaw",
    "skills",
    "recommendation",
    "automation",
    "security",
    "standardization"
  ],
  "author": "OpenClaw",
  "license": "MIT",
  "dependencies": {},
  "repository": {
    "type": "git",
    "url": "https://github.com/adcwangfeng/skill-recommendation-engine.git"
  },
  "bugs": {
    "url": "https://github.com/adcwangfeng/skill-recommendation-engine/issues"
  },
  "homepage": "https://github.com/adcwangfeng/skill-recommendation-engine#readme"
}
EOF
    npm install
fi

# 验证安装
echo "🔍 验证系统功能..."
node test_enhanced_system.js
if [ $? -eq 0 ]; then
    echo "✅ 技能推荐引擎验证通过"
else
    echo "❌ 系统验证失败，请检查配置"
    exit 1
fi

echo ""
echo "🎉 技能推荐引擎安装完成！"
echo ""
echo "📚 系统功能："
echo "   - 智能需求分析"
echo "   - 技能匹配推荐"
echo "   - 标准化技能包生成（符合npm标准）"
echo "   - 安全配置管理（敏感信息不暴露）"
echo "   - GitHub托管"
echo "   - 支持'npx openclaw-skills add'安装"
echo ""
echo "⚙️  配置说明："
echo "   首次使用前请运行配置向导："
echo "   cd /Users/wangfeng/.openclaw/skills/skill_recommendation_engine"
echo "   node setup_config.js"
echo ""
echo "💡 使用方法："
echo "   1. 描述您的需求场景"
echo "   2. 回答系统提出的3个问题"
echo "   3. 从推荐的3个方案中选择一个"
echo "   4. 系统将自动生成符合标准的技能包"
echo "   5. 系统使用预配置的GitHub信息自动托管"
echo "   6. 生成的技能包支持通过'npx openclaw-skills add GITHUB_URL'安装"
echo ""
echo "🚀 系统已准备就绪，可以开始智能技能推荐服务！"