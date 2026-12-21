"""Blocky sample scene for previewing the viewfinder."""
import sys
import numpy as np
from PIL import Image, ImageDraw

W, H = 1920, 1080
rng = np.random.default_rng(1)
img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(120 + 80 * t), int(170 + 50 * t), int(240 - 10 * t)))
d.rectangle([1380, 160, 1500, 280], fill=(255, 245, 190))
for cx, cy in [(300, 200), (900, 140), (1600, 330)]:
    for i in range(5):
        d.rectangle([cx + i * 50, cy + (i % 2) * 20, cx + i * 50 + 90, cy + 50 + (i % 2) * 20], fill=(250, 250, 252))
B = 40
# far hills
for x in range(0, W, B):
    h = int(560 + 60 * np.sin(x / 260) + 30 * np.sin(x / 90))
    h -= h % B
    d.rectangle([x, h, x + B, H], fill=(95, 135, 95))
# near terrain
for x in range(0, W, B):
    h = int(700 + 70 * np.sin(x / 330 + 1) + 25 * np.sin(x / 120))
    h -= h % B
    for y in range(h, H, B):
        if y == h:
            c = (92 + rng.integers(-8, 8), 160 + rng.integers(-10, 10), 62)
        else:
            c = (134 + rng.integers(-10, 10), 96 + rng.integers(-8, 8), 67)
        d.rectangle([x, y, x + B - 1, y + B - 1], fill=c)
# tree
tx, ty = 1040, 640
d.rectangle([tx, ty - 200, tx + B - 1, ty], fill=(102, 81, 51))
for dx in range(-3, 4):
    for dy in range(-6, -2):
        if abs(dx) + abs(dy + 4) < 5:
            d.rectangle([tx + dx * B, ty + dy * B, tx + dx * B + B - 1, ty + dy * B + B - 1],
                        fill=(50 + rng.integers(0, 20), 120 + rng.integers(0, 25), 40))
img.save(sys.argv[1])
