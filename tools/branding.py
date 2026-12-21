"""Trushniy Pack: pack.png + cover image, rendered from the pack's own models."""
import json, os, sys
import numpy as np
import cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import model as R

OUT, PREV = sys.argv[1], sys.argv[2]
A = os.path.join(OUT, "assets", "minecraft")

def load(model_path):
    m = json.load(open(os.path.join(A, "models", model_path + ".json")))
    texs = {}
    for k, v in m["textures"].items():
        p = os.path.join(A, "textures", v.split(":")[1] + ".png")
        if not os.path.exists(p): continue   # vanilla particle textures
        texs[k] = np.array(Image.open(p).convert("RGBA")).astype(np.float32)
    return m["elements"], texs

def render(model_path, disp, size, extent=16):
    els, texs = load(model_path)
    return Image.fromarray(R.render(els, texs, disp, size=size, extent=extent).astype(np.uint8), "RGBA")

# ---------------------------------------------------------------- 5x7 pixel font
F = {
 "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
 "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
 "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
 "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
 "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
 "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
 "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
 "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
 "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
 "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
 "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
 "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
 "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
 "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
 "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
 "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
 "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
 "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
 "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
 "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
 "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
 "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
 "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
 "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
 "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
 "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
 ".": ["0", "0", "0", "0", "0", "0", "1"],
 "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
 " ": ["000"] * 7,
}

