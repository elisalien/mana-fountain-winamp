"""Relief renderer: sculpts a height map from tubes, plates and domes, lights it, then reduces to 1x."""
import os
import numpy as np
from PIL import Image
W, H, S = 275, 348, 3
T = int(os.environ.get('FRAME', 0))/8          # position in the 8-frame loop
Y, X = np.mgrid[0:H*S, 0:W*S].astype(np.float32); X = (X+.5)/S; Y = (Y+.5)/S
Z = np.full(X.shape, -6., np.float32)      # height, in 1x pixels
E = np.zeros_like(Z)                       # mana light, 0..1
M = np.zeros(X.shape, np.uint8)            # 0 metal, 1 glass/void
WARM = np.zeros_like(Z)                    # bronze tint
rng = np.random.default_rng(3)

def roi(x0, y0, x1, y1):
    return np.s_[max(int(y0*S), 0):max(int(y1*S)+1, 0), max(int(x0*S), 0):max(int(x1*S)+1, 0)]
def put(q, h, ok, warm=0., mat=0):
    m = ok & (h > Z[q]); Z[q][m] = h[m]; M[q][m] = mat; E[q][m] = 0; WARM[q][m] = warm if np.isscalar(warm) else warm[m]
def bez(p, n=36):
    p = np.array(p, float); t = np.linspace(0, 1, n)[:, None]
    if len(p) == 2: return p[0]+(p[1]-p[0])*np.linspace(0, 1, 2)[:, None]
    if len(p) == 3: return (1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2]
    return (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]
def mir(p, c=W/2): return [(2*c-x, y) for x, y in p]
def tube(p, r0, r1=None, z=0., rib=0, amp=.5, warm=0., squash=1., joints=(), jw=2.2, jr=1.3, jwarm=None):
    r1 = r0 if r1 is None else r1; path = bez(p); m = max(r0, r1)+1
    q = roi(*(path.min(0)-m), *(path.max(0)+m)); x, y = X[q], Y[q]
    if x.size == 0: return
    bh = np.full(x.shape, -99., np.float32); bs = np.zeros_like(x); bd = np.full(x.shape, 99., np.float32); br = np.ones_like(x)
    L = np.hypot(*np.diff(path, axis=0).T); s = 0; tot = L.sum()
    for (ax, ay), (bx, by), l in zip(path[:-1], path[1:], L):
        if l < 1e-6: continue
        t = np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/l**2, 0, 1); r = r0+(r1-r0)*(s+t*l)/tot
        dd = np.hypot(x-ax-t*(bx-ax), y-ay-t*(by-ay)); c = dd-r < bd-br; bd[c] = dd[c]; br[c] = r[c]; bs[c] = (s+t*l)[c]; s += l
    rr = br; w = np.full(x.shape, warm, np.float32)
    for c in joints:                               # flat-ended sleeves: wide band, thin lips
        a = abs(bs-c*tot); rr = np.where(a < jw, br+jr, rr); rr = np.where(abs(a-jw) < .55, br+jr+.9, rr); rr = np.where(a < .45, br+jr-.7, rr)
        if jwarm is not None: w[a < jw+.55] = jwarm
    ok = bd < rr; bh = np.sqrt(np.maximum(rr*rr-bd*bd, 0))*squash
    if rib: bh = bh-amp*np.exp(-((bs % rib-rib/2)/(rib*.16))**2)
    put(q, bh+z, ok, w)
def pipe(p, r, z=0., collars=(), warm=0., cw=2.2, both=False):
    """Pipe with raised collars at the given fractions of its length."""
    for pts in ([p, mir(p)] if both else [p]): tube(pts, r, z=z, warm=warm, joints=collars, jw=cw)
def dome(cx, cy, a, b=None, z=0., h=None, warm=0., both=False):
    b = a if b is None else b; h = min(a, b)*.8 if h is None else h
    for c in ([cx, W-cx] if both else [cx]):
        q = roi(c-a-1, cy-b-1, c+a+1, cy+b+1); k = ((X[q]-c)/a)**2+((Y[q]-cy)/b)**2
        put(q, z+h*np.sqrt(np.maximum(1-k, 0)), k < 1, warm)
