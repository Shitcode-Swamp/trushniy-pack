"""Kittens get their adult coat's 2-pixel eyes (eye white/iris + pupil) on the vanilla kitten face."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
PACK, PREV, REF = sys.argv[1:4]
OUT = os.path.join(PACK, "assets", "minecraft", "textures", "entity", "cat"); os.makedirs(OUT, exist_ok=True)
COATS = ["tabby", "black", "red", "siamese", "british_shorthair", "calico", "persian", "ragdoll", "white", "jellie", "all_black"]
sheet = Image.new("RGBA", (len(COATS) * 92, 200), (60, 64, 72, 255)); d = ImageDraw.Draw(sheet)
for i, c in enumerate(COATS):
    kid = np.array(Image.open(os.path.join(REF, c + "_baby.png")).convert("RGBA"))
    adult = np.array(Image.open(os.path.join(REF, c + ".png")).convert("RGBA"))
    new = kid.copy()
    # kitten face: x 4..8, eye row y=5 ; adult face: x 5..9, eye row y=6 (same 5-px width)
    for dx in (0, 1, 3, 4):                       # keep the kitten's own centre pixel (nose bridge)
        new[5, 4 + dx] = adult[6, 5 + dx]
    Image.fromarray(new, "RGBA").save(os.path.join(OUT, f"cat_{c}_baby.png"))
    for row, img in ((0, kid), (1, new)):
        face = Image.fromarray(img[4:8, 4:9], "RGBA").resize((80, 64), Image.NEAREST)
        sheet.alpha_composite(face, (i * 92 + 6, 20 + row * 90))
    d.text((i * 92 + 6, 2), c.replace("_", " ")[:13], fill=(230, 230, 230))
d.text((4, 88), "before ^   after v", fill=(255, 220, 120))
sheet.convert("RGB").save(os.path.join(PREV, "Kitten eyes preview.png"))
print("ok", len(COATS))
