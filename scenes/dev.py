"""Develop a render: denoise each light separately, mix, add glow, tone-map."""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys, os, glob, ctypes as C, numpy as np, cv2, OpenEXR
D = HERE + "/out/"
lib = os.path.join(os.path.dirname(__import__("bpy").__file__), "lib/libOpenImageDenoise.so.2")
for x in glob.glob(os.path.dirname(lib) + "/libtbb.so*"):
    try: C.CDLL(x, C.RTLD_GLOBAL)
    except OSError: pass
O = C.CDLL(lib); vp = C.c_void_p
for n, a, r in (("oidnNewDevice", [C.c_int], vp), ("oidnCommitDevice", [vp], None), ("oidnNewFilter", [vp, C.c_char_p], vp), ("oidnSetSharedFilterImage", [vp, C.c_char_p, vp, C.c_int] + [C.c_size_t] * 5, None), ("oidnSetFilterBool", [vp, C.c_char_p, C.c_bool], None), ("oidnCommitFilter", [vp], None), ("oidnExecuteFilter", [vp], None), ("oidnGetDeviceError", [vp, C.POINTER(C.c_char_p)], C.c_int), ("oidnReleaseFilter", [vp], None)):
    f = getattr(O, n); f.argtypes, f.restype = a, r
dv = O.oidnNewDevice(0); O.oidnCommitDevice(dv)
def denoise(c, alb, nrm):
    h, w = c.shape[:2]; c, alb, nrm = (np.ascontiguousarray(x, np.float32) for x in (c, alb, nrm)); out = np.zeros_like(c); f = O.oidnNewFilter(dv, b"RT")
    for n, x in ((b"color", c), (b"albedo", alb), (b"normal", nrm), (b"output", out)): O.oidnSetSharedFilterImage(f, n, x.ctypes.data, 3, w, h, 0, 0, 0)
    O.oidnSetFilterBool(f, b"hdr", True); O.oidnCommitFilter(f); O.oidnExecuteFilter(f); e = C.c_char_p()
    if O.oidnGetDeviceError(dv, C.byref(e)): print("denoise:", e.value)
    O.oidnReleaseFilter(f); return out

def load(name):
    ch = {}
    for p in OpenEXR.File(D + name + ".exr", separate_channels=False).parts:
        for k, c in p.channels.items(): ch[k.replace("ViewLayer.", "")] = c.pixels
    alb = np.nan_to_num(ch["Denoising Albedo"].astype(np.float32)); nrm = np.nan_to_num(np.dstack([ch["Denoising Normal." + a] for a in "XYZ"]).astype(np.float32))
    G = {k[9:]: denoise(np.nan_to_num(v[..., :3].astype(np.float32), posinf=100), alb, nrm) for k, v in ch.items() if k.startswith("Combined_")}
    return G, ch["Depth.Z"]

def glow(img, amt=.09, thr=1.1):
    h, w = img.shape[:2]; b = np.clip(img - thr, 0, 40); tot = np.zeros_like(img)
    for s, k in ((.0035, .5), (.011, .3), (.035, .16), (.09, .08)):
        d = max(1, int(s * w / 3)); sm = cv2.resize(b, (max(8, w // d), max(8, h // d)), interpolation=cv2.INTER_AREA); sm = cv2.GaussianBlur(sm, (0, 0), s * w / d); tot += k * cv2.resize(sm, (w, h), interpolation=cv2.INTER_CUBIC)
    return img + tot * amt * 10

def film(x, exposure=1.0, sat=1.12):
    """Filmic curve on a slightly mixed RGB, so bright ambers roll to cream instead of clipping."""
    x = np.maximum(x, 0) * exposure
    m = np.array([[.88, .09, .03], [.05, .90, .05], [.03, .10, .87]], np.float32); x = x @ m.T
    a, b, c, d, e = 2.51, .03, 2.43, .59, .14; x = x * .62; y = np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)
    l = y @ np.array([.2126, .7152, .0722], np.float32); y = np.clip(l[..., None] + (y - l[..., None]) * sat, 0, 1)
    return np.where(y <= .0031308, 12.92 * y, 1.055 * np.power(np.maximum(y, 1e-6), 1 / 2.4) - .055)

def develop(G, on, exposure=1.0, gains=None, vig=.22, sat=1.12, g=.09):
    gains = gains or {}; img = sum(G[k] * gains.get(k, 1) for k in on); img = glow(img, g); h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = ((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2; img = img * (1 - vig * r)[..., None]
    y = film(img, exposure, sat); rng = np.random.default_rng(1); y = y + rng.normal(0, .5 / 255, y.shape); return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)
def save(a, p, q=90): cv2.imwrite(p, a[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY if p.endswith("webp") else cv2.IMWRITE_JPEG_QUALITY, q] if not p.endswith("png") else [])
if __name__ == "__main__":
    name = sys.argv[1]; ex = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; G, z = load(name)
    for n in map(int, sys.argv[2].split(",")):
        on = ["env", "fl"] + [f"w{i}" for i in range(1, n + 1)] if "env" in G and "w1" in G else list(G)
        save(develop(G, on, ex), f"{D}{name}-{n}.png")
