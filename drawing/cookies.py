from lib import *
# Iced sugar cookies, drawn once and reused. Each sits in a box from -50 to 50. Icing takes the text color.
def star(n, a, b, rot=0):
    return "M" + "L".join(f"{f((a if i%2==0 else b)*math.sin(rot+math.pi*i/n))} {f(-(a if i%2==0 else b)*math.cos(rot+math.pi*i/n))}" for i in range(2 * n)) + "Z"
W = 'stroke="#fff" stroke-linecap="round" stroke-linejoin="round" fill="none"'
def dots(pts, c, w=5): return f'<path d="{"".join(f"M{x} {y}h.01" for x, y in pts)}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
SH = {
 "star": (f'<path d="{star(5,40,20)}"/>', f'<path d="{star(5,31,15)}" {W} stroke-width="2.6"/>' + dots([(0,0),(0,-17),(15,-5),(-15,-5),(9,13),(-9,13)], "#ffd36e", 5.5)),
 "tree": ('<path d="M0-42 18-16H10L27 10H16L32 34H7V43H-7V34H-32L-16 10H-27L-10-16H-18Z"/>', f'<path d="M-9-17Q2-10 13-21M-17 9Q0 18 19 3M-22 32Q2 40 24 27" {W} stroke-width="3.4"/>' + dots([(0,-30),(-6,-4),(8,-3),(-11,23),(3,24),(15,18)], "#ffd36e", 5.5) + dots([(1,-14),(-2,12),(-4,31)], "#c23246", 5)),
 "bell": ('<path d="M0-40Q22-38 23-10Q24 12 36 24H-36Q-24 12-23-10Q-22-38 0-40Z"/><circle cy="31" r="8"/>', f'<path d="M-29 18H29M-21-6Q-10 3 0-6T21-6" {W} stroke-width="3.2"/>' + dots([(-12,-20),(0,-24),(12,-20)], "#fff", 5) + dots([(0,31)], "#ffd36e", 10)),
 "mitten": ('<path d="M-14 34V2Q-20-34 6-36Q30-35 25-2V34Z"/><path d="M-12 14Q-34 8-32-8Q-24-16-14-4Z"/>', f'<path d="M-14 26H25M-14 33H25" {W} stroke-width="4.4"/><path d="M6-20V6M-5-13 17-1M17-13-5-1" {W} stroke-width="2.8"/>'),
 "heart": ('<path d="M0 36Q-42 8-37-16Q-30-38-10-31Q-2-28 0-19Q2-28 10-31Q30-38 37-16Q42 8 0 36Z"/>', f'<path d="M0 26Q-31 4-28-14Q-23-28-10-22Q-3-18 0-8Q3-18 10-22Q23-28 28-14Q31 4 0 26Z" {W} stroke-width="2.8" stroke-dasharray=".1 6.5"/>'),
 "barn": ('<path d="M-31 36V-6L-24-24 0-40 24-24 31-6V36Z"/>', f'<path d="M-31-6-24-24 0-40 24-24 31-6" {W} stroke-width="5"/><path d="M-13 36V8H13V36ZM-13 8 13 36M13 8-13 36" {W} stroke-width="3.2"/><path d="M-6-20H6V-8H-6Z" {W} stroke-width="2.6"/>'),
 "elephant": ('<path d="M-36 32V6Q-36-22-10-22Q0-34 12-32Q26-28 26-12Q33-14 34-26Q34-34 40-34Q44-26 42-14Q38 4 24 4Q22 12 18 14V32H6V16H-14V32Z"/>', f'<path d="M4-21Q-6-10 0 4Q12 9 16-4Q16-18 4-21Z" {W} stroke-width="2.8"/>' + dots([(20,-14)], "#3b2b45", 4.4) + '<path d="M-30-4Q-20 6-10-2V8Q-20 14-32 7Z" fill="#c23246"/>' + dots([(-26,3),(-17,5)], "#ffd36e", 3.4)),
}
ORDER = list(SH)
def symbols():
    s = ""
    for i, k in enumerate(ORDER):
        a, d = SH[k]
        s += (f'<symbol id="ck{i}" viewBox="-50 -50 100 100"><g fill="#a5642c" stroke="#a5642c" stroke-width="13" stroke-linejoin="round" transform="translate(1 3)">{a}</g>'
              f'<g fill="#dfa35a" stroke="#dfa35a" stroke-width="12" stroke-linejoin="round">{a}</g><g fill="currentColor" stroke="currentColor" stroke-width="2.5" stroke-linejoin="round">{a}</g>{d}</symbol>')
    return s
def use(i, x, y, size, color, rot=0):
    return f'<use href="#ck{i}" x="{f(-size/2)}" y="{f(-size/2)}" width="{size}" height="{size}" color="{color}" transform="translate({f(x)} {f(y)}) rotate({rot})"/>'
