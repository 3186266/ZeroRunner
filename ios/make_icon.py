#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 ZeroRunner 的 AppIcon：品牌绿渐变 + 居中白色车形。
同时输出：
  1) Assets.xcassets/AppIcon.appiconset/AppIcon.png  (1024, asset catalog)
  2) ZeroRunner/AppIcon.png                          (180,  bundle 根目录兜底)
"""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(__file__)
ICONS = os.path.join(HERE, "ZeroRunner", "Assets.xcassets", "AppIcon.appiconset", "AppIcon.png")
FALLBACK = os.path.join(HERE, "ZeroRunner", "AppIcon.png")
SIZE = 1024

TOP = (18, 205, 130)
BOTTOM = (0, 118, 78)

img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
px = img.load()
rad = 224
for y in range(SIZE):
    t = y / (SIZE - 1)
    r, g, b = (int(TOP[i] + (BOTTOM[i] - TOP[i]) * t) for i in range(3))
    for x in range(SIZE):
        if (x < rad and y < rad and (x - rad) ** 2 + (y - rad) ** 2 > rad * rad) or \
           (x > SIZE - rad and y < rad and (x - (SIZE - rad)) ** 2 + (y - rad) ** 2 > rad * rad) or \
           (x < rad and y > SIZE - rad and (x - rad) ** 2 + (y - (SIZE - rad)) ** 2 > rad * rad) or \
           (x > SIZE - rad and y > SIZE - rad and (x - (SIZE - rad)) ** 2 + (y - (SIZE - rad)) ** 2 > rad * rad):
            continue
        px[x, y] = (r, g, b, 255)

d = ImageDraw.Draw(img, "RGBA")
white = (255, 255, 255, 255)
# 居中车身（侧视 SUV），整体放在画面中央
d.rounded_rectangle([250, 470, 790, 660], radius=44, fill=white)
# 车顶/驾驶舱
d.rounded_rectangle([330, 350, 690, 495], radius=40, fill=white)
# 车窗（挖出绿色，形成对比）
d.rounded_rectangle([370, 382, 648, 468], radius=24,
                    fill=(int(TOP[0]*0.75), int(TOP[1]*0.75), int(TOP[2]*0.75), 255))
d.rectangle([505, 382, 520, 468], fill=white)  # 中柱
# 车轮
for cx in (370, 672):
    d.ellipse([cx - 62, 620, cx + 62, 744], fill=white)
    d.ellipse([cx - 28, 654, cx + 28, 710], fill=(0, 118, 78, 255))

os.makedirs(os.path.dirname(ICONS), exist_ok=True)
img.save(ICONS, "PNG")
img.resize((180, 180), Image.LANCZOS).save(FALLBACK, "PNG")
print("catalog:", ICONS, os.path.getsize(ICONS), "bytes")
print("fallback:", FALLBACK, os.path.getsize(FALLBACK), "bytes")
