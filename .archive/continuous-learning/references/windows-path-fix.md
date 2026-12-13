# Windows 路径处理注意事项

## 问题

在 Windows 环境下，`write_file` 工具会 mangling `/c/Users/...` 路径。

## 症状

```
# 预期: /c/Users/Administrator/...
# 实际: C:\c\Users\...  (错误路径)
```

## 解决方案

### 方法 1: 使用 terminal heredoc

```python
python << 'PYEOF'
import os
path = os.path.expanduser('~')
# 使用 path 构建完整路径
PYEOF
```

### 方法 2: 使用 native Windows 路径

```
C:/Users/Administrator/...  # 使用正斜杠
C:\\Users\\Administrator\\...  # 使用双反斜杠
```

### 方法 3: skill_manage write_file

`skill_manage(action='write_file')` 没有此问题，因为路径解析相对于 skill 目录。

## 验证

```bash
ls -la ~/AppData/Local/hermes/
# 应能列出目录内容
```

## 相关场景

- 使用 `write_file` 工具写入用户主目录下的文件
- 构建绝对路径时
- 跨平台脚本中处理路径

## 注意

- 此问题仅影响 `write_file` 工具
- `terminal` 工具使用 bash (git-bash/MSYS)，支持 `/c/...` 路径
- `skill_manage` 工具路径解析相对于 skill 目录，不受影响