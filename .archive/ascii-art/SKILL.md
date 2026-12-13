---
name: ascii-art
description: "ASCII art: pyfiglet, cowsay, boxes, image-to-ascii. 触发词：ascii art, ascii banner, text art, cowsay"
---

# ASCII Art Skill

> **v4.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

Multiple tools for different ASCII art needs. All tools are local CLI programs or free REST APIs — no API keys required.

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 生成前 | 确认文本长度合适（短文本用详细字体，长文本用紧凑字体） |
| **CHECKPOINT-2** | 选择字体前 | 预览 2-3 个字体供用户选择 |
| **CHECKPOINT-3** | 输出前 | 确认宽度适配显示 |
| **STOP** | 字体不存在 | 用 `--list_fonts` 检查可用字体 |

---

## Tool 1: Text Banners (pyfiglet — local)

571 built-in fonts.

### Setup

```bash
pip install pyfiglet --break-system-packages -q
```

### Usage

```bash
python3 -m pyfiglet "YOUR TEXT" -f slant
python3 -m pyfiglet "TEXT" -f doom -w 80    # Set width
python3 -m pyfiglet --list_fonts             # List all 571 fonts
```

### Recommended fonts

| Style | Font | Best for |
|-------|------|----------|
| Clean & modern | `slant` | Project names, headers |
| Bold & blocky | `doom` | Titles, logos |
| Big & readable | `big` | Banners |
| Classic banner | `banner3` | Wide displays |
| Compact | `small` | Subtitles |
| Cyberpunk | `cyberlarge` | Tech themes |
| 3D effect | `3-d` | Splash screens |
| Gothic | `gothic` | Dramatic text |

---

## Tool 2: Text Banners (asciified API — remote)

Free REST API, 250+ fonts, no install needed.

```bash
curl -s "https://asciified-api.vercel.app/api/ascii?text=YOUR_TEXT&font=slant"
```

---

## Tool 3: Cowsay

```bash
pip install cowsay
cowsay "Hello World"
cowsay -f tux "Hello from Tux"
cowsay -l  # List available cows
```

---

## Tool 4: Boxes

```bash
pip install boxes
boxes list  # List available box styles
boxes -s "YOUR TEXT" -f rounded
```

---

## Tool 5: Image to ASCII

```bash
pip install image-to-ascii
image-to-ascii "image.jpg" --output ascii.txt
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **字体不存在** | 错误提示 | 用 `--list_fonts` 检查可用字体 |
| **文本过长** | 输出截断 | 用紧凑字体或分多行 |
| **宽度不匹配** | 显示错位 | 用 `-w` 参数调整宽度 |
| **API 不可用** | 连接失败 | 改用本地 pyfiglet |
| **图片无法转换** | 格式错误 | 检查图片格式和路径 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不预览字体** | 用户不满意 | 先预览 2-3 个字体 |
| **长文本用详细字体** | 输出混乱 | 用 `small` 或 `mini` |
| **不指定宽度** | 显示错位 | 用 `-w` 参数 |
| **忽略 API 限流** | 请求失败 | 优先用本地工具 |

### 字体选择原则

- 短文本（1-8 字符）→ `doom`, `block`, `3-d`
- 长文本 → `small`, `mini`, `slant`
- 标题 → `big`, `banner3`
- 技术主题 → `cyberlarge`

---

## 验证清单

- [ ] pyfiglet 已安装（或用 API）
- [ ] 字体已预览
- [ ] 文本长度合适
- [ ] 宽度已调整
- [ ] 输出格式正确

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 4.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 4.0.0 | - | 添加 image-to-ascii |
| 3.0.0 | - | 添加 boxes |
| 1.0.0 | - | 初始版本 |