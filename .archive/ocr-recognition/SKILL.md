---
name: ocr-recognition
description: 图片文字识别。PP-OCRv6引擎精准提取发票/截图/扫描件文字，不依赖大模型脑补。
version: 1.0.0
---

# OCR 文字识别

> 基于百度飞桨 PP-OCRv6 引擎，精准提取图片中的文字。

---

## 何时激活

- 用户提供图片/截图要求识别其中的文字
- 处理发票、合同、证件等扫描件
- 截图中的文字无法直接复制
- 大模型 OCR 结果不准确，需要专用引擎

---

## 安装（Hermes 环境）

> ⚠️ **Hermes 环境特有问题**：Hermes 进程注入 `PYTHONPATH` 环境变量指向主 venv，安装到独立目录时会导致路径冲突。必须清除 `PYTHONPATH` 后再 pip install。

### 推荐方式：独立虚拟环境

```bash
# 1. 创建独立 venv（⚠️ 必须用 Windows 原生路径，MSYS 的 /c/Users/... 会导致 venv 静默创建失败）
/c/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe -m venv "C:\Users\Administrator\.hermes\paddleocr"

# 2. ⚠️ 清除 PYTHONPATH 再安装（不清理会安装到错误路径）
PYTHONPATH= /c/Users/Administrator/.hermes/paddleocr/Scripts/python.exe -m pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple

# 3. 安装 PaddleOCR
PYTHONPATH= /c/Users/Administrator/.hermes/paddleocr/Scripts/python.exe -m pip install paddleocr -i https://pypi.tuna.tsinghua.edu.cn/simple
```

> ⚠️ **PaddlePaddle 3.3.1 oneDNN 兼容问题**：Windows 上 PaddlePaddle 3.3.1 存在 oneDNN bug（`ConvertPirAttribute2RuntimeAttribute not support`），需降级到 3.2.2：
> ```bash
> PYTHONPATH= /c/Users/Administrator/.hermes/paddleocr/Scripts/python.exe -m pip install paddlepaddle==3.2.2 -i https://pypi.tuna.tsinghua.edu.cn/simple
> ```

### 验证

```bash
PYTHONPATH= /c/Users/Administrator/.hermes/paddleocr/Scripts/python.exe -c "
from paddleocr import PaddleOCR
ocr = PaddleOCR(lang='ch')  # 3.7.0 已移除 use_gpu/show_log/use_angle_cls 参数
print('PP-OCRv6 ready!')
"
```

---

## 使用方式

### Python 脚本调用

```python
from paddleocr import PaddleOCR
ocr = PaddleOCR(lang='ch')  # ⚠️ PaddleOCR 3.7.0 已移除 use_gpu/show_log/use_angle_cls 参数
result = ocr.predict('path/to/image.jpg')  # ⚠️ 3.7.0 用 predict() 替代 ocr()
r = result[0]  # dict-like OCRResult 对象
texts = r.get('rec_texts', [])
scores = r.get('rec_scores', [])
for t, s in zip(texts, scores):
    print(f'{t} (conf={s:.4f})')
```

### 命令行调用

已预装调用脚本（`C:/Users/Administrator/AppData/Local/hermes/scripts/ppocr.py`）：
```bash
PYTHONPATH= "C:/Users/Administrator/.hermes/paddleocr/Scripts/python.exe" \
  "C:/Users/Administrator/AppData/Local/hermes/scripts/ppocr.py" \
  "图片路径.jpg"
```

> 输出为 JSON 格式：`{"text": "...", "confidence": 0.9999, "bbox": [[x1,y1],...]}`

---

## 模型选择

| 版本 | 体积 | 适用场景 |
|------|------|---------|
| Tiny | 1.5MB | 浏览器端、边缘设备 |
| Small | 7.7MB | 手机App、移动端 |
| Medium | ~14MB | 服务器、大批量处理（默认） |

---

## 优势 vs 大模型OCR

