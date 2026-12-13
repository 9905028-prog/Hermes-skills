# Headroom-ai 集成指南

## 概述

Headroom (github.com/chopratejas/headroom) 是一个上下文压缩库，可在工具输出进入 LLM 上下文之前进行压缩。

**GitHub**: 41k+ stars, Apache 2.0 许可

## 压缩效果

| 工具类型 | 压缩器 | 压缩率 |
|----------|--------|--------|
| 终端日志 | LogCompressor | **95.4%** (7514→349 chars) |
| JSON 数组 | SmartCrusher | **27.5%** (1102→799 tokens) |
| JSON 数组 | ToolCrusher | **62.2%** (1102→417 tokens) |

## 安装

```bash
pip install headroom-ai
# 如果 pip 超时，手动下载 wheel：
curl -sL "https://pypi.org/simple/headroom-ai/" | grep -oP 'href="[^"]*\.whl[^"]*"' | head -1
# 下载并安装最新版本
```

## Hermes 集成步骤

### 1. 创建压缩模块

在 `agent/headroom_compressor.py` 创建：

```python
"""Headroom tool-output compression layer for Hermes Agent."""

from __future__ import annotations

import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)

_compressor_cache: dict[str, Any] = {}
_tokenizer_cache: Optional[Any] = None

_LOG_TOOLS = frozenset({"terminal", "read_terminal"})
_JSON_TOOLS = frozenset({"web_search", "web_extract", "search_files"})

def compress_tool_result(
    tool_name: str,
    function_result: str,
    config: Optional[dict] = None,
) -> str:
    """Compress a tool result if it meets the criteria."""
    # Implementation details...
```

### 2. 修改 tool_executor.py

添加 import：

```python
from agent.headroom_compressor import compress_tool_result
```

在工具执行结果处理处插入压缩调用（两个位置）：

- `execute_tool_calls_concurrent` 函数中
- `execute_tool_calls_sequential` 函数中

位置：在 `maybe_persist_tool_result` 调用之前

```python
# ── Headroom compression ──────────────────────────────────────
function_result = compress_tool_result(name, function_result, getattr(agent, "headroom_config", None))
```

### 3. 添加配置

在 `~/.hermes/config.yaml` 末尾添加：

```yaml
compression:
  headroom:
    enabled: true
    min_chars: 200
    tools:
      terminal:
        enabled: true
        min_chars: 100
      web_search:
        enabled: true
        min_chars: 200
```

### 4. 验证

```bash
python -c "from agent.headroom_compressor import compress_tool_result; print('OK')"
hermes doctor  # 确认无错误
```

## API 使用

```python
from headroom.transforms import LogCompressor, LogCompressorConfig, SmartCrusher, SmartCrusherConfig
from headroom.tokenizers import get_tokenizer

tokenizer = get_tokenizer("gpt-4", fallback=True)
log_comp = LogCompressor(LogCompressorConfig())
smart_comp = SmartCrusher(SmartCrusherConfig())

# 压缩日志
result = log_comp.compress(log_text)
compressed = result.compressed

# 压缩 JSON
messages = [{"role": "tool", "content": json_text, "tool_call_id": "compress"}]
result = smart_comp.apply(messages, tokenizer)
compressed = result.messages[0]["content"]
```

## 注意事项

1. **懒加载**：组件在首次使用时加载，避免启动时依赖缺失
2. **降级处理**：如果 headroom-ai 未安装，压缩函数返回原始结果
3. **阈值控制**：短内容（<200 chars）不压缩，避免开销
4. **工具分类**：
   - 日志工具：terminal, read_terminal → LogCompressor
   - JSON 工具：web_search, web_extract, search_files → SmartCrusher
   - 其他：passthrough

## 参考资料

- GitHub: https://github.com/chopratejas/headroom
- Hermes Issue #39691: https://github.com/NousResearch/hermes-agent/issues/39691
