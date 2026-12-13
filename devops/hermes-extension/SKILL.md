---
name: hermes-extension
description: Integrate third-party Python libraries and tools into Hermes Agent to extend its capabilities. Covers installation, code integration, configuration, and verification.
category: devops
version: 1.0.0
created: 2026-06-21
tags:
  - hermes
  - integration
  - extension
  - third-party
  - compression
  - tool-output
---

# Hermes Extension — Third-Party Integration

Integrate third-party Python libraries and tools into Hermes Agent to extend its capabilities. Covers installation, code integration, configuration, and verification.

---

## 🔴 检查点设计

| 阶段 | 检查点 | STOP 条件 |
|---|---|---|
| **安装** | `python3 -m pip install <package>` 成功且验证通过 | 裸 `pip install` 指向错误解释器 → 查 `python3 -m pip show <package>` Location 路径是否与 `which python3` 一致；不一致时改用 `python3 -m pip install` |
| **功能验证** | 导入测试通过 | 导入失败 → 检查 venv 路径；若是解释器 mismatch，请改用 `python3 -m pip install` 重装 |
| **代码集成** | 语法检查通过 (`python -c "import ast; ast.parse(source)"`) | 语法错误 → 立即修复 |
| **配置** | config.yaml 配置块有效 | 配置格式错误 → 验证 YAML |
| **集成测试** | 压缩/功能效果符合预期 | 效果不达标 → 调整参数 |

---

## 📋 标准流程

### 1. 安装第三方包

**标准安装（纯 Python 包）：**
```bash
# 始终通过明确的 python3 -m pip 指向目标解释器
# 切勿使用裸 pip（它可能指向 Hermes venv 而非运行中的 python3）
python3 -m pip install <package> -i https://pypi.tuna.tsinghua.edu.cn/simple

# 如果超时/失败，手动下载 wheel 并回退
curl -sL "<wheel_url>" -o /tmp/package.whl
python3 -m pip install /tmp/package.whl
```

**验证解释器一致性**：
```bash
# 确认 pip 指向的 python 与当前 python3 一致
python3 -c "import sys; print(sys.executable)"
python3 -m pip show <package> | grep Location
```

**解释器不一致时的补救**：
```bash
# 如 pip 指向 Hermes venv 但 python3 是系统解释器，可显式退避
# 使用系统 python3 的 pip
python3 -m pip install <package>  # 若仍指错 venv，请用 `which python3` 确认并激活对应 venv
```

**C++ 扩展库安装（PaddlePaddle / PyTorch / OpenCV 等）：**
> 不要安装到 Hermes venv — 使用独立 venv 隔离模式，见 `references/isolated-venv-pattern.md`
```bash
# 创建隔离 venv
/c/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe \
  -m venv "C:\Users\Administrator\.hermes\<name>"

# ⚠️ 必须清除 PYTHONPATH 再安装
PYTHONPATH= /c/Users/Administrator/.hermes/<name>/Scripts/python.exe \
  -m pip install <package> -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**验证**：
```bash
python -c "import <package>; print('OK')"
```

### 2. 创建集成模块

在 `agent/` 目录下创建压缩/集成模块：

```
agent/<feature>_compressor.py  # 或 agent/<feature>_integrator.py
```

模块结构：
- 懒加载组件（避免启动时阻塞）
- 工具分类（哪些工具需要处理）
- 核心处理函数（`compress_<type>()` 或 `handle_<type>()`）
- 统计/诊断函数

### 3. 集成到 Hermes 核心

**定位集成点**：
```bash
grep -n "function_result = " agent/tool_executor.py | head -10
```

**添加导入**：
```bash
sed -i '/from agent.tool_dispatch_helpers import (/a from agent.<module> import <function>' agent/tool_executor.py
```

**插入处理逻辑**（在 `function_result` 赋值后、`maybe_persist_tool_result` 前）：
```bash
sed -i '/# Unwrap _multimodal/a\        # ── <Feature> Processing ──────────────────────────────────────\n        function_result = <function>(name, function_result, getattr(agent, "<config_key>", None))' agent/tool_executor.py
```

**语法验证**：
```bash
cd /c/Users/Administrator/AppData/Local/hermes/hermes-agent
python -c "import ast; ast.parse(open('agent/tool_executor.py').read()); print('Syntax OK')"
```

### 4. 添加配置

在 `~/.hermes/config.yaml` 末尾添加：

```yaml
<feature>:
  <subfeature>:
    enabled: true
    min_chars: 200
    tools:
      <tool_name>:
        enabled: true
        min_chars: 100
```

### 5. 重启验证

```bash
# 关闭 Hermes
taskkill /F /IM hermes.exe
taskkill /F /IM hermes-gateway.exe
taskkill /F /IM hermes-webui.exe

# 启动
bash ~/AppData/Local/hermes/scripts/hermes-start-all.sh

