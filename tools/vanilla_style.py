"""Vanilla-faithful Spartan shield + jazz record player (1 texel per pixel, vanilla palettes/textures)."""
import json, math, os, sys, shutil, copy
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import model as R

OUT, PREV, REF = sys.argv[1], sys.argv[2], sys.argv[3]
A = os.path.join(OUT, "assets", "minecraft")

def img(n): return np.array(Image.open(os.path.join(REF, "jb", n + ".png")).convert("RGBA"))
def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
def pal(n, k=None):
    a = img(n).reshape(-1, 4); a = a[a[:, 3] > 0][:, :3]
    u = sorted({tuple(int(v) for v in p) for p in a}, key=lum)
    if k: u = [u[i] for i in np.linspace(0, len(u) - 1, k).round().astype(int)]
    return u
def save(a, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray(a.astype(np.uint8), "RGBA").save(path)

COP = pal("copper_block", 5)            # vanilla copper (bronze)
COP8 = pal("copper_block")
RED = pal("red_wool", 3)
IRON = pal("iron_block", 3)
GOLD = pal("gold_block", 5)
DOAK = pal("dark_oak_planks", 5)
BLK = pal("black_wool", 3)

# ======================================================================= SHIELD
SH = img("shield_base_nopattern")
back_planks = SH[1:23, 14:26]          # vanilla shield back (12x22)
rim_iron = tuple(int(v) for v in SH[0, 1, :3])
N = 32                                  # texture covers [-16,16] -> 1 texel per unit, uv = (x+16)/2
def tpx(i, j): return i + 0.5 - 16, 16 - (j + 0.5)    # texel centre -> model (x, y) on the front face

front = np.zeros((N, N, 4), np.uint8); backt = np.zeros((N, N, 4), np.uint8)
def seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay; t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)
for j in range(N):
    for i in range(N):
        x, y = tpx(i, j); r = math.hypot(x, y)
        if r > 10.6: continue
        # copper-block style: flat tones, one diagonal light band, darker toward bottom-right
        C8 = COP8
        c = C8[3]
        if -2.0 < x + y - 3 < 1.2: c = C8[5]
        if x + y < -8: c = C8[2]
        if r > 8.6:                                   # rim: lit top-left, shaded bottom-right
            c = C8[7] if (x + y) > 4 else (C8[1] if (x + y) < -4 else C8[5])
            if r > 9.7: c = C8[0]
        if 7.9 < r <= 8.6: c = (112, 54, 36)          # groove between rim and bowl
        d = min(seg(x, y, 0, 6.2, -4.6, -5.8), seg(x, y, 0, 6.2, 4.6, -5.8))
        if d < 1.05 and r < 8: c = RED[1] if d < 0.6 else RED[0]
        front[j, i, :3] = c; front[j, i, 3] = 255
        b = tuple(int(v) for v in back_planks[int(y + 11) % 22, int(x + 6) % 12, :3])
        if r > 9.6: b = rim_iron
        backt[j, i, :3] = b; backt[j, i, 3] = 255
for k in range(8):                                    # iron rivets on the rim
    a = k / 8 * 2 * math.pi + math.pi / 8
    i, j = int(16 + 9.1 * math.cos(a)), int(16 - 9.1 * math.sin(a))
    front[j, i, :3] = IRON[2]
save(front, os.path.join(A, "textures", "item", "hoplon", "front.png"))
save(backt, os.path.join(A, "textures", "item", "hoplon", "back.png"))
edge = np.zeros((16, 16, 4), np.uint8); edge[..., 3] = 255; edge[..., :3] = COP[1]; edge[::3, :, :3] = COP[2]
save(edge, os.path.join(A, "textures", "item", "hoplon", "edge.png"))
handle = np.zeros((16, 16, 4), np.uint8); handle[..., 3] = 255
handle[..., :3] = (125, 82, 50)                       # leather-wrapped
handle[::2, :, :3] = (101, 64, 38)
save(handle, os.path.join(A, "textures", "item", "hoplon", "leather.png"))
for f in ("hoplon/edge.png",):
    pass

