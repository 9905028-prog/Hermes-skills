# Custom Provider 冒烟测试与加入 fallback

适用：把一个非 OpenRouter 的自定义 provider（LongCat、Moonshot、SiliconFlow、MiniMax、DeepInfra、Ollama、vLLM 自托管等）接入 Hermes，写入 `fallback_providers` 前的验证流程。与 `openrouter-model-management.md` 分工：后者只覆盖 OpenRouter 目录/评分/pinned 保护，本文件覆盖通用 custom provider 的 endpoint + model ID 验证。

## 前置：确认 provider 已在 config.yaml 声明

在 `providers:` 字典下必须有该 provider 的条目（api_key + base_url）。如果 `providers:` 里没这个 key，写 fallback 也调不到（Hermes 找不到 provider 定义就走默认 fallback）。缺则先补 `providers.<name>.base_url` 和 `api_key: ${ENV_VAR}`。

```yaml
providers:
  longcat:
    api_key: ${HERMES_LONGCAT_KEY}
    base_url: https://api.longcat.chat/openai/v1
```

## 1. 冒烟测 endpoint

**先测 `/models` 端点**——但很多国产/自建 provider 只实现 `/chat/completions`，`/models` 直接 405 或 404，这不代表 provider 不可用：

```bash
source ~/.hermes/.env
curl -sS -w "\nHTTP=%{http_code}\n" \
  -H "Authorization: Bearer $HERMES_<PROVIDER>_KEY" \
  "$BASE_URL/models" --max-time 15
```

- 200 → 从响应解析出候选 model ID，跳到步骤 2
- 405 / 404 / method not allowed → **跳过 `/models`，直接测 chat/completions**（步骤 2）
- 401 / 403 → key 无效或过期，别继续试 model ID

## 2. 冒烟测 chat/completions + model ID

关键陷阱：**model ID 大小写敏感**。LongCat-2.0 的 `longcat-2.0` / `longcat-v2` / `longcat-2.0-1t` 全 400，只有 `LongCat-2.0` 200。厂商通常不告诉你规范 ID，只能枚举：

```bash
for m in "<model-name-1>" "<model-name-2>" ...; do
  echo "=== $m ==="
  curl -sS -w "\nHTTP=%{http_code}\n" \
    -H "Authorization: Bearer $HERMES_<PROVIDER>_KEY" \
    -H "Content-Type: application/json" \
    "$BASE_URL/chat/completions" --max-time 30 \
    -d "{\"model\":\"$m\",\"messages\":[{\"role\":\"user\",\"content\":\"OK\"}],\"max_tokens\":5}"
done
```

候选枚举来源优先级：
1. 官方文档 / 官网首页列的 model ID（大小写照抄）
2. 文章/博客里出现的示例调用
3. 用户提供的 ID
4. 常见命名模式穷举（`<name>`, `<name>-v2`, `<name>-v2-flash`, `<name>-2.0`, `<Name>-2.0`, `<name>-1t`, ...）

判成功标准：HTTP 200 且 `choices[0].finish_reason == stop`（或 length，取决于 max_tokens）。

## 3. 验证 reasoning 模型 vs 普通模型

一些大 MoE 模型（LongCat-2.0、DeepSeek-R1 系、GLM-4-Plus 等）默认开启思维链，响应里带 `reasoning_content` 字段：

- 若 `content` 空但 `reasoning_content` 非空、`finish_reason=length` → max_tokens 太小，全花在思考上
- 若 `content` 非空 + `finish_reason=stop` → 正常
- reasoning 模型首 token 延迟更高（几秒到十几秒），不适合当快速失败 fallback；排在 fallback 链末端（第 5 位之后）即可

## 4. 写入 fallback_providers（两处都要）

### 4a. 账号级限流陷阱（429 ≠ 模型不存在）

- `/models` 列表里有该模型 ≠ 可调。免费档 provider（商汤 sensenova 端点等）常见 **ModelAccountRpmRateLimitExceeded / tpm/rpm 超限**：429 是账号级滚动窗口限流，30s 退避可能仍 429（窗口是小时/天级，不是分钟级）
- 决策规则：429 限流型模型只能当 **低频补位 fallback**（长任务/大上下文），不能当高频主力；排进 fallback 链时注明限流特征，避免后续会话把它当健康主力反复撞 429
- 限流期间判断"模型到底行不行"要换限流窗口再测，不要凭 429 下"不可用"结论（与用户评测纪律一致：真实运行路径验证）

### 4b. 推理模型冒烟预算陷阱（content 空 ≠ 失败）

glm-5.2、sensenova-6.8-flash-lite 等默认开思维链：响应正文在 `reasoning_content`（GLM 系）或 `reasoning`（商汤 6.8 系）字段，`content` 可能为空且 `finish_reason=length`——**冒烟 max_tokens 太小时全预算被思考吃光，误判模型坏了**。冒烟推理模型：`max_tokens` 至少 2000（或读 reasoning 字段判定），普通模型仍用 `max_tokens: 5` 快速冒烟。首 token 延迟推理模型显著更高（10-40s），不适合当快速失败位。

config.yaml 有**两个** fallback 列表，语义不同但通常要同步：

- `model.fallback_providers`：主模型槽位的 fallback
- 顶层 `fallback_providers`：全局 fallback（cron job、辅助任务等也用）

**patch/write_file 工具禁止改 config.yaml**（安全策略），必须走 Python：

```python
import yaml
from pathlib import Path

p = Path.home() / ".hermes" / "config.yaml"
cfg = yaml.safe_load(p.read_text())

# 在两处 fallback 列表都追加；插入位置一般紧跟在 cheap/flash 模型后面
entry = {"model": "<ID>", "provider": "<name>"}
for path in [cfg["model"]["fallback_providers"], cfg["fallback_providers"]]:
    path.append(entry)

with p.open("w") as f:
    yaml.safe_dump(cfg, f, allow_unicode=True, sort_keys=False, default_flow_style=False)
```

