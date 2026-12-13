---
name: browser-automation
description: "Browser automation via six engines (Browserbase, Camofox, Local Chrome, etc.) with accessibility tree navigation, CDP passthrough, vision analysis, and anti-bot bypass. Use for web scraping, form filling, data extraction, SPA rendering, and dynamic page interaction. Triggers: 'browser', 'web scraping', 'form fill', 'automation', 'anti-bot', 'cloudflare bypass'."
version: 1.1.0
author: "Hermes Agent (built from Hermes 实测：六大浏览器引擎 2026-06-04, optimized 2026-06-06)"
license: MIT
category: software-development
tags: [browser, automation, web-scraping, accessibility-tree, cdp, anti-detection]
related_skills: [hermes-agent, effective-communication]
---

# Browser Automation

> **v1.1.0 — 2026-06-06** 基于《Hermes 实测：六大浏览器引擎》构建，新增 vision 工具故障排查

---

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 导航前 | 确认 URL 类型（公网/内网），决定路由策略 |
| **CP-2** | 交互前 | 先拍 snapshot 确认目标元素存在 |
| **CP-3** | 交互后 | 用 console 或 snapshot 验证页面状态变化 |
| **CP-4** | 数据提取前 | 确认页面已完全加载（等待动态内容） |
| **CP-5** | 遇到反爬 | 考虑切换引擎或启用 stealth |
| **STOP** | 页面异常 | 截图确认 + 读控制台错误，不要硬操作 |

---

## 一、六大引擎总览

Hermes 支持 6 个浏览器后端，云端 3 个 + 本地 3 个，按场景智能路由。

### 云端引擎

| 引擎 | 适用场景 | 特点 |
|------|---------|------|
| **Browserbase** | 公网页面、被 Cloudflare 拦截的页面 | 自带隐身模式 + 会话录制，绕过主流反bot方案 |
| **Browser Use** | 通用云端自动化 | API 简单，通用型 |
| **Firecrawl** | 纯数据抓取（不需交互） | 速度快，只需 URL 返回数据 |

### 本地引擎

| 引擎 | 适用场景 | 特点 |
|------|---------|------|
| **Camofox** | 需持久登录的公网页面 | 基于 Firefox 反检测引擎，可保存 cookies 和 login state |
| **Local Chrome (CDP)** | 内网系统、localhost 调试 | 直连本机 Chrome，DevTools Protocol 直接控制 |
| **Local agent-browser** | 轻量级场景 | 不需本机安装 Chrome |

### 选型决策树

```
目标URL是什么？
├── 公网页面
│   ├── 被 Cloudflare / 反爬拦截 → Browserbase 或 Camofox
│   ├── 需要登录态 → Camofox（持久会话）
│   └── 只要数据不交互 → Firecrawl
└── 内网/localhost
    └── Local Chrome (CDP)
```

### 混合路由模式

当配置了 `routing` 时，系统自动检测 URL：

```
browser:
  routing:
    local_patterns: ["localhost", "192.168.*", "*.internal"]
    default: browserbase
    local_fallback: local-chrome
```

- `localhost`、`192.168.*`、`*.internal` → 本地引擎
- 其他 → 云端引擎

---

## 二、十大浏览器工具速查

| 工具 | 功能 | 什么时候用 |
|------|------|-----------|
| `navigate` | 导航到指定 URL | 所有浏览器操作的第一步 |
| `snapshot` | 获取无障碍树快照 | 查看页面可交互元素、找 ref ID |
| `click` | 点击指定 ref 元素 | 点按钮、链接、复选框 |
| `type` | 输入框填入文字 | 单字段输入 |
| `scroll` | 页面滚动 | 加载更多内容（无限滚动） |
| `press` | 按键操作 | Enter 提交、Tab 切换焦点、Escape 关弹窗 |
| `back` | 浏览器后退 | 返回上一页 |
| `get_images` | 提取页面图片列表 | 获取所有 img URL 和 alt |
| `vision` | 截图 + 视觉分析 | 复杂布局确认、验证码、定位困难元素 |
| `console` | 执行 JS / 读控制台日志 | **主力工具** — 数据提取、状态验证、CDP 操作 |

