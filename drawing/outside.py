from lib import *
WALL, LAP, TRIM, SNOW, SHADE = "#d9dbf0", "#b3b7da", "#f4f4fd", "#eef1fc", "#a9b3dc"
W = []   # windows, in the order they light up: (draw order handled by data-w)

def window(n, x, y, w, h, cols=3, rows=4, trim=5, sash=True, big=False):
    """A window that is dark until its turn, then glows."""
    s = rect(x - trim, y - trim, w + 2 * trim, h + 2 * trim, TRIM, .6)
    s += rect(x - trim - 2, y + h + trim - 2, w + 2 * trim + 4, 4, "#c3c8e6", .4)
    s += rect(x, y, w, h, "#2c3160", .4) + poly([(x + w * .15, y + h), (x + w * .6, y), (x + w * .9, y), (x + w * .45, y + h)], "#48508a", .3, extra='opacity=".6"')
    g = rect(x, y, w, h, "url(#lamp)", .3)
    if big:
        g += rect(x + w * .1, y + h * .56, w * .5, h * .3, "#b5642f", .5, 'opacity=".55"') + rect(x + w * .55, y + h * .4, w * .3, h * .46, "#8d4a2c", .5, 'opacity=".5"')
    m = ""
    if cols > 1: m += "".join(f"M{f(x+w*i/cols)} {f(y)}v{f(h)}" for i in range(1, cols))
    if rows > 1: m += "".join(f"M{f(x)} {f(y+h*i/rows)}h{f(w)}" for i in range(1, rows))
    s += f'<g class="lit" data-w="{n}"><circle cx="{f(x+w/2)}" cy="{f(y+h/2)}" r="{f(max(w,h)*1.25)}" fill="url(#glow)"/>{g}</g>'
    if m: s += f'<path d="{m}" stroke="{TRIM}" stroke-width="1.6" fill="none"/>'
    if sash: s += f'<path d="M{f(x)} {f(y+h/2)}h{f(w)}" stroke="{TRIM}" stroke-width="3" fill="none"/>'
    return s

def laps(x, y, w, h, gap=6.5):
    d = ""
    yy = y + gap
    while yy < y + h - 1:
        d += f"M{f(x)} {f(yy+R.uniform(-.4,.4))}h{f(w)}"
        yy += gap
    return f'<path d="{d}" stroke="{LAP}" stroke-width="1.1" fill="none"/>'

def urn(x, y, k=1.0, plant=True):
    s = f'<g transform="translate({f(x)} {f(y)}) scale({k})">'
    s += '<path d="M-13 0V-6H-10V-20H-13V-25H13V-20H10V-6H13V0Z" fill="#5d4055"/><path d="M-4-25-6-31Q-19-34-19-45H-23V-50H23V-45H19Q19-34 6-31L4-25Z" fill="#6d4a5b"/><path d="M-23-49Q0-60 23-49" fill="none" stroke="#eef1fc" stroke-width="6" stroke-linecap="round"/>'
    if plant:
        s += '<path d="' + "".join(f"M0-50Q{f(a*10)} {-70} {f(a*24)} {f(-82+abs(a)*18)}" for a in (-1, -.7, -.4, -.12, .15, .42, .72, 1)) + '" stroke="#33405f" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    return s + "</g>"

def sky():
    s = '<rect width="1600" height="700" fill="url(#sky)"/>'
    st = "".join(f"M{f(R.uniform(0,1600))} {f(R.uniform(6,215)**1.0)}h.01" for _ in range(120))
    s += f'<path d="{st}" stroke="#fff3df" stroke-width="2" stroke-linecap="round" opacity=".7"/>'
    s += "".join(f'<path d="M{x} {y-6}v12M{x-6} {y}h12" stroke="#fff3df" stroke-width="1.5" stroke-linecap="round" opacity=".9"/>' for x, y in ((612, 36), (1022, 60), (240, 84), (1420, 50), (560, 196)))
    s += '<path d="M330 88a38 38 0 1 0 34 56a32 32 0 0 1-34-56Z" fill="#fff0d2"/>'
    # the pink evening clouds
    for col, op, n, y0, y1 in (("#6c5a9c", .55, 16, 225, 330), ("#f3a0b4", .6, 26, 268, 372), ("#ffc6b8", .6, 16, 320, 384)):
        s += f'<g fill="{col}" opacity="{op}">'
        for _ in range(n):
            x, y, w = R.uniform(-40, 1600), R.uniform(y0, y1), R.uniform(60, 190)
            s += f'<path d="M{f(x)} {f(y)}q{f(w*.12)} {f(-R.uniform(8,16))} {f(w*.3)} {f(-6)}q{f(w*.14)} {f(-R.uniform(8,18))} {f(w*.32)} 0q{f(w*.2)} {f(-R.uniform(2,8))} {f(w*.38)} 8q{f(-w*.5)} {f(R.uniform(5,11))} {f(-w)} 0Z"/>'
        s += "</g>"
    return s