def ring(cx, cy, R, r, z=0., warm=0., both=False):
    for c in ([cx, W-cx] if both else [cx]):
        q = roi(c-R-r-1, cy-R-r-1, c+R+r+1, cy+R+r+1); d = np.hypot(X[q]-c, Y[q]-cy)-R
        put(q, z+np.sqrt(np.maximum(r*r-d*d, 0)), abs(d) < r, warm)
def sbox(x, y, x0, y0, x1, y1, r):
    qx = abs(x-(x0+x1)/2)-(x1-x0)/2+r; qy = abs(y-(y0+y1)/2)-(y1-y0)/2+r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-r
def plate(x0, y0, x1, y1, r=4, z=0., bev=2., h=2., warm=0., both=False):
    for a, b in ([(x0, x1), (W-x1, W-x0)] if both else [(x0, x1)]):
        q = roi(a-1, y0-1, b+1, y1+1); d = sbox(X[q], Y[q], a, y0, b, y1, r); t = np.clip(-d/bev, 0, 1)
        put(q, z+h*np.sqrt(1-(1-t)**2), d < 0, warm)
def groove(p, w=.7, depth=.8):
    path = bez(p); q = roi(*(path.min(0)-3), *(path.max(0)+3)); x, y = X[q], Y[q]; best = np.full(x.shape, 99., np.float32)
    for (ax, ay), (bx, by) in zip(path[:-1], path[1:]):
        l2 = (bx-ax)**2+(by-ay)**2+1e-9; t = np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/l2, 0, 1)
        best = np.minimum(best, np.hypot(x-ax-t*(bx-ax), y-ay-t*(by-ay)))
    Z[q] -= depth*np.exp(-(best/w)**2)
def glass(sd, q, light, z=-3.):
    """Cut a recess and fill it with mana light (array or scalar)."""
    m = sd < 0; Z[q][m] = z; M[q][m] = 1; WARM[q][m] = 0; E[q][m] = light[m] if not np.isscalar(light) else light
def screen(x0, y0, x1, y1, r=3, base=.2, grid=True):
    q = roi(x0-1, y0-1, x1+1, y1+1); x, y = X[q], Y[q]; d = sbox(x, y, x0, y0, x1, y1, r)
    v = (y-y0)/(y1-y0); u = (x-x0)/(x1-x0)
    li = base*(.75+.6*v)+.10*np.exp(-((u-.5)/.35)**2)
    if grid: li = li*np.where((y.astype(int) % 2) == 0, 1., .84)
    li = li+.28*np.exp(-np.maximum(-d, 0)/1.1)
    glass(d, q, li)
def noise(q, sx, sy, seed):
    r = np.random.default_rng(seed).random((64, 64)); x = (X[q]/sx); y = (Y[q]/sy)
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-i, y-j; u, v = u*u*(3-2*u), v*v*(3-2*v)
    g = lambda a, b: r[b % 64, a % 64]
    return (g(i, j)*(1-u)+g(i+1, j)*u)*(1-v)+(g(i, j+1)*(1-u)+g(i+1, j+1)*u)*v
def flow(q, sx, sy, seed, rows=2):
    """Falling noise. It wraps every `rows` cells, so one loop moves exactly one period."""
    r = np.random.default_rng(seed).random((rows, 97)); x = X[q]/sx; y = Y[q]/sy-T*rows
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-i, y-j; u, v = u*u*(3-2*u), v*v*(3-2*v)
    g = lambda a, b: r[b % rows, a % 97]
    return (g(i, j)*(1-u)+g(i+1, j)*u)*(1-v)+(g(i, j+1)*(1-u)+g(i+1, j+1)*u)*v