def auto(face, f, t, reg):
    ox, oy, oz, S = reg; k = 16 / S
    x1, y1, z1 = (f[0] - ox) * k, (f[1] - oy) * k, (f[2] - oz) * k
    x2, y2, z2 = (t[0] - ox) * k, (t[1] - oy) * k, (t[2] - oz) * k
    uv = {"north": [16 - x2, 16 - y2, 16 - x1, 16 - y1], "south": [x1, 16 - y2, x2, 16 - y1],
          "east": [16 - z2, 16 - y2, 16 - z1, 16 - y1], "west": [z1, 16 - y2, z2, 16 - y1],
          "up": [x1, z1, x2, z2], "down": [x1, 16 - z2, x2, 16 - z1]}[face]
    return [round(min(16, max(0, v)), 4) for v in uv]
REG = (-16, -16, -16, 32)

def pixel_disc(r, z0, z1, south, north, side, els):
    for yi in range(-int(math.ceil(r)), int(math.ceil(r))):
        ym = yi + 0.5
        if abs(ym) >= r: continue
        h = math.floor(math.sqrt(r * r - ym * ym) + 0.5)
        if h <= 0: continue
        f, t = (-h, yi, z0), (h, yi + 1, z1)
        faces = {}
        for fc in ("south", "north", "east", "west", "up", "down"):
            tex = {"south": south, "north": north}.get(fc, side)
            if tex: faces[fc] = {"uv": auto(fc, f, t, REG), "texture": "#" + tex}
        els.append({"from": list(f), "to": list(t), "faces": faces})

sh_els = []
pixel_disc(10.5, 1, 2, "front", "back", "edge", sh_els)       # plate (same thickness/plane as vanilla)
pixel_disc(7.9, 2, 2.5, "front", None, "edge", sh_els)        # domed bowl, half a pixel proud
def hbox(f, t):
    sh_els.append({"from": list(f), "to": list(t), "faces": {fc: {"uv": auto(fc, f, t, REG), "texture": "#leather"}
                  for fc in ("north", "south", "east", "west", "up", "down")}})
hbox((-1, 2, -4), (1, 3, 1))      # upper post
hbox((-1, -3, -4), (1, -2, 1))    # lower post
hbox((-1, -3, -5), (1, 3, -4))    # grip bar -> 4x4 opening for the hand
for e in sh_els:
    for fd in e["faces"].values(): assert all(0 <= u <= 16 for u in fd["uv"])

van = json.load(open(os.path.join(REF, "v_shield.json"))); vblk = json.load(open(os.path.join(REF, "v_shield_blocking.json")))
TEXS = {k: "minecraft:item/hoplon/" + k for k in ("front", "back", "edge", "leather")}
TEXS["particle"] = "minecraft:item/hoplon/edge"
md = os.path.join(A, "models", "item")
json.dump({"textures": TEXS, "gui_light": "front", "elements": sh_els, "display": van["display"]},
          open(os.path.join(md, "spartan_shield.json"), "w"), indent=1)
db = copy.deepcopy(van["display"]); db.update(vblk["display"])
json.dump({"parent": "minecraft:item/spartan_shield", "display": db}, open(os.path.join(md, "spartan_shield_blocking.json"), "w"), indent=1)

# ======================================================================= RECORD PLAYER
TD = os.path.join(A, "textures", "block", "turntable")
shutil.rmtree(TD, ignore_errors=True); os.makedirs(TD)
DO = img("dark_oak_planks")[..., :3]
cab = np.zeros((16, 16, 4), np.uint8); cab[..., 3] = 255; cab[..., :3] = DO
# frame like the vanilla jukebox side, interior = black/gold speaker grille
for y in range(4, 16):
    for x in range(16):
        if 1 <= x <= 14 and 6 <= y <= 14:
            cab[y, x, :3] = (226, 182, 62) if (y in (6, 14) or x in (1, 14)) else ((30, 26, 28) if (x + y) % 2 else (20, 17, 19))
            if 7 <= y <= 13 and 2 <= x <= 13 and (x + y) % 2 == 0 and abs(x - 7.5) + abs(y - 10) < 3.6:
                cab[y, x, :3] = (190, 140, 40)           # brass diamond motif in the grille
