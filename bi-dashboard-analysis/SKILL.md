---
name: bi-dashboard-analysis
description: "登录 Web BI 看板（FineBI 等）提取图表数据并产出经营分析。"
version: "1.0.0"
tags: [bi, dashboard, finebi, 看板, 数据分析]
author: Hermes Agent
license: MIT
---

# BI 看板数据提取与经营分析

登录 Web BI 看板（FineBI 等），逐维度提取图表数据，勾稽核验后产出结构化经营分析 MD。

触发词：BI看板, FineBI, 帆软, 数据看板, 销售看板, 经营分析, 看板数据

## When to Use

用户给一个受密码保护的 BI 看板链接（FineBI/帆软等），要求分析公司业务、销售、财务；或要求基于看板做经营分析时，加载本技能。

## 触发场景

- 用户给一个看板链接（含密码保护）要求分析公司业务
- 用户要求基于某 BI 看板做经营/销售/财务分析

## 流程

### 1. 打开与登录

1. **先试 web_extract**：直接取 URL，能取到就快。取不到（JS 渲染 / 登录墙）说明页面需要真实浏览器，继续。
2. **确保 CDP 就绪**：browser_exec 报 `CDP WS handshake failed` 说明本机浏览器没带远程调试跑。手动拉起（background=true，**禁止带 `&`**）：
   ```
   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --remote-debugging-port=9225 --user-data-dir=/tmp/hermes-chrome-profile --no-first-run --no-default-browser-check --disable-background-networking --disable-sync --disable-extensions --disable-component-update --disable-default-apps --no-service-autorun --disable-features=Translate
   ```
   验证：`lsof -iTCP:9225 -sTCP:LISTEN` 监听中 + `curl -s http://127.0.0.1:9225/json/version` 返回版本 JSON。
3. **登录密码保护链接**：页面显示「请输入密码打开链接」。填 `input[type=password]`，再点文本为「确定」的元素（FineBI 确定按钮是 div，非 button）：
   ```
   fill_input('input[type=password]', '<密码>')
   js("[...document.querySelectorAll('div,span,button')].find(b=>(b.innerText||'').trim()==='确定')?.click()")
   ```
   登录成功判据：`document.title` / `document.body.innerText` 出现看板标题（如「销售看板」）而非登录提示。

### 2. 探测看板结构

- 读 `document.body.innerText` 拿到所有维度/标签页名称（FineBI 标签是 `div.bi-basic-button`）。
- 定位标签组件 getBoundingClientRect 拿到坐标，便于后续裁剪/读图。
- 右上角 KPI 卡片（销售金额/退货金额/收入金额）先记下——这是勾稽基准。

### 3. 取数（优先级从高到低）

| 方案 | 适用 | 备注 |
|------|------|------|
| A. 网络层拦截 | 数据经 XHR/fetch 返回 JSON | **实测金标准**：FineBI 图表数据走 `/webroot/decision/v5/design/report/share/widget/data?reportId=...` 接口，hook 匹配 `widget/data`（socket.io 只是心跳不载数据，别被它带偏）。每次切标签后取**时间戳最新**的那条 `widget/data` 响应；注入必须在切标签前完成 |
| B. 截图 + vision 读图 | canvas 渲染图表 | 最可靠。**整页截图**给 vision（见陷阱 3） |
| C. 页面 innerText | 表格类组件直接有文本 | 优先读，成本最低 |

### 4. 解析 widget/data 响应（方案 A 的配套）

拦截到 `widget/data` 后，数据藏在以下结构（按需取）：

- **图表数据**：`data.geoms[0].dataModel.fields`（列定义：`name`+`fieldType`）与 `data.geoms[0].dataModel.colData`（列数组，每列是值列表）。**列顺序与 fields 一一对应**，取数先读 fields 再按列取。
- **交叉表（品牌×指标）**：`data.left.items`（行维度）+ `data.top.items`（列维度），叶子节点在 `children[].values[].formatText`（注意 formatText 是显示值，`text` 是原始值）。用递归 walk 收集，别手动硬编码（会截断/错位）。
- **注意字段口径**：看板主图表常默认展示**净收入（销−退）**而非销售总额——`colData` 求和可能等于 KPI「收入金额」而非「销售金额」。勾稽前先看 fields 里的指标名，选对基准 KPI，别拿净额去对销售总额（会差出一个退货额）。

### 5. 勾稽核验（交付前必做）

- 明细合计（如各月销售求和）必须与 KPI 卡片对得上。对得上 = 数据可信（★★★★★）；对不上 = 主动标注口径差异与可信度（如「月度退货与 KPI 差 X 万，疑似口径不同」）。
- 禁止把对不上的数字悄悄统一或编造。

### 6. 产出报告

- 结论先行（KPI → 趋势 → 结构 → 风险 → 行动项），符合用户结构化偏好。
- 末尾必须含「数据可信度说明」表（★评级 + 依据 + 诚实声明：演示数据不代表真实经营）。
- 文件命名含期间，如 `销售经营分析报告_2026前7月.md`。

## 陷阱

