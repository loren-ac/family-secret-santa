"""The farmhouse at dusk, in 3D. x right, y away from you, z up. Metres."""
from kit import *

AMBER = (1.0, .62, .26)

def materials():
    M = {}
    M["snow"] = mat("snow", (.84, .885, .96), .62, sss=.35, bump=.22, bscale=38, vary=.05, vscale=2)
    M["wall"] = mat("wall", (.80, .80, .79), .55, bump=.12, bscale=30, vary=.10, vscale=2.2, stretch=(.4, 1, 1))
    M["trim"] = mat("trim", (.86, .86, .85), .42)
    M["metal"] = mat("metal", (.36, .40, .44), .38, .6, vary=.25)
    M["green"] = mat("green", (.035, .19, .11), .45, .1)
    M["porchfloor"] = mat("porchfloor", (.22, .24, .27), .6, bump=.2, bscale=20, vary=.3, vscale=6, stretch=(1, .2, 1))
    M["stone"] = mat("stone", (.58, .55, .50), .8, bump=.5, bscale=9, vary=.35, vscale=3)
    M["earth"] = mat("earth", (.23, .185, .11), .95, bump=1, bscale=30, color2=(.10, .13, .045), vscale=5)
    M["red"] = mat("red", (.34, .035, .032), .7, bump=.3, bscale=14, vary=.4, vscale=3, stretch=(3, 3, .5))
    M["dark"] = mat("dark", (.012, .016, .03), .15, coat=.6)
    M["iron"] = mat("iron", (.13, .075, .06), .7, .3, bump=.5, bscale=25, color2=(.24, .10, .05), vscale=8)
    M["black"] = mat("black", (.03, .03, .035), .45, .5)
    M["bark"] = mat("bark", (.075, .052, .046), .92, bump=1, bscale=12, stretch=(1, 1, .25))
    M["fir"] = mat("fir", (.022, .075, .046), .7, sheen=.2, color2=(.045, .12, .06), vscale=4)
    M["fardark"] = mat("fardark", (.03, .055, .07), .9)
    M["brick"] = brick("brickout", 3.2)
    M["wood"] = mat("wood", (.16, .17, .18), .8, bump=.5, bscale=10, vary=.4, stretch=(.2, 2, 2))
    M["brownwood"] = mat("brownwood", (.15, .075, .04), .85, bump=.5, bscale=9, vary=.45, stretch=(3, 3, .3))
    M["berry"] = mat("berry", (.42, .018, .03), .55, bump=1, bscale=55, sheen=.4, color2=(.22, .01, .02), vscale=20)
    M["ribbon"] = mat("ribbon", (.55, .02, .03), .35, coat=.4)
    M["gift1"] = mat("gift1", (.05, .22, .14), .5); M["gift2"] = mat("gift2", (.78, .74, .66), .6); M["gold"] = mat("gold", (.8, .5, .14), .3, .7)
    M["white"] = mat("porcelain", (.90, .91, .93), .3, sss=.3, coat=.5)
    M["bulb"] = emitter("bulb", (1, .64, .25), 26); M["flame"] = emitter("flame", (1, .55, .20), 26); M["lamp"] = emitter("lampglass", (1, .74, .42), 5)
    M["wax"] = mat("wax", (.95, .72, .42), .5, sss=.6, emit=(1, .5, .16), power=1.6)
    M["votive"] = mat("votive", (.95, .62, .30), .35, sss=.4, emit=(1, .33, .07), power=1.15, coat=.6)
    M["glass"] = mat("glass", (1, 1, 1), .05, trans=1)
    M["pink"] = mat("curtain", (.9, .85, .78), .9)
    return M

# ---------- house pieces ----------
def clapboards(x0, x1, z0, z1, y, holes, m, lap=.155, top=None, flip=False, out=-1):
    """Lapped boards on a wall facing -y (or along x when flip), leaving holes for windows. top(x) limits gables."""
    b = Build(); z = z0
    P = (lambda u, d, h: (y + out * d, u, h)) if flip else (lambda u, d, h: (u, y + out * d, h))
    while z < z1 - .02:
        h = min(z + lap, z1); cuts = [(x0, x1)]
        for hx0, hx1, hz0, hz1 in holes:
            if h > hz0 + .01 and z < hz1 - .01:
                nx = []
                for a, c in cuts:
                    if hx1 <= a or hx0 >= c: nx.append((a, c)); continue
                    if hx0 > a: nx.append((a, hx0))
                    if hx1 < c: nx.append((hx1, c))
                cuts = nx
        for a, c in cuts:
            a2, c2 = a, c
            if top:
                lo, hi = top(z), top(h)
                a, c = max(a, lo[0]), min(c, lo[1]); a2, c2 = max(a2, hi[0]), min(c2, hi[1])
                if c - a < .05: continue
                if c2 < a2: a2 = c2 = (a2 + c2) / 2
            b.quad(P(a, .045, z), P(c, .045, z), P(c2, .012, h + .012), P(a2, .012, h + .012))
            b.quad(P(a, 0, z), P(c, 0, z), P(c, .045, z), P(a, .045, z))
        z += lap
    return b.done(m)

