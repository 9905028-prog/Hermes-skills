# 技能安装 — GitHub 限速规避方案

当 `hermes skills install <repo>:skills/<skill>` 因 GitHub API 速率限制失败时，使用 CDN 镜像直接下载 SKILL.md。

## 工作原理

GitHub API 限速（未认证 60次/小时，认证后 5000次/小时）导致 `hermes skills install` 频繁返回 HTTP 404/429。
CDN 镜像（`cdn.jsdelivr.net/gh/`）不经过 GitHub API，直接提供原始文件下载。

## 使用方法

### 1. 创建技能目录并下载 SKILL.md

```bash
# 基本格式
mkdir -p ~/.hermes/skills/<skill-name>
curl -sL "https://cdn.jsdelivr.net/gh/{user}/{repo}@{branch}/skills/{skill-name}/SKILL.md" \
  -o ~/.hermes/skills/<skill-name>/SKILL.md
```

**示例**：
```bash
# browser-use
mkdir -p ~/.hermes/skills/browser-use
curl -sL "https://cdn.jsdelivr.net/gh/quentintou/openclaw-skill-browser-use@main/skills/browser-use/SKILL.md" \
  -o ~/.hermes/skills/browser-use/SKILL.md

# agent-browser
mkdir -p ~/.hermes/skills/agent-browser
curl -sL "https://cdn.jsdelivr.net/gh/clawdbrunner/skill-agent-browser@main/SKILL.md" \
  -o ~/.hermes/skills/agent-browser/SKILL.md

# youtube-watcher
mkdir -p ~/.hermes/skills/youtube-watcher
curl -sL "https://cdn.jsdelivr.net/gh/hanzoskill/youtube-watcher@main/SKILL.md" \
  -o ~/.hermes/skills/youtube-watcher/SKILL.md

# desktop-control
mkdir -p ~/.hermes/skills/desktop-control
curl -sL "https://cdn.jsdelivr.net/gh/jagjerez-org/openclaw-skill-desktop-control@main/SKILL.md" \
  -o ~/.hermes/skills/desktop-control/SKILL.md

# slack (子目录)
mkdir -p ~/.hermes/skills/slack
curl -sL "https://cdn.jsdelivr.net/gh/steipete/clawdis@main/extensions/slack/SKILL.md" \
  -o ~/.hermes/skills/slack/SKILL.md
```

### 2. 启用技能

```bash
# 方法 A：opt-in（需要确认）
hermes skills opt-in browser-use agent-browser youtube-watcher desktop-control slack

# 方法 B：直接编辑 config.yaml（跳过交互）
python3 -c "
import yaml
config_path = '/Users/zhangqing/.hermes/config.yaml'
with open(config_path) as f:
    c = yaml.safe_load(f)
c['skills'] = c.get('skills', {})
for s in ['browser-use', 'agent-browser', 'youtube-watcher', 'desktop-control', 'slack']:
    disabled = c['skills'].get('disabled', [])
    if s in disabled:
        disabled.remove(s)
with open(config_path, 'w') as f:
    yaml.dump(c, f, default_flow_style=False)
print('Done')
"
```

### 3. 验证安装

```bash
# 检查 SKILL.md 内容
ls -la ~/.hermes/skills/<skill-name>/SKILL.md

# 验证 YAML 解析
python3 -c "import yaml; yaml.safe_load(open('/Users/zhangqing/.hermes/skills/<skill-name>/SKILL.md')); print('OK')"

# 确认技能可用
hermes skills list | grep <skill-name>
```

## 批量安装脚本

```bash
#!/bin/bash
# 批量 CDN 安装多个技能
skills=(
  "browser-use|quentintou/openclaw-skill-browser-use@main|skills/browser-use"
  "agent-browser|clawdbrunner/skill-agent-browser@main|"
  "youtube-watcher|hanzoskill/youtube-watcher@main|"
  "desktop-control|jagjerez-org/openclaw-skill-desktop-control@main|"
  "slack|steipete/clawdis@main|extensions/slack"
)

for entry in "${skills[@]}"; do
  IFS='|' read -r name repo branch_path <<< "$entry"
  path="${branch_path#skills/}"
  path="${path#extensions/}"
  
  mkdir -p ~/.hermes/skills/$name
  url="https://cdn.jsdelivr.net/gh/${repo}/${path}/SKILL.md"
  
  if curl -sL "$url" -o ~/.hermes/skills/$name/SKILL.md 2>/dev/null; then
    echo "✅ $name installed"
  else
    echo "❌ $name failed"
  fi
done
```

## 常见仓库路径模式

| 仓库 | 路径模式 | 示例 |
|------|---------|------|
| 单层 skills/ | `skills/<skill-name>/SKILL.md` | `steipete/clawdis/skills/weather/SKILL.md` |
| extensions/ | `extensions/<name>/SKILL.md` | `steipete/clawdis/extensions/slack/SKILL.md` |
| 根目录 | `SKILL.md` | `clawdbrunner/skill-agent-browser/SKILL.md` |

## 失败排查

```bash
# 1. 检查 URL 是否可访问
curl -sI "https://cdn.jsdelivr.net/gh/{user}/{repo}@{branch}/{path}/SKILL.md" | head -5

# 2. 检查原始文件是否存在
curl -sL "https://raw.githubusercontent.com/{user}/{repo}/{branch}/{path}/SKILL.md" | head -3

# 3. 检查技能目录是否正确
ls -la ~/.hermes/skills/<name>/
cat ~/.hermes/skills/<name>/SKILL.md | head -20
```

## 注意事项

- **GitHub Token 不是必须的**：CDN 镜像不需要认证
- **路径可能不同**：不同仓库的 SKILL.md 位置不同，需先确认路径
- **验证步骤必要**：下载后必须验证 YAML 解析和内容完整性
- **Hermit 兼容性**：此方法适用于 Hermes Agent v0.21.0+
