from lib import *
import cookies
CREAM, BEAM = "#e9d2a6", "#f6e6c4"

def ceiling():
    s = rect(0, 0, 1600, 150, "#cfae7c", .4)
    s += f'<path d="{"".join(f"M0 {y}H1600" for y in (22, 47, 71, 93, 112))}" stroke="#b28f5f" stroke-width="2" fill="none"/>'
    # joists run toward you
    for i, x in enumerate(range(-240, 1900, 214)):
        fx = 800 + (x - 800) * 1.0; bx = 800 + (x - 800) * .74
        s += poly([(fx - 24, -4), (fx + 24, -4), (bx + 15, 122), (bx - 15, 122)], BEAM, .6)
        side = 1 if fx < 800 else -1
        s += poly([(fx + 24 * side, -4), (fx + 44 * side, -4), (bx + 27 * side, 122), (bx + 15 * side, 122)], "#b99463", .6)
    # the old hand-cut beam
    s += rect(0, 118, 1600, 40, "#efdcb4", 1.6) + rect(0, 150, 1600, 11, "#b99463", 1.4)
    s += strokes(60, (0, 122, 1600, 148), 80, 1.8, "#c9a874", .7)
    for x in (96, 402, 470, 1010, 1180, 1330, 1490):
        s += rect(x, 128, R.choice((18, 26, 40)), 12, "#8d6b45", 1)
    return s

def wall():
    s = '<rect y="150" width="1600" height="390" fill="url(#in-wall)"/>'
    s += strokes(60, (0, 170, 1600, 520), 90, 5, "#fff1cc", .16) + rect(0, 520, 1600, 18, "#f3e2bd", .5) + rect(0, 536, 1600, 5, "#a77f50", .4)
    return s

def floor():
    s = '<rect y="540" width="1600" height="160" fill="url(#in-floor)"/>'
    d = "".join(f"M{f(800+(i-24)*30)} 540L{f(800+(i-24)*86)} 700" for i in range(49))
    s += f'<path d="{d}" stroke="#7d451f" stroke-width="1.8" fill="none" opacity=".7"/>'
    s += "".join(f'<path d="M{f(R.uniform(0,1600))} {f(y)}h{f(R.uniform(12,30))}" stroke="#7d451f" stroke-width="1.6"/>' for y in [R.uniform(548, 694) for _ in range(60)])
    # slate hearth
    s += poly([(640, 574), (990, 574), (1120, 704), (520, 704)], "#333b52", .8)
    h = "".join(f"M{f(640+(520-640)*t)} {f(574+130*t)}H{f(990+130*t)}" for t in (.22, .52, .9)) + "".join(f"M{640+50*i} 574L{f(520+85.7*i)} 704" for i in range(8))
    s += f'<path d="{h}" stroke="#5a6480" stroke-width="2.4" fill="none"/>'
    s += '<path d="M690 600Q820 570 950 600L1010 700H630Z" fill="url(#in-warm)"/>'
    return s

