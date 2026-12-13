#!/usr/bin/env python
"""EasyOCR 文字识别工具 - 从图片中提取文字"""
import sys, os, json

OCR_PATH = os.path.expanduser('~/.hermes/easyocr')
if os.path.isdir(OCR_PATH):
    sys.path.insert(0, OCR_PATH)

import easyocr

def ocr_image(image_path, lang='ch_sim', detail=True):
    if not os.path.isfile(image_path):
        return [{"error": f"文件不存在: {image_path}"}]
    langs = [l.strip() for l in lang.split(',')]
    reader = easyocr.Reader(langs, gpu=False)
    result = reader.readtext(image_path, detail=detail)
    if detail:
        return [
            {"text": text, "confidence": round(conf, 4),
             "bbox": [[round(c, 1) for c in coord] for coord in bbox]}
            for bbox, text, conf in result
        ]
    return [text for _, text, _ in result]

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python ocr.py <图片路径> [语言]")
        sys.exit(1)
    path = sys.argv[1]
    lang = sys.argv[2] if len(sys.argv) > 2 else 'ch_sim,en'
    print(json.dumps(ocr_image(path, lang), ensure_ascii=False, indent=2))