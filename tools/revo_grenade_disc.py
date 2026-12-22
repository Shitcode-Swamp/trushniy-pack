"""v1.1: Revo grenade (splash swiftness) + Leaf's Moshin song on the cat disc."""
import json, os, sys, shutil, copy
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import model as R

PACK, PREV, REF, OGG = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
A = os.path.join(PACK, "assets", "minecraft")
SONG = "4 Leafs, Moshin - Забуваю як з тобою дихать"
DISC_NAME = "Leaf's Moshin"

# ------------------------------------------------------------------ Revo grenade
can = json.load(open(os.path.join(A, "models", "item", "revo_can.json")))
lab = np.array(Image.open(os.path.join(A, "textures", "item", "revo_can", "label.png")).convert("RGBA"))
g = lab.copy()
for x in range(32):                                    # yellow-black hazard tape round the bottom
    for y in (13, 14):
        g[y, x, :3] = (250, 206, 40) if ((x + y) // 2) % 2 == 0 else (24, 22, 24)
for (x, y) in ((2, 1), (29, 2), (6, 1), (26, 1), (10, 2), (22, 1)):   # fizz leaking out at the top
    g[y, x, :3] = (255, 220, 232)
TD = os.path.join(A, "textures", "item", "revo_grenade"); shutil.rmtree(TD, ignore_errors=True); os.makedirs(TD)
Image.fromarray(g, "RGBA").save(os.path.join(TD, "label.png"))
for k in ("top", "bottom"):
    shutil.copy(os.path.join(A, "textures", "item", "revo_can", k + ".png"), os.path.join(TD, k + ".png"))
def solid(c1, c2):
    a = np.zeros((16, 16, 4), np.uint8); a[..., 3] = 255
    for y in range(16):
        for x in range(16): a[y, x, :3] = c1 if (x + y) % 3 else c2
    return a
Image.fromarray(solid((70, 76, 52), (92, 98, 66)), "RGBA").save(os.path.join(TD, "lever.png"))     # olive striker lever
Image.fromarray(solid((44, 44, 48), (64, 64, 70)), "RGBA").save(os.path.join(TD, "fuse.png"))
Image.fromarray(solid((196, 198, 204), (232, 234, 238)), "RGBA").save(os.path.join(TD, "ring.png"))

def box(f, t, tx):
    dx, dy, dz = t[0] - f[0], t[1] - f[1], t[2] - f[2]
    dims = {"north": (dx, dy), "south": (dx, dy), "east": (dz, dy), "west": (dz, dy), "up": (dx, dz), "down": (dx, dz)}
    return {"from": list(f), "to": list(t), "faces": {fc: {"uv": [0, 0, min(16, w), min(16, h)], "texture": "#" + tx} for fc, (w, h) in dims.items()}}
els = copy.deepcopy(can["elements"])
els += [
    box((7, 16, 7), (9, 17, 9), "fuse"),                # fuse head on the can
    box((9, 16, 7), (13, 17, 9), "lever"),              # striker lever over the top...
    box((12, 9, 7), (13, 16, 9), "lever"),              # ...and down the side
    box((6, 16, 8), (7, 17, 9), "ring"),                # pin
    box((3, 16, 8), (4, 19, 9), "ring"), box((5, 16, 8), (6, 19, 9), "ring"),   # pull ring (with a hole)
    box((4, 18, 8), (5, 19, 9), "ring"), box((4, 16, 8), (5, 17, 9), "ring"),
]
disp = copy.deepcopy(can["display"])
disp["gui"] = {"rotation": [15, 225, 0], "translation": [0, -1.5, 0], "scale": [0.72, 0.72, 0.72]}
tex = {"label": "minecraft:item/revo_grenade/label", "top": "minecraft:item/revo_grenade/top",
       "bottom": "minecraft:item/revo_grenade/bottom", "lever": "minecraft:item/revo_grenade/lever",
       "fuse": "minecraft:item/revo_grenade/fuse", "ring": "minecraft:item/revo_grenade/ring",
       "particle": "minecraft:item/revo_grenade/label"}
json.dump({"textures": tex, "elements": els, "display": disp}, open(os.path.join(A, "models", "item", "revo_grenade.json"), "w"), indent=1)
van_splash = json.load(open(os.path.join(REF, "v_items_splash.json")))["model"]
json.dump({"model": {"type": "minecraft:select", "property": "minecraft:component", "component": "minecraft:potion_contents",
                     "cases": [{"when": [{"potion": "minecraft:swiftness"}, {"potion": "minecraft:long_swiftness"},
                                         {"potion": "minecraft:strong_swiftness"}],
                                "model": {"type": "minecraft:model", "model": "minecraft:item/revo_grenade"}}],
                     "fallback": van_splash}}, open(os.path.join(A, "items", "splash_potion.json"), "w"), indent=2)

# ------------------------------------------------------------------ Leaf's Moshin on the cat disc
sd = os.path.join(A, "sounds", "records"); os.makedirs(sd, exist_ok=True)
shutil.copy(OGG, os.path.join(sd, "leafs_moshin.ogg"))
sj = json.load(open(os.path.join(A, "sounds.json"), encoding="utf-8"))
sj["music_disc.cat"] = {"replace": True, "sounds": [{"name": "minecraft:records/leafs_moshin", "stream": True}]}
json.dump(sj, open(os.path.join(A, "sounds.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
cat = np.array(Image.open(os.path.join(REF, "jb", "music_disc_cat.png")).convert("RGBA"))
d = cat.copy()
GOLD, LEAF, LEAF2 = (236, 204, 84), (64, 176, 56), (36, 120, 32)
for (x, y) in ((6, 6), (7, 6), (8, 6), (5, 7), (6, 7), (8, 7), (9, 7), (6, 8), (7, 8), (8, 8)): d[y, x, :3] = GOLD
for (x, y) in ((6, 6), (8, 6), (6, 8), (8, 8)): d[y, x, :3] = LEAF        # four leaves round the hole
for (x, y) in ((5, 7), (9, 7)): d[y, x, :3] = LEAF2
os.makedirs(os.path.join(A, "textures", "item"), exist_ok=True)
Image.fromarray(d, "RGBA").save(os.path.join(A, "textures", "item", "music_disc_leafs_moshin.png"))
json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": "minecraft:item/music_disc_leafs_moshin"}},
          open(os.path.join(A, "models", "item", "music_disc_leafs_moshin.json"), "w"), indent=2)
names = list(dict.fromkeys([DISC_NAME, DISC_NAME.lower(), DISC_NAME.upper(), "Leafs Moshin", "leafs moshin"]))
json.dump({"model": {"type": "minecraft:select", "property": "minecraft:component", "component": "minecraft:custom_name",
                     "cases": [{"when": names, "model": {"type": "minecraft:model", "model": "minecraft:item/music_disc_leafs_moshin"}}],
                     "fallback": {"type": "minecraft:model", "model": "minecraft:item/music_disc_cat"}}},
          open(os.path.join(A, "items", "music_disc_cat.json"), "w"), indent=2)

# ------------------------------------------------------------------ names
L = {"en_us": "Revo Grenade", "en_gb": "Revo Grenade", "uk_ua": "Revo-граната", "ru_ru": "Revo-граната"}
for lang, n in L.items():
    p = os.path.join(A, "lang", lang + ".json")
    dd = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    dd["item.minecraft.splash_potion.effect.swiftness"] = n
    dd["jukebox_song.minecraft.cat"] = SONG
    dd["item.minecraft.music_disc_cat.desc"] = SONG
    json.dump(dd, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
wl = os.path.join(PACK, "wine_list.txt"); s = open(wl, encoding="utf-8").read()
if DISC_NAME not in s:
    s += "Leaf's Moshin          Rename the cat music disc -> four-leaf-clover label.\n"
    open(wl, "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ preview
tx = {k: np.array(Image.open(os.path.join(A, "textures", v.split(":")[1] + ".png")).convert("RGBA")).astype(np.float32)
      for k, v in tex.items() if k != "particle"}
big = R.render(els, tx, {"rotation": [12, 225, 0], "translation": [0, -1.5, 0], "scale": [0.8] * 3}, size=360, extent=20)
sm = R.render(els, tx, disp["gui"], size=48)
sheet = Image.new("RGBA", (360 + 300, 360), (70, 90, 110, 255))
sheet.alpha_composite(Image.fromarray(big.astype(np.uint8), "RGBA"), (0, 0))
slot = Image.new("RGBA", (56, 56), (139, 139, 139, 255)); slot.alpha_composite(Image.fromarray(sm.astype(np.uint8), "RGBA"), (4, 4))
sheet.alpha_composite(slot, (380, 60))
for i, im in enumerate((cat, d)):
    sheet.alpha_composite(Image.fromarray(im, "RGBA").resize((112, 112), Image.NEAREST), (380 + i * 130, 200))
sheet.convert("RGB").save(os.path.join(PREV, "v1.1 preview.png"))
print("ok", len(els))
