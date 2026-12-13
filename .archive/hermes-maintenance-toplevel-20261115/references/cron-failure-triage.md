# Cron 任务失败排查（state-db-writer-guard 拦 `hermes cron` 时的离线路径）

## 前提约束

Gateway 在线时 `hermes cron runs` / `cron show` / `cron list` / `cron edit` **全部被 state-db-writer-guard 拦**（会开/轮换 state.db 的 WAL 世代）。不要重试、不要换等价写法（sqlite3 / python -c / cp 都拦）。改走文件直读：

| 数据 | 位置 | 用途 |
|---|---|---|
| job 定义 + 历史状态 | `~/.hermes/cron/jobs.json`（顶层 `jobs` 数组） | prompt、model、provider、schedule、last_error、last_run_at |
| 单次运行的完整请求/响应 | `~/.hermes/sessions/request_dump_cron_<jobid>_<ts1>_<ts2>.json` | **真实失败原因在这里** |
| API 调用逐条明细 | `~/.hermes/logs/agent.log`，grep `cron_<jobid>` | 失败前跑了多少次 API 调用、耗时、cache 命中率 |

## 三步诊断

**① 读 job 定义**（`jobs.json` 顶层是 `{jobs: [...], updated_at}`，别当 list 解析）：

```bash
python3 - <<'PY'
import json
d=json.load(open('/Users/zhangqing/.hermes/cron/jobs.json'))
for j in d['jobs']:
    if '662ca7c38939' in str(j.get('id','')):   # 替换成目标 job id
        print(json.dumps({k:j.get(k) for k in [
            'id','name','prompt','model','provider','script','no_agent',
            'schedule_display','last_status','last_error','last_run_at',
            'next_run_at','deliver','failure_streak','repeat','enabled']},
            ensure_ascii=False, indent=2))
PY
```

关键字段：`last_error` = 模型层失败的原文；`last_delivery_error` = 仅投递失败（任务主体其实成功了）；`repeat.completed` / `failure_streak` 判断是偶发还是连续。

**② 读 request dump 拿真实响应体**。dump 是单个 JSON：`reason`（如 `max_retries_exhausted`）、`request`（method/url/model/messages，messages 里是完整 prompt）、**尾部 `error`**（`type`、`message`、`status_code`、`response_status`、`request_id`、`body.message`）。

```bash
python3 - <<'PY'
import json, glob
f=sorted(glob.glob('/Users/zhangqing/.hermes/sessions/request_dump_cron_<jobid>_*.json'))[-1]
d=json.load(open(f))
print('reason:', d.get('reason'))
print('model :', d['request']['body'].get('model'))
e=d.get('error',{})
print('status:', e.get('status_code'))
print('msg   :', e.get('body',{}).get('message'))
print('reqid :', e.get('request_id'))
PY
```

`error.body.message` 是 provider 原始报错（常含 request id，可提交给 vendor）。**这是判定「429 是真的」与「本地抖动」的唯一权威证据**，比 job 的 last_error 更细。

**③ 交叉验证：失败前实际消耗了多少**

```bash
grep "cron_<jobid>" ~/.hermes/logs/agent.log | grep "API call #" | tail -30
```

看最后一条的 `API call #N` 与 latency 时间跨度。升级类任务常见 20–30 次调用、跨 5–8 分钟才撞限流——这个数直接说明「免费档额度撑不住一次完整升级」。

## 失败分类判定表

| 信号 | 失败类型 | 动作方向 |
|---|---|---|
| `last_error` 含 `HTTP 429/401/5xx` | 模型/额度层失败，任务主体未执行 | 看 pin 与 fallback，见下 |
| 仅 `last_delivery_error` 非空 | 任务成功了但没送到目的地 | 查投递通道（平台连接、127.0.0.1 桥端口、media policy），别动 prompt |
| dump 里 `reason=max_retries_exhausted` 且无 `error` 块 | 网络/超时型，非 provider 拒绝 | 重试策略或网络可达性 |
| job 里 `state: paused` / `enabled: false` | 不是失败，是被暂停 | 确认是否故意暂停 |

## pin + 免费档额度是升级 cron 的高危组合

`hermes cron edit <id> --pin` 把 `model`+`provider` 写死进 job，**pin 的 job 不走 `fallback_providers` 链**。升级类 cron 若为 agent 会话（非 `--no-agent`），一次完整跑 20–30 次 API 调用，免费档 provider 的速率限额在一次升级内即被打穿。

修复优先级：① 改 `script` + `no_agent: true` 纯脚本跑（零模型额度、行为可预测）→ ② `--unpin` 跟随主 fallback 链 → ③ 换非免费档 provider。

**⚠️ cron prompt 禁写裸 `pkill` / 裸 `gateway run`**：cron agent 会话本身在 gateway 进程树里，prompt 里的 `pkill -f "hermes_cli.main.*gateway"` 会先杀掉承载自己的进程，脱离环境再拉起结果不可控。升级类 cron 的 prompt 只应引用自我脱离脚本路径。

## 报告形状与执行边界

- 报告里给出：provider 原始响应体 + request id + 失败前的 API 调用次数 + 哪些 fallback 本可承接，再列选项交用户裁决。
- **gateway 在线时 `hermes cron edit/--unpin/disable` 全部被 guard 拦**——要么让用户在终端执行，要么直改 `jobs.json` 后重启 gateway。报告里必须说清哪一步由谁做，别输出「需要你手动」却不给可执行命令。
- 动手前先扫 `jobs.json` 有无**重复任务**（名字不同、目的相同）。留两个等价升级 cron = 双倍额度消耗 + 双倍失败通知；旧的若还带危险 prompt，更应停掉。
