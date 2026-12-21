"""Raf coffee (honey bottle), Kyiv cake (pumpkin pie), Revo can (swiftness potions), instant noodles (suspicious stew).
Vanilla style: whole pixels (except vanilla-legal 22.5/45 rotations), 16x16 textures, 1 texel per pixel."""
import json, os, sys, copy
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import model as R

OUT, PREV = sys.argv[1], sys.argv[2]
A = os.path.join(OUT, "assets", "minecraft")
h = lambda x, y, m: (x * 73 + y * 151 + x * y * 7) % m

def tex(fn):
    a = np.zeros((16, 16, 4), np.uint8); a[..., 3] = 255
    for y in range(16):
        for x in range(16): a[y, x, :3] = fn(x, y)
    return a
def auto(face, f, t):
    x1, y1, z1 = f; x2, y2, z2 = t
    uv = {"north": [16 - x2, 16 - y2, 16 - x1, 16 - y1], "south": [x1, 16 - y2, x2, 16 - y1],
          "east": [16 - z2, 16 - y2, 16 - z1, 16 - y1], "west": [z1, 16 - y2, z2, 16 - y1],
          "up": [x1, z1, x2, z2], "down": [x1, 16 - z2, x2, 16 - z1]}[face]
    return [min(16, max(0, v)) for v in uv]
def box(f, t, side, up=None, down=None, skip=(), lift=0, rot=None, uvs=None):
    F = (f[0], f[1] + lift, f[2]); T = (t[0], t[1] + lift, t[2])
    faces = {}
    for fc in ("north", "south", "east", "west", "up", "down"):
        if fc in skip: continue
        tx = {"up": up or side, "down": down or side}.get(fc, side)
        faces[fc] = {"uv": (uvs or {}).get(fc) or auto(fc, f, t), "texture": "#" + tx}
    e = {"from": list(F), "to": list(T), "faces": faces}
    if rot:
        r = dict(rot); r["origin"] = [rot["origin"][0], rot["origin"][1] + lift, rot["origin"][2]]; e["rotation"] = r
    return e
def circle(d):
    r = d // 2
    if d >= 10: return [(8 - r, 8 + r, 10 - r, 6 + r), (10 - r, 6 + r, 8 - r, 8 + r), (9 - r, 7 + r, 9 - r, 7 + r)]
    return [(8 - r, 8 + r, 9 - r, 7 + r), (9 - r, 7 + r, 8 - r, 8 + r)]
def ring(d):     # 1-px ring on the outline of circle(d), merged per row
    g = np.zeros((16, 16), bool)
    for (xa, xb, za, zb) in circle(d): g[za:zb, xa:xb] = True
    edge = g & ~(np.roll(g, 1, 0) & np.roll(g, -1, 0) & np.roll(g, 1, 1) & np.roll(g, -1, 1))
    out = []
    for z in range(16):
        x = 0
        while x < 16:
            if edge[z, x]:
                x1 = x
                while x < 16 and edge[z, x]: x += 1
                out.append((x1, x, z, z + 1))
            else: x += 1
    return out

UPRIGHT = {   # like the wine bottles
    "gui": {"rotation": [18, 200, 0], "translation": [0, 0, 0], "scale": [1.0, 1.0, 1.0]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
    "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.9, 0.9, 0.9]},
    "on_shelf": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.9, 0.9, 0.9]},
    "head": {"rotation": [0, 0, 0], "translation": [0, 9, 0], "scale": [0.8, 0.8, 0.8]},
    "thirdperson_righthand": {"rotation": [75, 180, 0], "translation": [0, 1.5, 2], "scale": [0.55, 0.55, 0.55]},
    "thirdperson_lefthand": {"rotation": [75, 180, 0], "translation": [0, 1.5, 2], "scale": [0.55, 0.55, 0.55]},
    "firstperson_righthand": {"rotation": [0, 160, 0], "translation": [1, 1.5, 0], "scale": [0.6, 0.6, 0.6]},
    "firstperson_lefthand": {"rotation": [0, 200, 0], "translation": [-1, 1.5, 0], "scale": [0.6, 0.6, 0.6]},
}
BLOCKY_GUI = {"gui": {"rotation": [30, 225, 0], "translation": [0, 0.5, 0], "scale": [0.9, 0.9, 0.9]},
              "fixed": {"rotation": [-90, 0, 0], "translation": [0, 0, -1], "scale": [0.75, 0.75, 0.75]}}