def vial(cx, y0, y1, r, level=1., seed=0):
    """Glass cylinder of mana with a hot core."""
    q = roi(cx-r-1, y0-1, cx+r+1, y1+1); x, y = X[q], Y[q]; u = (x-cx)/r
    d = sbox(x, y, cx-r, y0, cx+r, y1, r*.7); n = flow(q, 2.6, 8, seed)
    n = np.clip((n-.25)*1.9, 0, 1); li = .14+.26*np.sqrt(np.maximum(1-u*u, 0))+.72*np.exp(-((u+.12)/.36)**2)*(.22+.85*n)*level
    li *= .72+.28*np.cos((y-y0)/(y1-y0)*np.pi*2)**2
    glass(d, q, li, z=-1.)
def gem(cx, cy, a, b=None, z=2., both=False, pw=1.):
    b = a if b is None else b
    for c in ([cx, W-cx] if both else [cx]):
        q = roi(c-a-1, cy-b-1, c+a+1, cy+b+1); u, v = (X[q]-c)/a, (Y[q]-cy)/b; k = u*u+v*v; m = k < 1
        li = (.22+.55*np.clip(.45*u+.75*v+.35, 0, 1)+.75*np.exp(-((u+.35)**2+(v+.42)**2)/.05))*pw
        Z[q][m] = z; M[q][m] = 1; E[q][m] = li[m]
def crystal(cx, cy, w, h, z=6., pw=1.):
    """Upright faceted crystal; each facet holds one light level."""
    q = roi(cx-w-1, cy-h-1, cx+w+1, cy+h+1); u, v = (X[q]-cx)/w, (Y[q]-cy)/h
    m = abs(u)+np.maximum(abs(v)-.35, 0)/.65 < 1; hi = abs(v) < .35
    li = np.select([(u < -.3) & hi, (u < .12) & hi, (u < .6) & hi, hi, (u < 0) & (v < 0), v < 0, u < 0], [.62, .95, .46, .30, .80, .38, .50], .24)
    Z[q][m] = z; M[q][m] = 1; E[q][m] = li[m]*pw
def light(x, y, lv):
    """Set one 1x pixel of mana light, whatever is under it."""
    x, y = int(x), int(y); c = np.s_[y*S:y*S+S, x*S:x*S+S]; M[c] = 1; E[c] = np.maximum(E[c], lv)
RUNES = ["#.##.#.#..#.###", ".#.###.#..#..#.", "##.#.###.#..#..", "#..##.#.##..#..", ".#.#.#.#.#.#.#.", "#.###.#.##.###.", "..#.##.#..##.#.", "#.#.#..#..#.#.#"]
def runes(x0, y0, n, step, seed, base=.46, plaque=True):
    """Row of engraved 3x5 glyphs; a wave of light runs through them once per loop."""
    if plaque:
        x1, y1 = x0+n*step-step+3, y0+5; plate(x0-5, y0-2.6, x1+5, y1+2.6, 4, 4, 1.4, 1.6, warm=1); q = roi(x0-4, y0-2, x1+4, y1+2)
        glass(sbox(X[q], Y[q], x0-3, y0-1.3, x1+3, y1+1.3, 3), q, .10, 4)
    for i in range(n):
        g = RUNES[(i*3+seed) % len(RUNES)]; lv = base+.30*max(0, np.cos(2*np.pi*(T-i/n)))**2
        for k, ch in enumerate(g):
            if ch == "#": light(x0+i*step+k % 3, y0+k//3, lv)
def motes(x0, y0, x1, y1, n, seed):
    """Drifting sparks: each fades in, climbs 3 px and fades out within the loop."""
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, y, ph, big = r.uniform(x0, x1), r.uniform(y0, y1), r.random(), r.random() < .3
        t = (T+ph) % 1; a = np.sin(np.pi*t)**2; yy = y-3*t
        if a < .15 or M[int(yy)*S+1, int(x)*S+1] != 1: continue
        light(x, yy, .35+.6*a)
        if big and a > .6:
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): light(x+d[0], yy+d[1], .42)
def blur(a, r):
    r = max(int(r*S/2), 1); a = a.astype(np.float32)
    for _ in range(3):
        for ax in (0, 1):
            pad = [(0, 0), (0, 0)]; pad[ax] = (r+1, r); c = np.cumsum(np.pad(a, pad, "edge"), ax, dtype=np.float64)
            a = ((np.take(c, range(2*r+1, c.shape[ax]), ax)-np.take(c, range(0, c.shape[ax]-2*r-1), ax))/(2*r+1)).astype(np.float32)
    return a
