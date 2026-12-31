#!/usr/bin/env python3
"""
Convert Revanth Boina's studio headshot into a clean, richly shaded monochrome
ASCII grid (JSON) for embedding inside assets/hero.svg.

Uses Pillow + numpy only: removes the plain off-white background cleanly,
enhances facial detail (eyes, brows, beard, collar, lapels), and maps luminance
across a smooth density ramp so shadows and midtones read clearly.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "source-photo.jpg")
OUT_JSON = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "data", "portrait-ascii.json")

COLS = int(os.environ.get("COLS", 96))
ROWS = int(os.environ.get("ROWS", 52))
# Smooth high-shade density ramp: sparse (light) -> dense (dark)
RAMP = " .`:-=+*#%@"


def build_ascii_rows(src_path, cols=COLS, rows=ROWS):
    im = Image.open(src_path).convert("RGB")
    w, h = im.size

    # Square crop centered squarely on face + jacket shoulders
    side = int(min(w, h) * 0.94)
    cx = int(w * 0.50)
    cy = int(h * 0.49)
    x0 = max(0, cx - side // 2)
    y0 = max(0, cy - side // 2)
    x1 = min(w, x0 + side)
    y1 = min(h, y0 + side)
    crop = im.crop((x0, y0, x1, y1)).convert("L")

    arr = np.asarray(crop, dtype=np.float32)
    ch, cw = arr.shape
    # Sample uniform wall from top-left and top-right corners
    corners = np.concatenate([
        arr[: int(ch * 0.14), : int(cw * 0.22)].ravel(),
        arr[: int(ch * 0.14), int(cw * 0.78) :].ravel(),
    ])
    bg = float(np.percentile(corners, 40))

    # Difference-of-Gaussians ridge accent keeps eyes, brows, lips, lapels crisp
    coarse = np.asarray(crop.filter(ImageFilter.GaussianBlur(radius=5)), dtype=np.float32)
    fine = np.asarray(crop.filter(ImageFilter.GaussianBlur(radius=1.0)), dtype=np.float32)
    ridges = np.clip((coarse - fine) / 26.0, 0, 1)

    # Normalize so wall lifts cleanly to pure white while keeping bolder facial/suit shades
    norm = np.clip(arr / max(bg - 12.0, 190.0), 0.0, 1.0)
    norm = np.power(norm, 0.82)
    norm = np.clip(norm - 0.28 * ridges, 0.0, 1.0)

    proc = Image.fromarray((norm * 255).astype(np.uint8), mode="L")
    proc = ImageEnhance.Contrast(proc).enhance(1.30)
    small = proc.resize((cols, rows), Image.LANCZOS)
    px = np.asarray(small, dtype=np.float32) / 255.0

    # Keep crisp white-shirt interior softly shaded while pure wall stays blank
    lines = []
    for y in range(rows):
        chars = []
        for x in range(cols):
            lum = float(px[y, x])
            if lum >= 0.90:
                chars.append(" ")
            else:
                t = 1.0 - (lum / 0.90)
                idx = int(1 + t * (len(RAMP) - 2) + 0.5)
                idx = max(1, min(len(RAMP) - 1, idx))
                chars.append(RAMP[idx])
        lines.append("".join(chars))
    return lines


if __name__ == "__main__":
    lines = build_ascii_rows(SRC, COLS, ROWS)
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"cols": COLS, "rows": ROWS, "lines": lines}, f, indent=2)
    print(f"wrote {OUT_JSON}: {COLS}x{ROWS}")
    for line in lines:
        print(line)
