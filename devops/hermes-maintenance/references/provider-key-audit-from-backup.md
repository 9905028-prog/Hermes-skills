# Provider & API Key Audit from Hermes Backup

**场景**：用户有一台旧台的 Hermes 备份文件（通常为 `hermes-backup-YYYYMMDD_HHMMSS.rar`，放在桌面/Downloads），想从中提取可用的 provider/API key 添加到新台。

**原则**：**只读审查优先**——Phase 1 只盘点+测试，不写 config；Phase 2 收到明确指令后才写入。

---

## 1. 解压备份（macOS）

Hermes 备份是 `.rar`。macOS 内置 `bsdtar` 可读 rar：

```bash
mkdir -p /tmp/hermes-rd-bak
cd /tmp/hermes-rd-bak
bsdtar -tf ~/Desktop/hermes-backup-*.rar | head -5        # 预览结构
bsdtar -xf ~/Desktop/hermes-backup-*.rar                   # 解压
ls hermes-backup-*/*
```

**备份内关键字段**：

| 文件 | 内容 | 是否含明文 key |
|------|------|---------------|
| `config.yaml` | 完整 provider / fallback_providers / 辅助模型配置 | **含明文 api_key**（在 `providers.<name>.api_key` 行） |
| `auth.json` | credential_pool，含每个 provider 的认证元信息 | **只有 `secret_fingerprint`（sha256 哈希），无明文 key** |
| `.env` | 环境变量（WeChat iLink 配置、调试开关） | 含 `WEIXIN_TOKEN`/`WEIXIN_BASE_URL` 等 |
| `state.db` / `sessions/*.json` | 会话数据 | 无 key（但可能含历史 API 请求的上下文，谨慎处理） |
| `skills/` | 技能目录 | 无 |

**⚠️ 关键**：找明文 API key **只在 `config.yaml` 的 `providers:` 段**，不在 `auth.json`（后者只有 fingerprint，可用于比对是否同一 key，但取不出值）。

---

## 2. 提取 provider 清单（脱敏，绝不在终端明文打印）

```python
import yaml
with open('hermes-backup-*/config.yaml') as f:
    d = yaml.safe_load(f)
prov = d.get('providers', {})
for name, p in prov.items():
    print(f'  {name}: base_url={p.get("base_url")}  api_key_len={len(p.get("api_key",""))}')
```

输出只报 key **长度**（`api_key_len=51`），首尾段需要时可单独看，**绝不在脚本里 `print(api_key)` 完整值**。

---

## 3. 测试每个候选 API 是否真的可用（必做，不加 config 前）

旧备份里的 key 可能已过期/换绑/限流。**必须逐个测试**，确认 `HTTP 200` 才添加。

**标准测试（curl，含耗时）**：

```bash
KEY="<from config.yaml>"
BASE="https://api.<provider>.cn/v1"
MODEL="<model name>"
curl -s --max-time 15 -X POST "$BASE/chat/completions" \
  -H "Authorization: Bearer $KEY" \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"$MODEL\",\"messages\":[{\"role\":\"user\",\"content\":\"ping\"}],\"max_tokens\":10}" | head -c 300
```

**HTTP 状态码判读**：

| 状态码 | 含义 | 处理 |
|--------|------|------|
| `200` + `"content"` | ✅ 可用 | 可添加 |
| `401` / `403` | 认证失败（key 无效/过期） | 弃用，通知用户 |
| `404` / 含 `model_not_found` | 模型名错 | 换模型名重试 |
| `426 Upgrade Required` | 服务端要求协议升级（偶发，可能是瞬态） | **重试一次**；重试仍 426 = API 已弃用 |
| 000 / 超时 | 网络不通 | 检查代理 |

**拿到可用模型清单**（`GET /models`）：

```bash
curl -s --max-time 15 -H "Authorization: Bearer $KEY" "$BASE/models" \
  | python3 -c "import sys,json; [print(m['id']) for m in json.load(sys.stdin)['data']]"
```

**多模型名试错技巧**：若不知道模型名，`GET /models` 拉全量列表最可靠，不要用猜的（`agnes-2.5-flash` vs `agnes/2.5-flash` vs `2.5-flash` 都可能被拒）。

---

## 4. 加入 config（Phase 2，收到指令后执行）

**Step A — 添加 provider（用 `hermes config set`）**：

```bash
hermes config set providers.<name>.base_url "<base_url>"
hermes config set providers.<name>.api_key "<key>"
```

**⚠️ 输出过滤层坑**：`hermes config set` 成功回显会**截断** key（`sk-e...354g`），终端 `print(api_key)` 也会被过滤。**写入后必须用 Python 精确比对**：

```python
import yaml
with open('/Users/zhangqing/.hermes/config.yaml') as f:
    d = yaml.safe_load(f)
got = d['providers']['<name>']['api_key']
want = '<完整 key，从备份读取>'
assert got == want, f'MISMATCH len={len(got)}'
print('✅ key 写入完整，len=', len(got))
```

**Step B — 重建 `fallback_providers` 链**：

⚠️ **`config migrate v39` 会清空 `fallback_providers`**，只保留 2-3 项。之后 `hermes config set fallback_providers.<idx>.model` 报 `IndexError`（列表按索引追加越界）。

**正确做法：用 Python + yaml 整体重建**：

