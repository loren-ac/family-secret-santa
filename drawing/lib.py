import math, random
R = random.Random(12)
TIPS = []

def f(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s

def pts2d(pts, j=1.0, step=26, close=True):
    out = []
    n = len(pts)
    for i in range(n if close else n - 1):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        k = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for a in range(k):
            t = a / k
            q = j * (.35 if a == 0 else 1)
            out.append((x0 + (x1 - x0) * t + R.uniform(-q, q), y0 + (y1 - y0) * t + R.uniform(-q, q)))
    if not close:
        out.append(pts[-1])
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in out) + ("Z" if close else "")

def poly(pts, fill, j=1.0, step=26, extra=""):
    return f'<path d="{pts2d(pts, j, step)}" fill="{fill}"{" " + extra if extra else ""}/>'

def rect(x, y, w, h, fill, j=.8, extra=""):
    return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill, j, 30, extra)

def line(pts, stroke, w=2, j=.6, extra=""):
    return f'<path d="{pts2d(pts, j, 30, False)}" fill="none" stroke="{stroke}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"{" " + extra if extra else ""}/>'

def ell(x, y, a, b, fill, extra=""):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(a)}" ry="{f(b)}" fill="{fill}"{" " + extra if extra else ""}/>'

def ridge(xs, fn, bottom, fill, noise=2, step=8, spike=0, extra=""):
    """A land shape: top edge from fn(x), optionally spiky with treetops."""
    x0, x1 = xs
    p = [(x0, bottom)]
    x = x0
    while x <= x1:
        y = fn(x) + R.uniform(-noise, noise)
        if spike:
            p += [(x, y), (x + step * .5, y - R.uniform(spike * .3, spike)), (x + step, y + R.uniform(0, noise))]
        else:
            p.append((x, y))
        x += step
    p.append((x1, bottom))
    return f'<path d="M{"L".join(f"{f(a)} {f(b)}" for a, b in p)}Z" fill="{fill}"{" " + extra if extra else ""}/>'

def strokes(n, box, length, width, color, op, tilt=0):
    """Dry-brush marks."""
    x0, y0, x1, y1 = box
    d = []
    for _ in range(n):
        x, y, l = R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(length * .4, length)
        d.append(f"M{f(x)} {f(y)}q{f(l/2)} {f(R.uniform(-3,3)+tilt*l/2)} {f(l)} {f(R.uniform(-2,2)+tilt*l)}")
    return f'<path d="{"".join(d)}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" opacity="{op}"/>'

def conifer(x, base, h, w, dark, light, snow, tiers=7):
    s = ""
    L, Rr = [], []
    for i in range(tiers):
        t0, t1 = i / tiers, (i + 1) / tiers
        y1 = base - h * (1 - t1)
        half = w / 2 * (t1 ** .85) * R.uniform(.9, 1.08)
        yn = y1 - h / tiers * .35
        L += [(x - half, y1 + R.uniform(-2, 3)), (x - half * .62, yn)]
        Rr += [(x + half, y1 + R.uniform(-2, 3)), (x + half * .62, yn)]
    p = [(x, base - h)] + Rr[:-1] + [(x + w * .1, base)] + [(x - w * .1, base)] + L[:-1][::-1]
    s += f'<path d="M{"L".join(f"{f(a)} {f(b)}" for a, b in p)}Z" fill="{dark}"/>'
    a, b = [], []
    for i in range(tiers):
        t = (i + .75) / tiers
        y = base - h * (1 - t)
        half = w / 2 * t ** .85
        for k in range(2 + i):
            u = R.uniform(-.85, .75) * half
            l = R.uniform(.12, .3) * half + 2
            (a if R.random() < .55 else b).append(f"M{f(x+u)} {f(y+R.uniform(-4,5))}q{f(l*.5)} {f(-l*.35)} {f(l)} {f(l*.25)}")
    s += f'<path d="{"".join(a)}" fill="none" stroke="{snow}" stroke-width="{f(max(1.4, w*.035))}" stroke-linecap="round"/>'
    s += f'<path d="{"".join(b)}" fill="none" stroke="{light}" stroke-width="{f(max(1.2, w*.03))}" stroke-linecap="round"/>'
    return s

