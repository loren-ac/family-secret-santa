"""Redraws the two scenes:  python3 drawing/build.py"""
import base64, io, os, random, re, struct, zlib
import outside, inside
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")
tidy = lambda s: re.sub(r"(?<=[ ,\"MLQqlhvHVmZ])(-?)0\.(\d)", r"\1.\2", s)
for name, m in (("outside", outside), ("inside", inside)):
    open(os.path.join(here, name + ".html"), "w").write(tidy(m.build()))
# paper grain: a small see-through tile of light and dark specks
r, n = random.Random(1), 128
rows = b"".join(b"\0" + bytes(sum(r.choices((0, 1, 2, 3), (62, 16, 16, 6))[0] << (6 - 2 * k) for k in range(4)) for _ in range(n // 4)) for _ in range(n))
chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", n, n, 2, 3, 0, 0, 0)) + chunk(b"PLTE", bytes((255, 255, 255, 255, 246, 226, 30, 24, 60, 30, 24, 60))) + chunk(b"tRNS", bytes((0, 20, 16, 30))) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")
open(os.path.join(here, "grain.txt"), "w").write("data:image/png;base64," + base64.b64encode(png).decode())