def hump(x):  # the hill with the evergreen cap
    k = math.exp(-(abs(x - 588) / 150) ** 2) if x < 588 else math.exp(-(abs(x - 588) / 210) ** 1.7)
    return 414 - 140 * k + 3 * math.sin(x / 19)

def hills():
    s = ridge((0, 1600), lambda x: 352 - 22 * math.sin(x / 210 + 1) - 14 * math.sin(x / 90), 470, "#8a76a8", 1.5, 14)
    s += ridge((0, 1600), lambda x: 372 - 26 * math.exp(-((x - 330) / 260) ** 2) - 10 * math.sin(x / 120) + 4, 480, "#5b4f86", 1.5, 9, 4)
    s += ridge((300, 980), lambda x: hump(x), 424, "#30376a", 1, 7, 8)
    s += strokes(60, (500, 300, 760, 372), 16, 3, "#46508a", .8)
    s += '<path d="M562 298q9-9 19-3l5 8-9 7-14-2ZM604 304l14-5 9 9-10 8-13-3Z" fill="#d9c4cf"/><path d="M566 306l12-4M608 311l12-4" stroke="#a996b8" stroke-width="2"/>'
    s += strokes(90, (0, 374, 1600, 410), 26, 3, "#6f6299", .5)
    return s

def woods():
    s = ""
    d = "".join(f"M{f(x)} 424v{f(-R.uniform(18,44))}m0 12l{f(R.uniform(-9,-3))} -10m9 4l{f(R.uniform(3,8))} -9" for x in sorted(R.uniform(0, 1600) for _ in range(150)))
    s += f'<path d="{d}" stroke="#4a3f70" stroke-width="1.8" fill="none" opacity=".85"/>'
    for x in sorted([R.uniform(-10, 520) for _ in range(20)] + [R.uniform(1090, 1610) for _ in range(20)] + [R.uniform(560, 700) for _ in range(5)]):
        h = R.uniform(36, 70)
        s += conifer(x, 428, h, h * .62, "#222b56", "#38457a", "#7d88bd", 5)
    return s

def fields():
    s = '<path d="M0 424Q400 412 800 420T1600 416V700H0Z" fill="url(#field)"/>'
    s += strokes(90, (0, 432, 1600, 500), 90, 2.4, "#eef1fc", .55) + strokes(70, (0, 436, 1600, 520), 70, 2.2, "#8590c6", .5)
    s += '<path d="M0 505Q300 480 560 497T1000 520T1600 500V700H0Z" fill="url(#yard)"/>'
    return s

def timber_barn():
    s = poly([(258, 442), (330, 404), (402, 442), (402, 492), (258, 492)], "#50384a", .8)
    s += f'<path d="{"".join(f"M{x} {f(442-abs(1-abs(x-330)/72)*36)}V492" for x in range(264, 400, 9))}" stroke="#3a2839" stroke-width="1.6" fill="none"/>'
    s += poly([(330, 398), (412, 442), (520, 442), (440, 398)], SNOW, .8) + poly([(402, 442), (512, 442), (512, 486), (402, 490)], "#64485a", .8)
    s += line([(250, 446), (330, 401), (410, 446)], "#2f7a63", 5) + snowcap([(250, 444), (330, 398), (411, 443)], 7, SNOW)
    s += line([(411, 445), (518, 445)], "#2f7a63", 4)
    s += window(11, 312, 456, 36, 34, 4, 3, 3, False)
    return s

