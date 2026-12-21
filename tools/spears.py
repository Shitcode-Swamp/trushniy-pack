"""3D spears for all 7 tiers. Palettes are sampled from the vanilla in-hand textures."""
import json, os, sys, shutil
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import model as R

OUT, PREV, VAN = sys.argv[1], sys.argv[2], sys.argv[3]
A = os.path.join(OUT, "assets", "minecraft")
TS, D = 128, 2   # 128x128 atlas, 2 texels per model unit
TIERS = ["wooden", "stone", "copper", "iron", "golden", "diamond", "netherite"]

def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]

def palette(tier):
    im = np.array(Image.open(os.path.join(VAN, f"{tier}_spear_in_hand.png")).convert("RGBA"))
    shaft = im[14:30, 14:30].reshape(-1, 4); shaft = shaft[shaft[:, 3] > 0][:, :3]
    sset = {tuple(int(v) for v in p) for p in shaft}
    head = im[0:9, 0:9].reshape(-1, 4); head = head[head[:, 3] > 0][:, :3]
    head = np.array([p for p in head if tuple(int(v) for v in p) not in sset])
    def tones(px, n):
        u = sorted({tuple(int(v) for v in p) for p in px}, key=lum)
        u = u[max(1, len(u) // 5):]          # drop the dark outline colours
        idx = np.linspace(0, len(u) - 1, n).round().astype(int)
        return [u[i] for i in idx]
    return tones(head, 5), tones(shaft, 4)

def shade(c, f): return tuple(int(max(0, min(255, v * f))) for v in c)

class Tex:
    def __init__(self):
        self.a = np.zeros((TS, TS, 4), np.uint8); self.x = self.y = self.h = 0
    def put(self, pix):
        h, w = pix.shape[:2]
        if self.x + w > TS: self.x, self.y, self.h = 0, self.y + self.h, 0
        assert self.y + h <= TS
        x, y = self.x, self.y
        self.a[y:y + h, x:x + w, :3] = pix; self.a[y:y + h, x:x + w, 3] = 255
        self.x += w; self.h = max(self.h, h)
        k = 16 / TS; return [x * k, y * k, (x + w) * k, (y + h) * k]

def fill(w, h, c):
    a = np.zeros((max(1, h), max(1, w), 3), np.uint8); a[:] = c; return a

def build(tier):
    head, shaft = palette(tier)
    h0, h1, h2, h3, h4 = head            # dark -> light
    s0, s1, s2, s3 = shaft
    wrap = [(92, 40, 26), (138, 62, 36), (170, 86, 50)] if tier != "netherite" else [(40, 30, 34), (66, 50, 56), (92, 72, 80)]
    T = Tex(); els = []

    def box(f, t, faces):
        els.append({"from": list(f), "to": list(t), "faces": {k: {"uv": v, "texture": "#t"} for k, v in faces.items()}})

    def px(u): return max(1, int(round(u * D)))

    # --- shaft (1x1), wood grain along its length
    y0, y1 = -7.5, 16
    L = px(y1 - y0)
    side = fill(2, L, s1); side[:, 0] = s2; side[::5, 1] = s0
    sv = T.put(side)
    box((7.5, y0, 7.5), (8.5, y1, 8.5), {f: sv for f in ("north", "south", "east", "west")})
    # --- grip wrap (cloth bands)
    g0, g1 = 1.5, 6.5
    gw = fill(3, px(g1 - g0), wrap[1])
    for j in range(gw.shape[0]):
        gw[j, :] = wrap[(j // 2) % 2 + 1] if j % 4 else wrap[0]
    gv = T.put(gw); gt = T.put(fill(3, 3, wrap[0]))
    box((7.3, g0, 7.3), (8.7, g1, 8.7), {"north": gv, "south": gv, "east": gv, "west": gv, "up": gt, "down": gt})
    # --- butt cap
    bc = fill(4, 3, h2); bc[0] = h3; bc[-1] = h1
    bv = T.put(bc); bt = T.put(fill(4, 4, h1))
    box((7.2, -8.5, 7.2), (8.8, -7, 8.8), {"north": bv, "south": bv, "east": bv, "west": bv, "up": bt, "down": bt})
    # --- socket collar + ring
    cs = fill(4, 5, h2); cs[:, 0] = h3; cs[:, -1] = h1; cs[1] = h1; cs[3] = h1
    cv = T.put(cs); ct = T.put(fill(4, 4, h1))
    box((7.1, 15.5, 7.1), (8.9, 18, 8.9), {"north": cv, "south": cv, "east": cv, "west": cv, "up": ct, "down": ct})
    # --- side lugs (boar-spear wings)
    lg = fill(4, 2, h2); lg[0] = h3
    lv = T.put(lg); le = T.put(fill(2, 2, h1))
    box((5.2, 16, 7.6), (10.8, 16.9, 8.4), {"north": lv, "south": lv, "up": lv, "down": lv, "east": le, "west": le})
    # --- leaf blade: stacked tiers (width, y0, y1); thickness 0.8, plus a central ridge
    tiers = [(3.0, 18, 19), (4.2, 19, 20.5), (4.8, 20.5, 22.5), (4.2, 22.5, 24), (3.0, 24, 25.5), (1.8, 25.5, 26.7), (0.8, 26.7, 27.6)]
    for i, (w, a, b) in enumerate(tiers):
        W, H = px(w), px(b - a)
        face = fill(W, H, h2)
        face[:, 0] = h4; face[:, -1] = h1          # bright left edge, dark right edge
        if W > 3: face[:, 1] = h3
        if i == len(tiers) - 1: face[:] = h4
        fv = T.put(face)
        edge = fill(2, H, h4); edge[:, 1] = h3
        ev = T.put(edge)
        top = fill(W, 2, h3); tv = T.put(top)
        box((8 - w / 2, a, 7.6), (8 + w / 2, b, 8.4),
            {"north": fv, "south": fv, "east": ev, "west": ev, "up": tv, "down": tv})
    # central ridge (thicker, darker spine catching light on one side)
    rg = fill(1, px(8), h1); rg2 = fill(1, px(8), h3)
    rv = T.put(np.concatenate([rg2, rg], 1)); re = T.put(fill(2, px(8), h2)); rt = T.put(fill(2, 2, h3))
    box((7.6, 18, 7.35), (8.4, 26, 8.65), {"north": rv, "south": rv, "east": re, "west": re, "up": rt})
    # centre on Y (span -8.5 .. 26.3) -> shift so it sits in the legal -16..32 range around 8
    shift = 8 - (-8.5 + 27.6) / 2
    for e in els:
        e["from"][1] = round(e["from"][1] + shift, 3); e["to"][1] = round(e["to"][1] + shift, 3)
    return T.a, els

S3 = 1.06
DISPLAY = {
    "gui": {"rotation": [0, 0, -45], "translation": [0, 0, 0], "scale": [0.68, 0.68, 0.68]},
    "ground": {"rotation": [0, 0, -45], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
    "fixed": {"rotation": [0, 180, -45], "translation": [0, 0, 0], "scale": [0.85, 0.85, 0.85]},
    "on_shelf": {"rotation": [0, 180, -45], "translation": [0, 0, 0], "scale": [0.85, 0.85, 0.85]},
    "head": {"rotation": [0, 0, 0], "translation": [0, 6, 0], "scale": [0.8, 0.8, 0.8]},
    # same direction/roll as vanilla's flat spear (tip along hand +Y, blade facing sideways),
    # shifted so our cloth grip sits where vanilla's grip band is
    "thirdperson_righthand": {"rotation": [0, 90, 0], "translation": [0, 3.2, 2], "scale": [S3] * 3},
    "thirdperson_lefthand": {"rotation": [0, -90, 0], "translation": [0, 3.2, 2], "scale": [S3] * 3},
    "firstperson_righthand": {"rotation": [-10, 90, 0], "translation": [3.13, 2.9, 0.13], "scale": [0.85] * 3},
    "firstperson_lefthand": {"rotation": [-10, -90, 0], "translation": [3.13, 2.9, 0.13], "scale": [0.85] * 3},
}

texdir = os.path.join(A, "textures", "item", "spear3d"); moddir = os.path.join(A, "models", "item", "spear3d")
shutil.rmtree(texdir, ignore_errors=True); shutil.rmtree(moddir, ignore_errors=True)
os.makedirs(texdir); os.makedirs(moddir)
renders = []
for tier in TIERS:
    tex, els = build(tier)
    for e in els:
        assert all(-16 <= c <= 32 for c in e["from"] + e["to"])
        for f in e["faces"].values(): assert all(0 <= u <= 16 for u in f["uv"])
    Image.fromarray(tex, "RGBA").save(os.path.join(texdir, f"{tier}_spear.png"))
    ref = f"minecraft:item/spear3d/{tier}_spear"
    with open(os.path.join(moddir, f"{tier}_spear.json"), "w") as f:
        json.dump({"textures": {"t": ref, "particle": f"minecraft:item/{tier}_spear"}, "gui_light": "side",
                   "elements": els, "display": DISPLAY}, f, indent=1)
    with open(os.path.join(A, "items", f"{tier}_spear.json"), "w") as f:
        json.dump({"model": {"type": "minecraft:model", "model": ref}, "swap_animation_scale": 1.95}, f, indent=2)
    texs = {"t": tex.astype(np.float32)}
    renders.append((R.render(els, texs, {"rotation": [25, 30, -45], "scale": [1.0] * 3}, size=440, extent=30),
                    R.render(els, texs, DISPLAY["gui"], size=48)))

sheet = Image.new("RGBA", (7 * 220, 430 + 70), (52, 56, 66, 255))
for i, (big, small) in enumerate(renders):
    im = Image.fromarray(big.astype(np.uint8), "RGBA").resize((300, 300), Image.LANCZOS)
    sheet.alpha_composite(im, (i * 220 - 40, 60))
    slot = Image.new("RGBA", (56, 56), (139, 139, 139, 255))
    slot.alpha_composite(Image.fromarray(small.astype(np.uint8), "RGBA"), (4, 4))
    sheet.alpha_composite(slot, (i * 220 + 82, 436))
sheet.convert("RGB").save(os.path.join(PREV, "Spears preview.png"))
print("ok")
