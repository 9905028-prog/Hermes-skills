# P0 技能批量修复工作流

> 2026-09-02 实战验证。7 个 P0 技能全部修复，活跃库 P0 从 7→0。

## 扫描命令（macOS / Linux）

```bash
python3 ~/.hermes/skills/research/darwin-skill/scripts/skill_full_scan.py ~/.hermes/skills
```

> ⚠️ **路径陷阱**：脚本默认 Windows 路径 `~/AppData/Local/hermes/skills`，macOS 必须显式传入 `~/.hermes/skills`。

## 分类逻辑

| 优先级 | 标准 | 处理 |
|--------|------|------|
| P0 | 缺少 frontmatter 或 ≥4 个核心元素缺失 | 立即修复 |
| P1 | 缺少 1-3 个核心元素 或 含软化措辞 | 补充 |
| OK | 所有元素齐全 | 无需处理 |
| `.archive/` | 归档目录 | **跳过**，不修复 |

核心元素：检查点(🔴)、失败模式、黑名单(🚫)、验证清单、版本历史

## 批量修复步骤

### Step 1: 提取活跃 P0 列表

```bash
python3 ~/.hermes/skills/research/darwin-skill/scripts/skill_full_scan.py ~/.hermes/skills 2>/dev/null | \
python3 -c "
import json, sys
data = json.load(sys.stdin)
for s in data['skills']:
    if s['priority'] == 'P0' and not s['skill'].startswith('.archive'):
        print(s['skill'], s['issues'])
"
```

### Step 2: 读取每个 P0 的 SKILL.md

用 `read_file` 读全文，找到合适的插入点：
- 短文件（<50行）：在末尾追加
- 中文件（50-200行）：在末尾章节前追加
- 长文件（>200行）：在主要参考资料章节前追加

### Step 3: 用 Python 写入补丁

用 `execute_code` 执行 Python，避免 patch 工具对路径解析问题。

**关键插入点选择：**
- `agent-browser`: 在 `## Resources` 前插入
- `browser-use`: 在 `## Troubleshooting` 前插入
- `desktop-control`: 在 `## Troubleshooting` 前插入
- `humanizer`: 在 `## How to return the result` 前插入
- `slack`: 整个文件替换（原文件极短，20行）
- `youtube-watcher`: 在 `## Notes` 前插入

### Step 4: 验证

```bash
python3 ~/.hermes/skills/research/darwin-skill/scripts/skill_full_scan.py ~/.hermes/skills 2>/dev/null | \
python3 -c "
import json, sys
data = json.load(sys.stdin)
active_p0 = [s for s in data['skills'] if s['priority']=='P0' and not s['skill'].startswith('.archive')]
print(f'活跃 P0: {len(active_p0)}')
for s in active_p0: print(f'  🔴 {s[\"skill\"]}')
print(f'总 OK: {data[\"summary\"][\"ok\"]}')
"
```

## soft_words 误报处理

扫描脚本用 `建议|可以考虑|灵活把握` 检测软化措辞，但以下情况是**误报**：

| 场景 | 判断 |
|------|------|
| 技术表格中标注 `recommended` | ✅ 不是软化措辞，是推荐等级 |
| 验证清单模板中的引用文字 | ✅ 模板本身，不算 |
| 失败模式表格中的"建议拆分任务" | ⚠️ 可改为更具体表述 |
| 中文"建议"/"可以考虑"在正文中 | 🔴 需要替换 |

## 已修复的 P0 技能模式（2026-09-02）

| 技能 | 插入点 | 新增行数 |
|------|--------|---------|
| agent-browser | `## Resources` 前 | ~50 |
| browser-use | `## Troubleshooting` 前 | ~55 |
| desktop-control | `## Troubleshooting` 前 | ~45 |
| humanizer | `## How to return the result` 前 | ~45 |
| humanizer-blader | 同 humanizer | ~45 |
| slack | 全文替换 | ~60 |
| youtube-watcher | `## Notes` 前 | ~35 |

## 经验教训

1. **先读后写**：每个技能内容不同，插入点需根据结构确定，不能统一在末尾
2. **归档目录跳过**：`.archive/` 中的 P0 是历史版本，修了也没意义
3. **软措辞谨慎**：technical 表格中的 "recommended" 是有效信息，不算软化措辞
4. **路径显式传参**：macOS/Linux 必须传 `~/.hermes/skills`，不能依赖默认值