def red_barn():
    # gambrel barn with the white X doors
    X, B = 572, 520
    body = [(X - 50, B), (X - 50, 446), (X - 38, 412), (X, 384), (X + 38, 412), (X + 50, 446), (X + 50, B)]
    s = poly(body, "#84293a", .8)
    s += f'<path d="{"".join(f"M{X-49} {y}h98" for y in range(452, B, 7))}{"".join(f"M{X-44+int((446-y)*.33)} {y}h{88-int((446-y)*.66)}" for y in range(418, 446, 7))}" stroke="#6b1f31" stroke-width="1.4" fill="none"/>'
    # loft doors
    s += rect(X - 20, 414, 40, 32, TRIM, .5)
    s += f'<g class="lit" data-w="9"><circle cx="{X}" cy="430" r="46" fill="url(#glow)"/></g>'
    for k in (-1, 0):
        x = X + k * 18 + (0 if k else 1)
        s += rect(x, 417, 17, 26, "#7a2033", .3) + f'<g class="lit" data-w="9">{rect(x, 417, 17, 26, "url(#lamp)", .3)}</g>'
        s += f'<path d="M{x} 417l17 26M{x+17} 417l-17 26" stroke="{TRIM}" stroke-width="3" fill="none"/>'
    s += f'<path d="M{X-20} 414h40v32h-40Z" fill="none" stroke="{TRIM}" stroke-width="3"/>'
    s += window(10, X - 32, 466, 64, 40, 4, 3, 4, False)
    s += snowcap([(X - 56, 450), (X - 41, 410), (X, 380), (X + 41, 410), (X + 56, 450)], 10, SNOW, 12)
    s += snowcap([(X - 52, B + 2), (X + 52, B + 2)], 7, SNOW)
    return s

def elephant():
    # the white elephant, almost lost against the snow behind the barn
    return ('<g id="ele" role="button" tabindex="0" aria-label="A white elephant"><rect x="606" y="462" width="64" height="62" fill="#fff" fill-opacity="0"/><g class="step"><g transform="translate(222 199) scale(.62)">'
      '<path d="M618 512V488Q616 462 640 460Q652 459 658 464Q666 454 677 458Q688 462 688 474Q697 472 699 460Q699 452 704 451Q710 452 708 462Q705 484 688 487Q685 491 680 492V512H671V496Q661 500 650 497V512H641V498L630 496V512Z" fill="#f3f4fd" stroke="#a6afd8" stroke-width="1.6" stroke-linejoin="round"/>'
      '<path d="M660 463Q652 470 656 484Q666 489 671 478Q672 467 660 463Z" fill="#dcdff3" stroke="#a6afd8" stroke-width="1.4"/><circle cx="680" cy="470" r="1.8" fill="#39406f"/><path d="M686 482q5 3 10 0" stroke="#fffaf0" stroke-width="3" fill="none" stroke-linecap="round"/>'
      '<path d="M618 482q-7 4-6 13" stroke="#a6afd8" stroke-width="2" fill="none" stroke-linecap="round"/>'
      '<g transform="translate(704 446)"><rect x="-8" y="-13" width="16" height="13" rx="1.5" fill="#c23246"/><path d="M0-13V0M-8-7H8" stroke="#ffd98a" stroke-width="2.4"/><path d="M0-13q-8-8-7 0q3 1 7 0q8-8 7 0q-3 1-7 0" fill="none" stroke="#ffd98a" stroke-width="2"/></g></g></g></g>')

def chimney(x, y, w, h):
    s = rect(x, y, w, h, "#8c4350", .5)
    s += f'<path d="{"".join(f"M{x} {f(y+k)}h{w}" for k in range(5, h, 5))}" stroke="#a96a70" stroke-width="1" fill="none"/>' + rect(x - 2, y - 2, w + 4, 5, "#743743", .4)
    return s + snowcap([(x - 3, y - 2), (x + w + 3, y - 2)], 6, SNOW)