ITEMS = {}
def item(name, textures, els, display, parent=None):
    d = os.path.join(A, "textures", "item", name); os.makedirs(d, exist_ok=True)
    refs = {}
    for k, a in textures.items():
        Image.fromarray(a, "RGBA").save(os.path.join(d, k + ".png")); refs[k] = f"minecraft:item/{name}/{k}"
    refs["particle"] = refs[next(iter(textures))]
    m = {"textures": refs, "elements": els, "display": display}
    if parent: m["parent"] = parent
    json.dump(m, open(os.path.join(A, "models", "item", name + ".json"), "w"), indent=1)
    ITEMS[name] = (els, {k: a.astype(np.float32) for k, a in textures.items()}, display)

# =============================================================== RAF COFFEE (ceramic cup on a saucer)
CER = [(206, 206, 200), (228, 228, 222), (244, 244, 240), (255, 255, 252)]
FOAM = [(214, 182, 140), (228, 200, 160), (238, 216, 182)]
def ceramic(x, y):
    c = CER[2] if h(x, y, 6) else CER[1]
    if y == 15: c = CER[0]
    return c
def saucer_top(x, y):
    import math
    d = math.hypot(x + 0.5 - 8, y + 0.5 - 8)
    c = CER[3] if h(x, y, 5) else CER[2]
    if 5.2 < d < 5.9: c = CER[1]                                      # well of the saucer
    return c
HEART = {(7, 7), (9, 7), (6, 8), (7, 8), (8, 8), (9, 8), (10, 8), (7, 9), (8, 9), (9, 9), (8, 10)}
def foam(x, y):
    c = FOAM[1] if h(x, y, 4) else FOAM[2]
    if h(x, y, 11) == 0: c = FOAM[0]
    if (x, y) in HEART: c = (250, 242, 228)                           # latte-art heart
    return c
L3 = 4
raf = []
for (xa, xb, za, zb) in circle(12): raf.append(box((xa, 0, za), (xb, 1, zb), "ceramic", up="saucer", lift=L3))
for (xa, xb, za, zb) in circle(6): raf.append(box((xa, 1, za), (xb, 2, zb), "ceramic", skip=("down",), lift=L3))
for (xa, xb, za, zb) in circle(8): raf.append(box((xa, 2, za), (xb, 7, zb), "ceramic", up="foam", skip=("down",), lift=L3))
for (xa, xb, za, zb) in ring(8): raf.append(box((xa, 7, za), (xb, 8, zb), "ceramic", up="rim", skip=("down",), lift=L3))
for f, t in (((12, 6, 7), (14, 7, 9)), ((12, 3, 7), (14, 4, 9)), ((13, 4, 7), (14, 6, 9))):   # handle loop
    raf.append(box(f, t, "ceramic", lift=L3))
raf.append(box((3, 1, 12), (8, 2, 13), "spoon", skip=("down",), lift=L3))      # teaspoon
raf.append(box((2, 1, 11), (4, 2, 13), "spoon", skip=("down",), lift=L3))
item("raf_coffee", {"ceramic": tex(ceramic), "saucer": tex(saucer_top), "foam": tex(foam),
                    "rim": tex(lambda x, y: CER[3]), "spoon": tex(lambda x, y: (196, 198, 204) if (x + y) % 3 else (232, 234, 238))},
     raf, BLOCKY_GUI, "minecraft:block/block")

# =============================================================== KYIV CAKE
NUT = [(150, 104, 60), (182, 136, 84), (206, 166, 110), (226, 194, 140)]
CREAM = [(224, 196, 150), (238, 214, 172), (246, 228, 192)]
PINK, CHOC, GREEN, GREEN2 = (226, 136, 150), (104, 62, 36), (106, 160, 64), (78, 126, 48)
def cake_side(x, y):
    if y == 10: return CREAM[1]                                     # cream edge at the top
    c = NUT[2] if h(x, y, 4) else NUT[1]
    if h(x, y, 7) == 0: c = NUT[3]
    if h(x + 2, y, 9) == 0: c = NUT[0]
    if y == 15: c = NUT[0]
    return c