def night_window(x, y, w, h, cols=3, rows=4, barn=False):
    s = rect(x - 12, y - 12, w + 24, h + 24, "#fbeed0", .8) + rect(x - 18, y + h + 10, w + 36, 9, "#f3dfb6", .5) + rect(x - 14, y + h + 19, w + 28, 4, "#a77f50", .5)
    i = f"cl{int(x)}"
    s += f'<clipPath id="{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{i})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#in-sky)"/>'
    by = y + h * .62
    s += ridge((x - 10, x + w + 10), lambda q: by - h * .13 * math.exp(-((q - x - w * .45) / (w * .33)) ** 2), y + h, "#343a6b", 1, 6, 5)
    s += f'<path d="M{x-5} {f(by+h*.08)}q{f(w*.5)} -8 {w+10} 2V{y+h}H{x-5}Z" fill="#c9d0ee"/>'
    if barn:
        s += f'<g transform="translate({f(x+w*.6)} {f(y+h*.86)})"><path d="M-30 0V-34L-22-52 0-64 22-52 30-34V0Z" fill="#84293a"/><path d="M-35-32-24-54 0-67 24-54 35-32" stroke="#eef1fc" stroke-width="7" fill="none" stroke-linejoin="round"/><path d="M-11-46H11V-28H-11ZM-11-46 0-28M0-46-11-28M0-46 11-28M11-46 0-28M0-46V-28" stroke="#f4f4fd" stroke-width="2.2" fill="none"/><rect x="-14" y="-20" width="28" height="13" fill="#ffc861"/></g>'
        s += conifer(x + w * .22, y + h * .95, h * .5, w * .3, "#1d3548", "#355a66", "#c8d0ee", 6)
    else:
        s += conifer(x + w * .8, y + h * .97, h * .46, w * .6, "#1d3548", "#355a66", "#c8d0ee", 6)
    fl = "".join(f"M{f(R.uniform(x,x+w))} {f(R.uniform(y,y+h))}h.01" for _ in range(int(w * h / 420)))
    s += f'<path d="{fl}" stroke="#fff" stroke-width="3.4" stroke-linecap="round" opacity=".85"/></g>'
    m = "".join(f"M{f(x+w*k/cols)} {y}v{h}" for k in range(1, cols)) + "".join(f"M{x} {f(y+h*k/rows)}h{w}" for k in range(1, rows))
    s += f'<path d="{m}" stroke="#fbeed0" stroke-width="4" fill="none"/><path d="M{x} {f(y+h/2)}h{w}" stroke="#fbeed0" stroke-width="8"/>'
    return s

def chimney():
    X, Y, W, H = 690, 152, 250, 424
    s = rect(X - 4, Y, W + 4, H, "#a98a72", 1)
    cols = {}
    r = random.Random(7)
    row = 0
    y = Y + 2
    while y < Y + H - 6:
        x = X - (18 if row % 2 else 0)
        while x < X + W:
            a, b = max(X, x), min(X + W, x + 35)
            if b - a > 5:
                c = r.choice(["#9b4d38", "#8a4032", "#a85a3f", "#7a372e", "#b06a4a", "#93503d", "#6e342d"] + (["#c9a88c"] if r.random() < .3 else []))
                cols.setdefault(c, []).append(f"M{f(a+r.uniform(0,1))} {f(y+r.uniform(-.6,.6))}h{f(b-a-2)}v13h{f(-(b-a-2.6))}Z")
            x += 36
        y += 16; row += 1
    s += "".join(f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in cols.items())
    s += f'<rect x="{X}" y="{Y}" width="34" height="{H}" fill="#3a1a22" opacity=".28"/><rect x="{X}" y="{Y}" width="{W}" height="{H}" fill="url(#in-warm2)"/><rect x="{X}" y="{Y}" width="{W}" height="20" fill="#3a1a22" opacity=".3"/>'
    return s