def house():
    s = ""
    s += chimney(735, 236, 20, 36) + chimney(892, 236, 20, 36)
    # main block
    s += rect(705, 312, 232, 244, "url(#wall)", .7) + laps(705, 322, 232, 230)
    s += poly([(694, 318), (714, 262), (928, 262), (946, 318)], SNOW, .8)
    s += f'<path d="{"".join(f"M{716+i*24} 264L{f(698+i*27.4)} 316" for i in range(1, 9))}" stroke="#c0c7e8" stroke-width="1.6" fill="none"/>'
    s += rect(700, 317, 240, 9, TRIM, .5) + rect(704, 326, 234, 3, LAP, .3) + snowcap([(692, 317), (947, 317)], 7, SNOW, 13)
    s += rect(704, 326, 6, 90, TRIM, .3)
    s += window(7, 757, 344, 25, 44) + window(8, 881, 344, 25, 44)
    # porch: shade, windows, lamps, things on it
    s += rect(676, 424, 262, 126, "#8f95c4", .5, 'opacity=".55"')
    s += window(5, 757, 454, 25, 50) + window(6, 881, 454, 25, 50)
    for x in (708, 831):
        s += f'<path d="M{x} 428v8" stroke="#5a5f8e" stroke-width="2"/><circle cx="{x}" cy="444" r="34" fill="url(#glow)" opacity=".8"/><path d="M{x-10} 441q0-7 10-7t10 7q-1 8-10 8t-10-8Z" fill="#ffe9b4"/>'
    s += '<g transform="translate(831 543)"><path d="M-24-19H24L21-3H-21Z" fill="#6f7b9c"/><path d="M-22-13H22M-21-8H21" stroke="#4d587c" stroke-width="1.5"/><circle cx="-13" cy="0" r="5" fill="none" stroke="#3b3550" stroke-width="2.6"/><circle cx="13" cy="0" r="5" fill="none" stroke="#3b3550" stroke-width="2.6"/><rect x="-15" y="-31" width="14" height="12" fill="#2f7a63"/><path d="M-8-31v12M-15-25h14" stroke="#ffe1a0" stroke-width="2"/><rect x="2" y="-29" width="17" height="10" fill="#c23246"/><path d="M10-29v10" stroke="#fff" stroke-width="2"/></g>'
    s += rect(670, 548, 268, 10, "#c9cdea", .5) + rect(674, 558, 262, 10, "#7981b4", .5)
    # porch roof with its green edge
    s += poly([(660, 425), (703, 402), (938, 402), (938, 425)], SNOW, .7)
    s += f'<path d="{"".join(f"M{712+i*25} 403L{f(690+i*27)} 424" for i in range(9))}" stroke="#c0c7e8" stroke-width="1.4" fill="none"/>'
    s += rect(662, 424, 276, 5, "#3a8a70", .4) + rect(666, 428, 272, 9, TRIM, .4) + snowcap([(658, 424), (939, 424)], 8, SNOW, 12)
    for x in (676, 738, 800, 862, 924):
        s += f'<path d="M{x-5} 440H{x+5}L{x+6} 546H{x-6}Z" fill="{TRIM}"/><path d="M{x+2} 440H{x+5}L{x+6} 546H{x+2}Z" fill="#bfc4e4"/><path d="M{x-7} 436h14v4h-14ZM{x-8} 544h16v5h-16Z" fill="{TRIM}"/>'
    # garland along the porch
    g = "".join(f"M{a} 438Q{a+31} 458 {a+62} 438" for a in (676, 738, 800, 862))
    s += f'<path d="{g}" stroke="#22483f" stroke-width="7" fill="none" stroke-linecap="round" stroke-dasharray="1 4.5"/><path d="{g}" stroke="#2f6a55" stroke-width="4" fill="none"/>'
    s += f'<path d="{g}" stroke="#ffd36e" stroke-width="4.4" fill="none" stroke-linecap="round" stroke-dasharray=".1 11"/>'
    # steps
    for i in range(3):
        s += rect(806 - i * 4, 552 + i * 8, 50 + i * 8, 9, ("#e3e6f7", "#d3d8f0", "#c3caea")[i], .5) + snowcap([(806 - i * 4, 553 + i * 8), (856 + i * 4, 553 + i * 8)], 4, SNOW)
    s += urn(787, 573, .62) + urn(876, 573, .62)
    # the sunroom
    s += poly([(935, 438), (1013, 372), (1091, 438), (1091, 574), (935, 574)], "url(#wall)", .7) + laps(937, 442, 152, 130)
    s += f'<path d="{"".join(f"M{f(1013-(y-376)*1.18)} {y}H{f(1013+(y-376)*1.18)}" for y in range(388, 440, 7))}" stroke="{LAP}" stroke-width="1.1" fill="none"/>'
    s += rect(1005, 392, 16, 18, "#9aa1cd", .3) + '<path d="M1005 397h16M1005 402h16M1005 407h16" stroke="#7b83b6" stroke-width="1.5"/>'
    s += rect(940, 444, 146, 92, TRIM, .5)
    s += '<g class="lit" data-w="1"><path d="M945 580L890 700H1010L1000 580Z" fill="url(#spill)"/></g><g class="lit" data-w="3"><path d="M1000 580L1010 700H1150L1082 580Z" fill="url(#spill)"/></g>'
    for i, n in enumerate((2, 1, 3, 4)):
        s += window(n, 946 + i * 35.5, 451, 28, 78, 1, 1, 2, False, True)
    s += '<g class="lit" data-w="3"><path d="M1031 462 1024 480h4l-7 15h5l-8 18h26l-8-18h5l-7-15h4Z" fill="#2f6a55"/><path d="M1031 471v.01M1028 487v.01M1034 484v.01M1025 505v.01M1032 499v.01M1037 507v.01" stroke="#fff0b8" stroke-width="3.4" stroke-linecap="round"/><path d="M1031 456l1.6 4 4 .3-3 2.6 1 4-3.6-2.2-3.6 2.2 1-4-3-2.6 4-.3Z" fill="#fff6d0"/></g>'
    s += '<path d="M940 540H1086" stroke="#c3c8e6" stroke-width="4"/>'
    s += line([(926, 444), (1013, 369), (1100, 444)], TRIM, 8) + snowcap([(922, 443), (1013, 365), (1104, 443)], 11, SNOW, 13)
    # wreath
    s += '<g transform="translate(1013 425)"><circle r="9.5" fill="none" stroke="#2f6a55" stroke-width="6.5"/><circle r="9.5" fill="none" stroke="#1d4a3c" stroke-width="6.5" stroke-dasharray="1.6 4"/><path d="M0 9l-6 8M0 9l6 8M0 9q-8-6-8 1q3 3 8-1q8-6 8 1q-3 3-8-1" stroke="#c23246" stroke-width="2.6" fill="none"/></g>'
    s += snowcap([(935, 577), (1091, 577)], 9, SNOW, 14) + snowcap([(672, 571), (800, 571)], 7, SNOW, 12) + snowcap([(864, 571), (938, 574)], 7, SNOW, 12)
    s += urn(951, 600, .95) + urn(1100, 594, .8)
    # smoke
    s += '<g fill="none" stroke="#e9d3e4" stroke-linecap="round" opacity=".5"><path d="M902 229Q896 220 904 212" stroke-width="6"/><path d="M904 212Q912 203 924 206" stroke-width="9" opacity=".7"/><path d="M924 206Q938 210 950 203" stroke-width="12" opacity=".45"/></g>'
    return s