def cake_top(x, y):
    c = CREAM[2] if h(x, y, 5) else CREAM[1]
    import math
    d = math.hypot(x + 0.5 - 8, y + 0.5 - 8)
    if 4.6 < d < 5.4 and (x + y) % 3 == 0: c = CHOC                # chocolate piping ring
    return c
kyiv = []
L = 5
for (xa, xb, za, zb) in circle(12): kyiv.append(box((xa, 0, za), (xb, 6, zb), "side", up="top", down="bottom", lift=L))
flowers = [((7, 3), "pink"), ((12, 7), "pink"), ((8, 12), "pink"), ((3, 8), "pink"), ((7, 7), "choc")]
for (x, z), t in flowers:
    kyiv.append(box((x, 6, z), (x + 2, 7, z + 2), t, skip=("down",), lift=L))
for (x, z) in ((10, 4), (4, 4), (11, 11), (4, 11)):                 # green chestnut-leaf piping
    kyiv.append(box((x, 6, z), (x + 1, 7, z + 1), "green", skip=("down",), lift=L))
item("kyiv_cake", {"side": tex(cake_side), "top": tex(cake_top), "bottom": tex(lambda x, y: NUT[0]),
                   "pink": tex(lambda x, y: PINK if (x + y) % 3 else (240, 170, 180)),
                   "choc": tex(lambda x, y: CHOC if (x + y) % 3 else (128, 80, 48)),
                   "green": tex(lambda x, y: GREEN if (x + y) % 2 else GREEN2)}, kyiv, BLOCKY_GUI, "minecraft:block/block")

# =============================================================== REVO-style energy can
# Revo "cherry": red can, giant black star, white REVŌ on the star, ALCO ENERGY, 8.5
# One 32x16 label wraps the can: sectors N 0-8, W 8-16, S 16-24, E 24-32 (cols); rows 1-15 = can body
import math
F35 = {"R": ["XX.", "X.X", "XX.", "X.X", "X.X"], "E": ["XXX", "X..", "XX.", "X..", "XXX"],
       "V": ["X.X", "X.X", "X.X", "X.X", ".X."], "O": [".X.", "X.X", "X.X", "X.X", ".X."],
       "8": ["XXX", "X.X", "XXX", "X.X", "XXX"], "5": ["XXX", "X..", "XXX", "..X", "XXX"], ".": ["...", "...", "...", "...", ".X."]}
RED = [(150, 14, 22), (206, 26, 34), (226, 36, 44), (240, 70, 72)]
def in_star(px, py, cx, cy, R, r):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5 + 0.18           # slightly tilted like the real can
        rr = R if k % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    inside = False
    for i in range(10):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % 10]
        if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1: inside = not inside
    return inside
label = np.zeros((16, 32, 4), np.uint8); label[..., 3] = 255
CX = 0                                   # label centred on the north/east corner (seen in the inventory)
for y in range(16):
    for x in range(32):
        c = RED[2] if (x * 3 + y) % 11 else RED[3]
        if x % 8 in (0, 7): c = RED[1]                               # corner notches a touch darker
        dx = ((x - CX + 16) % 32) - 16                               # signed distance round the can
        if in_star(dx + 0.5, y + 0.5, 0.5, 6.4, 9.6, 4.2): c = (18, 16, 20)
        label[y, x, :3] = c
def put(text, col, row, color):
    for k, ch in enumerate(text):
        for j, rowp in enumerate(F35[ch]):
            for i, cc in enumerate(rowp):
                if cc == "X": label[row + j, (col + k * 4 + i) % 32, :3] = color
put("REVO", CX - 7, 4, (250, 250, 250))
for x in range(CX + 5, CX + 8): label[3, x % 32, :3] = (250, 250, 250)   # macron over the O
for x in range(CX - 4, CX + 4):                                           # "ALCO ENERGY"
    if x % 2 == 0: label[11, x % 32, :3] = (236, 236, 236)
    if x % 3 == 0: label[12, x % 32, :3] = (236, 236, 236)
for y in range(2, 14, 3):                                                 # "ONE SHOT ONE HIT" on the back
    for x in range(17, 23):
        if (x + y) % 3: label[y, x, :3] = RED[3]
