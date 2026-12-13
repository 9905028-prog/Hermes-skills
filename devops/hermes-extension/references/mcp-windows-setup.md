# MCP (Model Context Protocol) — Windows 安装与配置

> 记录日期：2026-08-06
> 环境：Windows 10, git-bash (MSYS), Hermes v0.19.0

---

## 根因

Hermes Agent 本身不内置 MCP 客户端，需要通过 `mcporter` CLI 工具来发现和调用 MCP 服务器。mcporter 通过 stdio 或 HTTP 与 MCP 服务器通信，将外部工具暴露为 Hermes 可调用的命令。

---

## 安装步骤

### 1. 安装 mcporter

```bash
# 全局安装
npm install -g mcporter

# 验证
mcporter --version
# 输出: mcporter 0.7.3
```

⚠️ 当前 npm 注册的 mcporter 最新版为 0.9.0，但全局安装后实际版本为 0.7.3（可能因 npmmirror.com 镜像缓存滞后）。

### 2. 配置 npm 国内镜像

```bash
npm config set registry https://registry.npmmirror.com
```

### 3. 安装 MCP 服务器

```bash
# 文件系统服务器（最实用）
npm install -g @modelcontextprotocol/server-filesystem

# 验证
npx -y @modelcontextprotocol/server-filesystem --help
# 输出: Secure MCP Filesystem Server running on stdio
```

---

## 配置方式（二选一）

### 方式 A：ad-hoc 模式（推荐，无需配置文件）

```bash
# 发现工具
mcporter list --stdio "npx -y @modelcontextprotocol/server-filesystem C:/Users/<user>/workspace C:/Users/<user>/Documents" --name fs --schema

# 调用工具
mcporter call fs.list_directory path="C:/Users/<user>/workspace" --output json
mcporter call fs.read_file path="C:/Users/<user>/workspace/readme.md" --output json
mcporter call fs.search_files path="C:/Users/<user>/workspace" pattern="*.py" --output json
```

### 方式 B：配置文件模式（不推荐在 Windows 上使用）

```bash
# 配置文件
mcporter --config "C:/Users/<user>/.mcporter.json" config add fs --stdio "npx -y @modelcontextprotocol/server-filesystem C:/Users/<user>/workspace"
```

⚠️ Windows 上的已知问题：
- `mcporter config add` 写入路径错误：`C:\c\Users\<user>\.mcporter.json`（MSYS 路径转义）
- `mcporter list` 在 config 模式下无法连接服务器（"offline — unable to reach server"）
- 推荐始终使用 ad-hoc 模式

---

## 文件系统 MCP 服务器（14 个工具）

| 工具 | 说明 | 示例 |
|------|------|------|
| `read_file` | 读取文件（已弃用，用 read_text_file） | `read_file(path: "/path/to/file")` |
| `read_text_file` | 读取文本文件 | `read_text_file(path: "/path/to/file", head: 10)` |
| `read_media_file` | 读取媒体文件（base64） | `read_media_file(path: "/path/to/image.png")` |
| `read_multiple_files` | 批量读取文件 | `read_multiple_files(paths: ["a.txt", "b.txt"])` |
| `write_file` | 写入/覆盖文件 | `write_file(path: "/path/to/file", content: "hello")` |
| `edit_file` | 行级编辑（旧→新替换） | `edit_file(path: "/path/to/file", edits: [{oldText: "a", newText: "b"}])` |
| `create_directory` | 创建目录 | `create_directory(path: "/path/to/dir")` |
| `list_directory` | 列出目录内容 | `list_directory(path: "/path/to/dir")` |
| `list_directory_with_sizes` | 列出目录内容（含大小） | `list_directory_with_sizes(path: "/path/to/dir", sortBy: "size")` |
| `directory_tree` | 递归目录树 | `directory_tree(path: "/path/to/dir", excludePatterns: ["node_modules"])` |
| `move_file` | 移动/重命名文件 | `move_file(source: "/path/a", destination: "/path/b")` |
| `search_files` | 搜索文件 | `search_files(path: "/path", pattern: "*.py")` |
| `get_file_info` | 文件元数据 | `get_file_info(path: "/path/to/file")` |
| `list_allowed_directories` | 列出允许的目录 | `list_allowed_directories()` |

---

## 常见问题排查

### mcporter 报 "No MCP servers configured"

**原因**：配置文件路径错误或未传递 `--config` 参数。
**修复**：使用 ad-hoc 模式替代。

### "@modelcontextprotocol/server-filesystem" 报 "Access denied - path outside allowed directories"

**原因**：文件路径不在服务器启动时指定的目录白名单内。
**修复**：在 `--stdio` 命令中追加更多允许目录。
```bash
mcporter list --stdio "npx -y @modelcontextprotocol/server-filesystem C:/Users/<user>/workspace C:/Users/<user>/Documents" --name fs
```

### mcporter 报 "offline — unable to reach server"

**原因**：mcporter v0.7.3 在 Windows 上无法通过 stdio 正确启动通过 `config add` 注册的服务器。
**修复**：使用 ad-hoc 模式（`--stdio`）替代配置文件。

### 安装 MCP 服务器包超时

**原因**：npm registry 访问慢。
**修复**：确保配置了 npmmirror.com 镜像。
```bash
npm config set registry https://registry.npmmirror.com
```