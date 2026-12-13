# 媒体投递白名单（media_delivery_allow_dirs）配置与排障

## 规则：键必须放在 gateway: 段内

微信/飞书等平台的图片、文档附件投递受白名单校验。config.yaml 里这个键的有效位置是 **`gateway:` 段下**：

```yaml
gateway:
  media_delivery_allow_dirs:
    - /Users/zhangqing/workspace
```

写在顶层（0 缩进、夹在其他顶层键中间）= 无效。代码只读 `config["gateway"]["media_delivery_allow_dirs"]`，顶层同名键不会被发现。症状：配置"看着加了"但所有图片附件推送全被拒。

## 生效机制（决定要不要重启 Gateway）

`gateway/media_policy.py`：
- 多 profile（存在 HERMES_HOME 会话覆盖）路径：每次投递动态读 config → 改完立即生效，**无需重启**。
- 单 profile 默认路径：Gateway **启动时**把 config 桥接进 `HERMES_MEDIA_ALLOW_DIRS` env → 已运行的 Gateway 拿的是启动时的旧值，必须重启才生效。
- 诊断（Gateway 在线安全，离线调用不碰 state.db）：
  `cd ~/.hermes/hermes-agent && ./venv/bin/python -c "from gateway.media_policy import media_delivery_allow_dirs; print(repr(media_delivery_allow_dirs()))"` → 返回 `''` = 白名单未生效。
- 旁证：`grep "denied by the delivery policy" ~/.hermes/logs/errors.log` 能看到逐次被拒的 MEDIA 路径。

## 不重启 Gateway 的替代通道

`hermes send --to weixin "MEDIA:<path>"`（或 feishu）在发送前**重新读 config.yaml**，所以改对位置后无需重启就能推图；但当前会话回复里直接带 `MEDIA:` 仍走启动时 env，旧 Gateway 会拒。iLink 冷却期约 35s，失败要退避重试。

## 验证清单

1. 日志 1 分钟内无新的 `Skipping MEDIA directive path (denied by the delivery policy)`
2. 用户侧确实收到图片附件（文字消息 ≠ 图片送达）
3. 改键位置用 `hermes config set gateway.media_delivery_allow_dirs <dir>`——agent 无权直接 patch config.yaml（安全策略拒绝），terminal 写 yaml 也可能被 state-db-writer-guard 误拦，`hermes config set` 是唯一稳妥通道