def window(cx, z0, w, h, y, M, n, cols=3, rows=4, scene=None, flip=False, out=-1, power=1.0, sill=True, t=.13):
    """Framed window with a warm room behind it that belongs to light group w<n>."""
    P = (lambda u, d, q: (y + out * d, u, q)) if flip else (lambda u, d, q: (u, y + out * d, q))
    def bx(u0, u1, d0, d1, q0, q1, m, bv=.012, g=None):
        a, b = P(u0, d0, q0), P(u1, d1, q1)
        return box(tuple(map(min, a, b)), tuple(map(max, a, b)), m, bv, group=g)
    bx(cx - w / 2 - t, cx - w / 2, -.05, .09, z0 - .02, z0 + h + .02, M["trim"]); bx(cx + w / 2, cx + w / 2 + t, -.05, .09, z0 - .02, z0 + h + .02, M["trim"])
    bx(cx - w / 2 - t - .05, cx + w / 2 + t + .05, -.05, .13, z0 + h, z0 + h + .17, M["trim"]); bx(cx - w / 2 - t - .05, cx + w / 2 + t + .05, -.05, .17, z0 - .1, z0, M["trim"])
    s = .022
    for i in range(1, cols): u = cx - w / 2 + w * i / cols; bx(u - s / 1.6, u + s / 1.6, -.02, .03, z0, z0 + h, M["trim"], .004)
    for i in range(1, rows):
        q = z0 + h * i / rows; k = 2.0 if rows % 2 == 0 and i == rows // 2 else .7
        bx(cx - w / 2, cx + w / 2, -.02, .035, q - s * k, q + s * k, M["trim"], .004)
    # room behind
    g = f"w{n}"; dep = .95
    wm = mat("room", (.78, .60, .40), .9)
    bx(cx - w / 2 - .1, cx + w / 2 + .1, -dep - .03, -dep, z0 - .1, z0 + h + .1, wm, 0)
    for u in (cx - w / 2 - .12, cx + w / 2 + .1): bx(u, u + .02, -dep, -.05, z0 - .1, z0 + h + .1, wm, 0)
    bx(cx - w / 2 - .1, cx + w / 2 + .1, -dep, -.05, z0 - .12, z0 - .1, wm, 0); bx(cx - w / 2 - .1, cx + w / 2 + .1, -dep, -.05, z0 + h + .1, z0 + h + .12, wm, 0)
    a = P(cx, -.42, z0 + h * .93)
    point(a, AMBER, 26 * w * h * power, .12, g)
    c, l = P(cx, .22, z0 + h * .5), P(cx, 3.4, z0 - 2.0)
    area(c, l, AMBER, 34 * w * h * power, w * .9, h * .9, g, 2.4)
    if scene == "curtain":
        for sg in (-1, 1):
            b = Build(); k = 9
            for i in range(k):
                f0, f1 = i / k, (i + 1) / k
                q0 = [P(cx + sg * w * (.5 - .26 * f), -.12 - .035 * math.sin(i * 2.2 + j * 2.2), z) for j, f in enumerate((f0, f1)) for z in (z0, z0 + h)]
                b.quad(q0[0], q0[2], q0[3], q0[1])
            b.done(M["pink"], True)
    if snowy_sill and sill:
        at = P(cx, .1, z0 + .0); cap(at, w * .56 if not flip else .08, .075 if not flip else w * .56, .075, M["snow"], n)
snowy_sill = True

def column(x, y, z0, z1, M, r=.135):
    h = z1 - z0
    lathe([(0, 0), (r * 1.7, 0), (r * 1.7, .09), (r * 1.4, .12), (r * 1.45, .17), (r * 1.08, .21), (r * 1.02, .3), (r * .86, h - .26), (r * .98, h - .22), (r * .9, h - .17), (r * 1.35, h - .1), (r * 1.35, h - .07)], M["trim"], (x, y, z0), 28)
    box((x - r * 1.55, y - r * 1.55, z1 - .07), (x + r * 1.55, y + r * 1.55, z1), M["trim"], .01)

def garland(p, q, sag, M, n=70, r=.13, bulbs=9, seed=0):
    p, q = V(p), V(q); rr = random.Random(seed); b = Build(); L = []
    for i in range(n + 1):
        t = i / n; c = p.lerp(q, t); c.z -= sag * 4 * t * (1 - t); L.append(c)
    d = (q - p).normalized()
    for c in L:
        for k in range(14):
            a = rr.uniform(0, 6.283); o = V((0, 0, 1)) * math.cos(a) + d.cross(V((0, 0, 1))) * math.sin(a)
            tip = c + o * r * rr.uniform(.75, 1.15) + d * rr.uniform(-.09, .09); s = d * .012 + V((0, 0, .008))
            b.quad(c - s, c + s, tip + s * .4, tip - s * .4)
    b.done(M["fir"]); tube(L[::6] + [L[-1]], r * .36, M["fir"], 1)
    for i in range(bulbs):
        c = L[int((i + .5) / bulbs * n)]; ball(c + V((0, -r * .8, rr.uniform(-.05, .05))), .03, M["bulb"], 2, "env")

def wreath(at, r, M):
    b = Build(); rr = random.Random(2)
    for i in range(260):
        a = rr.uniform(0, 6.283); c = V((math.cos(a) * r, 0, math.sin(a) * r)); f = rr.uniform(0, 6.283)
        o = V((math.cos(a) * math.cos(f), -abs(math.sin(f)), math.sin(a) * math.cos(f))); t = V((-math.sin(a), 0, math.cos(a)))
        tip = c + o * r * .36 * rr.uniform(.7, 1.1) + t * r * .2; b.quad(c - t * .015, c + t * .015, tip + t * .006, tip - t * .006)
    o = b.done(M["fir"]); o.location = at
    for i in range(9): a = i * .7; ball((at[0] + math.cos(a) * r, at[1] - r * .3, at[2] + math.sin(a) * r), r * .075, M["ribbon"], 2)
    for sg in (-1, 1):
        tube([(at[0], at[1] - r * .4, at[2] - r), (at[0] + sg * r * .55, at[1] - r * .45, at[2] - r * .62), (at[0] + sg * r * .62, at[1] - r * .4, at[2] - r * 1.2), (at[0], at[1] - r * .42, at[2] - r)], r * .085, M["ribbon"], 2)
        tube([(at[0], at[1] - r * .42, at[2] - r), (at[0] + sg * r * .2, at[1] - r * .46, at[2] - r * 1.4), (at[0] + sg * r * .36, at[1] - r * .4, at[2] - r * 1.8)], r * .07, M["ribbon"], 2)

def urn(at, s, M, seed=0):
    x, y, z = at
    box((x - .3 * s, y - .3 * s, z), (x + .3 * s, y + .3 * s, z + .12 * s), M["iron"], .02); box((x - .24 * s, y - .24 * s, z + .12 * s), (x + .24 * s, y + .24 * s, z + .5 * s), M["iron"], .02); box((x - .29 * s, y - .29 * s, z + .5 * s), (x + .29 * s, y + .29 * s, z + .58 * s), M["iron"], .02)
    lathe([(0, .58), (.17, .58), (.17, .62), (.07, .68), (.06, .78), (.12, .83), (.27, .92), (.31, 1.06), (.29, 1.14), (.40, 1.20), (.41, 1.25), (.36, 1.25), (.3, 1.18), (0, 1.16)], M["iron"], (x, y, z), 30, s)
    cap((x, y, z + 1.2 * s), .36 * s, .36 * s, .17 * s, M["snow"], seed)
    b = Build(); r = random.Random(seed)
    for i in range(46):
        a = r.uniform(0, 6.283); el = r.uniform(.25, 1.45); l = s * r.uniform(.45, .72); d = V((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))); sd = V((-math.sin(a), math.cos(a), 0)) * .016 * s
        c = V((x, y, z + 1.24 * s)); m = c + d * l * .55; e = c + d * l + V((0, 0, -.12 * l * math.cos(el)))
        b.quad(c - sd, c + sd, m + sd * .8, m - sd * .8); b.tri(m - sd * .8, m + sd * .8, e)
    b.done(mat("spike", (.05, .11, .12), .5))

