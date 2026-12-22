"""Check the skin, draw a preview from its own XML, and pack dist/ManaFountain.wal. Exits 1 on any problem."""
import io
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root = Path(__file__).parent.parent; src = root/"skin"; bad = []
docs = {"skin.xml": ET.parse(src/"skin.xml").getroot()}
for i in docs["skin.xml"].iter("include"): t = (src/i.get("file")).read_text(encoding="utf-8"); docs[i.get("file")] = ET.fromstring(f"<r>{t}</r>")   # included files: no <?xml?> line and no root element, Winamp rejects them (the parser fails here too)
bmp, fonts, used = {}, {}, set()
for e in docs["xml/elements.xml"].find("elements"):
    if e.tag == "color": continue
    f = src/e.get("file"); used.add(e.get("file"))
    if not f.exists(): bad.append(f"missing file {f}"); continue
    if e.get("id") in {**bmp, **fonts}: bad.append(f"duplicate id {e.get('id')}")
    if e.tag == "truetypefont": fonts[e.get("id")] = f; continue
    im = Image.open(f).convert("RGBA")
    if e.tag == "bitmapfont":
        if im.size != (31*int(e.get("charwidth")), 3*int(e.get("charheight"))): bad.append(f"font sheet size {f.name}")
        fonts[e.get("id")] = (im, int(e.get("charwidth")), int(e.get("charheight"))); continue
    if e.get("w"):
        x, y, w, h = (int(e.get(k)) for k in "xywh")
        if x+w > im.width or y+h > im.height or min(x, y) < 0: bad.append(f"{e.get('id')} crops outside {f.name}")
        im = im.crop((x, y, x+w, y+h))
    bmp[e.get("id")] = im
groups = {g.get("id"): g for d in docs.values() for g in d.iter("groupdef")}; refs = set()
def box(e, W, H):
    v = lambda k, d=0: int(e.get(k, d)); im = bmp.get(e.get("image") or e.get("thumb") or "")
    x = v("x")+(W if e.get("relatx") == "1" else 0); y = v("y")+(H if e.get("relaty") == "1" else 0)
    w = v("w", im.width if im and e.get("image") else 0)+(W if e.get("relatw") == "1" else 0); h = v("h", im.height if im and e.get("image") else 0)+(H if e.get("relath") == "1" else 0)
    return x, y, w, h
