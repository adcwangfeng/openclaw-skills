#!/bin/bash
# 小红书API监控与捕获脚本
# 自动打开浏览器并监控API请求

echo "=== 小红书API监控与捕获工具 ==="
echo ""

# 检查是否已安装必要的工具
if ! command -v curl &> /dev/null; then
    echo "错误: 需要安装curl工具"
    exit 1
fi

if ! command -v jq &> /dev/null; then
    echo "警告: jq工具未安装，JSON解析功能可能受限"
fi

# 设置临时目录
TEMP_DIR="/tmp/xhs_api_monitor_$(date +%s)"
mkdir -p "$TEMP_DIR"

echo "已创建临时目录: $TEMP_DIR"
echo ""

# 获取用户操作描述
echo "请输入您即将执行的操作类型（例如：发布图文、点赞笔记、评论等）："
read operation_type

# 提供浏览器打开指令
echo ""
echo "请按以下步骤操作："
echo "1. 我们将为您打开小红书网页版"
echo "2. 在打开的浏览器窗口中登录并执行您刚才描述的操作"
echo "3. 请确保开发者工具已打开（F12），并切换到Network标签页"
echo "4. 勾选'Preserve log'以保留所有请求记录"
echo "5. 执行操作后返回这里按Enter键"
echo ""

read -p "按Enter键打开小红书网页版..."

# 尝试打开浏览器
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    open "https://www.xiaohongshu.com/"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    xdg-open "https://www.xiaohongshu.com/" || sensible-browser "https://www.xiaohongshu.com/"
else
    # Windows (通过WSL)
    cmd.exe /c start https://www.xiaohongshu.com/ 2>/dev/null || start https://www.xiaohongshu.com/
fi

echo ""
echo "浏览器已打开，请在其中执行以下操作："
echo "- 登录小红书账户"
echo "- 执行您刚才描述的操作: $operation_type"
echo "- 确保开发者工具Network标签页保持开启"
echo ""
echo "操作完成后，请回到这里按Enter键继续..."
read

echo ""
echo "正在收集网络请求信息..."

# 创建模拟的请求捕获（在实际环境中，这里会通过浏览器扩展或类似机制来获取网络请求）
echo "请在浏览器的Network标签页中找到与'$operation_type'相关的请求"
echo "通常是在过滤器中输入'api'或'edith.xiaohongshu.com'来筛选"
echo ""

echo "请找到关键的API请求并复制以下信息："
echo ""
echo "1. 请复制请求URL："
read request_url

echo ""
echo "2. 请复制请求方法（GET/POST/PUT等）："
read request_method

echo ""
echo "3. 请复制请求头信息（在Headers标签页中找到Request Headers，右键选择Copy value或Copy as HAR）："
echo "请粘贴请求头内容（以'END'结束）："
request_headers=""
while IFS= read -r line; do
    if [[ "$line" == "END" ]]; then
        break
    fi
    request_headers="$request_headers$line"$'\n'
done

echo ""
echo "4. 如果是POST/PUT请求，请提供请求体（在Payload或Request标签页）："
echo "请粘贴请求体内容（以'END'结束，如果没有则直接输入END）："
request_body=""
while IFS= read -r line; do
    if [[ "$line" == "END" ]]; then
        break
    fi
    request_body="$request_body$line"$'\n'
done

# 生成分析报告
timestamp=$(date +"%Y%m%d_%H%M%S")
analysis_file="$TEMP_DIR/xiaohongshu_api_analysis_${timestamp}.txt"

echo "=== 小红书API分析结果 ===" > "$analysis_file"
echo "操作类型: $operation_type" >> "$analysis_file"
echo "时间戳: $(date)" >> "$analysis_file"
echo "API端点: $request_url" >> "$analysis_file"
echo "请求方法: $request_method" >> "$analysis_file"
echo "" >> "$analysis_file"
echo "请求头:" >> "$analysis_file"
echo "$request_headers" >> "$analysis_file"
echo "" >> "$analysis_file"
echo "请求体:" >> "$analysis_file"
echo "$request_body" >> "$analysis_file"
echo "" >> "$analysis_file"
echo "=== API分析建议 ===" >> "$analysis_file"
echo "" >> "$analysis_file"
echo "1. 关键认证参数:" >> "$analysis_file"
echo "   - Cookie: 包含用户会话信息" >> "$analysis_file"
echo "   - Authorization: 可能包含访问令牌" >> "$analysis_file"
echo "   - x-sign/x-timestamp: 可能用于请求签名验证" >> "$analysis_file"
echo "" >> "$analysis_file"
echo "2. 安全注意事项:" >> "$analysis_file"
echo "   - 认证信息应安全存储，避免硬编码" >> "$analysis_file"
echo "   - 注意请求频率限制，避免触发反爬虫机制" >> "$analysis_file"
echo "   - 实现重试机制处理临时错误" >> "$analysis_file"
echo "" >> "$analysis_file"
echo "3. 实现建议:" >> "$analysis_file"
echo "   - 封装为可重用的API客户端" >> "$analysis_file"
echo "   - 实现统一的错误处理机制" >> "$analysis_file"
echo "   - 添加日志记录功能以便调试" >> "$analysis_file"

echo "分析完成！结果已保存至: $analysis_file"
echo ""
echo "文件内容预览："
echo "------------------------"
cat "$analysis_file"
echo "------------------------"
echo ""
echo "请将此分析结果提供给OpenClaw，以便创建对应的API调用函数。"
echo "此技能现在可以将浏览器操作转换为稳定的API调用。"