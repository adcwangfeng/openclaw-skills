# 音频识别技能

这是一个用于将音频文件转换为文字的技能，支持多种音频格式。优先使用系统内置的whisperkit-cli进行离线语音识别。

## 功能特性

- 支持OGG、MP3、WAV等多种音频格式
- 自动格式转换（如OGG转WAV）
- 中英文语音识别
- 优先使用离线识别（whisperkit-cli）
- 备用在线识别（Google Web Speech API）
- 错误处理和清理机制

## 依赖要求

- Python 3.x
- whisperkit-cli（首选，离线识别）
- SpeechRecognition库（备用，需网络）
- FFmpeg音频处理工具
- Apple Silicon设备（whisperkit最佳性能）

## 使用方法

### 主要方法（离线识别）：
```bash
python3 builtin_transcriber.py /path/to/audio/file.ogg [language]
```

### 备用方法（在线识别）：
```bash
python3 simple_transcriber.py /path/to/audio/file.ogg
```

## 支持的格式

- OGG (Opus)
- MP3
- WAV
- FLAC
- 其他FFmpeg支持的格式

## 语言支持

- 中文: `zh` 或 `zh-CN`
- 英文: `en` 或 `en-US`
- 其他: ISO 639-1语言代码

## 注意事项

- 优先使用离线识别，无需网络连接
- 音频质量会影响识别准确率
- 对于较长的音频文件，离线识别可能需要较长时间
- 隐私敏感的音频建议使用离线识别方案

## 后续改进

- 支持批量处理
- 添加时间戳标记
- 优化中文识别准确率
- 添加更多离线模型支持