---

## 三、核心操作模式

### 模式 A：标准交互流（轻交互）

```
navigate(url)          → 打开页面
snapshot()             → 获取元素 ref ID
click(ref)             → 点击目标元素
snapshot() / console() → 验证页面状态变化
```

**适用于：** 简单点击导航、翻页、展开折叠内容

### 模式 B：Console 优先流（数据提取 / 高阶操作）

```
navigate(url)
console(clear=true)           → 清空日志
console(expression='...')     → 批量提取数据 / 设置状态 / 触发事件
console()                     → 读结果 + 检查错误
```

**适用于：** 数据采集、表单批量填写、设置 cookie/storage、DOM 查询

**数据提取示例：**
```javascript
// 提取表格数据为 JSON
JSON.stringify(
  Array.from(document.querySelectorAll('tr')).map(row =>
    Array.from(row.querySelectorAll('td, th')).map(cell => cell.textContent.trim())
  )
)
```

**表单批量填写示例：**
```javascript
document.getElementById('email').value = 'user@example.com';
document.getElementById('name').value = '张三';
document.querySelector('select[name="city"]').value = 'Beijing';
```

**设置登录态示例：**
```javascript
localStorage.setItem('auth_token', 'eyJ...');
document.cookie = 'session=abc123; path=/; domain=.example.com';
```

### 模式 C：交互 → 验证双步流（可靠性优先）

```
# 第1步：清空 + 记录状态
console(clear=true)
snapshot()

# 第2步：执行操作
type(ref, text)
click(ref)
press(key='Enter')

# 第3步：验证结果
console()                    # 检查控制台有无报错
snapshot()                   # 确认页面内容变化
console(expression='...')    # 精准断言某元素内容
```

**适用于：** 表单提交、登录、支付流程等关键操作

### 模式 D：Vision 辅助流（复杂/视觉依赖场景）

```
navigate(url)
snapshot()                              → 先看有哪些元素
vision(annotate=true, question='...')   → 确认目标元素位置
click(ref='@e...')
```

**适用于：** 验证码、图形按钮、复杂弹窗、布局定位困难

**何时用 vision：**
- 元素在 snapshot 中无明确 ref ID（非标准 HTML 元素）
- 需要确认视觉布局（弹窗位置、多列排序）
- 验证码或图形验证
- 页面渲染异常（空白页、样式错乱）
- ❌ 纯文本/表格数据提取 → 用 console 更高效
- ❌ 标准 button/link/input 交互 → snapshot 足够

---

## 四、弹窗与对话框处理

### 策略选择

| 弹窗类型 | 处理策略 |
|----------|---------|
| `alert()` | 自动关闭（dismiss）或 console 预先屏蔽 `window.alert=()=>{}` |
| `confirm()` | 根据上下文决定 accept/dismiss |
| `prompt()` | 需要知道预期输入内容 |
| 浏览器原生弹窗 | 在交互前用 console 屏蔽 |
| 自定义弹窗（Modal） | 用 snapshot 找关闭按钮 ref ID 后 click |

### 屏蔽弹窗（推荐在交互前执行）

```javascript
window.alert = () => {};
window.confirm = () => true;
window.prompt = () => 'default value';
```

### 动态处理

如果弹窗内容不确定，在操作遇到弹窗后：
1. `snapshot()` 或 `vision()` 确认弹窗内容
2. 根据内容决策（点确认、点取消、输入文字）

---

## 五、CDP 级操作（Console 高阶用法）

通过 `console(expression)` 可以实现 Chrome DevTools Protocol 级别的控制：

### 网络请求拦截
```javascript
const origFetch = window.fetch;
window.fetch = function(...args) {
  console.log('FETCH:', args[0]);
  return origFetch.apply(this, args);
};
```

### DOM 修改
```javascript
document.querySelectorAll('.price').forEach(el => {
  el.style.border = '2px solid red';
});
```

