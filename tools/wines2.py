"""Wine cellar v2: rounded pixel bottles, 2 texels per model pixel (64x64 textures, uv = texel/4)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
import model as R

OUT, PREV = sys.argv[1], sys.argv[2]
A = os.path.join(OUT, "assets", "minecraft")
TS = 64          # texture size
D = 2            # texels per model unit

# tier: (width, y0, y1, role, round)
SHAPES = {
    "bordeaux": [(6, 0, 9.5, "body", 1), (5, 9.5, 10.5, "sh1", 1), (4, 10.5, 11, "sh2", 0),
                 (2, 11, 15.5, "neck", 0), (3, 15, 15.5, "lip", 0)],
    "champagne": [(6, 0, 7.5, "body", 1), (5, 7.5, 8.5, "sh1", 1), (4, 8.5, 9.5, "sh2", 1),
                  (3, 9.5, 10.5, "foil3", 0), (2, 10.5, 13.5, "neck", 0), (3, 13.5, 15, "cork", 0),
                  (2, 15, 15.5, "corktop", 0)],
    "burgundy": [(6, 0, 6.5, "body", 1), (5, 6.5, 8, "sh1", 1), (4, 8, 9.5, "sh2", 1),
                 (3, 9.5, 10.5, "sh3", 0), (2, 10.5, 15.5, "neck", 0), (3, 15, 15.5, "lip", 0)],
    "provence": [(6, 0, 1.5, "foot", 1), (5, 1.5, 9.5, "body", 1), (4, 9.5, 10.5, "sh1", 1),
                 (3, 10.5, 11.5, "sh2", 0), (2, 11.5, 15, "neck", 0), (3, 15, 16, "stopper", 0)],
    "port": [(7, 0, 6, "body", 1), (6, 6, 7, "sh1", 1), (4, 7, 8, "sh2", 1), (2, 8, 12.5, "neck", 0),
             (3, 10.5, 12.5, "wax", 0)],
}

def sh(c, f):
    return tuple(int(max(0, min(255, v * f))) for v in c)

# ---------------------------------------------------------------- pixel helpers
class Canvas:
    def __init__(self, w, h, fill):
        self.a = np.zeros((h, w, 3), np.uint8); self.a[:] = fill
        self.w, self.h = w, h
    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h: self.a[y, x] = c
    def rect(self, x, y, w, h, c):
        self.a[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = c
    def art(self, x, y, rows, pal):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".": self.px(x + i, y + j, pal[ch])
    def textline(self, x, y, w, c, seed=0):
        rng = np.random.default_rng(seed)
        i = 0
        while i < w:
            n = int(rng.integers(1, 4))
            for k in range(min(n, w - i)): self.px(x + i + k, y, c)
            i += n + 1

def glass_cols(cv, glass, x0=0, x1=None):
    """Vertical glass shading: highlight streak on the left, darker right edge."""
    x1 = cv.w if x1 is None else x1
    n = x1 - x0
    for i in range(n):
        t = i / max(1, n - 1)
        f = 1.0 + 0.35 * np.exp(-((t - 0.22) / 0.09) ** 2) - 0.28 * t
        cv.a[:, x0 + i] = sh(glass, f)

# ---------------------------------------------------------------- label designs (12 px wide body)
def lab_mooton(cv, top, back):
    if back:
        cv.rect(3, top + 2, 6, 4, (226, 212, 178)); cv.textline(4, top + 3, 4, (90, 80, 60), 1); cv.textline(4, top + 4, 4, (90, 80, 60), 2); return
    cream, gold, ink, red = (232, 220, 188), (205, 160, 60), (40, 34, 28), (140, 24, 30)
    cv.rect(1, top, 10, 11, cream); cv.rect(1, top, 10, 1, gold); cv.rect(1, top + 10, 10, 1, gold)
    cv.art(3, top + 1, ["k....k", ".kkkk.", "kWWWkk", "WkWWWW", ".WppW.", "..pp.."],
           {"k": ink, "W": (250, 250, 250), "p": (232, 150, 150)})
    cv.textline(2, top + 8, 8, ink, 3)
    cv.rect(1, top + 9, 10, 1, red)

def lab_opus(cv, top, back):
    if back:
        cv.rect(3, top + 2, 6, 4, (236, 232, 222)); cv.textline(4, top + 3, 4, (60, 60, 60), 4); return
    W, ink = (240, 236, 226), (30, 30, 34)
    cv.rect(1, top, 10, 11, W)
    s, S, d, D_ = (118, 118, 120), (150, 150, 152), (80, 225, 215), (30, 150, 150)
    cv.art(3, top + 1, ["sSssSs", "sdDsss", "sssdSs", "SsdDss", "sssssd", "sSdsss"],
           {"s": s, "S": S, "d": d, "D": D_})
    cv.textline(2, top + 8, 8, ink, 5); cv.textline(3, top + 9, 6, (150, 150, 150), 6)

def lab_goat(cv, top, back):
    if back:
        cv.rect(4, top + 2, 4, 3, (245, 245, 245)); return
    W, k, r = (246, 246, 244), (26, 26, 28), (190, 40, 40)
    cv.rect(1, top, 10, 11, W)
    cv.art(2, top + 1, ["k......k", "kk....kk", ".kWWWWk.", "..WkWkW.", "..WWWW..", "...rr...", "...rr..."],
           {"k": k, "W": (220, 218, 210), "r": r})
    cv.textline(2, top + 9, 8, k, 7)

def lab_sassi(cv, top, back):
    if back:
        cv.rect(3, top + 2, 6, 4, (240, 240, 236)); cv.textline(4, top + 3, 4, (60, 60, 90), 8); return
    W, b, y, ink = (242, 240, 234), (40, 70, 160), (210, 170, 70), (40, 40, 60)
    cv.rect(1, top, 10, 11, W)
    cv.art(3, top + 1, ["..b..b", "b.bb.b", ".bbbb.", "bbyybb", ".bbbb.", "b.bb.b", "..b..b"],
           {"b": b, "y": y})
    cv.art(2, top + 1, ["." ] , {})
    cv.textline(2, top + 9, 8, ink, 9)

def lab_creeper(cv, top, back):
    if back:
        cv.rect(4, top + 1, 4, 3, (210, 170, 70)); return
    g, G, k, y = (70, 150, 60), (110, 190, 90), (20, 30, 20), (214, 172, 66)
    cv.art(1, top, ["yyyyyyyyyy", "yGGgGGGgGy", "yGkkGGkkGy", "ygkkGgkkgy", "yGGgkkGGGy",
                    "yGgkkkkgGy", ".yGkkkkGy.", ".ygkGGkgy.", "..yGGgGy..", "...yyyy..."],
           {"y": y, "g": g, "G": G, "k": k})

def lab_moet(cv, top, back):
    if back:
        cv.rect(3, top + 1, 6, 3, (240, 238, 230)); return
    W, r, y, ink = (244, 242, 236), (160, 28, 34), (214, 172, 66), (40, 34, 30)
    cv.rect(1, top, 10, 9, W)
    cv.rect(1, top, 10, 1, y); cv.rect(1, top + 8, 10, 1, y)
    cv.art(4, top + 1, [".yy.", "yrry", ".yy."], {"y": y, "r": r})
    cv.textline(2, top + 5, 8, ink, 11)
    cv.rect(1, top + 6, 10, 1, r)
    cv.textline(3, top + 7, 6, (140, 140, 140), 12)

def lab_cristal(cv, top, back):
    y1, y2, y3 = (178, 132, 40), (222, 180, 74), (252, 226, 140)
    if back:
        cv.rect(3, top + 1, 6, 3, y2); return
    for j in range(10):
        cv.rect(1, top + j, 10, 1, y2 if j % 3 else y3)
    cv.rect(1, top, 10, 1, y1); cv.rect(1, top + 9, 10, 1, y1)
    cv.art(4, top + 2, [".AA.", "AaaA", "aaPa", ".aP."], {"A": (230, 190, 255), "a": (160, 100, 220), "P": (100, 50, 160)})
    cv.textline(2, top + 7, 8, y1, 13)

def lab_piglin(cv, top, back):
    if back:
        cv.rect(3, top + 1, 6, 3, (230, 218, 186)); return
    C, y, ink = (232, 220, 188), (205, 160, 60), (60, 50, 40)
    cv.rect(1, top, 10, 9, C); cv.rect(1, top, 10, 1, y); cv.rect(1, top + 8, 10, 1, y)
    cv.art(3, top + 1, ["pppppp", "pkppkp", "pPqqPp", "pqkkqp", "yp..py"],
           {"p": (232, 150, 150), "P": (205, 120, 120), "q": (250, 190, 180), "k": (30, 20, 20), "y": (240, 200, 70)})
    cv.textline(2, top + 7, 8, ink, 14)

def lab_ender(cv, top, back):
    if back:
        cv.rect(3, top + 2, 4, 2, (245, 245, 245)); return
    W, k, e, E = (248, 246, 244), (18, 16, 22), (200, 110, 255), (240, 190, 255)
    cv.rect(1, top, 8, 8, W)
    cv.art(2, top + 1, ["kkkkkk", "kkkkkk", "EekkeE", "kkkkkk", "kkkkkk"], {"k": k, "e": e, "E": E})
    cv.textline(2, top + 6, 6, (120, 110, 130), 15)

def lab_port(cv, top, back):
    y, k, P, e = (214, 172, 66), (16, 14, 18), (120, 60, 170), (220, 140, 255)
    if back:
        cv.rect(4, top + 1, 6, 3, y); return
    cv.rect(1, top, 12, 9, k); cv.rect(1, top, 12, 1, y); cv.rect(1, top + 8, 12, 1, y)
    cv.art(4, top + 1, ["PPPPPP", "..PP..", ".PeeP.", "PPPPPP", "PP..PP", "P....P"], {"P": P, "e": e})
    cv.textline(3, top + 7, 8, y, 16)

WINES = [
    dict(id="chateau_mooton", name="Chateau Mooton", shape="bordeaux", glass=(34, 64, 38), label=lab_mooton,
         ltop=4, cap=(118, 20, 34), capring=(205, 160, 60), blurb="Bordeaux first growth. Notes of wheat, leather and distant mooing."),
    dict(id="opus_ore", name="Opus Ore", shape="bordeaux", glass=(26, 32, 28), label=lab_opus, ltop=4,
         cap=(24, 24, 26), capring=(170, 170, 176), blurb="Napa icon, mined at Y=-59. Firm tannins, diamond finish."),
    dict(id="screaming_goat", name="Screaming Goat", shape="bordeaux", glass=(30, 40, 34), label=lab_goat, ltop=4,
         cap=(22, 22, 24), capring=(190, 40, 40), blurb="Cult Cabernet. Allocation only. AAAAAAA!"),
    dict(id="sassicraftia", name="Sassicraftia", shape="bordeaux", glass=(36, 54, 40), label=lab_sassi, ltop=4,
         cap=(34, 50, 120), capring=(210, 170, 70), blurb="Super-Tuscan, aged on a crafting table."),
    dict(id="dom_creeperignon", name="Dom Creeperignon", shape="champagne", glass=(30, 62, 36), label=lab_creeper,
         ltop=2, foil=(30, 90, 44), foil2=(214, 172, 66), blurb="Prestige cuvee. Pops louder than expected."),
    dict(id="moet_chunkdon", name="Moet Chunkdon", shape="champagne", glass=(32, 64, 38), label=lab_moet, ltop=3,
         foil=(206, 164, 62), foil2=(160, 28, 34), blurb="Imperial Brut, loaded with fresh chunks."),
    dict(id="amethyst_cristal", name="Amethyst Cristal", shape="champagne", glass=(226, 196, 112), clear=(238, 232, 196),
         fill=12, label=lab_cristal, ltop=3, foil=(214, 176, 70), foil2=(150, 90, 210),
         blurb="Clear-glass Champagne for amethyst collectors."),
    dict(id="piglin_montrachet", name="Piglin Montrachet", shape="burgundy", glass=(176, 160, 72), clear=(206, 204, 160),
         fill=11, label=lab_piglin, ltop=2, cap=(206, 164, 62), capring=(252, 220, 120),
         blurb="Grand cru white Burgundy. Pay in gold ingots."),
    dict(id="whispering_enderman", name="Whispering Enderman", shape="provence", glass=(238, 150, 140),
         clear=(236, 236, 230), fill=14, label=lab_ender, ltop=2, cap=(236, 236, 230), capring=(255, 255, 255),
         narrow=True, blurb="Provence rose. Don't look it in the eye."),
    dict(id="endeman_port", name="Endeman Port", shape="port", glass=(22, 18, 24), label=lab_port, ltop=2,
         wax=(156, 20, 26), blurb="Vintage port from the outer islands. Teleports to your head."),
]

def tiers_last_sh(wine):
    r = [t[3] for t in SHAPES[wine["shape"]] if t[3].startswith("sh")]
    return r[-1] if r else None

# ---------------------------------------------------------------- face painters
def paint_side(wine, role, wpx, hpx, face):
    """face: 'front' | 'back' | 'side'"""
    g = wine["glass"]
    cv = Canvas(wpx, hpx, g)
    glass_cols(cv, g)
    if role in ("body", "foot", "sh1", "sh2", "sh3") and "clear" in wine and role != "foot":
        pass
    if role == "body":
        if False:
            fill_from = 0
            top = Canvas(wpx, max(0, fill_from), wine["clear"]); glass_cols(top, wine["clear"])
            cv.a[:fill_from] = top.a
            if fill_from > 0: cv.rect(0, fill_from, wpx, 1, sh(wine["glass"], 1.25))
        cv.a[-1] = sh(g, 0.6)  # base shadow
        lab = wine["label"]
        if face == "front": lab(cv, wine["ltop"], False)
        elif face == "back": lab(cv, wine["ltop"] + 1, True)
        else:  # label wraps around the sides as a band
            if wine["shape"] in ("bordeaux", "burgundy", "port"):
                band = cv.a[wine["ltop"]:wine["ltop"] + 1].copy()
    if role == "foot":
        cv.a[-1] = sh(wine["glass"], 0.6)
    if role in ("sh1", "sh2", "sh3") and "clear" in wine and role == tiers_last_sh(wine):
        cv.rect(0, 0, wpx, 1, sh(wine["clear"], 1.0))   # liquid surface line just below the neck
    if role in ("neck", "lip"):
        if "clear" in wine:
            c = Canvas(wpx, hpx, wine["clear"]); glass_cols(c, wine["clear"]); cv.a[:] = c.a
        if "cap" in wine:   # capsule covers upper neck
            capn = hpx if role == "lip" else min(hpx, 7)
            cc = Canvas(wpx, capn, wine["cap"]); glass_cols(cc, wine["cap"])
            cv.a[:capn] = cc.a
            if role == "neck": cv.rect(0, capn - 1, wpx, 1, wine["capring"]); cv.rect(0, 1, wpx, 1, wine["capring"])
            if role == "lip": cv.a[:] = sh(wine["cap"], 1.15)
        if "foil" in wine:
            cc = Canvas(wpx, hpx, wine["foil"]); glass_cols(cc, wine["foil"]); cv.a[:] = cc.a
            cv.rect(0, hpx - 2, wpx, 1, wine["foil2"])
        if "wax" in wine and role == "neck":
            cc = Canvas(wpx, 4, wine["wax"]); glass_cols(cc, wine["wax"]); cv.a[:4] = cc.a
    if role == "foil3":
        cc = Canvas(wpx, hpx, wine["foil"]); glass_cols(cc, wine["foil"]); cv.a[:] = cc.a
        cv.rect(1, 0, wpx - 2, 1, wine["foil2"])
    if role == "cork":   # foil-wrapped mushroom cork with wire cage
        cc = Canvas(wpx, hpx, wine["foil"]); glass_cols(cc, wine["foil"]); cv.a[:] = cc.a
        wire = (200, 200, 205)
        cv.rect(0, hpx - 1, wpx, 1, wire)
        cv.rect(wpx // 2 - 1, 0, 1, hpx, wire); cv.rect(wpx // 2, 0, 1, hpx, sh(wire, 0.7))
    if role == "corktop":
        cv.a[:] = sh(wine["foil"], 1.1)
    if role == "wax":
        cc = Canvas(wpx, hpx, wine["wax"]); glass_cols(cc, wine["wax"]); cv.a[:] = cc.a
        # drips down below the wax collar are painted on the neck / here as bottom notches
    if role == "stopper":
        c = Canvas(wpx, hpx, (230, 236, 236)); glass_cols(c, (230, 236, 236)); cv.a[:] = c.a
        cv.rect(0, hpx - 1, wpx, 1, (190, 196, 196))
    return cv.a

def paint_top(wine, role, wpx):
    base = wine["glass"]
    if "clear" in wine and role in ("neck", "lip", "stopper"): base = wine["clear"]
    if role in ("neck", "lip") and "cap" in wine: base = sh(wine["cap"], 1.2)
    if role in ("neck", "lip", "foil3", "cork", "corktop") and "foil" in wine: base = sh(wine["foil"], 1.15)
    if role == "wax": base = sh(wine["wax"], 1.2)
    if role == "stopper": base = (240, 246, 246)
    cv = Canvas(wpx, wpx, sh(base, 1.1))
    cv.rect(0, 0, wpx, 1, sh(base, 1.3)); cv.rect(0, 0, 1, wpx, sh(base, 1.3))
    cv.rect(0, wpx - 1, wpx, 1, sh(base, 0.85)); cv.rect(wpx - 1, 0, 1, wpx, sh(base, 0.85))
    if role in ("neck", "lip", "stopper") and "cap" in wine and wpx >= 4:
        cv.rect(wpx // 2 - 1, wpx // 2 - 1, 2, 2, wine["capring"])
    return cv.a

# ---------------------------------------------------------------- geometry + uv
def build(wine):
    tex = np.zeros((TS, TS, 4), np.uint8)
    shelf = {"x": 0, "y": 0, "h": 0}

    def put(pix):
        h, w = pix.shape[:2]
        if shelf["x"] + w > TS:
            shelf["x"], shelf["y"], shelf["h"] = 0, shelf["y"] + shelf["h"], 0
        x, y = shelf["x"], shelf["y"]
        assert y + h <= TS, wine["id"]
        tex[y:y + h, x:x + w, :3] = pix; tex[y:y + h, x:x + w, 3] = 255
        shelf["x"] += w; shelf["h"] = max(shelf["h"], h)
        return x, y

    els = []
    tiers = SHAPES[wine["shape"]]
    for k, (W, y0, y1, role, rnd) in enumerate(tiers):
        wpx, hpx = int(W * D), int(round((y1 - y0) * D))
        reg = {f: put(paint_side(wine, role, wpx, hpx, f)) for f in ("front", "back", "side")}
        treg = put(paint_top(wine, role, wpx))
        X0, X1 = 8 - W / 2, 8 + W / 2
        boxes = [(X0, X1, X0, X1)]
        if rnd:
            boxes = [(X0, X1, X0 + 1, X1 - 1), (X0 + 1, X1 - 1, X0, X1)]
        for (xa, xb, za, zb) in boxes:
            def uv_side(rx, ry, u_from, u_to):
                return [(rx + u_from * D) / 4, ry / 4, (rx + u_to * D) / 4, (ry + hpx) / 4]
            fx, fy = reg["front"]; bx, by = reg["back"]; sx, sy = reg["side"]
            faces = {
                "north": {"uv": uv_side(fx, fy, X1 - xb, X1 - xa)},
                "south": {"uv": uv_side(bx, by, xa - X0, xb - X0)},
                "east": {"uv": uv_side(sx, sy, X1 - zb, X1 - za)},
                "west": {"uv": uv_side(sx, sy, za - X0, zb - X0)},
                "up": {"uv": [(treg[0] + (xa - X0) * D) / 4, (treg[1] + (za - X0) * D) / 4,
                              (treg[0] + (xb - X0) * D) / 4, (treg[1] + (zb - X0) * D) / 4]},
            }
            if k == 0:
                faces["down"] = {"uv": [(treg[0] + (xa - X0) * D) / 4, (treg[1] + (X1 - zb) * D) / 4,
                                        (treg[0] + (xb - X0) * D) / 4, (treg[1] + (X1 - za) * D) / 4]}
            for f in faces.values():
                f["texture"] = "#t"
            els.append({"from": [xa, y0, za], "to": [xb, y1, zb], "faces": faces})
    # port: little wax drips
    if wine["shape"] == "port":
        for (x, z, l) in [(7, 6.5, 1), (8.5, 6.5, 1.5), (6.5, 8, 1)]:
            pass
    return tex, els

DISPLAY = {
    "gui": {"rotation": [18, 200, 0], "translation": [0, 0, 0], "scale": [0.95, 0.95, 0.95]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
    "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.8, 0.8, 0.8]},
    "on_shelf": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.8, 0.8, 0.8]},
    "head": {"rotation": [0, 0, 0], "translation": [0, 9, 0], "scale": [0.8, 0.8, 0.8]},
    "thirdperson_righthand": {"rotation": [75, 180, 0], "translation": [0, 1.5, 2], "scale": [0.55, 0.55, 0.55]},
    "thirdperson_lefthand": {"rotation": [75, 180, 0], "translation": [0, 1.5, 2], "scale": [0.55, 0.55, 0.55]},
    "firstperson_righthand": {"rotation": [0, 160, 0], "translation": [1, 1.5, 0], "scale": [0.6, 0.6, 0.6]},
    "firstperson_lefthand": {"rotation": [0, 200, 0], "translation": [-1, 1.5, 0], "scale": [0.6, 0.6, 0.6]},
}

import shutil
texdir = os.path.join(A, "textures", "item", "wine"); moddir = os.path.join(A, "models", "item", "wine")
shutil.rmtree(texdir, ignore_errors=True); shutil.rmtree(moddir, ignore_errors=True)
os.makedirs(texdir); os.makedirs(moddir)
cases, previews = [], []
for wine in WINES:
    tex, els = build(wine)
    Image.fromarray(tex, "RGBA").save(os.path.join(texdir, wine["id"] + ".png"))
    ref = "minecraft:item/wine/" + wine["id"]
    with open(os.path.join(moddir, wine["id"] + ".json"), "w") as f:
        json.dump({"textures": {"t": ref, "particle": ref}, "gui_light": "side", "elements": els,
                   "display": DISPLAY}, f, indent=1)
    n = wine["name"]
    names = list(dict.fromkeys([n, n.lower(), n.upper()]))
    cases.append({"when": names, "model": {"type": "minecraft:model", "model": ref}})
    previews.append((wine, R.render(els, {"t": tex.astype(np.float32)}, DISPLAY["gui"], size=288)))

vanilla = {"type": "minecraft:model", "model": "minecraft:item/potion",
           "tints": [{"type": "minecraft:potion", "default": -13083194}]}
with open(os.path.join(A, "items", "potion.json"), "w") as f:
    json.dump({"model": {"type": "minecraft:select", "property": "minecraft:component",
                         "component": "minecraft:custom_name", "cases": cases, "fallback": vanilla}}, f, indent=2)
with open(os.path.join(OUT, "wine_list.txt"), "w", encoding="utf-8") as f:
    f.write("Rename a drinkable potion in an anvil to one of these names\n(capital letters as shown, or all lowercase, or ALL CAPS):\n\n")
    for w in WINES:
        f.write(f"{w['name']:<22} {w['blurb']}\n")

cols = 5
card = Image.new("RGBA", (cols * 288, 2 * 330), (38, 28, 32, 255))
d = ImageDraw.Draw(card)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
for i, (wine, img) in enumerate(previews):
    x, y = (i % cols) * 288, (i // cols) * 330
    card.alpha_composite(Image.fromarray(img.astype(np.uint8), "RGBA"), (x, y + 4))
    tw = d.textlength(wine["name"], font=font)
    d.text((x + (288 - tw) / 2, y + 298), wine["name"], font=font, fill=(240, 220, 170))
card.convert("RGB").save(os.path.join(PREV, "Wine cellar preview.png"))
print("ok")