cab[4, :, :3] = (226, 182, 62); cab[5, :, :3] = DOAK[1]; cab[15, :, :3] = DOAK[0]
cab[4, ::4, :3] = (250, 224, 110)
save(cab, os.path.join(TD, "cabinet.png"))
BR = [(126, 86, 22), (190, 140, 40), (226, 182, 62), (250, 224, 110)]   # brass
FE = [(70, 12, 22), (92, 18, 30), (108, 26, 38)]                          # burgundy felt
BK = [(20, 17, 19), (30, 26, 28), (44, 39, 42)]
WD = [DOAK[0], DOAK[1], DOAK[2]]
def tex(fn):
    a = np.zeros((16, 16, 4), np.uint8); a[..., 3] = 255
    for y in range(16):
        for x in range(16): a[y, x, :3] = fn(x, y)
    return a
rngv = np.random.default_rng(12)
deck = tex(lambda x, y: BR[1] if (x in (1, 14) and 1 <= y <= 14) or (y in (1, 14) and 1 <= x <= 14)
           else (WD[0] if (y % 4 == 3) else WD[1 + ((x * 7 + y * 3) % 5 == 0)]))
mat = tex(lambda x, y: FE[1] if (x * 5 + y * 3) % 7 else (FE[2] if (x + y) % 2 else FE[0]))
brass = tex(lambda x, y: BR[3] if (x + y) % 6 == 0 else (BR[1] if (x - y) % 6 == 3 else BR[2]))
black = tex(lambda x, y: BK[2] if (x + 2 * y) % 9 == 0 else BK[1])
for n, a in (("deck", deck), ("mat", mat), ("brass", brass), ("black", black)):
    save(a, os.path.join(TD, n + ".png"))
rim = np.zeros((16, 16, 4), np.uint8); rim[..., 3] = 255; rim[..., :3] = BR[2]
rim[2, ::2, :3] = BK[0]; rim[3, :, :3] = BR[1]
save(rim, os.path.join(TD, "platter_side.png"))
# 16x16 spinning record, block coordinates (centre 7,8; radius 6), 8 frames
frames = []
for f in range(8):
    a = np.zeros((16, 16, 4), np.uint8)
    ang = -f / 8 * 2 * math.pi
    for y in range(16):
        for x in range(16):
            dx, dy = x + 0.5 - 7, y + 0.5 - 8; r = math.hypot(dx, dy)
            if r > 6.3: continue
            c = (20, 17, 19)
            if r > 2.6 and int(r * 1.6) % 2 == 0: c = (30, 26, 28)                 # grooves
            if r > 2.6 and (abs(dx + dy) < 0.8 and r > 3.5): c = (52, 46, 50)      # static sheen
            if r <= 2.4:                                                       # gold label
                c = (190, 140, 40) if r > 1.7 else (92, 18, 30)
                la = math.atan2(dy, dx)
                if 0.7 < r <= 1.7 and abs((la - ang + math.pi) % (2 * math.pi) - math.pi) < 0.6: c = (250, 224, 110)
            if r < 0.75: c = IRON[2]
            a[y, x, :3] = c; a[y, x, 3] = 255
    frames.append(a)
save(np.concatenate(frames, 0), os.path.join(TD, "record.png"))
json.dump({"animation": {"frametime": 4}}, open(os.path.join(TD, "record.png.mcmeta"), "w"))

def box(f, t, tex, faces=None, rot=None, cull=None, skip=()):
    faces = faces or {}; cull = cull or {}
    e = {"from": list(f), "to": list(t), "faces": {}}
    if rot: e["rotation"] = rot
    for fc in ("north", "south", "east", "west", "up", "down"):
        if fc in skip: continue
        d = {"uv": auto(fc, f, t, (0, 0, 0, 16)), "texture": "#" + faces.get(fc, tex)}
        if fc in cull: d["cullface"] = cull[fc]
        e["faces"][fc] = d
    return e
def disc(y0, y1, side, top):
    return [box((xa, y0, za), (xb, y1, zb), side, faces={"up": top}, skip=("down",))
            for (xa, xb, za, zb) in [(1, 13, 4, 12), (3, 11, 2, 14), (2, 12, 3, 13)]]