# 验证
python -c "from agent.<module> import <function>; print('Import OK')"
```

---

## 🔴 失败模式编码

| 失败场景 | 触发条件 | 修复方案 |
|---|---|---|
| **pip 超时** | 网络慢/镜像不可达 | 手动下载 wheel 并本地安装 |
| **PYTHONPATH 污染** | 安装到独立 venv 时被 Hermes PYTHONPATH 干扰 | 安装命令前加 `PYTHONPATH=` 清除 |
| **解释器不匹配** | 裸 `pip` 安装到 Hermes venv 而 `python3` 是系统解释器 | 始终用 `python3 -m pip install`；不一致时查 `which python3` 与 `python3 -m pip show <pkg> | grep Location` 对照 |
| **Windows venv 路径** | `-m venv /c/Users/...` 静默创建空目录 | 用 `C:\Users\...` 原生路径 |
| **C++ 扩展 oneDNN 兼容** | PaddlePaddle 3.3.x 的 oneDNN bug | 降级到 3.2.x |
| **C++ 输出噪音** | 原生库打印到 stdout 文件描述符 | 用 `os.dup2(devnull, 1)` 重定向 |
| **patch 工具路径错误** | Windows 路径解析为 `C:\c\...` | 改用 `sed` 直接操作文件 |
| **语法错误** | sed 插入破坏原有结构 | `python -c "import ast; ast.parse(...)"` 验证后修复 |
| **导入失败** | venv 未激活/路径错误 | 在 Hermes venv 中安装 |
| **配置不生效** | config.yaml 格式错误/缩进错误 | 用 YAML 验证器检查缩进 |
| **功能无效果** | min_chars 阈值过高 | 降低阈值或测试长内容 |

---

## 🚫 反例与黑名单

- ❌ 不要使用 `patch` 工具编辑 `agent/` 目录下的文件（Windows 路径解析问题）
- ❌ 不要使用 `execute_code` 修改 Hermes 核心代码（被系统拦截）
- ❌ 不要在安装包时忽略国内镜像（大概率超时）
- ❌ 不要跳过语法验证步骤
- ❌ 不要假设所有工具结果都是字符串类型（需检查 `isinstance(str)`）
- ❌ 不要将 C++ 扩展库安装到 Hermes 主 venv（用独立 venv 隔离）
- ❌ 不要用 MSYS 路径给 `python -m venv`（用 `C:\Users\...` 原生路径）

---

## 验证清单

- [ ] 包安装成功（`python3 -m pip show <package>`）
- [ ] pip 目录与 python3 解释器一致（`python3 -m pip show <package> | grep Location` 对照 `which python3`）
- [ ] 模块导入成功（`python -c "from agent.<module> import ..."`）
- [ ] 语法检查通过（`python scripts/syntax_check.py <file>` 或 `ast.parse`）
- [ ] config.yaml 配置块有效
- [ ] 功能测试通过（压缩率/效果符合预期）
- [ ] Hermes 重启后无报错

---

## 支持文件

- `references/cron-behavior.md` — Hermes cron 任务行为参考（tick 触发机制、输出位置）
- `references/headroom-integration.md` — Headroom 集成完整参考
- `references/isolated-venv-pattern.md` — 独立 venv 隔离模式（C++ 扩展库安装 + PYTHONPATH 污染修复 + 文件描述符级噪音抑制）
- `references/mcp-windows-setup.md` — MCP 服务器 Windows 安装与配置
- `scripts/syntax_check.py` — Python 语法验证脚本（集成后必用）

---

## 版本历史

| 版本 | 日期 | 变更 |
|---|---|---|
| v1.2 | 2026-08-04 | 新增独立 venv 隔离模式（C++ 扩展库安装）；新增 PYTHONPATH 污染/Windows 路径/oneDNN 兼容/噪音抑制等失败模式；新增 references/isolated-venv-pattern.md |
| v1.1 | 2026-06-21 | 添加 cron 任务触发行为说明、sed 语法验证脚本、execute_code 拦截说明 |
| v1.0 | 2026-06-21 | 初始创建，基于 Headroom 集成经验 |

---

## 参考案例

- **Headroom 集成**：`headroom_compressor.py` + `tool_executor.py` 补丁 + `config.yaml` 配置
- **压缩效果**：LogCompressor 90.8% 压缩率，SmartCrusher 27-62% 压缩率

---

## MCP (Model Context Protocol) 服务器集成

MCP 服务器将外部工具/API 封装为 Agent 可调用的工具。Hermes 通过 `mcporter` CLI 工具发现和调用 MCP 服务器。

### 工作流

```
mcporter list --stdio "npx ..." --name server_name  → 发现可用工具
mcporter call server_name.tool_name key=value       → 调用工具
```

### 安装 MCP 支持

```bash
npm install -g mcporter
npm config set registry https://registry.npmmirror.com  # 国内镜像
```

### 实用 MCP 服务器推荐

| 服务器 | 用途 | 安装命令 |
|--------|------|---------|
| **文件系统** | 读写文件、目录浏览、搜索 | `npm install -g @modelcontextprotocol/server-filesystem` |
| **SQLite** | 数据库查询 | `npm install -g @modelcontextprotocol/server-sqlite` |
| **GitHub** | Issue/PR/仓库管理 | `npm install -g @modelcontextprotocol/server-github` |

### Windows 注意事项

1. **git-bash 路径转义**：`~` 被解析为 MSYS 根路径，`--config` 参数必须用 Windows 绝对路径（`C:/Users/...`）
2. **ad-hoc 模式优先**：mcporter v0.7 的 `config add` 在 Windows 上写入路径错误（`C:\c\Users\...`），推荐使用 `--stdio` ad-hoc 模式替代配置文件
3. **npm 镜像**：首次安装 `@modelcontextprotocol/server-*` 包时，设置 `npm_config_registry` 环境变量或直接使用 npmmirror.com

### 完整示例：文件系统 MCP 服务器

```bash
# 1. 安装包
npm install -g @modelcontextprotocol/server-filesystem

# 2. 发现工具（ad-hoc 模式）
mcporter list --stdio "npx -y @modelcontextprotocol/server-filesystem C:/Users/<user>/workspace" --name fs --schema

# 3. 调用工具
mcporter call fs.list_directory path="C:/Users/<user>/workspace" --output json
mcporter call fs.search_files path="C:/Users/<user>/workspace" pattern="*.py" --output json
mcporter call fs.read_file path="C:/Users/<user>/workspace/readme.md" --output json
```

详细 Windows 安装步骤见 `references/mcp-windows-setup.md`。