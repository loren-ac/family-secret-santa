"""Small modelling kit on top of Blender's Python API."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
R = random.Random(7)
V = Vector

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o); return o

# ---------- materials ----------
def mat(name, color=(.8, .8, .8), rough=.6, metal=0, emit=None, power=0, sss=0, bump=0, bscale=20, vary=0, vscale=3, coat=0, stretch=None, trans=0, sheen=0, color2=None):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    I = p.inputs
    I["Base Color"].default_value = (*color, 1); I["Roughness"].default_value = rough; I["Metallic"].default_value = metal
    if sss: I["Subsurface Weight"].default_value = sss; I["Subsurface Scale"].default_value = .06; I["Subsurface Radius"].default_value = (1, .95, 1.1)
    if coat: I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .15
    if trans: I["Transmission Weight"].default_value = trans; I["IOR"].default_value = 1.35
    if sheen: I["Sheen Weight"].default_value = sheen; I["Sheen Roughness"].default_value = .4
    if emit: I["Emission Color"].default_value = (*emit, 1); I["Emission Strength"].default_value = power
    if bump or vary or color2:
        tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); l.new(tc.outputs["Object"], mp.inputs[0])
        if stretch: mp.inputs["Scale"].default_value = stretch
    if bump:
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = bscale; t.inputs["Detail"].default_value = 4
        b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .02
        l.new(mp.outputs[0], t.inputs["Vector"]); l.new(t.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], I["Normal"])
    if vary or color2:
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = vscale; t.inputs["Detail"].default_value = 5
        r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
        c2 = color2 or tuple(max(0, c * (1 - vary)) for c in color)
        e[0].position, e[1].position = .36, .64; e[0].color, e[1].color = (*c2, 1), (*color, 1)
        l.new(mp.outputs[0], t.inputs["Vector"]); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], I["Base Color"])
    return m

def emitter(name, color, power):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = power
    o = n.new("ShaderNodeOutputMaterial"); l.new(e.outputs[0], o.inputs[0]); return m

def brick(name, scale=1.0, colors=((.36, .12, .07), (.20, .065, .05)), mortar=(.36, .32, .28), bw=.5, rh=.22, coords="Object", rot=None):
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED"); p.inputs["Roughness"].default_value = .85
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); b = n.new("ShaderNodeTexBrick")
    if rot: mp.inputs["Rotation"].default_value = rot
    b.inputs["Color1"].default_value = (*colors[0], 1); b.inputs["Color2"].default_value = (*colors[1], 1); b.inputs["Mortar"].default_value = (*mortar, 1)
    b.inputs["Scale"].default_value = scale; b.inputs["Mortar Size"].default_value = .022; b.inputs["Brick Width"].default_value = bw; b.inputs["Row Height"].default_value = rh; b.inputs["Mortar Smooth"].default_value = .4
    t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 9; t.inputs["Detail"].default_value = 6
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "OVERLAY"; mx.inputs[0].default_value = .55
    bu = n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .8; bu.inputs["Distance"].default_value = .015; bu.invert = True
    l.new(tc.outputs[coords], mp.inputs[0]); l.new(mp.outputs[0], b.inputs["Vector"]); l.new(tc.outputs["Object"], t.inputs["Vector"])
    l.new(b.outputs["Color"], mx.inputs[6]); l.new(t.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], p.inputs["Base Color"])
    l.new(b.outputs["Fac"], bu.inputs["Height"]); l.new(bu.outputs[0], p.inputs["Normal"])
    return m

# ---------- shapes ----------
def obj(name, me, m=None, smooth=False, group=None):
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    if group: o.lightgroup = group
    return link(o)

def mesh(verts, faces, m, smooth=False, name="m", group=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate(); me.update()
    return obj(name, me, m, smooth, group)

def bevel(o, w=.02, seg=3):
    b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = seg; b.limit_method = "ANGLE"; b.harden_normals = False
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o

def box(a, b, m, bv=.015, rot=None, at=None, group=None):
    (x0, y0, z0), (x1, y1, z1) = a, b
    c = V(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); h = V(((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2))
    vs = [V((sx * h.x, sy * h.y, sz * h.z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(vs, f, m, group=group); o.location = c
    if rot: o.rotation_euler = rot
    if bv: bevel(o, min(bv, .45 * min(abs(h.x), abs(h.y), abs(h.z)) * 2))
    return o

def prism(profile, depth, m, bv=.02, axis="y", at=(0, 0, 0)):
    """Extrude a 2D outline (x,z) along y."""
    n = len(profile); vs = [(x, 0, z) for x, z in profile] + [(x, depth, z) for x, z in profile]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = mesh(vs, f, m); o.location = at
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if bv: bevel(o, bv)
    return o

def lathe(profile, m, at=(0, 0, 0), seg=32, scale=1, smooth=True, group=None):
    """Spin (radius, z) around z."""
    vs, f = [], []
    k = len(profile)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        vs += [(r * math.cos(a), r * math.sin(a), z) for r, z in profile]
    for i in range(seg):
        j = (i + 1) % seg
        for q in range(k - 1): f.append((i * k + q, j * k + q, j * k + q + 1, i * k + q + 1))
    o = mesh(vs, f, m, smooth, group=group); o.location = at; o.scale = (scale,) * 3
    return o

def ball(at, r, m, sub=3, group=None, noise_amt=0, seed=0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    if noise_amt:
        for v in bm.verts: v.co *= 1 + noise_amt * noise.noise(v.co * 1.8 + V((seed, seed * 2, 0)))
    me = bpy.data.meshes.new("ball"); bm.to_mesh(me); bm.free()
    o = obj("ball", me, m, True, group); o.location = at; o.scale = r if hasattr(r, "__len__") else (r,) * 3
    return o

def tube(pts, r, m, res=3, cyc=False, group=None, order=3):
    """Smooth tube through points; r is one radius or one per point."""
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = res; cu.use_fill_caps = True; cu.resolution_u = 6
    s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        s.points[i].co = (*p, 1); s.points[i].radius = r[i] if hasattr(r, "__len__") else r
    s.use_endpoint_u = True; s.order_u = min(order, len(pts)); s.use_cyclic_u = cyc
    o = bpy.data.objects.new("tube", cu); cu.materials.append(m)
    if group: o.lightgroup = group
    return link(o)

def copy(o, at, rot=0, s=1):
    c = bpy.data.objects.new(o.name, o.data)
    for md in o.modifiers:
        n = c.modifiers.new(md.name, md.type)
        for p in md.bl_rna.properties:
            if not p.is_readonly:
                try: setattr(n, p.identifier, getattr(md, p.identifier))
                except Exception: pass
    c.location = at; c.rotation_euler = rot if hasattr(rot, "__len__") else (0, 0, rot); c.scale = s if hasattr(s, "__len__") else (s,) * 3
    return link(c)

def group_empty(objs, at=(0, 0, 0), rot=0, s=1):
    e = bpy.data.objects.new("grp", None); link(e)
    for o in objs: o.parent = e
    e.location = at; e.rotation_euler = rot if hasattr(rot, "__len__") else (0, 0, rot); e.scale = (s,) * 3
    return e

class Build:
    """Collects many small faces into one mesh."""
    def __init__(s): s.v, s.f = [], []
    def quad(s, a, b, c, d):
        n = len(s.v); s.v += [a, b, c, d]; s.f.append((n, n + 1, n + 2, n + 3))
    def tri(s, a, b, c):
        n = len(s.v); s.v += [a, b, c]; s.f.append((n, n + 1, n + 2))
    def box(s, a, b):
        (x0, y0, z0), (x1, y1, z1) = a, b; n = len(s.v)
        s.v += [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        s.f += [tuple(n + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    def done(s, m, smooth=False, name="b"): return mesh(s.v, s.f, m, smooth, name)

# ---------- snow ----------
def fbm(x, y, z=0, o=4):
    return noise.fractal(V((x, y, z)), 1.0, 2.0, o)

def snow_on(p00, p10, p11, p01, t, m, over=.12, lump=.35, seed=0, res=.09):
    """A rounded blanket of snow over the slab p00-p10 (eave) to p01-p11 (ridge)."""
    p00, p10, p11, p01 = map(V, (p00, p10, p11, p01))
    u = (p10 - p00).normalized(); w = (p01 - p00).normalized(); nrm = u.cross(w).normalized()
    if nrm.z < 0: nrm = -nrm
    p00, p10, p11, p01 = p00 - u * over - w * over, p10 + u * over - w * over, p11 + u * over, p01 - u * over
    lu, lw = max((p10 - p00).length, (p11 - p01).length), ((p01 - p00).length + (p11 - p10).length) / 2
    nu, nw = max(8, int(lu / res)), max(6, int(lw / res)); rad = t * 1.15
    vs, f = [], []
    for j in range(nw + 1):
        for i in range(nu + 1):
            a, b = i / nu, j / nw
            p = p00.lerp(p10, a).lerp(p01.lerp(p11, a), b)
            d = min(a * lu, (1 - a) * lu, b * lw, 1e9)
            e = min(1, d / rad); prof = math.sqrt(max(0, 1 - (1 - e) ** 2))
            wob = fbm(p.x * 1.1 + seed, p.y * 1.1, p.z) * lump
            edge = -w * (max(0, 1 - b * lw / .35) * (.07 + .11 * noise.noise(V((p.x * 1.7 + seed, p.y * 1.7, seed)))))
            q = p + nrm * (t * prof * (1 + wob)) + edge
            if j == 0: q = q - nrm * .03
            vs.append(q)
    for j in range(nw):
        for i in range(nu):
            k = j * (nu + 1) + i; f.append((k, k + 1, k + nu + 2, k + nu + 1))
    n0 = len(vs)
    vs += [p00 - nrm * .02, p10 - nrm * .02, p11 - nrm * .02, p01 - nrm * .02]
    o = mesh(vs, f, m, True, "snow")
    return o

def cap(at, sx, sy, t, m, seed=0):
    """A little cushion of snow."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    for v in bm.verts:
        k = 1 + .16 * noise.noise(v.co * 1.7 + V((seed * 3.1, 0, 0)))
        v.co = V((v.co.x * sx * k, v.co.y * sy * k, max(-.12, v.co.z) * t * k))
    me = bpy.data.meshes.new("cap"); bm.to_mesh(me); bm.free()
    o = obj("cap", me, m, True); o.location = at; return o

