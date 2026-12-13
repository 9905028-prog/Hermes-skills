# Stale Project Removal — 清理项目迁移后的冗余数据

## 触发条件

用户要求删除某个已迁移/不再使用的项目，但项目配置信息仍残留在 Hermes 记忆系统中。

## 标准清理流程

### Step 1: 确认项目不在当前环境运行

```bash
# 检查端口占用
lsof -i :<port> 2>/dev/null || echo "(none)"

# 检查进程
ps aux | grep -iE '<project-keyword>' | grep -v grep

# 检查配置文件
ls ~/.<project-dir>/ 2>/dev/null || echo "Config not found"
which <binary> 2>/dev/null || echo "Binary not found"
```

如果所有检查均为空，则项目确实不在当前环境。

### Step 2: 扫描所有数据源

```bash
# 1. Fact store 搜索
fact_store search <project-name>

# 2. Memory 文件搜索
grep -l '<keyword>' ~/.hermes/memories/*.md

# 3. Knowledge graph 搜索
cat ~/.hermes/knowledge-graph/graph.json | grep '<keyword>'

# 4. Cron jobs 检查
cat ~/.hermes/cron/jobs.json | grep '<keyword>'
```

### Step 3: 逐层清理

#### 3a. Fact Store
```python
# 先 search 找到 fact_id，再 remove
from fact_store import remove_fact
remove_fact(fact_id='<id>')
```

#### 3b. Knowledge Graph
```python
import json
path = os.path.expanduser('~/.hermes/knowledge-graph/graph.json')
with open(path) as f:
    data = json.load(f)

# 删除相关实体
entities_to_remove = {'project:<name>', 'service:<name>', 'config:<name>'}
rels_to_remove = [r for r in data['relationships']
                  if r['source'] in entities_to_remove or r['target'] in entities_to_remove]

for eid in entities_to_remove:
    data['entities'].pop(eid, None)
for rel in rels_to_remove:
    data['relationships'].remove(rel)

data['meta']['entity_count'] = len(data['entities'])
data['meta']['relationship_count'] = len(data['relationships'])

with open(path, 'w') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
```

#### 3c. Memory Files (USER.md / MEMORY.md)
直接编辑 Markdown 文件，删除相关条目。注意：
- 保持 § 分隔符一致性
- 删除后调整相邻条目间距

#### 3d. Cron Jobs
如果 cron job 引用了该项目（如脚本路径、工作目录），需禁用或删除：
```bash
hermes cron list | grep '<keyword>'
hermes cron disable <job-id>  # 或手动编辑 jobs.json
```

### Step 4: 验证清理结果

```python
import os
files_to_check = [
    '~/.hermes/memories/USER.md',
    '~/.hermes/memories/MEMORY.md',
    '~/.hermes/knowledge-graph/graph.json',
]
terms = ['萌贝熊', 'sales-dashboard', 'cpolar', '<project-keywords>']
for f in files_to_check:
    with open(os.path.expanduser(f), encoding='utf-8') as fp:
        content = fp.read()
    found = [t for t in terms if t in content]
    print(f"{'✓' if not found else '✗'} {f}: {found or 'clean'}")
```

## 注意事项

1. **日志文件保留**：agent.log、errors.log.1 等历史日志保留，不删除，这是审计记录
2. **Oracle 服务器不受影响**：清理仅限于本地 Hermes 数据层
3. **fact_store 删除是永久性的**：删除后不可恢复，确认后再操作
4. **knowledge-graph 实体有引用关系时需连带删除关联关系**：否则会留下悬空引用