def right_side():
    # the red shingled building with its long low roof
    s = poly([(1168, 560), (1168, 500), (1290, 404), (1400, 484), (1400, 560)], "#7c2436", .8)
    s += f'<path d="{"".join(f"M{f(max(1170,1290-(y-404)*1.27))} {y}H{f(min(1398,1290+(y-404)*1.37))}" for y in range(414, 560, 7))}" stroke="#641b2d" stroke-width="1.4" fill="none"/>'
    s += window(12, 1272, 446, 34, 26, 3, 2, 4, False)
    s += poly([(1150, 520), (1196, 494), (1410, 494), (1416, 520)], SNOW, .8) + rect(1158, 520, 250, 6, TRIM, .4) + rect(1160, 526, 246, 36, "#3d2540", .4)
    s += "".join(rect(x, 524, 7, 40, TRIM, .3) for x in (1162, 1240, 1318, 1398))
    s += snowcap([(1158, 563), (1410, 563)], 9, SNOW, 14)
    s += snowcap([(1140, 517), (1290, 398), (1414, 490)], 12, SNOW, 13) + snowcap([(1146, 520), (1420, 520)], 8, SNOW, 13)
    for x, h, l, sd in ((1132, 470, -.04, 3), (1226, 560, .05, 5), (1352, 530, -.06, 8), (1470, 560, .03, 14), (1556, 500, -.05, 21)):
        s += bare(x, 622, h, "#2c2348", l, 6, h * .036, "#aeb6dd", .42, sd)
    return s

