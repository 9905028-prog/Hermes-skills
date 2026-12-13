---
name: local-sensevoice-asr
description: "Use for local offline STT: SenseVoice, WeChat silk decode."
---

# 本地 SenseVoice ASR（macOS / M1，纯 CPU）

用 SenseVoice-Small (int8) + sherpa-onnx 在本地做离线语音转写，无 API key、不上传、可跑微信 SILK_V3 语音。已在本机部署验证：`~/workspace/asr/`。

## 已部署产物（直接复用）

```
~/workspace/asr/
├── venv/                        # Python 3.11，含 sherpa-onnx/numpy/pilk/imageio-ffmpeg
├── models/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09/   # 模型 247M
│   ├── model.int8.onnx
│   └── tokens.txt
├── transcribe.sh               # 入口：silk/wav/mp3/m4a → 文字
└── transcribe.py               # 识别核心
```

### Hermes `execute_code` 环境集成

`execute_code` 沙箱缺少 `numpy` 等 venv 依赖，**不能直接 import `transcribe.py`**（`ModuleNotFoundError: No module named 'numpy'`）。正确做法是通过 `terminal()` 调用 venv 里的 Python，或直接运行 shell 脚本堆栈。

**脚本堆栈（按顺序）：**

1. `~/.hermes/scripts/local_sensevoice_stt.sh --input <文件> --output <文件>` — 对外入口，处理参数并分发到 `transcribe.sh`
2. `~/workspace/asr/transcribe.sh <文件> [-o out.txt]` — 自动将 silk/wav/mp3/m4a 转成 32k mono wav，再调用 `transcribe.py`
3. `~/workspace/asr/transcribe.py` — 调用 `sherpa_onnx.OfflineRecognizer.from_sense_voice`，输出已自动去除 `|` 情感/事件后缀

**`terminal()` 方式（推荐）：**

```bash
bash ~/.hermes/scripts/local_sensevoice_stt.sh --input <音频文件> --output <输出文件>
```

或直接：

```bash
bash ~/workspace/asr/transcribe.sh <音频文件>
```

`execute_code` 方式（通过 `subprocess` + `terminal` 启动 venv Python）：

```python
# 说明：execute_code 不能直接 import transcribe.py（无 numpy）。
# 需要通过 terminal() 跑 venv 里的 Python，或走 shell 脚本。
subprocess.run([
    'bash', '~/.hermes/scripts/local_sensevoice_stt.sh',
    '--input', '/path/to/audio.silk',
    '--output', '/path/to/out.txt'
], check=True)
```

**关键注意：**

- `transcribe.py` 默认路径是 `model.int8.onnx`（目录名含 `int8` 时自动选），与 `tokens.txt` 必须在同一目录下
- `local_sensevoice_stt.sh` 会自动做 silk→wav 格式转换（使用 `pilk`），非 silk 格式用自带 ffmpeg 转 32k mono
- 最终输出已去除 `|` 后缀，不需要额外处理
- venv Python 路径：`/Users/zhangqing/workspace/asr/venv/bin/python`

## 使用纪律（用户指定，2026-09-15）

微信语音自动转写失败、改用本技能本地 ASR 兜底时：
1. **必须把本地转写出的文字原样展示给用户核对**，再按内容执行，不脑补；
2. 识别置信度低（短语音/方言/噪音）时主动标注"识别可能不准"；
3. 展示格式：引用块贴出原文，让用户一眼可比对。

## 重建（新设备）

1. 建 venv（Python 3.11）：
   ```bash
   mkdir -p ~/workspace/asr/models
   ~/.hermes/hermes-agent/venv/bin/python -m venv ~/workspace/asr/venv
   ~/workspace/asr/venv/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple sherpa-onnx numpy pilk imageio-ffmpeg
   ```
   - `pilk` = 微信 SILK_V3 解码器（**必需**，见下）。
   - `imageio-ffmpeg` 自带静态 ffmpeg，解决 mp3/m4a 转 32k wav。

2. 下模型（走 gh-proxy，release tag 是 `asr-models`，**不是** `model_release`）：
   ```bash
   cd ~/workspace/asr/models
   curl -L --fail -C - -o sv.tar.bz2 \
     "https://gh-proxy.com/https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09.tar.bz2"
   tar xjf sv.tar.bz2 && rm sv.tar.bz2
   ```
   233MB (247M file)，约 5s 拉完，2025-09-09 版本。解压后目录名 `sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09`。

3. 用本技能附带的 `transcribe.sh` + `transcribe.py`（见下）。

## 三个必踩的坑（血泪教训）

