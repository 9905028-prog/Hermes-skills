# REA 插件安装（含网络回退流程）

适用于：安装 REA（逆向工程）官方插件，且直连 GitHub 受限的环境。

## 前置条件

- Hermes Agent >= 0.22.0
- Node.js 22.19+ / 24.11+ / 26+（**不支持 23、25 系列**）
- 已配置 ghproxy.net 镜像或其他国内 GitHub 镜像

## 标准流程

### 1. 检查 Node 版本
```bash
node -v   # 必须符合上述版本要求
```

### 2. 尝试官方安装
```bash
hermes plugins install rea
```
若成功 → `hermes plugins enable rea` → 完成。

### 3. 网络失败时的手工落位（核心回退）

**症状**：`fatal: unable to access 'https://github.com/NousResearch/hermes-official-plugins/': Error in the HTTP2 framing layer`

**步骤**：
```bash
# 3.1 通过镜像克隆官方插件仓库（稀疏 checkout 仅取 rea 目录）
git clone --depth 1 --filter=blob:none --sparse \
  "https://ghproxy.net/https://github.com/NousResearch/hermes-official-plugins.git" \
  /tmp/hermes-official-plugins
cd /tmp/hermes-official-plugins
git sparse-checkout set rea

# 3.2 复制到用户插件目录
rm -rf ~/.hermes/plugins/rea
cp -r /tmp/hermes-official-plugins/rea ~/.hermes/plugins/rea

# 3.3 启用插件
hermes plugins enable rea
```

### 4. 验证
```bash
hermes plugins list --plain --no-bundled | grep rea
# 应显示: enabled  user  0.2.0  rea
```

### 5. **必须重启 Gateway** 让 MCP Server 生效

插件启用后会提示：`Gateway reloaded plugins — deferred: MCP servers (next session)`。
REA 的 MCP Server（`npx rea-agents@6.7.0 mcp`）仅在 **Gateway 重启后** 真正激活，随后 `tool_search` 才能发现 REA 工具。

```bash
# 外部重启脚本（避免在 Gateway 进程树内重启被拦）
hermes gateway restart   # 若被拦，改用独立脚本 / launchd bootout+bootstrap
```

## 常见坑与规避

| 坑 | 现象 | 规避 |
|----|------|------|
| **npm registry 国内慢** | `npx rea-agents@6.7.0` 首次运行卡在下载 | 预先 `npm config set registry https://registry.npmmirror.com` 或耐心等待 |
| **敏感操作无审批** | REA 部分工具可启动程序、覆盖文件，Skill 要求先询问但未强制工具级审批 | 首次仅用官方练习包（`rea.tools/examples/notes-example.zip`）或有权限的测试文件 |
| **数据外发** | 证据片段会发给云端模型，敏感项目需按数据流选运行环境 | 本地模型或隔离环境跑敏感二进制 |
| **旧安装残留污染** | `~/.hermes/plugins/.install-*` 临时目录干扰插件发现 | 安装失败后必清 `rm -rf ~/.hermes/plugins/.install-*` |

## 快速自测（官方练习包）
```bash
# 下载练习包
curl -o /tmp/notes-example.zip \
  "https://ghproxy.net/https://github.com/morluto/rea/raw/main/examples/notes-example.zip"
unzip /tmp/notes-example.zip -d /tmp/notes-example/

# 在 Hermes chat 中发送：
请使用 REA 插件的 reverse-engineer-anything Skill。
把练习包（/tmp/notes-example/）做静态分析，告诉我 Export notes 按钮点击后经过哪些文件和函数？
notes.csv 保存到哪里，包含哪些字段？
先给概要，再给具体文件位置和证据。
```

## 关键配置片段

`~/.hermes/plugins/rea/mcp.json`（由插件自带，无需手动编辑）：
```json
{
  "mcpServers": {
    "rea": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "rea-agents@6.7.0", "mcp"],
      "env": {
        "REA_GHIDRA_STARTUP_TIMEOUT_MS": "900000",
        "REA_PWNTOOLS_PYTHON": "${REA_PWNTOOLS_PYTHON}"
      }
    }
  }
}
```

`~/.hermes/plugins/rea/plugin.json` 关键字段：
- `name: "rea"`
- `version: "0.2.0"`
- `requires Hermes >=0.22.0`

---
> 同类手工落位模式另见：**§8.5 社区 Git 插件安装失败四连根因 + 手工落位（holographic 实例）**。
