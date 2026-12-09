#!/usr/bin/env python3
"""Archetype-A thumbnail: source eye-contact frame (13s) + left text block. Face stays clear."""
import glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SRC = "/tmp/opencode/tex_13.jpg"
OUT = "studio/projects/100k-texas-vs-california/output/TEXAS_thumbnail_1280x720.png"
def fontfile(*p):
    for pat in p:
        h = [x for x in sorted(glob.glob(pat)) if not x.endswith(".woff")]
        if h: return h[0]
F_BIG = fontfile("/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
                 "/usr/share/fonts/truetype/montserrat/Montserrat-Bold.ttf")
F_TXT = fontfile("/usr/share/fonts/opentype/inter/Inter-Bold.otf")

img = Image.open(SRC).convert("RGB").resize((1280, 720), Image.LANCZOS)
arr = np.asarray(img).astype(np.float32)
# left + bottom gradients for text legibility (face at center-right stays clear)
gx = np.clip(0.32 + np.linspace(0, 1, 1280) * 1.05, 0.32, 1.0)[None, :]  # dark LEFT (text side), clear face at right
gy = 1.0 - 0.45 * (np.linspace(0, 1, 720)[:, None] ** 3)  # darker toward bottom (softens burned caption)
arr *= (gx * gy)[:, :, None]
img = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
d = ImageDraw.Draw(img)
def txt(s, size, y, color, fontpath=F_BIG, x=44):
    f = ImageFont.truetype(fontpath, size)
    d.text((x + 3, y + 3), s, font=f, fill=(0, 0, 0))
    d.text((x, y), s, font=f, fill=color)
    return f
txt("TEXAS vs", 66, 118, (255, 255, 255))
txt("CALIFORNIA", 66, 196, (255, 255, 255))
f = ImageFont.truetype(F_BIG, 54)
label = "$6,508 GAP!"
tw = d.textlength(label, font=f)
d.rounded_rectangle([44, 300, 44 + tw + 48, 388], radius=18, fill=(255, 176, 0))
d.text((68, 312), label, font=f, fill=(20, 14, 0))
f2 = ImageFont.truetype(F_TXT, 30)
d.text((46, 414), "SAME $100K SALARY", font=f2, fill=(255, 255, 255))
img.save(OUT)
print("saved", OUT)
