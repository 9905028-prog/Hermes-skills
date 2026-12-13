# WebUI 常见显示异常排障

## 端口固定为 8648

Ekko Studio WebUI 固定监听 `127.0.0.1:8648`，由 LaunchAgent `ai.hermes.webui` 管理（macOS）。

**常见误判**：用户记错端口（如 9119）导致"打不开"。

**核验命令**：
```bash
# 端口是否监听
lsof -i :8648
# HTTP 可达性
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8648/
# launchd 状态
launchctl list | grep hermes.webui
```

**配置文件来源**：`~/.hermes/config.yaml` 中 `HERMES_WEB_UI_URL: http://127.0.0.1:8648`。

## 双 OpenRouter 卡片

**现象**：WebUI「通用模型」页显示两张 OpenRouter 配置卡片。

**根因**：`inventory.py::_duplicates_builtin_aggregator` 的设计逻辑——当用户通过 `providers.openrouter` 配置了 OpenRouter，内置的 aggregator 行成为它的镜像：

- 内置行（`OpenRouter`）：`is_aggregator=True`，静态目录，无 API key，显示 409 个模型
- Custom 行（`openrouter`）：用户配置，有 API key，实时拉取，显示 445 个模型

内置行的 catalog 被算作 custom 行的子集，所以内置行显示 `total=0`，但 UI 仍然渲染两张卡片。

**操作建议**：
- 只用上方带「当前默认」橙色标签的卡片
- 不要删除下方 custom 卡片——删除后回退到静态目录（409 个），丢失 API key 能看到的额外 36 个模型
- 两张卡片不影响实际调用，路由始终走 custom 行
