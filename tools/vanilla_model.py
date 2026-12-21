"""Vanilla-style camera: 5 chunky elements, one 32x32 pixel-art texture (1 texel = 1 model pixel),
copper + amethyst palette borrowed from the spyglass."""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import model as R   # reuse the preview renderer

OUT, PREV = sys.argv[1], sys.argv[2]
A = os.path.join(OUT, "assets", "minecraft")

# ---------------------------------------------------------------- palette
C = {
    "k0": (24, 22, 27), "k1": (33, 31, 37), "k2": (43, 41, 48), "k3": (56, 54, 62),     # dark body
    "c0": (109, 52, 33), "c1": (156, 69, 41), "c2": (193, 90, 54), "c3": (231, 124, 86), "c4": (252, 153, 130),  # copper
    "a0": (63, 39, 112), "a1": (95, 59, 158), "a2": (141, 95, 207), "a3": (177, 131, 227), "a4": (224, 180, 255),
    "w": (252, 245, 255), "r0": (122, 26, 22), "r1": (176, 46, 38),
    "i0": (110, 110, 110), "i1": (165, 165, 165), "i2": (216, 216, 216),
    "o0": (120, 80, 20), "o1": (230, 170, 60),
}
T = np.zeros((32, 32, 4), np.uint8)

def px(x, y, c):
    T[y, x] = (*C[c], 255)

def rect(x, y, w, h, c):
    T[y:y + h, x:x + w] = (*C[c], 255)

def leather(x, y, w, h, seed):
    rng = np.random.default_rng(seed)
    for j in range(h):
        for i in range(w):
            r = rng.random()
            px(x + i, y + j, "k2" if r < 0.55 else ("k1" if r < 0.85 else "k3"))

def copper_band(x, y, w, h):
    rect(x, y, w, h, "c2")
    rect(x, y, w, 1, "c3")
    for i in range(0, w, 3):
        px(x + i, y, "c4")
    if h > 1:
        rect(x, y + h - 1, w, 1, "c1")

# --- body front 12x8 @ (0,0)
leather(0, 2, 12, 6, 1); copper_band(0, 0, 12, 2); rect(0, 7, 12, 1, "k0")
px(1, 2, "r1")                       # self-timer light
# --- body back 12x8 @ (12,0)
leather(12, 2, 12, 6, 2); copper_band(12, 0, 12, 2); rect(12, 7, 12, 1, "k0")
rect(14, 3, 3, 2, "k0"); px(15, 4, "o1"); px(14, 4, "o0")   # film window
# --- body side 4x8 @ (24,0)
leather(24, 2, 4, 6, 3); copper_band(24, 0, 4, 2); rect(24, 7, 4, 1, "k0")
px(25, 2, "i1"); px(26, 2, "i0")     # strap lug
# --- body top 12x4 @ (0,8)
rect(0, 8, 12, 4, "c2"); rect(0, 8, 12, 1, "c3"); rect(0, 11, 12, 1, "c1")
for i in (1, 5, 9): px(i, 9, "c4")
# --- body bottom 12x4 @ (12,8)
rect(12, 8, 12, 4, "k1"); px(14, 9, "i0"); px(20, 10, "i0")
# --- lens front 6x6 @ (0,12)
rect(0, 12, 6, 6, "c1")
for (i, j) in [(0, 0), (5, 0), (0, 5), (5, 5)]: px(i, 12 + j, "c0")
rect(1, 13, 4, 4, "a1")
rect(2, 14, 2, 2, "a0")
px(1, 13, "a4"); px(2, 13, "a3"); px(1, 14, "a3"); px(4, 16, "a2"); px(3, 14, "a2")
px(1, 13, "w")
# --- lens side 3x6 @ (6,12): front of the lens is the RIGHT column (flipped for west in uv)
rect(6, 12, 3, 6, "k2"); rect(6, 12, 1, 6, "k1"); rect(8, 12, 1, 6, "c2")
px(8, 12, "c3"); px(7, 14, "k3"); px(7, 16, "k3")
# --- lens top 6x3 @ (9,12): front of the lens is the TOP row
rect(9, 12, 6, 3, "k2"); rect(9, 12, 6, 1, "c2"); rect(9, 14, 6, 1, "k1")
px(10, 12, "c3"); px(11, 13, "k3"); px(13, 13, "k3")
# --- hump: front 4x2 @ (16,12), back 4x2 @ (20,12), top 4x3 @ (16,14), side 3x2 @ (20,14)
rect(16, 12, 4, 2, "c2"); rect(16, 12, 4, 1, "c3"); px(17, 13, "c1"); px(18, 13, "c1")
rect(20, 12, 4, 2, "k1"); px(21, 12, "a2"); px(22, 12, "a1"); px(21, 13, "a1"); px(22, 13, "a0")
rect(16, 14, 4, 3, "c2"); rect(16, 14, 4, 1, "c1"); px(17, 15, "c4"); px(18, 16, "c3")
rect(20, 14, 3, 2, "c2"); rect(20, 14, 3, 1, "c3")
# --- dial top 2x2 @ (24,12), dial side 2x1 @ (26,12), shutter button @ (28,12)
rect(24, 12, 2, 2, "i1"); px(24, 12, "i2"); px(25, 13, "i0")
px(26, 12, "i0"); px(27, 12, "i1")
px(28, 12, "r1"); px(29, 12, "r0")

