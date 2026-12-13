# Windows 下 npm 全局命令不可用修复

当 `npm install -g <package>` 后命令在 shell 中找不到时的解决方案。

---

## 问题原因

Windows 下 npm 全局包安装在 `C:\home\gc\.npm-global`（或其他自定义 prefix），但 bash (git-bash/MSYS) 的 PATH 可能不包含该目录，或 `.cmd` 文件无法直接执行。

---

## 诊断

```bash
# 检查 npm prefix
npm config get prefix

# 检查 npm global bin 目录
npm root -g
# 或
npm bin -g

# 检查该目录是否存在
ls "$(npm root -g)/../bin/"
```

---

## 解决方案

### 方案1: 添加 npm bin 到 PATH

```bash
export PATH="C:/home/gc/.npm-global/bin:$PATH"
```

添加到 `~/.bashrc` 或 `~/.bash_profile` 持久化。

### 方案2: 创建 .cmd 包装器

对于 npm 全局包的 `.cmd` 文件，手动创建 Windows 批处理包装器：

```cmd
@echo off
node "C:/home/gc/.npm-global/node_modules/package-name/dist/cli.mjs" %*
```

保存到 `C:/home/gc/.npm-global/bin/package-name.cmd`

### 方案3: 创建 shell 包装器（推荐）

```bash
cat > ~/.local/bin/package-name << 'EOF'
#!/bin/bash
node "C:/home/gc/.npm-global/node_modules/package-name/dist/cli.mjs" "$@"
EOF
chmod +x ~/.local/bin/package-name
```

确保 `~/.local/bin` 在 PATH 中。

---

## 示例：skill-creator

```bash
# 创建 shell 包装器
cat > ~/.local/bin/skill-creator << 'EOF'
#!/bin/bash
node "C:/home/gc/.npm-global/node_modules/skill-creator/dist/cli.mjs" "$@"
EOF
chmod +x ~/.local/bin/skill-creator

# 验证
~/.local/bin/skill-creator --version
```

---

## 示例：ecc-universal

```bash
# 创建 .cmd 包装器
cat > "C:/home/gc/.npm-global/bin/ecc.cmd" << 'EOF'
@echo off
node "C:/home/gc/.npm-global/node_modules/ecc-universal/scripts/ecc.js" %*
EOF

# 创建 shell 包装器
cat > ~/.local/bin/ecc << 'EOF'
#!/bin/bash
node "C:/home/gc/.npm-global/node_modules/ecc-universal/scripts/ecc.js" "$@"
EOF
chmod +x ~/.local/bin/ecc
```
