# 03.12: зимняя сцена главной (вектор): домик, пальма в гирлянде, ёлки, сугробы.  python -X utf8 tools/winter_art.py
import math, os, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "win"); os.makedirs(OUT, exist_ok=True)
W, H, X0 = 860, 214, 235           # экран 390 px = центральная часть, X0 — его левый край
PAGE = "#F3F5FA"; random.seed(7)
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
BULB = ["#FFC83D", "#FF5A5F", "#5CE0A0", "#FFF1C9", "#6FB1FF"]


def pine(x, base, h, dark="#14306F", snow="#DCE8FF"):
    w = h * .5; o = [f'<rect x="{f(x-h*.035)}" y="{f(base-h*.12)}" width="{f(h*.07)}" height="{f(h*.14)}" fill="#0C1F52"/>']
    for i, (t, b, k) in enumerate([(.42, .1, 1), (.68, .34, .78), (1, .56, .56)]):
        ty, by, hw = base - h * t, base - h * b, w * k / 2
        o.append(f'<path d="M{f(x)} {f(ty)}L{f(x+hw)} {f(by)}Q{f(x)} {f(by+h*.05)} {f(x-hw)} {f(by)}Z" fill="{dark}"/>')
        s = .5
        o.append(f'<path d="M{f(x)} {f(ty)}L{f(x+hw*s)} {f(ty+(by-ty)*s)}Q{f(x+hw*.28)} {f(ty+(by-ty)*(s-.06))} {f(x+hw*.12)} {f(ty+(by-ty)*(s+.1))}Q{f(x-hw*.1)} {f(ty+(by-ty)*(s-.08))} {f(x-hw*s)} {f(ty+(by-ty)*s)}Z" fill="{snow}"/>')
    return "".join(o)


def bulbs(pts, r=2.1, start=0):
    return "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r*2.6)}" fill="{BULB[(i+start)%5]}" opacity=".22"/><circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{BULB[(i+start)%5]}"/>' for i, (x, y) in enumerate(pts))


def qb(p0, p1, p2, t):
    return tuple((1-t)**2*a + 2*(1-t)*t*b + t*t*c for a, b, c in zip(p0, p1, p2))


def palm(x, base, h):
    p0, p1, p2 = (x, base), (x + h * .02, base - h * .55), (x + h * .2, base - h)
    L, R = [], []
    for i in range(13):
        t = i / 12; px, py = qb(p0, p1, p2, t); w = (6.2 - 3.2 * t) * h / 100
        L.append((px - w, py)); R.append((px + w, py))
    trunk = "M" + "L".join(f"{f(a)} {f(b)}" for a, b in L + R[::-1]) + "Z"
    o = [f'<path d="{trunk}" fill="#7A4A35"/>', f'<path d="M{"L".join(f"{f(a)} {f(b)}" for a, b in R + [( (r[0]+l[0])/2+1.2, r[1]) for l, r in zip(L, R)][::-1])}Z" fill="#5A3328"/>']
    cx, cy = p2; leaves = [(-184, .5, .34), (-166, .64, .24), (-140, .62, .1), (-114, .54, .02), (-90, .46, .02), (-64, .54, .02), (-38, .62, .1), (-12, .64, .24), (6, .5, .34)]
    for a, ln, dr in leaves:                         # лист: дуга с провисшим концом, сверху полоска снега
        a = math.radians(a); ln *= h; ex, ey = cx + math.cos(a) * ln, cy + math.sin(a) * ln * .75 + dr * h
        mx, my = cx + math.cos(a) * ln * .62, cy + math.sin(a) * ln * .85 - h * .07
        bx, by = cx + math.cos(a) * ln * .5, cy + math.sin(a) * ln * .5 + h * .07
        o.append(f'<path d="M{f(cx)} {f(cy)}Q{f(mx)} {f(my-h*.05)} {f(ex)} {f(ey)}Q{f(bx)} {f(by)} {f(cx)} {f(cy)}Z" fill="#12806A"/>')
        o.append(f'<path d="M{f(cx)} {f(cy-h*.01)}Q{f(mx)} {f(my-h*.07)} {f(ex)} {f(ey)}Q{f(mx-h*.01)} {f(my+h*.015)} {f(cx)} {f(cy+h*.01)}Z" fill="#EAF2FF"/>')
    o.append(f'<circle cx="{f(cx-3)}" cy="{f(cy+4)}" r="{f(h*.045)}" fill="#E3263A"/><circle cx="{f(cx+5)}" cy="{f(cy+5)}" r="{f(h*.045)}" fill="#FFC83D"/>')
    pts = []                                         # гирлянда спиралью по стволу
    for i in range(9):
        t = .1 + i * .095; px, py = qb(p0, p1, p2, t); pts.append((px + (2.6 if i % 2 else -2.6) * h / 100 * 1.6, py))
    o.append(bulbs(pts, 1.9))
    return "".join(o)