### 坑1：sherpa-onnx 1.13.x 的 API 是工厂方法，不是 config 嵌套
老文档（1.x 早期）写 `OfflineRecognizer(OfflineRecognizerConfig(...))` 会报错。
**1.13.8 正确写法**（用 `inspect.signature` 确认过）：
```python
import sherpa_onnx as s
recognizer = s.OfflineRecognizer.from_sense_voice(
    model=".../model.int8.onnx",   # 注意是 model.int8.onnx 不是 sense-voice.int8.onnx
    tokens=".../tokens.txt",
    num_threads=4,
    sample_rate=32000,             # SenseVoice 训练采样率
    feature_dim=80,
    provider="cpu",               # M1 可试 coreml 加速，先 cpu 稳妥
    language="auto",              # auto/zh/en/ja/ko/yue
    use_itn=True,
)
stream = recognizer.create_stream()
stream.accept_waveform(32000, audio)   # audio: np.float32 [N]
recognizer.decode_stream(stream)        # 是 decode_stream 不是 decode
print(stream.result.text)
```

### 坑2：silk 解码用 pilk，不是 ffmpeg
微信语音是 `#!SILK_V3`（Opus 变体）。
- `imageio-ffmpeg` 的精简 build **没编 silk 解码器**，直接喂 ffmpeg 报 `Invalid data found`。
- 正确：`pilk.silk_to_wav(in_silk, out_wav)`。
- Hermes 自己的转录工具也走 pilk（`tools/lazy_deps.py`: `"stt.silk": ("pilk==0.2.4",)`）。

### 坑3：输出带情感/事件标签
SenseVoice 结果末尾有 `|` 分隔的情感/事件标签，取正文要 `text.split("|")[0].strip()`。

## transcribe.py 核心（参考）
```python
import wave, numpy as np, sherpa_onnx as s

model_dir = "~/workspace/asr/models/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09"
model = f"{model_dir}/model.int8.onnx"
tokens = f"{model_dir}/tokens.txt"
rec = s.OfflineRecognizer.from_sense_voice(model=model, tokens=tokens,
      num_threads=4, sample_rate=32000, feature_dim=80,
      provider="cpu", language="auto", use_itn=True)
with wave.open("in.wav") as w:
    audio = (np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)/32768.0).astype(np.float32)
st = rec.create_stream(); st.accept_waveform(32000, audio); rec.decode_stream(st)
print(st.result.text.split("|")[0].strip())
```

## 验证（交付必做）
```bash
# 模型自带中文测试样本
FFMPEG=$(~/workspace/asr/venv/bin/python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
$FFMPEG -y -i ~/workspace/asr/models/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09/test_wavs/zh.wav /tmp/t.wav -ar 32000 -ac 1
bash ~/workspace/asr/transcribe.sh /tmp/t.wav   # 应出中文文本
```

## 性能（M1 8GB，CPU）
- 模型加载 ~0.7s；1 分钟语音约 15s 出结果（<实时）。
- 8GB 内存 + int8 量化 247M，无压力。
- 需字级时间戳/纯中文字幕时改用 Paraformer-zh（`from_paraformer`），同套 sherpa-onnx。

## 备选：Paraformer / whisper.cpp
- Paraformer-zh：`s.OfflineRecognizer.from_paraformer(model=..., tokens=..., ...)`，工具包 MIT、模型 Model License，纯中文+时间戳最成熟。
- whisper.cpp：Metal 加速、多语种/方言最好，但要单独编 native 库，最折腾。
- 800M 的 Fun-ASR-Nano 需 GPU，M1 CPU 不划算，排除。

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 接收任务 | 确认需求明确、环境就绪 |
| **CP-2** | 执行前 | 验证前置条件、检查依赖 |
| **CP-3** | 完成后 | 验证输出、记录结果 |
| **STOP** | 遇到阻碍 | 暂停并通知用户，不强行继续 |


## 🔴 失败模式

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 依赖缺失 | `command not found` / `ModuleNotFoundError` | 检查依赖，改用替代方案或提示用户 |
| 网络/超时 | `timeout` / `connection refused` | 设显式 timeout，加 try/except，提供降级路径 |
| 路径不存在 | `FileNotFoundError` | 先确认路径再读取，不依赖模糊假设 |
| 输出截断 | `truncated` / 结果不完整 | 检查长度上限，分页或分批处理 |


## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 假设环境已配置 | 先验证依赖和凭证 |
| 静默吞掉错误 | 显式报告失败并给修复方案 |
| 依赖单一路径 | 提供降级/备用路径 |
| 一次性输出大文件 | 分批处理，先小后大 |


## 验证清单

- [ ] 前置依赖已验证
- [ ] 关键参数已确认
- [ ] 错误处理已覆盖
- [ ] 输出已验证可用


## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.1 | 2026-09-27 | 补充检查点/失败模式/黑名单/验证清单/版本历史（cron 每周技能维护批量修复） |
