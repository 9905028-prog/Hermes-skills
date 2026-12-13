# Tool check_fn Tracing Guide

## Problem
Agent reports `web_search`/`web_extract` not available despite `enabled_toolsets: ["web", "terminal"]`.

## Root Cause
`web_search` and `web_extract` are gated by `check_fn: check_web_api_key()` in `tools/web_tools.py`. This function checks:
1. `web.backend` in config.yaml (non-empty)
2. Any legacy backend available (Tavily, Firecrawl, Brave, DuckDuckGo, Exa, SearXNG, XAI)
3. Any plugin-registered provider

All return False → tools are silently filtered out at load time. No error, no warning.

## Quick Diagnosis
```bash
python -c "
from tools.web_tools import check_web_api_key, _is_backend_available, _LEGACY_WEB_BACKENDS
print('Available:', check_web_api_key())
for b in sorted(_LEGACY_WEB_BACKENDS):
    print(f'  {b}: {_is_backend_available(b)}')
"
```

## Fix
### Free (no API key)
```yaml
# config.yaml
web:
  backend: ddgs  # DuckDuckGo
```
Restart Gateway.

### Better (API key required)
```bash
# ~/.hermes/.env
TAVILY_API_KEY=your-key
# or
FIRECRAWL_API_KEY=your-key
```

## Technical Details
- `web` toolset resolves to `["web_search", "web_extract"]` via `toolsets.py`
- `get_tool_definitions(enabled_toolsets=["web", "terminal"])` loads the toolset
- But `check_fn` runs at tool registration time — if it returns False, the tool is excluded from the final list
- This is NOT a toolset loading bug, NOT a cron scheduler bug — it's a credential/configuration issue

## Other check_fn-gated tools
| Tool | check_fn | Fix |
|------|----------|-----|
| web_search | check_web_api_key | Configure web backend |
| web_extract | check_web_api_key | Configure web backend |
| bfl_* | check_bfl_requirements | BFL API key (optional) |
| discord_* | check_discord_tool_requirements | Discord token (platform-specific) |
| image_gen_* | check_image_generation_requirements | Image gen API (optional) |
| x_search | check_x_search_requirements | X API key (optional) |