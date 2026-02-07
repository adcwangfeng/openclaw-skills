#!/usr/bin/env python3
"""
音频转文字工具
使用SpeechRecognition库进行音频转文字
支持多种音频格式，包括OGG
"""

import speech_recognition as sr
import os
import sys
from pydub import AudioSegment
from pydub.utils import which
import tempfile


def convert_audio_to_wav(audio_path):
    """
    将音频文件转换为WAV格式，以便SpeechRecognition处理
    """
    try:
        # 检测文件格式
        _, ext = os.path.splitext(audio_path)
        ext = ext.lower()
        
        if ext == '.wav':
            return audio_path
            
        # 使用pydub进行格式转换
        audio = AudioSegment.from_file(audio_path)
        
        # 创建临时WAV文件
        temp_wav = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
        audio.export(temp_wav.name, format='wav')
        
        return temp_wav.name
    except Exception as e:
        print(f"音频转换失败: {e}")
        return None


def transcribe_audio(audio_path, language='zh-CN'):
    """
    将音频文件转换为文字
    """
    # 首先转换音频格式
    wav_path = convert_audio_to_wav(audio_path)
    if not wav_path:
        return None
    
    try:
        # 创建Recognizer实例
        recognizer = sr.Recognizer()
        
        # 加载音频文件
        with sr.AudioFile(wav_path) as source:
            # 调整静音阈值
            recognizer.adjust_for_ambient_noise(source)
            # 读取音频数据
            audio_data = recognizer.record(source)
        
        # 尝试使用Google Web Speech API
        try:
            text = recognizer.recognize_google(audio_data, language=language)
            return text
        except sr.RequestError:
            # 如果Google API不可用，尝试其他选项
            print("Google Web Speech API不可用，尝试其他方法...")
            # 可以添加其他识别方法
            return None
        except sr.UnknownValueError:
            print("无法识别音频内容")
            return None
            
    except Exception as e:
        print(f"音频处理失败: {e}")
        return None
    finally:
        # 清理临时文件
        if wav_path != audio_path and os.path.exists(wav_path):
            os.unlink(wav_path)


def transcribe_with_offline_models(audio_path, language='zh-CN'):
    """
    使用离线模型进行音频转文字（如果可用）
    """
    try:
        # 创建Recognizer实例
        recognizer = sr.Recognizer()
        
        # 转换音频格式
        wav_path = convert_audio_to_wav(audio_path)
        if not wav_path:
            return None
            
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)
        
        # 尝试使用CMU Sphinx（离线识别）
        try:
            text = recognizer.recognize_sphinx(audio_data, language='zh-cn')
            return text
        except sr.RequestError:
            print("CMU Sphinx不可用")
            return None
        except sr.UnknownValueError:
            print("Sphinx无法识别音频内容")
            return None
    except Exception as e:
        print(f"离线识别失败: {e}")
        return None
    finally:
        # 清理临时文件
        if wav_path != audio_path and os.path.exists(wav_path):
            os.unlink(wav_path)


def main():
    if len(sys.argv) < 2:
        print("使用方法: python audio_transcriber.py <音频文件路径> [语言代码]")
        print("默认语言: zh-CN (中文)")
        return
    
    audio_path = sys.argv[1]
    language = sys.argv[2] if len(sys.argv) > 2 else 'zh-CN'
    
    if not os.path.exists(audio_path):
        print(f"错误: 文件不存在 {audio_path}")
        return
    
    print(f"正在处理音频文件: {audio_path}")
    print(f"语言设置: {language}")
    
    # 首先尝试在线识别
    result = transcribe_audio(audio_path, language)
    
    if result:
        print("识别结果:")
        print(result)
    else:
        print("在线识别失败，尝试离线识别...")
        result = transcribe_with_offline_models(audio_path, language)
        if result:
            print("离线识别结果:")
            print(result)
        else:
            print("所有识别方法均失败")


if __name__ == "__main__":
    main()