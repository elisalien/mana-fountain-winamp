"""Cut the rendered variants into the bitmaps the skin uses, and build its fonts. Usage: cut.py <render dir>"""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
d = Path(sys.argv[1]); root = Path(__file__).parent.parent; out = root/"skin/png"; out.mkdir(parents=True, exist_ok=True)
pal = np.array([l.split()[:3] for l in (root/"art/mana.gpl").read_text().splitlines()[4:]], int)
def load(n):
    a = np.array(Image.open(d/f"{n}.png").convert("RGB")).astype(int)
    return pal[(((a[:, :, None]-pal)**2)*np.array([3, 4, 2])).sum(3).argmin(2)].astype(np.uint8), a
def save(a, n): Image.fromarray(a).save(out/f"{n}.png", optimize=True)
F = [load(f"f{i}") for i in range(8)]; raw = np.stack([f[1] for f in F]); Q = np.stack([f[0] for f in F])
mv = (raw.max(0)-raw.min(0)).max(2) > 14
WIN = dict(player=0, eq=116, pl=232)
for n, y in WIN.items():
    for s, img in [("bg", Q[0])]+([(v, load(v)[0]) for v in ("hover", "down", "on")]): save(img[y:y+116], f"{n}-{s}")
save(load("one")[0][87:101, 243:257], "player-repeat-one")
def strip(name, y0, y1):                           # animated overlay: bounding box of what moves, 8 frames stacked
    m = mv[y0:y1]; ys, xs = np.where(m); x0, x1, a, b = xs.min(), xs.max()+1, ys.min()+y0, ys.max()+1+y0
    m = mv[a:b, x0:x1]; fr = [np.where(m[..., None], np.dstack([q[a:b, x0:x1], np.full(m.shape, 255, np.uint8)]), 0) for q in Q]
    save(np.concatenate(fr).astype(np.uint8), name); return [int(x0), int(a), int(x1-x0), int(b-a)]
box = {"player-mana": strip("player-mana", 0, 116), "eq-mana": strip("eq-mana", 116, 232), "pl-top-mana": strip("pl-top-mana", 232, 260), "pl-bottom-mana": strip("pl-bottom-mana", 316, 348)}
# slider handles: rounded-rectangle mask over the variant that shows them
def handle(name, x0, y0, x1, y1, r):
    y, x = np.mgrid[y0:y1, x0:x1]+.5; qx = abs(x-(x0+x1)/2)-(x1-x0)/2+r; qy = abs(y-(y0+y1)/2)-(y1-y0)/2+r
    m = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-r < .1
    for v, s in (("thumb", ""), ("thumbdown", "-down")): save(np.dstack([load(v)[0][y0:y1, x0:x1], np.where(m, 255, 0).astype(np.uint8)]), name+s)
handle("seek-thumb", 93, 64, 107, 75, 4); handle("volume-thumb", 190, 87, 198, 101, 3.5); handle("eq-thumb", 85, 184, 98, 193, 3.5)
# playlist: rows above and below one plain row, which is stretched when the window grows
side = np.r_[0:12, 255:275]; g = np.abs(np.diff(raw[0][:, side], axis=0)).sum((1, 2)); row = min(range(272, 312), key=lambda r: g[r-2:r+2].sum())-232
save(np.repeat(Q[0][232+row:233+row], 4, 0), "pl-middle"); box["row"] = int(row)
# scrollbar drawn by the playlist component
bar = np.zeros((8, 9, 3), np.uint8)+pal[9].astype(np.uint8); save(bar, "scroll-back")
t = load("thumb")[0][254:272, 257:266]; save(t, "scroll-thumb"); save(load("thumbdown")[0][254:272, 257:266], "scroll-thumb-down")
def arrow(up, c):
    a = bar.copy(); ink = pal[c]
    for i in range(3): a[(2+i) if up else (5-i), 4-i:5+i] = ink
    return a
for n, up in (("up", True), ("down", False)): save(arrow(up, 40), f"scroll-{n}"); save(arrow(up, 46), f"scroll-{n}-on")
# fonts, from the CC0 pixel5x7 glyphs
G = json.loads(Path(root/"tools/pixel5x7.json").read_text(encoding="utf-8"))["glyphs"]
G["S"] = [".####", "#....", "#....", ".###.", "....#", "####.", "....."]   # taller upper bowl: the original reads as a 3
ROWS = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ"@   ', "0123456789\0.:()-'!_+\\/[]^&%,=$#", "\0\0\0?* "]
def sheet(name, sc, cw, ch, color):
    a = np.zeros((ch*3, cw*31, 4), np.uint8)
    for j, r in enumerate(ROWS):
        for i, c in enumerate(r):
            g = G.get(c)
            if not g or c in "\0 ": continue
            b = np.array([[p == "#" for p in l] for l in g]).repeat(sc, 0).repeat(sc, 1)[:ch, :cw]; o = (cw-b.shape[1])//2
            a[j*ch:j*ch+b.shape[0], i*cw+o:i*cw+o+b.shape[1]][b] = (*pal[color], 255)
    save(a, name)