### Cookie 操作
```javascript
// 读取所有 cookie
document.cookie
// 设置 cookie
document.cookie = 'key=value; path=/; max-age=86400'
```

### 性能/错误监控
```javascript
window.__errors = [];
window.onerror = (msg, url, line) => {
  window.__errors.push({msg, url, line});
};
// 之后读取: JSON.stringify(window.__errors)
```

---

## 六、数据提取指南

### 场景 vs 方法

| 场景 | 推荐方法 |
|------|---------|
| 静态文本内容 | `snapshot(full=true)` |
| 表格数据 | `console(expression='JSON.stringify(...)')` |
| 列表/卡片数据 | `console(expression='...')` 批量提取 |
| 图片链接 | `get_images()` |
| 页面截图 | `vision()` |
| 动态加载内容 | 先 `scroll()` 触发加载，再提取 |
| 隐藏元素数据 | `console(expression='...')` 直接读 DOM |

### 通用提取模式

```javascript
// 提取所有链接 (title + URL)
JSON.stringify(Array.from(document.querySelectorAll('a[href]')).map(a => ({
  text: a.textContent.trim(),
  href: a.href
})));

// 提取结构化卡片
JSON.stringify(Array.from(document.querySelectorAll('.card, .item, .product')).map(card => ({
  title: card.querySelector('.title, h2, h3')?.textContent?.trim(),
  price: card.querySelector('.price, .amount')?.textContent?.trim(),
  link: card.querySelector('a')?.href
})));
```

---

## 七、常见场景工作流

### 场景 1：表单自动填写 + 提交

```
1. navigate(url)
2. console(clear=true)
3. console(expression='document.getElementById("email").value="..."')
4. console(expression='document.getElementById("password").value="..."')
5. press(key='Enter') 或 click(ref='@submit')
6. console()          → 检查错误
7. snapshot()         → 确认跳转/成功提示
```

### 场景 2：动态数据采集（无限滚动）

```
1. navigate(url)
2. for 每页:
     scroll(direction='down')
     wait(short delay)
     console(expression='extract page data')
3. combine results
```

### 场景 3：需要登录的页面

```
1. navigate(login_url)
2. console(expression='fill credentials')
3. click/Enter 提交
4. console(clear=true)
5. navigate(target_url)      → session cookie persists
6. console(expression='extract data')
```

### 场景 4：反爬绕过

```
1. 确保使用 Browserbase 或 Camofox 引擎
2. navigate(url)
3. 如遇验证码 → vision() 识别
4. 如遇跳转 → snapshot() 确认当前页面状态
5. console() 检查有无被拦截的迹象
```

---

