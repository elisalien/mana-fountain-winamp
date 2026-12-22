"""Reduce 8 rendered frames to one shared palette, then split still metal from moving mana."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
d = Path(sys.argv[1]); n = int(sys.argv[2]); root = Path(__file__).parent.parent
F = np.stack([np.array(Image.open(d/f"f{i}.png").convert("RGB")) for i in range(8)])
P = Image.fromarray(F.reshape(-1, F.shape[2], 3)).quantize(n, method=Image.Quantize.MEDIANCUT, kmeans=3)
pal = np.array(P.getpalette()[:n*3], np.uint8).reshape(-1, 3); pal = pal[np.argsort(pal.sum(1))]
D = lambda a: ((a.reshape(-1, 1, 3).astype(int)-pal[None].astype(int))**2*np.array([3, 4, 2])).sum(2).argmin(1)
Q = np.stack([pal[D(f)].reshape(f.shape) for f in F]); mv = (F.max(0).astype(int)-F.min(0)).max(2) > 14
still = np.dstack([Q[0], np.where(mv, 0, 255).astype(np.uint8)]); still[mv] = 0; Image.fromarray(still).save(d/"metal.png")
for i in range(8):
    m = np.dstack([Q[i], np.where(mv, 255, 0).astype(np.uint8)]); m[~mv] = 0; Image.fromarray(m).save(d/f"mana{i}.png")
(root/"art/mana.gpl").write_text("GIMP Palette\nName: Mana Fountain\nColumns: 8\n#\n"+"\n".join("%d %d %d\t%d" % (*c, i) for i, c in enumerate(pal))+"\n")
Image.fromarray(np.where(mv[..., None], Q[0], still[..., :3])).resize((825, 1044), 0).save(d/"q.png"); print(len(pal), "colours; moving", round(mv.mean(), 3))
