# Provider 与外部工具共享配置

> 于 2026-06-05 基于 SkillClaw + Hermes 集成实践

---

## 场景

外部工具（如 SkillClaw、Codex CLI、OpenClaw）需要复用 Hermes 已配置的 LLM provider 时，
有一个模式可以避免重复配置、保持一致性。

---

## 模式：三层配置共享

```
┌─────────────────────────────────────┐
│  Hermes config.yaml                 │
│  (权威来源，含所有 provider 配置)    │
└────────────┬────────────────────────┘
             │ 手动同步（或 env var）
             ▼
┌─────────────────────────────────────┐
│  外部工具的 config / .env           │
│  (SkillClaw: skillclaw config llm.*)│
│  (通用: $OPENAI_API_KEY / ...)     │
└────────────┬────────────────────────┘
             │ --use-skillclaw-config
             ▼
┌─────────────────────────────────────┐
│  外部工具的运行时                     │
│  (SkillClaw Evolve Server)          │
└─────────────────────────────────────┘
```

---

## 方法一：通过 SkillClaw 配置存储共享

### SkillClaw 专用 (推荐)

```bash
# 1. 在 skillclaw config 中填写与 Hermes 相同的值
skillclaw config llm.api_base "https://open.bigmodel.cn/api/paas/v4"
skillclaw config llm.api_key "8d...600.9v...xsU"
skillclaw config llm.model_id "glm-4-flash"

# 2. 启动 Evolve Server 时加 --use-skillclaw-config
python -m evolve_server \
  --use-skillclaw-config \
  --local-root "~/.skillclaw/local-share" \
  --port 8787 \
  --engine workflow
```

Evolve Server 内部调用 `from_skillclaw_config()` 读取：
```python
llm_api_key = config.llm_api_key or config.prm_api_key
llm_base_url = config.llm_api_base or config.prm_url
llm_model = os.environ.get("EVOLVE_MODEL", config.llm_model_id or "gpt-4o")
```

### 局限性

- SkillClaw 目前**不会自动读取 Hermes config.yaml**
- 需手动将 key/endpoint/model 设置到 SkillClaw
- 不支持嵌套 provider 自动发现

---

## 方法二：通过环境变量共享（通用）

适用于所有兼容 OpenAI SDK 的工具。

```bash
# 方式 A：Hermes 基模型
export OPENAI_API_KEY="<当前 provider 的 key>"
export OPENAI_BASE_URL="<当前 provider 的 base_url>/v1"

# 方式 B：特定模型（Evolve Server）
export EVOLVE_MODEL="glm-4-flash"
export EVOLVE_LLM_MAX_TOKENS="100000"
```

环境变量优先级高于 SkillClaw 配置文件（见 `EvolveServerConfig.from_env()`）。

---

## 方法三：写 .env 文件

Evolve Server 在 import 时自动加载 `evolve_server/core/.env`：

```
# evolve_server/core/.env
OPENAI_API_KEY=8d...600.9v...xsU
OPENAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4
EVOLVE_MODEL=glm-4-flash
EVOLVE_LLM_API_TYPE=openai-completions
```

---

## 各 Provider 兼容性

| Provider | API 风格 | 需注意 |
|----------|---------|--------|
| 智谱 (Zhipu) | OpenAI-compatible | glm-4-flash 不支持 `temperature` 参数（SDK 自动重试去掉） |
| 深简 (Sensenova) | OpenAI-compatible | 标准 chat completions 格式 |
| 腾讯混元 (Hunyuan) | 与 Hermes 网关配合使用 | 直接调用可能 404（stgw 层），不推荐用于外部工具 |
| 讯飞 (Iflytek) | 非标准 auth | 不适合外部工具直接使用 |
| OpenRouter | OpenAI-compatible | 全模型可用，适合外部工具 |

---

## 验证外部工具连通性

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.environ.get("OPENAI_API_KEY"),
    base_url=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
)

resp = client.chat.completions.create(
    model=os.environ.get("EVOLVE_MODEL", "gpt-4o"),
    messages=[{"role": "user", "content": "Hello"}],
    max_tokens=10,
)
print(f"OK: {resp.choices[0].message.content}")
```

如果外部工具使用 `openai` Python SDK（SkillClaw、OpenClaw 等均如此），
这套验证方法等同于测试工具是否可正常工作。