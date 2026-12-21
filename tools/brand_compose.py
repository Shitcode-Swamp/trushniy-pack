"""Pack icon + cover = saved v1 art + Revo can + raf cup with its rename tooltip."""
import json, sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
import model as R

ROOT = "/home/claude"
A = f"{ROOT}/out/PhotoCamera/assets/minecraft"
B = f"{ROOT}/brand"
RAF_NAME = "Раф на хуєсосовом"

def load(name):
    m = json.load(open(f"{A}/models/item/{name}.json"))
    tx = {k: np.array(Image.open(f"{A}/textures/{v.split(':')[1]}.png").convert("RGBA")).astype(np.float32)
          for k, v in m["textures"].items() if k != "particle"}
    return m["elements"], tx
def render(name, rot, size):
    els, tx = load(name)
    return Image.fromarray(R.render(els, tx, {"rotation": rot, "scale": [1.0] * 3}, size=size).astype(np.uint8), "RGBA")
def shadow(im, blur):
    a = cv2.GaussianBlur(np.array(im)[..., 3].astype(np.float32), (0, 0), blur) * 0.55
    s = np.zeros((*a.shape, 4), np.uint8); s[..., 3] = a.clip(0, 255).astype(np.uint8)
    return Image.fromarray(s, "RGBA")
def place(base, im, xy, blur):
    base.alpha_composite(shadow(im, blur), (xy[0] + im.width // 60, xy[1] + im.width // 45))
    base.alpha_composite(im, xy)

def tooltip(text, k):
    """Vanilla-style item tooltip (renamed items show in italics), drawn at 1x then scaled by k (nearest)."""
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
    tmp = Image.new("L", (400, 30)); d = ImageDraw.Draw(tmp)
    d.fontmode = "1"                                    # no antialiasing -> crisp pixels
    d.text((2, 2), text, font=f, fill=255)
    bb = tmp.getbbox(); glyph = np.array(tmp.crop(bb)) > 0
    gh, gw = glyph.shape
    W, H = gw + 8, gh + 8
    t = np.zeros((H, W, 4), np.uint8)
    t[1:-1, :] = (16, 0, 16, 240); t[:, 1:-1] = (16, 0, 16, 240)          # rounded-corner background
    for y in range(1, H - 1):                                              # purple gradient border
        g = y / (H - 2)
        col = (int(80 - 40 * g), 0, int(255 - 128 * g), 255)
        t[y, 1] = col; t[y, W - 2] = col
    t[1, 1:W - 1] = (80, 0, 255, 255); t[H - 2, 1:W - 1] = (40, 0, 127, 255)
    ys, xs = np.nonzero(glyph)
    t[ys + 5, xs + 5] = (62, 62, 62, 255)                                  # text shadow
    t[ys + 4, xs + 4] = (255, 255, 255, 255)                               # white name
    return Image.fromarray(t, "RGBA").resize((W * k, H * k), Image.NEAREST)

def compose(base_path, out_path, revo, raf, tip):
    base = Image.open(base_path).convert("RGBA")
    size, xy, blur = revo
    place(base, render("revo_can", [12, 225, -6], size), xy, blur)
    size, xy, blur = raf
    place(base, render("raf_coffee", [26, 215, 0], size), xy, blur)
    k, txy = tip
    tp = tooltip(RAF_NAME, k)
    if txy[0] < 0: txy = (base.width + txy[0] - tp.width, txy[1])
    base.alpha_composite(tp, txy)
    base.convert("RGB").save(out_path)
    return base

icon = compose(f"{B}/pack_icon_512_v1.png", f"{B}/pack_icon_512.png",
               revo=(185, (356, 320), 3), raf=(175, (8, 330), 3), tip=(2, (8, 286)))
icon.resize((256, 256), Image.LANCZOS).convert("RGB").save(f"{B}/pack.png")
compose(f"{B}/Trushniy Pack cover v1.png", f"{B}/Trushniy Pack cover.png",
        revo=(300, (790, 585), 5), raf=(300, (1290, 600), 5), tip=(3, (-24, 528)))
print("ok")
