#!/usr/bin/env python3
"""
简化版音频转文字工具
使用系统现有的SpeechRecognition库
"""

import speech_recognition as sr
import sys
import os
import subprocess


def convert_ogg_to_wav(ogg_path):
    """使用系统ffmpeg将OGG转换为WAV"""
    wav_path = ogg_path.rsplit('.', 1)[0] + '.wav'
    try:
        result = subprocess.run([
            'ffmpeg', '-i', ogg_path, '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', wav_path
        ], capture_output=True, check=True)
        return wav_path
    except subprocess.CalledProcessError as e:
        print(f"音频转换失败: {e}")
        return None


def transcribe_audio_file(audio_path):
    """转录音频文件"""
    recognizer = sr.Recognizer()
    
    # 如果是OGG文件，先转换为WAV
    if audio_path.lower().endswith('.ogg'):
        print("检测到OGG格式，正在转换为WAV...")
        wav_path = convert_ogg_to_wav(audio_path)
        if not wav_path:
            return None
        audio_path = wav_path
    
    try:
        with sr.AudioFile(audio_path) as source:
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
        if audio_path != sys.argv[1] and os.path.exists(audio_path):
            try:
                os.remove(audio_path)
            except:
                pass


def main():
    if len(sys.argv) < 2:
        print("使用方法: python simple_transcriber.py <音频文件路径>")
        return
    
    audio_path = sys.argv[1]
    
    if not os.path.exists(audio_path):
        print(f"错误: 文件不存在 - {audio_path}")
        return
    
    print(f"开始处理音频文件: {audio_path}")
    
    result = transcribe_audio_file(audio_path)
    
    if result:
        print("\n识别结果:")
        print("=" * 50)
        print(result)
        print("=" * 50)
        print(f"\n识别完成，共 {len(result)} 个字符")
    else:
        print("\n语音识别失败，请检查:")
        print("1. 音频文件是否有效")
        print("2. 网络连接是否正常（用于Google语音API）")
        print("3. 音频质量是否足够清晰")


if __name__ == "__main__":
    main()