def curve(v, stops):
    k = [s[0] for s in stops]; return np.stack([np.interp(v, k, [int(s[1][i:i+2], 16) for s in stops]) for i in (1, 3, 5)], -1)
STEEL = [(0, "#040409"), (.16, "#101119"), (.34, "#282a36"), (.52, "#4b5060"), (.68, "#7b8390"), (.84, "#b9c1c6"), (1, "#f4f5f0")]
# Accent metal: anodised sapphire, away from the teal of the mana. The name is kept from the first bronze version.
BRONZE = [(0, "#04050a"), (.16, "#0e1322"), (.34, "#1f2a4a"), (.52, "#374a7c"), (.68, "#5b70a6"), (.84, "#99aad0"), (1, "#e8edf8")]
MANA = [(0, "#04080b"), (.15, "#0a1820"), (.32, "#12303d"), (.5, "#20505f"), (.68, "#417f8b"), (.84, "#86b7b9"), (1, "#e2f0ea")]
def render():
    z = blur(Z, .34); gy, gx = np.gradient(z, 1/S); n = 1/np.sqrt(gx*gx+gy*gy+1); nx, ny = -gx*n, -gy*n
    dif = np.clip(nx*-.42+ny*-.66+n*.55, 0, 1)
    ry = 2*n*ny; env = .5-.5*ry                       # chrome: bright sky, dark horizon, dim ground bounce
    chrome = np.interp(env, [0, .3, .47, .56, .7, .86, 1], [.12, .36, .10, .30, .66, 1., .60])
    hx, hy, hz = -.26, -.42, .87; spec = np.clip(nx*hx+ny*hy+n*hz, 0, 1)**42
    ao = np.clip(1-.17*np.maximum(blur(Z, 3.4)-z, 0), .12, 1)*np.clip(1-.10*np.maximum(blur(Z, 9)-z, 0), .3, 1)
    sh = np.ones_like(z)
    for k in range(1, 7):
        o = int(k*S*.62); s = np.pad(z, ((o, 0), (o, 0)), "edge")[:z.shape[0], :z.shape[1]]
        sh = np.minimum(sh, 1-.55*np.clip((s-z-k*.75)/1.2, 0, 1))
    v = (.05+.46*dif+.50*chrome*(.35+.65*dif))*ao*sh+.7*spec*sh
    v = np.clip(v*(1+.04*(noise(np.s_[:, :], 2.2, 1.1, 9)-.5)), 0, 1)
    w = np.clip(WARM, 0, 1)[..., None]; col = curve(v, STEEL)*(1-w)+curve(v, BRONZE)*w
    li = np.where(M == 1, E, 0); g1, g2 = blur(li, 2.4), blur(li, 9)
    glow = (np.clip(g1, 0, 1)*.42+np.clip(g2, 0, 1)*.34)[..., None]*np.array([52, 128, 146.])
    col = col+glow*(.12+1.0*dif[..., None]*ao[..., None])
    gl = curve(np.clip(li*.93+.06*g1*(li > .3), 0, 1), MANA); m = (M == 1)[..., None]; rim = np.clip((blur(Z, 1.4)-z-1.2)*.25, 0, .55)[..., None]
    col = np.where(m, gl*(1-rim*.7), col); col = np.clip(col, 0, 255)
    o = col.reshape(H, S, W, S, 3).mean((1, 3)); pad = np.pad(o, ((1, 1), (1, 1), (0, 0)), "edge")
    soft = sum(pad[1+a:H+1+a, 1+b:W+1+b] for a in (-1, 0, 1) for b in (-1, 0, 1))/9
    return np.clip(o+.75*(o-soft), 0, 255)
