# 2026-09-02 微信掉线诊断实录

## 问题现象
用户反馈微信发消息没有回复，显示掉线。

## 诊断过程

### 1. 初步排查（失败）
- `tail ~/.hermes/logs/gateway.log` 返回空
- `grep error` 无结果
- `ps aux | grep hermes_cli` 无进程

**错误判断**：以为 Gateway 已停止

### 2. 实际状态
```bash
pgrep -f 'hermes_cli.main'
# 输出: 9401, 9402, running
```
Gateway 实际在运行，但日志无更新（已停滞）

### 3. Session 状态检查
```bash
cat ~/.hermes/sessions/sessions.json | python3 -c "..."
# 输出: agent:main:weixin:dm:o9cq80ylG83jweCSITObdlwWhugI@im.wechat: 
#       active_turn=615c91417e1b4aa1aeda3b3a7eeaedfb, suspended=False
```
发现微信 session 有活跃 turn，但无 iteration_count（处理卡住）

### 4. 根因定位
- Gateway 进程存活但消息处理管道卡死
- 最后一条 response ready: 11:26:06（177 chars）
- 之后 inbound 消息无处理日志
- API 连通性可能有问题（doctor 正在检查）

### 5. 修复措施
1. 安装 pip（venv 失效）: `curl bootstrap.pypa.io/get-pip.py | python`
2. 安装 Feishu 依赖: `pip install lark-oapi qrcode`
3. 重启 Gateway: pkill + 启动
4. WeChat 重连成功（11:20:25 connected）
5. 运行 `hermes doctor --fix` 检查 API 连通性

## 关键诊断命令

```bash
# 检查 Gateway 是否真正响应（而非仅进程存活）
grep -E 'response ready|inbound' ~/.hermes/logs/gateway.log | tail -5

# 检查微信 session 是否卡住
cat ~/.hermes/sessions/sessions.json | python3 -c "
import sys,json
d=json.load(sys.stdin)
for k,v in d.items():
    if 'weixin' in k:
        print(f'{k}: active_turn={v.get(\"active_turn_token\")}, iter={v.get(\"iteration_count\")}')
"

# 检查 API 连通性
hermes doctor --fix
```

## 经验教训

1. **进程存活 ≠ 服务正常**：Gateway 进程可能存在但消息处理管道卡死
2. **日志停滞是重要信号**：长时间无新日志输出表明服务异常
3. **Session 状态比进程状态更准确**：active_turn 存在但无 iteration 增长 = 处理卡住
4. **Hermes 升级后 venv 可能失效**：需检查 pip 和 hermes_cli 包是否完整
5. **Feishu 依赖需单独安装**：lark-oapi 和 qrcode 不在默认依赖中

## 后续观察

- Doctor 正在运行 API 连通性检查（40项并行）
- WeChat 已重连，需观察后续消息是否正常处理
- Feishu 因依赖缺失仍不可用（需后续处理）