# ---------- trees ----------
def conifer(h, r, green, snow, trunk, seed=0, whorls=15, snowy=.5):
    """Layered drooping boughs with needles, snow resting on top. Returns one object with three materials."""
    q = random.Random(seed); vs, fs, mi = [], [], []
    def quad(a, b, c, d, m): n = len(vs); vs.extend((a, b, c, d)); fs.append((n, n + 1, n + 2, n + 3)); mi.append(m)
    for s in range(7):
        a, b = 2 * math.pi * s / 7, 2 * math.pi * (s + 1) / 7
        quad(V((math.cos(a) * h * .022, math.sin(a) * h * .022, 0)), V((math.cos(b) * h * .022, math.sin(b) * h * .022, 0)), V((0, 0, h * .9)), V((0, 0, h * .9)), 2)
    for w in range(whorls):
        t = w / (whorls - 1); z = h * (.07 + .9 * t ** .92); L = r * (1 - t) ** .82 * q.uniform(.9, 1.1) + h * .018
        nb = int(7 + 7 * (1 - t))
        for k in range(nb):
            a = 2 * math.pi * (k + q.uniform(-.3, .3)) / nb + w * 1.3
            d = V((math.cos(a), math.sin(a), 0)); side = V((-d.y, d.x, 0)); l = L * q.uniform(.82, 1.12)
            steps = max(4, int(l / (h * .03)))
            for s in range(steps):
                u0, u1 = s / steps, (s + 1.25) / steps
                pos = lambda u: V((0, 0, z)) + d * (l * u) + V((0, 0, -l * (.28 * u + .16 * u * u) + (l * .14 * max(0, u - .7))))
                wd = l * .34 * (1 - u0) ** .7 * (.35 + min(1, u0 * 3)) * .9 + h * .006
                a0, a1 = pos(u0), pos(u1)
                for sg in (-1, 1):
                    tip = a1 + side * sg * wd * q.uniform(.8, 1.2) + V((0, 0, -wd * q.uniform(.2, .45))) + d * wd * .45
                    quad(a0, a1, tip + d * .02 * l, tip - d * wd * .28, 0)
                    tip2 = a0 + side * sg * wd * .8 * q.uniform(.7, 1.1) + V((0, 0, -wd * q.uniform(.45, .8))) + d * wd * .3
                    quad(a0, a0.lerp(a1, .6), tip2 + d * .03 * l, tip2 - d * wd * .2, 0)
            if q.random() < snowy + .25:
                k0 = q.uniform(.3, .5); m0 = 6
                for sg in range(2):
                    c = V((0, 0, z)) + d * (l * (k0 + sg * .3)); uu = k0 + sg * .3
                    c.z += -l * (.28 * uu + .16 * uu * uu) + (l * .14 * max(0, uu - .7)) + h * .004
                    ra, rb = l * .23 * (1.1 - sg * .25), l * .16 * (1.1 - sg * .25)
                    n = len(vs); vs.append(c + V((0, 0, rb * .42)))
                    ring = [c + d * math.cos(x) * ra + side * math.sin(x) * rb * q.uniform(.8, 1.2) + V((0, 0, -.02 * l - .3 * ra * max(0, math.cos(x)))) for x in [2 * math.pi * y / m0 for y in range(m0)]]
                    mid = [c + (p - c) * .72 + V((0, 0, rb * .3)) for p in ring]
                    vs.extend(mid); vs.extend(ring)
                    for y in range(m0):
                        y2 = (y + 1) % m0
                        fs.append((n, n + 1 + y, n + 1 + y2)); mi.append(1)
                        fs.append((n + 1 + y, n + 1 + m0 + y, n + 1 + m0 + y2, n + 1 + y2)); mi.append(1)
    o = mesh(vs, fs, green, False, "conifer"); o.data.materials.append(snow); o.data.materials.append(trunk)
    o.data.polygons.foreach_set("material_index", mi); o.data.polygons.foreach_set("use_smooth", [x == 1 for x in mi])
    return o

