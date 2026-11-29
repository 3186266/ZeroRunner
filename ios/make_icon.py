#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 ZeroRunner 的 1024x1024 AppIcon PNG(白色汽车 + 品牌绿渐变圆角方块)。"""
import os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), "ZeroRunner", "Assets.xcassets",
                   "AppIcon.appiconset", "AppIcon.png")
SIZE = 1024

# 品牌绿渐变(绿 -> 深绿)
TOP = (0, 190, 120)
BOTTOM = (0, 120, 76)

img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
px = img.load()
rad = 220  # 圆角半径(视觉)
for y in range(SIZE):
    t = y / (SIZE - 1)
    r, g, b = (int(TOP[i] + (BOTTOM[i] - TOP[i]) * t) for i in range(3))
    for x in range(SIZE):
        # 圆角方块遮罩
        if (x < rad and y < rad and (x - rad) ** 2 + (y - rad) ** 2 > rad * rad) or \
           (x > SIZE - rad and y < rad and (x - (SIZE - rad)) ** 2 + (y - rad) ** 2 > rad * rad) or \
           (x < rad and y > SIZE - rad and (x - rad) ** 2 + (y - (SIZE - rad)) ** 2 > rad * rad) or \
           (x > SIZE - rad and y > SIZE - rad and (x - (SIZE - rad)) ** 2 + (y - (SIZE - rad)) ** 2 > rad * rad):
            continue
        px[x, y] = (r, g, b, 255)

d = ImageDraw.Draw(img, "RGBA")
# 车身(白, 圆角矩形)
body = (196, 224, 255, 255)  # 半透明白, 观感干净
d.rounded_rectangle([430, 640, 794, 800], radius=46, fill=body)
# 车顶(挡风玻璃)
d.rounded_rectangle([512, 520, 706, 660], radius=38, fill=body)
# 卧室/尾箱分界
d.rectangle([706, 660, 794, 800], fill=body)
# 车轮 4 个
for cx, cy in [(520, 790), (774, 790), (520, 856), (774, 856)]:
    d.ellipse([cx - 42, cy - 42, cx + 42, cy + 42], fill=(255, 255, 255, 235))
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(20, 110, 80, 255))

img.convert("RGBA").save(OUT, "PNG")
print("写入:", OUT, os.path.getsize(OUT), "bytes")

# 校验尺寸
with Image.open(OUT) as im:
    print("PNG 尺寸:", im.size, "mode:", im.mode)
