---
name: qr-code-delivery
version: 1.0.0
description: 生成并交付二维码图片（解码验证+合成长图）。
triggers: 二维码, QR code, qrcode, 扫码导入, v2rayng, 节点配置发我
---

# 二维码生成与交付

用户偏好微信上收视觉化长图（截长图）优于文本文件。凡是"生成二维码发我"类任务，按本流程走：生成 → 解码验证 → 合成 → 一条消息交付。

## 前置：内容必须来自实时数据源

绝不凭记忆拼 URL/内容。若内容来自服务器/外部系统，先读取实况：
- 例（代理节点）：`ssh <host> "cat /etc/xray/config_*.json; systemctl is-active xray"` 提取协议/端口/密钥/TLS 设置，再 `nc -zvw3 <ip> <port>` 本地确认端口通。
- 三项（配置、服务状态、端口连通）都通过才生成。与记忆/旧文件不符时以实测为准。

## 生成（Python qrcode）

用 Hermes venv 的 python 跑（`~/.hermes/hermes-agent/venv/bin/python`），缺包时 `venv pip install qrcode pillow -i 清华镜像`：

```python
import qrcode
qrcode.make(url, box_size=12, border=2).save(path)  # box_size=12 保证手机扫码舒适
```

文件名带日期（如 `node_<port>_<YYYYMMDD>.png`），避免与历史轮次产物混淆。

## 解码验证（必须做，解不出的图不发）

macOS 上 pyzbar 缺 zbar 共享库、qrcode 7.x 无 reader 模块——用 venv 装 `opencv-python-headless`：

```python
import cv2, glob, os
det = cv2.QRCodeDetector()
for fn in glob.glob('/path/dir/*.png'):
    r = det.detectAndDecode(cv2.imread(fn))
    data = r[0] if r else ''
    assert data, f'不可解码: {fn}'
    print(os.path.basename(fn), '->', data[:70])
```

- 新版 OpenCV `detectAndDecode` 返回 3 元组，取 `[0]`。
- 一张图多枚码时整体解码常失败：按左右裁剪（`img[:, :w//2]` 等）再逐块 decode。
- 解出的 URL 与数据源逐项比对（密钥、IP、端口、协议、TLS 参数）后才算验证通过。

## 中文合成长图（多节点/多内容时）

```python
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 30)   # 标题
small = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 20)  # 说明
# 白底；顶部总标题+一行说明；各面板：名称/地址标签 + 边框 + QR 居中
```

- 中文字体必须用 Hiragino Sans GB.ttc（或 STHeiti/Songti）；PingFang.ttc 打不开会静默回退位图字体，中文变方块乱码——合成后必须看一次图确认无乱码再发。

## 交付

- `MEDIA:/absolute/path/to/combined.png` 一条消息发出，附必要说明（如客户端注意事项：自签证书需开「跳过证书验证」）。
- 用户明确偏好：完整交付，不要中途分段汇报。

## Pitfalls

- 跳过解码验证直接发图：URL 拼错用户扫码才发现，返工成本高——本技能存在的核心原因。
- 系统 `python3` 与 Hermes venv 是不同解释器：pip 装的包（qrcode/opencv/PIL）必须用 venv python 跑，系统解释器 import 不到，报 ModuleNotFoundError 时先查解释器。
- 交付前检查目录里有无历史轮次的旧 QR 文件：只验证/交付本轮新生成的，勿把过期配置发给用户。
