# OpenRouter 模型管理（选模型 → 实测 → 写 fallback → 防覆盖）

适用：为用户挑选/核实 OpenRouter 模型（尤其免费层 `:free`）并写入 `~/.hermes/config.yaml` 的 `fallback_providers` 供智能路由调度。

## 1. 核实外部模型清单（用户常从别处复制模型表）

逐条对照实时目录，不要采信表中的模型存在性：

```bash
curl -s --max-time 20 "https://openrouter.ai/api/v1/models" -o /tmp/or.json
```

- 免费判定：`pricing.prompt == 0 and pricing.completion == 0`（不要只看 id 以 `:free` 结尾，个别免费模型无后缀）
- 输入/输出模态看 `architecture.input_modalities` / `output_modalities`；fallback 用途只收文本输出（audio 输出模型无用）
- 外部表常见的过期项：模型已下架但表里仍列。不存在的 id 直接报告"目录中不存在"，并为相近需求给出目录中真实存在的替代（同场景的其他免费模型）。
- 速度类宣称（"每秒 1-2 req"等）无法静态验证，标注为不可靠，以实测 TTFT 为准。

## 2. 评分与实测

- 综合分参考：能力静态分（按名称里的参数量/档位，如 550b>super>120b>26b）40% + 上下文 30% + 实测 TTFT 30%。评分仅供参考，最终门槛是冒烟 200。
- 测速用流式请求，`max_tokens` 取小值（≤10，测速场景，避免浪费免费额度）：
  ```bash
  curl -N -X POST https://openrouter.ai/api/v1/chat/completions \
    -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' \
    -d '{"model":"<id>","messages":[{"role":"user","content":"Say OK"}],"max_tokens":5,"stream":true}'
  ```
- **reasoning 模型只发 `reasoning_delta`，不发明文 delta**：流里检测首个 token 时同时匹配 `"delta"` 和 `reasoning_delta`，否则误判"无响应"。
- 免费层 429 有分钟/日配额：实测撞 429 时退避重试（8s/16s），仍失败则该模型不记速度分，不中断流程；测速请求之间 sleep 数秒。
- 冒烟 403/404 = 下架或区域限制：从候选中剔除，不写入配置。

## 3. 写配置（固定步骤）

1. 备份：`shutil.copy(config.yaml, ~/.hermes/backups/config.yaml.<ts>.bak)`
2. `yaml.safe_load` → 修改 `fallback_providers`（移除同 provider 旧条目 → 追加新条目，保持其余条目原顺序）→ `yaml.safe_dump(allow_unicode=True, sort_keys=False)` 写回。禁止手改 yaml 文本
3. 读回 `yaml.safe_load` 验证条目数与顺序
4. `grep KEY ~/.hermes/.env` 确认 provider key 存在（不回显值）
5. 每个新模型冒烟 200
6. 无需重启 gateway：config.yaml 每轮重读，.env 按 mtime 热加载

## 4. pinned 名单保护（防自动任务覆盖手动配置）

自动化配置任务（如每周模型轮换 cron）会把目标 provider 的 fallback 条目整体替换。手动加过的模型必须保护：

- pinned 名单文件：`~/.hermes/config/openrouter_pinned.txt`（每行一个 model id）
- cron 任务的 prompt 中写明：写配置时 "pinned ∪ 新 top-N" 取并集，pinned 条目永不删除；若 pinned 模型实测 403/下架则移除并在报告中提示用户更新 pinned 文件
- 用户后续要新增保护模型时，手动改 config.yaml 的同时追加进 pinned 文件，两步必须一起做（只做第一步会被下轮自动任务清掉）
