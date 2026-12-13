# SkillClaw 集成参考 — 外部技能自动进化框架

> 于 2026-06-05 基于 SkillClaw v0.4.0 真实部署记录

---

## 概览

[SkillClaw](https://github.com/AMAP-ML/SkillClaw) 是一个 AI Agent 技能集体进化框架。
与 Hermes 内建的 `skill-evolution-system`（统计+生命周期+合并）互补：

| 维度 | Hermes 内建 | SkillClaw |
|------|------------|-----------|
| **进化方式** | 统计驱动 (使用率/过时) | 会话驱动 (LLM分析+改写) |
| **技能来源** | 手动编写 + 用户指令 | 会话自动提取 + 聚合 |
| **跨用户共享** | 无（本地） | 共享存储 (OSS/S3/本地) |
| **技能质量** | 无验证 | PRM评分 + 验证模式 |
| **适用场景** | 精简单用户 | 多用户集体进化 |

两者可并行：SkillClaw 负责从会话自动创建/进化技能，Hermes 内建系统负责生命周期管理。

---

## 架构

```
┌──────────────┐      会话捕获       ┌───────────────┐
│  Proxy (:30000) │ ──────────────► │  local-share   │
│  (session capture) │               │  (shared dir)  │
└──────────────┘                    └───────┬───────┘
                                           │ poll
                                    ┌──────▼───────┐
                                    │ Evolve Server │
                                    │ (:8787)      │
                                    │ 1. summarize │
                                    │ 2. aggregate │
                                    │ 3. evolve    │
                                    │ 4. publish   │
                                    └──────┬───────┘
                                           │ write back
                                    ┌──────▼───────┐
                                    │ ~/.hermes/   │
                                    │   skills/    │
                                    └──────────────┘
```

## 部署模式

### 全本地模式（推荐学习/测试用）

```bash
# 1. 安装
# GitHub 慢时用 gh-proxy 镜像
curl -L -o skillclaw.zip \
  https://gh-proxy.com/https://github.com/AMAP-ML/SkillClaw/archive/refs/tags/v0.4.0.zip

# PyPI 慢时用清华镜像
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

# 2. 配置 LLM（复用 Hermes provider）
skillclaw config llm.api_key "<API_KEY>"
skillclaw config llm.api_base "https://open.bigmodel.cn/api/paas/v4"
skillclaw config llm.model_id "glm-4-flash"

# 3. 启动 Proxy（会话捕获 + 技能注入）
skillclaw start --port 30000 --daemon

# 4. 启动 Evolve Server（自动进化）
cd SkillClaw-main
python -m evolve_server \
  --use-skillclaw-config \
  --local-root "~/.skillclaw/local-share" \
  --port 8787 \
  --engine workflow \
  --interval 600
```

### 配置结构

SkillClaw 配置文件：`~/.skillclaw/config.yaml`

```yaml
claw_type: hermes            # Agent 类型
llm:
  api_key: '...'
  api_base: 'https://open.bigmodel.cn/api/paas/v4'
  model_id: glm-4-flash
proxy:
  port: 30000
sharing:
  backend: local             # 本地共享存储
  local_root: ~/.skillclaw/local-share
  group_id: hermes-self
  auto_pull: true
evolve:
  server_url: ''
  proxy_reload_url: ''
skills:
  dir: ~/.hermes/skills      # 技能目录（与 Hermes 共享）
  enabled: true
  top_k: 6
dashboard:
  enabled: true
  port: 3788
```

---

## Provider 共享模式

Hermes 的 provider 配置可通过 `--use-skillclaw-config` 自动传递给 Evolve Server：

```
skillclaw config → ConfigStore().to_skillclaw_config()
                      ↓
EvolveServerConfig.from_skillclaw_config(config)
                      ↓
AsyncLLMClient(api_key, base_url, model)
```

关键映射：
| SkillClaw 字段 | Hermes 对应值 | 说明 |
|---|---|---|
| `llm.api_key` | 手动设置 | 需单独写入 skillclaw config |
| `llm.api_base` | `providers.<name>.base_url` | 手动设置 |
| `llm.model_id` | `fallback_providers[i].model` | 手动设置 |

**注意**：SkillClaw 目前不会自动读取 Hermes config.yaml。
需手动同步，或设置环境变量：`OPENAI_API_KEY` / `OPENAI_BASE_URL` / `EVOLVE_MODEL`。

---

## 监控与验证

```bash
# 检查 Proxy 状态
skillclaw status
curl http://127.0.0.1:30000/healthz
# → {"ok":true}

# 检查 Evolve Server
curl http://127.0.0.1:8787/health
# → {"status":"ok"}

# 查看 Proxy 日志
tail -f ~/.skillclaw/skillclaw.log

# 检查技能加载
# 日志中应有: [SkillManager] loaded N skills ...
# 启动横幅: proxy → LLM (glm-4-flash)
```

---

## 已知问题与注意事项

| 问题 | 原因 | 解决 |
|------|------|------|
| GitHub 下载超时 | 国内网络 | 用 gh-proxy.com 镜像 |
| pip install 超时 | PyPI 国内慢 | 用 tuna 镜像 `-i https://pypi.tuna.tsinghua.edu.cn/simple` |
| `--mock` 模式只跑一次 | SkillClaw 设计如此 | 用于测试；生产用 `--local-root` + HTTP 服务模式 |
| Evolve Server 无输出 | 无 sessions 可处理 | 正常行为，定期轮询 |
| 非 OpenAI provider 报 `temperature` 不被支持 | Zhipu API 限制 | AsyncLLMClient 自动重试去掉 temperature |
| Windows 路径格式 | MSYS/Cygwin 路径差异 | 用完整 Windows 路径或 `/c/Users/...` |