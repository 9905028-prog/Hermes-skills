# Web 后端配置指南

## 问题：web_search/web_extract 不可用

`web_search` 和 `web_extract` 工具有 `check_fn: check_web_api_key()` 门控，至少需要一个可用的 web 后端才会加载。

## 诊断

```bash
python -c "
from tools.web_tools import check_web_api_key, _is_backend_available, _LEGACY_WEB_BACKENDS
print('check_web_api_key():', check_web_api_key())
for b in sorted(_LEGACY_WEB_BACKENDS):
    print(f'  {b}: {_is_backend_available(b)}')
"
```

## 方案对比

| 后端 | 所需条件 | 费用 | 质量 |
|------|---------|------|------|
| **ddgs** (DuckDuckGo) | `pip install ddgs` + `web.backend: ddgs` | 免费 | 中等 |
| **tavily** | TAVILY_API_KEY 环境变量 | 免费 1000次/月 | 高 |
| **firecrawl** | FIRECRAWL_API_KEY | 免费 500次/月 | 高 |
| **brave-free** | BRAVE_SEARCH_API_KEY | 免费 2000次/月 | 高 |

## 推荐方案：ddgs（免费，无需 API key）

```bash
# 1. 安装依赖
pip install ddgs -i https://pypi.tuna.tsinghua.edu.cn/simple

# 2. 修改 config.yaml
# web.backend 设为 ddgs
# 注意：web.backend 是搜索后端，web.extract_backend 需要其他后端
# ddgs 仅支持搜索，不支持提取正文

# 3. 重启 Gateway 生效
```

## 注意

- `ddgs` 仅支持搜索（`web_search`），不支持提取正文（`web_extract`）
- 如需提取正文，需配置 `web.extract_backend` 为 firecrawl/tavily/exa/parallel
- 或者使用 `extract_content.py` 脚本（见 `scripts/` 目录）
- 配置变更后需重启 Gateway 才能生效