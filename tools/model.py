"""3D photo camera model + textures + a tiny software renderer for previews."""
import json, math, os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

RNG = np.random.default_rng(7)
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# ---------------------------------------------------------------- textures
def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(img.astype(np.uint8), "RGBA").save(path)

def rgba(rgb, a=255):
    h, w = rgb.shape[:2]
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = np.clip(rgb, 0, 255)
    out[..., 3] = a
    return out

def tex_leather(n=64):
    r = RNG.random((n, n)).astype(np.float32)
    big = cv2.GaussianBlur(np.tile(r, (3, 3)), (0, 0), 0.9)[n:2 * n, n:2 * n]
    big = (big - big.min()) / (big.max() - big.min())
    pebble = np.where(big > 0.5, 1.0, 0.0)
    edge = cv2.Laplacian(np.tile(big, (3, 3)), cv2.CV_32F)[n:2 * n, n:2 * n]
    v = 28 + pebble * 6 - np.clip(edge * 40, -4, 4) + (RNG.random((n, n)) - .5) * 4
    rgb = np.stack([v * 1.04, v * 0.98, v * 0.95], -1)
    return rgba(rgb)

def tex_chrome(n=64):
    y = np.linspace(0, 1, n)[:, None]
    base = 212 - 55 * (0.5 - 0.5 * np.cos(y * math.pi * 2)) * np.ones((1, n))
    rows = cv2.GaussianBlur((RNG.random((n, 1)).astype(np.float32) - .5) * 26, (1, 0), 0.8)
    v = base + rows + (RNG.random((n, n)) - .5) * 5
    rgb = np.stack([v * 0.97, v * 0.99, v * 1.03], -1)
    return rgba(rgb)

def tex_black(n=64):
    v = 36 + (RNG.random((n, n)) - .5) * 6
    return rgba(np.stack([v, v, v * 1.05], -1))

def tex_knurl(n=64):
    yy, xx = np.mgrid[0:n, 0:n]
    d1 = ((xx + yy) % 4 == 0)
    d2 = ((xx - yy) % 4 == 0)
    v = np.full((n, n), 30.0)
    v[d1 | d2] = 62
    v[d1 & d2] = 80
    return rgba(np.stack([v, v, v * 1.04], -1))

def tex_chrome_ribs(n=64):
    c = tex_chrome(n)
    xx = np.arange(n)[None, :]
    rib = np.where(xx % 3 == 0, 0.62, 1.0)
    c[..., :3] *= rib[..., None]
    return c

def tex_aperture_ring(n=64):
    c = tex_black(n)
    yy, xx = np.mgrid[0:n, 0:n]
    dots = ((xx % 8) == 3) & ((yy % 16) == 8)
    c[dots] = [235, 235, 235, 255]
    c[(xx % 8 == 3) & ((yy % 16) == 9)] = [200, 60, 40, 255]
    return c

def tex_lens_ring(n=64):
    """Front of the lens: black ring with markings and a transparent hole (glass behind)."""
    img = Image.new("RGBA", (n * 4, n * 4), (24, 24, 26, 255))
    d = ImageDraw.Draw(img)
    c = n * 2
    s = 4
    d.ellipse([c - 30 * s, c - 30 * s, c + 30 * s, c + 30 * s], outline=(70, 70, 74, 255), width=s)
    d.ellipse([c - 27.5 * s, c - 27.5 * s, c + 27.5 * s, c + 27.5 * s], outline=(210, 210, 210, 255), width=2)
    for k in range(36):
        a = k / 36 * 2 * math.pi
        r1, r2 = 28.2 * s, (29.6 if k % 3 == 0 else 28.9) * s
        d.line([c + r1 * math.cos(a), c + r1 * math.sin(a), c + r2 * math.cos(a), c + r2 * math.sin(a)],
               fill=(225, 225, 225, 255), width=3)
    d.ellipse([c - 24.5 * s, c - 24.5 * s, c + 24.5 * s, c + 24.5 * s], fill=(0, 0, 0, 0))
    img = img.resize((n, n), Image.LANCZOS)
    a = np.array(img).astype(np.float32)
    a[..., 3] = np.where(a[..., 3] > 128, 255, 0)
    return a