TEX = {"cabinet": "minecraft:block/turntable/cabinet", "deck": "minecraft:block/turntable/deck",
       "bottom": "minecraft:block/dark_oak_planks", "gold": "minecraft:block/turntable/brass",
       "platter_side": "minecraft:block/turntable/platter_side", "mat": "minecraft:block/turntable/mat",
       "black": "minecraft:block/turntable/black", "record": "minecraft:block/turntable/record",
       "particle": "minecraft:block/turntable/cabinet"}
base = [box((0, 0, 0), (16, 12, 16), "cabinet", faces={"up": "deck", "down": "bottom"},
            cull={"north": "north", "south": "south", "east": "east", "west": "west", "down": "down"})]
base += disc(12, 13, "platter_side", "mat")
base.append(box((6.5, 13, 7.5), (7.5, 14, 8.5), "gold"))                     # spindle
base.append(box((13, 12, 2), (15, 14, 4), "black", faces={"up": "gold"}))   # tonearm base
base.append(box((13.5, 12, 11), (14.5, 14, 12), "black"))                    # arm rest
base.append(box((1, 12, 14), (2, 13, 15), "gold")); base.append(box((3, 12, 14), (4, 13, 15), "gold"))  # knobs
def arm(angle):
    rot = {"origin": [14, 14.5, 3], "axis": "y", "angle": angle} if angle else None
    return [box((13.5, 14, 3), (14.5, 15, 12), "gold", rot=rot),
            box((13, 13.5, 11.5), (15, 14.5, 13), "black", faces={"up": "gold"}, rot=rot),
            box((13, 14, 0.5), (15, 15.5, 2), "gold", rot=rot)]                   # counterweight
parked = arm(0)
playing = [box(b["from"], [b["to"][0], 13.5, b["to"][2]], "black", faces={"up": "record"}, skip=("down",))
           for b in disc(13, 13.5, "black", "record")] + arm(-22.5)
playing.append(box((6.5, 13.5, 7.5), (7.5, 14, 8.5), "gold"))
MD = os.path.join(A, "models", "block")
json.dump({"parent": "minecraft:block/block", "textures": TEX, "elements": base}, open(os.path.join(MD, "jukebox.json"), "w"), indent=1)
json.dump({"textures": TEX, "elements": parked}, open(os.path.join(MD, "jukebox_arm_parked.json"), "w"), indent=1)
json.dump({"textures": TEX, "elements": playing}, open(os.path.join(MD, "jukebox_record.json"), "w"), indent=1)

# ======================================================================= previews
def vt(n): return img(n).astype(np.float32)
ttex = {"cabinet": cab.astype(np.float32), "deck": deck.astype(np.float32), "bottom": vt("dark_oak_planks"),
        "gold": brass.astype(np.float32), "platter_side": rim.astype(np.float32), "mat": mat.astype(np.float32),
        "black": black.astype(np.float32), "record": frames[0].astype(np.float32)}
view = {"rotation": [30, 225, 0], "scale": [0.66] * 3}
p1 = R.render(base + parked, ttex, view, size=420); p2 = R.render(base + playing, ttex, view, size=420)
stex = {"front": front.astype(np.float32), "back": backt.astype(np.float32), "edge": edge.astype(np.float32), "leather": handle.astype(np.float32)}
cen = json.loads(json.dumps(sh_els))
for e in cen:
    for k in ("from", "to"): e[k][0] += 8; e[k][1] += 8; e[k][2] += 7
s1 = R.render(sh_els, stex, van["display"]["gui"], size=420)
s2 = R.render(cen, stex, {"rotation": [10, 25, 0], "scale": [0.62] * 3}, size=420)
s3 = R.render(cen, stex, {"rotation": [20, 240, 0], "scale": [0.62] * 3}, size=420)
sheet = Image.new("RGBA", (420 * 5, 420), (64, 70, 80, 255))
for i, im in enumerate((s1, s2, s3, p1, p2)):
    sheet.alpha_composite(Image.fromarray(im.astype(np.uint8), "RGBA"), (420 * i, 0))
sheet.convert("RGB").save(os.path.join(PREV, "Shield and record player preview.png"))
print("ok", len(sh_els), len(base))