ROWS = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ"@   ', "0123456789\0.:()-'!_+\\/[]^&%,=$#", "\0\0\0?* "]
TEXT = dict(time="02:47", songbitrate="192", songsamplerate="44", PE_INFO="2:47/15:35", songname="1. Séléné - Forêt d'été")
def draw(els, W, H, fr=0, state="", where=""):
    o = Image.new("RGBA", (W, H)); ids = set()
    for e in els:
        x, y, w, h = box(e, W, H); n = f"{where}/{e.get('id')}"
        if e.get("id") in ids: bad.append(f"duplicate object {n}")
        ids.add(e.get("id"))
        for k, v in e.attrib.items():
            if k.lower().endswith("image") or k.lower().endswith("thumb"):
                refs.add(v)
                if e.tag == "nstatesbutton":
                    for i in range(int(e.get("nstates"))):
                        refs.add(v+str(i))
                        if v+str(i) not in bmp: bad.append(f"{n}: no bitmap {v}{i}")
                if v not in bmp: bad.append(f"{n}: unknown bitmap {v}")
                elif k != "image" and k.lower().endswith("image") and bmp[v].size != bmp[e.get("image")].size: bad.append(f"{n}: {k} size differs")
            if k == "font" and v not in fonts: bad.append(f"{n}: unknown font {v}")
        if x < 0 or y < 0 or x+w > W or y+h > H or w <= 0 or h <= 0: bad.append(f"{n}: outside window {(x, y, w, h)} in {W}x{H}")
        im = bmp.get(e.get("image"))
        if e.tag == "animatedlayer":
            fh = int(e.get("frameheight"))
            if im.height % fh or im.height//fh != 8 or im.width != w or fh != h: bad.append(f"{n}: strip {im.size} does not hold 8 frames of {w}x{h}")
            im = im.crop((0, fh*fr, w, fh*fr+fh))
        elif state and e.tag in ("button", "togglebutton", "nstatesbutton"): im = bmp.get(e.get(state), im)
        if e.get("tile"):
            for yy in range(y, y+h, im.height): o.alpha_composite(im.crop((0, 0, w, min(im.height, y+h-yy))), (x, yy))
        elif im: o.alpha_composite(im, (x, y))
        elif e.tag == "slider":
            t = bmp[e.get("thumb" if not state else "downThumb")]; k = .5 if h > w else .3; o.alpha_composite(t, (x+int((w-t.width)*k) if w > h else x, y if w > h else y+int((h-t.height)*k)))
        elif e.tag == "vis":
            for i in range(16):
                for j in range([5, 9, 14, 17, 15, 18, 13, 15, 10, 12, 8, 9, 6, 7, 4, 3][i]): ImageDraw.Draw(o).line((x+i*w//16, y+h-1-j, x+(i+1)*w//16-2, y+h-1-j), tuple(map(int, e.get(f"colorband{min(j, 15)+1}").split(","))))
        elif e.tag == "eqvis": ImageDraw.Draw(o).line((x, y+h//2, x+w-1, y+h//2), tuple(map(int, e.get("colormiddle").split(","))))
        elif e.tag == "windowholder":
            d = ImageDraw.Draw(o); d.rectangle((x, y, x+w-1, y+h-1), "#091720"); b = {k: bmp["wasabi.scrollbar.vertical."+k] for k in ("background", "left", "right", "button")}; refs.update(k for k in bmp if "scrollbar" in k)
            for yy in range(y, y+h, 8): o.alpha_composite(b["background"].crop((0, 0, 9, min(8, y+h-yy))), (x+w-9, yy))
            o.alpha_composite(b["left"], (x+w-9, y)); o.alpha_composite(b["right"], (x+w-9, y+h-8)); o.alpha_composite(b["button"], (x+w-9, y+10))
        elif e.tag in ("text", "songticker") and e.get("font") in fonts:
            t = TEXT[e.get("display")]; f = fonts[e.get("font")]; tmp = Image.new("RGBA", (w, h))
            if isinstance(f, tuple):
                m, cw, ch = f; tx = (w-cw*len(t))//2 if e.get("align") == "center" else 0
                if tx < 0 or cw*len(t) > w: bad.append(f"{n}: text wider than its box")
                for i, c in enumerate(t.upper()):
                    r = next(j for j, s in enumerate(ROWS) if c in s); k = ROWS[r].index(c); tmp.paste(m.crop((k*cw, r*ch, k*cw+cw, r*ch+ch)), (tx+i*cw, 0))
            else: d = ImageDraw.Draw(tmp); d.fontmode = "1"; d.text((0, 0), t, tuple(map(int, e.get("color").split(","))), ImageFont.truetype(str(f), 10))   # Winamp needs fontsize 13 for the same 10 px
            o.alpha_composite(tmp, (x, y))
    return o
def window(cid, H, **k):
    c = next(c for d in docs.values() for c in d.iter("container") if c.get("id") == cid); els = list(c.find("layout"))
    if len(els) == 1 and els[0].tag == "group": els = list(groups[els[0].get("id")])
    return draw(els, 275, H, where=cid, **k)
def scene(H=232, **k):
    o = Image.new("RGBA", (275, 232+H))
    for i, (c, h) in enumerate((("main", 116), ("EQ", 116), ("PL", H))): o.paste(window(c, h, **k), (0, 116*i))
    return o.convert("RGB")
fr = [scene(fr=i) for i in range(8)]; scene(120); scene(500)
shots = Image.new("RGB", (275*4, 464))
for i, s in enumerate(("", "hoverImage", "downImage", "activeImage")): shots.paste(scene(state=s), (275*i, 0))
bad = sorted(set(bad)); unused = sorted(k for k in bmp if k not in refs)
unused = [u for u in unused if not u.startswith("wasabi.")]   # wasabi.* are read by Winamp itself
if unused: print("unused bitmaps:", unused)
if bad: print("\n".join(bad)); sys.exit(1)
dist = root/"dist"; fr[0].save(src/"screenshot.png"); fr[0].resize((825, 1392), 0).save(dist/"skin-apercu.png"); shots.resize((2200, 928), 0).save(dist/"etats.png")
im = [f.resize((825, 1392), 0).quantize(256, dither=0) for f in fr]; im[0].save(dist/"skin-apercu.gif", save_all=True, append_images=im[1:], duration=90, loop=0)
SIZES = "x|y|w|h|minimum_w|minimum_h|maximum_w|maximum_h|default_w|default_h|default_y|charwidth|charheight|hspacing|vspacing|fontsize|frameheight|timecolonwidth"
def packed(k):
    """Write the skin k times larger: every picture enlarged pixel by pixel, every size and position multiplied."""
    out = dist/("ManaFountain.wal" if k == 1 else f"ManaFountain-x{k}.wal")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted([*docs, *used, "screenshot.png"]):
            data = (src/f).read_bytes()
            if k > 1 and f.endswith(".xml"):
                grow = lambda l: l if 'id="wasabi.' in l and "<bitmap" in l else re.sub(rf'(?<= )({SIZES})="(-?\d+)"', lambda m: f'{m[1]}="{int(m[2])*k}"', l)
                data = "\n".join(map(grow, data.decode("utf-8").split("\n"))).replace("<name>Mana Fountain</name>", f"<name>Mana Fountain x{k}</name>").encode("utf-8")
            elif k > 1 and f.startswith("png/") and not f.startswith(("png/scroll-", "png/button")):   # Winamp draws its own controls at a fixed size
                im = Image.open(src/f); b = io.BytesIO(); im.resize((im.width*k, im.height*k), 0).save(b, "PNG", optimize=True); data = b.getvalue()
            z.writestr(f, data)
    z = zipfile.ZipFile(out); assert z.testzip() is None and "skin.xml" in z.namelist()
    for e in ET.fromstring("<r>"+z.read("xml/elements.xml").decode("utf-8")+"</r>").iter("bitmap"):   # crops must still fit
        im = Image.open(io.BytesIO(z.read(e.get("file")))); assert int(e.get("x", 0))+int(e.get("w", 0)) <= im.width and int(e.get("y", 0))+int(e.get("h", 0)) <= im.height, (k, e.get("id"))
    print("OK", out.name, len(bmp), "bitmaps,", len(z.namelist()), "files,", out.stat().st_size//1024, "KB")
for k in (1, 2, 3): packed(k)