def stove():
    s = '<g>'
    # pipe and its little thermometer
    s += '<path d="M806 284Q868 274 872 326V398H820V348Q818 334 806 334Z" fill="#23252f"/><ellipse cx="806" cy="309" rx="13" ry="29" fill="#14151d"/><path d="M864 326V398" stroke="#4a4d5e" stroke-width="3" fill="none"/><path d="M819 386H873" stroke="#101118" stroke-width="5"/><circle cx="846" cy="360" r="10" fill="#f6ecd2" stroke="#8b8d99" stroke-width="2.5"/><path d="M846 360l5-5" stroke="#c23246" stroke-width="2.4" stroke-linecap="round"/>'
    # legs and hearth lip
    s += '<path d="M742 570Q728 590 716 598H738Q752 588 756 570ZM926 570Q940 590 952 598H930Q916 588 912 570Z" fill="#14151d"/><path d="M724 566H944L956 580H712Z" fill="#2c2f3b"/>'
    # body
    s += '<path d="M734 420H934V568H734Z" fill="#1d1f29"/><path d="M722 404Q834 384 946 404L950 422Q834 436 718 422Z" fill="#353947"/><path d="M722 404Q834 384 946 404" stroke="#697086" stroke-width="3" fill="none"/>'
    s += '<path d="M744 434H766V556H744ZM902 434H924V556H902Z" fill="#2a2d39"/><path d="M749 548V452q6-10 12 0V548ZM907 548V452q6-10 12 0V548Z" fill="#1d1f29" stroke="#454a5b" stroke-width="2"/>'
    # arched doors with the fire behind
    s += '<path d="M776 560V480Q780 440 834 438Q888 440 892 480V560Z" fill="#12131a" stroke="#454a5b" stroke-width="4"/>'
    s += '<path d="M786 552V484Q790 450 834 448Q878 450 882 484V552Z" fill="url(#in-fire)"/>'
    s += '<g class="fire"><path d="M796 552Q790 520 806 502Q808 518 816 512Q812 486 832 468Q832 490 844 498Q850 488 848 478Q866 498 862 518Q870 514 870 506Q880 528 872 552Z" fill="#ff9b34"/></g><g class="fire b"><path d="M808 552Q804 532 816 520Q820 530 826 522Q826 506 836 496Q838 514 848 518Q860 530 856 552Z" fill="#ffd45e"/></g><path d="M818 552Q820 536 834 526Q848 538 848 552Z" fill="#fff3c0"/>'
    s += '<path d="M790 549H880M800 543L868 551M868 542L804 551" stroke="#4a2418" stroke-width="7" stroke-linecap="round"/><path d="M834 448V552" stroke="#12131a" stroke-width="5"/><path d="M786 552V484Q790 450 834 448Q878 450 882 484V552Z" fill="none" stroke="#2a2d39" stroke-width="5"/>'
    s += '<path d="M824 500h20" stroke="#d7b36a" stroke-width="5" stroke-linecap="round"/>'
    # tools, wood
    s += '<path d="M972 470V592M984 474V592M996 470V592" stroke="#1b1d27" stroke-width="4" stroke-linecap="round"/><path d="M966 462q6-12 12 0q-6 10-12 0ZM978 466q6-12 12 0q-6 10-12 0ZM990 462q6-12 12 0q-6 10-12 0Z" fill="none" stroke="#1b1d27" stroke-width="3"/><path d="M964 500H1006M962 594H1008" stroke="#1b1d27" stroke-width="5" stroke-linecap="round"/>'
    s += '<g stroke="#6b4327" stroke-width="2"><path d="M640 602 690 566 706 580 658 616Z" fill="#a8744a"/><path d="M640 602 658 616 650 622 634 610Z" fill="#e3bd87"/><path d="M628 616 690 594 698 612 636 634Z" fill="#8f5e3a"/><circle cx="632" cy="625" r="10" fill="#e8c795"/></g>'
    s += '<ellipse cx="834" cy="610" rx="170" ry="34" fill="#ffb04f" opacity=".22"/>'
    return s + '</g>'

def garland():
    # sugar cookies on baker's twine
    pts = [(664, 176), (712, 206), (766, 224), (822, 230), (878, 222), (930, 204), (978, 176)]
    s = '<path d="M640 162Q820 252 1002 162" stroke="#f7efe0" stroke-width="4" fill="none"/><path d="M640 162Q820 252 1002 162" stroke="#c23246" stroke-width="4" fill="none" stroke-dasharray="7 9"/>'
    col = ["#c23246", "#2f7a63", "#f4f4fd", "#8fb4d9", "#c23246", "#f0c9d2", "#2f7a63"]
    for i, ((x, y), c) in enumerate(zip(pts, col)):
        k = (0, 5, 6, 3, 4, 2, 1)[i]
        y = 162 + 45 * (1 - ((x - 821) / 181) ** 2)
        s += f'<path d="M{f(x)} {f(y)}v10" stroke="#f7efe0" stroke-width="2.5"/>' + cookies.use(k, x, y + 34, 58, c, (-8, 5, -3, 6, -5, 4, 9)[i])
    return s

