---
name: image-red-handwriting-erasure
category: image-processing
description: Erase red handwriting from images, output PDFs.
---

# Image Red Handwriting Erasure

Always-on rules:
- Environment: PIL (Pillow) available, OpenCV NOT available, NumPy available. Use PIL+NumPy for image processing; never import cv2.
- Red/orange handwriting detection: R is max channel AND R > G AND R > B AND saturation > 15 AND max channel > 80 → replace pixel with white background.
- Black text protection: pixels where max < 100 AND saturation < 30 are black printed text — never overwrite.
- Blue student work: blue pixels not detected as red, preserved automatically.
- Long images are usually ONE vertical scan of several A4 pages. Split by the page count the user states (e.g. "9 个PDF"); otherwise use a ~800px logical page height heuristic (1280x7228 → 9 pages) computed from the ACTUAL image height — never reuse one scan's page height for another.
- Apply black protection as a mask subtraction (`mask &= ~black`), not merely "don't target black": anti-aliased reddish pixels on glyph edges are otherwise erased and punch holes in printed text (~1k px per page).
- Deliverable: one combined single PDF per source document by default (the user's preferred form); also emit per-page PDFs + a ZIP when a page count or bundle was requested.
- Saturation divide-by-zero: `diff / maxv` is NaN where a pixel is pure black (maxv=0) and raises RuntimeWarning; always use `diff / np.where(maxv > 0, maxv, 1.0)`.
- After delivery, delete every temporary output the run created (cleaned PNG, per-page PDFs, combined PDF, ZIP). If the user says cleanup "包括我发你的图片", also delete the source images under `~/.hermes/cache/documents/native-inputs/<hash>/` — an explicit cleanup request covers the Hermes cache too.
- Image source may be `.jpg` OR `.png` under `~/.hermes/cache/documents/native-inputs/<hash>/`.
- Reusable implementation: `scripts/erase_red_handwriting.py IMAGE --combined [--pages N]`. Run it instead of hand-typing the NumPy each session.
- Verify each PDF header starts with %PDF after writing.

Pitfalls:
- Threshold too strict misses light pink/red handwriting → raise sensitivity (lower the saturation floor toward 0.12) before concluding "no red present".
- Threshold too loose erases black/blue → keep the black-text subtraction active; blue never matches the red rule, so it is safe.
- OpenCV unavailable → PIL+NumPy only, never import cv2.

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 参数/输入确认完成 | 输入无效 → 停止，要求用户澄清 |
| Phase 2 | 核心操作执行完成 | 执行失败 → 触发 fallback 路径 |
| Phase 3 | 输出/结果交付 | 输出为空或异常 → 停止，报告错误 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 命令/工具不可用 | command not found / exit != 0 | 降级到替代命令；仍失败则报告用户 |
| 网络/API 请求超时 | timeout / connection refused | 重试 2 次（指数退避）；仍失败则返回错误摘要 |
| 文件/路径不存在 | FileNotFoundError | 确认路径或提示用户手动创建 |
| 输出为空/异常 | 结果长度 < 阈值 / 格式不对 | 重新执行 + 检查参数；仍异常则停止 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 未确认输入就执行有副作用的命令 | 先展示将要执行的命令，确认后再执行 |
| 忽略失败信号继续执行 | 遇到非零 exit code 立即停止 |
| 使用模糊/软化措辞描述操作步骤 | 使用具体命令、具体参数、具体路径 |

## 验证清单

- [ ] 前置依赖（命令/包/权限）已确认可用
- [ ] 核心步骤按顺序执行无报错
- [ ] 输出非空且格式符合预期
- [ ] 失败路径已触发并正确处理

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-08-01 | 批量补充：检查点/失败模式/黑名单/验证清单/版本历史 |
