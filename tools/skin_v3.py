"""Mana Fountain, third pass: smooth enchanted chrome and one blue mana light."""
import os
import sys
from relief import *
import relief as rl
out = sys.argv[1]; C = W/2
# PART: "" draws the mockup; base/hover/down/on draw the skin without moving parts; thumb/thumbdown add the slider handles.
PART = os.environ.get("PART", ""); SKIN = PART != ""; KNOBS = PART in ("", "thumb", "thumbdown")
LIT = dict(hover=1.35, down=.62, on=1.7, one=1.7, thumbdown=1.45).get(PART, 1.); PRESS = PART == "down"
B = 1.                                             # bronze amount for accent parts

def cables(n, x0, y0, x1, y1, seed, z=-4.5):
    g = np.random.default_rng(seed)
    for _ in range(n):
        a = g.uniform([x0, y0], [x1, y1]); d = g.uniform([-26, -9], [26, 9], (3, 2)); r = g.uniform(.8, 2.2)
        tube([a, a+d[0], a+d[1], a+d[2]*1.6], r, z=z+g.uniform(0, 2.4), rib=g.choice([0, 2.2, 3]), amp=.35, warm=g.choice([0, 0, .7]))
def bolt(x, y, r=2.2, z=3., both=True): ring(x, y, r, .8, z, both=both); dome(x, y, r*.62, z=z, warm=B, both=both)
def frame(y0, y1, seed):
    """Window border: sleeved pipes under loose cables, with heavy corners."""
    g = np.random.default_rng(seed); j = lambda n: tuple(np.sort(g.uniform(.05, .95, n)))
    for s in (0, 1):
        f = mir if s else (lambda p: p)
        tube(f([(6, y0+4.6), (118, y0+4.6)]), 4.4, joints=(.34, .74), jw=2.4, jr=1.1, jwarm=1); tube(f([(4.4, y0+14), (4.4, y1-12)]), 4, z=-.4, joints=(.5,), jw=2.4, jr=1.1, jwarm=1)
        tube(f([(12, y1-3.8), (122, y1-3.8)]), 3.6, joints=(.2, .8), jw=2.4, jr=1, jwarm=1)
        tube(f([(20, y0+10.4), (60, y0+12), (112, y0+9.6)]), 1.2, z=1, warm=1); tube(f([(10, y0+24), (11.5, y0+60), (9.4, y1-20)]), 1.1, z=0, warm=1)
        tube(f([(14, y1-9), (60, y1-7.4), (108, y1-9)]), 1., z=1, warm=1)
        for k in range(3):
            a = g.uniform(10, 108); l = g.uniform(14, 34); r = g.uniform(1, 1.9)
            tube(f([(a, y0+2), (a+l*.2, y0+9), (a+l*.7, y0-1), (a+l, y0+8)]), r, r*.6, z=3, warm=g.choice([.9, 1]), rib=0)
            b = g.uniform(y0+18, y1-34); tube(f([(1, b), (9, b+6), (0, b+14), (8, b+22)]), r*.9, r*.5, z=3, warm=g.choice([.9, 1]), rib=0)
        tube(f([(1, y0+26), (0, y0+2), (30, y0+2)]), 6.6, 1.4, z=2.4, warm=.2); tube(f([(1, y1-26), (0, y1-1), (32, y1-2)]), 6.3, 1.2, z=2.4, warm=.2)
    ring(8, y0+8, 2.7, .9, 7, warm=B, both=True); gem(8, y0+8, 2, z=7, both=True, pw=LIT)

# ================================================================ PLAYER 0..115
cables(60, 0, 0, W, 116, 1)
plate(3, 3, W-3, 113, 6, -4, 3, 3)
screen(13, 14, W-13, 60, 5, .20)
frame(0, 116, 1)
# spout: a sculpted fountain head hanging over the screen
for s in (1, -1):
    f = (lambda p: p) if s == 1 else mir
    tube(f([(76, 4), (98, 17), (112, 5), (131, 15)]), 3, 4.6, z=2.5); tube(f([(92, 3), (108, 25), (124, 14), (129, 31)]), 2, 3, z=4, warm=B)
    tube(f([(108, 2), (117, 8), (120, 30), (131, 37)]), 3.8, 1.2, z=3); tube(f([(84, 12), (96, 22), (106, 20), (112, 28)]), 2.2, .6, z=2, rib=2.4, warm=B)
    tube(f([(118, 40), (112, 50), (118, 58), (127, 60)]), 1.4, 2.6, z=3, warm=B)
