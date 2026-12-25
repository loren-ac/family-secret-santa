import os; os.makedirs("tex", exist_ok=True)
"""Painted textures: kilim, tartan, sunburst painting, globe lamp."""
from PIL import Image, ImageDraw, ImageFilter
import math, random
r = random.Random(5)
def kilim():
    W, H = 1200, 1500; im = Image.new("RGB", (W, H), (96, 22, 24)); d = ImageDraw.Draw(im); C = [(112, 24, 26), (22, 30, 58), (196, 106, 44), (214, 190, 150), (74, 20, 30), (58, 74, 92)]
    def dia(cx, cy, w, h, col, st=16):
        n = int(h / st)
        for i in range(-n, n + 1): k = 1 - abs(i) / (n + 1); x = round(w * k / st) * st; d.rectangle((cx - x, cy + i * st - st / 2, cx + x, cy + i * st + st / 2), fill=col)
    for j in range(-1, 7):
        for i in range(-1, 5):
            cx, cy = 300 * i + (150 if j % 2 else 0), 250 * j + 125; a = C[(i + j) % 3]
            dia(cx, cy, 168, 224, C[3]); dia(cx, cy, 150, 200, a); dia(cx, cy, 104, 140, C[(i * 2 + j) % 3 + 2]); dia(cx, cy, 70, 92, C[1 if a != C[1] else 0]); dia(cx, cy, 34, 44, C[2 if (i + j) % 2 else 3])
    for x0 in (0, W - 96):
        d.rectangle((x0, 0, x0 + 96, H), fill=(22, 26, 48))
        for y in range(0, H, 60): dia(x0 + 48, y + 30, 40, 28, C[(y // 60) % 2 * 2 + (0 if (y // 60) % 4 else 3)] if (y // 60) % 4 else C[3], 8)
    for y0 in (0, H - 70):
        d.rectangle((0, y0, W, y0 + 70), fill=(150, 44, 34))
        for x in range(0, W, 50): d.polygon([(x, y0 + 60), (x + 25, y0 + 10), (x + 50, y0 + 60)], fill=C[3] if (x // 50) % 2 else C[1])
    px = im.load()
    for y in range(H):
        s = 1 + .10 * math.sin(y * 1.57) + r.uniform(-.07, .07)
        for x in range(0, W): p = px[x, y]; q = s + (((x * 7919 + y * 104729) % 97) / 97 - .5) * .22; px[x, y] = tuple(max(0, min(255, int(c * q))) for c in p)
    im.save("tex/kilim.png")
def tartan():
    n = 512; im = Image.new("RGB", (n, n)); px = im.load(); S = [(0, 120, (16, 26, 66)), (120, 150, (10, 10, 16)), (150, 236, (14, 60, 40)), (236, 246, (196, 184, 150)), (246, 330, (14, 60, 40)), (330, 360, (10, 10, 16)), (360, 430, (16, 26, 66)), (430, 440, (150, 24, 36)), (440, 512, (16, 26, 66))]
    row = [next(c for a, b, c in S if a <= i < b) for i in range(n)]
    for y in range(n):
        for x in range(n): a, b = row[x], row[y]; w = (x + y) // 3 % 2; px[x, y] = a if w else b
    im.save("tex/tartan.png")
def sunburst():
    n = 1000; im = Image.new("RGB", (n, n), (106, 104, 118)); d = ImageDraw.Draw(im)
    for rad, w, cols, dens in ((400, 90, [(232, 176, 52), (240, 204, 104), (214, 140, 40)], 420), (318, 80, [(214, 104, 40), (232, 160, 60), (190, 72, 36)], 380), (240, 70, [(170, 52, 34), (206, 92, 44), (120, 40, 36)], 300), (170, 60, [(236, 214, 170), (214, 170, 110)], 200), (110, 50, [(120, 40, 34), (60, 44, 60)], 130)):
        for i in range(dens): a = r.uniform(0, 6.283); q = rad + r.uniform(-w / 2, w / 2); x, y = n / 2 + q * math.cos(a), n / 2 + q * math.sin(a); t = a + r.uniform(.6, 1.9); l = r.uniform(14, 34); d.line((x - l * math.cos(t), y - l * math.sin(t), x + l * math.cos(t), y + l * math.sin(t)), fill=r.choice(cols), width=r.randint(8, 18))
    for i in range(300): x, y = r.uniform(0, n), r.uniform(0, n); a = r.uniform(0, 6.28); l = r.uniform(8, 20); (d.line((x, y, x + l * math.cos(a), y + l * math.sin(a)), fill=(212, 206, 200), width=5) if math.hypot(x - n / 2, y - n / 2) > 400 else None)
    d.ellipse((n / 2 - 62, n / 2 - 62, n / 2 + 62, n / 2 + 62), fill=(24, 28, 44))
    for i in range(1, 5): d.line((i * n / 5, 0, i * n / 5, n), fill=(84, 82, 94), width=3); d.line((0, i * n / 5, n, i * n / 5), fill=(84, 82, 94), width=3)
    im.save("tex/sunburst.png")
def globe():
    W, H = 2000, 1000; im = Image.new("RGB", (W, H), (226, 170, 92)); d = ImageDraw.Draw(im); B = (46, 20, 12)
    d.rectangle((0, 0, W, 210), fill=(96, 48, 26)); d.rectangle((0, 210, W, 330), fill=(168, 38, 22)); d.rectangle((0, 326, W, 340), fill=B); d.rectangle((0, 800, W, H), fill=(150, 88, 42)); d.rectangle((0, 790, W, 802), fill=B)
    for k in range(4):
        x = 250 + k * 500; y = 600
        d.polygon([(x - 150, y - 20), (x - 60, y - 60), (x + 40, y - 56), (x + 80, y - 86), (x + 130, y - 96), (x + 176, y - 60), (x + 184, y - 34), (x + 150, y - 26), (x + 120, y - 30), (x + 96, y + 14), (x + 90, y + 50), (x + 84, y + 170), (x + 62, y + 170), (x + 56, y + 60), (x - 70, y + 56), (x - 92, y + 170), (x - 116, y + 170), (x - 126, y + 50), (x - 156, y + 20)], fill=B)
        for s in (-1, 1):
            c = x + 128 + s * 10; d.polygon([(c, y - 92), (c + s * 40, y - 150), (c + s * 118, y - 190), (c + s * 100, y - 158), (c + s * 142, y - 160), (c + s * 104, y - 132), (c + s * 134, y - 122), (c + s * 70, y - 108)], fill=B)
    im = im.filter(ImageFilter.GaussianBlur(1.5)); im.save("tex/globe.png")
def redkilim():
    """A deep red kilim with stepped, hooked diamonds."""
    W, H = 960, 1740; q = random.Random(9); R, N, O, I, B, T = (132, 18, 30), (26, 28, 58), (196, 92, 44), (218, 192, 150), (70, 14, 28), (52, 74, 92); im = Image.new("RGB", (W, H), R); d = ImageDraw.Draw(im); st = 12
    def dia(cx, cy, w, h, col, s=st):
        n = int(h / s)
        for i in range(-n, n + 1): x = round(w * (1 - abs(i) / (n + 1)) / s) * s; d.rectangle((cx - x, cy + i * s - s / 2, cx + x, cy + i * s + s / 2), fill=col)
    def cross(cx, cy, k, col):
        for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): d.rectangle((cx + a * k - k / 2, cy + b * k - k / 2, cx + a * k + k / 2, cy + b * k + k / 2), fill=col)
    for y in range(140, H - 100, 46):
        for x in range(130, W - 100, 46): cross(x + (23 if (y // 46) % 2 else 0), y, 7, (B, N, (150, 40, 40), O)[q.randrange(4)])
    for j in range(5):
        cy = 190 + j * 340
        for cx, k in ((W / 2, 1), (150, .62), (W - 150, .62)):
            yy = cy + (0 if k == 1 else 170)
            for w, h, c in ((276, 190, N), (252, 172, O), (222, 150, R), (190, 128, N), (160, 106, (150, 34, 34)), (118, 78, I), (100, 64, B), (62, 40, O), (28, 18, N)): dia(cx, yy, w * k, h * k, c)
            for sg in (-1, 1):
                for t in (.25, .5, .75): x, y = cx + sg * 276 * k * t, yy - 190 * k * (1 - t); d.rectangle((x - 5, y - 26, x + 5, y), fill=N); y = yy + 190 * k * (1 - t); d.rectangle((x - 5, y, x + 5, y + 26), fill=N)
    for x0 in (0, W - 84):
        d.rectangle((x0, 0, x0 + 84, H), fill=N); d.rectangle((x0 + 8, 0, x0 + 14, H), fill=O); d.rectangle((x0 + 70, 0, x0 + 76, H), fill=O)
        for i, y in enumerate(range(0, H, 58)): dia(x0 + 42, y + 29, 24, 22, (R, I, O, T)[i % 4], 6)
    for y0 in (0, H - 84):
        d.rectangle((0, y0, W, y0 + 84), fill=B)
        for i, x in enumerate(range(0, W, 48)): d.polygon([(x, y0 + 72), (x + 24, y0 + 12), (x + 48, y0 + 72)], fill=(I, O, N, R)[i % 4])
    px = im.load()
    for y in range(H):
        s = 1 + .10 * math.sin(y * 1.57) + q.uniform(-.09, .09)
        for x in range(W): p = px[x, y]; k = s + (((x * 7919 + y * 104729) % 97) / 97 - .5) * .24; px[x, y] = tuple(max(0, min(255, int(c * k * .86))) for c in p)
    im.save("tex/redkilim.png")
def screen():
    """The folding screen behind the tree: warm gold with winding branches."""
    W, H = 1500, 1300; q = random.Random(31); im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): t = y / H; d.line((0, y, W, y), fill=(int(196 - 40 * t), int(142 - 44 * t), int(78 - 34 * t)))
    def limb(x, y, a, w, n, turn):
        P = []; b = 0
        for i in range(n): b = b * .97 + q.uniform(-.012, .012); a += b * .12 + turn * math.sin(i / 60); P.append((x, y, w)); x += math.cos(a) * 3; y += math.sin(a) * 3; w *= .9972
        for k, col in ((1, (52, 35, 22)), (.80, (96, 70, 44)), (.52, (142, 108, 70)), (.22, (188, 154, 104))):
            for x, y, w in P: s0 = w * (1 - k) * .45; d.ellipse((x - w * k - s0, y - w * k, x + w * k - s0, y + w * k), fill=col)
        return P
    for x, a, w, tn in ((150, -1.35, 96, .006), (620, -1.8, 84, -.005), (980, -1.3, 104, .005), (1390, -1.75, 88, -.007)):
        P = limb(x, H + 60, a, w, 470, tn)
        for i, sg in ((110, 1), (190, -1), (270, 1), (350, -1)): X, Y, w1 = P[i]; Q = limb(X, Y, a + sg * q.uniform(.7, 1.1), w1 * .62, 230, -sg * .006); X, Y, w1 = Q[130]; limb(X, Y, a - sg * .3, w1 * .6, 150, sg * .006)
    im.filter(ImageFilter.GaussianBlur(1.2)).save("tex/screen.png")
def tv():
    """What's on TV: two foxes crossing a snowy wood by moonlight."""
    W, H = 1280, 720; im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): t = y / H; d.line((0, y, W, y), fill=(int(20 + 90 * t), int(60 + 130 * t), int(130 + 105 * t)))
    d.ellipse((900, 70, 1040, 210), fill=(226, 240, 255)); q = random.Random(8)
    for layer, (base, col, hh) in enumerate(((430, (74, 130, 190), 150), (500, (40, 86, 146), 230), (590, (16, 40, 84), 330))):
        d.polygon([(0, H), (0, base)] + [(x, base + 26 * math.sin(x / 170 + layer * 2)) for x in range(0, W + 40, 40)] + [(W, H)], fill=(int(190 - 14 * layer), int(216 - 8 * layer), 246))
        for i in range(15 - layer * 4):
            x = q.uniform(0, W) if layer < 2 else q.choice((q.uniform(-20, 330), q.uniform(930, W))); h = hh * q.uniform(.7, 1.2); y = base + 30 + 26 * math.sin(x / 170 + layer * 2)
            for k in range(5): w = h * .30 * (1 - k / 6); z = y - h * k / 5.4; d.polygon([(x - w, z), (x + w, z), (x, z - h * .34)], fill=col)
    for x, y, k in ((560, 640, 1.0), (720, 622, .82)):
        P = [(-70, -10), (-60, -44), (-20, -52), (34, -54), (52, -80), (60, -66), (78, -70), (76, -56), (102, -42), (76, -32), (58, -22), (50, 16), (40, 16), (36, -14), (-26, -14), (-34, 16), (-44, 16), (-46, -20), (-96, -8), (-130, -26), (-100, -40)]
        d.polygon([(x + a * k, y + b * k) for a, b in P], fill=(22, 34, 66))
    im = im.filter(ImageFilter.GaussianBlur(1.6)); im.save("tex/tv.png")
if __name__ == "__main__": tartan(); sunburst(); globe(); tv(); redkilim(); screen()
