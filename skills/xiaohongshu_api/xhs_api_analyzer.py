#!/usr/bin/env python3
"""
小红书API分析器
用于捕获和分析小红书网页版的API请求，生成可用于直接API调用的信息
"""

import subprocess
import sys
import os
import json
from datetime import datetime

def run_xhs_api_analyzer():
    """
    运行小红书API分析器
    """
    script_path = os.path.join(os.path.dirname(__file__), "scripts", "monitor_and_capture.sh")
    
    if not os.path.exists(script_path):
        print(f"错误: 找不到脚本文件 {script_path}")
        return None
    
    try:
        # 运行shell脚本
        result = subprocess.run(['bash', script_path], 
                              capture_output=True, 
                              text=True, 
                              check=True)
        
        print("小红书API分析完成!")
        print("输出:")
        print(result.stdout)
        
        if result.stderr:
            print("警告/错误信息:")
            print(result.stderr)
            
        return result.stdout
        
    except subprocess.CalledProcessError as e:
        print(f"脚本执行失败: {e}")
        print(f"错误输出: {e.stderr}")
        return None
    except Exception as e:
        print(f"执行过程中发生错误: {e}")
        return None

def main():
    """
    主函数，用于从命令行运行
    """
    print("小红书API分析器")
    print("="*50)
    
    result = run_xhs_api_analyzer()
    
    if result:
        print("\nAPI分析成功完成！")
        print("请使用分析结果创建对应的API调用函数。")
    else:
        print("\nAPI分析失败，请检查错误信息。")

if __name__ == "__main__":
    main()