## 八、🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **页面未完全加载** | snapshot 为空或元素不全 | 等待后重试，或检查控制台有无 JS 错误 |
| **点击无反应** | snapshot 显示页面未变 | 确认 ref 对应元素存在且可见，尝试 scroll 到该元素再点 |
| **表单提交失败** | 页面未跳转 / 显示错误 | console() 检查控制台错误，snapshot 检查表单验证提示 |
| **反爬拦截** | 页面显示验证码/空白/重定向 | 更换引擎（Browserbase/Camofox）或启用 stealth |
| **弹窗阻塞** | click 或 type 无响应 | 先屏蔽 window.alert/confirm/prompt 再操作 |
| **无限滚动不加载** | scroll 后内容没变 | 检查页面是否采用 IntersectionObserver，尝试 scroll + 短时等待 |
| **控制台 JS 语法错误** | console expression 返回 undefined | 用简单表达式逐步调试，避免复杂单行语句 |
| **数据提取为空** | 返回 [] 或 null | 检查选择器，用 `document.querySelector` 一步步验证 DOM 结构 |
| **页面 404/500** | navigate 后页面异常 | vision() 截图确认，切换到备选 URL 或终止 |
| **超时** | 页面加载过慢 | 简化操作，缩小数据范围 |
| **vision_analyze 403 区域限制** | `Error code: 403 - "This model is not available in your region."` | **辅助视觉模型区域不可用** — 检查 provider 配置，或改用 `browser_vision` / 让用户描述图片内容 |
| **browser_vision Chrome 启动失败** | `Auto-launch failed: Chrome exited early (exit code: 0)` | **沙箱未安装 Chrome/Chromium** — 需在主机侧安装 Chrome 或在沙箱安装 chromium-browser |
| **vision 工具整体不可用** | 两个 vision 工具都失败 | 1. 确认图片文件有效（`file <path>` 检查格式）<br>2. 让用户直接描述图片内容<br>3. 检查 config.yaml 中 vision provider 配置<br>4. **尝试 EasyOCR 本地 OCR**（见下方 fallback 流程）<br>5. 联系管理员配置视觉模型或安装浏览器 |
| **browser_navigate / browser_vision 失败** | `WinError 2: 系统找不到指定的文件` | **沙箱/环境中未安装 Chrome/Chromium** — 需要在主机侧安装 Chrome 或在沙箱安装 chromium-browser，然后配置 `browser.chrome_path` |
| **Windows 浏览器进程退出** | `Auto-launch failed: Chrome exited early (exit code: 0)` | **Windows 后台进程限制**：在 bash (git-bash/MSYS) 环境中，浏览器无法作为后台进程保持运行。解决方案：① 在 PowerShell/CMD 中手动启动 Chrome 带 `--remote-debugging-port`；② 配置 `browser.cdp_url` 连接已有浏览器；③ 使用云浏览器服务（Browserbase/Firecrawl） |
| **Windows 浏览器进程退出** | `Auto-launch failed: Chrome exited early (exit code: 0)` | **Windows 后台进程限制**：在 bash (git-bash/MSYS) 环境中，浏览器无法作为后台进程保持运行。解决方案：① 在 PowerShell/CMD 中手动启动 Chrome 带 `--remote-debugging-port`；② 配置 `browser.cdp_url` 连接已有浏览器；③ 使用云浏览器服务（Browserbase/Firecrawl） |

### Vision 工具完全不可用时的 Fallback 流程

当 `vision_analyze` 和 `browser_vision` 都不可用时，按以下顺序尝试：

```
1. 确认图片文件有效
   → file <path> 检查格式（应为 JPEG/PNG）
   → ls -la <path> 确认文件大小 > 0

2. 尝试 EasyOCR 本地 OCR（需提前安装）
   → pip install easyocr
   → python scripts/easyocr_image.py <image_path>

3. 让用户直接描述图片内容

4. 检查 config.yaml 配置
   → hermes config show | grep -A5 "vision:"
   → hermes config show | grep -A5 "auxiliary.vision:"

5. 修复 browser_vision（需要基础设施支持）
   → 主机安装 Chrome: 已存在则配置 browser.chrome_path
   → 沙箱安装 Chromium: apt-get install chromium-browser
   → 配置启动参数: hermes config set browser.chrome_args "--no-sandbox --disable-gpu --disable-dev-shm-usage"
```

**EasyOCR 安装与使用：**

```bash
# 安装（需 torch + opencv）
pip install easyocr

# 使用（中英文支持）
python -c "
import easyocr
reader = easyocr.Reader(['ch_sim', 'en'], gpu=False)
result = reader.readtext('<image_path>')
for (bbox, text, prob) in result:
    if prob > 0.3:
        print(f'[{prob:.2f}] {text}')
"
```

**Config 配置键：**

| 配置键 | 说明 | 示例 |
|--------|------|------|
| `browser.chrome_path` | Chrome 可执行文件路径 | `C:/Program Files/Google/Chrome/Application/chrome.exe` |
| `browser.chrome_args` | Chrome 启动参数 | `--no-sandbox --disable-gpu --disable-dev-shm-usage` |
| `auxiliary.vision.provider` | 辅助视觉模型提供商 | `openrouter`, `nvidia` |
| `auxiliary.vision.model` | 辅助视觉模型名称 | `gpt-4o`, `anthropic/claude-3.5-sonnet` |

