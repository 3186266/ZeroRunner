#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 ZeroRunner AppIcon 全套尺寸：品牌绿渐变 + 居中白色车形。
输出到 AppIcon.appiconset/ 下各尺寸 PNG，并生成 Contents.json；
另在 ZeroRunner/AppIcon.png 放 180px 兜底图(CFBundleIconFile)。
"""
import os, json
from PIL import Image, ImageDraw

HERE = os.path.dirname(__file__)
SET = os.path.join(HERE, "ZeroRunner", "Assets.xcassets", "AppIcon.appiconset")
FALLBACK = os.path.join(HERE, "ZeroRunner", "AppIcon.png")
BASE = 1024

TOP = (18, 205, 130)
BOTTOM = (0, 118, 78)

def draw_base():
    img = Image.new("RGBA", (BASE, BASE), (0, 0, 0, 0))
    px = img.load()
    rad = 224
    for y in range(BASE):
        t = y / (BASE - 1)
        r, g, b = (int(TOP[i] + (BOTTOM[i] - TOP[i]) * t) for i in range(3))
        for x in range(BASE):
            if (x < rad and y < rad and (x-rad)**2 + (y-rad)**2 > rad*rad) or \
               (x > BASE-rad and y < rad and (x-(BASE-rad))**2 + (y-rad)**2 > rad*rad) or \
               (x < rad and y > BASE-rad and (x-rad)**2 + (y-(BASE-rad))**2 > rad*rad) or \
               (x > BASE-rad and y > BASE-rad and (x-(BASE-rad))**2 + (y-(BASE-rad))**2 > rad*rad):
                continue
            px[x, y] = (r, g, b, 255)
    d = ImageDraw.Draw(img, "RGBA")
    white = (255, 255, 255, 255)
    d.rounded_rectangle([250, 470, 790, 660], radius=44, fill=white)
    d.rounded_rectangle([330, 350, 690, 495], radius=40, fill=white)
    d.rounded_rectangle([370, 382, 648, 468], radius=24,
                        fill=(int(TOP[0]*0.75), int(TOP[1]*0.75), int(TOP[2]*0.75), 255))
    d.rectangle([505, 382, 520, 468], fill=white)
    for cx in (370, 672):
        d.ellipse([cx-62, 620, cx+62, 744], fill=white)
        d.ellipse([cx-28, 654, cx+28, 710], fill=(0, 118, 78, 255))
    return img

master = draw_base()

# (idiom, size, scale, 像素) -> 文件名
specs = [
    ("iphone", "20x20",   "2x", 40),  ("iphone", "20x20",   "3x", 60),
    ("iphone", "29x29",   "2x", 58),  ("iphone", "29x29",   "3x", 87),
    ("iphone", "40x40",   "2x", 80),  ("iphone", "40x40",   "3x", 120),
    ("iphone", "60x60",   "2x", 120), ("iphone", "60x60",   "3x", 180),
    ("ipad",   "20x20",   "1x", 20),  ("ipad",   "20x20",   "2x", 40),
    ("ipad",   "29x29",   "1x", 29),  ("ipad",   "29x29",   "2x", 58),
    ("ipad",   "40x40",   "1x", 40),  ("ipad",   "40x40",   "2x", 80),
    ("ipad",   "76x76",   "1x", 76),  ("ipad",   "76x76",   "2x", 152),
    ("ipad",   "83.5x83.5", "2x", 167),
    ("ios-marketing", "1024x1024", "1x", 1024),
]

os.makedirs(SET, exist_ok=True)
images = []
for idiom, size, scale, px in specs:
    name = f"Icon-{idiom}-{size.replace('x','_')}-{scale}.png"
    master.resize((px, px), Image.LANCZOS).save(os.path.join(SET, name), "PNG")
    images.append({"filename": name, "idiom": idiom, "size": size, "scale": scale})

contents = {"images": images, "info": {"author": "xcode", "version": 1}}
with open(os.path.join(SET, "Contents.json"), "w", encoding="utf-8") as f:
    json.dump(contents, f, ensure_ascii=False, indent=2)

master.resize((180, 180), Image.LANCZOS).save(FALLBACK, "PNG")
print("生成", len(images), "个尺寸 + Contents.json + 兜底 180px")
print("appiconset:", SET)
print("fallback:", FALLBACK, os.path.getsize(FALLBACK), "bytes")