def tex_glass(n=64):
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    c = (n - 1) / 2
    r = np.hypot(xx - c, yy - c) / (n / 2)
    rgb = np.zeros((n, n, 3), np.float32)
    rgb[..., 0] = 18 + 55 * r ** 2
    rgb[..., 1] = 22 + 20 * r ** 2
    rgb[..., 2] = 40 + 70 * r ** 2
    ring = np.abs(r - 0.42) < 0.05
    rgb[ring] *= 0.45
    inner = r < 0.2
    rgb[inner] = rgb[inner] * 0.5 + np.array([20, 60, 50]) * 0.5
    # reflections
    ang = np.arctan2(yy - c, xx - c)
    arc = (np.abs(r - 0.72) < 0.07) & (ang > -2.6) & (ang < -1.6)
    rgb[arc] = [225, 230, 240]
    spot = np.hypot(xx - c * 1.35, yy - c * 1.3) < n * 0.05
    rgb[spot] = [190, 150, 255]
    spot2 = np.hypot(xx - c * 0.7, yy - c * 0.62) < n * 0.04
    rgb[spot2] = [160, 255, 200]
    out = rgba(rgb)
    out[..., 3] = np.where(r <= 1.0, 255, 0)
    return out

def tex_logo(w=64, h=32):
    base = tex_chrome(64)[:h, :w].copy()
    img = Image.fromarray(base.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT_B, 15)
    txt = "KADR"
    bb = d.textbbox((0, 0), txt, font=f)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1] + 1), txt,
           font=f, fill=(20, 20, 22, 255))
    d.rectangle([4, h - 5, w - 5, h - 4], fill=(150, 30, 30, 255))
    return np.array(img).astype(np.float32)

