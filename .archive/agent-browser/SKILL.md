---
name: agent-browser
description: Browser automation CLI for AI agents using Vercel's agent-browser. The best tool for AI-driven browser automation — uses deterministic refs from accessibility trees instead of fragile selectors. Optimized for LLMs with fast Rust CLI, JSON output, and purpose-built AI workflows. Use when you need reliable, scriptable browser automation that just works. Do NOT use for: Camofox profile/proxy/anti-detection setup (use camofox-browser), simple content retrieval (use web_extract/web_search, faster), or pages that already work with the built-in browser_* tools.
---

# agent-browser Skill

Browser automation that actually works for AI agents. Built by Vercel Labs specifically for LLM-driven workflows.

## Why This Works Better Than Alternatives

### 1. Deterministic Refs (The Game-Changer)

**Problem with traditional tools:**
- CSS selectors break when websites change
- XPath is brittle and unreadable  
- Coordinate-based clicking fails on responsive layouts
- Vision-based approaches are slow and expensive

**The agent-browser solution:**
```bash
# 1. Get snapshot with stable refs
agent-browser snapshot -i --json
# Output: - button "Submit" [ref=e2]

# 2. Use that ref forever — it points to the EXACT element
agent-browser click @e2
```

- **Refs are deterministic** — `@e2` always points to the same element from your snapshot
- **No DOM re-query** — direct reference is faster and more reliable
- **AI-optimized** — LLMs parse the accessibility tree naturally, not CSS soup

### 2. Accessibility Trees > Screenshots/HTML

Traditional tools give you raw HTML (noisy) or screenshots (require vision models).

agent-browser gives you the **accessibility tree** — a clean, semantic representation of what a human (or screen reader) would perceive:

```
- heading "Billing" [level=1]
- link "Make a payment" [ref=e10]
- button "Submit" [ref=e2]
- textbox "Email" [ref=e3]
```

- Semantic roles (button, link, textbox, heading)
- Human-readable labels
- Hierarchical structure
- Perfect for LLM comprehension

### 3. Built for AI Agents

| Feature | Traditional Tools | agent-browser |
|---------|------------------|---------------|
| Element targeting | Fragile selectors | Deterministic refs |
| Page understanding | Raw HTML | Accessibility tree |
| Output format | Text logs | Structured JSON |
| Speed | Slow (full browser per command) | Fast (daemon persists) |
| AI integration | Afterthought | Purpose-built |

### 4. Fast Architecture

- **Rust CLI** — Native binary, instant command parsing
- **Node.js Daemon** — Browser stays warm between commands
- **First command:** ~2s (daemon startup)
- **Subsequent commands:** ~100ms

## Prerequisites

```bash
npm install -g agent-browser
agent-browser install  # Download Chromium (~30s)
```

## Core AI Workflow

The workflow designed for LLM agents:

```bash
# Step 1: Navigate
agent-browser open https://example.com

# Step 2: Get structured snapshot (the AI "sees" the page)
agent-browser snapshot -i --json

# Step 3: AI picks refs from JSON, execute actions
agent-browser click @e2
agent-browser fill @e3 "test@example.com"

# Step 4: Re-snapshot after changes (state verification)
agent-browser snapshot -i --json

# Step 5: Done
agent-browser close
```

## Commands

### Navigation
```bash
agent-browser open example.com
agent-browser open example.com --json            # JSON response
agent-browser open example.com --headed          # Visible browser
```

### Snapshot (The Killer Feature)
```bash
agent-browser snapshot                           # Full accessibility tree
agent-browser snapshot -i                        # Interactive only (faster)
agent-browser snapshot -i --json                 # JSON for AI parsing
agent-browser snapshot -i -c -d 5 --json         # Compact, depth-limited
```

### Interaction (Using Deterministic Refs)
```bash
agent-browser click @e2                          # Click element @e2
agent-browser fill @e3 "text"                    # Fill and clear
agent-browser type @e3 "text"                    # Type without clearing
agent-browser press Enter                        # Press key
agent-browser hover @e4                          # Hover
```

### State Verification
```bash
agent-browser get text @e1                       # Get element text
agent-browser get url                            # Current URL
agent-browser is visible @e2                     # Check visibility
```

### Session Management
```bash
agent-browser --session login open site.com      # Isolated session
agent-browser --profile ~/.myprofile open site   # Persistent cookies
agent-browser close                              # Clean up
```

## Selector Strategies (Ranked by Reliability)

### 1. Refs (Best - Use These)
```bash
# From snapshot output — deterministic and stable
agent-browser click @e2
agent-browser fill @e3 "text"
```

### 2. Semantic Locators (Good)
```bash
agent-browser find role button click --name "Submit"
agent-browser find label "Email" fill "test@test.com"
```

### 3. CSS Selectors (Okay for static sites)
```bash
agent-browser click "#submit"
agent-browser click ".btn-primary"
```

### 4. Text/XPath (Last resort)
```bash
agent-browser click "text=Submit"
agent-browser click "xpath=//button[1]"
```

## Snapshot Options

Control what the AI "sees":