def lamp():
    # the painted globe with the moose
    s = '<path d="M452 158q10 14 40 12Q540 166 548 158" stroke="#2c2430" stroke-width="3" fill="none"/><path d="M548 158V212" stroke="#2c2430" stroke-width="3"/><circle cx="548" cy="264" r="120" fill="url(#in-lampglow)"/>'
    s += '<clipPath id="globe"><circle cx="548" cy="264" r="52"/></clipPath><g clip-path="url(#globe)"><rect x="490" y="206" width="120" height="120" fill="#f5c86e"/><path d="M490 206H610V226Q548 242 490 226Z" fill="#7a4a2c"/><path d="M490 228Q548 244 610 228V246Q548 262 490 246Z" fill="#c2432f"/><path d="M490 306Q548 322 610 306V330H490Z" fill="#a9713a"/>'
    s += '<path d="M516 306V288Q508 286 507 277Q518 268 540 270Q546 262 556 264L560 258Q566 264 565 270Q575 274 577 283Q571 287 562 283Q558 288 555 290V306H549V292H525V306Z" fill="#3b2320"/><path d="M558 262Q546 258 541 248M545 253l-8-1M550 258l-9 3M562 262Q572 257 575 247M572 253l8-2M567 259l10 2" stroke="#3b2320" stroke-width="3.6" fill="none" stroke-linecap="round"/></g><circle cx="548" cy="264" r="52" fill="none" stroke="#a9713a" stroke-width="2.5"/><path d="M516 240q10-20 30-22" stroke="#fff4cf" stroke-width="5" fill="none" stroke-linecap="round" opacity=".7"/>'
    return s

def painting():
    # the sunburst painting
    x, y = 408, 372
    s = rect(x - 62, y - 66, 124, 132, "#7f8398", .8)
    r = random.Random(3)
    for rad, n, c, w in ((50, 40, "#e9b43c", 8), (40, 34, "#f3cf62", 8), (31, 28, "#c8562f", 8), (22, 22, "#e9a23c", 7), (14, 14, "#f7ecd2", 5)):
        d = "".join(f"M{f(x+rad*math.cos(t))} {f(y+rad*math.sin(t))}l{f(6*math.cos(t+1))} {f(6*math.sin(t+1))}" for t in [k * 2 * math.pi / n + r.uniform(-.05, .05) for k in range(n)])
        s += f'<path d="{d}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
    return s + f'<circle cx="{x}" cy="{y}" r="9" fill="#2a3148"/>' + rect(x - 62, y - 66, 124, 132, "none", .4, 'stroke="#5f6379" stroke-width="3"')

def table():
    # round oak table with cookies to share, and one of the red chairs
    s = '<path d="M318 470Q314 420 336 418H366Q384 420 382 470V520H318Z" fill="#8c3242"/><path d="M324 520V598M378 520V598" stroke="#5a2f1d" stroke-width="9" stroke-linecap="round"/><path d="M314 512H388V528H314Z" fill="#7a2838"/>'
    s += '<path d="M440 516V566Q440 582 402 600M440 566Q440 582 478 600M440 566V604" stroke="#6b3d20" stroke-width="13" fill="none" stroke-linecap="round"/><ellipse cx="440" cy="512" rx="112" ry="18" fill="#6b3d20"/><ellipse cx="440" cy="505" rx="112" ry="18" fill="#b57a42"/><ellipse cx="428" cy="501" rx="80" ry="9" fill="#cf9758" opacity=".7"/>'
    s += '<ellipse cx="446" cy="500" rx="56" ry="10" fill="#dfe5f3"/><ellipse cx="446" cy="497" rx="50" ry="8" fill="#fdfdff"/>'
    s += cookies.use(1, 420, 484, 38, "#2f7a63", -12) + cookies.use(4, 472, 484, 36, "#c23246", 10) + cookies.use(0, 446, 476, 42, "#fff", 4)
    s += '<path d="M368 502V478h20V502Z" fill="#fdf6e4"/><path d="M378 478V472" stroke="#3b2b20" stroke-width="2"/><path d="M378 472q-6-8 0-17q6 9 0 17Z" fill="#ffc861"/><circle cx="378" cy="464" r="34" fill="url(#in-lampglow)"/>'
    return s

