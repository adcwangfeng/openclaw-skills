#!/bin/bash
# 小红书API分析辅助脚本

echo "=== 小红书API分析辅助工具 ==="
echo ""
echo "请按以下步骤操作："
echo ""
echo "1. 打开Chrome浏览器，访问小红书网页版"
echo "2. 按F12打开开发者工具，切换到Network标签页"
echo "3. 勾选Preserve log，过滤XHR/Fetch请求"
echo "4. 执行您想要分析的操作（如发布内容、点赞等）"
echo "5. 回到这里，输入操作类型进行分析"
echo ""

echo "请输入您刚才执行的操作类型（例如：发布图文、点赞笔记、评论等）："
read operation_type

echo "请输入您观察到的关键API请求URL（通常以https://edith.xiaohongshu.com开头）："
read api_url

echo "请输入请求方法（GET/POST/PUT等）："
read request_method

echo "请输入请求头信息（可以从开发者工具的Headers标签页复制Raw Headers）："
echo "（输入完成后，请输入END结束）"
request_headers=""
while read -r line; do
    if [[ "$line" == "END" ]]; then
        break
    fi
    request_headers="$request_headers$line"$'\n'
done

echo "如果是POST/PUT请求，请输入请求体内容（Request Payload）："
echo "（输入完成后，请输入END结束）"
request_body=""
while true; do
    read -r line
    if [[ "$line" == "END" ]]; then
        break
    fi
    request_body="$request_body$line"$'\n'
done

# 创建分析结果文件
timestamp=$(date +"%Y%m%d_%H%M%S")
analysis_file="/tmp/xiaohongshu_api_analysis_${timestamp}.txt"

echo "=== 小红书API分析结果 ===" > "$analysis_file"
echo "操作类型: $operation_type" >> "$analysis_file"
echo "API端点: $api_url" >> "$analysis_file"
echo "请求方法: $request_method" >> "$analysis_file"
echo "" >> "$analysis_file"
echo "请求头:" >> "$analysis_file"
echo "$request_headers" >> "$analysis_file"
echo "" >> "$analysis_file"
echo "请求体:" >> "$analysis_file"
echo "$request_body" >> "$analysis_file"
echo "" >> "$analysis_file"
echo "分析建议:" >> "$analysis_file"
echo "- 检查认证头（Cookie、Authorization等）是否每次都必需" >> "$analysis_file"
echo "- 注意是否有CSRF token或其他安全参数" >> "$analysis_file"
echo "- 记录响应格式和错误处理方式" >> "$analysis_file"

echo ""
echo "分析结果已保存至: $analysis_file"
echo "请将此文件内容提供给OpenClaw，以便创建对应的API调用函数"
echo ""
echo "下一步："
echo "1. 查看分析文件，识别关键参数"
echo "2. 验证API调用的必要参数"
echo "3. 创建对应的工具函数"