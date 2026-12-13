# Windows 文件锁定问题排查记录

## 问题场景

hermes-web-ui 在 Windows 上更新时，UI 升级按钮无反应，命令行更新失败：

```
⚠ Failed to clean npm cache, continuing update: spawnSync C:\Program Files\nodejs\npm.cmd EINVAL
'\"C:\Program Files\nodejs\npm.cmd\"' 不是内部或外部命令...

npm error code EBUSY
npm error syscall rename
npm error path C:\home\gc\.npm-global\node_modules\hermes-web-ui
npm error EBUSY: resource busy or locked
```

## 错误分析

| 错误 | 原因 |
|------|------|
| `npm.cmd EINVAL` | Windows 系统对 `.cmd` 文件的 spawnSync 调用存在路径解析问题 |
| `EBUSY: resource busy or locked` | npm 更新需要 rename 操作，但文件被 node 进程锁定 |
| `taskkill /F /IM node.exe` 失败 | 在 bash/MSYS 环境下 taskkill 参数解析异常 |

## 解决步骤

### 1. 停止 hermes-web-ui 服务
```bash
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" stop
```

### 2. 终止 node 进程（使用 Python 绕过 bash 参数问题）
```bash
python -c "import subprocess; subprocess.run(['taskkill', '/F', '/IM', 'node.exe'], capture_output=True)"
```

### 3. 安装到全新目录（绕过锁定）
```bash
npm install -g hermes-web-ui --prefix "C:\home\gc\.npm-global-new"
```

### 4. 验证并启动
```bash
node "C:\home\gc\.npm-global-new\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" status
node "C:\home\gc\.npm-global-new\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" start
```

## 预防措施

- **定期重启 Windows**：彻底清理文件句柄锁定
- **更新前先停止服务**：不要依赖 UI 升级按钮
- **使用新目录安装**：避免原地更新导致的锁定冲突
- **配置 PATH**：将新目录的 bin 加入 PATH，方便后续使用

## 版本信息

- 旧版本：v0.6.10
- 新版本：v0.6.11 (2026-06-06)
- GitHub Release: https://github.com/EKKOLearnAI/hermes-web-ui/releases/tag/v0.6.11
