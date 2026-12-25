"""Render a scene:  shoot.py outside|inside  wide|tall  percent samples [out]"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys, time, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, importlib, bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
which, shape, pct, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
out = sys.argv[5] if len(sys.argv) > 5 else HERE + f"/out/F-{which}-{shape}"
os.makedirs(os.path.dirname(out), exist_ok=True)
t = time.time(); s = kit.reset(); mod = importlib.import_module(which); mod.build(lite=pct < 30, shape=shape)
cams = importlib.import_module("cams"); cam = cams.setup(which, shape)
print("built", round(time.time() - t), "s", len(bpy.data.objects), "objects")
s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
c.max_bounces = 7; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 6; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
c.use_denoising = False
W, H = cams.SIZE[shape]; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, pct
if os.environ.get("CROP"): r0 = list(map(float, os.environ["CROP"].split(","))); s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = r0
s.render.use_persistent_data = False; s.render.threads_mode = "AUTO"
vl = s.view_layers[0]; vl.use_pass_z = True; vl.cycles.denoising_store_passes = True
groups = ["env"] + (["fl"] + [f"w{i}" for i in range(1, 13)] if which == "outside" else ["fire", "tree", "lamp"])
for g in groups: vl.lightgroups.add(name=g)
s.render.image_settings.media_type = "MULTI_LAYER_IMAGE"; s.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"; s.render.image_settings.color_depth = "16"; s.render.filepath = out + ".exr"
bpy.context.view_layer.update()
P = {k: list(world_to_camera_view(s, cam, Vector(v)))[:2] for k, v in {**mod.ANCHORS, **(getattr(mod, "ANCHORS_TALL", {}) if shape == "tall" else {})}.items()}
for i, o in enumerate(x for x in bpy.data.objects if x.type == "LIGHT" and x.lightgroup in ("fl", "env", "fire", "tree") and x.data.type == "POINT"):
    u = world_to_camera_view(s, cam, o.matrix_world.translation); P[f"glow{i}"] = [u.x, u.y, u.z]
json.dump(P, open(out + ".json", "w"))
t = time.time(); bpy.ops.render.render(write_still=True); print("rendered in", round(time.time() - t), "s")