def pixel_text(s, scale, face, shade_top, shade_bot, outline=(30, 20, 18), depth=1):
    """Minecraft-logo-ish letters: vertical gradient face, dark outline, drop extrusion."""
    glyphs = [F[ch] for ch in s]
    W = sum(len(g[0]) + 1 for g in glyphs) - 1
    mask = np.zeros((7, W), bool)
    x = 0
    for g in glyphs:
        for j, row in enumerate(g):
            for i, c in enumerate(row):
                if c == "1": mask[j, x + i] = True
        x += len(g[0]) + 1
    pad = 2 + depth
    big = np.zeros(((7 + 2 * pad) * scale, (W + 2 * pad) * scale, 4), np.uint8)
    def stamp(m, color, dx, dy):
        for j, i in zip(*np.nonzero(m)):
            y0, x0 = (j + pad + dy) * scale, (i + pad + dx) * scale
            big[y0:y0 + scale, x0:x0 + scale] = (*color, 255)
    out = np.zeros_like(mask)
    out_m = np.pad(mask, 1)
    dil = np.zeros_like(out_m)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            dil |= np.roll(np.roll(out_m, dy, 0), dx, 1)
    for d in range(depth, 0, -1):
        stamp(dil[1:-1, 1:-1], outline, d, d)
    stamp(dil[1:-1, 1:-1], outline, 0, 0)
    # face with per-row gradient
    for j in range(7):
        row = np.zeros_like(mask); row[j] = mask[j]
        t = j / 6
        col = tuple(int(shade_top[k] * (1 - t) + shade_bot[k] * t) for k in range(3))
        stamp(row, col, 0, 0)
    # top highlight pixels
    hi = mask & ~np.roll(mask, 1, 0); hi[0] = mask[0]
    hl = np.zeros(((7 + 2 * pad) * scale, (W + 2 * pad) * scale), bool)
    for j, i in zip(*np.nonzero(hi)):
        y0, x0 = (j + pad) * scale, (i + pad) * scale
        big[y0:y0 + max(1, scale // 3), x0:x0 + scale] = (*face, 255)
    return Image.fromarray(big, "RGBA")

def background(w, h):
    y = np.linspace(0, 1, h)[:, None, None]
    top = np.array([46, 28, 60]); mid = np.array([170, 72, 60]); bot = np.array([246, 170, 80])
    col = np.where(y < 0.6, top + (mid - top) * (y / 0.6), mid + (bot - mid) * ((y - 0.6) / 0.4))
    img = np.repeat(col, w, 1).astype(np.float32)
    # chunky pixel sun + dithering blocks
    blk = max(4, w // 64)
    small = cv2.resize(img, (w // blk, h // blk), interpolation=cv2.INTER_AREA)
    rng = np.random.default_rng(5)
    small += rng.integers(-6, 7, small.shape[:2])[..., None]
    img = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
    cx, cy, r = int(w * 0.72), int(h * 0.62), int(min(w, h) * 0.22)
    yy, xx = np.mgrid[0:h, 0:w]
    sun = ((xx // blk - cx // blk) ** 2 + (yy // blk - cy // blk) ** 2) <= (r // blk) ** 2
    img[sun] = img[sun] * 0.25 + np.array([255, 220, 130]) * 0.75
    # blocky hills silhouette
    hx = np.arange(0, w, blk)
    hgt = (h * 0.78 + h * 0.06 * np.sin(hx / w * 7) + h * 0.03 * np.sin(hx / w * 19)).astype(int)
    for i, x0 in enumerate(hx):
        hh = hgt[i] - hgt[i] % blk
        img[hh:, x0:x0 + blk] = (40, 26, 44)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

def shadow(img, off, blur, alpha=0.55):
    a = np.array(img)[..., 3].astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), blur) * alpha
    s = np.zeros((*a.shape, 4), np.uint8); s[..., 3] = a.clip(0, 255).astype(np.uint8)
    return Image.fromarray(s, "RGBA"), off

def compose(W, H, title_scale, sub=None):
    bg = background(W, H)
    S = min(W, H)
    spear = render("item/spear3d/diamond_spear", {"rotation": [20, 25, -45], "scale": [1] * 3}, int(S * 1.05), extent=30)
    cam = render("item/photo_camera", {"rotation": [22, 207, 0], "scale": [1] * 3}, int(S * 0.62))
    bottle = render("item/wine/dom_creeperignon", {"rotation": [14, 200, -8], "scale": [1] * 3}, int(S * 0.62))
    bottle2 = render("item/wine/chateau_mooton", {"rotation": [14, 160, 8], "scale": [1] * 3}, int(S * 0.55))
    layers = []
    if W > H:   # cover: objects on the right, title on the left
        layers = [(spear, (int(W * 0.44), int(H * 0.04))), (bottle2, (int(W * 0.47), int(H * 0.30))),
                  (bottle, (int(W * 0.67), int(H * 0.27))), (cam, (int(W * 0.53), int(H * 0.42)))]
    else:       # square icon
        layers = [(spear, (int(-S * 0.02), int(-S * 0.08))), (bottle2, (int(S * 0.02), int(S * 0.32))),
                  (bottle, (int(S * 0.52), int(S * 0.30))), (cam, (int(S * 0.20), int(S * 0.44)))]
    for im, (x, y) in layers:
        sh, _ = shadow(im, 0, max(2, S // 80))
        bg.alpha_composite(sh, (x + S // 60, y + S // 45))
        bg.alpha_composite(im, (x, y))
    title = pixel_text("TRUSHNIY", title_scale, (255, 246, 200), (255, 214, 90), (214, 110, 40), depth=2)
    if W > H:
        bg.alpha_composite(title, (int(W * 0.04), int(H * 0.16)))
        pack = pixel_text("PACK", title_scale, (240, 240, 250), (200, 200, 214), (120, 120, 140), depth=2)
        bg.alpha_composite(pack, (int(W * 0.04), int(H * 0.16) + title.height - title_scale * 2))
        if sub:
            y = int(H * 0.16) + 2 * title.height + title_scale
            for line in sub:
                t = pixel_text(line, max(2, title_scale // 3), (255, 255, 255), (250, 236, 210), (220, 190, 160), depth=1)
                bg.alpha_composite(t, (int(W * 0.045), y)); y += t.height
    else:
        bg.alpha_composite(title, ((W - title.width) // 2, int(H * 0.02)))
    return bg

icon = compose(512, 512, 9)
icon.resize((256, 256), Image.LANCZOS).convert("RGB").save(os.path.join(OUT, "pack.png"))
icon.convert("RGB").save(os.path.join(PREV, "pack_icon_512.png"))
cover = compose(1600, 900, 16, sub=["CAMERA + C418 MUSIC", "WINE CELLAR + 3D SPEARS", "FOR 26.2"])
cover.convert("RGB").save(os.path.join(PREV, "Trushniy Pack cover.png"))
print("ok")
