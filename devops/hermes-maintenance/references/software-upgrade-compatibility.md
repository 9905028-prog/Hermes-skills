# 软件升级版本兼容性陷阱

**记录时间**: 2026-09-02  
**问题**: 盲目升级到最新版导致依赖不匹配，破坏平台插件

## 典型案例：lark-oapi 1.6.8 → 1.7.3 破坏飞书插件

### 症状
```
Platform 'Feishu / Lark' requirements not met (Run `hermes setup` to install Feishu support.)
```
Gateway 进程正常运行，但飞书 WebSocket 连接失败。

### 根因
飞书插件（plugins/platforms/feishu/__init__.py）依赖特定版本的 lark-oapi：
- pyproject.toml 精确约束：`lark-oapi==1.6.8`
- 升级到 1.7.3 后 API 接口变更，插件无法加载

### 排查步骤
```bash
# 1. 检查当前安装版本
python -c "import lark_oapi; print(lark_oapi.__version__)"

# 2. 查看 pyproject.toml 中的精确约束
grep "lark-oapi" ~/.hermes/hermes-agent/pyproject.toml

# 3. 降级到兼容版本
pip install "lark-oapi==1.6.8" qrcode
```

### 修复结果
- 降级后 Gateway 无需重启，飞书 WebSocket 立即恢复
- 日志确认：`[Lark] connected to wss://msg-frontier.feishu.cn/ws/v2`

## 安全升级检查清单

### 升级前必须执行
```bash
# 1. 查看精确约束版本
cd ~/.hermes/hermes-agent
grep -E "^(name|version)" pyproject.toml | head -40

# 2. 或查看依赖约束
grep "==\|~=" pyproject.toml
```

### 已验证安全的升级包（2026-09-02）
| 包名 | 旧版本 | 新版本 | 状态 |
|------|--------|--------|------|
| cryptography | 44.0.1 | 50.0.1 | ✅ 安全 |
| certifi | 2026.5.20 | 2026.7.22 | ✅ 安全 |
| packaging | 26.0 | 26.3 | ✅ 安全 |
| croniter | 6.0.0 | 6.2.4 | ✅ 安全 |
| edge-tts | 7.2.7 | 7.2.8 | ✅ 安全 |
| prompt_toolkit | 3.0.52 | 3.0.53 | ✅ 安全 |
| pydantic | 2.10.6 | 2.13.5 | ✅ 安全 |
| pydantic_core | 2.27.2 | 2.46.5 | ✅ 安全 |
| python-dotenv | 1.0.1 | 1.2.3 | ✅ 安全 |
| requests | 2.32.3 | 2.34.2 | ✅ 安全 |

### 禁止升级的包
| 包名 | 当前版本 | 原因 |
|------|----------|------|
| lark-oapi | 1.6.8 | 飞书插件精确依赖此版本 |
| qrcode | 7.4.2 | 与 lark-oapi 配套版本 |

## 升级操作规范

### 单包升级（推荐）
```bash
# 在 Hermes venv 中执行
~/.hermes/hermes-agent/venv/bin/pip install "package==version"
```

### 批量升级（谨慎）
```bash
# 先查看哪些包可升级
~/.hermes/hermes-agent/venv/bin/pip list --outdated

# 逐一确认版本约束后再升级
```

## 相关参考
- [Hermes 维护手册](SKILL.md) §1.14.2
- pyproject.toml: `~/.hermes/hermes-agent/pyproject.toml`