def bench():
    s = '<g stroke="#6f4a2c" stroke-width="2">'
    for x in (1010, 1196):
        s += f'<path d="M{x-8} 598V440H{x+8}V598Z" fill="#a87a4d"/><path d="M{x-10} 470h20M{x-10} 520h20" stroke-width="5"/><circle cx="{x}" cy="428" r="13" fill="#b98a5a"/>'
    s += '<path d="M1018 520V476Q1034 462 1050 474Q1062 456 1080 472Q1103 450 1126 472Q1144 456 1156 474Q1172 462 1188 476V520Z" fill="#b98a5a"/><path d="M1004 548H1202V572H1004Z" fill="#a87a4d"/></g>'
    s += '<path d="M1014 530H1192Q1200 540 1192 550H1014Q1006 540 1014 530Z" fill="#d9b48a"/>'
    r = random.Random(5)
    for c in ("#b5423a", "#3f6b5a", "#c98a2f"):
        s += f'<path d="{"".join(f"M{f(r.uniform(1018,1188))} {f(r.uniform(535,546))}h.01" for _ in range(20))}" stroke="{c}" stroke-width="6" stroke-linecap="round"/>'
    s += '<path d="M1140 496Q1166 486 1186 496Q1190 516 1182 534Q1160 540 1138 532Q1134 512 1140 496Z" fill="#c9cfda"/><path d="M1150 506v.01M1168 503v.01M1158 520v.01M1176 518v.01" stroke="#c2574a" stroke-width="6" stroke-linecap="round"/>'
    return s

def chair():
    # green velvet armchair with the sheepskin and the tartan
    s = '<g transform="translate(-30 30)"><path d="M470 690Q452 560 490 520Q530 486 600 498Q660 506 668 566L676 620Q726 612 742 636Q758 664 744 700H470Z" fill="#3d4f35"/><path d="M664 612Q716 604 738 634Q748 660 742 700H690Q700 640 664 640Z" fill="#54693f"/><path d="M470 690Q456 570 492 524" stroke="#5f7648" stroke-width="6" fill="none" stroke-linecap="round"/>'
    r = random.Random(8)
    ed = [(486, 530), (520, 498), (572, 490), (586, 530), (580, 590), (560, 640), (520, 652), (486, 610)]
    s += f'<path d="{pts2d(ed, 5, 10)}" fill="#f3ead6"/>'
    s += f'<path d="{"".join(f"M{f(r.uniform(492,574))} {f(r.uniform(506,636))}q{f(r.uniform(-6,6))} 8 {f(r.uniform(-4,4))} 15" for _ in range(80))}" stroke="#d6c6a4" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
    s += '<clipPath id="tartan"><path d="M556 488Q628 484 662 520Q676 580 682 640L664 668Q610 676 588 640Q574 560 556 488Z"/></clipPath><g clip-path="url(#tartan)"><rect x="540" y="470" width="160" height="220" fill="#1f3355"/><g stroke-width="15" opacity=".85"><path d="M540 520L700 500M540 568L700 548M540 616L700 596M540 664L700 644" stroke="#1f5a48"/><path d="M572 470L606 690M616 470L650 690M660 470L694 690" stroke="#1f5a48"/></g><g stroke-width="2.4"><path d="M540 544L700 524M540 592L700 572M540 640L700 620" stroke="#c23246"/><path d="M594 470L628 690M638 470L672 690" stroke="#c23246"/><path d="M540 522L700 502M540 570L700 550M540 618L700 598M574 470L608 690M618 470L652 690" stroke="#e8dfc4"/></g></g>'
    s += f'<path d="{"".join(f"M{588+i*8} {f(646+ (i if i<6 else 11-i)*3.4)}l{f(-3)} 17" for i in range(12))}" stroke="#26406b" stroke-width="3.4" stroke-linecap="round"/>'
    return s + "</g>"

