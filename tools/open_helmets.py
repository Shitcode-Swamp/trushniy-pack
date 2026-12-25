"""Open-frame helmets: keep only a rim round the top, a 2-px brow band and a nose guard, so the skin's head shows.
Applied to every humanoid equipment texture (helmet part only) and to the 18 trim patterns' helmet part."""
import os, sys, glob
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import model as R

PACK, PREV, REF = sys.argv[1:4]
A = os.path.join(PACK, "assets", "minecraft", "textures")

def keep_mask():
    """True where helmet pixels stay. Head box UV at (0,0), size 8: top (8..16,0..8), sides rows 8..16."""
    m = np.zeros((16, 64), bool)
    for x in range(8, 16):
        for y in range(0, 8):
            if x in (8, 15) or y in (0, 7): m[y, x] = True          # rim round the top
    for x in range(0, 32):
        for y in (8, 9): m[y, x] = True                              # brow band on all four sides
    for x in (11, 12):
        for y in (10, 11, 12): m[y, x] = True                        # nose guard on the front face
    return m
KEEP = keep_mask()

def open_up(src, dst):
    im = Image.open(src).convert("RGBA"); a = np.array(im)
    region = a[0:16, 0:64]
    region[~KEEP, 3] = 0
    a[0:16, 0:64] = region
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.fromarray(a, "RGBA").save(dst)
    return a

MATS = ["leather", "leather_overlay", "chainmail", "iron", "gold", "diamond", "netherite", "copper", "turtle_scute"]
out = {}
for m in MATS:
    out[m] = open_up(os.path.join(REF, m + ".png"), os.path.join(A, "entity", "equipment", "humanoid", m + ".png"))
trims = sorted(glob.glob(os.path.join(REF, "trims", "*.png")))
for t in trims:
    open_up(t, os.path.join(A, "trims", "entity", "humanoid", os.path.basename(t)))
print("helmets:", len(MATS), "trims:", len(trims))

# ---------------------------------------------------------------- preview on Steve's head
skin = np.array(Image.open(os.path.join(REF, "steve.png")).convert("RGBA")).astype(np.float32)
def head_box(lo, hi, tw, th, tex):
    ku, kv = 16 / tw, 16 / th
    r = lambda x1, y1, x2, y2: [x1 * ku, y1 * kv, x2 * ku, y2 * kv]
    return {"from": [lo] * 3, "to": [hi] * 3, "faces": {
        "up": {"uv": r(8, 0, 16, 8), "texture": tex}, "south": {"uv": r(8, 8, 16, 16), "texture": tex},
        "west": {"uv": r(0, 8, 8, 16), "texture": tex}, "east": {"uv": r(16, 8, 24, 16), "texture": tex},
        "north": {"uv": r(24, 8, 32, 16), "texture": tex}}}
show = ["iron", "gold", "diamond", "netherite", "chainmail", "copper", "turtle_scute", "leather"]
sheet = Image.new("RGBA", (len(show) * 170 + 170, 200), (70, 90, 110, 255)); d = ImageDraw.Draw(sheet)
view = {"rotation": [20, 30, 0], "scale": [0.95] * 3}
plain = R.render([head_box(4, 12, 64, 64, "#skin")], {"skin": skin}, view, size=160)
sheet.alpha_composite(Image.fromarray(plain.astype(np.uint8), "RGBA"), (5, 20)); d.text((10, 4), "no helmet", fill=(240, 240, 240))
for i, m in enumerate(show):
    h = out[m].astype(np.float32)
    if m == "leather":   # show it dyed brown-ish like undyed leather
        h[..., :3] = h[..., :3] * np.array([0.63, 0.40, 0.25])
    els = [head_box(4, 12, 64, 64, "#skin"), head_box(3, 13, 64, 32, "#helm")]
    im = R.render(els, {"skin": skin, "helm": h}, view, size=160)
    sheet.alpha_composite(Image.fromarray(im.astype(np.uint8), "RGBA"), (170 + i * 170 + 5, 20))
    d.text((170 + i * 170 + 10, 4), m.replace("_scute", " shell"), fill=(240, 240, 240))
sheet.convert("RGB").save(os.path.join(PREV, "Open helmets preview.png"))
