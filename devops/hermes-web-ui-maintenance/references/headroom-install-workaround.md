# headroom-ai 安装 Workaround

## 背景

`headroom-ai` 是一个上下文压缩库（github.com/chopratejas/headroom），用于在工具输出进入 LLM 上下文之前进行压缩。

**PyPI 包名**: `headroom-ai`  
**GitHub**: https://github.com/chopratejas/headroom  
**功能**: 压缩工具输出（日志、JSON、代码等），60-95% token 节省

## 安装问题

### 问题 1: pip 安装超时

```bash
pip install headroom-ai
# 长时间无响应，最终超时
```

**原因**: 包较大或国内镜像未同步。

**解决方案**: 手动下载 wheel 文件并安装。

```bash
# 1. 从 PyPI 获取 wheel 下载链接
curl -sL "https://pypi.org/simple/headroom-ai/" | grep -oP 'href="[^"]*\.whl[^"]*"' | head -1

# 2. 下载 wheel 文件
curl -sL "https://files.pythonhosted.org/packages/.../headroom_ai-0.2.5-py3-none-any.whl" -o /tmp/headroom_ai.whl

# 3. 安装到 Hermes venv
pip install /tmp/headroom_ai.whl
```

### 问题 2: wheel 文件名解析错误

```bash
pip install /tmp/headroom_ai.whl
# ERROR: Invalid wheel filename (wrong number of parts): 'headroom_ai'
```

**原因**: PyPI 返回的包名使用下划线 `_` 而非连字符 `-`。

**解决方案**: 重命名文件或直接解压到 site-packages。

```bash
# 方案 A: 重命名
mv /tmp/headroom_ai.whl /tmp/headroom-ai-0.2.5-py3-none-any.whl
pip install /tmp/headroom-ai-0.2.5-py3-none-any.whl

# 方案 B: 直接解压到 site-packages（当 pip 安装失败时）
unzip /tmp/headroom_ai.whl -d /tmp/headroom_extracted
cp -r /tmp/headroom_extracted/headroom /tmp/headroom_extracted/headroom_ai-0.2.5.dist-info \
  ~/.hermes/hermes-agent/venv/Lib/site-packages/
```

## 验证安装

```bash
python -c "import headroom; print(headroom.__version__); print(dir(headroom))"
```

## API 使用示例

```python
from headroom.transforms import LogCompressor, LogCompressorConfig, SmartCrusher, SmartCrusherConfig
from headroom.tokenizers import get_tokenizer

# 获取 tokenizer
tokenizer = get_tokenizer('gpt-4', fallback=True)

# LogCompressor - 压缩日志输出
log_compressor = LogCompressor(LogCompressorConfig())
result = log_compressor.compress(log_text)
print(f"压缩率: {100 * (1 - len(result.compressed) / len(result.original)):.1f}%")

# SmartCrusher - 压缩 JSON/结构化数据
smart_crusher = SmartCrusher(SmartCrusherConfig())
messages = [{'role': 'tool', 'content': json_data, 'tool_call_id': 'call_1'}]
result = smart_crusher.apply(messages, tokenizer)
print(f"Token 压缩: {result.tokens_before} -> {result.tokens_after}")
```

## 压缩效果参考

| 压缩器 | 输入类型 | 压缩率 |
|--------|----------|--------|
| LogCompressor | 终端日志 | **95.4%** (7514→349 chars) |
| SmartCrusher | JSON 数组 | **27.5%** (1102→799 tokens) |
| ToolCrusher | JSON 数组 | **62.2%** (1102→417 tokens) |

## Hermes 集成参考

Hermes 官方仓库已有集成提案：
- Issue #39691: `feat(compression): integrate headroom-ai for tool output compression`
- 集成位置: `agent/tool_executor.py`（工具执行结果返回前插入压缩层）
- 配置: `config.yaml` 中添加 `compression: { headroom: { enabled: true } }`