def house(x, base):                                  # дача: сруб, двускатная крыша под снегом, окна светятся
    w, wall, roof = 92, 34, 34; l, r, top = x, x + w, base - wall; ax, ay = x + w / 2, top - roof
    o = [f'<ellipse cx="{f(ax)}" cy="{f(base-14)}" rx="96" ry="62" fill="url(#g)"/>']
    o.append(f'<rect x="{f(x+64)}" y="{f(ay+4)}" width="11" height="24" fill="#8E3B2E"/><rect x="{f(x+62)}" y="{f(ay+1)}" width="15" height="6" rx="3" fill="#fff"/>')
    o.append(f'<path d="M{f(l+4)} {f(top)}L{f(ax)} {f(ay+3)}L{f(r-4)} {f(top)}V{f(base)}H{f(l+4)}Z" fill="#B5673A"/>')
    for k in range(1, 5): o.append(f'<path d="M{f(l+4)} {f(top+k*7)}H{f(r-4)}" stroke="#8F4C28" stroke-width="1.4"/>')
    o.append(f'<circle cx="{f(ax)}" cy="{f(top-10)}" r="6.5" fill="#FFD97A" stroke="#fff" stroke-width="2"/>')
    for wx in (l + 13, r - 31):
        o.append(f'<rect x="{f(wx)}" y="{f(top+8)}" width="18" height="15" rx="2" fill="#FFD97A" stroke="#fff" stroke-width="2"/><path d="M{f(wx+9)} {f(top+8)}v15M{f(wx)} {f(top+15.5)}h18" stroke="#fff" stroke-width="1.6"/>')
    o.append(f'<path d="M{f(ax-7)} {f(base)}V{f(top+14)}a7 7 0 0 1 14 0V{f(base)}Z" fill="#0A3BFF"/><circle cx="{f(ax+3.5)}" cy="{f(base-9)}" r="1.3" fill="#FFC83D"/>')
    # снег на крыше: толстая шапка с подтёками
    o.append(f'<path d="M{f(ax)} {f(ay-7)}Q{f(ax+5)} {f(ay-7)} {f(ax+9)} {f(ay-2)}L{f(r+7)} {f(top+3)}Q{f(r+9)} {f(top+10)} {f(r+1)} {f(top+9)}Q{f(r-5)} {f(top+9)} {f(r-9)} {f(top+3)}Q{f(r-15)} {f(top+5)} {f(r-19)} {f(top-4)}L{f(ax)} {f(ay+9)}L{f(l+19)} {f(top-4)}Q{f(l+15)} {f(top+6)} {f(l+8)} {f(top+3)}Q{f(l+4)} {f(top+10)} {f(l-2)} {f(top+9)}Q{f(l-9)} {f(top+9)} {f(l-7)} {f(top+3)}L{f(ax-9)} {f(ay-2)}Q{f(ax-5)} {f(ay-7)} {f(ax)} {f(ay-7)}Z" fill="#fff"/>')
    pts = []
    for s in (-1, 1):
        for i in range(5): t = .16 + i * .19; pts.append((ax + s * (w / 2 + 2) * t, ay + 11 + (top - ay - 3) * t))
    o.append(bulbs(pts, 1.8, 1))
    return "".join(o)