TEXDIR = os.path.join(A, "textures", "item")
Image.fromarray(T, "RGBA").save(os.path.join(TEXDIR, "photo_camera.png"))

# ---------------------------------------------------------------- geometry
def uv(x, y, w, h, flip_u=False, flip_v=False):
    u1, v1, u2, v2 = x / 2, y / 2, (x + w) / 2, (y + h) / 2
    if flip_u: u1, u2 = u2, u1
    if flip_v: v1, v2 = v2, v1
    return [u1, v1, u2, v2]

def el(f, t, faces):
    return {"from": list(f), "to": list(t),
            "faces": {k: {"uv": v, "texture": "#cam"} for k, v in faces.items()}}

side_body = uv(24, 0, 4, 8)
els = [
    el((2, 2, 6), (14, 10, 10), {            # body
        "north": uv(0, 0, 12, 8), "south": uv(12, 0, 12, 8),
        "east": side_body, "west": side_body,
        "up": uv(0, 8, 12, 4), "down": uv(12, 8, 12, 4)}),
    el((5, 3, 3), (11, 9, 6), {              # lens
        "north": uv(0, 12, 6, 6),
        "east": uv(6, 12, 3, 6), "west": uv(6, 12, 3, 6, flip_u=True),
        "up": uv(9, 12, 6, 3), "down": uv(9, 12, 6, 3, flip_v=True)}),
    el((6, 10, 7), (10, 12, 10), {           # viewfinder hump
        "north": uv(16, 12, 4, 2), "south": uv(20, 12, 4, 2),
        "east": uv(20, 14, 3, 2), "west": uv(20, 14, 3, 2), "up": uv(16, 14, 4, 3)}),
    el((3, 10, 7), (5, 11, 9), {             # wind dial (left)
        "north": uv(26, 12, 2, 1), "south": uv(26, 12, 2, 1),
        "east": uv(26, 12, 2, 1), "west": uv(26, 12, 2, 1), "up": uv(24, 12, 2, 2)}),
    el((11, 10, 8), (12, 11, 9), {           # shutter button (right)
        "north": uv(28, 12, 1, 1), "south": uv(28, 12, 1, 1),
        "east": uv(29, 12, 1, 1), "west": uv(29, 12, 1, 1), "up": uv(28, 12, 1, 1)}),
]
# centre in the 16-unit cube (bounds x2..14, y2..12, z3..10)
SH = (0, 1, 1.5)
for e in els:
    e["from"] = [a + s for a, s in zip(e["from"], SH)]
    e["to"] = [a + s for a, s in zip(e["to"], SH)]