def bare_tree(h, bark, snow, seed=0, depth=7, spread=.5, r0=None, lean=(0, 0), snowy=True, tips=None, up=.12, ratio=(.68, .86), trunk=.26):
    q = random.Random(seed); r0 = r0 or h * .02
    cu = bpy.data.curves.new("tree", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 2; cu.resolution_u = 3
    sc = bpy.data.curves.new("treesnow", "CURVE"); sc.dimensions = "3D"; sc.bevel_depth = 1; sc.bevel_resolution = 1; sc.resolution_u = 3
    def spl(c, pts, rs):
        s = c.splines.new("NURBS"); s.points.add(len(pts) - 1); s.order_u = 3; s.use_endpoint_u = True
        for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = rs[i]
    def go(p, d, l, r, k):
        mid = p + d * l * .5 + V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-.5, .5))) * l * .09
        e = p + d * l + V((q.uniform(-1, 1), q.uniform(-1, 1), 0)) * l * .06
        spl(cu, [p, mid, e], [r, r * .86, r * .72])
        if snowy and abs(d.z) < .82 and k < depth and r < h * .012:
            o = V((0, 0, r * .75)); spl(sc, [p + o, mid + o, e + o], [r * .62, r * .7, r * .5])
        if k == 0 or r < h * .00035:
            if tips is not None: tips.append(e)
            return
        if tips is not None and k <= 2: tips.append(e)
        for i in range(2 if q.random() < .62 else 3):
            a = q.uniform(0, 2 * math.pi); s = q.uniform(.5, 1.1) * spread * (.55 if i == 0 else 1.15)
            t = d.orthogonal().normalized(); t.rotate(Matrix.Rotation(a, 3, d))
            nd = (d + t * s + V((0, 0, up))).normalized()
            go(e, nd, l * q.uniform(*ratio), r * (.76 if i == 0 else .58), k - 1)
    go(V((0, 0, 0)), V((lean[0], lean[1], 1)).normalized(), h * trunk, r0, depth)
    a = bpy.data.objects.new("tree", cu); cu.materials.append(bark); link(a)
    if not snowy: return [a]
    b = bpy.data.objects.new("treesnow", sc); sc.materials.append(snow); link(b)
    return [a, b]