---

## 九、🚫 反例与黑名单

### 禁止的操作

| 行为 | 问题 | 正确做法 |
|------|------|---------|
| 交互前不拍 snapshot | 不知道 ref ID，无法操作元素 | 先 snapshot() 获取无障碍树 |
| 交互后不验证 | 点击/输入可能没生效 | 用 console() 或 snapshot() 验证状态 |
| 纯用 vision 读文本 | 浪费 tokens | 文本用 snapshot，视觉布局用 vision |
| 逐字段 type 填多字段表单 | 效率低，易出错 | 用 console() 批量注入所有字段值 |
| 遇到弹窗不处理直接硬点 | 点击无效 | 先屏蔽或读取弹窗内容再操作 |
| 用 CSS 选择器硬编码操作 | 页面重构就失效 | 用无障碍树的 ref ID |
| 不检查控制台错误 | 错过关键失败线索 | 交互后 console() 检查 |
| 低估反爬防御 | 被拦截不自知 | 检查页面内容是否异常，考虑切换引擎 |
| 一次提取整个页面的 HTML | 超大输出，被截断 | 精确提取目标数据 |

### 禁止的表述

| 表述 | 问题 |
|------|------|
| "等我看看页面上有什么"（不拍 snapshot） | 你不知道当前状态 |
| "应该点好了"（不验证） | 操作可能根本没生效 |
| "这个页面可能加载完了" | 确认而不是猜测 |
| "直接用 CSS 选择 click" | 应使用 ref ID |

---

## 十、验证清单

- [ ] 导航前确认了 URL 类型（公网/内网）
- [ ] 交互前拍了 snapshot 获取了 ref ID
- [ ] 多字段表单用了 console 批量注入（非逐字段 type）
- [ ] 数据提取用了 console 精确查询（非全页 snapshot）
- [ ] 关键操作后验证了页面状态变化
- [ ] 操作后检查了控制台错误
- [ ] 遇到弹窗时正确处理（屏蔽或读取）
- [ ] 页面加载异常时使用了 vision 确认
- [ ] 反爬拦截时考虑切换引擎
- [ ] 报告包含了：导航目标、执行了哪些操作、验证结果、剩余风险

---

## 十一、🔧 Cron 任务配置模式

### 技能 vs 工具集映射

| Cron 字段 | 类型 | 对应关系 |
|-----------|------|----------|
| `skills` | 技能名 | 实际技能名（如 `search`, `browser-automation`） |
| `enabled_toolsets` | 工具集名 | 工具集名（如 `web`, `browser`, `terminal`, `file`） |

**关键发现（2026-06-09）**：
- `web` 和 `browser` 是**工具集（toolsets）**，不是技能
- 对应的技能名称分别是：
  - `web` 工具集 → `search` 技能（research 类别）
  - `browser` 工具集 → `browser-automation` 技能（software-development 类别）

**Cron 任务正确配置示例**：

```yaml
# ✅ 正确：技能名 + 工具集名分开配置
skills:
  - search              # 加载搜索技能
  - browser-automation  # 加载浏览器自动化技能
enabled_toolsets:
  - web                 # 启用 web 搜索工具
  - browser             # 启用浏览器工具
```

**常见错误**：

```yaml
# ❌ 错误：把工具集名当作技能名
skills:
  - web      # Hermes 找不到名为 "web" 的技能 → 跳过并报 Warning
  - browser  # Hermes 找不到名为 "browser" 的技能 → 跳过并报 Warning
```

**诊断命令**：

```bash
hermes skills list | grep -E "search|browser"
hermes config show
hermes cron list | grep -A3 "<job_id>"
```

### 验证流程

1. **检查配置**：`hermes cron list` 确认 `skills` 和 `enabled_toolsets` 都正确
2. **手动测试**：`hermes cron run <job_id>`
3. **检查输出**：查看 `cron/output/<job_id>/` 目录确认数据正确

---

## 十二、📜 no_agent 脚本模式（Cron 任务浏览器替代方案）

