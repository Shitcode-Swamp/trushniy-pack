"""Beetroot soup -> borsch: vanilla wooden bowl (3D, whole pixels), deep red soup, smetana dollop, dill."""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import model as R

OUT, PREV = sys.argv[1], sys.argv[2]
A = os.path.join(OUT, "assets", "minecraft")
TD = os.path.join(A, "textures", "item", "borsch"); os.makedirs(TD, exist_ok=True)

WOOD = [(31, 21, 2), (48, 33, 9), (63, 43, 11), (83, 57, 9), (113, 79, 15), (140, 100, 28)]   # vanilla bowl
SOUP = [(96, 14, 22), (132, 22, 30), (156, 26, 40), (184, 42, 48)]
FAT = (214, 92, 58)
SM = [(224, 211, 184), (246, 232, 203), (255, 253, 254)]
DILL = [(62, 124, 36), (98, 168, 50)]
h = lambda x, y, m: (x * 73 + y * 151 + x * y * 7) % m

def tex(fn):
    a = np.zeros((16, 16, 4), np.uint8); a[..., 3] = 255
    for y in range(16):
        for x in range(16): a[y, x, :3] = fn(x, y)
    return a
def save(a, n): Image.fromarray(a, "RGBA").save(os.path.join(TD, n + ".png"))

def wood(x, y):            # side: horizontal bands like the vanilla bowl, lighter at the rim
    c = WOOD[3] if h(x, y, 4) else WOOD[2]
    if y <= 6: c = WOOD[4] if h(x, y, 3) else WOOD[3]     # upper rows = rim/upper wall
    if y == 5: c = WOOD[5] if h(x, y, 5) else WOOD[4]
    if y >= 15: c = WOOD[1]
    return c
def rim(x, y): return WOOD[5] if h(x, y, 4) else WOOD[4]
def soup(x, y):
    c = SOUP[2] if h(x, y, 5) else SOUP[1]
    if h(x, y, 13) == 0: c = SOUP[3]
    if h(x + 5, y, 29) == 0: c = FAT                         # little fat glints
    if h(x, y + 2, 19) == 0: c = DILL[(x + y) % 2]           # dill
    return c
PINK = (232, 168, 176)
def smetana(x, y):
    # top face uses block coords: splash spans x 5..10, z 6..10
    inside = 5 <= x <= 9 and 6 <= y <= 9 and not ((x in (5, 9)) and (y in (6, 9)))
    edge = inside and (x in (5, 9) or y in (6, 9) or (x in (6, 8) and y in (6, 9)))
    c = SM[1] if (x * 5 + y) % 7 == 0 else SM[2]
    if (x, y) in ((6, 6), (9, 7), (5, 8), (8, 9)): c = PINK         # where it melts into the borsch
    if (x, y) == (7, 7): c = DILL[1]                            # one dill sprig
    if (x, y) == (8, 7): c = DILL[0]
    return c
def base(x, y): return WOOD[1] if h(x, y, 3) else WOOD[0]
for n, f in (("wood", wood), ("rim", rim), ("soup", soup), ("smetana", smetana), ("base", base)):
    save(tex(f), n)

def auto(face, f, t):
    x1, y1, z1 = f; x2, y2, z2 = t
    return {"north": [16 - x2, 16 - y2, 16 - x1, 16 - y1], "south": [x1, 16 - y2, x2, 16 - y1],
            "east": [16 - z2, 16 - y2, 16 - z1, 16 - y1], "west": [z1, 16 - y2, z2, 16 - y1],
            "up": [x1, z1, x2, z2], "down": [x1, 16 - z2, x2, 16 - z1]}[face]
Y0 = 5   # lift the bowl so it sits centred like a block item
def box(f, t, side, up=None, down=None, skip=()):
    f = (f[0], f[1] + Y0, f[2]); t = (t[0], t[1] + Y0, t[2])
    faces = {}
    for fc in ("north", "south", "east", "west", "up", "down"):
        if fc in skip: continue
        tx = {"up": up or side, "down": down or side}.get(fc, side)
        uv = auto(fc, (f[0], f[1] - Y0, f[2]), (t[0], t[1] - Y0, t[2]))   # uv from unlifted coords
        faces[fc] = {"uv": uv, "texture": "#" + tx}
    return {"from": list(f), "to": list(t), "faces": faces}

