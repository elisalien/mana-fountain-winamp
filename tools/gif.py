"""Build the x3 preview GIF from art/layers plus the text seen in an Aseprite x3 preview of frame 4."""
import sys
import numpy as np
from PIL import Image
L = lambda n: np.array(Image.open(f"art/layers/{n}.png").convert("RGBA"))
metal = L("metal"); fr = [np.where((m := L(f"mana{i}"))[..., 3:] > 0, m, metal)[..., :3] for i in range(8)]
seen = np.array(Image.open(sys.argv[1]).convert("RGB"))[1::3, 1::3]; t = (seen != fr[3]).any(2)
for f in fr: f[t] = seen[t]
pal = [int(v) for l in open("art/mana.gpl").read().splitlines()[4:] for v in l.split()[:3]]
P = Image.new("P", (1, 1)); P.putpalette(pal+[0]*(768-len(pal)))
im = [Image.fromarray(f).resize((825, 1044), 0).quantize(palette=P, dither=0) for f in fr]
im[0].save(sys.argv[2], save_all=True, append_images=im[1:], duration=90, loop=0, optimize=False)
print("text pixels", int(t.sum()), "changed per step", [int((fr[i] != fr[(i+1) % 8]).any(2).sum()) for i in range(8)])
