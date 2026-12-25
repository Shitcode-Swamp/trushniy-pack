"""Worn helmets become crowns: open top, pointed band on the upper part of the head, small gems on the front.
Each material keeps its own colours (sampled from its vanilla helmet). Trims are cleared on worn helmets."""
import os, sys, glob
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import model as R

PACK, PREV, REF = sys.argv[1:4]
A = os.path.join(PACK, "assets", "minecraft", "textures")
def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]

# 8-px crown for one side face, top row first (face rows 0..2 = top of the head)
CROWN = ["X..XX..X",
         "XX.XX.XX",
         "BBBBBBBB"]
GEMS = {("front", 3): (200, 30, 40), ("front", 1): (40, 90, 220), ("front", 6): (40, 90, 220),
        ("left", 3): (40, 170, 60), ("right", 4): (40, 170, 60), ("back", 3): (200, 30, 40)}
FACES = {"right": 0, "front": 8, "left": 16, "back": 24}       # x offset of each side face (rows 8..16)

def crownify(src, dst, gems=True, blank=False):
    a = np.array(Image.open(src).convert("RGBA"))
    head = a[0:16, 0:32].reshape(-1, 4); px = head[head[:, 3] > 0][:, :3]
    tones = sorted({tuple(int(v) for v in p) for p in px}, key=lum) if len(px) else [(128, 128, 128)]
    t = [tones[i] for i in np.linspace(0, len(tones) - 1, 4).round().astype(int)]   # dark .. light
    a[0:16, 0:64, 3] = 0                                         # clear the whole helmet part
    if not blank:
        for face, x0 in FACES.items():
            for r, row in enumerate(CROWN):
                for i, ch in enumerate(row):
                    if ch == ".": continue
                    c = t[3] if r == 0 else (t[2] if ch == "X" else t[1])     # lit tips, mid points, shaded band
                    if ch == "B" and i in (0, 7): c = t[0]                    # darker corners
                    if gems and ch == "B" and (face, i) in GEMS: c = GEMS[(face, i)]
                    a[8 + r, x0 + i, :3] = c; a[8 + r, x0 + i, 3] = 255
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.fromarray(a, "RGBA").save(dst)
    return a

H = os.path.join(A, "entity", "equipment", "humanoid")
out = {}
for m in ["chainmail", "iron", "gold", "diamond", "netherite", "copper", "turtle_scute"]:
    out[m] = crownify(os.path.join(REF, m + ".png"), os.path.join(H, m + ".png"))
out["leather"] = crownify(os.path.join(REF, "leather.png"), os.path.join(H, "leather.png"), gems=False)   # dyeable band
crownify(os.path.join(REF, "leather_overlay.png"), os.path.join(H, "leather_overlay.png"), blank=True)
for tpath in sorted(glob.glob(os.path.join(REF, "trims", "*.png"))):                                      # no trim on crowns
    crownify(tpath, os.path.join(A, "trims", "entity", "humanoid", os.path.basename(tpath)), blank=True)

# ---------------------------------------------------------------- preview on Steve
skin = np.array(Image.open(os.path.join(REF, "steve.png")).convert("RGBA")).astype(np.float32)
def head_box(lo, hi, tw, th, tex):
    ku, kv = 16 / tw, 16 / th
    r = lambda x1, y1, x2, y2: [x1 * ku, y1 * kv, x2 * ku, y2 * kv]
    return {"from": [lo] * 3, "to": [hi] * 3, "faces": {
        "up": {"uv": r(8, 0, 16, 8), "texture": tex}, "south": {"uv": r(8, 8, 16, 16), "texture": tex},
        "west": {"uv": r(0, 8, 8, 16), "texture": tex}, "east": {"uv": r(16, 8, 24, 16), "texture": tex},
        "north": {"uv": r(24, 8, 32, 16), "texture": tex}}}
show = ["gold", "iron", "diamond", "netherite", "chainmail", "copper", "turtle_scute", "leather"]
sheet = Image.new("RGBA", (len(show) * 170, 200), (70, 90, 110, 255)); d = ImageDraw.Draw(sheet)
view = {"rotation": [18, 30, 0], "scale": [0.95] * 3}
for i, m in enumerate(show):
    h = out[m].astype(np.float32)
    if m == "leather": h[..., :3] = h[..., :3] * np.array([0.63, 0.40, 0.25])
    im = R.render([head_box(4, 12, 64, 64, "#skin"), head_box(3, 13, 64, 32, "#helm")], {"skin": skin, "helm": h}, view, size=160)
    sheet.alpha_composite(Image.fromarray(im.astype(np.uint8), "RGBA"), (i * 170 + 5, 22))
    d.text((i * 170 + 10, 4), m.replace("_scute", " shell"), fill=(240, 240, 240))
sheet.convert("RGB").save(os.path.join(PREV, "Open helmets preview.png"))
print("ok")
