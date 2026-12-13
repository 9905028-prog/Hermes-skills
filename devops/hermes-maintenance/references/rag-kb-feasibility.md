# RAG 知识库可行性评估 — Hermes Agent

> 评估日期：2026-08-02 · Hermes v0.19.1 · Python 3.11 · Windows 10
> 适用问题：「是否在 Hermes 引入面向文档的语义检索（RAG）层」
> 方法类别：能力扩展可行性评估（可复用于"是否新增某项 Hermes 能力"类决策）

---

## 一、Hermes 现有三层记忆系统（评估前必读）

引入任何新能力前，先盘点"已有什么"，避免重复造轮子。

| 层 | 机制 | 存储位置 | 检索方式 | 覆盖 |
|----|------|---------|---------|------|
| 事实存储 | fact_store / memory_store | `~/.hermes/memory_store.db` | 精确/键控 | 确定事实（IP、配置、账户） |
| 持久记忆 | MEMORY.md | `~/.hermes/memories/MEMORY.md` | 全量文本匹配 + LLM 阅读 | 用户偏好、资产清单、经验教训 |
| 会话检索 | session_search (FTS5) | `sessions/` SQLite | 全文检索 | 历史对话结论 |

**覆盖缺口**：这三层没有"面向静态长文档的语义检索"——这正是 RAG 的补全对象。

---

## 二、文档资产盘点方法

评估 RAG 必要性时，先扫 workspace 判断"有多少长文档值得索引"：

```python
import os
for root, dirs, files in os.walk(ws):
    dirs[:] = [d for d in dirs if d not in ('venv','.git','__pycache__','node_modules')]
    for f in files:
        if any(f.lower().endswith(e) for e in ('.md','.txt')):
            fp = os.path.join(root,f)
            print(fp, os.path.getsize(fp))
```

**文档类型分诊（是否适合 RAG）**：
- `.md`/`.txt` 长篇分析报告（>2KB）→ ✅ 适合语义检索
- `.json`/`.csv` 结构化数据 → ❌ 直接查询更准，不用向量化
- `.py` 脚本/代码 → ❌ grep/read_file 比 RAG 更精确
- 单次对话纪要 → ❌ session_search 已覆盖

---

## 三、方案对比矩阵

| 维度 | BM25 (rank_bm25) | ChromaDB + 中文 embedding | 纯外部 API |
|------|------|------|------|
| 外部服务依赖 | 无 | 无（本地模型） | 有 |
| Windows 兼容 | 最佳 | 良好（注意 .pyd 锁定） | 良好 |
| 中文语义 | ❌ 仅关键词 | ✅ 需加载 ~400MB 中文模型 | ✅ |
| 安装复杂度 | 低 | 中-高（模型下载慢） | 低（需 key） |
| 查询延迟 | 低 | 中（embedding 加载） | 中 |
| 存储占用 | 小 | 大（向量矩阵） | 无本地存储 |
| 满足"轻量+不依赖外部" | ✅ | ✅ | ❌ |

---

## 四、推荐策略：BM25 起步 → ChromaDB 进阶

**阶段一（立即可做，1-2 小时）**：
```bash
pip install rank_bm25
# 创建 rag_index.py：扫描 .md/.txt → 800-1000 字符分块 → 保存元数据（来源文件路径）
# 用 terminal 工具调用：python rag_index.py --mode search --query "xxx"
```
- 分块时**必须保留文件来源 metadata**，供 agent 后续用 read_file 精读
- 排除 .py / .json / venv / node_modules

**阶段二（需用户确认，5-6 小时）**：
```bash
pip install chromadb sentence-transformers
# 中文 embedding：shibing624/text2vec-base-chinese（~400MB，走国内镜像）
# 分块 500-800 token, overlap 50 → 持久化到 ~/.hermes/rag/chroma/
```

---

## 五、与现有三层记忆的集成原则

```
用户提问
  ├── fact_store / MEMORY.md → 查"确定事实"
  ├── session_search        → 查"过去怎么讨论的"
  └── RAG 文档检索          → 查"某份文档里说了什么"  ← 新层
```

**三条铁律**：
1. **互补不替代**：RAG 补"文档检索"缺口，不动 fact_store / MEMORY.md
2. **封装为 terminal 可调脚本**：`rag_index.py`，agent 通过 `terminal` 工具调用，不改 Hermes 源码
3. **检索结果必须精读确认**：RAG 返回片段 + 来源路径 → agent 用 `read_file` 精读原文，**不直接照搬检索结果**（防幻觉）

---

## 六、Windows 特有陷阱

- **`.pyd` 文件锁定**：安装/更新 chromadb / sentence-transformers 时，若 Hermes 进程未完全关闭，`.pyd` 文件被锁。先 `taskkill //F //IM pythonw.exe` + `python.exe`，或 `rm -rf venv/Lib/site-packages/<pkg>*` 后重试
- **中文 embedding 模型下载**：HuggingFace 需走国内镜像/代理，或改用 ModelScope
- **MSYS bash taskkill 语法**：用单斜杠 `/F /PID`，不要用双斜杠 `//`

---

## 七、评估决策结论模板（可复用）

| 判断 | 结论 |
|------|------|
| 是否必要？ | 有增量价值但不必需；先盘点现有层 |
| 推荐方案 | BM25 起步 → ChromaDB 进阶，非一步到位 |
| 立即行动 | 1-2 小时搭 BM25 验证效果 |
| 升级条件 | BM25 关键词覆盖不足 + 语义检索需求明确 |

---

## 参考来源

- 完整评估报告：`C:/Users/Administrator/workspace/RAG可行性评估报告.md`（会话产物）
- 相关记忆：`~/.hermes/memories/MEMORY.md`（已有三层记忆的实际条目）