label[0, :, :3] = (176, 178, 182)
def can_top(x, y):
    c = (196, 198, 202) if (x + y) % 4 else (170, 172, 176)
    if (x, y) in ((7, 8), (8, 8), (8, 7)): c = (110, 112, 116)     # ring pull
    if (x, y) == (7, 7): c = (60, 60, 64)                          # opening
    return c
def can_bottom(x, y): return (176, 178, 182) if (x + y) % 3 else (150, 152, 156)
revo = []
wide, tall = (4, 12, 5, 11), (5, 11, 4, 12)
def can_box(b, uvmap):
    e = box((b[0], 0, b[2]), (b[1], 15, b[3]), "label", up="top", down="bottom")
    for fc, (u1, u2) in uvmap.items(): e["faces"][fc]["uv"] = [u1, 1, u2, 16]
    return e
revo.append(can_box(wide, {"north": (0, 4), "west": (4.5, 7.5), "south": (8, 12), "east": (12.5, 15.5)}))
revo.append(can_box(tall, {"north": (0.5, 3.5), "west": (4, 8), "south": (8.5, 11.5), "east": (12, 16)}))
revo.append(box((5, 15, 5), (11, 16, 11), "top", skip=("down",)))
CAN_DISP = copy.deepcopy(UPRIGHT)
CAN_DISP["gui"] = {"rotation": [15, 225, 0], "translation": [0, -0.5, 0], "scale": [0.85, 0.85, 0.85]}
for k in ("fixed", "on_shelf"): CAN_DISP[k] = {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.9, 0.9, 0.9]}
item("revo_can", {"label": label, "top": tex(can_top), "bottom": tex(can_bottom)}, revo, CAN_DISP)

# =============================================================== INSTANT NOODLES
RED, YEL = (200, 40, 36), (250, 200, 50)
def nood_side(x, y):         # rows 7..15 = cup (y 0..9)
    c = (244, 242, 236) if h(x, y, 5) else (230, 228, 222)
    if y == 7: c = (250, 250, 248)
    if 9 <= y <= 11: c = RED if not (y == 10 and x % 5 == 1) else YEL
    if y == 12: c = YEL
    if y == 15: c = (214, 212, 206)
    return c