def yard():
    s = '<path d="M0 604Q260 566 560 588Q700 596 830 580Q1000 588 1140 604T1600 596V700H0Z" fill="url(#near)"/>'
    s += strokes(70, (0, 606, 1600, 690), 110, 3, "#ffffff", .55) + strokes(46, (0, 604, 1600, 690), 80, 2.6, "#a3add8", .5)
    # stepping stones, swept clear
    for x, y, a, b in ((832, 588, 19, 3.6), (826, 599, 21, 4.4), (838, 611, 23, 5.4), (818, 625, 27, 6.6), (806, 642, 33, 8.2), (822, 663, 40, 10.5), (796, 690, 50, 13.5)):
        s += ell(x, y + b * .35, a + 4, b + 2.5, "#9aa5d4") + f'<path d="{pts2d([(x+a*math.cos(t), y+b*math.sin(t)) for t in [k*.45 for k in range(14)]], 1, 40)}" fill="#7f7f9f"/>' + ell(x - a * .1, y - b * .18, a * .74, b * .52, "#9a98b2", 'opacity=".8"')
    # fire bowl
    s += '<g transform="translate(724 616)"><ellipse cy="13" rx="34" ry="6" fill="#98a3d3"/><path d="M-18 6-22 18M18 6 22 18M0 8V20" stroke="#4b2f3b" stroke-width="3" stroke-linecap="round"/><path d="M-26-4H26Q22 11 0 11T-26-4Z" fill="#6b3a3f"/><ellipse cy="-4" rx="26" ry="6" fill="#4a2a35"/><path d="M-24-6Q0-18 24-6Q0 0-24-6Z" fill="#eef1fc"/></g>'
    # the little yard tree, wrapped in lights
    TIPS.clear()
    s += ell(652, 640, 34, 6, "#98a3d3") + bare(652, 640, 122, "#3a2a45", 0, 5, 6, SNOW, .5, 351)
    r = random.Random(4)
    lt = "".join(f"M{f(x)} {f(y)}h.01" for x, y in r.sample(TIPS, min(54, len(TIPS))))
    s += f'<circle cx="652" cy="566" r="70" fill="url(#glow)" opacity=".55"/><path d="{lt}" stroke="#ffd36e" stroke-width="4.6" stroke-linecap="round"/><path d="{lt}" stroke="#fff6d8" stroke-width="2" stroke-linecap="round"/>'
    return s

def hedge():
    s = ""
    for x, b, h, w in ((30, 590, 190, 130), (120, 600, 230, 150), (212, 596, 200, 140), (446, 566, 150, 100), (402, 588, 176, 120), (492, 580, 128, 88), (318, 604, 210, 140)):
        s += conifer(x, b, h, w, "#1d3548", "#355a66", "#c8d0ee", 8) + ell(x, b, w * .42, 6, "#9ca7d6")
    return s

def front():
    return sumac(470, 716, .95, 1, 3) + sumac(1136, 716, .95, -1, 9) + sumac(40, 720, 1.25, 1, 6) + sumac(250, 730, 1.0, -1, 12) + sumac(1580, 720, 1.25, -1, 16) + sumac(1390, 730, 1.0, 1, 18)

DEFS = ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#11173a"/><stop offset=".2" stop-color="#232760"/><stop offset=".35" stop-color="#4d468a"/><stop offset=".47" stop-color="#a06fa4"/><stop offset=".57" stop-color="#f3a7a5"/></linearGradient>'
  '<linearGradient id="field" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c6b9dc"/><stop offset=".4" stop-color="#b4bee3"/></linearGradient>'
  '<linearGradient id="yard" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c3cbea"/><stop offset="1" stop-color="#d3daf3"/></linearGradient>'
  '<linearGradient id="near" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cdd4ef"/><stop offset="1" stop-color="#dbe1f6"/></linearGradient>'
  '<linearGradient id="wall"><stop offset="0" stop-color="#f1dfe8"/><stop offset=".4" stop-color="#dcddf1"/><stop offset="1" stop-color="#c9cdea"/></linearGradient>'
  '<linearGradient id="lamp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe7a8"/><stop offset=".55" stop-color="#ffc861"/><stop offset="1" stop-color="#f3983e"/></linearGradient>'
  '<radialGradient id="glow"><stop offset="0" stop-color="#ffcf73" stop-opacity=".75"/><stop offset=".45" stop-color="#ffb95a" stop-opacity=".25"/><stop offset="1" stop-color="#ffb95a" stop-opacity="0"/></radialGradient>'
  '<linearGradient id="spill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd58a" stop-opacity=".85"/><stop offset="1" stop-color="#ffd58a" stop-opacity="0"/></linearGradient></defs>')

def build():
    return ('<svg viewBox="0 0 1600 700" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">' + DEFS +
        sky() + hills() + woods() + fields() + timber_barn() + elephant() + red_barn() + hedge() + right_side() + house() + yard() + front() + "</svg>")