1. **js() 不支持多参数**：`js(expr, arg)` 会报 `No target with given id found` / `Failed to execute`。必须把参数内嵌进表达式（f-string 字面量或立即执行闭包内硬编码），不要用第二个位置参数。
2. **vision region 裁剪会失效**：`vision_analyze` 的 region 坐标常与页面/截图坐标系不匹配，读到的是错误区域。改用**整页截图 + 让 vision 读全图**（首次整页读图通常能准确读出全部数值）。
3. **vision 模型可能临时不可用**（`模型不存在 1211`）：不要因此放弃——回退方案 C（innerText），或改走方案 A（网络拦截）。不要把「vision 不可用」写成技能里的永久负面结论（环境会变）。
4. **FineBI 图表数据在 canvas，DOM 无文本**：先探测 `window.BI.dashBoardPool`、`canvas.__echarts_instance__`、`window.echarts`；拿不到就果断走截图+读图，别在 DOM 里空耗。
5. **Chrome 拉起必须 background=true**：前台带 `&` 会被终端守卫拒绝。用 `terminal(command, background=true)`，notify 用 `["DevTools listening on"]` 或后续 curl 探活。
6. **看板多页**：底部导航可能还有第二个看板（如「库存分析看板」）。**用户默认只要第一个标签（销售/主营分析）**——除非用户点名，否则只分析第一个标签页，不采第二个看板（用户 2026-11-16 明确校正：博俊库存数据不是他需要的）。
7. **交叉表文本在 .bi-text 节点，innerText 会骗你**：FineBI 交叉表（品牌×出货/退货/收入）的单元格是 `bi-show-widget-table-chart` 容器里的 `.bi-text` 节点；`document.body.innerText` 只拿到几百字符（虚拟滚动截断），但 `document.querySelectorAll('.bi-show-widget-table-chart .bi-text')` 能拿到完整单元格序列。表头→维度名→数值按序排，可直接解析。**别用 innerText 找交叉表数据，那是坑。**
8. **用户要深入分析，不是默认图**：用户校正过「分析太浅」。经营分析要看**筛选器组合维度**（年度/季度/月份/品牌/区域/事业部产品大类），逐个标签+筛选器展开取数，别只看 KPI 卡片+主趋势图就交差。

## 用户深度偏好（2026-11-16 固化）

- 看板分析默认产出**多维深入**报告：年度、季度、月份、品牌、区域、产品大类（事业部）交叉维度，而不是只读默认图表。
- 只分析用户点名的看板/标签页，**不擅自采集其他看板**（第二个看板除非用户要求，否则列为「待补充」即可）。
- 交叉表优先用网络拦截拿三维（出货/退货/收入），这比截图读图精确且可勾稽。
- 交付报告要有「数据可信度」标注，勾稽不上就如实说明口径差异，禁止编造统一。

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 接收任务 | 确认看板链接、登录凭证、目标分析维度已提供 |
| **CP-2** | 登录前 | 验证 Chrome CDP 端口 9225 可达（curl /json/version） |
| **CP-3** | 登录后 | 验证页面标题出现看板名而非登录提示 |
| **CP-4** | 取数前 | 确认已 hook widget/data 接口、已切到目标标签页 |
| **CP-5** | 勾稽后 | 明细合计与 KPI 卡片核对，差异需标注口径说明 |
| **STOP** | 任一前置失败 | 暂停并报告具体失败点，不强行继续 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| CDP 连接失败 | `CDP WS handshake failed` / 端口不监听 | 重新拉起 Chrome --remote-debugging-port=9225，curl 探活 |
| 登录墙突变 | 密码输入框选择器失效 / 确定按钮非 div | 重新审查 DOM，用文本匹配定位元素 |
| widget/data 拦截为空 | 切标签后无 widget/data 响应 | 确认 hook 注入在切标签前；改用方案 B（截图+vision）或 C（innerText） |
| vision 模型不可用 | `模型不存在 1211` / vision 返回错误 | 回退方案 C（innerText），不将暂时性故障固化为永久结论 |
| 勾稽不平 | 明细合计 ≠ KPI 卡片 | 标注口径差异与可信度（★ 评级），禁止编造统一 |
| 多看板误采 | 无意中采集第二个看板（如库存） | 仅分析用户点名的标签页，其他列为「待补充」 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 假设 web_extract 能直接取 BI 数据 | 先试 web_extract，失败再用 browser_exec |
| js() 传多参数 | 参数内嵌进表达式（f-string/闭包） |
| vision region 裁剪坐标 | 整页截图 + vision 读全图 |
| 把 vision 暂时不可用写成永久限制 | 标注为环境暂时限制，回退方案 C |
| 内心勾稽不平却交付统一数字 | 诚实标注口径差异与可信度 |
| 擅自采集用户未点名的看板 | 只分析指定看板，其余列「待补充」 |
| 只看 KPI 卡片+主趋势图就交差 | 多维筛选器组合（年/季/月/品牌/区域/产品大类）逐个取数 |

## 验证清单

- [ ] Chrome CDP 端口 9225 已探活
- [ ] 登录成功（页面出现看板标题）
- [ ] widget/data hook 已注入并拦截到响应
- [ ] 目标标签页、筛选器维度已逐个切换取数
- [ ] 交叉表用 .bi-text 解析或网络拦截三维数据
- [ ] 明细合计与 KPI 卡片勾稽核验
- [ ] 差异已标注口径说明 + ★ 可信度评级
- [ ] 报告结论先行 + 数据可信度表 + 文件名含期间
- [ ] 未采集用户未点名的看板（列「待补充」）

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-11-16 | 初始：FineBI 看板登录 + 取数 + 勾稽 + 报告流程 |
| 1.1.0 | 2026-11-16 | 实测金标准：widget/data 接口 + colData 解析；交叉表 .bi-text 提取；用户深度偏好固化 |
| 1.2.0 | 2026-11-22 | 补充🔴检查点、🔴失败模式编码、🚫反例与黑名单、验证清单（周维护修复 P0） |