sheet("font-time", 2, 12, 14, 42); sheet("font-small", 1, 6, 8, 45)
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.agl import UV2AGL
import unicodedata
MARK = {"\u0301": ["..#", ".#."], "\u0300": ["#..", ".#."], "\u0302": [".#.", "#.#"], "\u0308": ["#.#", "..."], "\u0303": [".##", "##."], "\u030a": [".#.", ".#."], "\u0327": [".#.", "#.."]}
glyphs = {c: [r for r in g] for c, g in G.items() if len(c) == 1 and c != " "}; cells = {}
for c, g in glyphs.items(): cells[c] = {(x, 6-1-y) for y, r in enumerate(g) for x, p in enumerate(r) if p == "#"}
for cp in range(0xC0, 0x180):
    c = chr(cp); n = unicodedata.normalize("NFD", c)
    if c in cells or len(n) != 2 or n[1] not in MARK or n[0] not in cells: continue
    b = {(x, y) for x, y in cells[n[0]] if not (n[0] in "ij" and y > 3)}; xs = [x for x, _ in b]; o = (min(xs)+max(xs))//2-1; top = max(y for _, y in b)
    cells[c] = b | {(x+o, (top+2-r) if n[1] != "\u0327" else -1-r) for r, l in enumerate(MARK[n[1]]) for x, p in enumerate(l) if p == "#"}
for a, b in {"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-"}.items():
    if b in cells: cells.setdefault(a, cells[b])
U = 128; order = [".notdef", "space"]; cmap = {32: "space", 160: "space"}; gl = {".notdef": TTGlyphPen(None).glyph(), "space": TTGlyphPen(None).glyph()}; hm = {".notdef": (6*U, 0), "space": (4*U, 0)}
for c, px in sorted(cells.items()):
    n = UV2AGL.get(ord(c), "uni%04X" % ord(c)); pen = TTGlyphPen(None); x0 = min(x for x, _ in px)
    for y in {y for _, y in px}:                   # one rectangle per run of pixels
        xs = sorted(x-x0 for x, v in px if v == y); s = p = xs[0]
        for x in xs[1:]+[99]:
            if x != p+1:
                pen.moveTo((s*U, y*U)); pen.lineTo((s*U, y*U+U)); pen.lineTo((p*U+U, y*U+U)); pen.lineTo((p*U+U, y*U)); pen.closePath(); s = x
            p = x
    order.append(n); cmap[ord(c)] = n; gl[n] = pen.glyph(); hm[n] = ((max(x for x, _ in px)-x0+2)*U, 0)
fb = FontBuilder(10*U, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(gl); fb.setupHorizontalMetrics(hm)
fb.setupHorizontalHeader(ascent=8*U, descent=-2*U); fb.setupNameTable(dict(familyName="Mana Pixel", styleName="Regular", copyright="Glyphs from pixel5x7, CC0-1.0"))
fb.setupOS2(sTypoAscender=8*U, sTypoDescender=-2*U, sTypoLineGap=0, usWinAscent=8*U, usWinDescent=2*U); fb.setupPost(); (root/"skin/font").mkdir(exist_ok=True); fb.save(root/"skin/font/mana-pixel.ttf")
(root/"art/boxes.json").write_text(json.dumps(box, indent=1)); print(box, len(cells), "glyphs; missing in sheet:", [c for r in ROWS for c in r if c not in G and c not in " \0"])
for n in ("back", "up", "up-on", "down", "down-on", "thumb", "thumb-down"):   # horizontal scrollbar: the vertical one turned
    Image.open(root/f"skin/png/scroll-{n}.png").transpose(Image.ROTATE_90).save(root/f"skin/png/scroll-h-{n}.png")
# generic chrome button, 12x12 nine-slice (3+6+3): Winamp builds its own scroll handle and dialog buttons from it
gpl = [tuple(map(int, l.split()[:3])) for l in (root/"art/mana.gpl").read_text(encoding="utf-8").splitlines() if l[:1].strip().isdigit() or l[:1] == " "]
near = lambda c: min(gpl, key=lambda p: sum((a-b)**2 for a, b in zip(p, c)))
sheet = Image.new("RGB", (36, 12))
for k, gain in enumerate((1., 1.25, .7)):          # normal, hover, pressed
    for y in range(12):
        for x in range(12):
            edge = min(x, y, 11-x, 11-y)
            v = (7, 11, 22) if edge == 0 else (190, 205, 222) if edge == 1 and min(x, y) == 1 else (43, 58, 96) if edge == 1 else (92, 112, 158) if x < 6 else (68, 88, 134)
            sheet.putpixel((k*12+x, y), near(tuple(min(255, int(q*gain)) for q in v)))
sheet.save(root/"skin/png/button.png")
Image.new("RGBA", (28, 28)).save(root/"skin/png/blank.png")   # invisible hit areas