当浏览器或 web 工具在 cron 环境中不可用时（缺少 Chrome、未配置 Tavily API key），**no_agent 脚本模式**是最干净的替代方案。

### 适用场景

| 场景 | 说明 |
|------|------|
| **无需 LLM 推理** | 数据采集、格式转换、定时通知等固定逻辑任务 |
| **零外部依赖** | 无 Chrome、无 Tavily/Brave API key |
| **token 节省** | 不调 LLM，脚本直出，0 token 消耗 |

### 配置方法

```bash
hermes cron update <job_id> \
  --script <filename.py> \      # 放在 ~/AppData/Local/hermes/scripts/ 下
  --no-agent \                   # 跳过 LLM，直接运行脚本
  --enabled_toolsets terminal    # 只需 terminal 工具集
  --deliver weixin               # 自动推送到微信
```

### 脚本规范

```python
#!/usr/bin/env python
"""stdout 会被自动捕获并推送到目标渠道。
   空输出 = 静默（不推送）。"""

import urllib.request

if __name__ == '__main__':
    print(build_report())
```

### 数据源推荐（经测试在 Windows cron 中可用）

| 数据源 | URL | 数据 | 注意事项 |
|--------|-----|------|---------|
| 腾讯行情 | `qt.gtimg.cn/q=sh000001` | A股指数 | GBK 编码，`.decode('gbk')` |
| 金十数据 | `www.jin10.com/` | 财经快讯、商品期货资讯 | 需加 User-Agent header |
| 东方财富 | `push2.eastmoney.com/...` | 股票实时行情 | secid 格式：`<market>.<code>` |

### 与 LLM 模式对比

| 维度 | LLM 模式（default） | 脚本模式（no_agent=true） |
|------|-------------------|------------------------|
| **执行方式** | Agent 自动调用工具 | 直接运行脚本 |
| **Token 消耗** | 每次运行消耗 tokens | 0 消耗 |
| **依赖** | 需 Tavily/Chrome API key | 纯 Python stdlib |
| **输出控制** | 模型决定内容 | 脚本决定内容 |
| **适合** | 需要推理总结的任务 | 固定格式的数据采集/报告 |

---

## 参考资源

- `references/vision-troubleshooting.md` — Vision 工具故障排查（403 区域限制、Chrome 缺失等诊断步骤）
- `references/windows-chrome-install.md` — Windows 环境 Chrome/Chromium 安装指南（2026-06-09）
- `references/cron-no-agent-scraping.md` — Cron 任务 no_agent 脚本模式数据采集方案
- `references/yuque-book-scraping.md` — 语雀 SPA 手册批量抓取：从 `window.appData` JSON 提取 toc 与 `doc.body_asl`，PDF 生成备选方案（fpdf2/WeasyPrint Windows 坑）

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.3.0 | 2026-06-09 | 新增 Cron 任务配置模式（技能 vs 工具集映射）+ no_agent 脚本模式替代方案 + cron-no-agent-scraping 参考文件 |
| 1.4.0 | 2026-07-13 | 新增语雀 SPA 手册抓取模式（`window.appData` JSON 提取 toc + `doc.body_asl`）+ references/yuque-book-scraping.md |
| 1.3.1 | 2026-06-09 | 确认 skill-name-mappings.md 已包含 browser-automation 映射 |
| 1.2.1 | 2026-06-09 | 新增 browser_navigate/browser_vision Windows 环境缺失 Chrome 诊断（WinError 2） |
| 1.2.0 | 2026-06-07 | 新增 Cron 沙箱限制说明：browser 工具在 cron 任务中不可用，需用 terminal + Python 替代 |
| 1.1.0 | 2026-06-06 | 新增 vision 工具失败模式（403 区域限制、Chrome 启动失败）+ troubleshooting 参考文件 + EasyOCR fallback 流程 |
| 1.0.0 | 2026-06-04 | 初版：六大引擎、十大工具、Console 优先模式、交互验证双步流、CDP 操作 |