# HEAD context is what the "using" pose renders; vanilla spyglass eyepiece sits at (0,0,-7.2) there.
s_head = 0.9
E = np.array([8, 11, 10]) + np.array(SH) - 8
T_head = np.array([0, 0, -7.2]) - s_head * E
rr = lambda v: [round(float(x), 3) for x in v]
display = {
    "gui": {"rotation": [22, 207, 0], "translation": [0, 0, 0], "scale": [0.95, 0.95, 0.95]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.45, 0.45, 0.45]},
    "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.75, 0.75, 0.75]},
    "on_shelf": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.75, 0.75, 0.75]},
    "head": {"rotation": [0, 0, 0], "translation": rr(T_head), "scale": [s_head] * 3},
    "thirdperson_righthand": {"rotation": [80, 0, 0], "translation": [0, 2, 1], "scale": [0.5, 0.5, 0.5]},
    "thirdperson_lefthand": {"rotation": [80, 0, 0], "translation": [0, 2, 1], "scale": [0.5, 0.5, 0.5]},
    "firstperson_righthand": {"rotation": [-4, 12, 0], "translation": [1, 2.2, 0], "scale": [0.55, 0.55, 0.55]},
    "firstperson_lefthand": {"rotation": [-4, -12, 0], "translation": [-1, 2.2, 0], "scale": [0.55, 0.55, 0.55]},
}
model = {"textures": {"cam": "minecraft:item/photo_camera", "particle": "minecraft:item/photo_camera"},
         "gui_light": "side", "elements": els, "display": display}
with open(os.path.join(A, "models", "item", "photo_camera.json"), "w") as f:
    json.dump(model, f, indent=1)

# flat fallback icon in the same palette
icon = [
    "................",
    "................",
    "................",
    "......cccc......",
    "..ii..cCCc..r...",
    ".cCcCcCcCcCcCcc.",
    ".cccccccccccccc.",
    ".kkkkaaaaaakkkk.",
    ".kKkkaAAAaakkKk.",
    ".kkkkaAoooakkkk.",
    ".kkKkaooooakkkk.",
    ".kkkkaaaaaakkkk.",
    ".dddddddddddddd.",
    "................",
    "................",
    "................",
]
P = {".": None, "c": "c2", "C": "c3", "i": "i1", "r": "r1", "k": "k2", "K": "k3", "d": "k0",
     "a": "c1", "A": "a4", "o": "a1"}
I = np.zeros((16, 16, 4), np.uint8)
for y, row in enumerate(icon):
    for x, ch in enumerate(row):
        if P[ch]:
            I[y, x] = (*C[P[ch]], 255)
Image.fromarray(I, "RGBA").save(os.path.join(TEXDIR, "spyglass.png"))

# ---------------------------------------------------------------- previews
texs = {"cam": T.astype(np.float32)}
def shot(disp, size=512):
    return Image.fromarray(R.render(els, texs, disp, size=size).astype(np.uint8), "RGBA")
views = [display["gui"], {"rotation": [15, 150, 0], "scale": [0.95] * 3},
         {"rotation": [25, 35, 0], "scale": [0.95] * 3}, {"rotation": [0, 180, 0], "scale": [0.95] * 3}]
sheet = Image.new("RGBA", (512 * 4, 512), (70, 90, 110, 255))
for i, v in enumerate(views):
    sheet.alpha_composite(shot(v), (512 * i, 0))
sheet.save(os.path.join(PREV, "vanilla_sheet.png"))
shot(display["gui"], 48).save(os.path.join(PREV, "vanilla_slot48.png"))
icon_img = shot({"rotation": [22, 207, 0], "scale": [1.0] * 3}, 512)
bg = Image.new("RGBA", (512, 512), (95, 70, 140, 255))
bg.alpha_composite(icon_img)
bg.resize((128, 128), Image.NEAREST).save(os.path.join(OUT, "pack.png"))
print("ok", T_head)
