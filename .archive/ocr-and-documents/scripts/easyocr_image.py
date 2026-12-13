#!/usr/bin/env python
"""
EasyOCR 图片文字提取脚本。
当 vision 工具不可用时，用此脚本提取图片中的文字。

用法:
    python scripts/easyocr_image.py <image_path>
    python scripts/easyocr_image.py <image_path> --lang ch_sim,en
    python scripts/easyocr_image.py <image_path> --min-prob 0.5
"""

import argparse
import sys

try:
    import easyocr
except ImportError:
    print("错误: easyocr 未安装。请运行: pip install easyocr")
    sys.exit(1)


def extract_text(image_path: str, languages: list, min_prob: float):
    """提取图片中的文字。"""
    
    # 创建 reader
    reader = easyocr.Reader(languages, gpu=False)
    
    # 读取图片
    result = reader.readtext(image_path)
    
    print(f"=== EasyOCR 结果 ({len(result)} 个文本区域) ===")
    print(f"语言: {languages}")
    print(f"最小置信度: {min_prob}")
    print()
    
    found_count = 0
    for i, (bbox, text, prob) in enumerate(result):
        if prob >= min_prob:
            found_count += 1
            print(f"{found_count}. [{prob:.2f}] {text}")
    
    if found_count == 0:
        print("未找到可信的文字内容（置信度 >= {:.0%}）".format(min_prob))
    
    return result


def main():
    parser = argparse.ArgumentParser(description="EasyOCR 图片文字提取")
    parser.add_argument("image_path", help="图片文件路径")
    parser.add_argument("--lang", default="ch_sim,en", help="语言列表，逗号分隔 (default: ch_sim,en)")
    parser.add_argument("--min-prob", type=float, default=0.3, help="最小置信度 (default: 0.3)")
    
    args = parser.parse_args()
    
    languages = [l.strip() for l in args.lang.split(",")]
    
    extract_text(args.image_path, languages, args.min_prob)


if __name__ == "__main__":
    main()
