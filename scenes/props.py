"""Iced cookies and the envelope, on clear backgrounds."""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys, os
sys.path.insert(0, HERE)
from kit import *; import kit, inside
from shapely.geometry import Polygon, Point
def ring(p): p = max(p.geoms, key=lambda g: g.area) if p.geom_type == "MultiPolygon" else p; return list(p.simplify(.12).exterior.coords)[:-1]
SHAPE = {k: Polygon(v) for k, v in inside.COOK.items()}
SHAPE["heart"] = Polygon([(2.3 * 16 * math.sin(t) ** 3, 2.3 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + 5) for t in [6.283 * i / 80 for i in range(80)]]).buffer(0)
SHAPE["elephant"] = Point(-8, 0).buffer(27).union(Point(20, 10).buffer(16.5)).union(Polygon([(-32, 0), (-32, -34), (-14, -34), (-14, -10)])).union(Polygon([(2, -8), (2, -34), (20, -34), (20, 0)])).union(Polygon([(30, 16), (40, 8), (47, 14), (47, 34), (38, 35), (37, 20), (30, 4), (22, -2)]).buffer(1))
SHAPE["mitten"] = Point(6, 14).buffer(19).union(Polygon([(-13, 14), (-13, -34), (25, -34), (25, 14)])).union(Polygon([(-10, -14), (-34, 6), (-30, 18), (-8, 8)]).buffer(4))
SHAPE["bell"] = Point(0, 14).buffer(22).union(Polygon([(-22, 14), (-24, -6), (-37, -22), (37, -22), (24, -6), (22, 14)])).union(Point(0, -26).buffer(9.5))
ROUND = {"star": 3.5, "tree": 3, "barn": 2.5}
def cut(k): p = SHAPE[k]; q = ROUND.get(k, 5); p = p.buffer(q).buffer(-2 * q).buffer(q) if k not in ("star", "tree") else p.buffer(-q).buffer(2 * q).buffer(-q); return p
def start(w, h, spp):
    s = kit.reset(); s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = w, h
    s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
    wd = bpy.data.worlds.new("w"); s.world = wd
    if wd.node_tree is None: wd.use_nodes = True
    b = next(x for x in wd.node_tree.nodes if x.type == "BACKGROUND"); b.inputs[0].default_value = (1, .86, .72, 1); b.inputs[1].default_value = .42
    area((-1.6, -2.6, 2.2), (0, 0, 0), (1, .84, .66), 95, 1.4, 1.4); area((2.2, -1.6, .6), (0, 0, 0), (.62, .66, 1), 16, 1.2, 1.2); return s
def cam(sc):
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = sc; o = bpy.data.objects.new("c", c); o.location = (0, -4, 0); o.rotation_euler = (math.pi / 2, 0, 0); link(o); bpy.context.scene.camera = o
out = HERE + "/out/props/"; os.makedirs(out, exist_ok=True); ICE = [(.55, .02, .035), (.035, .24, .13), (.10, .24, .50), (.80, .34, .40), (.90, .88, .84)]
for i, k in enumerate(inside.COOK):
    for j, c in enumerate(((0, 4), (1, 0), (0, 3), (3, 1), (0, 2), (2, 1), (4, 3))[i]):
        s = start(300, 300, 48); M = {"dough": mat("dough", (.62, .33, .12), .75, bump=.35, bscale=26, vary=.25, vscale=6, sss=.1), "pearl": mat("pearl", (.96, .95, .92), .25, coat=.6), "gold": mat("gold", (.95, .62, .15), .3, .3)}
        ice = mat("ice", ICE[c], .28, coat=.8, bump=.05, bscale=8); w = mat("pipe", (.97, .96, .94) if c != 4 else (.55, .03, .05), .35, coat=.5); K = inside.COOK[k]; z = 1.55 / 90; C = cut(k); zz = lambda p: [(x * z, y * z) for x, y in ring(p)]; pr = zz(C); cx, cy = C.centroid.x * z, C.centroid.y * z
        inside.plate(pr, [], 0, .09, M["dough"], bv=.055); inside.plate(zz(C.buffer(-3.4)), [], -.085, .03, ice, bv=.035)
        q = random.Random(i * 7 + j); L = Polygon(ring(C.buffer(-7.4))).exterior; n = int(L.length / 5.6)
        for a in range(n): p = L.interpolate(a / n, normalized=True); ball((p.x * z, -.135, p.y * z), .030, w, 2)
        if k == "barn":
            for a, b2 in (((-.25, -.5), (.25, .0)), ((.25, -.5), (-.25, .0)), ((-.25, .0), (.25, .0)), ((-.25, -.5), (-.25, .0)), ((.25, -.5), (.25, .0))): tube([(a[0], -.14, a[1]), ((a[0] + b2[0]) / 2, -.145, (a[1] + b2[1]) / 2), (b2[0], -.14, b2[1])], .026, w, 3)
        elif k == "elephant": ball((.45, -.14, .26), .034, mat("eye", (.02, .02, .03), .3), 2); tube([(.20, -.14, .34), (.02, -.15, .30), (-.02, -.15, .06), (.12, -.15, -.08), (.24, -.14, .04)], .028, w, 3); inside.plate([(-.50, .16), (-.16, .16), (-.18, -.12), (-.48, -.12)], [], -.125, .02, mat("blanket", (.55, .02, .035) if j == 0 else (.03, .22, .12), .3, coat=.6), bv=.03)
        else:
            for t in range(9): a, r2 = q.uniform(0, 6.28), .30 * math.sqrt(q.random()); ball((cx + r2 * math.cos(a), -.135, cy + r2 * math.sin(a)), .036, M["gold"] if t % 2 else w, 2)
        for o in bpy.data.objects:
            if o.type in ("CURVE", "MESH") and o.parent is None: pass
        cam(1.95); s.render.filepath = f"{out}cookie-{i}-{j}.png"; bpy.ops.render.render(write_still=True)
if "all" not in sys.argv: sys.exit()
s = start(1100, 780, 72); P = mat("paper", (.82, .76, .66), .85, bump=.25, bscale=70, vary=.05); W, H = 1.0, .69
box((-W, 0, -H), (W, .03, H), P, .02)
def flap(pts, y, t=.012):
    vs = [(x, y, z) for x, z in pts] + [(x, y - t, z) for x, z in pts]; n = len(pts); o = mesh(vs, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], P); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); bevel(o, .005)
flap([(-W, -H), (-W, H), (-.06, 0), (-.06, -.03)], -.001); flap([(W, H), (W, -H), (.06, -.03), (.06, 0)], -.001); flap([(-W, -H), (W, -H), (.10, .05), (-.10, .05)], -.014); flap([(W, H), (-W, H), (-.09, -.10), (0, -.15), (.09, -.10)], -.030)
for a, b2 in (((-W - .01, .06), (W + .01, .06)), ((0, -H - .01), (0, H + .01))):
    L = math.hypot(b2[0] - a[0], b2[1] - a[1]); n = int(L / .052); A, Bb = V((a[0], -.062, a[1])), V((b2[0], -.062, b2[1]))
    for t in range(n): tube([A.lerp(Bb, t / n), A.lerp(Bb, (t + .5) / n) + V((0, -.004, 0)), A.lerp(Bb, (t + 1) / n)], .0135, mat("tw1", (.55, .02, .035), .8) if t % 2 else mat("tw2", (.90, .87, .80), .8), 3)
cam(2.06); s.render.filepath = out + "envelope.png"; bpy.ops.render.render(write_still=True)
