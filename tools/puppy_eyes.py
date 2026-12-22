"""Puppies (normal + tamed, all 9 coats) get the adult wolf's 2-pixel eyes: white outer pixel + black pupil.
Angry puppies already have 2-pixel eyes and are left as they are."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
PACK, PREV, REF = sys.argv[1:4]
WRITE = len(sys.argv) > 4 and sys.argv[4] == "write"
OUT = os.path.join(PACK, "assets", "minecraft", "textures", "entity", "wolf")
COATS = ["wolf", "wolf_ashen", "wolf_black", "wolf_chestnut", "wolf_rusty", "wolf_snowy", "wolf_spotted", "wolf_striped", "wolf_woods"]
sheet = Image.new("RGBA", (len(COATS) * 104, 196), (60, 64, 72, 255)); d = ImageDraw.Draw(sheet)
for i, c in enumerate(COATS):
    adult = np.array(Image.open(os.path.join(REF, c + ".png")).convert("RGBA"))
    for kind in ("", "_tame"):
        kid = np.array(Image.open(os.path.join(REF, f"{c}{kind}_baby.png")).convert("RGBA"))
        new = kid.copy()
        new[19, 5] = adult[6, 4]           # left eye white  (puppy pupils stay at x 6 and 9)
        new[19, 10] = adult[6, 9]          # right eye white
        if WRITE:
            os.makedirs(OUT, exist_ok=True)
            Image.fromarray(new, "RGBA").save(os.path.join(OUT, f"{c}{kind}_baby.png"))
        if kind == "":
            for row, img in ((0, kid), (1, new)):
                sheet.alpha_composite(Image.fromarray(img[17:22, 4:12], "RGBA").resize((96, 60), Image.NEAREST), (i * 104 + 4, 22 + row * 86))
    d.text((i * 104 + 6, 4), c.replace("wolf_", "").replace("wolf", "pale"), fill=(230, 230, 230))
d.text((6, 88), "before ^   after v", fill=(255, 220, 120))
sheet.convert("RGB").save(os.path.join(PREV, "Puppy eyes preview.png"))
print("ok", "written" if WRITE else "preview only")