def candle(at, M, s=1.0, lit=1.0):
    x, y, z = at
    lathe([(0, 0), (.046, 0), (.052, .012), (.057, .125), (.05, .125), (.045, .06), (0, .058)], M["votive"], at, 20, s, group="fl")
    ball((x, y, z + .105 * s), (.012 * s, .012 * s, .036 * s), M["flame"], 2, "fl")
    point((x, y, z + .2 * s), (1, .47, .15), 4.2 * lit * s, .05, "fl")

def lantern(at, M, rot=0, s=1.0):
    P = []
    w, h = .17, .34
    P.append(box((-w - .03, -w - .03, 0), (w + .03, w + .03, .04), M["metalL"], .008))
    for sx in (-1, 1):
        for sy in (-1, 1): P.append(box((sx * w - .014, sy * w - .014, .04), (sx * w + .014, sy * w + .014, h), M["metalL"], .004))
    P.append(box((-w - .025, -w - .025, h), (w + .025, w + .025, h + .025), M["metalL"], .006))
    # petals cut in the sides
    for k in range(4):
        a = k * math.pi / 2; n = V((math.cos(a), math.sin(a), 0)); t = V((-n.y, n.x, 0)); c = n * w + V((0, 0, .04 + (h - .04) / 2))
        for i in range(8):
            f = i * math.pi / 4; e = c + (t * math.cos(f) + V((0, 0, 1)) * math.sin(f)) * .135; m1 = c + (t * math.cos(f + .24) + V((0, 0, 1)) * math.sin(f + .24)) * .075; m2 = c + (t * math.cos(f - .24) + V((0, 0, 1)) * math.sin(f - .24)) * .075
            P.append(tube([c, m1, e, m2, c], .0055, M["metalL"], 1))
        for sg in (-1, 1): P.append(tube([c + t * sg * .15 + V((0, 0, -.14)), c + t * sg * .05 + V((0, 0, -.1)), c + t * sg * .15 + V((0, 0, .0))], .005, M["metalL"], 1))
    b = Build(); q = w + .025
    top = (0, 0, h + .23)
    for (ax, ay), (bx, by) in (((-q, -q), (q, -q)), ((q, -q), (q, q)), ((q, q), (-q, q)), ((-q, q), (-q, -q))): b.tri((ax, ay, h + .025), (bx, by, h + .025), top)
    P.append(b.done(M["metalL"])); P.append(lathe([(0, 0), (.03, 0), (.028, .05), (.036, .055), (.03, .075), (0, .08)], M["metalL"], (0, 0, h + .2), 14))
    P.append(tube([(.05 * math.cos(i * .785), 0, h + .30 + .05 * math.sin(i * .785)) for i in range(9)], .005, M["metalL"], 1))
    P.append(lathe([(0, 0), (.065, 0), (.065, .17), (.05, .165), (0, .16)], M["wax"], (0, 0, .045), 18, group="fl")); P.append(ball((0, 0, .235), (.012, .012, .03), M["flame"], 2, "fl"))
    P.append(point((0, 0, .25), (1, .5, .17), 9 * s, .03, "fl"))
    return group_empty(P, at, rot, s)

def gift(c, d, m, rib, rot=0):
    x, y, z = c; a, b, h = d
    P = [box((-a / 2, -b / 2, 0), (a / 2, b / 2, h), m, .012), box((-a / 2 - .004, -.022, -.002), (a / 2 + .004, .022, h + .004), rib, .003), box((-.022, -b / 2 - .004, -.002), (.022, b / 2 + .004, h + .004), rib, .003)]
    for sg in (-1, 1): P.append(tube([(0, 0, h), (sg * .09, .02, h + .09), (sg * .13, .01, h + .03), (0, 0, h + .005)], .014, rib, 2))
    return group_empty(P, c, rot)

# ---------- everything ----------
PATH = [(-.35, -3.55), (-.30, -5.2), (-.12, -7.1), (.05, -9.1), (-.02, -11.2), (-.18, -13.4), (-.10, -15.7), (.12, -18.1), (.25, -20.6), (.2, -23), (.1, -26), (.1, -29), (.1, -32)]
def path_dist(x, y):
    best = 9
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))); best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best

ELE = (2.05, -10.6)
PRINTS = []
for i in range(0):
    t = i / 25; x = 7.6 - 6.3 * t + 1.1 * math.sin(t * 4.2); y = -19.5 + 15.4 * t; PRINTS.append((x + (.26 if i % 2 else -.26), y))
def ground_h(x, y):
    h = .16 * fbm(x * .11, y * .11, 3) + .085 * fbm(x * .42, y * .42, 1) + .022 * fbm(x * 1.6, y * 1.6, 5)
    d = path_dist(x, y)
    if y < -3.0: h = h - .20 * max(0, 1 - max(0, (d - .52 + .16 * fbm(x * 1.7, y * 1.7, 9))) / .3) + .05 * math.exp(-((d - 1.05) / .3) ** 2)
    # drifts against the walls
    if -6.6 < x < 3.4 and -3.6 < y < -2.4: h += .16
    if 2.8 < x < 8.7 and -7.9 < y < -6.8: h += .20 * (1 - abs(y + 7.1))
    if 2.4 < x < 3.4 and -7.4 < y < -2.6: h += .16 * (x - 2.4)
    for px, py in PRINTS:
        q = math.hypot(x - px, y - py)
        if q < .5: h += -.13 * max(0, 1 - (q / .21) ** 4) + .035 * math.exp(-((q - .27) / .07) ** 2)
    h += .008 * max(0, y - 4) + .00035 * max(0, y - 30) ** 1.5
    return h

