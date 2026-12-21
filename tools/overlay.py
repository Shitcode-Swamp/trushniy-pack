"""Old-school SLR viewfinder overlay -> textures/misc/spyglass_scope.png (1024x1024)."""
import math, os, sys
import numpy as np
import cv2
import cairocffi as cairo
from PIL import Image

N = 1024
OX1, OY1, OX2, OY2 = 112, 210, 912, 743   # 3:2 film-gate opening
CX, CY = (OX1 + OX2) / 2, (OY1 + OY2) / 2
MONO = "DejaVu Sans Mono"
SANS = "DejaVu Sans"

def rrect(ctx, x1, y1, x2, y2, r):
    ctx.new_sub_path()
    ctx.arc(x2 - r, y1 + r, r, -math.pi / 2, 0)
    ctx.arc(x2 - r, y2 - r, r, 0, math.pi / 2)
    ctx.arc(x1 + r, y2 - r, r, math.pi / 2, math.pi)
    ctx.arc(x1 + r, y1 + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def text(ctx, s, x, y, size, rgba, font=SANS, bold=True, anchor="c"):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    xb, yb, ew, eh, _, _ = ctx.text_extents(s)
    dx = {"c": -ew / 2 - xb, "l": -xb, "r": -ew - xb}[anchor]
    ctx.move_to(x + dx, y - eh / 2 - yb)
    ctx.set_source_rgba(*rgba)
    ctx.show_text(s)

def surface_to_np(surf):
    buf = np.frombuffer(surf.get_data(), np.uint8).reshape(N, N, 4).copy()  # BGRA premultiplied
    a = buf[..., 3:4].astype(np.float32)
    rgb = np.where(a > 0, buf[..., :3].astype(np.float32) * 255 / np.maximum(a, 1), 0)
    out = np.concatenate([rgb[..., ::-1], a], -1)
    return out  # straight RGBA float

def draw_leds(ctx):
    """Bottom LED readout (drawn on its own layer so it can glow)."""
    amber = (1.0, 0.70, 0.22, 1)
    y = 800
    text(ctx, "1/125", 255, y, 40, amber, MONO)
    text(ctx, "F8", 420, y, 40, amber, MONO)
    # exposure indicator: - o +
    ctx.set_source_rgba(0.85, 0.15, 0.1, 0.55)
    ctx.move_to(520, y); ctx.line_to(546, y - 14); ctx.line_to(546, y + 14); ctx.close_path(); ctx.fill()
    ctx.move_to(624, y); ctx.line_to(598, y - 14); ctx.line_to(598, y + 14); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.35, 1.0, 0.35, 1)
    ctx.arc(572, y, 11, 0, 2 * math.pi); ctx.fill()
    text(ctx, "24", 760, y, 40, amber, MONO)
    # tiny film-roll icon next to the counter
    ctx.set_source_rgba(*amber)
    ctx.rectangle(704, y - 14, 22, 28); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 1)
    for i in range(3):
        ctx.rectangle(707, y - 11 + i * 9, 5, 5); ctx.fill()
        ctx.rectangle(718, y - 11 + i * 9, 5, 5); ctx.fill()
    # flash-ready bolt (unlit) on the left
    ctx.set_source_rgba(1.0, 0.70, 0.22, 0.28)
    pts = [(70, 450), (52, 485), (66, 485), (56, 518), (84, 474), (70, 474), (80, 450)]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path(); ctx.fill()

