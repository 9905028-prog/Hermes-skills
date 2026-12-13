#!/usr/bin/env python3
"""Erase red/orange handwriting from a long scanned exam image and emit PDFs.

PIL + NumPy only. No OpenCV.

Usage:
    python3 erase_red_handwriting.py IMAGE [--outdir DIR] [--pages N]
        [--page-height PX] [--combined] [--no-zip]

Behaviour:
  * red/orange handwriting  -> white
  * black printed text      -> untouched (explicitly excluded from the mask)
  * blue student work       -> untouched (blue never matches the red rule)
  * page splitting          -> by --pages if given, else by --page-height
  * always writes cleaned PNG (full document)
  * --combined writes one merged PDF of the whole document
  * per-page PDFs + per-pages.zip unless --no-zip
"""
import argparse
import math
import os
import zipfile

import numpy as np
from PIL import Image


def erase_red(img: Image.Image) -> Image.Image:
    arr = np.asarray(img.convert("RGB")).astype(np.int16)
    R, G, B = arr[..., 0], arr[..., 1], arr[..., 2]
    maxv = np.maximum(np.maximum(R, G), B).astype(np.float32)
    minv = np.minimum(np.minimum(R, G), B).astype(np.float32)
    diff = maxv - minv
    # Guard divide-by-zero: pure black pixels have maxv == 0.
    sat = diff / np.where(maxv > 0, maxv, 1.0)

    reddish = (
        (R.astype(np.float32) == maxv)
        & (R > G)
        & (R > B)
        & (sat > 0.15)
        & (maxv > 80)
    )
    orangish = (
        (R.astype(np.float32) == maxv)
        & (G > B)
        & (R > G)
        & (diff > 20)
        & (maxv > 70)
    )
    mask = reddish | orangish

    # Never touch black printed text.
    black = (maxv < 100) & (sat < 0.30)
    mask = mask & ~black

    out = arr.copy()
    out[mask] = [255, 255, 255]
    return Image.fromarray(out.astype(np.uint8))


def page_bounds(height: int, pages=None, page_height=800):
    if pages and pages > 0:
        return [
            (round(i * height / pages), round((i + 1) * height / pages))
            for i in range(pages)
        ]
    n = max(1, math.ceil(height / page_height))
    return [
        (min(i * page_height, height), min((i + 1) * page_height, height))
        for i in range(n)
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--outdir", default="/tmp")
    ap.add_argument("--pages", type=int, default=None)
    ap.add_argument("--page-height", type=int, default=800)
    ap.add_argument("--combined", action="store_true")
    ap.add_argument("--no-zip", action="store_true")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    img = Image.open(args.image)
    cleaned = erase_red(img)
    w, h = cleaned.size

    stem = os.path.splitext(os.path.basename(args.image))[0]
    clean_png = os.path.join(args.outdir, f"{stem}_clean.png")
    cleaned.save(clean_png)

    bounds = page_bounds(h, args.pages, args.page_height)
    page_pdfs = []
    for i, (y0, y1) in enumerate(bounds, 1):
        pdf = os.path.join(args.outdir, f"{stem}_page_{i}.pdf")
        cleaned.crop((0, y0, w, y1)).save(pdf, "PDF", resolution=150.0)
        page_pdfs.append(pdf)

    if args.combined:
        combined = os.path.join(args.outdir, f"{stem}_combined.pdf")
        cleaned.save(combined, "PDF", resolution=150.0)

    if not args.no_zip and len(page_pdfs) > 1:
        zpath = os.path.join(args.outdir, f"{stem}_pages.zip")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in page_pdfs:
                zf.write(p, arcname=os.path.basename(p))

    print(f"cleaned PNG : {clean_png}")
    print(f"pages       : {len(bounds)} -> {os.path.dirname(clean_png)}")
    if args.combined:
        print(f"combined PDF: {args.outdir}/{stem}_combined.pdf")


if __name__ == "__main__":
    main()