| Flag | Purpose |
|------|---------|
| `-i` | Interactive elements only (buttons, links, inputs) — **recommended** |
| `-C` | Include cursor-interactive elements (onclick, cursor:pointer) |
| `-c` | Compact (remove empty structural elements) |
| `-d <n>` | Limit tree depth |
| `-s <sel>` | Scope to CSS selector (e.g., `#main`) |
| `--json` | Machine-readable JSON output — **essential for AI** |

**Recommended AI command:**
```bash
agent-browser snapshot -i -c --json
```

## Options

| Flag | Description |
|------|-------------|
| `--json` | JSON output with success/data/error structure |
| `--headed` | Show browser window (for debugging) |
| `--session <name>` | Isolated browser session |
| `--profile <path>` | Persistent profile for cookies/logins |
| `--cdp <port>` | Connect to existing Chrome via DevTools Protocol |
| `--headers <json>` | Set auth headers per origin |

## Example: Complete Login Flow

```bash
# Start
agent-browser open https://portal.aeronetpr.com

# Get page structure
SNAPSHOT=$(agent-browser snapshot -i --json)
# AI parses JSON: sees textbox @e1 (Username), textbox @e2 (Password), button @e3 (Login)

# Execute login
agent-browser fill @e1 "username"
agent-browser fill @e2 "password"
agent-browser click @e3

# Verify success (wait for navigation, re-snapshot)
sleep 2
agent-browser snapshot -i --json

# Done
agent-browser close
```

## Tips for AI Agents

1. **Always use `--json`** — Structured output is easier to parse than text
2. **Use `-i` flag** — Interactive-only snapshots are smaller, faster, cleaner
3. **Re-snapshot after actions** — Verify state changed as expected
4. **Trust refs over selectors** — `@e2` from snapshot > `#id` that might change
5. **Use semantic locators when refs expire** — `find role button click` is robust
6. **Session persistence** — One `open`, many commands, one `close`

## Comparison to Other Tools

| Tool | Best For | Why agent-browser Wins |
|------|----------|------------------------|
| **Puppeteer/Playwright** | Dev testing | Built for humans; brittle selectors |
| **Selenium** | Legacy testing | Slow, heavy, selector-based |
| **browser-use** | Python agents | agent-browser has better refs system |
| **Screenshot + Vision** | Visual tasks | agent-browser is 10x faster, 100x cheaper |
| **OpenClaw browser tool** | Simple tasks | agent-browser handles complex flows better |

## When to Use This Skill

**Use agent-browser when:**
- Automating multi-step web workflows
- Filling complex forms
- Need reliable, repeatable automation
- Working with dynamic/modern web apps
- Cost matters (no vision API calls)

**Use OpenClaw's built-in browser tool when:**
- Simple single-page checks
- Quick screenshot needed
- Already authenticated session in Chrome


## 🔴 检查点设计

| 阶段 | 检查点 | STOP 条件 |
|------|--------|----------|
| 导航后 | snapshot -i --json 获取 refs | 返回空 JSON → 重试或报错 |
| 交互前 | 确认 @ref 存在 | ref 无效 → 重新 snapshot |
| 状态验证 | 操作后再次 snapshot | 页面未变化 → 等待或报错 |
| 会话结束 | agent-browser close | 进程残留 → taskkill node |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| Element not found | @ref 无效 | 重新执行 snapshot -i --json 获取新 refs |
| Page not loaded | wait 超时 | 添加 wait --load networkidle |
| CAPTCHA 拦截 | 搜索引擎返回验证页 | 改用 DuckDuckGo 或 web_search 工具 |
| Auth expired | 401/重定向登录 | 重新登录 + state save |
| 后台进程残留 | node 进程挂起 | taskkill 清理 CDP 进程 |
| DOM 变化导致 ref 失效 | 页面动态更新 | 每次导航后重新 snapshot |
| 选择器匹配多个元素 | find 返回多结果 | 用更具体的 role/name 定位 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 直接用 CSS 选择器（易碎） | 优先用 @refs，其次 semantic locators |
| 忽略 snapshot 直接点击 | 先 snapshot 确认元素存在 |
| 不等待页面加载就操作 | 导航后必须 wait --load networkidle |
| 不关闭浏览器导致资源泄漏 | 用完必须 agent-browser close |
| 用 viewport 坐标点击 | 用 @refs 或 semantic locators |

## 验证清单

- [ ] 前端有 `---` frontmatter 头尾
- [ ] 含 🔴 检查点表格
- [ ] 含 🔴 失败模式表格
- [ ] 含 🚫 黑名单
- [ ] 含验证清单
- [ ] 含版本历史
- [ ] 无软化措辞（模糊祈使句一律改硬指令，不留"看情况"式表述）
- [ ] 有具体命令示例

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-09-02 | 新增检查点/失败模式/黑名单/验证清单/版本历史（darwin-skill 修复） |
| v1.0 | 未知 | 初始版本 |

## Resources

- **Vercel Labs repo:** https://github.com/vercel-labs/agent-browser
- **This skill repo:** https://github.com/clawdbrunner/skill-agent-browser