# ---------- lights ----------
def point(at, color, power, r=.05, group=None):
    d = bpy.data.lights.new("p", "POINT"); d.color = color; d.energy = power; d.shadow_soft_size = r
    o = bpy.data.objects.new("p", d); o.location = at
    if group: o.lightgroup = group
    return link(o)

def area(at, look, color, power, sx, sy, group=None, spread=None):
    d = bpy.data.lights.new("a", "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = sx, sy; d.color = color; d.energy = power
    if spread: d.spread = spread
    o = bpy.data.objects.new("a", d); o.location = at; o.rotation_euler = (V(look) - V(at)).to_track_quat("-Z", "Y").to_euler()
    if group: o.lightgroup = group
    o.visible_camera = False
    return link(o)

def sun(direction, color, power, angle=.3, group=None):
    d = bpy.data.lights.new("s", "SUN"); d.color = color; d.energy = power; d.angle = angle
    o = bpy.data.objects.new("s", d); o.rotation_euler = V(direction).to_track_quat("-Z", "Y").to_euler()
    if group: o.lightgroup = group
    return link(o)

def camera(at, look, lens=35, focus=None, fstop=2.8, sensor=36, shift=(0, 0)):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.sensor_width = sensor; c.sensor_fit = "HORIZONTAL"; c.clip_end = 2000; c.shift_x, c.shift_y = shift
    o = bpy.data.objects.new("cam", c); o.location = at; o.rotation_euler = (V(look) - V(at)).to_track_quat("-Z", "Y").to_euler()
    if focus: c.dof.use_dof = True; c.dof.focus_distance = (V(focus) - V(at)).length; c.dof.aperture_fstop = fstop
    link(o); bpy.context.scene.camera = o
    return o