def circle(d):   # pixel circle boxes for even diameters, centred on 8
    r = d // 2
    if d >= 10: return [(8 - r, 8 + r, 8 - r + 2, 8 + r - 2), (8 - r + 2, 8 + r - 2, 8 - r, 8 + r), (8 - r + 1, 8 + r - 1, 8 - r + 1, 8 + r - 1)]
    return [(8 - r, 8 + r, 8 - r + 1, 8 + r - 1), (8 - r + 1, 8 + r - 1, 8 - r, 8 + r)]

els = []
for (xa, xb, za, zb) in circle(6):  els.append(box((xa, 0, za), (xb, 1, zb), "wood", down="base"))     # foot
for (xa, xb, za, zb) in circle(10): els.append(box((xa, 1, za), (xb, 2, zb), "wood", down="base"))     # lower wall
for (xa, xb, za, zb) in circle(12): els.append(box((xa, 2, za), (xb, 4, zb), "wood", up="soup", down="base"))  # wall + soup
# rim ring (1 px) around the 12-wide circle, one pixel above the soup
grid = np.zeros((16, 16), bool)
for (xa, xb, za, zb) in circle(12): grid[za:zb, xa:xb] = True
ring = grid & ~(np.roll(grid, 1, 0) & np.roll(grid, -1, 0) & np.roll(grid, 1, 1) & np.roll(grid, -1, 1))
for z in range(16):
    x = 0
    while x < 16:
        if ring[z, x]:
            x1 = x
            while x < 16 and ring[z, x]: x += 1
            els.append(box((x1, 4, z), (x, 5, z + 1), "wood", up="rim", skip=("down",)))
        else: x += 1
# smetana: a flat, rounded splash (1 px), no peak
SPL = [".XXX.", "XXXXX", "XXXXX", ".XXX."]
for j, row in enumerate(SPL):
    xs = [i for i, ch in enumerate(row) if ch == "X"]
    els.append(box((5 + xs[0], 4, 6 + j), (5 + xs[-1] + 1, 5, 7 + j), "smetana", skip=("down",)))
# dill sprig on the smetana
els.append(box((8, 5, 8), (9, 5.01, 9), "soup", skip=("down", "north", "south", "east", "west")))
els.pop()   # (kept geometry whole-pixel only)

model = {"parent": "minecraft:block/block", "textures": {k: "minecraft:item/borsch/" + k for k in ("wood", "rim", "soup", "smetana", "base")},
         "display": {"gui": {"rotation": [35, 225, 0], "translation": [0, 1.5, 0], "scale": [1.0, 1.0, 1.0]},
                     "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.45, 0.45, 0.45]},
                     "fixed": {"rotation": [-90, 0, 0], "translation": [0, 0, -1], "scale": [0.7, 0.7, 0.7]}},
         "elements": els}
model["textures"]["particle"] = "minecraft:item/borsch/soup"
json.dump(model, open(os.path.join(A, "models", "item", "borsch.json"), "w"), indent=1)
json.dump({"model": {"type": "minecraft:model", "model": "minecraft:item/borsch"}},
          open(os.path.join(A, "items", "beetroot_soup.json"), "w"), indent=2)

# names
names = {"en_us": "Borsch", "en_gb": "Borsch", "uk_ua": "Борщ", "ru_ru": "Борщ"}
for lang, n in names.items():
    p = os.path.join(A, "lang", lang + ".json")
    d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    d["item.minecraft.beetroot_soup"] = n
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

texs = {k: np.array(Image.open(os.path.join(TD, k + ".png")).convert("RGBA")).astype(np.float32) for k in ("wood", "rim", "soup", "smetana", "base")}
ims = [R.render(els, texs, model["display"]["gui"], size=360), R.render(els, texs, {"rotation": [60, 200, 0], "scale": [0.9] * 3}, size=360),
       R.render(els, texs, model["display"]["gui"], size=48)]
sheet = Image.new("RGBA", (360 * 2 + 80, 360), (70, 90, 110, 255))
for i, im in enumerate(ims[:2]): sheet.alpha_composite(Image.fromarray(im.astype(np.uint8), "RGBA"), (360 * i, 0))
slot = Image.new("RGBA", (56, 56), (139, 139, 139, 255)); slot.alpha_composite(Image.fromarray(ims[2].astype(np.uint8), "RGBA"), (4, 4))
sheet.alpha_composite(slot, (732, 150))
sheet.convert("RGB").save(os.path.join(PREV, "Borsch preview.png"))
print("ok", len(els))
