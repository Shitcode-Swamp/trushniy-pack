"""Worn helmets become laurel wreaths, drawn at 2x armor resolution (128x64; body armor upscaled pixel-for-pixel).
Leaves angle back from a front medallion along a thin stem; ribbon knot at the back; face stays clear."""
import os, sys, glob
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import model as R

PACK, PREV, REF = sys.argv[1:4]
A = os.path.join(PACK, "assets", "minecraft", "textures")
S = 2                                                     # resolution multiplier
def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]

def palette(a):
    head = a[0:16, 0:32].reshape(-1, 4); px = head[head[:, 3] > 0][:, :3]
    u = sorted({tuple(int(v) for v in p) for p in px}, key=lum) or [(128, 128, 128)]
    pick = lambda f: u[min(len(u) - 1, int(round(f * (len(u) - 1))))]
    return {"k": pick(0.0), "d": pick(0.25), "m": pick(0.55), "l": pick(0.8), "h": pick(0.95)}

# leaf sprites, (dx along the growth direction, dy rows relative to the stem; negative = up)
UP = {(0, -1): "d", (1, -1): "m", (1, -2): "l", (2, -2): "h"}          # short leaves: 2 rows tall
DN = {(0, 1): "d", (1, 1): "m", (1, 2): "d"}
STEM = 5                                                  # stem row inside the 16-px side strip (head row 2.5)
FRONT_C, BACK_C = 24, 56                                  # centre x of the front and back faces at 2x

import math
def path(x):
    d = abs(((x - FRONT_C + 32) % 64) - 32) / 32.0           # 0 front .. 1 back
    return int(round(4 + 3 * (1 - math.cos(math.pi * d)) / 2 + 0.6 * math.sin(2 * math.pi * x / 21)))
def wreath_layer(p):
    W = np.zeros((32 * S, 64 * S, 4), np.uint8)
    def put(x, y, ch):
        x %= 64
        if 0 <= y < 16:
            W[8 * S + y, x, :3] = p[ch]; W[8 * S + y, x, 3] = 255
    prev = None
    for x in range(64):                                   # thin stem following the curve
        y = path(x); put(x, y, "k" if x % 5 else "d")
        if prev is not None and abs(y - prev) > 1: put(x, (y + prev) // 2, "k")
        prev = y
    for side in (+1, -1):                                 # leaves grow from the front towards the back on both sides
        for step in range(3, 30, 4):
            base = FRONT_C + side * step - (1 if side < 0 else 0)
            for (dx, dy), ch in UP.items():
                x = base + side * dx; put(x, path(x) + dy, ch)
            for (dx, dy), ch in DN.items():
                x = (base + side * (dx + 2)) % 64
                if 16 <= x < 32 and path(x) + dy >= 8: continue  # keep the eyes clear on the front face
                put(x, path(x) + dy, ch)
    for (dx, dy, ch) in [(-1, -2, "l"), (0, -2, "h"), (-2, -1, "m"), (-1, -1, "h"), (0, -1, "l"), (1, -1, "m"),
                         (-2, 0, "d"), (-1, 0, "m"), (0, 0, "m"), (1, 0, "d"), (-1, 1, "d"), (0, 1, "d")]:
        put(FRONT_C + dx, path(FRONT_C) + dy, ch)         # front medallion
    for (dx, dy, ch) in [(-1, 0, "m"), (0, 0, "l"), (-1, 1, "d"), (0, 1, "m"), (-2, 2, "m"), (1, 2, "m"),
                         (-2, 3, "d"), (1, 3, "d"), (-3, 4, "d"), (2, 4, "d")]:
        put(BACK_C + dx, path(BACK_C) + dy, ch)           # knot + ribbon tails at the back
    return W

def build(src, dst, blank=False):
    a = np.array(Image.open(src).convert("RGBA"))
    p = palette(a)
    big = np.array(Image.fromarray(a, "RGBA").resize((a.shape[1] * S, a.shape[0] * S), Image.NEAREST))
    big[0:16 * S, 0:64 * S, 3] = 0                        # remove the vanilla helmet
    if not blank:
        w = wreath_layer(p); m = w[..., 3] > 0; big[m] = w[m]
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.fromarray(big, "RGBA").save(dst)
    return big

H = os.path.join(A, "entity", "equipment", "humanoid")
out = {}
for m in ["leather", "chainmail", "iron", "gold", "diamond", "netherite", "copper", "turtle_scute"]:
    out[m] = build(os.path.join(REF, m + ".png"), os.path.join(H, m + ".png"))
build(os.path.join(REF, "leather_overlay.png"), os.path.join(H, "leather_overlay.png"), blank=True)
for tpath in sorted(glob.glob(os.path.join(REF, "trims", "*.png"))):       # trims: helmet part hidden
    a = np.array(Image.open(tpath).convert("RGBA")); a[0:16, 0:64, 3] = 0
    d = os.path.join(A, "trims", "entity", "humanoid"); os.makedirs(d, exist_ok=True)
    Image.fromarray(a, "RGBA").save(os.path.join(d, os.path.basename(tpath)))

# ---------------------------------------------------------------- preview on Steve
skin = np.array(Image.open(os.path.join(REF, "steve.png")).convert("RGBA")).astype(np.float32)
def head_box(lo, hi, tw, th, tex, k=1):
    ku, kv = 16 / tw * k, 16 / th * k
    r = lambda x1, y1, x2, y2: [x1 * ku, y1 * kv, x2 * ku, y2 * kv]
    return {"from": [lo] * 3, "to": [hi] * 3, "faces": {
        "up": {"uv": r(8, 0, 16, 8), "texture": tex}, "south": {"uv": r(8, 8, 16, 16), "texture": tex},
        "west": {"uv": r(16, 8, 24, 16), "texture": tex}, "east": {"uv": r(0, 8, 8, 16), "texture": tex},
        "north": {"uv": r(24, 8, 32, 16), "texture": tex}}}
show = ["gold", "leather", "turtle_scute", "chainmail", "copper", "iron", "diamond", "netherite"]
sheet = Image.new("RGBA", (4 * 180, 2 * 190 + 330), (214, 178, 96, 255)); d = ImageDraw.Draw(sheet)
def head(m, rot, size):
    h = out[m].astype(np.float32)
    if m == "leather": h[..., :3] = h[..., :3] * np.array([0.63, 0.40, 0.25])
    return R.render([head_box(4, 12, 64, 64, "#skin"), head_box(3, 13, 128, 64, "#helm", k=S)],
                    {"skin": skin, "helm": h}, {"rotation": rot, "scale": [0.95] * 3}, size=size)
for i, m in enumerate(show):
    x, y = (i % 4) * 180, (i // 4) * 190
    sheet.alpha_composite(Image.fromarray(head(m, [14, 28, 0], 170).astype(np.uint8), "RGBA"), (x + 5, y + 16))
    d.text((x + 10, y + 2), m.replace("_scute", " shell"), fill=(60, 40, 10))
for j, (m, rot) in enumerate((("gold", [10, 20, 0]), ("gold", [10, 160, 0]), ("iron", [10, 60, 0]))):
    sheet.alpha_composite(Image.fromarray(head(m, rot, 300).astype(np.uint8), "RGBA"), (j * 240 - 20, 2 * 190 + 20))
d.text((10, 2 * 190 + 4), "close-ups: gold front, gold back (knot), iron side", fill=(60, 40, 10))
sheet.convert("RGB").save(os.path.join(PREV, "wreath_tmp.png"))
print("ok", out["gold"].shape)
