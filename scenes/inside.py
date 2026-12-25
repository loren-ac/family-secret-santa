"""The living room, in 3D, seen from the hallway end looking east. x = west, y = south, z = up, in metres.
East wall (x = XE): sofa under the two big windows, with the barns and the mountain outside. North wall (y = YN): tree, tall clock, TV by
its window. The brick chimney stands in the middle of the space with the stove facing north into the living room; the kitchen is behind it (+y)."""
from kit import *
import os
T = os.path.dirname(os.path.abspath(__file__)) + "/tex/"

def picture(name, file, rough=.85, glow=0, bump=0, rep=1, sheen=0):
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED"); p.inputs["Roughness"].default_value = rough
    i = n.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(T + file); u = n.new("ShaderNodeUVMap"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (rep, rep, 1); l.new(u.outputs[0], mp.inputs[0]); l.new(mp.outputs[0], i.inputs[0]); l.new(i.outputs[0], p.inputs["Base Color"])
    if glow: l.new(i.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow
    if sheen: p.inputs["Sheen Weight"].default_value = sheen
    if bump:
        w = n.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 300; b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .004; l.new(u.outputs[0], w.inputs["Vector"]); l.new(w.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], p.inputs["Normal"])
    return m

def grid(fn, nu, nv, m, uv=None, smooth=True, group=None):
    vs = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    o = mesh(vs, f, m, smooth, group=group); L = o.data.uv_layers.new(name="UVMap")
    for p in o.data.polygons:
        for li in p.loop_indices: k = o.data.loops[li].vertex_index; L.data[li].uv = ((k % (nu + 1)) / nu, (k // (nu + 1)) / nv)
    return o

def soft(a, b, m, r=.12, sub=2):
    """A stuffed, rounded box."""
    o = box(a, b, m, 0); bv = o.modifiers.new("b", "BEVEL"); bv.width = r; bv.segments = 5; bv.limit_method = "NONE"; s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = sub; o.data.polygons.foreach_set("use_smooth", [True] * 6); return o

def vprism(prof, z0, z1, m, bv=.015, at=(0, 0, 0)):
    n = len(prof); vs = [(x, y, z0) for x, y in prof] + [(x, y, z1) for x, y in prof]
    o = mesh(vs, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m); o.location = at
    return bevel(o, bv) if bv else o

def plate(outer, holes, y, depth, m, at=(0, 0, 0), bv=.006):
    """A flat piece in x-z with cut-outs."""
    c = bpy.data.curves.new("pl", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = depth / 2; c.bevel_depth = bv; c.bevel_resolution = 2
    for lp in [outer] + holes:
        s = c.splines.new("POLY"); s.points.add(len(lp) - 1); s.use_cyclic_u = True
        for i, (x, z) in enumerate(lp): s.points[i].co = (x, z, 0, 1)
    o = bpy.data.objects.new("plate", c); c.materials.append(m); link(o); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (at[0], at[1] + y, at[2]); return o

def arch(w, h, z0, n=14, cx=0):
    """Outline of an arched opening."""
    r = w / 2; k = .42
    return [(cx - r, z0), (cx + r, z0)] + [(cx + r * math.cos(a), z0 + h * (1 - k) + h * k * math.sin(a)) for a in [math.pi * i / n for i in range(n + 1)]]

def curls(fn, n, m, length=.09, r=.0032, seed=0, droop=.6):
    """Curly sheepskin: fn(rnd) gives a point and a normal."""
    q = random.Random(seed); c = bpy.data.curves.new("wool", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1; c.bevel_resolution = 0; c.resolution_u = 2
    for _ in range(n):
        p, nr = fn(q); l = length * q.uniform(.6, 1.25); t = nr.orthogonal().normalized(); t.rotate(Matrix.Rotation(q.uniform(0, 6.283), 3, nr)); b = nr.cross(t); s = c.splines.new("NURBS"); k = 8; s.points.add(k - 1); s.order_u = 3; s.use_endpoint_u = True; ph = q.uniform(0, 6.28); tw = q.uniform(1.6, 2.6)
        for i in range(k):
            u = i / (k - 1); a = ph + u * 6.283 * tw; rr = l * .16 * (.3 + u); v = p + nr * l * u * (1 - .45 * u) + t * l * u * .55 + (t * math.cos(a) + b * math.sin(a)) * rr + V((0, 0, -droop * l * u * u))
            s.points[i].co = (*v, 1); s.points[i].radius = r * (1 - .6 * u)
    o = bpy.data.objects.new("wool", c); c.materials.append(m); return link(o)

def fir_near(h, r, green, bark, seed=3):
    """A full Christmas tree with real needles."""
    q = random.Random(seed); b = Build(); stems = []; tips = []
    lathe([(0, 0), (.05, 0), (.012, h * .96), (0, h * .97)], bark, (0, 0, 0), 10)
    def needles(p, e, n, l):
        d = (e - p).normalized(); s = d.orthogonal().normalized(); t = d.cross(s)
        for i in range(n):
            u = (i + q.random()) / n; a = q.uniform(0, 6.283); o = s * math.cos(a) + t * math.sin(a); c = p.lerp(e, u); k = l * q.uniform(.75, 1.2) * (1 - .25 * u); tip = c + (o * .8 + d * .75).normalized() * k + V((0, 0, .1 * k)); w = d.cross(o) * .0021
            b.quad(c - w, c + w, tip + w * .5, tip - w * .5)
    W = 31
    for w in range(W):
        t = w / (W - 1); z = h * (.10 + .87 * t); L = r * (1 - t) ** .85 + .05; nb = int(9 + 10 * (1 - t))
        for k in range(nb):
            a = 6.283 * (k + q.uniform(-.35, .35)) / nb + w * 2.1; d = V((math.cos(a), math.sin(a), 0)); l = L * q.uniform(.78, 1.12); up = .32 * t - .06
            P = [V((0, 0, z)) + d * l * u + V((0, 0, l * (up * u - .26 * u * u + .14 * max(0, u - .6)))) for u in (0, .3, .55, .8, 1)]
            stems.append((P, .006 * (1 - t) + .002))
            for i in range(4): needles(P[i], P[i + 1], int(26 + 120 * l / 4), .036)
            sd = V((-d.y, d.x, 0))
            for i in range(1, 5):
                for sg in (-1, 1):
                    ll = l * (.42 - .075 * i) * q.uniform(.75, 1.2) + .02; e = P[i] + (d * .75 + sd * sg * .8 + V((0, 0, -.18))).normalized() * ll; stems.append(([P[i], P[i].lerp(e, .5) + V((0, 0, .01)), e], .002)); needles(P[i], e, int(10 + 170 * ll), .034); tips.append(e)
            tips.append(P[-1])
    o = b.done(green); c = bpy.data.curves.new("st", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1; c.bevel_resolution = 0; c.resolution_u = 2
    for P, rr in stems:
        s = c.splines.new("POLY"); s.points.add(len(P) - 1)
        for i, p in enumerate(P): s.points[i].co = (*p, 1); s.points[i].radius = rr
    g = bpy.data.objects.new("st", c); c.materials.append(bark); link(g); return tips

COOK = {
 "star": [((40 if i % 2 == 0 else 20) * math.sin(math.pi * i / 5), (40 if i % 2 == 0 else 20) * math.cos(math.pi * i / 5)) for i in range(10)],
 "tree": [(0, 42), (18, 16), (10, 16), (27, -10), (16, -10), (32, -34), (7, -34), (7, -43), (-7, -43), (-7, -34), (-32, -34), (-16, -10), (-27, -10), (-10, 16), (-18, 16)],
 "heart": [(2.35 * 16 * math.sin(t) ** 3, 2.35 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in [6.283 * i / 28 for i in range(28)]],
 "bell": [(-36, -24), (-26, -10), (-23, 12), (-18, 28), (-8, 38), (8, 38), (18, 28), (23, 12), (26, -10), (36, -24), (9, -27), (7, -36), (0, -39), (-7, -36), (-9, -27)],
 "barn": [(-31, -36), (-31, 6), (-24, 24), (0, 40), (24, 24), (31, 6), (31, -36)],
 "mitten": [(-14, -34), (-14, -12), (-30, 2), (-36, 12), (-28, 18), (-16, 8), (-14, 22), (-4, 36), (12, 37), (24, 26), (26, 6), (25, -34)],
 "elephant": [(-14, -32), (-14, -16), (6, -16), (6, -32), (18, -32), (18, -14), (24, -4), (38, 0), (44, 14), (43, 28), (38, 34), (34, 26), (33, 16), (26, 12), (26, 24), (12, 32), (0, 26), (-12, 22), (-30, 14), (-37, 0), (-37, -32)],
}
def cookie(kind, at, size, icing, M, rot=0, lay=False):
    k = size / 90; pr = [(x * k, z * k) for x, z in COOK[kind]]; cx = sum(p[0] for p in pr) / len(pr); cz = sum(p[1] for p in pr) / len(pr); inn = [(cx + (x - cx) * .86, cz + (z - cz) * .86) for x, z in pr]
    a = plate(pr, [], 0, .010, M["dough"], bv=.007); b = plate(inn, [], -.011, .003, icing, bv=.004); P = [a, b]; q = random.Random(kind)
    for i in range(7): t = q.uniform(0, 6.28); s = q.uniform(0, .5); P.append(ball(((cx + math.cos(t) * 26 * k * s * 1.4), -.018, cz + math.sin(t) * 26 * k * s * 1.4), .05 * size, M["pearl"] if i % 2 else M["gold"], 2))
    e = group_empty(P, at, (0, rot, 0) if not lay else (-math.pi / 2 + .0, 0, rot)); return e

def elephant(M, at, rot, s):
    W = M["white"]; P = [ball((0, 0, .62), (.52, .38, .40), W, 4), ball((.5, 0, .86), (.27, .26, .28), W, 4)]
    for sx in (-.28, .27):
        for sy in (-.18, .18): P.append(lathe([(0, 0), (.12, 0), (.13, .03), (.115, .2), (.13, .5), (0, .55)], W, (sx, sy, 0), 20))
    for sy in (-1, 1): e = ball((.40, sy * .27, .88), (.17, .035, .22), W, 3); e.rotation_euler = (.12 * sy, 0, sy * -.45); P.append(e); P.append(ball((.70, sy * .13, .95), .024, M["black"], 2))
    P.append(tube([(.66, 0, .84), (.86, 0, .72), (1.02, 0, .82), (1.06, 0, 1.06), (.98, 0, 1.22)], [.115, .09, .072, .06, .055], W, 5)); return group_empty(P, at, rot, s)

def panda(M, at, rot, s):
    w, k = M["plushw"], M["plushk"]; P = [ball((0, 0, .17), (.14, .12, .16), w, 3), ball((0, -.03, .38), (.125, .115, .11), w, 3)]
    for sg in (-1, 1): P += [ball((sg * .09, -.01, .475), .042, k, 3), ball((sg * .048, -.125, .395), (.030, .018, .036), k, 3), ball((sg * .046, -.142, .400), .009, M["pearl"], 2), ball((sg * .14, -.05, .22), (.045, .055, .10), k, 3), ball((sg * .09, -.14, .06), (.055, .09, .055), k, 3)]
    P.append(ball((0, -.145, .352), (.020, .012, .014), k, 2)); return group_empty(P, at, rot, s)

def gift(c, d, m, rib, rot=0):
    a, b, h = d; P = [box((-a / 2, -b / 2, 0), (a / 2, b / 2, h), m, .006), box((-a / 2 - .003, -.018, -.002), (a / 2 + .003, .018, h + .003), rib, .002), box((-.018, -b / 2 - .003, -.002), (.018, b / 2 + .003, h + .003), rib, .002)]
    for sg in (-1, 1):
        for t in (.35, -.5): P.append(tube([(0, 0, h), (sg * .07, .06 * t, h + .07), (sg * .10, .09 * t, h + .02), (0, 0, h + .004)], .010, rib, 2))
    return group_empty(P, c, rot)

def made(before):
    """Everything added since, that isn't already in a group."""
    return [o for o in set(bpy.data.objects) - before if o.parent is None]

def dial(M, r):
    """A clock face two minutes before midnight, facing -y."""
    P = [lathe([(0, .012), (r * .9, .012)], mat("dial", (.86, .82, .72), .45, coat=.4), (0, 0, 0), 48), lathe([(r * .88, 0), (r * .88, .03), (r * .95, .038), (r, .03), (r, 0)], mat("dialring", (.62, .58, .50), .6), (0, 0, 0), 48), lathe([(0, 0), (.012, 0), (.012, .034), (0, .034)], M["black"], (0, 0, 0), 16)]
    for o in P: o.rotation_euler = (math.pi / 2, 0, 0)
    for i in range(12): a = i * math.pi / 6; o = box((-.005, -.004, -.02), (.005, 0, .018 if i % 3 else .024), M["black"], 0); o.location = (r * .75 * math.sin(a), -.014, r * .75 * math.cos(a)); o.rotation_euler = (0, a, 0); P.append(o)
    for a, l, wd in ((-.35, .46, .012), (-.06, .70, .008)): o = box((-wd / 2, -.004, -.02), (wd / 2, 0, l * r), M["black"], 0); h = (l * r - .02) / 2; o.location = (h * math.sin(a), -.022, h * math.cos(a)); o.rotation_euler = (0, a, 0); P.append(o)
    return P

def barrel(M, at, rot, throw=False):
    """A round-backed green velvet armchair, facing -y."""
    before = set(bpy.data.objects); ve = M["velvet"]; R = .385; A = 1.78; top = lambda a: .55 + .29 * max(0, math.cos(a * .88)) ** 1.6
    soft((-.33, -.40, .25), (.33, .30, .47), ve, .10); soft((-.34, -.36, .20), (.34, .30, .32), ve, .08)
    sg = lambda x, p: math.copysign(abs(x) ** p, x)
    def shell(u, v):
        a = (u * 2 - 1) * A; k = 1 if abs(u * 2 - 1) < .93 else math.sqrt(max(0, 1 - ((abs(u * 2 - 1) - .93) / .07) ** 2)); c, s0 = math.cos(6.283 * v), math.sin(6.283 * v); z0, z1 = .20, top(a); z = (z0 + z1) / 2 + (z1 - z0) / 2 * sg(s0, .45) * (.86 + .14 * k); rr = R + .062 * k * sg(c, .8) + .13 * (z - .3)
        return V((rr * math.sin(a), rr * math.cos(a) * 1.02 - .04, z))
    grid(shell, 72, 32, ve)
    for x in (-.27, .27):
        for y in (-.30, .24): o = lathe([(0, 0), (.014, 0), (.028, .20), (.030, .24), (0, .24)], M["wood"], (x * 1.12, y * 1.12, 0), 14)
    if throw:
        def pl(u, v):
            a = -.30 + .72 * v; h = top(a); w = .010 * math.sin(v * 17 + u * 4); t = u * 1.5
            if t < .35: z = h - .26 * (1 - t / .35); rr = R - .080 + .13 * (z - .3) + w
            elif t < .62: b = (t - .35) / .27 * math.pi; z = h + .032 * math.sin(b); rr = R + .13 * (h - .3) - .080 * math.cos(b)
            else: z = h - .60 * (t - .62) / .88; rr = R + .080 + .13 * (z - .3) + w + .015
            return V((rr * math.sin(a), rr * math.cos(a) * 1.02 - .04, z))
        grid(pl, 80, 30, picture("tartan", "tartan.png", .95, rep=1.5, sheen=.5, bump=.4)); tf = Build(); q2 = random.Random(3)
        for i in range(56): p = pl(1, i / 55); tf.quad(p, p + V((.006, 0, 0)), p + V((.006 + q2.uniform(-.01, .01), .004, -.09)), p + V((q2.uniform(-.01, .01), .004, -.09)))
        tf.done(mat("fringe", (.03, .06, .08), .95))
    return group_empty(made(before), at, rot)

EYE = {"wide": (4.98, -2.2, 1.5), "tall": (7.48, -2.3, 1.5)}
XE, YS, YN = -3.6, 5.5, -5.1      # east wall, far kitchen wall, north wall
def build(lite=False, shape="wide"):
    M = {}
    M["wallp"] = mat("plaster", (.80, .745, .65), .9, bump=.12, bscale=8, vary=.05); M["beam"] = mat("beam", (.80, .755, .66), .75, bump=.9, bscale=7, stretch=(.35, 1.4, 1.4), vary=.16, vscale=3); M["board"] = mat("board", (.74, .69, .60), .8, bump=.2, vary=.1, stretch=(3, .3, 1))
    M["iron"] = mat("castiron", (.022, .023, .027), .42, .55, bump=.15, bscale=60, coat=.25); M["black"] = mat("black", (.02, .02, .022), .4); M["brass"] = mat("brass", (.80, .52, .20), .28, 1); M["pipe"] = mat("pipe", (.03, .031, .036), .5, .6)
    M["dough"] = mat("dough", (.62, .33, .12), .75, bump=.3, bscale=60, sss=.15); M["pearl"] = mat("pearl", (.95, .93, .88), .25, coat=.6); M["gold"] = mat("gold", (.85, .55, .16), .25, .8); M["white"] = mat("porcelain", (.93, .92, .89), .22, sss=.2, coat=.7)
    M["wood"] = mat("oldwood", (.28, .14, .065), .55, bump=.3, bscale=9, vary=.4, stretch=(3, 3, .4), coat=.2); M["plushw"] = mat("plushw", (.88, .85, .80), .95, sheen=.8, bump=.8, bscale=70); M["plushk"] = mat("plushk", (.02, .02, .024), .95, sheen=.5, bump=.8, bscale=70)
    M["velvet"] = mat("velvet", (.080, .092, .026), .8, sheen=.8, bump=.12, bscale=50, vary=.3); M["wool"] = mat("wool", (.86, .79, .67), .9, sheen=.4, sss=.15); M["red"] = mat("redgloss", (.52, .02, .025), .28, coat=.7); M["felt"] = mat("felt", (.60, .035, .035), .95, sheen=.6, bump=.6, bscale=80)
    M["ribbon"] = mat("ribbon", (.55, .012, .025), .35, sheen=.4); M["paper1"] = mat("paper1", (.84, .79, .69), .7); M["paper2"] = mat("paper2", (.05, .20, .13), .6); M["paper3"] = mat("paper3", (.50, .035, .04), .55); M["paper4"] = mat("paper4", (.12, .17, .30), .6); M["silver"] = mat("glassball", (.65, .72, .78), .08, .9)
    M["fir"] = mat("needle", (.028, .115, .050), .55, sheen=.15, color2=(.055, .17, .065), vscale=5); M["bark"] = mat("barki", (.10, .06, .035), .9); M["leaf"] = mat("figleaf", (.05, .20, .045), .35, coat=.3, sheen=.1); M["clay"] = mat("clay", (.44, .17, .09), .8)
    # floor, slate hearth, rug
    sets = [Build() for _ in range(4)]; q = random.Random(1); y = YN
    while y < 8.6:
        x = XE - q.uniform(0, 1.2)
        while x < 8: l = q.uniform(.9, 2.0); q.choice(sets).box((x, y, -.02), (x + l - .003, y + .068, 0)); x += l
        y += .070
    for i, s in enumerate(sets): c = [(.60, .355, .165), (.52, .295, .125), (.66, .41, .205), (.55, .325, .145)][i]; o = s.done(mat(f"maple{i}", c, .42, bump=.15, bscale=6, vary=.25, stretch=(.4, 6, 1), coat=.15)); bevel(o, .002, 1); o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    sl = [Build() for _ in range(5)]; g = .215
    for i in range(43):
        for j in range(23): sl[q.randrange(5)].box((-1.10 + i * g, -2.30 + j * g, -.01), (-1.10 + i * g + g - .011, -2.30 + j * g + g - .011, .012 + q.uniform(0, .003)))
    for i, s in enumerate(sl): o = bevel(s.done(mat(f"slate{i}", [(.052, .092, .185), (.090, .138, .215), (.042, .072, .155), (.120, .165, .205), (.070, .115, .185)][i], .36, bump=.25, bscale=5, vary=.22, coat=.25)), .004, 2); o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    box((-1.115, -2.315, -.01), (8, 2.64, .004), mat("grout", (.22, .21, .20), .95), 0)
    KX0, KX1, KY0, KY1 = -2.75, 1.05, -4.45, -2.36
    grid(lambda u, v: V((KX0 + (KX1 - KX0) * v, KY0 + (KY1 - KY0) * u + .02 * math.sin(v * 9), .016 + .006 * fbm(u * 5, v * 5))), 60, 90, picture("kilim", "redkilim.png", .95, bump=.6, sheen=.3))
    fr = Build()
    for i in range(96):
        for xx, s in ((KX0, -1), (KX1, 1)): y = KY0 + .01 + i * .0216; dy = q.uniform(-.012, .012); fr.quad((xx, y, .018), (xx, y + .007, .018), (xx + s * .085, y + .007 + dy, .006), (xx + s * .085, y + dy, .006))
    fr.done(M["wool"])
    # shell: east wall with the big windows, far kitchen wall with the doorway into the sunroom, closed off behind the camera
    tall = shape == "tall"
    CZ = 2.62; EZ = 2.72; RX, RZ = .4, 4.35
    def slab(x0, x1, y0, y1, z0, z1, m=None, bv=0): return box((x0, y0, z0), (x1, y1, z1), m or M["wallp"], bv)
    WIN = [(-4.65, -2.76, .95, 2.17), (-2.58, -.69, .95, 2.17), (.32, 1.02, .95, 2.17), (4.55, 6.0, .95, 2.30)]      # y0, y1, sill, head
    WN = (-3.24, -1.62, .95, 2.17)      # and the one behind the TV, in the north wall
    ys = sorted({YN, 8.6, *[k for w in WIN for k in w[:2]]})
    for a, b in zip(ys, ys[1:]):
        h = next((w for w in WIN if w[0] <= a and b <= w[1]), None)
        for z0, z1 in ([(0, h[2]), (h[3], CZ + .5)] if h else [(0, CZ + .5)]): slab(XE - .15, XE, a, b, z0, z1)
    slab(8, 8.15, YN, 8.6, 0, 5); slab(XE - .15, WN[0], YN - .15, YN, 0, 5); slab(WN[1], 8.15, YN - .15, YN, 0, 5); slab(WN[0], WN[1], YN - .15, YN, 0, WN[2]); slab(WN[0], WN[1], YN - .15, YN, WN[3], 5); slab(WN[1], 8, YN, YN + .03, 0, .19, M["beam"], .008); slab(XE - .15, 8.15, 8.6, 8.75, 0, 5); dusk = emitter("dusk", (.30, .21, .50), .55)
    for north, (y0, y1, z0, z1) in [(0, w) for w in WIN] + [(1, WN)]:       # wide casings, and plain panes you can see out of
        B = (lambda d0, a0, z0, d1, a1, z1, bv: box((a0, YN + d0, z0), (a1, YN + d1, z1), M["beam"], bv)) if north else (lambda d0, a0, z0, d1, a1, z1, bv: box((XE + d0, a0, z0), (XE + d1, a1, z1), M["beam"], bv))
        for a, b in (((y0 - .09, z0 - .1), (y0, z1 + .02)), ((y1, z0 - .1), (y1 + .09, z1 + .02)), ((y0 - .11, z1), (y1 + .11, z1 + .12)), ((y0 - .09, z0 - .16), (y1 + .09, z0 - .05))): B(-.05, a[0], a[1], .030, b[0], b[1], .006)
        B(-.05, y0 - .12, z0 - .05, .10, y1 + .12, z0, .01)
        for t in (0, .5, 1): y = y0 + (y1 - y0) * t; B(-.08, y - .030, z0, -.03, y + .030, z1, .004)
        for z in (z0, z1 - .05): B(-.08, y0, z, -.03, y1, z + .05, .004)
    slab(XE, XE + .03, YN, 5.5, 0, .19, M["beam"], .008)
    D0, D1, DZ = -.05, 2.05, 2.14     # doorway
    slab(XE, D0, YS, YS + .15, 0, 4.6); slab(D1, 8, YS, YS + .15, 0, 4.6); slab(D0, D1, YS, YS + .15, DZ, 4.6)
    for a, b in (((D0 - .13, 0), (D0, DZ)), ((D1, 0), (D1 + .13, DZ)), ((D0 - .17, DZ), (D1 + .17, DZ + .15))): box((a[0], YS - .035, a[1]), (b[0], YS + .17, b[1]), M["beam"], .008)
    slab(D1 + .13, 8, YS - .03, YS, 0, .19, M["beam"], .008); slab(XE, D0 - .13, YS - .03, YS, 0, .19, M["beam"], .008)
    for i in range(6):                # the sunroom's own windows, looking south
        x = -2.6 + i * 1.12; box((x, 8.52, .95), (x + .96, 8.56, 2.45), dusk, 0, group="env")
        for a, b in (((x - .09, .85), (x, 2.55)), ((x + .96, .85), (x + 1.05, 2.55)), ((x - .09, 2.45), (x + 1.05, 2.6)), ((x - .12, .84), (x + 1.08, .95)), ((x + .465, .95), (x + .495, 2.45)), ((x, 1.68), (x + .96, 1.72))): box((a[0], 8.46, a[1]), (b[0], 8.54, b[1]), M["beam"], .006)
    # living room ceiling: boards, joists and the hand-cut beam that meets the chimney
    BY = .42
    for i in range(36): x = XE + i * .335; box((x, YN, CZ + .16), (x + .329, BY + .1, CZ + .19), M["board"], .003)
    slab(XE, 8.1, YN, BY + .1, CZ + .20, CZ + .30, M["board"]); slab(XE, 8.1, BY + .02, BY + .12, CZ - .02, 4.9)
    for i in range(11): x = XE + .62 + i * 1.03; box((x - .065, YN, CZ - .03), (x + .065, BY - .1, CZ + .17), M["beam"], .012)
    def hewn(y0, z0, seed, k=1.0): return grid(lambda u, v: V((XE + 11.6 * u, y0 + (.14 * k + .010 * noise.noise(V((u * 52, v * 4, seed)))) * max(-1, min(1, 1.42 * math.cos(6.283 * v))), z0 + (.155 * k + .012 * noise.noise(V((u * 40, v * 4, seed + 7)))) * max(-1, min(1, 1.42 * math.sin(6.283 * v))))), 260, 24, M["beam"])
    hewn(BY, CZ - .10, 0); hewn(YS - .06, 2.52, 3, .62); mo = mat("mortise", (.30, .225, .15), 1)
    for x in (-2.5, -1.35, 1.6, 2.7, 3.3): box((x, BY - .16, CZ - .17), (x + q.uniform(.07, .15), BY - .13, CZ - .04), mo, .004)
    for x in (-.9, .15, .9, 1.7, 2.5, 3.2): box((x, YS - .165, 2.47), (x + q.uniform(.06, .10), YS - .13, 2.56), mo, .004)
    # vaulted kitchen ceiling with its tie beam
    for x0, x1 in ((XE - .1, RX), (RX, 8.1)):
        e = EZ if x0 < 0 else EZ - .9; b = Build(); P = [(x0, e if x0 < 0 else RZ), (x1, RZ if x0 < 0 else e)]
        b.quad((P[0][0], BY, P[0][1]), (P[1][0], BY, P[1][1]), (P[1][0], 8.7, P[1][1]), (P[0][0], 8.7, P[0][1])); b.quad((P[0][0], BY, P[0][1] + .2), (P[0][0], 8.7, P[0][1] + .2), (P[1][0], 8.7, P[1][1] + .2), (P[1][0], BY, P[1][1] + .2)); b.done(M["wallp"])
    slab(XE - .2, 8.2, YN - .2, 8.8, 5.0, 5.1); box((-2.3, 3.2, 3.02), (4.4, 3.32, 3.18), M["beam"], .01)
    # brick chimney
    X0, X1, Y0, Y1 = -.68, .68, 0.0, .66; cs = [(.34, .105, .06), (.27, .075, .045), (.40, .145, .08), (.20, .055, .04), (.44, .19, .11), (.60, .47, .37)]; bs = [Build() for _ in cs]; h, w = .068, .215; z = .01; row = 0
    while z < CZ + .15:
        for face in range(2):
            a, b = ((X0, X1), (Y0, Y1), (Y0, Y1))[face]; u = a - (w / 2 if row % 2 else 0)
            while u < b - .005:
                u0, u1 = max(a, u), min(b, u + w - .013); j = q.uniform(-.006, .008)
                if u1 - u0 > .02:
                    k = q.choices(range(6), (30, 24, 20, 14, 8, 5))[0]
                    bs[k].box(*(((u0, Y0 - .02 - j, z), (u1, Y0 + .08, z + h)) if face == 0 else ((X0 - .02 - j, u0, z), (X0 + .08, u1, z + h)) if face == 1 else ((X1 - .08, u0, z), (X1 + .02 + j, u1, z + h))))
                u += w
        z += h + .013; row += 1
    for i, s in enumerate(bs): bevel(s.done(mat(f"br{i}", cs[i], .88, bump=1, bscale=22, vary=.35, vscale=9)), .006, 2)
    box((X0, Y0, 0), (X1, Y1, CZ + .16), mat("mortar", (.36, .30, .235), .95, bump=1, bscale=30), 0)
    tc0 = mat("terracotta", (.33, .088, .052), .75, bump=.15, bscale=10, vary=.10); box((X1 - .03, -.035, 0), (X1 + .07, .13, CZ + .1), tc0, .006); box((X1 - .03, .12, 0), (X1 + .03, Y1 + .03, CZ + .1), tc0, .004)
    box((X1 + .02, .17, 1.395), (X1 + .21, .66, 1.425), M["wood"], .005); elephant(M, (X1 + .115, .42, 1.425), -.62, .235)
    # the wood stove
    before = set(bpy.data.objects)
    sx, sy = 0, 0; I = M["iron"]; pl = [(-.50, .30), (-.50, -.12), (-.36, -.27), (.36, -.27), (.50, -.12), (.50, .30)]; at = (sx, sy, 0)
    sc = lambda k, d=0: [(x * k, y * k + d) for x, y in pl]
    vprism([p for p in pl], .24, .30, I, .012, at); vprism(sc(1.10), .82, .865, I, .016, at); vprism(sc(1.04), .795, .82, I, .008, at); vprism(sc(1.10, -.03), .20, .24, I, .014, at)
    for (ax, ay), (bx, by) in zip(pl, pl[1:]):   # sides (front panel is separate)
        if (ax, ay) == (-.36, -.27): continue
        d = V((bx - ax, by - ay, 0)); n0 = V((d.y, -d.x, 0)).normalized(); c = V(((ax + bx) / 2, (ay + by) / 2, .55)); o = box((-d.length / 2, -.02, -.25), (d.length / 2, .02, .25), I, .006); o.location = V(at) + c - n0 * .02; o.rotation_euler = (0, 0, math.atan2(d.y, d.x))
        o = box((-d.length / 2 + .05, -.012, -.19), (d.length / 2 - .05, .012, .19), I, .01); o.location = V(at) + c - n0 * .002; o.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    F = -.27; plate([(-.36, .30), (.36, .30), (.36, .795), (-.36, .795)], [arch(.58, .41, .34)[::-1]], F, .03, I, at); plate(arch(.62, .44, .325), [arch(.53, .37, .362)[::-1]], F - .02, .02, I, at)
    box((sx - .012, sy + F - .045, .34), (sx + .012, sy + F - .02, .73), I, .004); ball((sx + .045, sy + F - .06, .54), (.012, .03, .012), M["brass"], 2); tube([(sx - .06, sy + F - .055, .56), (sx, sy + F - .075, .57), (sx + .06, sy + F - .055, .56)], .008, M["brass"], 2)
    for sg in (-1, 1): tube([(sx + sg * .05, sy + F - .03, .36), (sx + sg * .05, sy + F - .03, .62), (sx + sg * .15, sy + F - .03, .69), (sx + sg * .24, sy + F - .03, .60), (sx + sg * .24, sy + F - .03, .37)], .006, I, 2)
    for x, y in ((-.42, -.2), (.42, -.2), (-.42, .24), (.42, .24)): tube([(sx + x, sy + y, .22), (sx + x * 1.12, sy + y * 1.15, .15), (sx + x * 1.04, sy + y * 1.05, .06), (sx + x * 1.18, sy + y * 1.25, .015)], [.045, .036, .022, .034], I, 4)
    box((sx - .40, sy + .12, .3), (sx + .40, sy + .15, .8), mat("soot", (.05, .03, .022), 1), 0)
    for i, (x0, y0, z0, x1, y1, z1) in enumerate(((-.24, -.10, .355, .22, -.06, .36), (-.2, .02, .36, .24, .0, .355), (-.18, -.12, .43, .16, .06, .45), (.18, -.10, .44, -.12, .05, .50))): tube([(sx + x0, sy + y0, z0), (sx + (x0 + x1) / 2, sy + (y0 + y1) / 2, (z0 + z1) / 2), (sx + x1, sy + y1, z1)], .042, mat("charlog", (.05, .028, .018), .95, emit=(1, .14, .02), power=.35), 3, group="fire")
    for i in range(60): ball((sx + q.uniform(-.27, .27), sy + q.uniform(-.16, .08), .335 + q.uniform(0, .02)), q.uniform(.012, .03), emitter(f"em{i%3}", (1, (.10, .17, .26)[i % 3], .02), (3, 6, 10)[i % 3]), 1, "fire")
    for i in range(20):
        a, y = q.uniform(-.21, .21), q.uniform(-.12, .06); hh = q.uniform(.14, .31) * (1 - abs(a) * 1.6); o = lathe([(0, 0), (.028, .03), (.032, hh * .3), (.018, hh * .65), (0, hh)], emitter(f"fl{i%3}", ((1, .24, .03), (1, .40, .07), (1, .62, .20))[i % 3], (7, 12, 17)[i % 3]), (sx + a, sy + y, .37), 10, group="fire"); o.rotation_euler = (q.uniform(-.2, .2), q.uniform(-.25, .25), 0)
    point((sx, sy - .10, .52), (1, .42, .12), 26, .10, "fire"); area((sx, sy + F - .09, .54), (sx + .3, sy - 3.4, .15), (1, .43, .13), 62, .5, .36, "fire", 2.7).visible_glossy = False
    # kettle on the stove
    lathe([(0, 0), (.095, 0), (.105, .02), (.10, .07), (.075, .115), (.035, .13), (.03, .14), (0, .15)], mat("steel", (.62, .60, .57), .2, 1), (sx - .28, sy - .02, .867), 32); tube([(sx - .36, sy - .02, .96), (sx - .35, sy - .02, 1.08), (sx - .28, sy - .02, 1.12), (sx - .21, sy - .02, 1.08), (sx - .20, sy - .02, .96)], .008, M["black"], 2); tube([(sx - .37, sy - .05, .92), (sx - .43, sy - .07, .96), (sx - .45, sy - .08, 1.01)], [.018, .013, .010], mat("steel", (.62, .60, .57)), 3); ball((sx - .28, sy - .02, 1.02), .013, M["black"], 2)
    vb = mat("verdigris", (.09, .15, .12), .5, .5, bump=.4, vary=.4)
    for x, y, k in ((.24, .02, 1.0), (.02, .16, .8)): lathe([(0, 0), (.055, 0), (.03, .02), (.025, .05), (.07, .075), (.105, .12), (.095, .12), (.06, .085), (0, .07)], vb, (x, y, .867), 28, k)
    SX, SY, SR = .02, -.86, (.46 if tall else .36); group_empty(made(before), (SX, SY, .012), SR); st_at = lambda x, y, z: (SX + x * math.cos(SR) - y * math.sin(SR), SY + x * math.sin(SR) + y * math.cos(SR), z + .012)
    px0, py0, _ = st_at(0, .14, 0); tube([(px0, py0, .86), (px0, py0, 1.30), (px0, py0, 1.62), (px0, py0 + .03, 1.84), (px0, py0 + .18, 1.93), (px0, py0 + .45, 1.94), (px0, .12, 1.94)], .092, M["pipe"], 6)
    for z in (1.0, 1.55): lathe([(.092, 0), (.1, .004), (.1, .02), (.092, .024)], M["pipe"], (px0, py0, z), 32)
    o = lathe([(0, 0), (.14, 0), (.14, .015), (.1, .02)], M["pipe"], (px0, -.045, 1.94), 32); o.rotation_euler = (math.pi / 2, 0, 0)
    o = lathe([(0, .012), (.036, .012), (.038, 0)], M["pearl"], (px0 + .085, py0 - .035, 1.36), 24); o.rotation_euler = (math.pi / 2, 0, 1.2)
    # tub of split logs by the wall
    BX, BYY = .70, -.36; lathe([(0, 0), (.20, 0), (.235, .24), (.245, .25), (.23, .25), (.195, .02)], mat("zinc", (.34, .34, .31), .45, .8, bump=.3, vary=.3), (BX, BYY, .012), 36); lg = mat("splitlog", (.50, .34, .19), .9, bump=1, bscale=16, vary=.3)
    for i in range(9): a = i * 2.4; o = prism([(-.05, 0), (.05, 0), (.01, .085)], .34, lg, .006); o.scale = (.8, .8, .9); rr = .10 * (i % 3) / 2; o.location = (BX + rr * math.cos(a), BYY + rr * math.sin(a) - .12, .16 + .035 * (i % 4)); o.rotation_euler = (.35 * math.sin(a), .5 * math.cos(a) + i, .5 * a)
    # iced cookies on the iron pipe bar that hangs from the joists
    ic = [mat("ic1", (.62, .03, .04), .35, coat=.5), mat("ic2", (.06, .28, .16), .35, coat=.5), mat("ic3", (.92, .90, .86), .35, coat=.5), mat("ic4", (.22, .40, .60), .35, coat=.5), mat("ic5", (.82, .42, .46), .35, coat=.5)]
    BA, B0, B1, BZ = -.36, -3.98, -2.18, 2.27
    tube([(BA, B0, CZ - .03), (BA, B0, BZ + .03), (BA, B0 + .03, BZ), (BA, (B0 + B1) / 2, BZ), (BA, B1 - .03, BZ), (BA, B1, BZ + .03), (BA, B1, CZ - .03)], .021, M["pipe"], 4)
    for y in (B0, B1): lathe([(0, 0), (.05, 0), (.05, .014), (0, .014)], M["pipe"], (BA, y, CZ - .046), 24); ball((BA, y, BZ + .02), .031, M["pipe"], 3)
    for i, (k, c) in enumerate((("star", 2), ("tree", 1), ("mitten", 3), ("elephant", 2), ("heart", 0), ("barn", 0), ("bell", 4), ("star", 3))):
        y = B0 + .13 + i * .22; l = (.10, .19, .12, .21, .11, .18, .12, .20)[i]; tube([(BA + .023, y, BZ + .02), (BA + .028, y, BZ - l)], .003, M["ribbon"], 1); e = cookie(k, (BA + .028, y, BZ - l - .095), .235, ic[c], M, 0); e.rotation_euler = (0, q.uniform(-.12, .12), math.pi / 2 + q.uniform(-.3, .3))
    for i in range(46): t = i / 45; a = t * 6.283 * 9; ball((BA + .032 * math.cos(a), B0 + .06 + (B1 - B0 - .12) * t, BZ + .032 * math.sin(a)), (.007, .007, .010), emitter("barl", (1, .60, .25), 26), 1, "tree")
    # the painted globe lamp
    gx, gy, gz, gr = .28, 1.32, 2.02, .22
    gl = grid(lambda u, v: V((gx + gr * math.sin(math.pi * v) * math.cos(6.283 * u + 3.5), gy + gr * math.sin(math.pi * v) * math.sin(6.283 * u + 3.5), gz - gr * math.cos(math.pi * v))), 64, 32, picture("globe", "globe.png", .3, glow=.95), group="lamp")
    lathe([(0, 0), (.05, 0), (.05, .02), (.012, .03), (.012, .08), (0, .08)], M["black"], (gx, gy, gz + gr - .01), 20); tube([(gx, gy, gz + gr + .06), (gx, gy, 4.2)], .006, M["black"], 1); point((gx, gy, gz - .30), (1, .70, .38), 26, .18, "lamp"); point((gx, gy - .3, gz + .36), (1, .70, .38), 5, .12, "lamp")
    # sunburst painting
    grid(lambda u, v: V((XE + .05, 3.30 + 1.05 * u, 1.15 + 1.05 * v)), 1, 1, picture("sun", "sunburst.png", .7))
    # the old Swedish clock
    before = set(bpy.data.objects); kx, ky = 0, 0; ck = mat("clock", (.60, .56, .49), .8, bump=.7, bscale=16, color2=(.44, .40, .34), vscale=7)
    half = [(.25, 0), (.27, .03), (.27, .10), (.225, .13), (.215, .20), (.20, .36), (.22, .56), (.275, .74), (.295, .88), (.275, 1.02), (.215, 1.16), (.155, 1.30), (.13, 1.44), (.14, 1.55), (.19, 1.63)]
    hd = [(.245 * math.cos(a), 1.80 + .245 * math.sin(a)) for a in [-.75 + i * (.75 + math.pi / 2) / 12 for i in range(13)]]; right = half + hd; out = right + [(-x, z) for x, z in right[::-1] if x > .001]
    prism([(x, z) for x, z in out], .24, ck, .018, at=(kx, ky, 0)); box((kx - .30, ky - .03, 0), (kx + .30, ky + .26, .09), ck, .015)
    for r0, r1, zz, d in ((.205, .232, 1.80, .03), (.088, .118, .88, .026), (.0, .012, 1.80, .034)): o = lathe([(r0, 0), (r0, d), ((r0 + r1) / 2, d + .008), (r1, d), (r1, 0)], ck if r0 else M["black"], (kx, ky, zz), 48); o.rotation_euler = (math.pi / 2, 0, 0)
    o = lathe([(0, .012), (.205, .012)], mat("dial", (.86, .82, .72), .45, coat=.4), (kx, ky, 1.80), 48); o.rotation_euler = (math.pi / 2, 0, 0); o = lathe([(0, .008), (.09, .008)], mat("clockglass", (.03, .03, .035), .1, coat=.6), (kx, ky, .88), 32); o.rotation_euler = (math.pi / 2, 0, 0)
    for i in range(12): a = i * math.pi / 6; o = box((-.005, -.004, .155), (.005, .0, .19 if i % 3 else .195), M["black"], 0); o.location = (0, 0, 0); e = group_empty([o], (kx, ky - .014, 1.80), (0, a, 0)); o.location = (0, 0, .175)
    for a, l, wd in ((-.35, .10, .010), (-.06, .155, .007)): o = box((-wd / 2, -.004, -.01), (wd / 2, 0, l), M["black"], 0); g0 = group_empty([o], (kx, ky - .02, 1.80), (0, a, 0))
    ball((kx + .02, ky - .012, .87), (.045, .008, .045), M["brass"], 3)
    for sg in (-1, 1): tube([(kx, ky + .05, 2.05), (kx + sg * .10, ky + .04, 2.10), (kx + sg * .12, ky + .04, 2.18), (kx + sg * .05, ky + .04, 2.20), (kx + sg * .06, ky + .04, 2.14)], .018, ck, 3)
    ball((kx, ky + .04, 2.18), (.045, .03, .06), ck, 3); tube([(kx + .09 * math.cos(a), ky - .02, .42 + .10 * math.sin(a)) for a in [i * .5236 for i in range(13)]], .014, ck, 3)
    group_empty(made(before), (-1.02, YN + .33, 0), math.pi - .62, 1.04)
    group_empty(dial(M, .215), (XE + .03, -.18, 1.80), math.pi / 2)
    # folding screen behind the tree
    for i in range(3): x0 = 1.62 - i * .66; grid(lambda u, v: V((x0 - .64 * u, YN + .06 + (.13 * u if i % 2 else .13 * (1 - u)), .06 + 1.92 * v)), 1, 1, picture("screen", "screen.png", .7), group=None).data.uv_layers[0].data.foreach_set("uv", [c for uv in ((i / 3, 0), ((i + 1) / 3, 0), ((i + 1) / 3, 1), (i / 3, 1)) for c in uv])
    # Christmas tree
    TX, TY = (.86, -4.30) if tall else (.98, -4.42); before = set(bpy.data.objects); tips = fir_near(2.14, .93, M["fir"], M["bark"], 3); 
    for o in set(bpy.data.objects) - before: o.location = (TX, TY, .14)
    P0 = V((TX, TY, .14)); q = random.Random(12); tips = [t for t in tips if t.x > -.40 or q.random() < .25]; q.shuffle(tips); bl = [emitter("tl1", (1, .56, .20), 34), emitter("tl2", (1, .62, .27), 22)]
    lights = tips[:230]
    for i, t in enumerate(lights): k = q.uniform(.72, .98); ball(P0 + V((t.x * k, t.y * k, t.z + .01)), (.0085, .0085, .0145), bl[i % 2], 1, "tree")
    for i in range(16): a = i * 2.4; zz = .32 + 1.75 * i / 16; rr = .93 * (1 - zz / 2.3) + .12; point(P0 + V((math.cos(a) * rr, math.sin(a) * rr, zz)), (1, .60, .25), 3.6, .12, "tree")
    orn = [t for t in tips[230:] if t.x > -.12 and t.length > .5]; used = []; mm = [M["red"], M["gold"], M["silver"], M["felt"], M["paper2"], M["felt"], M["red"], M["brass"]]; n = 0
    for t in orn:
        p = P0 + t * 1.0 + V((0, 0, -.075))
        if any((p - u).length < .21 for u in used): continue
        used.append(p); r0 = q.uniform(.036, .058); m = mm[n % 8]; ball(p, r0, m, 3); lathe([(0, 0), (.011, 0), (.011, .014), (0, .016)], M["gold"], p + V((0, 0, r0 - .002)), 10)
        if m is M["felt"]:
            for k in range(9): a, b0 = q.uniform(0, 6.28), q.uniform(-1, 1); d = V((math.cos(a) * math.cos(b0), math.sin(a) * math.cos(b0), math.sin(b0))); ball(p + d * r0 * .96, r0 * .17, M["pearl"], 1)
        n += 1
        if n > 34: break
    sp = [(.115 if i % 2 == 0 else .05) for i in range(10)]; plate([(sp[i] * math.sin(math.pi * i / 5), sp[i] * math.cos(math.pi * i / 5)) for i in range(10)], [], 0, .02, mat("starm", (.95, .62, .20), .3, .6, emit=(1, .60, .22), power=2.2), (0, 0, 0), .01).lightgroup = "tree"; st = bpy.context.scene.collection.objects[-1]; st.location = (TX, TY, 2.38); st.rotation_euler = (math.pi / 2, 0, 1.80)
    lathe([(0, 0), (.55, 0), (.62, .02), (.5, .05), (.3, .10), (.08, .14), (0, .14)], mat("skirt", (.86, .82, .74), .95, sheen=.6, bump=.6, bscale=30), (TX, TY, .0), 40)
    for x, y, d, m, rb, rt in ((.55, .82, (.42, .30, .20), "paper1", "ribbon", .5), (.10, 1.02, (.30, .30, .28), "paper3", "gold", 1.2), (-.36, .92, (.44, .32, .16), "paper2", "ribbon", .3), (.86, .40, (.30, .28, .30), "paper4", "gold", .9), (.98, -.10, (.40, .28, .18), "paper3", "gold", 1.5), (-.70, .62, (.34, .30, .24), "paper1", "gold", .1)): gift((TX + x, TY + y, .02), d, M[m], M[rb], rt)
    gift((TX + .54, TY + .82, .22), (.24, .18, .11), M["paper2"], M["ribbon"], .2); panda(M, (TX - .78, TY + 1.02, .02), 1.95, .80)
    # the TV on its stand in front of the window, with the two little pandas
    before = set(bpy.data.objects); st = mat("stand", (.34, .15, .055), .5, bump=.3, bscale=9, vary=.3, stretch=(3, 3, .4), coat=.3)
    box((-.60, -.21, .70), (.60, .21, .74), M["black"], .008); box((-.42, -.13, .62), (.42, .13, .70), st, .008); box((-.44, -.16, .02), (-.30, .16, .10), st, .008); box((.30, -.16, .02), (.44, .16, .10), st, .008); box((-.40, -.03, .24), (.40, .03, .33), st, .008)
    for x in (-.37, .37): box((x - .045, -.10, .08), (x + .045, -.02, .64), st, .006); box((x - .045, .02, .08), (x + .045, .10, .64), st, .006)
    tube([(-.22 + .15 * math.cos(a), -.18, .46 + .15 * math.sin(a)) for a in [i * .5236 for i in range(12)]], .013, M["iron"], 3, True)
    for k in range(3): a = k * 1.047; tube([(-.22 + .15 * math.cos(a), -.18, .46 + .15 * math.sin(a)), (-.22 - .15 * math.cos(a), -.18, .46 - .15 * math.sin(a))], .008, M["iron"], 1)
    tube([(-.22, -.20, .46), (-.22, .1, .46)], .016, M["iron"], 1)
    box((-.56, .02, .79), (.56, .06, 1.44), M["black"], .010); grid(lambda u, v: V((-.54 + 1.08 * u, .016, .81 + .6075 * v)), 1, 1, picture("tv", "tv.png", .25, glow=1.35), group="lamp")
    for x in (-.36, .36): box((x - .02, -.12, .74), (x + .02, .16, .752), M["black"], .003); box((x - .015, .03, .74), (x + .015, .05, .80), M["black"], .003)
    panda(M, (.20, -.11, .74), .15, .30); panda(M, (.05, -.10, .74), -.25, .27)
    group_empty(made(before), (-2.20, -4.42, 0), 2.16); area((-2.05, -4.28, 1.15), (.6, -2.4, .4), (.42, .62, 1), 13, 1.0, .55, "lamp", 2.6)
    # standing lamp in the corner, and the amber lamp on its little table by the tree
    lathe([(0, 0), (.14, 0), (.14, .02), (.03, .035), (.012, .06), (.012, 1.48), (0, 1.48)], M["black"], (-3.22, -4.66, 0), 24); lathe([(.225, 0), (.165, .26)], mat("shade", (.92, .86, .74), .9, emit=(1, .74, .44), power=1.5), (-3.22, -4.66, 1.42), 40, group="lamp"); point((-3.22, -4.66, 1.56), (1, .70, .40), 16, .08, "lamp")
    lx, ly = (2.45, -4.42) if tall else (2.34, -4.02); lathe([(0, .59), (.25, .59), (.262, .60), (.262, .625), (.25, .635), (0, .635)], mat("paletop", (.62, .47, .27), .5, bump=.15, vary=.25), (lx, ly, 0), 40)
    for a in (.4, 2.5, 4.6): tube([(lx + .14 * math.cos(a), ly + .14 * math.sin(a), .59), (lx + .05 * math.cos(a), ly + .05 * math.sin(a), .34), (lx + .22 * math.cos(a), ly + .22 * math.sin(a), .02)], .013, M["black"], 4)
    lathe([(0, 0), (.095, 0), (.10, .02), (.07, .05), (.03, .08), (.02, .14), (.028, .20), (.018, .27), (.022, .33), (.010, .40), (0, .42)], mat("bronze", (.16, .10, .055), .45, .7, bump=.4, bscale=30), (lx, ly, .635), 28)
    sh = lathe([(.265, 0), (.215, .06), (.165, .14), (.125, .25)], mat("amber", (.46, .16, .04), .9, emit=(1, .30, .06), power=.62, bump=.2, bscale=40, stretch=(8, 8, 1)), (lx, ly, .99), 4, smooth=False, group="lamp"); sh.rotation_euler = (0, 0, .95); point((lx, ly, 1.10), (1, .56, .22), 5, .07, "lamp"); point((lx, ly, .95), (1, .60, .26), 7, .05, "lamp"); point((lx, ly, 1.34), (1, .62, .30), 6, .06, "lamp")
    # curly sheepskin footstool
    fx, fy = (-.66, -1.90) if tall else (-.72, -1.98)
    for x in (-.27, .27):
        for y in (-.19, .19): tube([(fx + x, fy + y, .30), (fx + x * 1.12, fy + y * 1.12, .22), (fx + x * 1.0, fy + y * 1.0, .10), (fx + x * 1.16, fy + y * 1.2, .02)], [.032, .034, .018, .024], M["wood"], 4)
    soft((fx - .33, fy - .25, .26), (fx + .33, fy + .25, .385), mat("needlepoint", (.17, .10, .05), .95, bump=.6), .05); ball((fx, fy, .37), (.36, .28, .075), M["wool"], 4)
    def st(q):
        while True:
            x, y = q.uniform(-1, 1), q.uniform(-1, 1)
            if x * x + y * y < 1: break
        rr = math.sqrt(x * x + y * y); z = .43 - .10 * rr ** 3; return V((fx + x * .40, fy + y * .32, z - max(0, rr - .82) * .28)), V((x * .75 * rr, y * .75 * rr, 1 - .75 * rr)).normalized()
    curls(st, 900 if lite else 3600, M["wool"], .085, .0034, 2)
    # two green velvet armchairs, one with the tartan throw; the charcoal sofa under the windows
    barrel(M, (2.75, -3.72, .0) if tall else (1.96, -3.34, .018), -1.78, True); barrel(M, (-2.28, -1.36, 0), 1.10)
    ch = mat("charcoal", (.060, .064, .076), .95, sheen=.5, bump=.5, bscale=90); b1 = mat("pillowb", (.25, .34, .44), .9, sheen=.5, bump=.4, bscale=80, vary=.12); g1 = mat("pillowg", (.085, .09, .105), .95, sheen=.5, bump=.5, bscale=90); before = set(bpy.data.objects)
    soft((-1.02, -.45, .03), (1.02, .40, .40), ch, .06); soft((-.97, -.50, .36), (0, .22, .54), ch, .08); soft((0, -.50, .36), (.97, .22, .54), ch, .08); soft((-1.04, .16, .10), (1.04, .46, .84), ch, .11)
    for sg in (-1, 1): soft((sg * 1.06 - .12, -.46, .03), (sg * 1.06 + .12, .44, .68), ch, .10)
    for x, y, rz, m, tl, k in ((-.70, .06, .15, g1, -.35, 1.15), (-.42, -.10, -.18, b1, -.55, .9), (-.05, .08, .05, g1, -.30, 1.15), (.42, .06, -.10, g1, -.32, 1.2), (.62, -.10, .22, b1, -.50, 1.0), (.84, -.02, -.35, g1, -.42, 1.05)): o = soft((-.24 * k, -.085, -.22 * k), (.24 * k, .085, .22 * k), m, .08); o.location = (x, y, .54 + .20 * k); o.rotation_euler = (tl, .10 * (1 if x > 0 else -1), rz)
    group_empty(made(before), (-2.98, -3.22, 0), math.pi / 2)
    # round side table and the geranium on its wire stand
    lathe([(0, .57), (.22, .57), (.232, .58), (.232, .60), (.22, .61), (0, .61)], mat("paletop", (.62, .47, .27), .5), (-3.12, -1.93, 0), 36)
    for a in (.4, 2.5, 4.6): tube([(-3.12 + .12 * math.cos(a), -1.93 + .12 * math.sin(a), .57), (-3.12 + .04 * math.cos(a), -1.93 + .04 * math.sin(a), .32), (-3.12 + .19 * math.cos(a), -1.93 + .19 * math.sin(a), .01)], .011, M["black"], 3)
    gxx, gyy = -3.12, -.72; lathe([(0, 0), (.10, 0), (.14, .20), (.15, .21), (.13, .21), (.12, .18), (0, .18)], M["black"], (gxx, gyy, .80), 28); tube([(gxx + .15 * math.cos(a), gyy + .15 * math.sin(a), .82) for a in [i * .5236 for i in range(12)]], .007, M["iron"], 2, True); q = random.Random(17)
    for a in (.4, 2.5, 4.6): tube([(gxx + .15 * math.cos(a), gyy + .15 * math.sin(a), .82), (gxx + .05 * math.cos(a), gyy + .05 * math.sin(a), .45), (gxx + .20 * math.cos(a), gyy + .20 * math.sin(a), .01)], .008, M["iron"], 3)
    for i in range(120): a, e0, k = q.uniform(0, 6.283), q.uniform(-.25, 1.45), q.uniform(.7, 1.05); p = V((gxx + .30 * k * math.cos(a) * math.cos(e0), gyy + .30 * k * math.sin(a) * math.cos(e0), 1.10 + .27 * k * math.sin(e0))); o = ball(p, (.050, .050, .006), M["leaf"], 2); o.rotation_euler = (q.uniform(-.9, .9), q.uniform(-.9, .9), 0)
    for a, z in ((.3, 1.42), (1.6, 1.36), (-1.2, 1.38), (.9, 1.24), (-.4, 1.26)): p = V((gxx + .20 * math.cos(a), gyy + .20 * math.sin(a), z)); [ball(p + V((q.uniform(-.035, .035), q.uniform(-.035, .035), q.uniform(-.025, .025))), .017, M["red"], 1) for _ in range(12)]
    # coffee table with cookies and cocoa
    CX, CY = -.66, -3.04; box((CX - .33, CY - .64, .415), (CX + .33, CY + .64, .45), mat("travertine", (.62, .55, .44), .5, bump=.2, vary=.25, stretch=(1, .3, 1), coat=.1), .005)
    for y in (-.60, 0, .60):
        for x in (-.29, .29): box((CX + x - .012, CY + y - .012, .02), (CX + x + .012, CY + y + .012, .415), M["black"], .002)
        box((CX - .29, CY + y - .012, .02), (CX + .29, CY + y + .012, .044), M["black"], .002)
    for x in (-.29, .29): box((CX + x - .012, CY - .6, .02), (CX + x + .012, CY + .6, .044), M["black"], .002); box((CX + x - .012, CY - .6, .391), (CX + x + .012, CY + .6, .415), M["black"], .002)
    for i, (m, w) in enumerate((("paper4", .30), ("paper1", .27))): o = box((-.11, -w / 2, 0), (.11, w / 2, .018), M[m], .003); o.location = (CX, CY - .38, .45 + .018 * i); o.rotation_euler = (0, 0, .15 - .3 * i)
    before = set(bpy.data.objects); tx = ty = 0
    lathe([(0, .532), (.10, .532), (.17, .548), (.172, .553), (.10, .542), (0, .540)], M["white"], (tx - .05, ty, 0), 40)
    for i, (k, c, dx, dy, rt) in enumerate((("star", 2, -.10, -.02, .3), ("tree", 1, .02, .05, -.4), ("heart", 0, .0, -.08, .8), ("barn", 0, -.12, .07, 1.2), ("star", 3, .06, -.02, 1.9))): cookie(k, (tx - .05 + dx * .8, ty + dy, .556 + .010 * i), .115, ic[c], M, rt, True)
    mg = (tx + .18, ty - .08, .531); lathe([(0, 0), (.038, 0), (.042, .01), (.043, .095), (.037, .095), (.036, .08), (0, .078)], ic[1], mg, 28); lathe([(0, .079), (.037, .079)], mat("cocoa", (.12, .045, .02), .3, coat=.3), mg, 20); tube([(mg[0] + .04, mg[1], .555), (mg[0] + .075, mg[1], .565), (mg[0] + .075, mg[1], .60), (mg[0] + .04, mg[1], .612)], .007, ic[1], 2)
    for i in range(5): box((-.010, -.010, 0), (.010, .010, .014), M["pearl"], .004).location = (mg[0] + .018 * math.cos(i * 1.3), mg[1] + .018 * math.sin(i * 1.3), .620)
    MS = 1.35; group_empty(made(before), (CX + .02, CY + .17, .45 - .531 * MS), 1.35, MS)
    # ----- the kitchen, behind the chimney -----
    wc = mat("cabw", (.83, .81, .76), .45, coat=.2); ply = mat("ply", (.66, .47, .28), .6, bump=.15, bscale=6, vary=.22, stretch=(.4, 3, 3)); top = mat("butcher", (.62, .40, .20), .4, bump=.1, vary=.25, vscale=5, stretch=(.5, 7, 1), coat=.25); dk = mat("butcher2", (.30, .125, .055), .35, bump=.1, vary=.35, vscale=5, stretch=(.5, 7, 1), coat=.35); oak = mat("oak", (.46, .20, .075), .5, bump=.2, bscale=7, vary=.3, stretch=(3, 3, .4), coat=.25); steel = mat("steel", (.62, .60, .57), .2, 1)
    def knob(x, y, z): ball((x, y, z), .018, M["white"], 2)
    # white counter beside the chimney
    box((.76, .14, .06), (2.75, .86, .90), wc, .006); box((.74, .10, .90), (2.80, .90, .945), mat("stone", (.36, .29, .20), .35, bump=.15, vary=.35, vscale=6, coat=.3), .008)
    for x0, x1 in ((.80, 1.42), (1.46, 2.08), (2.12, 2.72)):
        for a, b in (((x0, .12), (x1, .20)), ((x0, .80), (x1, .88)), ((x0, .201), (x0 + .07, .799)), ((x1 - .07, .201), (x1, .799))): box((a[0], .118, a[1]), (b[0], .142, b[1]), wc, .003)
        knob(x1 - .035, .108, .72)
    def crock(x, y, z, r0=.075, h=.17):
        lathe([(0, 0), (r0, 0), (r0 * 1.04, .01), (r0, h - .02), (r0 * 1.06, h), (r0 * .92, h), (r0 * .9, .03), (0, .03)], M["white"], (x, y, z), 28)
        for i, m in enumerate((M["red"], oak, M["black"], steel, oak, M["paper4"])): a = i * 1.05; e = (x + .10 * math.cos(a), y + .07 * math.sin(a), z + h + .12 + .03 * (i % 3)); tube([(x + .02 * math.cos(a), y + .02 * math.sin(a), z + .05), e], .006, m, 1); ball(e, (.022, .010, .034), m, 2)
    crock(1.02, .58, .945); box((1.72, .26, .945), (2.10, .52, .965), dk, .006); ball((1.91, .39, 1.01), (.13, .075, .065), mat("loaf", (.42, .19, .07), .8, bump=.6, vary=.3), 3)
    # island with the fruit bowl and a gingerbread house
    IX0, IX1, IY0, IY1 = -2.20, -.20, 2.45, 3.30
    box((IX0 + .06, IY0 + .06, .06), (IX1 - .06, IY1 - .06, .90), oak, .008); box((IX0, IY0, .90), (IX1, IY1, .95), dk, .010)
    for i in range(3):
        x0 = IX0 + .12 + i * .60; x1 = x0 + .54
        for z0, z1 in ((.70, .86), (.12, .66)): box((x0, IY0 + .035, z0), (x1, IY0 + .06, z1), oak, .006); box((x0 + .07, IY0 + .028, z0 + .045), (x1 - .07, IY0 + .04, z1 - .045), oak, .010); knob((x0 + x1) / 2, IY0 + .02, (z0 + z1) / 2 if z0 > .5 else .60)
    lathe([(0, 0), (.08, 0), (.10, .03), (.19, .10), (.20, .11), (.17, .10), (.08, .035), (0, .03)], mat("bowl", (.12, .22, .34), .3, coat=.5), (-.95, 2.75, .95), 32); q = random.Random(4)
    for i in range(9): a = i * 2.4; ball((-.95 + .085 * math.cos(a) * (i % 3) / 1.6, 2.75 + .085 * math.sin(a) * (i % 3) / 1.6, 1.05 + .045 * (i < 4)), .045, M["red"] if i % 3 == 0 else mat("clem", (.80, .30, .035), .5, bump=.3, bscale=60) if i % 3 == 1 else M["gold"], 3)
    before = set(bpy.data.objects); gb = mat("ginger", (.40, .175, .06), .85, bump=.4, bscale=50, vary=.2); wi = mat("icing", (.94, .92, .88), .4, coat=.4)
    prism([(-.15, 0), (.15, 0), (.15, .18), (0, .33), (-.15, .18)], .24, gb, .006); 
    for sg in (-1, 1):
        o = box((-.125, -.155, -.008), (.125, .155, .008), gb, .005); o.location = (sg * .087, .12, .262); o.rotation_euler = (0, sg * .785, 0)
        for k in range(7): ball((sg * (.176 - .026 * k), -.03, .165 + .026 * k), .013, wi, 2)
        for k in range(4): ball((sg * (.165 - .04 * k), -.045, .19 + .04 * k), .015, (M["red"], M["paper2"], M["gold"], ic[4])[k], 2)
    for x0, x1, z0, z1 in ((-.035, .035, 0, .11), (-.11, -.055, .085, .15), (.055, .11, .085, .15)): box((x0, -.006, z0), (x1, .0, z1), emitter("gingerwin", (1, .52, .16), 3.2), .002, group="lamp"); box((x0 - .006, -.004, z1), (x1 + .006, .0, z1 + .01), wi, .002)
    box((-.26, -.12, -.012), (.26, .36, .0), wi, .01); ball((.17, -.04, .035), (.045, .045, .035), wi, 3); group_empty(made(before), (1.42, .40, .960), .95, 1.12)
    # on the far wall: painting, the doorway to the sunroom with the old green cabinet, the wood-panelled fridge
    gc = mat("greencab", (.035, .10, .075), .55, bump=.3, bscale=12, vary=.3); cx0, cx1, cy0 = .42, 1.62, 7.1
    box((cx0, cy0 + .06, .1), (cx1, cy0 + .5, 2.12), gc, .008); box((cx0 - .05, cy0 - .01, 2.10), (cx1 + .05, cy0 + .52, 2.22), gc, .02); box((cx0 + .06, cy0 + .02, .18), (cx1 - .06, cy0 + .06, .95), gc, .01)
    box((cx0 + .07, cy0 + .045, 1.04), (cx1 - .07, cy0 + .055, 2.03), mat("cabin", (.30, .20, .11), .8, emit=(1, .55, .22), power=.35), 0)
    for x in (cx0 + .06, (cx0 + cx1) / 2, cx1 - .06): box((x - .035, cy0, 1.0), (x + .035, cy0 + .045, 2.08), gc, .006)
    for z in (1.02, 1.36, 1.70, 2.05): box((cx0 + .05, cy0, z - .02), (cx1 - .05, cy0 + .045, z + .02), gc, .005)
    for i in range(12): x = cx0 + .16 + (i % 6) * .17; z = 1.04 + .34 * (i // 6 + (i % 2)); lathe([(0, 0), (.030, 0), (.034, .13), (.030, .13), (0, .02)], M["white"] if i % 3 else M["red"], (x, cy0 + .02, z + .0), 14)
    fr0, fr1 = 2.42, 3.40; box((fr0, YS - .62, .05), (fr1, YS - .02, 2.10), ply, .008); box((fr0 - .02, YS - .64, 1.92), (fr1 + .02, YS - .02, 2.0), steel, .004)
    for a, b in (((fr0 + .02, .12), (fr0 + .40, 1.88)), ((fr0 + .43, .12), (fr1 - .02, 1.88))): box((a[0], YS - .645, a[1]), (b[0], YS - .62, b[1]), ply, .004)
    box((fr0 + .36, YS - .69, .7), (fr0 + .385, YS - .645, 1.5), steel, .006); box((fr0 + .45, YS - .69, .7), (fr0 + .475, YS - .645, 1.5), steel, .006)
    # red kitchen chairs and the round table past the island
    rv = mat("redvinyl", (.32, .035, .04), .4, coat=.3)
    for x, y, a in ((-.02, 3.9, -.5), (.66, 4.55, .5)):
        before = set(bpy.data.objects); soft((-.21, -.21, .42), (.21, .21, .50), rv, .05); soft((-.21, .18, .62), (.21, .25, .95), rv, .05)
        for sx2 in (-.17, .17):
            for sy2 in (-.17, .19): tube([(sx2, sy2, .44), (sx2 * 1.15, sy2 * 1.15, .01)], .016, oak, 1)
            tube([(sx2, .19, .44), (sx2, .22, .66)], .014, oak, 1)
        group_empty(made(before), (x, y, 0), a)
    # two bare bulbs, and little warm lights along the far beam and round the doorway
    for x, y, z in ((-1.25, 3.05, 2.25), (.35, 3.0, 2.25)): tube([(x, y, z + .14), (x, y, 3.1)], .010, M["black"], 1); lathe([(0, 0), (.028, 0), (.028, .07), (0, .07)], M["black"], (x, y, z + .07), 16); ball((x, y, z), (.058, .058, .072), emitter("pend", (1, .70, .36), 7), 3, "lamp"); point((x, y, z - .12), (1, .68, .36), 17, .07, "lamp")
    pts = [V((XE + .12, 1.2 + i * .05, 2.42 + .035 * math.sin(i * .55) - .02 * (i % 2))) for i in range(86)]; tube(pts[::4], .004, M["fir"], 1)
    for i, p in enumerate(pts[::2]): ball(p, (.010, .010, .015), bl[i % 2], 1, "tree")
    for x in (2.0, 3.6): point((XE + .3, x, 2.30), (1, .60, .25), 4.5, .12, "tree")
    point((-.35, 6.6, 2.1), (1, .66, .34), 55, .2, "lamp"); point((1.9, 6.3, 2.3), (1, .66, .34), 40, .2, "lamp"); area((-.8, 2.4, 2.95), (-1.0, 3.0, .6), (1, .70, .42), 44, 2.4, 1.2, "lamp"); point((-1.6, 1.9, 2.2), (1, .66, .36), 12, .2, "lamp")
    # ----- out of the east windows: snowy fields, the red barn, the timber barn and the mountain -----
    sn = mat("snow", (.84, .885, .96), .6); grid(lambda u, v: V((XE - .6 - 150 * u ** 2, -70 + 260 * v, -1.5 - 1.6 * min(1, u * 3) + .3 * fbm(u * 30, v * 40))), 50, 60, sn)
    eye = V(EYE[shape]); ray = lambda y, z, d: (lambda p, k: p + k * d)(V((XE, y, z)), (V((XE, y, z)) - eye).normalized())
    def barn(at, s, m, prof, L, rot, glow=False):
        P = [prism(prof, L, m, .02)]; w = max(x for x, z in prof); e = [p for p in prof if p[1] > 0]
        for (xa, za), (xb, zb) in zip(e, e[1:]):
            if abs(xb - xa) < .3: continue
            d = V((xb - xa, 0, zb - za)); n0 = V((-d.z, 0, d.x)).normalized(); n0 = n0 if n0.z > 0 else -n0; o = box((-d.length / 2 - .12, -L / 2 - .3, 0), (d.length / 2 + .12, L / 2 + .3, .26), sn, .09); o.location = V(((xa + xb) / 2, L / 2, (za + zb) / 2)) + n0 * .13; o.rotation_euler = (0, -math.atan2(d.z, d.x), 0); P.append(o)
        if glow:
            P.append(box((-.95, -.06, 3.3), (.95, -.02, 4.6), emitter("loft", (1, .55, .2), 2.4), 0, group="env"))
            tr = mat("btrim", (.86, .86, .85), .5)
            for a, b in ((-1, 0), (0, 1)):
                for (xa, za), (xb, zb) in (((a, 3.3), (b, 4.6)), ((a, 4.6), (b, 3.3)), ((a, 3.3), (a, 4.6)), ((b, 3.3), (b, 4.6)), ((a, 3.3), (b, 3.3)), ((a, 4.6), (b, 4.6))): P.append(tube([(xa, -.1, za), (xb, -.1, zb)], .075, tr, 1))
            P.append(box((-1.3, -.06, 0), (1.3, -.02, 2.5), M["wood"], .01))
        return group_empty(P, at, rot, s)
    gam = [(-2.6, 0), (-2.6, 3.0), (-2.0, 4.7), (0, 5.9), (2.0, 4.7), (2.6, 3.0), (2.6, 0)]
    p = ray(-3.42, 1.4, 40); barn((p.x, p.y, -3.5), 1.0, mat("barnred", (.30, .030, .028), .8, vary=.3), gam, 9, 1.12, True)
    p = ray(-1.62, 1.4, 78); barn((p.x, p.y, -4.0), 1.1, M["wood"], [(-5, 0), (-5, 3.2), (0, 5.6), (5, 3.2), (5, 0)], 12, 2.0)
    HC = ray(-2.05, 1.5, 330); hx, hy = HC.x, HC.y; far = V((hx - eye.x, hy - eye.y, 0)).normalized(); sd = V((-far.y, far.x, 0))
    def hill(u, v):
        a, b = (u - .5) * 620, (v - .3) * 260; h = 15 * math.exp(-((a - 2) / 30) ** 2) + 5 * math.exp(-((a + 60) / 40) ** 2) + 6 * math.exp(-((a - 95) / 60) ** 2) + 12.5; h = h * math.exp(-(max(0, -b) / 70) ** 2) + .9 * fbm(a * .05, b * .05); return V((hx, hy, -5)) + sd * a + far * b + V((0, 0, h * min(1, v * 5)))
    grid(hill, 130, 40, mat("hillwood", (.105, .085, .145), 1, bump=1, bscale=.25, vary=.3, vscale=.06)); cf = conifer(6, 1.8, mat("ofir", (.022, .075, .06), .8), sn, M["bark"], 4, 13, .6); cf.location = (0, -300, 0); q = random.Random(21); fd = mat("fardk", (.04, .06, .085), .9); lw = conifer(9, 2.6, fd, sn, M["bark"], 9, 8, .3); lw.location = (0, -300, 0)
    for i in range(70): p = V((hx, hy, 0)) + sd * q.uniform(-170, 170) - far * q.uniform(175, 215); copy(lw, (p.x, p.y, -4), q.uniform(0, 6), q.uniform(.45, .8))
    for y, z, d, s0 in ((-4.35, 1.0, 26, .7), (-2.72, 1.0, 34, .75), (-1.02, 1.0, 24, .75), (-.80, 1.0, 34, 1.0), (.7, 1, 18, 1.0), (4.8, 1, 18, 1.2), (5.4, 1, 13, .9)): p = ray(y, z, d); copy(cf, (p.x, p.y, -3.0), q.uniform(0, 6), s0)
    for y, d, h, sd0 in ((-2.67, 11, 10, 3), (-1.10, 15, 11, 8), (-4.4, 30, 10, 5)): p = ray(y, 1.2, d); [setattr(o, "location", (p.x, p.y, -3.0)) for o in bare_tree(h, M["bark"], sn, sd0, 5 if lite else 6, .45, h * .017)]
    for x, d, k in ((-3.1, 16, 1.1), (-2.75, 24, 1.3), (-2.3, 14, .9), (-1.95, 26, 1.3), (-1.7, 18, 1.1)): u = (V((x, YN, 1.0)) - eye).normalized(); p = V((x, YN, 0)) + u * d; copy(cf, (p.x, p.y, -3.0), d, k)
    for x, d, sd0 in ((-2.9, 12, 14), (-2.0, 17, 15)): u = (V((x, YN, 1.0)) - eye).normalized(); p = V((x, YN, 0)) + u * d; [setattr(o, "location", (p.x, p.y, -3.0)) for o in bare_tree(10, M["bark"], sn, sd0, 5 if lite else 6, .45, .17)]
    wins = WIN; area(((WN[0] + WN[1]) / 2, YN - .3, 1.55), (-1.8, -2, .2), (.50, .46, 1.0), 26, 1.6, 1.2, "env")
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.lightgroup = "env"
    if w.node_tree is None: w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links; bg = next(x for x in n if x.type == "BACKGROUND"); tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sp.inputs[0]); cr = n.new("ShaderNodeValToRGB"); l.new(sp.outputs[2], cr.inputs[0]); e = cr.color_ramp.elements
    e[0].position, e[0].color = 0, (.95, .42, .38, 1); e[1].position, e[1].color = 1, (.03, .04, .14, 1)
    for p, c in ((.06, (.72, .32, .46)), (.16, (.32, .24, .52)), (.35, (.10, .11, .34))): z = e.new(p); z.color = (*c, 1)
    l.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.15
    for y0, y1, z0, z1 in wins: area((XE - .3, (y0 + y1) / 2, (z0 + z1) / 2), (0, (y0 + y1) / 2 - .3, .2), (.50, .46, 1.0), 16 * (y1 - y0), y1 - y0, z1 - z0, "env")
    sun((-.8, .25, -.34), (1, .55, .50), 1.5, .5, "env")      # the last pink light on the barns
    area((5.0, -2.3, 2.05) if tall else (6.6, -2.7, 2.2), (-1, -2.6, .65), (1, .68, .44), 135 if tall else 190, 3.4, .7 if tall else .8, "lamp", 1.15 if tall else 1.9).visible_glossy = False
    if tall: area((7.9, -2.6, 1.9), (0, -2.6, .7), (1, .68, .44), 62, 3.4, .8, "lamp", 1.6).visible_glossy = False
    area((-.9, -2.6, 2.50), (-1.0, -2.8, .3), (1, .66, .40), 34, 2.2, 1.6, "lamp", 2.2).visible_glossy = False; point((1.7, .15, 2.15), (1, .66, .38), 9, .15, "lamp")
    ANCHORS.update({"fire": st_at(0, -.27, .53), "kettle": st_at(-.43, -.07, 1.02), "tree": (TX + .3, TY, 1.2), "star": (TX, TY, 2.38), "mug": (CX + .02 + .13, CY + .17 + .20, .60), "lamp": (gx, gy, gz)})

ANCHORS = {"window": (XE, -2.67, 1.6)}