def noodles(x, y):
    c = (236, 196, 96) if (x + 2 * (y // 2)) % 4 else (214, 168, 70)   # wavy noodles
    if (x * 3 + y) % 6 == 0: c = (246, 214, 120)
    if h(x, y, 17) == 0: c = (90, 170, 60)                           # green onion
    if h(x + 4, y, 23) == 0: c = (210, 60, 30)                       # chili
    if h(x, y + 7, 29) == 0: c = (200, 120, 50)                      # broth
    return c
def foil_top(x, y):
    c = RED if (x + y) % 7 else (220, 70, 60)
    if 5 <= x <= 10 and 5 <= y <= 9: c = YEL                       # printed bowl picture
    if 6 <= x <= 9 and y == 7: c = (236, 196, 96)
    return c
def foil_under(x, y): return (200, 202, 206) if (x + y) % 3 else (176, 178, 182)
nood = []
L2 = 1
for (xa, xb, za, zb) in circle(8): nood.append(box((xa, 0, za), (xb, 3, zb), "side", down="side", skip=("up",), lift=L2))
for (xa, xb, za, zb) in circle(10): nood.append(box((xa, 3, za), (xb, 8, zb), "side", up="noodles", skip=("down",), lift=L2))
for (xa, xb, za, zb) in ring(10): nood.append(box((xa, 8, za), (xb, 9, zb), "side", up="rim", skip=("down",), lift=L2))
# foil lid peeled up from the back edge (45 deg, vanilla-legal)
nood.append(box((4, 8, 6), (12, 9, 13), "foil_under", up="foil", skip=(),
                rot={"origin": [8, 8.5, 13], "axis": "x", "angle": 45}, lift=L2))
# plastic fork stuck in the noodles (22.5 deg lean)
nood.append(box((9, 7, 6), (10, 14, 7), "fork", rot={"origin": [9.5, 8, 6.5], "axis": "z", "angle": -22.5}, lift=L2))
item("instant_noodles", {"side": tex(nood_side), "noodles": tex(noodles), "rim": tex(lambda x, y: (250, 250, 248)),
                         "foil": tex(foil_top), "foil_under": tex(foil_under),
                         "fork": tex(lambda x, y: (242, 242, 238) if y % 3 else (222, 222, 218))},
     nood, BLOCKY_GUI, "minecraft:block/block")

# =============================================================== item definitions + names
RAF_NAME = "Раф на хуєсосовом"
raf_names = list(dict.fromkeys([RAF_NAME, RAF_NAME.lower(), RAF_NAME.upper()]))
json.dump({"model": {"type": "minecraft:select", "property": "minecraft:component", "component": "minecraft:custom_name",
                     "cases": [{"when": raf_names, "model": {"type": "minecraft:model", "model": "minecraft:item/raf_coffee"}}],
                     "fallback": {"type": "minecraft:model", "model": "minecraft:item/honey_bottle"}}},
          open(os.path.join(A, "items", "honey_bottle.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
for it, model in (("pumpkin_pie", "kyiv_cake"), ("suspicious_stew", "instant_noodles")):
    json.dump({"model": {"type": "minecraft:model", "model": f"minecraft:item/{model}"}},
              open(os.path.join(A, "items", it + ".json"), "w"), indent=2)
# potions: renamed wines first, then swiftness -> Revo can, else vanilla
pj = os.path.join(A, "items", "potion.json")
pdef = json.load(open(pj))
vanilla = pdef["model"]["fallback"]
if vanilla.get("type") == "minecraft:select" and vanilla.get("component") == "minecraft:potion_contents":
    vanilla = vanilla["fallback"]
pdef["model"]["fallback"] = {
    "type": "minecraft:select", "property": "minecraft:component", "component": "minecraft:potion_contents",
    "cases": [{"when": [{"potion": "minecraft:swiftness"}, {"potion": "minecraft:long_swiftness"},
                        {"potion": "minecraft:strong_swiftness"}],
               "model": {"type": "minecraft:model", "model": "minecraft:item/revo_can"}}],
    "fallback": vanilla}
json.dump(pdef, open(pj, "w"), indent=2)

NAMES = {
    "en_us": {"item.minecraft.pumpkin_pie": "Kyiv Cake",
              "item.minecraft.suspicious_stew": "Student Instant Noodles", "item.minecraft.potion.effect.swiftness": "Revo"},
    "uk_ua": {"item.minecraft.pumpkin_pie": "Київський торт",
              "item.minecraft.suspicious_stew": "Локшина «Студентська»", "item.minecraft.potion.effect.swiftness": "Revo"},
    "ru_ru": {"item.minecraft.pumpkin_pie": "Киевский торт",
              "item.minecraft.suspicious_stew": "Лапша «Студенческая»", "item.minecraft.potion.effect.swiftness": "Revo"},
}
NAMES["en_gb"] = NAMES["en_us"]
for lang, kv in NAMES.items():
    p = os.path.join(A, "lang", lang + ".json")
    d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    d.pop("item.minecraft.honey_bottle", None)
    d.update(kv); json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# =============================================================== checks + preview
for name, (els, _, _) in ITEMS.items():
    for e in els:
        assert all(-16 <= c <= 32 for c in e["from"] + e["to"]), name
        for fd in e["faces"].values(): assert all(0 <= u <= 16 for u in fd["uv"]), (name, fd)
order = ["raf_coffee", "kyiv_cake", "revo_can", "instant_noodles"]
sheet = Image.new("RGBA", (4 * 320, 380), (70, 90, 110, 255))
for i, n in enumerate(order):
    els, tx, disp = ITEMS[n]
    g = disp["gui"]
    big = R.render(els, tx, {"rotation": g["rotation"], "translation": g["translation"], "scale": [s * 1.0 for s in g["scale"]]}, size=320)
    sm = R.render(els, tx, g, size=48)
    sheet.alpha_composite(Image.fromarray(big.astype(np.uint8), "RGBA"), (i * 320, 0))
    slot = Image.new("RGBA", (56, 56), (139, 139, 139, 255)); slot.alpha_composite(Image.fromarray(sm.astype(np.uint8), "RGBA"), (4, 4))
    sheet.alpha_composite(slot, (i * 320 + 132, 318))
sheet.convert("RGB").save(os.path.join(PREV, "Student food preview.png"))
print("ok", {n: len(v[0]) for n, v in ITEMS.items()})