| 对比维度 | PP-OCRv6 | 大模型（GPT-4V/Qwen-VL） |
|---------|---------|------------------------|
| **精确匹配率** | 93.2% | ~80% |
| **脑补倾向** | 无 | 有（自动补全/纠正） |
| **速度** | 97ms~130ms | 数秒 |
| **隐私** | 本地运行 | 需上传云端 |
| **费用** | 免费 | API 按量付费 |

---

## 典型场景

1. **发票识别**：提取发票号、金额、日期
2. **合同扫描**：提取合同条款文字
3. **截图文字**：从微信/网页截图中提取文字
4. **证件识别**：身份证、营业执照等

---

## 失败模式

| 场景 | 表现 | 缓解 |
|------|------|------|
| **PYTHONPATH 干扰** | 包安装到 Hermes 主 venv 而非独立目录 | 安装前 `PYTHONPATH=` 清除 |
| **Windows 路径格式** | `python -m venv /c/Users/...` 静默失败（目录为空） | 用 Windows 原生路径 `C:\Users\...` |
| **PaddleOCR 3.7.0 API 变更** | `use_gpu`/`show_log`/`use_angle_cls` 报 ValueError | 仅传 `lang='ch'`；用 `predict()` 替代 `ocr()` |
| **PaddleOCR 3.7.0 结果格式变更** | 旧版 `(bbox, text, conf)` 元组解包报错 | 结果返回 dict-like OCRResult，用 `r.get('rec_texts')` 访问 |
| **PaddlePaddle 3.3.1 oneDNN 崩溃** | `ConvertPirAttribute2RuntimeAttribute not support` 错误 | 降级到 3.2.2：`pip install paddlepaddle==3.2.2` |
| **C++ 噪音输出到 stdout** | `ReduceMeanCheckIfOneDNNSupport` 刷屏 | 用 `os.dup2(devnull, 1)` 文件描述符级别重定向 |
| **模型下载超时** | 首次初始化慢 | 网络稳定后重试，模型缓存到本地后不再需下载 |
| 图片路径错误 | 文件不存在错误 | 先用 vision 确认图片存在 |
| 图片模糊 | 识别率低，漏字 | 先用浏览器截图/下载高清版 |

---

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.2.0 | 2026-08-04 | 修复 API 调用方式（predict() 替代 ocr()，OCRResult dict-like 格式）；新增 oneDNN 降级修复（PaddlePaddle 3.3.1→3.2.2）；新增 C++ 噪音抑制；新增 ppocr.py 脚本路径 |
| 1.1.0 | 2026-08-03 | 更新安装流程：独立 venv + PYTHONPATH 清除 + Windows 原生路径；修复 API 参数（PaddleOCR 3.7.0 移除 use_gpu/use_angle_cls/show_log）；新增失败模式表 |
| 1.0.0 | 2026-08-03 | 初始版本，基于 PP-OCRv6 |
## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 前置条件确认 | 依赖缺失或路径错误 → 终止并报告 |
| Phase 2 | 执行前验证 | 输出不符合预期 → 检查输入/参数 |
| Phase 3 | 结果校验 | 质量不达标 → 回滚或重试 |
| 每步 | 关键决策点 | 用户需确认高危操作 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 跳过前置检查直接执行 | 先验证环境和依赖 |
| 忽略错误继续处理 | 立即停止，诊断问题 |
| 使用软性措辞（要求/根据情况） | 使用具体参数和明确指令 |
| 不记录执行结果 | 保存日志供后续复盘 |

## 验证清单

- [ ] 前置条件已确认（依赖、权限、路径）
- [ ] 输入参数完整且格式正确
- [ ] 执行过程无异常错误
- [ ] 输出结果符合预期
- [ ] 关键步骤已记录

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-09-01 | 补充🔴检查点、🔴失败模式编码、🚫反例与黑名单、验证清单 |
| v1.0 | 初始版本 | 基础功能实现 |