def bare(x, base, h, color, lean=0.0, depth=6, w=None, snow=None, spread=.5, seed=None):
    """A bare winter tree: grouped by thickness so it stays small."""
    r = random.Random(seed if seed is not None else R.random())
    lv = {}
    def go(x, y, a, l, d):
        x2, y2 = x + math.sin(a) * l, y - math.cos(a) * l
        cx, cy = (x + x2) / 2 + r.uniform(-.1, .1) * l, (y + y2) / 2 + r.uniform(-.06, .06) * l
        lv.setdefault(d, []).append(f"M{f(x)} {f(y)}Q{f(cx)} {f(cy)} {f(x2)} {f(y2)}")
        if d <= 3: TIPS.append((x2, y2))
        if d == 0: return
        for k in range(2 if r.random() < .72 else 3):
            go(x2, y2, a + r.uniform(-spread, spread) + (spread * .5 if k else -spread * .5), l * r.uniform(.62, .82), d - 1)
    go(x, base, lean, h * .3, depth)
    w = w or h * .035
    s = ""
    for d in sorted(lv, reverse=True):
        t = max(.7, w * (.66 ** (depth - d)))
        s += f'<path d="{"".join(lv[d])}" fill="none" stroke="{color}" stroke-width="{f(t)}" stroke-linecap="round"/>'
        if snow and d >= depth - 2:
            s += f'<path d="{"".join(lv[d])}" fill="none" stroke="{snow}" stroke-width="{f(t*.3)}" stroke-linecap="round" transform="translate({f(-t*.28)} 0)"/>'
    return s

def snowcap(pts, th, fill, bumps=9):
    """Snow lying along a line, with a soft uneven lower edge."""
    d = "M" + "L".join(f"{f(x)} {f(y-th*.55)}" for x, y in pts)
    rev = pts[::-1]
    for (x0, y0), (x1, y1) in zip(rev, rev[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / bumps))
        for k in range(n):
            xa, ya = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            xb, yb = x0 + (x1 - x0) * (k + 1) / n, y0 + (y1 - y0) * (k + 1) / n
            if k == 0: d += f"L{f(xa)} {f(ya+th*.3)}"
            d += f"Q{f((xa+xb)/2)} {f((ya+yb)/2+th*R.uniform(.5,1.2))} {f(xb)} {f(yb+th*.3)}"
    return f'<path d="{d}Z" fill="{fill}"/>'

def sumac(x, y, scale, flip=1, seed=1, snow="#eef1fc", bark="#3a2740"):
    """Sumac: forking stems with upright red cones."""
    r = random.Random(seed)
    segs, cones = {}, []
    def go(x, y, a, l, d):
        x2, y2 = x + math.sin(a) * l * flip, y - math.cos(a) * l
        segs.setdefault(d, []).append(f"M{f(x)} {f(y)}Q{f((x+x2)/2+r.uniform(-.14,.14)*l)} {f((y+y2)/2)} {f(x2)} {f(y2)}")
        if d == 0:
            cones.append((x2, y2)); return
        n = 2 if r.random() < .8 else 3
        for k in range(n):
            go(x2, y2, a * .7 + (k - (n - 1) / 2) * r.uniform(.7, 1.05), l * r.uniform(.6, .82), d - 1)
    go(x, y, .35, 78 * scale, 4)
    s = ""
    for d in sorted(segs, reverse=True):
        t = (1.6 + d * 1.5) * scale
        s += f'<path d="{"".join(segs[d])}" fill="none" stroke="{bark}" stroke-width="{f(t)}" stroke-linecap="round"/>'
        s += f'<path d="{"".join(segs[d])}" fill="none" stroke="{snow}" stroke-width="{f(max(.8,t*.4))}" stroke-linecap="round" transform="translate({f(-t*.25)} {f(-t*.3)})"/>'
    a = b = c = ""
    for cx, cy in cones:
        if r.random() < .25: continue
        k = scale * r.uniform(.8, 1.15)
        a += f"M{f(cx)} {f(cy+3*k)}q{f(-8*k)} {f(-9*k)} {f(-2*k)} {f(-25*k)}q{f(3*k)} {f(-5*k)} {f(5*k)} 0q{f(6*k)} {f(16*k)} {f(-3*k)} {f(25*k)}Z"
        for q in range(5):
            b += f"M{f(cx+r.uniform(-4,3)*k)} {f(cy-(2+q*4.4)*k)}l{f(2.6*k)} {f(-1.6*k)}"
        c += f"M{f(cx-3.5*k)} {f(cy-21*k)}q{f(3.5*k)} {f(-6*k)} {f(7*k)} {f(1*k)}"
    s += f'<path d="{a}" fill="#a3243a"/><path d="{b}" stroke="#dd5560" stroke-width="{f(2*scale)}" fill="none" stroke-linecap="round"/><path d="{c}" stroke="{snow}" stroke-width="{f(4*scale)}" fill="none" stroke-linecap="round"/>'
    return s
