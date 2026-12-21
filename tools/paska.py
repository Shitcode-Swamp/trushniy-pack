"""Cake -> Ukrainian paska: tall round golden bread, white icing dome with drips, sprinkles. All 7 bite stages."""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import model as R

OUT, PREV = sys.argv[1], sys.argv[2]
A = os.path.join(OUT, "assets", "minecraft")
TD = os.path.join(A, "textures", "block", "paska"); os.makedirs(TD, exist_ok=True)

CR = [(118, 74, 24), (150, 96, 32), (176, 118, 40), (198, 140, 52), (214, 160, 66)]   # crust (bread palette, a bit warmer)
IC = [(224, 211, 184), (246, 232, 203), (253, 244, 216), (255, 253, 254)]             # icing (vanilla cake whites)
CU = [(232, 204, 128), (244, 220, 150), (250, 232, 176)]                              # crumb
RAISIN = (90, 44, 26)
SPR = [(232, 53, 53), (250, 214, 60), (60, 110, 220), (90, 180, 60), (240, 115, 170), (255, 150, 40)]

def tex(fn):
    a = np.zeros((16, 16, 4), np.uint8); a[..., 3] = 255
    for y in range(16):
        for x in range(16): a[y, x, :3] = fn(x, y)
    return a
def save(a, n): Image.fromarray(a, "RGBA").save(os.path.join(TD, n + ".png"))
h = lambda x, y, m: (x * 73 + y * 151 + x * y * 7) % m

DRIP = [1, 3, 2, 0, 1, 2, 4, 1, 0, 2, 3, 1, 2, 0, 3, 1]   # icing drip length per column
def crust(x, y):
    c = CR[3] if h(x, y, 5) else CR[2]
    if h(x, y, 11) == 0: c = CR[4]
    if y == 15: c = CR[1]
    if y == 14 and h(x, y, 3) == 0: c = CR[2]
    return c
def side(x, y):
    if y < 8:                                                   # icing layers (rows 4..7)
        return IC[3] if y == 4 else (IC[2] if h(x, y, 4) else IC[1])
    if y - 8 < DRIP[x]:                                        # drips running down the crust
        return IC[2] if y - 8 < DRIP[x] - 1 else IC[1]
    return crust(x, y)
def top(x, y):
    c = IC[3] if h(x, y, 6) else IC[2]
    k = h(x, y, 9)
    if k == 0: c = SPR[(x * 5 + y * 3 + (x * y) % 4) % len(SPR)]
    return c
def inner(x, y):
    if y < 8: return IC[2] if y > 4 else IC[3]
    if y == 15: return CR[1]
    c = CU[1] if h(x, y, 4) else CU[0]
    if h(x, y, 7) == 0: c = CU[2]
    if h(x + 3, y, 13) == 0: c = RAISIN
    return c
def bottom(x, y): return CR[1] if h(x, y, 4) else CR[0]

for n, f in (("side", side), ("top", top), ("inner", inner), ("bottom", bottom)):
    save(tex(f), n)

def auto(face, f, t):
    x1, y1, z1 = f; x2, y2, z2 = t
    uv = {"north": [16 - x2, 16 - y2, 16 - x1, 16 - y1], "south": [x1, 16 - y2, x2, 16 - y1],
          "east": [16 - z2, 16 - y2, 16 - z1, 16 - y1], "west": [z1, 16 - y2, z2, 16 - y1],
          "up": [x1, z1, x2, z2], "down": [x1, 16 - z2, x2, 16 - z1]}[face]
    return uv

# round layers (pixel circles), whole pixels
LAYERS = [
    (0, 8, [(2, 14, 4, 12), (4, 12, 2, 14), (3, 13, 3, 13)]),     # bread body, 12 wide
    (8, 10, [(2, 14, 4, 12), (4, 12, 2, 14), (3, 13, 3, 13)]),    # icing band
    (10, 11, [(3, 13, 5, 11), (5, 11, 3, 13), (4, 12, 4, 12)]),   # dome
    (11, 12, [(5, 11, 6, 10), (6, 10, 5, 11)]),                   # top of the dome
]
CUTS = [2, 4, 5, 7, 9, 10, 12]    # west edge after each bite (vanilla eats from the west too)

def model_for(bites):
    cut = CUTS[bites]; els = []
    for (y0, y1, boxes) in LAYERS:
        for (xa, xb, za, zb) in boxes:
            nx = max(xa, cut)
            if nx >= xb: continue
            f, t = (nx, y0, za), (xb, y1, zb)
            faces = {}
            for fc in ("north", "south", "east", "west", "up", "down"):
                if fc == "down" and y0 > 0: continue
                tx = {"up": "top", "down": "bottom"}.get(fc, "side")
                if fc == "west" and nx > xa: tx = "inner"
                d = {"uv": auto(fc, f, t), "texture": "#" + tx}
                if fc == "down": d["cullface"] = "down"
                faces[fc] = d
            els.append({"from": list(f), "to": list(t), "faces": faces})
    return els

TEX = {k: "minecraft:block/paska/" + k for k in ("side", "top", "inner", "bottom")}
TEX["particle"] = TEX["side"]
MD = os.path.join(A, "models", "block"); os.makedirs(MD, exist_ok=True)
for b in range(7):
    json.dump({"parent": "minecraft:block/block", "textures": TEX, "elements": model_for(b)},
              open(os.path.join(MD, f"paska_bites{b}.json"), "w"), indent=1)
os.makedirs(os.path.join(A, "blockstates"), exist_ok=True)
json.dump({"variants": {f"bites={b}": {"model": f"minecraft:block/paska_bites{b}"} for b in range(7)}},
          open(os.path.join(A, "blockstates", "cake.json"), "w"), indent=2)
json.dump({"model": {"type": "minecraft:model", "model": "minecraft:block/paska_bites0"}},
          open(os.path.join(A, "items", "cake.json"), "w"), indent=2)

texs = {k: np.array(Image.open(os.path.join(TD, k + ".png")).convert("RGBA")).astype(np.float32) for k in ("side", "top", "inner", "bottom")}
view = {"rotation": [30, 225, 0], "scale": [0.9] * 3}
view2 = {"rotation": [25, 135, 0], "scale": [0.9] * 3}
ims = [R.render(model_for(0), texs, view, size=360), R.render(model_for(0), texs, view2, size=360),
       R.render(model_for(2), texs, view2, size=360), R.render(model_for(5), texs, view2, size=360)]
sheet = Image.new("RGBA", (360 * 4, 360), (70, 90, 110, 255))
for i, im in enumerate(ims): sheet.alpha_composite(Image.fromarray(im.astype(np.uint8), "RGBA"), (360 * i, 0))
sheet.convert("RGB").save(os.path.join(PREV, "Paska preview.png"))
print("ok")