def extras():
    s = night_window(90, 236, 230, 220, 2, 1, True)
    # cupboard with the painted panels
    s += rect(1398, 214, 210, 384, "#b5713c", .8) + rect(1386, 204, 230, 16, "#8f552b", .6) + "".join(rect(1424, y, 150, h, "#cda04a", .7, 'stroke="#8f552b" stroke-width="4"') for y, h in ((240, 96), (356, 96), (472, 100)))
    s += '<circle cx="1412" cy="404" r="6" fill="#f3dfb6"/>'
    # white porcelain elephant on the cupboard
    s += '<g transform="translate(1500 188) scale(.62)"><path d="M-36 26V2Q-36-24-10-24Q0-36 12-34Q26-30 26-14Q33-16 34-28Q34-36 40-36Q44-28 42-16Q38 2 24 2Q22 10 18 12V26H6V12H-14V26Z" fill="#fffaf0" stroke="#c9b48c" stroke-width="3"/><circle cx="20" cy="-16" r="2.4" fill="#3b2b45"/></g>'
    # a second little window lamp glow, evergreen in a basket
    s += '<path d="M236 598H292L286 560H242Z" fill="#8f5e3a"/><path d="M240 572H290M239 585H290" stroke="#6b4327" stroke-width="2.4"/>' + conifer(264, 564, 110, 78, "#2b5a49", "#3f7a62", "#f4e7c0", 6)
    return s

DEFS = ('<defs>' + cookies.symbols() +
  '<radialGradient id="in-wall" gradientUnits="userSpaceOnUse" cx="820" cy="470" r="820"><stop offset="0" stop-color="#ffe0a0"/><stop offset=".4" stop-color="#ecc98f"/><stop offset="1" stop-color="#a97b52"/></radialGradient>'
  '<radialGradient id="in-floor" gradientUnits="userSpaceOnUse" cx="820" cy="600" r="800"><stop offset="0" stop-color="#d98b45"/><stop offset=".5" stop-color="#a9632f"/><stop offset="1" stop-color="#6d3c22"/></radialGradient>'
  '<linearGradient id="in-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2154"/><stop offset=".4" stop-color="#6a5599"/><stop offset=".62" stop-color="#f0a0ac"/></linearGradient>'
  '<linearGradient id="in-warm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb04f" stop-opacity=".6"/><stop offset="1" stop-color="#ffb04f" stop-opacity="0"/></linearGradient>'
  '<radialGradient id="in-warm2" cx=".56" cy=".92" r=".7"><stop offset="0" stop-color="#ffb04f" stop-opacity=".5"/><stop offset="1" stop-color="#ffb04f" stop-opacity="0"/></radialGradient>'
  '<radialGradient id="in-fire" cx=".5" cy="1" r="1"><stop offset="0" stop-color="#ffdf80"/><stop offset=".5" stop-color="#f27b26"/><stop offset="1" stop-color="#7a2416"/></radialGradient>'
  '<radialGradient id="in-lampglow"><stop offset="0" stop-color="#ffe6a0" stop-opacity=".8"/><stop offset="1" stop-color="#ffe6a0" stop-opacity="0"/></radialGradient></defs>')

def build():
    return ('<svg viewBox="0 0 1600 700" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">' + DEFS + wall() + floor() + painting() + extras() +
        night_window(1040, 236, 78, 190, 3, 6) + night_window(1186, 236, 78, 190, 3, 6) + ceiling() + chimney() + garland() + lamp() + bench() + table() + stove() + chair() + "</svg>")