def hub(part):
    b = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    b.append('<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5F86F0"/><stop offset="1" stop-color="#A9C4FF"/></linearGradient><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="' + PAGE + '"/></linearGradient><radialGradient id="g"><stop offset="0" stop-color="#FFE2A0" stop-opacity=".55"/><stop offset="1" stop-color="#FFE2A0" stop-opacity="0"/></radialGradient></defs>')
    for _ in range(46):
        x, y = random.uniform(0, W), random.uniform(6, 110); b.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(random.choice([.7,.9,1.3]))}" fill="#fff" opacity="{f(random.uniform(.35,.8))}"/>')
    b.append(f'<path d="M0 158Q80 112 170 146T330 138T480 150T640 128T760 148Q820 170 860 158V214H0Z" fill="url(#a)" opacity=".75"/>')
    for x, h in [(20, 58), (58, 42), (112, 64), (168, 48), (500, 34), (524, 46), (640, 52), (676, 66), (720, 46), (770, 60), (824, 50)]: b.append(pine(x, 174, h, "#21489F", "#BFD3FF"))
    b.append(f'<path d="M0 176Q60 160 130 168T262 166T400 172T520 164T650 172T780 166Q820 180 860 176V214H0Z" fill="#DDE8FF"/>')
    if part: b = b[:2] + [house(X0 + 26, 178), pine(X0 + 8, 182, 50), palm(X0 + 156, 184, 68), pine(X0 + 200, 180, 30)]
    b.append(f'<path d="M0 192Q70 172 150 184T300 178T430 186T560 176T700 188Q800 200 860 192V214H0Z" fill="url(#b)"/>')
    b.append("</svg>"); return "".join(b)


def flakes(n, size, r, seed, op):
    random.seed(seed)
    c = "".join(f'<circle cx="{f(random.uniform(r[1]+1,size-r[1]-1))}" cy="{f(random.uniform(r[1]+1,size-r[1]-1))}" r="{f(random.uniform(*r))}" opacity="{f(random.uniform(*op))}"/>' for _ in range(n))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" fill="#fff">{c}</svg>'


def hat():                                           # шапка Деда Мороза на логотип
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 92"><path d="M16 66C18 34 44 8 74 10c20 1 34 16 36 38l-12 3c-4-8-9-12-16-13 8 8 13 18 14 30Z" fill="#E3263A"/>'
            '<path d="M82 38c8 8 13 18 14 30l-18-2c2-10 1-20 4-28Z" fill="#B5172B"/><rect x="6" y="60" width="98" height="24" rx="12" fill="#fff"/><path d="M14 78c10 6 70 6 84 0-4 5-8 6-12 6H18c-2 0-4-3-4-6Z" fill="#D5E1F8"/><circle cx="105" cy="54" r="11" fill="#fff"/></svg>')


def lights():                                        # гирлянда над нижней панелью: провод с лампочками, бесшовно по 120 px
    pts = [(12, 8.3), (36, 13.2), (60, 14.6), (84, 13.2), (108, 8.3)]
    o = '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="26" viewBox="0 0 120 26"><path d="M0 4Q60 22 120 4" fill="none" stroke="#0B1B4D" stroke-width="1.5"/>'
    for i, (x, y) in enumerate(pts):
        o += f'<rect x="{x-1.6}" y="{f(y-1.2)}" width="3.2" height="3" rx=".8" fill="#0B1B4D"/><path d="M{x} {f(y+10)}c-3-1-3.6-4-2.9-6 .5-1.400 1.500-2.300 2.900-2.300s2.400.9 2.900 2.300c.7 2 .1 5-2.900 6Z" fill="{["#FFC83D","#FF5A5F","#38C98A","#4C8DFF","#FF9A3D"][i]}"/>'
    return o + "</svg>"


def cap():                                           # снежная шапка на карточках, бесшовно по 360 px
    P = [(0, 5), (24, 8), (41, 14), (58, 7), (88, 4), (112, 6), (130, 11), (147, 6), (186, 3.5), (216, 6), (238, 16), (256, 7), (288, 4), (314, 7), (331, 12), (346, 6), (360, 5)]
    def line(dy):
        o = f"M0 0H360V{P[-1][1]+dy}"
        for (x0, y0), (x1, y1) in zip(P[::-1], P[::-1][1:]):
            m = (x0 + x1) / 2; o += f"C{f(m)} {f(y0+dy)} {f(m)} {f(y1+dy)} {x1} {f(y1+dy)}"
        return o + "Z"
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="360" height="20" viewBox="0 0 360 20"><path d="{line(2.2)}" fill="#BFD4FF"/><path d="{line(0)}" fill="#fff"/></svg>'


for n, s in {"hub.svg": hub(0), "dacha.svg": hub(1), "snow1.svg": flakes(16, 180, (1, 1.8), 3, (.55, .95)), "snow2.svg": flakes(9, 240, (1.9, 2.900), 5, (.7, 1)), "hat.svg": hat(), "lights.svg": lights(), "cap.svg": cap()}.items():
    open(os.path.join(OUT, n), "w", encoding="utf8").write(s); print(n, len(s))