dome(C, 8, 17, 11, 3, 7); dome(C, 19, 10, 15, 4, 8, warm=B); ring(C, 14, 6.6, 1.8, 9)
gem(C, 14, 5.2, z=8, pw=1+.16*np.cos(2*np.pi*T)); tube([(C-7, 31), (C, 36), (C+7, 31)], 2.4, z=9); dome(C, 32, 4, 3, 9, 3, warm=B)
# falling water across the screen
q = roi(C-9, 34, C+9, 62); u = (X[q]-C)/(4+(Y[q]-34)*.10); nn = flow(q, .8, 8, 4)
li = np.exp(-u*u*1.3)*(.45+.75*nn); m = (M[q] == 1) & (li > .10); E[q][m] = np.maximum(E[q][m], np.clip(li[m]+.12, 0, 1))
dome(C, 61, 15, 4.5, 1, 4); gem(C, 60, 9, 2.0, z=3, pw=1.15)
g = np.random.default_rng(12); q = roi(16, 16, 122, 60); x, y = X[q], Y[q]; ok = M[q] == 1
bars = np.array([5, 9, 14, 17, 15, 18, 13, 15, 10, 12, 8, 9, 6, 7, 4, 3]); i = ((x-22)//5).astype(int); inb = (i >= 0) & (i < 16) & ((x-22) % 5 < 4) & (y > 57-bars[np.clip(i, 0, 15)]) & (y < 57) & (y.astype(int) % 2 == 0) & ok
if not SKIN: E[q][inb] = (.52+.38*(57-y)/18)[inb]
q = roi(172, 34, 256, 58); x, y = X[q], Y[q]; ok = M[q] == 1; k = np.hypot(x-236, y-46); th = np.arctan2(y-46, x-236)
st = np.zeros(k.shape, bool)
for i in range(7):
    p0, p1 = (2*np.pi*i/7-np.pi/2, 2*np.pi*(i+3)/7-np.pi/2); ax, ay, bx, by = 236+8.6*np.cos(p0), 46+8.6*np.sin(p0), 236+8.6*np.cos(p1), 46+8.6*np.sin(p1)
    st |= (abs((bx-ax)*(y-ay)-(by-ay)*(x-ax))/np.hypot(bx-ax, by-ay) < .34) & (k < 8.8)
tick = (np.cos(16*(th-T*2*np.pi/16)) > .80) & (k > 10.6) & (k < 12.6)
for m, lv in ((st, .40), ((abs(k-9.4) < .5) | (abs(k-13.6) < .45), .50), (tick, .64)): m = m & ok; E[q][m] = np.maximum(E[q][m], np.clip(lv*LIT, 0, 1))
motes(18, 18, 256, 56, 22, 31)
# info wells
for x0, x1 in ((105, 124), (151, 170)):
    plate(x0-3, 43, x1+3, 58, 4, 0, 2, 3); screen(x0, 46, x1, 55, 2, .26, grid=False)
# seek conduit
plate(8, 61.5, W-8, 77, 6, -1, 3, 4)
q = roi(14, 64, W-14, 75); d = sbox(X[q], Y[q], 15, 65, W-15, 74, 4); v = (Y[q]-69.5)/4.5
li = .20+.62*np.exp(-((v+.12)/.42)**2)*(.62+.38*np.cos(X[q]*2*np.pi/3.4-T*4*np.pi)); glass(d, q, li, -2)
for x in (12.5, 41, 70): 
    for c in (x, W-x): tube([(c, 65.5), (c, 73.5)], 2.7, z=1.2); tube([(c, 64.5), (c, 74.5)], 1.2, z=3.2, warm=B)
for f in ((lambda p: p), mir):
    tube(f([(100, 3), (62, 20), (30, 2), (6, 34)]), 2.4, 3.8, z=5, rib=3, amp=.55, warm=1); tube(f([(6, 34), (-3, 54), (16, 66), (6, 88)]), 3.8, 2.2, z=5, rib=3, amp=.55, warm=1)
# lower deck pods
for s in (0, 1):
    x0, x1 = (17, 117) if s == 0 else (158, 258)
    tube([(x0+4, 94), (x1-4, 94)], 13.4, z=-6, squash=.8); tube([(x0+6, 94), (x1-6, 94)], 10, z=2.6, squash=.25)
    ring(x0+1, 94, 5, 1.8, 3, warm=B); ring(x1-1, 94, 5, 1.8, 3, warm=B)
for i in range(5):
    x = 29+i*19; w = 8 if i != 1 else 8.4
    plate(x-w-1, 85, x+w+1, 103, 5, 3, 2, .9 if PRESS else 2.4, warm=B if i == 1 else .25); q = roi(x-w-1, 85, x+w+1, 104)
    screen(x-w+2, 88, x+w-2, 100, 3, (.34 if i != 1 else .5)*LIT, grid=False)
for x in (179, 216):
    plate(x-15, 86, x+17, 102, 6, 3, 2, 2.2); 
screen(168, 89.5, 212, 98.5, 4, .22, grid=False)
q = roi(170, 90, 212, 98); u = (X[q] < 194) & (sbox(X[q], Y[q], 171, 91.5, 210, 96.5, 2.4) < 0); vv = np.exp(-((Y[q]-93.6)/1.5)**2)
if SKIN: u = sbox(X[q], Y[q], 171, 91.5, 210, 96.5, 2.4) < 0; vv = vv*(.25+.6*np.clip((X[q]-171)/39, 0, 1))   # a rising wedge of light, whatever the level
E[q][u] = np.maximum(E[q][u], .35+.6*vv[u])
if KNOBS: tube([(194, 90), (194, 98)], 3.2, z=5, warm=B if not SKIN else .15); gem(194, 94, 1.7, z=8, pw=LIT)
if SKIN and KNOBS: plate(93.5, 64, 106.5, 75, 4, 3, 2, 2.4, warm=B); gem(100, 69.5, 3.4, 3, z=8, pw=1.2*LIT)
for i in range(3): x = 222+i*14; ring(x, 94, 5.2, 1.9, 4, warm=B if i == 1 else 0); gem(x, 94, 4, z=4, pw=LIT)
# medallion
for s in (1, -1):
    f = (lambda p: p) if s == 1 else mir
    tube(f([(C-2, 76), (C-24, 80), (C-24, 100), (C-4, 114)]), 3.6, 4.4, z=5); tube(f([(C-14, 79), (C-30, 90), (C-24, 106), (C-14, 112)]), 2, 1.4, z=5, rib=2.4, warm=B)
    tube(f([(C-4, 80), (C-15, 88), (C-12, 101), (C-2, 108)]), 2, z=7, warm=B)
dome(C, 94, 12, 16, 4, 5); ring(C, 93, 7.4, 2.2, 9); gem(C, 93, 6, z=9, pw=1-.16*np.cos(2*np.pi*T))

q = roi(C-7, 86, C+7, 100); moon = (np.hypot(X[q]-C, Y[q]-93) < 5) & (np.hypot(X[q]-C-2.3, Y[q]-92) > 4.1); disc = np.hypot(X[q]-C, Y[q]-93) < 6
E[q][disc] *= .42*LIT; E[q][moon] = np.clip((.86+.12*np.cos(2*np.pi*T))*LIT, 0, 1)
runes(52, 108, 7, 7, 1); runes(178, 108, 7, 7, 4)

# ================================================================ EQUALIZER 116..231
o = 116
cables(70, 0, o, W, o+116, 2); plate(3, o+3, W-3, o+113, 6, -4, 3, 3)
# niche with the tiered fountain
q = roi(14, o+14, 76, o+110); d = sbox(X[q], Y[q], 33, o+15, 76, o+108, 14)
glass(d, q, .10+.16*np.exp(-(((X[q]-54.5)/15)**2+((Y[q]-o-40)/30)**2)), -5)
frame(o, o+116, 4)
fx = 54.5
def water(x0, x1, y0, y1, seed, pw=1., spread=0.):
    q = roi(min(x0, x1)-spread-2, y0, max(x0, x1)+spread+2, y1); t = (Y[q]-y0)/(y1-y0); cx = (x0+x1)/2; hw = abs(x1-x0)/2+spread*np.sqrt(np.clip(t, 0, 1))
    u = abs(X[q]-cx)/hw; n = flow(q, .75, 8, seed); li = (.22+.95*n*(.45+.55*u))*pw*(1-.35*t); m = (u < 1) & (t >= 0) & (t <= 1) & ((li > .30) | (SKIN & (M[q] == 0)))   # water always hides the metal core
    Z[q][m] = np.maximum(Z[q][m], 1.); M[q][m] = 1; E[q][m] = np.clip(li[m], 0, 1)
for s in (1, -1):
    f = (lambda p: p) if s == 1 else (lambda p: mir(p, fx))
    tube(f([(fx-3, o+88), (fx-5, o+76), (fx-2, o+66), (fx-3, o+56)]), 4, 2.6, z=-1); tube(f([(fx-1, o+48), (fx-5, o+42), (fx-1, o+36), (fx-1.6, o+30)]), 2.6, 1.6, z=0, warm=B)
    tube(f([(fx-12, o+106), (fx-18, o+94), (fx-6, o+92), (fx-5, o+80)]), 2.6, 1.8, z=1, warm=B)
water(fx-9, fx+9, o+36, o+55, 11, .95, 1); water(fx-15, fx+15, o+58, o+90, 12, .95, 1.5)
def bowl(y, a, b, z):
    dome(fx, y+b*.55, a*.82, b*1.25, z-2, b*1.1, warm=B); dome(fx, y, a, b, z, b*.9); q = roi(fx-a, y-b, fx+a, y+b); k = ((X[q]-fx)/(a*.84))**2+((Y[q]-y+b*.12)/(b*.58))**2
    glass(k-1, q, .45+.5*np.exp(-k*2.2)+.15*np.cos(np.sqrt(k)*14-T*2*np.pi), z+2)
bowl(o+33, 9, 3, 3); bowl(o+56, 15, 4.2, 4); bowl(o+94, 20, 6.4, 5)
dome(fx, o+27, 3.4, 5, 5, 4, warm=B); crystal(fx, o+22, 4.2, 9, 9, 1.02+.10*np.cos(2*np.pi*T))
motes(36, o+18, 73, o+100, 18, 7)
# preamp and ten vials
plate(80, o+38, 258, o+109, 5, -3.6, 2, 2)
def column(x, seed, lvl, y0=o+46, y1=o+98):
    tube([(x-6.2, y0-4), (x-6.2, y1+5)], 1.5, z=0, rib=3); tube([(x+6.2, y0-4), (x+6.2, y1+5)], 1.5, z=0, rib=3)
    vial(x, y0, y1, 3.7, lvl, seed)
    for y in (y0-1, y1+1): tube([(x-3, y), (x+3, y)], 3.4, z=0); tube([(x-3.6, y), (x+3.6, y)], 1.1, z=3, warm=B)
    tube([(x, y1+4), (x, y1+10)], 3.2, z=-1, rib=2.4); tube([(x, y0-8), (x, y0-4)], 2.6, z=-1, warm=B)
def knob(x, y): plate(x-6, y-3.6, x+6, y+3.6, 3, 3, 2, 2.4, warm=.5); tube([(x-5, y), (x+5, y)], .9, z=5); gem(x, y, 1.9 if not SKIN else 4.2, 1.5, z=8, pw=1.2*LIT if not SKIN else 1.8*LIT)
lv = [66, 60, 57, 63, 70, 76, 80, 74, 66, 60]
for i in range(10):
    x = 91+i*17.4 if not SKIN else round(91+i*17.4)+.5
    column(x, 30+i, 1.)
    if KNOBS: knob(x, o+(lv[i] if not SKIN else 72.5))
tube([(23, o+36), (23, o+104)], 9, z=-7, squash=.7); column(23+.5*SKIN, 50, 1.)
if KNOBS: knob(23+.5*SKIN, o+68+4.5*SKIN)
tube([(78, o+112), (70, o+70), (84, o+44), (78, o+16)], 3.6, 3, z=2, rib=3, amp=.55, warm=1); tube([(78, o+16), (74, o+2), (54, o+6), (36, o+12)], 3, 1.6, z=2, rib=3, amp=.55, warm=1)
tube([(33, o+104), (28, o+70), (34, o+30), (40, o+16)], 2.4, 1.6, z=2, rib=3, warm=1)
# curve display and dials
plate(92, o+12, 226, o+36, 8, 0, 3, 4); screen(97, o+16, 221, o+32, 5, .24)
for x in (243,): ring(x, o+25, 8, 2.4, 2); ring(x, o+25, 4.6, 1, 2, warm=B); gem(x, o+25, 3.6, z=3, pw=LIT)
for x in (84,): ring(x, o+25, 6, 2, 3, warm=B); gem(x, o+25, 4, z=4, pw=LIT*(.4 if PART in ('base', 'hover', 'down') else 1))
tube([(68, o+4), (80, o+16), (88, o+6), (112, o+9)], 3, 2, z=2, warm=B); tube([(200, o+9), (222, o+6), (232, o+16), (258, o+10)], 2, 3, z=2, warm=B)

# ================================================================ PLAYLIST 232..347
o = 232
cables(60, 0, o, W, o+116, 5); plate(3, o+3, W-3, o+113, 6, -4, 3, 3); frame(o, o+116, 8)
screen(12, o+15, W-19, o+84, 4, .13, grid=False)
tube([(W-14, o+18), (W-14, o+82)], 2.6, z=-1); 
if KNOBS: plate(W-17.5, o+22, W-10.5, o+40, 3, 2, 1.6, 2.4, warm=B if not SKIN else .15); gem(W-14, o+31, 1.7, 4, z=5, pw=LIT)
# collecting basin: a long glowing channel fed at the centre
tube([(12, o+88), (W-12, o+88)], 3.2, z=0, rib=0); 
q = roi(14, o+90, W-14, o+101); d = sbox(X[q], Y[q], 15, o+92, W-15, o+100, 4); k = np.hypot((X[q]-C)/3., Y[q]-o-96)
glass(d, q, .30+.30*np.cos(k*1.15-T*2*np.pi)*np.exp(-k/26)+.22*noise(q, 7, 1.2, 8), -2)
for x in (13, 39, 65, 91, 113): pipe([(x, o+86), (x, o+106)], 2.4, .6, (.2, .75), both=True, cw=1.2)
for i in range(4): x = 26+i*26; plate(x-9, o+89, x+9, o+104, 4, 2, 2, 1.2 if PRESS else 3, warm=.3); screen(x-5.5, o+92, x+5.5, o+101, 2.5, .36*LIT, grid=False)
plate(154, o+88, 262, o+106, 5, 2, 2, 3); screen(158, o+91, 258, o+103, 3, .22)
for s in (1, -1):
    f = (lambda p: p) if s == 1 else mir
    tube(f([(C-3, o+85), (C-22, o+86), (C-20, o+104), (C-2, o+112)]), 2.4, 3.4, z=4); tube(f([(C-2, o+3), (C-14, o+15), (C-30, o+5), (C-44, o+10)]), 4, 1.6, z=3, warm=B)
dome(C, o+99, 12, 11, 4, 4); ring(C, o+98, 6.6, 1.9, 8, warm=B); gem(C, o+98, 5.2, z=8); dome(C, o+7, 13, 7, 4, 5); gem(C, o+7, 7, 2.6, z=9)
# title plaques and window buttons
for y in (0, 116, 232):
    for x in (244, 257): ring(x, y+7, 3.6, 1.3, 7, warm=B); gem(x, y+7, 2.6, z=6, pw=LIT)

runes(103, 116+21, 15, 8, 2, .34, plaque=False); runes(52, 232+3, 7, 7, 5); runes(178, 232+3, 7, 7, 0)
# icons, engraved as light on the buttons
ICON = dict(prev=["#...#", "#..##", "#.###", "#..##", "#...#"], play=["##...", "####.", "#####", "####.", "##..."], pause=["##.##"]*5, stop=["#####"]*5, next=["#...#", "##..#", "###.#", "##..#", "#...#"])
def icon(rows, cx, cy, lv=1.):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == "#": x0, y0 = int(cx-len(r)/2+i+.5), int(cy-len(rows)/2+j+.5); E[y0*S:y0*S+S, x0*S:x0*S+S] = lv
for i, n in enumerate(["prev", "play", "pause", "stop", "next"]): icon(ICON[n], 29+i*19, 94, 1. if i != 1 else .06)
for i, r in enumerate([["..#..", "..#..", "#####", "..#..", "..#.."], [".....", ".....", "#####", ".....", "....."], ["#.#.#", ".....", "#.#.#", ".....", "#.#.#"], ["#####", ".....", "#####", ".....", "#####"]]): icon(r, 26+i*26, 232+96.5)
if SKIN:                                           # marks on the round buttons
    for y, g in ((0, ["...", "...", "###"]), (116, [".#.", "###", "#.#"]), (232, ["...", "#.#", "..."])):
        for x, r in ((244, g), (257, ["#.#", ".#.", "#.#"])): icon(r, x+.5, y+7.5, .06 if PART == "on" else 1.)
    for i, r in enumerate([["....#", "..#.#", "#.#.#", "#.#.#"], ["#.###", ".....", "#.###", ".....", "#.###"], [".###.", "#...#", "#.#.#", "..###", "...#."] if PART != "one" else ["..#..", ".##..", "..#..", "..#..", ".###."]]): icon(r, 222+i*14, 94, .06 if PART in ("on", "one") else 1.)
Image.fromarray(render().astype(np.uint8)).save(f"{out}/{PART if PART not in ('', 'base') else 'f'+os.environ.get('FRAME', '0')}.png")
