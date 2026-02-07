#!/usr/bin/env python3
"""
使用内置转换组件的音频转文字工具
优先使用系统安装的whisperkit-cli进行离线语音识别
"""

import subprocess
import sys
import os
import json
import tempfile


def transcribe_with_whisperkit(audio_path, language=None):
    """
    使用whisperkit-cli进行音频转文字
    这是一个本地运行的工具，不需要网络连接
    """
    try:
        # 构建命令
        cmd = [
            "whisperkit-cli", 
            "transcribe", 
            "--audio-path", audio_path,
            "--task", "transcribe"
        ]
        
        # 如果指定了语言，添加语言参数
        if language:
            cmd.extend(["--language", language])
        else:
            # 默认使用中文
            cmd.extend(["--language", "zh"])
        
        print("正在使用whisperkit-cli进行语音识别...")
        print(f"命令: {' '.join(cmd)}")
        
        # 执行命令
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5分钟超时
        )
        
        if result.returncode == 0:
            # 解析输出结果
            output = result.stdout.strip()
            # WhisperKit通常直接输出转录文本
            return output
        else:
            print(f"whisperkit-cli执行失败: {result.stderr}")
            return None
            
    except subprocess.TimeoutExpired:
        print("语音识别超时，请尝试较短的音频文件")
        return None
    except FileNotFoundError:
        print("whisperkit-cli未找到，请确保已正确安装")
        return None
    except Exception as e:
        print(f"执行whisperkit-cli时出错: {e}")
        return None


def transcribe_with_ffmpeg_and_online_api(audio_path):
    """
    使用FFmpeg和在线API的传统方法作为备用
    """
    try:
        import speech_recognition as sr
    except ImportError:
        print("SpeechRecognition库未安装，无法使用在线识别")
        return None
    
    recognizer = sr.Recognizer()
    
    # 使用FFmpeg将音频转换为WAV格式
    wav_path = None
    if not audio_path.lower().endswith('.wav'):
        wav_path = audio_path.rsplit('.', 1)[0] + '.wav'
        try:
            subprocess.run([
                'ffmpeg', '-i', audio_path, '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', wav_path
            ], capture_output=True, check=True)
        except subprocess.CalledProcessError as e:
            print(f"音频转换失败: {e}")
            return None
    
    try:
        final_path = wav_path if wav_path else audio_path
        with sr.AudioFile(final_path) as source:
            print("正在分析音频...")
            audio_data = recognizer.record(source)
        
        print("正在识别语音内容...")
        # 尝试中文识别
        try:
            text = recognizer.recognize_google(audio_data, language='zh-CN')
            print("使用中文模型识别成功")
            return text
        except:
            # 如果中文识别失败，尝试英文
            try:
                text = recognizer.recognize_google(audio_data, language='en-US')
                print("使用英文模型识别成功")
                return text
            except:
                print("Google语音识别失败")
                return None
                
    except Exception as e:
        print(f"处理音频文件时出错: {e}")
        return None
    finally:
        # 清理临时WAV文件
        if wav_path and os.path.exists(wav_path):
            try:
                os.remove(wav_path)
            except:
                pass


def main():
    if len(sys.argv) < 2:
        print("使用方法: python builtin_transcriber.py <音频文件路径> [语言代码]")
        print("语言代码可选: zh (中文), en (英文), 以及其他ISO 639-1代码")
        print("示例: python builtin_transcriber.py audio.ogg zh")
        return
    
    audio_path = sys.argv[1]
    language = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not os.path.exists(audio_path):
        print(f"错误: 文件不存在 - {audio_path}")
        return
    
    print(f"开始处理音频文件: {audio_path}")
    print(f"音频大小: {os.path.getsize(audio_path) / 1024:.2f} KB")
    
    # 首先尝试使用内置的whisperkit-cli
    print("\n第一种方法: 使用内置whisperkit-cli (离线识别)...")
    result = transcribe_with_whisperkit(audio_path, language)
    
    if result and result.strip():
        print("\n识别结果 (whisperkit-cli):")
        print("=" * 60)
        print(result)
        print("=" * 60)
        print(f"\n识别完成，共 {len(result)} 个字符")
        return
    
    print("\nwhisperkit-cli识别失败，尝试备用方法...")
    
    # 如果whisperkit失败，尝试传统方法
    print("第二种方法: 使用SpeechRecognition + Google API (在线识别)...")
    result = transcribe_with_ffmpeg_and_online_api(audio_path)
    
    if result and result.strip():
        print("\n识别结果 (备用方法):")
        print("=" * 60)
        print(result)
        print("=" * 60)
        print(f"\n识别完成，共 {len(result)} 个字符")
    else:
        print("\n所有识别方法均已失败")
        print("\n请检查:")
        print("1. 音频文件是否有效")
        print("2. whisperkit-cli是否正确安装 (可通过 'whisperkit-cli --version' 验证)")
        print("3. 网络连接是否正常 (用于备用在线识别)")
        print("4. 音频质量是否足够清晰")


if __name__ == "__main__":
    main()