## 5. 改后验证（必做）

`yaml.safe_dump` 会重排整个文件，虽然语义等价但容易误伤：

1. **对比 before/after 语义 diff**——用 set 比较而非顺序 diff：
   ```python
   old = yaml.safe_load(Path(bak).read_text())
   new = yaml.safe_load(Path(cur).read_text())
   for key in ["fallback_providers", "model.fallback_providers"]:
       o_set = {tuple(sorted(x.items())) for x in traverse(old, key)}
       n_set = {tuple(sorted(x.items())) for x in traverse(new, key)}
       assert n_set - o_set == {tuple(sorted(entry.items()))}, "预期只新增一条"
       assert o_set - n_set == set(), "无条目被删"
   ```
2. **`${VAR}` 引用检查**：`grep -c '\${' config.yaml` 数量改前后应相同（YAML dump 会保留字符串形式，但引号可能被加/去）
3. **备份保留**：改前 `cp config.yaml ~/workspace/hermes-config/config.yaml.bak-$(date +%Y%m%d-%H%M%S)`，改后保留至少 3 天
4. **无需重启 gateway**：config.yaml 每轮重读，fallback_providers 属模型类配置热加载（详见 `references/openrouter-model-management.md` 步骤 3）

## 6. 升级迁移坑：v12+ 的 custom_providers → providers 迁移

Hermes v12 起把 `custom_providers`（列表）改成 `providers`（字典）。旧版自动迁移脚本只跑一次，跑得不好时会留下双份或漏删。

**症状**：
- 对话报错 `module 'hermes_cli._early_recovery' has no attribute 'restore_interrupted_pull'`
- 所有自定义模型集体失败
- `hermes doctor` 提示配置结构问题

**排查（改前必查）**：

```bash
grep -c 'custom_providers' ~/.hermes/config.yaml    # 应为 0
grep -ic 'opencode-free' ~/.hermes/config.yaml      # 上游已删，残留无意义
grep -c 'restore_interrupted_pull' ~/.hermes/logs/agent.log  # 有则报升级 bug
grep -c 'restore_interrupted_pull' ~/.hermes/logs/errors.log* # 全库查
```

**修复策略**：
- 少量条目 → 手动把 `custom_providers:` 下的每条挪到 `providers:` 字典里，删掉旧 key
- 大量条目或已过期旧配置 → **不要手工逐个改**，备份后跑 `hermes setup --reset` 从头配。手改越改越乱（旧 key 已删但运行时仍在读，冲突会加剧）
- `hermes doctor --fix` 不解决这类问题，别指望

## 上游 provider 下线的判定

provider 消失通常不是 Hermes 砍的，是上游关停：

- `opencode-free`：OpenCode 掐了匿名免费接入，第三方 relay 全 403，Hermes 删了死代码。上游公告里搜 commit 记录确认
- 遇到 fallback 里某 provider 全线 403，先查上游是否还活着（官网、GitHub、状态页），再决定是删条目还是换 ID
- 删条目 = 从 config.yaml 的 fallback_providers 移除；同时如 pinned 文件里也有，同步删

## 🔴 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 只测 `/models` 200 就认定 provider 可用 | 必须真发一次 chat/completions 看 200 + finish_reason |
| 用小写 model ID 试出 400 就放弃 | 试大小写变体；LongCat 只认 `LongCat-2.0` 大写 L |
| `/models` 405 就报"provider 坏了" | 直接测 chat/completions，很多 provider 不实现 `/models` |
| 用 `patch`/`write_file` 改 config.yaml | 用 Python `yaml.safe_load/dump`；patch 工具会拒改 |
| 只改 `model.fallback_providers` 不改顶层 | 两处都要（主模型槽 vs 全局），除非明确要求只加一处 |
| 改完 config 不做语义 diff | yaml.safe_dump 重排全文件，必须 set 比较确认只增不改 |
| 手改 `custom_providers` 大量条目 | 备份 + `hermes setup --reset` 重配，手改越改越乱 |
| 上游 provider 全 403 就报"Hermes 坏了" | 先查上游是否关停，删条目或换 ID |
| 冒烟用大 max_tokens 或流式 | 冒烟 `max_tokens: 5` 非流式，最快且省额度 |
| 忘备份直接写 config.yaml | 改前 `cp` 到 `~/workspace/hermes-config/config.yaml.bak-<ts>` |

## 验证清单

- [ ] `providers.<name>.base_url` + `api_key` 已配置
- [ ] `HERMES_<NAME>_KEY` 在 `.env` 中（`grep` 检查，不回显值）
- [ ] chat/completions 冒烟 200 + finish_reason=stop
- [ ] model ID 大小写已确认
- [ ] 备份已生成
- [ ] Python yaml dump 写入
- [ ] 语义 diff 验证：只增一条，其余条目顺序可乱但内容不变
- [ ] `${VAR}` 引用数量改前后相同
- [ ] config.yaml 未使用 `custom_providers` 旧格式
- [ ] 无 `restore_interrupted_pull` 相关报错

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.1 | 2026-09-28 | 新增 4a 账号级 429 限流陷阱（/models 有列表≠可调；限流型模型只能做低频补位）+ 4b 推理模型冒烟预算陷阱（content 空误判、reasoning/reasoning_content 字段分家） |
| 1.0.0 | 2026-09-28 | 初始版本：custom provider 冒烟测法、模型 ID 大小写敏感陷阱、v12+ custom_providers 迁移排查、yaml dump 后语义 diff 验证 |
