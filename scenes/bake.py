"""Turn the finished renders into the website's pictures:  bake.py F- | t-"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys, json, os, glob, numpy as np, cv2
sys.path.insert(0, HERE); from dev import *
pre = sys.argv[1]; which = sys.argv[2:] or ["outside-tall", "outside-wide", "inside-tall", "inside-wide"]; OUT = HERE + "/../public/s1/"; os.makedirs(OUT, exist_ok=True)
SP = HERE + "/../spots.json"; spots = json.load(open(SP)) if os.path.exists(SP) else {}
def crisp(a, k=.35): b = a.astype(np.float32); return np.clip(b + (b - cv2.GaussianBlur(b, (0, 0), 1.1)) * k, 0, 255).astype(np.uint8)
half = lambda a: cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
def depth(z, near, far):
    z = np.nan_to_num(z.astype(np.float32), nan=1e6, posinf=1e6); h = 1 - np.clip(np.log(np.maximum(z, near) / near) / np.log(far / near), 0, 1); h = half(h.astype(np.float32)); k = max(3, h.shape[0] // 170) | 1; h = cv2.dilate(h, np.ones((k, k))); return (cv2.GaussianBlur(h, (0, 0), k * .9) * 255).astype(np.uint8)
for n in which:
    if not os.path.exists(D + pre + n + ".exr"): print("missing", n); continue
    G, z = load(pre + n); d = lambda a, b: np.clip(a.astype(np.int16) - b, 0, 255).astype(np.uint8)
    if n.startswith("outside"):
        ex = 1.32 if n.endswith("tall") else 1.24; g = {"fl": .85}
        for k in range(13): on = ["env", "fl"] + [f"w{i}" for i in range(1, k + 1)]; a = develop(G, on, ex, g, sat=1.14); save(crisp(a), f"{OUT}{n}-{k}.webp", 82); base = a if k == 0 else base
        save(half(d(develop(G, ["env", "fl"], ex, {"fl": 1.6}, sat=1.14), base)), f"{OUT}{n}-f.webp", 62); dz = depth(z, 5, 260)
    else:
        ex = 1.12; g = {"fire": .85, "tree": .92}; on = ["env", "lamp", "fire", "tree"]; base = develop(G, on, ex, g, sat=1.1); save(crisp(base), f"{OUT}{n}.webp", 84)
        save(half(d(develop(G, on, ex, {"fire": 1.6, "tree": .92}, sat=1.1), base)), f"{OUT}{n}-f.webp", 62); save(half(d(develop(G, on, ex, {"fire": .85, "tree": 1.5}, sat=1.1), base)), f"{OUT}{n}-t.webp", 62); dz = depth(z, 1.6, 8.2)
    cv2.imwrite(f"{OUT}{n}-d.webp", dz, [cv2.IMWRITE_WEBP_QUALITY, 78])
    raw = json.load(open(D + pre + n + ".json")); keep = {k: [round(x, 4) for x in v] for k, v in raw.items() if not k.startswith("glow")}
    if n.startswith("outside"): gl = sorted((v for k, v in raw.items() if k.startswith("glow") and 0 < v[0] < 1 and 0 < v[1] < 1), key=lambda v: v[2])[:26]; keep |= {f"glow{i}": [round(x, 4) for x in v] for i, v in enumerate(gl)}
    spots[n] = keep; print(n, "ok", sum(os.path.getsize(f) for f in glob.glob(OUT + n + "*")) // 1024, "KB")
json.dump(spots, open(SP, "w"))
for f in glob.glob(D + "props/*.png"): a = cv2.imread(f, cv2.IMREAD_UNCHANGED); cv2.imwrite(OUT + os.path.basename(f)[:-3] + "webp", a, [cv2.IMWRITE_WEBP_QUALITY, 86])