def build(lite=False, shape="wide"):
    M = materials(); M["metalL"] = mat("metalL", (.17, .18, .17), .5, .75, bump=.2)
    S = M["snow"]
    # ground
    nx, ny = (150, 150) if lite else (470, 520); vs, f = [], []
    xs = [(-1 if t < 0 else 1) * (abs(t) ** 1.9) * 95 - 1 for t in np.linspace(-1, 1, nx)]; ys = [-31 + (t ** 1.8) * 157 for t in np.linspace(0, 1, ny)]
    for y in ys:
        for x in xs: vs.append((x, y, ground_h(x, y)))
    for j in range(ny - 1):
        for i in range(nx - 1): k = j * nx + i; f.append((k, k + 1, k + nx + 1, k + nx))
    mesh(vs, f, S, True, "ground")
    # stones and the bare ground between them
    b = Build(); r = random.Random(3)
    pts = [V((*p, 0)) for p in PATH]; dense = []
    for a, c in zip(pts, pts[1:]):
        for t in range(8): dense.append(a.lerp(c, t / 8))
    L, Rr = [], []
    for i, p in enumerate(dense):
        d = (dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]).normalized(); s = V((-d.y, d.x, 0)); w = .74 + .16 * r.uniform(-1, 1)
        L.append(p + s * w); Rr.append(p - s * w)
    e = Build()
    for i in range(len(dense) - 1):
        z = lambda q: V((q.x, q.y, ground_h(q.x, q.y) * .0 + .16 * fbm(q.x * .11, q.y * .11, 3) - .125))
        e.quad(z(L[i]), z(Rr[i]), z(Rr[i + 1]), z(L[i + 1]))
    e.done(M["earth"], True)
    s_at = 0.0; n = 0; i = 0; acc = 0
    while i < len(dense) - 1:
        p = dense[i]; d = (dense[i + 1] - dense[i]).normalized(); side = V((-d.y, d.x, 0)); zz = .16 * fbm(p.x * .11, p.y * .11, 3)
        lx, ly = r.uniform(.50, .60), r.uniform(.29, .37)
        k = 22; ring = []
        for q in range(k):
            a = 2 * math.pi * q / k; rr = 1 + .09 * r.uniform(-1, 1); sq = (abs(math.cos(a)) ** 3 + abs(math.sin(a)) ** 3) ** (-1 / 3)
            ring.append(p + side * math.cos(a) * lx * rr * sq + d * math.sin(a) * ly * rr * sq)
        vs = [(*q.xy, zz - .14) for q in ring] + [(*q.xy, zz - .045 + .008 * r.uniform(-1, 1)) for q in ring]
        st = mesh(vs, [tuple(range(k, 2 * k))] + [(q, (q + 1) % k, (q + 1) % k + k, q + k) for q in range(k)], M["stone"]); bevel(st, .025, 3)
        i += 4; n += 1
    # porch steps: two worn stone slabs
    box((-1.75, -3.55, -.1), (1.05, -2.6, .16), M["stone"], .04); box((-1.55, -3.15, .1), (.85, -2.55, .36), M["stone"], .04)
    # candles and lanterns, like on the night of the photo
    for t, sg in ((3, 1), (3, -1), (8, 1), (9, -1), (14, -1), (15, 1), (21, 1), (22, -1), (28, -1), (30, 1), (37, 1), (39, -1), (46, -1), (48, 1), (55, 1), (57, -1), (64, -1), (66, 1), (73, 1), (75, -1)):
        p = dense[min(t, len(dense) - 2)]; d = (dense[min(t + 1, len(dense) - 1)] - p).normalized(); s = V((-d.y, d.x, 0)); q = p + s * sg * r.uniform(.95, 1.12); candle((q.x, q.y, ground_h(q.x, q.y) - .012), M, 1.25)
    for x, y, z in ((-1.5, -3.38, .16), (.82, -3.36, .16)): candle((x, y, z), M, 1.25)
    lantern((-1.28, -2.88, .36), M, .3, 1.15); lantern((.58, -2.86, .36), M, -.35, 1.15)

    # ----- main house -----
    X0, X1, Y1, ZB, ZE, ZR = -4.6, 3.3, 6.4, .5, 6.05, 8.15
    winU = [(-2.55, 4.05), (1.35, 4.05)]; winD = [(-2.55, 1.15), (1.35, 1.15)]; WW, WH = .98, 1.62
    holes = [(c - WW / 2 - .1, c + WW / 2 + .1, z - .08, z + WH + .1) for c, z in winU + winD]
    clapboards(X0, X1, ZB, ZE, 0, holes, M["wall"])
    box((X0 + .02, .02, ZB), (X0 + .5, .1, ZE), M["wall"], 0)
    clapboards(0, Y1, ZB, ZR, X0, [(1.5, 2.6, 4.0, 5.8), (1.5, 2.6, 1.1, 2.9), (4.0, 5.1, 4.0, 5.8)], M["wall"], flip=True, top=lambda z: (0, Y1) if z < ZE else ((z - ZE) / (ZR - ZE) * Y1 / 2, Y1 - (z - ZE) / (ZR - ZE) * Y1 / 2))
    for yy in (2.05,):
        for zz in (4.05, 1.15): window(yy, zz, WW, WH, X0, M, 12, scene="curtain", flip=True, out=-1, power=.7, sill=False)
    box((X0 + .05, .25, .1), (X1, Y1, ZB), M["stone"], .02); box((X0 + .25, 1.3, ZB), (X1 - .1, Y1 - .05, ZE), mat("void", (.02, .02, .025), 1), 0)
    for x in (X0, X1): box((x - .1, -.07, ZB), (x + .1, .1, ZE), M["trim"], .012)
    box((X0 - .28, -.42, ZE - .02), (X1 + .28, .05, ZE + .16), M["trim"], .03); box((X0 - .16, -.24, ZE - .24), (X1 + .16, .03, ZE - .02), M["trim"], .02); box((X0 - .06, -.1, ZE - .55), (X1 + .06, .03, ZE - .24), M["trim"], .015)
    for i, (c, z) in enumerate(winU): window(c, z, WW, WH, 0, M, 7 + i, scene="curtain")
    for i, (c, z) in enumerate(winD): window(c, z, WW, WH, 0, M, 5 + i, scene="curtain", power=1.15)
    # roof
    ov = .42
    prism([(-ov, ZE + .1), (Y1 / 2, ZR), (Y1 + ov, ZE + .1), (Y1 / 2, ZR - .16)], X1 - X0 + .7, M["metal"], .01).matrix_world = Matrix.Translation((X1 + .35, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
    snow_on((X0 - .3, -ov + .02, ZE + .17), (X1 + .3, -ov + .02, ZE + .17), (X1 + .3, Y1 / 2, ZR + .02), (X0 - .3, Y1 / 2, ZR + .02), .40, S, .14, lump=.5, seed=1)
    snow_on((X0 - .3, Y1 + ov, ZE + .17), (X1 + .3, Y1 + ov, ZE + .17), (X1 + .3, Y1 / 2, ZR + .02), (X0 - .3, Y1 / 2, ZR + .02), .30, S, .05, seed=2, res=.2)
    for x in np.arange(X0, X1 + .2, .62): box((x - .02, -ov - .02, ZE + .08), (x + .02, -ov + .16, ZE + .2), M["metal"], .005)
    for x in (X0 + 1.1, X1 - 1.0):
        box((x - .38, Y1 / 2 - .38, ZR - .5), (x + .38, Y1 / 2 + .38, ZR + 1.05), M["brick"], .015); box((x - .45, Y1 / 2 - .45, ZR + 1.05), (x + .45, Y1 / 2 + .45, ZR + 1.2), M["brick"], .015)
        cap((x, Y1 / 2, ZR + 1.2), .47, .47, .22, S, int(x * 3))
    # ----- porch -----
    PX0, PY, PZ = -6.7, -2.7, .5
    box((PX0, PY, PZ - .1), (X1, .02, PZ), M["porchfloor"], .01); box((PX0, .0, PZ - .1), (X0, 5.6, PZ), M["porchfloor"], .01)
    box((PX0 + .04, PY + .06, PZ - .42), (X1, PY + .14, PZ - .1), M["trim"], .01)
    for x in np.arange(PX0, X1, .16): box((x, PY - .03, PZ - .005), (x + .15, PY + .3, PZ + .012), M["porchfloor"], .006)
    box((X0 - .02, -.0, ZB), (X0, 0, ZB + .01), M["trim"], 0)
    for x in (PX0 + .22, -4.75, -2.85, -.95, .95, 2.75): column(x, PY + .22, PZ, 3.08, M)
    for y in (0, 2.4, 4.8): column(PX0 + .22, y, PZ, 3.08, M)
    box((PX0 + .05, PY + .08, 3.08), (X1, PY + .36, 3.36), M["trim"], .02); box((PX0 + .05, PY + .1, 3.08), (PX0 + .36, 5.5, 3.36), M["trim"], .02)
    box((PX0 - .05, PY - .1, 3.36), (X1, .0, 3.42), M["trim"], .01)
    b = Build(); b.quad((PX0 - .15, PY - .2, 3.44), (X1, PY - .2, 3.44), (X1, 0, 3.98), (PX0 + 1.8, 0, 3.98)); b.quad((PX0 - .15, PY - .2, 3.44), (PX0 + 1.8, 0, 3.98), (PX0 + 2.1, 5.6, 3.98), (PX0 - .15, 5.6, 3.44)); b.done(M["green"])
    box((PX0 - .18, PY - .24, 3.4), (X1, PY - .14, 3.5), M["green"], .012); box((PX0 - .2, PY - .2, 3.4), (PX0 - .1, 5.6, 3.5), M["green"], .012)
    snow_on((PX0 - .12, PY - .18, 3.49), (X1 - .05, PY - .18, 3.49), (X1 - .05, -.05, 4.0), (PX0 + 1.75, -.05, 4.0), .30, S, .08, lump=.5, seed=4)
    snow_on((PX0 - .12, 5.6, 3.49), (PX0 - .12, PY - .1, 3.49), (PX0 + 1.8, -.02, 4.0), (PX0 + 1.95, 5.6, 4.0), .24, S, .05, seed=5, res=.14)
    cols = [PX0 + .22, -4.75, -2.85, -.95, .95, 2.75]
    for i, (a, c) in enumerate(zip(cols, cols[1:])): garland((a, PY + .02, 3.12), (c, PY + .02, 3.12), .3, M, seed=i)
    for x in (-3.8, .0):   # schoolhouse lamps
        tube([(x, -1.35, 3.36), (x, -1.35, 3.12)], .018, M["black"], 1); lathe([(0, 0), (.09, .0), (.2, .09), (.22, .15), (.12, .22), (.07, .25), (.07, .28), (0, .28)], M["lamp"], (x, -1.35, 2.86), 28, group="env"); point((x, -1.35, 2.72), (1, .7, .4), 42, .15, "env")
    # baggage cart with presents
    cx, cy = -.95, -.75
    for i in range(4): box((cx - .85, cy - .36, .86 + i * .13), (cx + .85, cy - .32, .97 + i * .13), M["wood"], .008); box((cx - .85, cy + .3, .86 + i * .13), (cx + .85, cy + .34, .97 + i * .13), M["wood"], .008)
    box((cx - .9, cy - .36, .78), (cx + .9, cy + .34, .85), M["wood"], .01)
    for x in (cx - .5, cx + .5):
        for y in (cy - .4, cy + .36):
            o = lathe([(.0, -.03), (.15, -.03), (.16, -.04), (.19, -.04), (.19, .04), (.16, .04), (.15, .03), (0, .03)], M["iron"], (x, y, .69), 24); o.rotation_euler = (math.pi / 2, 0, 0)
    gift((cx - .45, cy, 1.02), (.5, .42, .42), M["ribbon"], M["gold"], .15); gift((cx + .1, cy + .05, 1.02), (.42, .4, .56), M["gift1"], M["gold"], -.2); gift((cx + .56, cy, 1.02), (.4, .4, .34), M["gift2"], M["ribbon"], .3); gift((cx - .38, cy, 1.45), (.32, .3, .22), M["gift2"], M["ribbon"], -.3)
    urn((-2.35, -3.2, .02), 1.0, M, 1); urn((1.62, -3.2, .02), 1.0, M, 2)

    # ----- sunroom -----
    SX0, SX1, SY, SZ0, SZE, SZR = 3.3, 8.5, -7.0, .1, 3.35, 5.35; mid = (SX0 + SX1) / 2
    ws = [4.05, 5.28, 6.52, 7.75]; w, h, z = 1.08, 1.98, 1.0
    clapboards(SX0, SX1, SZ0, z - .12, SY, [], M["wall"]); clapboards(SX0, SX1, z + h + .16, SZR, SY, [], M["wall"], top=lambda q: (SX0, SX1) if q < SZE else (SX0 + (q - SZE) / (SZR - SZE) * (mid - SX0), SX1 - (q - SZE) / (SZR - SZE) * (SX1 - mid)))
    box((SX0, SY - .02, z - .16), (SX0 + .24, SY + .1, z + h + .2), M["trim"], .01); box((SX1 - .24, SY - .02, z - .16), (SX1, SY + .1, z + h + .2), M["trim"], .01)
    for i, c in enumerate(ws): window(c, z, w, h, SY, M, (3, 1, 2, 4)[i], 1, 1, power=.8, t=.072)
    side = [(-5.25, .92, 9), (-4.12, .78, 10), (-3.22, .78, 11)]
    clapboards(SY, 0, SZ0, SZE, SX0, [(c - q / 2 - .06, c + q / 2 + .06, 1.05, 2.95) for c, q, _ in side], M["wall"], flip=True)
    for c, q, k in side: window(c, 1.1, q, 1.75, SX0, M, k, 3, 4, flip=True, out=-1, power=1.0, t=.09)
    box((SX0 - .34, SY - .3, SZE - .2), (SX0 - .24, 0, SZE - .06), M["trim"], .02); tube([(SX0 - .30, -2.86, SZE - .16), (SX0 - .16, -2.86, SZE - .42), (SX0 - .10, -2.86, SZE - .7), (SX0 - .10, -2.86, .25)], .045, M["trim"], 3)
    box((mid - .36, -1.7, SZR - .6), (mid + .36, -1.0, SZR + 1.35), M["brick"], .015); box((mid - .43, -1.77, SZR + 1.35), (mid + .43, -.93, SZR + 1.5), M["brick"], .015); cap((mid, -1.35, SZR + 1.5), .40, .40, .13, S, 77)
    for x in (SX0, SX1): box((x - .09, SY - .06, SZ0), (x + .09, SY + .12, SZE), M["trim"], .012)
    box((SX0 + 1.15, SY + 1.1, SZ0), (SX1 - .06, 6, SZE), mat("void", (.02, .02, .025), 1), 0); prism([(SX0 + .05, SZE - .05), (mid, SZR - .06), (SX1 - .05, SZE - .05)], 9, mat("void", (.02, .02, .025), 1), 0, at=(0, SY + .1, 0))
    lv = Build()
    for i in range(6): lv.box((mid - .26, SY - .07, SZE + .72 + i * .1), (mid + .26, SY - .02, SZE + .78 + i * .1))
    lv.done(M["trim"]); box((mid - .34, SY - .05, SZE + .64), (mid + .34, SY + .02, SZE + 1.36), M["dark"], .01); box((mid - .25, SY - .062, SZE + .71), (mid + .25, SY - .052, SZE + 1.30), emitter("vent", (1, .58, .22), 5), 0, group="w12"); point((mid, SY - .5, SZE + 1.0), AMBER, 7, .2, "w12")
    for sg in (-1, 1):   # rake boards, returns and roof
        ex = mid + sg * (mid - SX0 + .38); ez = SZE - .12
        prism([(mid, SZR + .1), (ex, ez + .06), (ex, ez - .2), (mid, SZR - .17)][::sg], .14, M["trim"], .01, at=(0, SY - .36, 0))
        b = Build(); b.quad((mid, SY - .4, SZR + .12), (ex, SY - .4, ez + .08), (ex, 6, ez + .08), (mid, 6, SZR + .12)); b.done(M["metal"])
        box((min(ex, ex - sg * .75), SY - .34, ez - .22), (max(ex, ex - sg * .75), SY + .02, ez - .04), M["trim"], .02)
        snow_on((ex, SY - .36, ez + .12) if sg < 0 else (ex, 6, ez + .12), (ex, 6, ez + .12) if sg < 0 else (ex, SY - .36, ez + .12), (mid, 6, SZR + .15) if sg < 0 else (mid, SY - .36, SZR + .15), (mid, SY - .36, SZR + .15) if sg < 0 else (mid, 6, SZR + .15), .30, S, .06, seed=8 + sg)
    ridge = [(mid, y, SZR + .26 + .02 * math.sin(y * 3)) for y in np.linspace(SY - .38, 6, 14)]; tube(ridge, [.05] + [.24] * 12 + [.1], S, 5)
    wreath((mid, SY - .16, SZE + .3), .3, M)
    for c in (4.665, 5.9, 7.135): box((c - .03, SY - .10, z - .12), (c + .03, SY + .04, z + h + .1), M["trim"], .008)
    # things in the sunroom: fig tree, shelves, hanging bulbs
    lf = Build(); q = random.Random(6)
    for i in range(22):
        a, zz = i * 2.4, 1.5 + i * .055; d = V((math.cos(a), math.sin(a) * .5, .35)); sd = V((-math.sin(a), math.cos(a) * .5, 0)) * .085; c0 = V((4.0, SY + .55, zz)); l = q.uniform(.24, .34)
        lf.quad(c0, c0 + d * l * .5 + sd, c0 + d * l + V((0, 0, -.06)), c0 + d * l * .5 - sd)
    lf.done(mat("fig", (.05, .20, .06), .4, sheen=.2)); tube([(4.0, SY + .55, 1.1), (4.0, SY + .56, 2.7)], .02, M["bark"], 1); lathe([(0, 0), (.13, 0), (.18, .3), (.16, .3), (0, .26)], M["gift2"], (4.0, SY + .55, 1.0), 20)
    pots = [mat("pot1", (.5, .16, .08), .7), M["gift1"], M["gift2"], mat("pot4", (.12, .2, .32), .5), mat("pot5", (.6, .4, .12), .6)]
    for k, zz in enumerate((1.45, 1.95, 2.45)):
        box((7.25, SY + .68, zz), (8.25, SY + .92, zz + .035), M["brownwood"], .005); x = 7.3
        while x < 8.15:
            wd = q.uniform(.05, .13); hh = q.uniform(.14, .34); m = q.choice(pots); (box((x, SY + .72, zz + .035), (x + wd * .8, SY + .88, zz + .035 + hh), m, .006) if q.random() < .6 else lathe([(0, 0), (.05, 0), (.07, hh * .5), (.045, hh * .8), (.055, hh * .85), (0, hh * .8)], m, (x + wd / 2, SY + .8, zz + .035), 16)); x += wd + .015
    for c, g in ((4.05, "w3"), (5.28, "w1"), (6.52, "w2"), (7.75, "w4")):
        tube([(c + .22, SY + .42, 3.1), (c + .22, SY + .42, 2.74)], .008, M["black"], 1); ball((c + .22, SY + .42, 2.68), .055, emitter("bulb3", (1, .66, .3), 14), 2, g)
    # tree in the sunroom, seen through the glass
    t = conifer(1.85, .52, M["fir"], M["fir"], M["bark"], 5, 12, 0); t.location = (5.28, SY + .58, 1.0); t.lightgroup = ""
    for i in range(46):
        a, q = i * 2.4, (i / 46) ** .8; ball((5.28 + math.cos(a) * .47 * (1 - q), SY + .58 + math.sin(a) * .42 * (1 - q), 1.15 + 1.6 * q), .021, emitter("bulb2", (1, .72, .34), 18), 1, "w1")
    urn((3.75, SY - .85, .0), 1.35, M, 3); urn((8.35, SY - .8, .0), 1.35, M, 4)

    ice = mat("ice", (.75, .85, 1), .08, coat=1, sss=.3); q = random.Random(8); b = Build()
    def icicles(p, c, n, mx):
        p, c = V(p), V(c)
        for _ in range(n):
            a = p.lerp(c, q.random()); l = mx * q.random() ** 1.8 + .05; rr1 = .012 + l * .055
            for k in range(6): a0, a1 = k * 1.0472, (k + 1) * 1.0472; b.tri(a + V((math.cos(a0) * rr1, math.sin(a0) * rr1, 0)), a + V((math.cos(a1) * rr1, math.sin(a1) * rr1, 0)), a + V((0, 0, -l)))
    icicles((X0 - .3, -ov - .03, ZE + .1), (X1 + .3, -ov - .03, ZE + .1), 60, .42); icicles((PX0 - .1, PY - .25, 3.42), (X1, PY - .25, 3.42), 44, .26)
    icicles((SX0 - .4, SY - .38, SZE - .1), (mid, SY - .38, SZR + .05), 26, .34); icicles((SX1 + .4, SY - .38, SZE - .1), (mid, SY - .38, SZR + .05), 26, .34); b.done(ice, True)
    # ----- the white elephant -----
    W = M["white"]; P = [ball((0, 0, .62), (.52, .38, .40), W, 4), ball((.5, 0, .86), (.27, .26, .28), W, 4)]
    for sx in (-.28, .27):
        for sy in (-.18, .18): P.append(lathe([(0, 0), (.12, 0), (.13, .03), (.115, .2), (.13, .5), (0, .55)], W, (sx, sy, 0), 20))
    for sy in (-1, 1): e = ball((.40, sy * .27, .88), (.17, .035, .22), W, 3); e.rotation_euler = (.12 * sy, 0, sy * -.45); P.append(e); P.append(ball((.70, sy * .13, .95), .024, M["black"], 2))
    P.append(tube([(.66, 0, .84), (.86, 0, .72), (1.02, 0, .82), (1.06, 0, 1.06), (.98, 0, 1.22)], [.115, .09, .072, .06, .055], W, 5)); P.append(tube([(-.5, 0, .72), (-.6, 0, .6), (-.6, 0, .42)], [.03, .022, .03], W, 3))
    P.append(gift((.99, 0, 1.25), (.2, .2, .18), M["ribbon"], M["gold"], .3)); pass
    group_empty(P, (*ELE, ground_h(*ELE) - .04), math.pi + .85, .92)

    # ----- yard: fire bowl and the little lit tree -----
    fx, fy = -3.6, -7.6; gz = ground_h(fx, fy)
    lathe([(0, .30), (.2, .31), (.42, .42), (.55, .58), (.57, .60), (.53, .60), (.4, .46), (.18, .36), (0, .35)], M["iron"], (fx, fy, gz), 36)
    for a in (0, 2.09, 4.18): tube([(fx + .3 * math.cos(a), fy + .3 * math.sin(a), gz + .4), (fx + .44 * math.cos(a), fy + .44 * math.sin(a), gz - .05)], .025, M["black"], 2)
    q = random.Random(2)
    for i in range(6): a = i * 1.05; tube([(fx + .34 * math.cos(a), fy + .34 * math.sin(a), gz + .5), (fx - .1 * math.cos(a), fy - .1 * math.sin(a), gz + .8)], .045, M["bark"], 2)
    for i in range(14): ball((fx + q.uniform(-.3, .3), fy + q.uniform(-.3, .3), gz + .5), q.uniform(.03, .07), emitter("ember", (1, .16, .02), 7), 1, "fl")
    for i in range(9):
        a = q.uniform(0, 6.28); rr0 = q.uniform(0, .2); hh = q.uniform(.35, .75) * (1 - rr0 * 1.6); o = lathe([(0, 0), (.09, .06), (.10, hh * .3), (.05, hh * .7), (0, hh)], emitter("fire", (1, .30, .045), 9) if i % 3 else emitter("fire2", (1, .55, .14), 15), (fx + math.cos(a) * rr0, fy + math.sin(a) * rr0, gz + .5), 12, group="fl"); o.rotation_euler = (q.uniform(-.25, .25), q.uniform(-.25, .25), 0)
    point((fx, fy, gz + 1.15), (1, .40, .10), 150, .22, "fl")
    tips = []; tx, ty = -5.9, -5.6
    tr = bare_tree(3.0, M["bark"], S, 351, 5, .55, .06, tips=tips); g = group_empty(tr, (tx, ty, ground_h(tx, ty) - .05))
    for i, p in enumerate(random.Random(4).sample(tips, min(70, len(tips)))): ball((tx + p.x, ty + p.y, ground_h(tx, ty) - .05 + p.z), .03, M["bulb"], 1, "env")
    point((tx, ty, 2.3), (1, .62, .28), 26, .8, "env")

    # ----- trees -----
    cons = [conifer(6, 1.75, M["fir"], S, M["bark"], s, 17, .6) for s in (1, 2, 3)]
    for c in cons: c.location = (0, -400, 0)
    rr = random.Random(11)
    for x, y, h in ((-12.4, 6.4, 1.15), (-14.6, 4.2, 1.35), (-17.2, 2.4, 1.5), (-20.4, 1.2, 1.35), (-11.2, 14.5, 1.2), (-23.5, 4.5, 1.6), (-21.5, 8.5, 1.3), (-26.5, -.5, 1.5), (16.0, 27.5, 1.5), (13.6, 30.5, 1.3), (30.5, 24, 1.5), (33.5, 20, 1.6), (36.5, 27, 1.7), (28.5, 6.0, 1.35), (31.5, 3.0, 1.5)):
        copy(cons[rr.randrange(3)], (x, y, ground_h(x, y) - .1), rr.uniform(0, 6), h * rr.uniform(.92, 1.08))
    for (x, y, h, sd, ln) in ((-13.0, -6.2, 18, 3, (-.05, 0)), (-14.6, -4.6, 16, 12, (.05, .05)), (-9.5, 15, 14, 21, (0, 0)), (28.0, 14, 15, 33, (.03, 0)), (6.0, 24, 14, 41, (0, 0))):
        t = bare_tree(h, M["bark"], S, sd, 5 if lite else 7, .42, h * .021, ln); [setattr(o, "location", (x, y, ground_h(x, y) - .2)) for o in t]
    if shape == "tall":   # a big maple reaching over the path
        for (x, y, h, sd, ln) in ((-6.4, -11.5, 15, 7, (.10, .04)), (9.4, -8.5, 13, 27, (-.02, 0))): [setattr(o, "location", (x, y, -.3)) for o in bare_tree(h, M["bark"], S, sd, 5 if lite else 7, .45, h * .02, ln)]
    # grasses poking through the snow
    b = Build()
    for i in range(70):
        x, y = rr.uniform(-11, 11), rr.uniform(-21, -5)
        if path_dist(x, y) < 1.6 or (2.2 < x < 9.5 and y > -9.0): continue
        z = ground_h(x, y)
        for k in range(rr.randint(3, 9)):
            a = rr.uniform(0, 6.28); l = rr.uniform(.12, .42); d = V((math.cos(a) * .3, math.sin(a) * .3, 1)); c = V((x + rr.uniform(-.1, .1), y + rr.uniform(-.1, .1), z - .03)); sd = V((-math.sin(a), math.cos(a), 0)) * .006; b.tri(c - sd, c + sd, c + d * l)
    b.done(mat("grass", (.30, .20, .09), .8))
    # looking north there are no barns or hills, just the big trees behind the house and the woods past the field
    big = [bare_tree(h, M["bark"], S, sd, 5 if lite else 7, .43, h * .020) for h, sd in ((16, 61), (14, 62), (17, 63))]
    for t in big: [setattr(o, "location", (0, -400, 0)) for o in t]
    for i, (x, y, k) in enumerate(((-7.5, 13, .95), (-2.5, 17, 1.05), (3.5, 15, .9), (8.5, 12.5, .95), (13.5, 17, 1.0), (19, 13, .9), (25, 20, 1.05), (-13, 19, 1.05), (-19, 15, .95), (31, 15, .95), (-1, 27, 1.1), (11, 29, 1.15), (22, 32, 1.2), (-10, 31, 1.15), (37, 28, 1.2), (-27, 24, 1.1), (-24, 34, 1.2), (5, 38, 1.2), (30, 42, 1.25), (16, 45, 1.2))):
        for o in big[i % 3]: copy(o, (x, y, ground_h(x, y) - .2), i * 1.9, k)
    low = conifer(9, 2.4, M["fardark"], S, M["bark"], 9, 10, .4); low.location = (0, -400, 0)
    for i in range(230):
        x = rr.uniform(-105, 105); y = rr.uniform(62, 92) + abs(x) * .05; copy(low, (x, y, ground_h(min(80, max(-80, x)), min(y, 120)) - .4), rr.uniform(0, 6), rr.uniform(.55, 1.2))
    bt = bare_tree(9, mat("fartwig", (.10, .075, .11), 1), S, 5, 6, .4, .12, snowy=False)[0]; bt.location = (0, -400, 0)
    for i in range(240): x = rr.uniform(-105, 105); copy(bt, (x, rr.uniform(46, 80), .6), rr.uniform(0, 6), rr.uniform(.8, 1.5))

    # ----- sumac in the foreground -----
    for x, y, s, sd, ln in ((-5.6, -14.6, 2.5, 3, (.12, 0)), (6.2, -12.3, 2.3, 14, (-.06, .05)), (7.6, -11.4, 2.7, 19, (.02, 0)), (-8.4, -12.6, 2.9, 8, (.1, 0)), (11.5, -10.0, 2.8, 23, (0, 0))):
        tips = []; t = bare_tree(s, M["bark"], S, sd, 4, .85, .05, ln, tips=tips, up=.42, ratio=(.62, .8), trunk=.32); g = group_empty(t, (x, y, ground_h(x, y) - .1)); q = random.Random(sd)
        for p in tips:
            if q.random() < .5 or p.z < s * .45: continue
            k = q.uniform(.8, 1.15); a = V((x, y, ground_h(x, y) - .1)) + p; c = ball((a.x, a.y, a.z + .11 * k), (.05 * k, .05 * k, .145 * k), M["berry"], 3, noise_amt=.55, seed=q.random() * 9); c.rotation_euler = (q.uniform(-.25, .25), q.uniform(-.25, .25), 0); cap((a.x, a.y, a.z + .205 * k), .05 * k, .05 * k, .055 * k, S, sd)

    # ----- light -----
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.lightgroup = "env"
    if w.node_tree is None: w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links; bg = next(x for x in n if x.type == "BACKGROUND")
    tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sp.inputs[0]); cr = n.new("ShaderNodeValToRGB"); l.new(sp.outputs[2], cr.inputs[0]); e = cr.color_ramp.elements
    stops = [(0.0, (.95, .42, .34)), (.055, (.86, .33, .40)), (.12, (.50, .25, .47)), (.22, (.20, .16, .42)), (.38, (.065, .075, .25)), (.7, (.022, .030, .115)), (1, (.014, .02, .08))]
    e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1); e[1].position, e[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]: q = e.new(p); q.color = (*c, 1)
    # soft pink evening clouds
    mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, 9.5); l.new(tc.outputs["Generated"], mp.inputs[0]); t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 2.1; t.inputs["Detail"].default_value = 7; t.inputs["Roughness"].default_value = .52; l.new(mp.outputs[0], t.inputs["Vector"])
    c1 = n.new("ShaderNodeValToRGB"); c1.color_ramp.elements[0].position = .50; c1.color_ramp.elements[1].position = .68; l.new(t.outputs[0], c1.inputs[0])
    c2 = n.new("ShaderNodeValToRGB"); q = c2.color_ramp.elements; q[0].position, q[0].color = .03, (0, 0, 0, 1); q[1].position, q[1].color = .40, (0, 0, 0, 1); z = q.new(.12); z.color = (.85, .85, .85, 1); z = q.new(.24); z.color = (.5, .5, .5, 1); l.new(sp.outputs[2], c2.inputs[0])
    mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; l.new(c1.outputs[0], mu.inputs[0]); l.new(c2.outputs[0], mu.inputs[1])
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(mu.outputs[0], mx.inputs[0]); l.new(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (1.0, .42, .44, 1); l.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .62
    sun((.55, -.62, -.42), (1, .56, .50), .55, .35, "env"); sun((-.5, .45, -.75), (.42, .55, 1), .34, .6, "env")
    return M

ANCHORS = {"chimney1": (-3.5, 3.2, 9.5), "chimney2": (5.9, -1.35, 7.05), "door": (-.35, 0, 2.0), "sunroom": (5.9, -7.0, 2.0), "firebowl": (-3.6, -7.6, .85), "elephant": (1.90, -10.6, .62)}