def build(path, preview_dir=None):
    # ---- base: black mask with opening
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N)
    ctx = cairo.Context(surf)
    ctx.set_source_rgba(0.02, 0.02, 0.02, 1)
    ctx.paint()
    # subtle eyepiece bevel
    rrect(ctx, OX1 - 7, OY1 - 7, OX2 + 7, OY2 + 7, 30)
    ctx.set_source_rgba(0.16, 0.16, 0.17, 1); ctx.fill()
    rrect(ctx, OX1 - 3, OY1 - 3, OX2 + 3, OY2 + 3, 26)
    ctx.set_source_rgba(0.06, 0.06, 0.06, 1); ctx.fill()
    ctx.set_operator(cairo.OPERATOR_CLEAR)
    rrect(ctx, OX1, OY1, OX2, OY2, 22)
    ctx.fill()
    ctx.set_operator(cairo.OPERATOR_OVER)

    # ---- inside the opening (clip)
    ctx.save()
    rrect(ctx, OX1, OY1, OX2, OY2, 22)
    ctx.clip()
    ctx.set_source_rgba(1.0, 0.78, 0.45, 0.06)   # warm, slightly aged tint
    ctx.paint()
    # fresnel rings of the focusing screen
    ctx.set_line_width(1.2)
    for r in range(110, 470, 16):
        ctx.arc(CX, CY, r, 0, 2 * math.pi)
        ctx.set_source_rgba(0, 0, 0, 0.035)
        ctx.stroke()
    # microprism collar
    R1, R2 = 46, 84
    for yy in range(int(CY - R2), int(CY + R2) + 1, 5):
        for xx in range(int(CX - R2), int(CX + R2) + 1, 5):
            d = math.hypot(xx - CX, yy - CY)
            if R1 + 3 < d < R2 - 2:
                ctx.arc(xx, yy, 1.3, 0, 2 * math.pi)
                ctx.set_source_rgba(0, 0, 0, 0.26); ctx.fill()
                ctx.arc(xx + 1.6, yy + 1.6, 0.9, 0, 2 * math.pi)
                ctx.set_source_rgba(1, 1, 1, 0.14); ctx.fill()
    ctx.set_line_width(2)
    ctx.arc(CX, CY, R2, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.stroke()
    # split-image rangefinder spot
    ctx.arc(CX, CY, R1, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, 0.06); ctx.fill()
    ctx.set_line_width(2.4)
    ctx.arc(CX, CY, R1, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, 0.6); ctx.stroke()
    ctx.move_to(CX - R1, CY); ctx.line_to(CX + R1, CY)
    ctx.set_line_width(2); ctx.set_source_rgba(0, 0, 0, 0.5); ctx.stroke()
    ctx.move_to(CX - R1, CY + 1.5); ctx.line_to(CX + R1, CY + 1.5)
    ctx.set_line_width(1); ctx.set_source_rgba(1, 1, 1, 0.22); ctx.stroke()
    ctx.restore()

    # ---- right side: match-needle aperture scale (outside the gate, in the black)
    nums = ["22", "16", "11", "8", "5.6", "4", "2.8", "2"]
    y0, y1 = 290, 665
    text(ctx, "+", 962, 248, 38, (0.9, 0.2, 0.15, 1))
    text(ctx, "−", 962, 708, 38, (0.9, 0.2, 0.15, 1))
    for i, s in enumerate(nums):
        y = y0 + (y1 - y0) * i / (len(nums) - 1)
        text(ctx, s, 972, y, 22, (0.86, 0.86, 0.82, 1))
        ctx.move_to(930, y); ctx.line_to(940, y)
        ctx.set_source_rgba(0.6, 0.6, 0.6, 1); ctx.set_line_width(2); ctx.stroke()
    ysel = y0 + (y1 - y0) * 3 / 7
    ctx.set_source_rgba(1.0, 0.35, 0.12, 1)
    ctx.set_line_width(3)
    ctx.move_to(924, ysel); ctx.line_to(942, ysel); ctx.stroke()
    ctx.move_to(946, ysel); ctx.line_to(936, ysel - 7); ctx.line_to(936, ysel + 7); ctx.close_path(); ctx.fill()
    ctx.rectangle(948, ysel - 16, 50, 32)
    ctx.set_line_width(2); ctx.set_source_rgba(1.0, 0.35, 0.12, 0.9); ctx.stroke()

    base = surface_to_np(surf)

    # ---- glowing LED layer
    lsurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N)
    lctx = cairo.Context(lsurf)
    draw_leds(lctx)
    led = surface_to_np(lsurf)
    glow = led.copy()
    small = cv2.resize(glow, (N // 4, N // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 3)
    glow = cv2.resize(small, (N, N), interpolation=cv2.INTER_LINEAR)
    glow[..., 3] = np.clip(glow[..., 3] * 1.6, 0, 255)

    def over(dst, src):
        sa = src[..., 3:4] / 255.0
        da = dst[..., 3:4] / 255.0
        oa = sa + da * (1 - sa)
        rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
        return np.concatenate([rgb, oa * 255], -1)

    img = over(base, glow * np.array([1, 1, 1, 0.55]))
    img = over(img, led)

    # ---- vignette + grain inside the gate (alpha only where the gate is transparent)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    dx = (xx - CX) / ((OX2 - OX1) / 2)
    dy = (yy - CY) / ((OY2 - OY1) / 2)
    d = np.sqrt(dx * dx * 0.85 + dy * dy * 0.85)
    vig = np.clip((d - 0.42) / 0.85, 0, 1) ** 1.5 * 175
    rng = np.random.default_rng(3)
    grain = rng.normal(0, 1, (N, N)).astype(np.float32)
    gate = img[..., 3] < 60
    vign = np.zeros((N, N, 4), np.float32)
    vign[..., 3] = np.where(gate, np.clip(vig + grain * 3.0, 0, 255), 0)
    img = over(vign, img)
    out = np.clip(img, 0, 255).astype(np.uint8)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(out, "RGBA").save(path)
    return out

def preview(overlay, scene_path, out_path, W=1920, H=1080):
    """Composite the way the game does: square of side 1.125*min(W,H), centred, black outside."""
    scene = np.array(Image.open(scene_path).convert("RGB").resize((W, H))).astype(np.float32)
    # the spyglass zooms (FOV * 0.1); fake it by cropping the centre of the scene
    s = min(W, H) * 1.125
    side = int(s)
    ov = cv2.resize(overlay, (side, side), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    x0, y0 = (W - side) // 2, (H - side) // 2
    canvas = np.zeros((H, W, 3), np.float32)
    canvas[:] = scene
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    w = min(side - sx0, W - dx0); h = min(side - sy0, H - dy0)
    sub = ov[sy0:sy0 + h, sx0:sx0 + w]
    a = sub[..., 3:4] / 255
    canvas[dy0:dy0 + h, dx0:dx0 + w] = sub[..., :3] * a + canvas[dy0:dy0 + h, dx0:dx0 + w] * (1 - a)
    canvas[:, :dx0] = 0; canvas[:, dx0 + w:] = 0
    canvas[:dy0] = 0; canvas[dy0 + h:] = 0
    Image.fromarray(canvas.astype(np.uint8)).save(out_path)

if __name__ == "__main__":
    ov = build(sys.argv[1])
    if len(sys.argv) > 3:
        preview(ov, sys.argv[2], sys.argv[3])
