# Rust 工具链 Windows 安装参考

> 来源：2026-08-03 pdf-inspector skill 首次 Windows 部署会话

## 场景

需要在 Hermes git-bash (MSYS) Windows 环境中编译并安装 Rust 原生工具（如 `pdf-inspector`）。
Hermes 的 `terminal` 工具运行在 git-bash，所有命令通过 MSYS 翻译。Windows 原生 `.exe`
需要通过 `cmd.exe //c`、`powershell.exe` 或直接全路径调用。

## 安装步骤

### 1. 下载 rustup-init（必须使用国内镜像）

直接访问 `static.rust-lang.org` 经常超时，必须用清华镜像：

```bash
curl -sL "https://mirrors.tuna.tsinghua.edu.cn/rustup/rustup/dist/x86_64-pc-windows-msvc/rustup-init.exe" \
  -o /tmp/rustup-init.exe
```

### 2. 执行安装

```bash
cmd.exe //c "cd /d %TEMP% && rustup-init.exe -y --default-toolchain stable"
```

### 3. 配置 Cargo 镜像源

```bash
export RUSTUP_DIST_SERVER="https://mirrors.tuna.tsinghua.edu.cn/rustup"
```

### 4. 编译目标工具

```bash
export PATH="/c/Users/Administrator/.cargo/bin:$PATH"
export CARGO_HTTP_TIMEOUT="120"
cargo install <crate> --version <version>
```

## Windows 关键问题

### 问题 1：Windows Defender 阻止 rustup-init.exe

症状：`%1 不是有效的 Win32 应用程序`
修复：`Unblock-File -Path "$env:TEMP\rustup-init.exe"`

### 问题 2：工具链安装不完整（有 rust-analyzer 但无 cargo）

症状：
```
error: the 'cargo.exe' binary, normally provided by the 'cargo' component,
is not applicable to the 'stable-x86_64-pc-windows-msvc' toolchain
```

修复：先 `toolchain uninstall stable`，再 `toolchain install stable`

### 问题 3：NTFS 硬链接失败（os error 183）

症状：
```
could not create link from 'rustup.exe' to 'cargo.exe': 当文件已存在时
```

修复：先清理 `~/.cargo/bin/` 中的旧文件再安装

### 问题 4：工具链下载超时（os error 10054）

设置：
```bash
export RUSTUP_DIST_SERVER="https://mirrors.tuna.tsinghua.edu.cn/rustup"
```

### 问题 5：cargo install 超时

```bash
export CARGO_HTTP_TIMEOUT="120"
```

## 文件布局（安装完成后）

```
~/.cargo/bin/          ← symlink 目录
~/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/
    cargo.exe  rustc.exe  rust-analyzer.exe
```

## 验证

```bash
/c/Users/Administrator/.cargo/bin/cargo.exe --version
/c/Users/Administrator/.cargo/bin/rustc.exe --version
cargo install --list
```

## 典型一键命令

```bash
export PATH="/c/Users/Administrator/.cargo/bin:$PATH"
export RUSTUP_DIST_SERVER="https://mirrors.tuna.tsinghua.edu.cn/rustup"
/c/Users/Administrator/.cargo/bin/rustup.exe toolchain uninstall stable 2>/dev/null
/c/Users/Administrator/.cargo/bin/rustup.exe toolchain install stable
export CARGO_HTTP_TIMEOUT="120"
cargo install <crate> --version <version>
```