def tex_eyepiece(n=64):
    img = Image.new("RGBA", (n, n), (28, 28, 30, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([12, 12, n - 13, n - 13], radius=10, fill=(8, 10, 16, 255), outline=(55, 55, 60, 255), width=2)
    d.line([20, 20, 30, 18], fill=(120, 130, 160, 255), width=3)
    return np.array(img).astype(np.float32)

def tex_dial_top(n=64):
    base = tex_chrome(n)
    img = Image.fromarray(base.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(img)
    c = n / 2
    for k in range(12):
        a = k / 12 * 2 * math.pi
        d.line([c + 18 * math.cos(a), c + 18 * math.sin(a), c + 27 * math.cos(a), c + 27 * math.sin(a)],
               fill=(25, 25, 25, 255), width=3)
    d.ellipse([c - 12, c - 12, c + 12, c + 12], outline=(80, 80, 85, 255), width=2)
    d.polygon([(c - 4, 2), (c + 4, 2), (c, 10)], fill=(190, 30, 30, 255))
    return np.array(img).astype(np.float32)

def tex_icon16():
    """Flat 16x16 fallback icon (vanilla item texture path)."""
    P = {".": (0, 0, 0, 0), "k": (25, 25, 28, 255), "d": (45, 44, 46, 255), "s": (200, 203, 208, 255),
         "g": (140, 144, 150, 255), "b": (40, 50, 95, 255), "w": (235, 240, 255, 255), "r": (200, 40, 35, 255),
         "l": (90, 80, 150, 255)}
    rows = [
        "................",
        "................",
        "......ssss......",
        "..kk.sggggs.rr..",
        ".ssssssssssssss.",
        ".sggggggggggggs.",
        ".dkkkkgkkgkkkkd.",
        ".dkkkgbbbbgkkkd.",
        ".dkkgbwlllbgkkd.",
        ".dkkgblbbbbgkkd.",
        ".dkkgbbbllbgkkd.",
        ".dkkkgbbbbgkkkd.",
        ".dkkkkgggkkkkkd.",
        ".ssssssssssssss.",
        "................",
        "................",
    ]
    a = np.array([[P[ch] for ch in row] for row in rows], np.float32)
    return a

TEXTURES = {
    "leather": tex_leather, "chrome": tex_chrome, "black": tex_black, "knurl": tex_knurl,
    "ribs": tex_chrome_ribs, "aperture": tex_aperture_ring, "lens_ring": tex_lens_ring,
    "glass": tex_glass, "logo": tex_logo, "eyepiece": tex_eyepiece, "dial": tex_dial_top,
}

# ---------------------------------------------------------------- geometry
FACES = ["north", "south", "east", "west", "up", "down"]

def auto_uv(face, f, t, reg=None):
    """Position-consistent UVs (same mapping vanilla uses when 'uv' is omitted),
    optionally relative to a sub-region (ox, oy, oz, size)."""
    if reg is None:
        reg = (0, 0, 0, 16)
    ox, oy, oz, S = reg
    k = 16.0 / S
    x1, y1, z1 = (f[0] - ox) * k, (f[1] - oy) * k, (f[2] - oz) * k
    x2, y2, z2 = (t[0] - ox) * k, (t[1] - oy) * k, (t[2] - oz) * k
    uv = {
        "north": [16 - x2, 16 - y2, 16 - x1, 16 - y1],
        "south": [x1, 16 - y2, x2, 16 - y1],
        "east": [16 - z2, 16 - y2, 16 - z1, 16 - y1],
        "west": [z1, 16 - y2, z2, 16 - y1],
        "up": [x1, z1, x2, z2],
        "down": [x1, 16 - z2, x2, 16 - z1],
    }[face]
    return [round(min(16, max(0, v)), 4) for v in uv]

ELEMENTS = []

def box(name, f, t, tex, faces=None, reg=None, rot=None, uvs=None, skip=()):
    """tex: default texture var; faces: per-face overrides {face: texvar};
    uvs: per-face explicit uv; reg: per-texture region for position-consistent mapping."""
    faces = faces or {}
    uvs = uvs or {}
    reg = reg or {}
    el = {"name": name, "from": list(f), "to": list(t), "faces": {}}
    if rot:
        el["rotation"] = rot
    for fc in FACES:
        if fc in skip:
            continue
        tv = faces.get(fc, tex)
        uv = uvs.get(fc) or auto_uv(fc, f, t, reg.get(tv))
        el["faces"][fc] = {"uv": uv, "texture": "#" + tv}
    ELEMENTS.append(el)

def cross(name, cx, cy, r, z1, z2, tex, faces=None, reg=None, k=0.68, eps=0.0):
    """Round-ish cylinder along Z built from two overlapping boxes (pixel-art circle)."""
    h = r * k
    box(name + "_w", (cx - r, cy - h, z1), (cx + r, cy + h, z2), tex, faces, reg)
    box(name + "_t", (cx - h, cy - r, z1 + eps), (cx + h, cy + r, z2 - eps), tex, faces, reg)

LX, LY = 8.0, 6.75   # lens axis

def build_geometry():
    ELEMENTS.clear()
    # body
    box("bottom_plate", (1, 2.5, 6), (15, 3, 11), "chrome")
    box("body", (1, 3, 6), (15, 10, 11), "leather", faces={"east": "chrome", "west": "chrome"})
    box("top_plate", (1, 10, 6), (15, 11.5, 11), "chrome")
    # prism housing
    box("prism_base", (5, 11.5, 7), (11, 12.5, 10.6), "chrome")
    box("prism", (5.2, 10.8, 7.25), (10.8, 13.8, 10.25), "chrome",
        faces={"north": "logo"}, uvs={"north": [0, 0, 16, 16]},
        rot={"origin": [8, 12.3, 8.75], "axis": "x", "angle": 45})
    box("shoe", (6.6, 13.7, 8.0), (9.4, 14.1, 9.5), "black")
    box("eyepiece", (6.5, 11.3, 10.6), (9.5, 13.5, 11.8), "black",
        faces={"south": "eyepiece"}, uvs={"south": [0, 0, 16, 16]})
    # right side (+X): shutter dial, release button, advance lever
    box("speed_dial", (10.9, 11.5, 7.3), (13.7, 12.4, 10.1), "ribs",
        faces={"up": "dial"}, uvs={"up": [0, 0, 16, 16]})
    box("release", (11.9, 12.4, 8.3), (12.7, 13.1, 9.1), "chrome")
    box("lever", (12.2, 11.55, 9.9), (15.3, 11.95, 10.6), "black")
    box("lever_tip", (15.3, 11.45, 9.85), (15.9, 12.05, 10.65), "chrome")
    # left side (-X): rewind knob
    box("rewind", (2.0, 11.5, 7.4), (4.6, 12.9, 10.0), "knurl", faces={"up": "black"})
    box("rewind_crank", (2.9, 12.9, 8.3), (3.7, 13.2, 9.1), "chrome")
    # strap lugs
    box("lug_r", (15, 9.0, 8.2), (15.5, 9.9, 9.0), "chrome")
    box("lug_l", (0.5, 9.0, 8.2), (1, 9.9, 9.0), "chrome")
    # self-timer lever + front details
    box("timer", (2.0, 8.0, 5.6), (3.0, 9.4, 6.0), "black")
    # lens
    lens_reg = lambda r: (LX - r, LY - r, 0, 2 * r)
    cross("mount", LX, LY, 3.45, 5.3, 6.0, "chrome", eps=0.02)
    cross("aperture", LX, LY, 3.25, 4.4, 5.3, "aperture", faces={"north": "black"}, eps=0.02)
    cross("focus", LX, LY, 3.35, 2.6, 4.4, "knurl", faces={"north": "black"}, eps=0.02)
    cross("front", LX, LY, 3.05, 1.8, 2.6, "black",
          faces={"north": "lens_ring"}, reg={"lens_ring": lens_reg(3.05)}, eps=0.0)
    g = 3.05 * 25.0 / 32.0  # glass radius slightly larger than the hole
    box("glass", (LX - g, LY - g, 2.1), (LX + g, LY + g, 2.15), "glass",
        uvs={"north": [0, 0, 16, 16]}, skip=("south", "east", "west", "up", "down"))

# shift so the model is centred in the 16-unit cube (UVs already computed on unshifted coords)
SHIFT = None

def centred_elements():
    global SHIFT
    pts = []
    for el in ELEMENTS:
        for P in corners(el):
            pts.append(P)
    pts = np.array(pts)
    lo, hi = pts.min(0), pts.max(0)
    SHIFT = np.round(8 - (lo + hi) / 2, 3)
    out = []
    for el in ELEMENTS:
        e = json.loads(json.dumps(el))
        e["from"] = [round(a + s, 4) for a, s in zip(el["from"], SHIFT)]
        e["to"] = [round(a + s, 4) for a, s in zip(el["to"], SHIFT)]
        if "rotation" in e:
            e["rotation"]["origin"] = [round(a + s, 4) for a, s in zip(el["rotation"]["origin"], SHIFT)]
        out.append(e)
    return out, lo + SHIFT, hi + SHIFT

def rot_matrix(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

def corners(el):
    f, t = np.array(el["from"], float), np.array(el["to"], float)
    pts = [np.array([x, y, z]) for x in (f[0], t[0]) for y in (f[1], t[1]) for z in (f[2], t[2])]
    if "rotation" in el:
        R = rot_matrix(el["rotation"]["axis"], el["rotation"]["angle"])
        o = np.array(el["rotation"]["origin"], float)
        pts = [R @ (p - o) + o for p in pts]
    return pts

def face_geom(el, fc):
    x1, y1, z1 = el["from"]
    x2, y2, z2 = el["to"]
    P0, Eu, Ev, N = {
        "north": ((x2, y2, z1), (x1 - x2, 0, 0), (0, y1 - y2, 0), (0, 0, -1)),
        "south": ((x1, y2, z2), (x2 - x1, 0, 0), (0, y1 - y2, 0), (0, 0, 1)),
        "east": ((x2, y2, z2), (0, 0, z1 - z2), (0, y1 - y2, 0), (1, 0, 0)),
        "west": ((x1, y2, z1), (0, 0, z2 - z1), (0, y1 - y2, 0), (-1, 0, 0)),
        "up": ((x1, y2, z1), (x2 - x1, 0, 0), (0, 0, z2 - z1), (0, 1, 0)),
        "down": ((x1, y1, z2), (x2 - x1, 0, 0), (0, 0, z1 - z2), (0, -1, 0)),
    }[fc]
    P0, Eu, Ev, N = map(lambda v: np.array(v, float), (P0, Eu, Ev, N))
    if "rotation" in el:
        R = rot_matrix(el["rotation"]["axis"], el["rotation"]["angle"])
        o = np.array(el["rotation"]["origin"], float)
        P0 = R @ (P0 - o) + o
        Eu, Ev, N = R @ Eu, R @ Ev, R @ N
    return P0, Eu, Ev, N

def display_matrix(d):
    """Minecraft ItemTransform: translate, rotate (XYZ -> R = Rx*Ry*Rz), scale; pivot at model centre."""
    rx, ry, rz = d.get("rotation", [0, 0, 0])
    R = rot_matrix("x", rx) @ rot_matrix("y", ry) @ rot_matrix("z", rz)
    S = np.diag(d.get("scale", [1, 1, 1]))
    T = np.array(d.get("translation", [0, 0, 0]), float)
    return R @ S, T

def render(elements, textures, disp, size=256, extent=16.0, bg=(0, 0, 0, 0), light=True):
    """Orthographic GUI-style render: viewer at +Z, +Y up. Units: 'extent' model units span the image."""
    M, T = display_matrix(disp)
    img = np.zeros((size, size, 4), np.float32)
    img[...] = bg
    zbuf = np.full((size, size), -1e9, np.float32)
    k = size / extent
    L = np.array([-0.35, 0.75, 0.55]); L /= np.linalg.norm(L)
    ys, xs = np.mgrid[0:size, 0:size].astype(np.float32) + 0.5
    for el in elements:
        for fc, fd in el["faces"].items():
            P0, Eu, Ev, N = face_geom(el, fc)
            P0 = M @ (P0 - 8) + T
            Eu, Ev = M @ Eu, M @ Ev
            Nn = M @ N
            Nn /= np.linalg.norm(Nn)
            if Nn[2] <= 1e-4:
                continue  # back-face cull
            # screen: sx = (x)*k + size/2, sy = size/2 - y*k
            A = np.array([[Eu[0] * k, Ev[0] * k], [-Eu[1] * k, -Ev[1] * k]])
            if abs(np.linalg.det(A)) < 1e-9:
                continue
            Ai = np.linalg.inv(A)
            sx0, sy0 = P0[0] * k + size / 2, size / 2 - P0[1] * k
            cs = [(sx0, sy0), (sx0 + A[0, 0], sy0 + A[1, 0]), (sx0 + A[0, 1], sy0 + A[1, 1]),
                  (sx0 + A[0, 0] + A[0, 1], sy0 + A[1, 0] + A[1, 1])]
            xmn = max(0, int(min(c[0] for c in cs))); xmx = min(size, int(max(c[0] for c in cs)) + 2)
            ymn = max(0, int(min(c[1] for c in cs))); ymx = min(size, int(max(c[1] for c in cs)) + 2)
            if xmn >= xmx or ymn >= ymx:
                continue
            X = xs[ymn:ymx, xmn:xmx] - sx0
            Y = ys[ymn:ymx, xmn:xmx] - sy0
            a = Ai[0, 0] * X + Ai[0, 1] * Y
            b = Ai[1, 0] * X + Ai[1, 1] * Y
            inside = (a >= 0) & (a <= 1) & (b >= 0) & (b <= 1)
            depth = P0[2] + a * Eu[2] + b * Ev[2]
            u1, v1, u2, v2 = fd["uv"]
            tex = textures[fd["texture"][1:]]
            th, tw = tex.shape[:2]
            u = u1 + a * (u2 - u1); v = v1 + b * (v2 - v1)
            ti = np.clip((u / 16 * tw).astype(int), 0, tw - 1)
            tj = np.clip((v / 16 * th).astype(int), 0, th - 1)
            col = tex[tj, ti]
            ok = inside & (col[..., 3] > 25) & (depth > zbuf[ymn:ymx, xmn:xmx])
            shade = (0.55 + 0.5 * max(0.0, float(Nn @ L))) if light else 1.0
            sub = img[ymn:ymx, xmn:xmx]
            sub[ok, :3] = np.clip(col[ok, :3] * shade, 0, 255)
            sub[ok, 3] = 255
            zbuf[ymn:ymx, xmn:xmx][ok] = depth[ok]
    return img