```python
import yaml
path = '/Users/zhangqing/.hermes/config.yaml'
with open(path) as f:
    d = yaml.safe_load(f)
existing = d.get('fallback_providers') or []
seen = {(e['model'], e['provider']) for e in existing if isinstance(e, dict)}
desired = [
    {'model': 'deepseek-v4-flash',       'provider': 'sensenova-deepseek'},  # 主
    {'model': 'openrouter/free',         'provider': 'openrouter'},
    {'model': 'minimaxai/minimax-m2.7',  'provider': 'nvidia'},
    {'model': 'new-model',               'provider': 'new-provider'},        # 新增
]
d['fallback_providers'] = [e for e in desired
    if (e['model'], e['provider']) not in seen or e not in existing]
with open(path, 'w') as f:
    yaml.dump(d, f, allow_unicode=True, sort_keys=False, default_flow_style=False)
```

**Step C — 验证（三重）**：

```bash
hermes config show                     # 无解析错误
hermes --version                       # 版本号正常（配置坏会连版本都读不出）
# 实际路由测试（金标准）：
hermes chat --provider <name> --model <model> -q "ping" 2>&1 | tail -6
```

---

## 5. WeChat（iLink）配置从备份迁移

备份 `.env` 的微信相关 key 名模板（**值必须用户重新提供，不直接搬**）：

```
WEIXIN_ACCOUNT_ID = <robot ID>
WEIXIN_TOKEN      = <ID:token>
WEIXIN_BASE_URL   = https://ilinkai.weixin.qq.com
WEIXIN_CDN_BASE_URL = https://novac2c.cdn.weixin.qq.com/c2c
WEIXIN_DM_POLICY  = pairing
WEIXIN_HOME_CHANNEL = <user chat_id>
```

---

## 6. 清理

审查完成后**删除临时备份目录**（含明文 key 的文件），避免密钥滞留：

```bash
rm -rf /tmp/hermes-rd-bak
```

---

## 7. 2026-09-01 实战案例（本机 v0.21 迁移）

- 备份源：`~/Desktop/hermes-backup-20260830_095845.rar`（v0.20.0，8/30 备份）
- 发现：`config.yaml` 有 `longcat` + `agnes` 两个 provider 当前缺失；`auth.json` 里 `request_count: 0`（从未用过）
- 测试：`LongCat-2.0` HTTP 200 2.5s ✅；`agnes-2.5-flash` 初测 426 → 重试 200 0.4s ✅（服务端瞬态）；`agnes-2.5-pro` 200 0.6s ✅
- 写入：`hermes config set providers.longcat.*` + `providers.agnes.*`
- key 校验：`assert got == want` 通过，LongCat 32字符 / Agnes 51字符
- fallback 重建：Python yaml 写入 8 项（含新增 5 项）
- 清理：`rm -rf /tmp/hermes-rd-bak`

---

## 8. 占位符 ↔ .env 往返迁移（env-placeholder round-trip）

**场景**：config.yaml 的 `providers.<name>.api_key` 已是 `${HERMES_*_KEY}` 占位符形式，而 `~/.hermes/.env` 缺对应变量（或反过来，用户要把明文 key 收进 .env）。症状：模型调用 HTTP 401 / AuthenticationError（errors.log 里 provider 正常但 `无效的令牌`）。

**完整步骤（按序执行）**：

1. **盘点占位符**：`grep -oE '\$\{[A-Z_]+\}' config.yaml | sort -u` 得到 config 期望的全部变量名；与 .env 现有键名 diff，确认缺失清单。占位符变量名是契约，缺失任何一个都会让该 provider 在运行时解析成空串。
2. **找最近的含明文 key 的 config 备份**：`ls -t ~/.hermes/config.yaml.bak* ~/.hermes/config.yaml.backup* | head` 逐个 `yaml.safe_load` 探测 `providers` 段哪些还有明文 `api_key`（`sk-`/`nvapi-`/`ak_` 开头），取最新且 5 个 provider 齐全的那份做值源。不要拿旧台 rar 备份当首选——本地时间戳备份离当前 config 最近、漂移最小。
3. **写 .env**：先 `shutil.copyfile(.env, .env.bak-<ts>)`；再 **Python 追加缺失变量，值直接从备份 yaml 对象读取**——严禁从终端回显复制 key（回显被输出过滤层打码成 `sk-ejT...354g`，复制即抄错）。已存在的变量不覆盖，跳过并报"值是否一致"。
4. **dotenv 解析校验**：用 Hermes venv 里的 python-dotenv（`dotenv_values`）解析整份 .env，断言 5 个变量都在且非空——证明格式无语法坑（引号/BOM/尾随空格）。
5. **实测密钥活性**：`set -a; . ~/.hermes/.env; set +a; curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer $HERMES_AGNES_KEY" <base_url>/models` → 200 才算真闭环（密钥可能已轮换，格式对 ≠ key 有效）。
6. **生效验证，不重启**：Hermes 模型 API 层按调用动态 `load_dotenv(override=True)`，.env 改完即生效，**无需重启 Gateway**（重启反而中断会话）；验证看 errors.log 写入之后是否再无 401，且当前会话模型回复正常即为实测通过。Gateway 启动时的进程级环境不含 .env 新变量，但模型调用不走那条路，不构成风险。

**校验替代法**（macOS 沙箱 `ps eww <pid>` 常因权限/沙箱拒绝，拿不到运行中进程环境变量时）：不做进程级验证，用 5+6 的组合（dotenv 解析 + curl 200 + 日志零 401 + 会话回复正常）作为等效证据链，报告时如实说明"进程环境未直检，以调用层行为为准"。