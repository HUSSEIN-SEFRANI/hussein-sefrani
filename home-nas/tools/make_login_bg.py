#!/usr/bin/env python3
"""يولّد خلفيات صفحة الدخول (البند 114): مشاهد عنب بـSVG خفيف في static/img/login/."""
import math, os, random

W, H = 1600, 1000
OUT = os.path.join(os.path.dirname(__file__), "..", "static", "img", "login")


def cluster(cx, cy, n_rows, r, uid, rnd):
    """عنقود معلّق بشكل كتف ثم مخروط: حبّات متراكبة بظلّ وبريق وطبقة غبار ناعمة."""
    pts = []
    n_rows = int(n_rows * 1.25)
    for row in range(n_rows):
        t = row / n_rows
        cnt = max(1, round(n_rows * .36 * (1 - t) ** .7 * min(1, (row + 1) / 3) + 1))
        for k in range(cnt):
            x = cx + (k - (cnt - 1) / 2) * r * 1.8 + rnd.uniform(-r * .15, r * .15)
            y = cy + row * r * 1.45 + rnd.uniform(-r * .12, r * .12)
            pts.append((y, x, r * rnd.uniform(.92, 1.05)))
    pts.sort()
    s = f'<ellipse cx="{cx + r * .6:.0f}" cy="{cy + n_rows * r * 1.5:.0f}" rx="{r * n_rows * .75:.0f}" ry="{r * n_rows * 1.5:.0f}" fill="#000" opacity=".16" filter="url(#bl)"/>'
    s += f'<path d="M{cx} {cy - r * 4} Q{cx + r * .6:.0f} {cy - r * 2.2:.0f} {cx} {cy}" stroke="#5b4220" stroke-width="{r * .4:.0f}" fill="none" stroke-linecap="round"/>'
    for y, x, rr in pts:
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.0f}" fill="url(#g{uid})"/>'
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.0f}" fill="#fff" opacity=".10"/>'
        s += f'<ellipse cx="{x - rr * .32:.0f}" cy="{y - rr * .38:.0f}" rx="{rr * .26:.0f}" ry="{rr * .15:.0f}" fill="#fff" opacity=".6" transform="rotate(-35 {x - rr * .32:.0f} {y - rr * .38:.0f})"/>'
    return s


def leaf(x, y, size, rot, col, dark):
    z = size
    p = (f"M0 0 C{-z * .12} {-z * .1} {-z * .5} {-z * .02} {-z * .62} {-z * .28} C{-z * .5} {-z * .3} {-z * .42} {-z * .4} {-z * .56} {-z * .62} "
         f"C{-z * .36} {-z * .56} {-z * .3} {-z * .66} {-z * .3} {-z * .9} C{-z * .16} {-z * .78} {-z * .06} {-z * .92} 0 {-z} "
         f"C{z * .06} {-z * .92} {z * .16} {-z * .78} {z * .3} {-z * .9} C{z * .3} {-z * .66} {z * .36} {-z * .56} {z * .56} {-z * .62} "
         f"C{z * .42} {-z * .4} {z * .5} {-z * .3} {z * .62} {-z * .28} C{z * .5} {-z * .02} {z * .12} {-z * .1} 0 0Z")
    v = (f"M0 0 L0 {-z * .95:.0f} M0 {-z * .3:.0f} L{-z * .5:.0f} {-z * .3:.0f} M0 {-z * .3:.0f} L{z * .5:.0f} {-z * .3:.0f} "
         f"M0 {-z * .55:.0f} L{-z * .42:.0f} {-z * .6:.0f} M0 {-z * .55:.0f} L{z * .42:.0f} {-z * .6:.0f}")
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot})"><path d="{p}" fill="{col}" stroke="{dark}" stroke-width="2"/>'
            f'<path d="{v}" stroke="{dark}" stroke-width="3" fill="none" opacity=".45"/>'
            f'<path d="{p}" fill="#fff" opacity=".07" transform="scale(.6 .6)"/></g>')


def defs(sky, grape, uid):
    a, b, c = grape
    s = f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
    for i, col in enumerate(sky):
        s += f'<stop offset="{i / (len(sky) - 1):.2f}" stop-color="{col}"/>'
    s += "</linearGradient>"
    s += '<filter id="bl"><feGaussianBlur stdDeviation="14"/></filter><filter id="bl2"><feGaussianBlur stdDeviation="3"/></filter>'
    s += (f'<radialGradient id="g{uid}" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="{a}"/>'
          f'<stop offset=".55" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></radialGradient>')
    return s


def beam(pts, wood, rim, rnd, grain=14):
    """لوح خشب: متعدد أضلاع بتدرج وعروق وحافة مضيئة من ضوء الغروب."""
    d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + "Z"
    s = f'<path d="{d}" fill="{wood[0]}"/>'
    xs = [x for x, _ in pts]; ys = [y for _, y in pts]
    for _ in range(grain):
        x1 = rnd.uniform(min(xs), max(xs)); y1 = rnd.uniform(min(ys), max(ys))
        s += f'<path d="M{x1:.0f} {y1:.0f} q{rnd.uniform(40, 120):.0f} {rnd.uniform(-8, 8):.0f} {rnd.uniform(120, 300):.0f} {rnd.uniform(-14, 14):.0f}" stroke="{wood[1]}" stroke-width="{rnd.uniform(1, 3):.1f}" fill="none" opacity=".55"/>'
    s += f'<path d="{d}" fill="none" stroke="{rim}" stroke-width="5" opacity=".5"/>'
    return s


def vine(x0, y0, x1, y1, w, rnd, col="#2e1f10"):
    mx, my = (x0 + x1) / 2 + rnd.uniform(-60, 60), (y0 + y1) / 2 + rnd.uniform(-40, 40)
    return (f'<path d="M{x0} {y0} Q{mx:.0f} {my:.0f} {x1} {y1}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
            f'<path d="M{x0} {y0} Q{mx:.0f} {my:.0f} {x1} {y1}" stroke="#7a5a30" stroke-width="{w * .25:.1f}" fill="none" stroke-linecap="round" opacity=".5" transform="translate(-{w * .2:.0f} 0)"/>')


def pergola(name, sky, sun, grape, leafc, seed):
    """عريشة خشبية بعناقيد متدلية وغروب في الوسط (صورة مرجعية من صاحب المشروع)."""
    rnd = random.Random(seed)
    leaf_c, leaf_d = leafc
    wood = ("#4a3320", "#2a1a0c")
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice"><defs>{defs(sky, grape, 1)}'
         f'<radialGradient id="glow" cx=".5" cy="1" r=".75"><stop offset="0" stop-color="{sun}" stop-opacity=".95"/><stop offset=".5" stop-color="{sun}" stop-opacity=".25"/><stop offset="1" stop-color="{sun}" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="rim" cx=".5" cy="1.05" r=".75"><stop offset=".5" stop-color="{sun}" stop-opacity="0"/><stop offset="1" stop-color="{sun}" stop-opacity=".7"/></radialGradient></defs>')
    s += f'<rect width="{W}" height="{H}" fill="url(#sky)"/><rect width="{W}" height="{H}" fill="url(#glow)"/>'
    for k in range(-7, 8):          # أشعة الشمس من أسفل الوسط
        a1, a2 = math.radians(k * 9 - 2.5), math.radians(k * 9 + 2.5)
        s += f'<path d="M{W / 2} {H} L{W / 2 + math.sin(a1) * 2400:.0f} {H - math.cos(a1) * 2400:.0f} L{W / 2 + math.sin(a2) * 2400:.0f} {H - math.cos(a2) * 2400:.0f}Z" fill="{sun}" opacity=".08"/>'
    for _ in range(40):             # غبار ضوئي
        s += f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(H * .3, H):.0f}" r="{rnd.uniform(1.5, 4):.1f}" fill="{sun}" opacity="{rnd.uniform(.2, .6):.2f}"/>'
    # الخلف: عمود أوسط وعارضتان بعيدتان
    s += beam([(740, 560), (860, 560), (870, H), (730, H)], wood, sun, rnd, 6)
    s += beam([(330, 430), (1280, 400), (1280, 450), (330, 485)], wood, sun, rnd, 8)
    s += beam([(500, 360), (1100, 340), (1100, 380), (500, 400)], wood, sun, rnd, 5)
    for i in range(12):
        s += cluster(rnd.uniform(420, 1180), rnd.uniform(430, 470), rnd.randint(2, 3), rnd.uniform(7, 10), 1, rnd)
    # أعمدة الواجهة
    s += beam([(230, 330), (360, 300), (385, H), (205, H)], wood, sun, rnd, 18)
    s += beam([(1250, 280), (1390, 340), (1420, H), (1260, H)], wood, sun, rnd, 18)
    # عوارض علوية كبيرة
    s += beam([(0, 240), (210, 330), (170, 420), (0, 340)], wood, sun, rnd, 10)
    s += beam([(380, 170), (1600, -20), (1600, 70), (400, 260)], wood, sun, rnd, 22)
    s += beam([(1130, 240), (1600, 60), (1600, 330), (1330, 400)], wood, sun, rnd, 22)
    s += vine(260, 350, 190, 900, 34, rnd) + vine(1330, 380, 1380, 900, 30, rnd)
    for _ in range(7):
        x = rnd.uniform(0, W)
        s += vine(x, rnd.uniform(0, 80), x + rnd.uniform(-300, 300), rnd.uniform(120, 260), rnd.uniform(5, 11), rnd)
    # عناقيد كبيرة في الواجهة مع إضاءة حافة دافئة
    for x, y, rows, r in ((130, 110, 8, 20), (440, 150, 9, 23), (880, 70, 7, 19), (1090, 60, 8, 20), (1210, 300, 7, 18),
                          (40, 400, 5, 14), (1540, 330, 5, 15), (660, 120, 6, 15)):
        s += cluster(x + rnd.uniform(-20, 20), y, rows, r, 1, rnd).replace('fill="#fff" opacity=".10"', 'fill="url(#rim)" opacity=".9"')
    for _ in range(16):
        s += leaf(rnd.uniform(0, W), rnd.uniform(40, 330), rnd.uniform(60, 100), rnd.uniform(130, 230), leaf_c, leaf_d)
    return s + "</svg>"


def big_cluster(sky, grape, leafc, seed):
    rnd = random.Random(seed)
    leaf_c, leaf_d = leafc
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice"><defs>{defs(sky, grape, 1)}</defs>'
    s += f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    for _ in range(26):   # بقع ضوء ناعمة
        s += f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, H):.0f}" r="{rnd.uniform(20, 90):.0f}" fill="#fff" opacity="{rnd.uniform(.04, .1):.2f}"/>'
    s += f'<path d="M-50 60 Q{W * .5} 170 {W + 50} 40" stroke="#4d3a1a" stroke-width="34" fill="none" stroke-linecap="round"/>'
    for i in range(30):
        s += leaf(rnd.uniform(0, W), rnd.uniform(60, 160), rnd.uniform(130, 220), rnd.uniform(140, 220), leaf_c, leaf_d)
    for x, y, rows, r in ((250, 210, 7, 34), (W - 270, 190, 8, 36), (W * .5 - 20, 120, 4, 22), (60, 330, 4, 24), (W - 70, 380, 4, 24)):
        s += cluster(x, y, rows, r, 1, rnd)
    s += "</svg>"
    return s


def vineyard(sky, sun, grape, leafc, seed):
    rnd = random.Random(seed)
    leaf_c, leaf_d = leafc
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice"><defs>{defs(sky, grape, 1)}</defs>'
    s += f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    hz = H * .5
    s += f'<circle cx="{W * .5}" cy="{hz - 20}" r="120" fill="{sun}"/><circle cx="{W * .5}" cy="{hz - 20}" r="220" fill="{sun}" opacity=".25"/>'
    s += f'<path d="M0 {hz} L{W} {hz} V{H} H0Z" fill="{leaf_d}"/>'
    # صفوف الكرم بمنظور
    for k in range(-9, 10):
        x0 = W * .5 + k * 22
        x1 = W * .5 + k * 260
        s += f'<path d="M{x0} {hz} L{x1 - 70} {H} L{x1 + 70} {H} L{x0 + 6} {hz}Z" fill="{leaf_c}" opacity="{.55 if k % 2 else .85}"/>'
    for i in range(70):
        t = rnd.random() ** 2
        y = hz + t * (H - hz)
        x = W * .5 + rnd.choice((-1, 1)) * (30 + t * 760) * rnd.uniform(.2, 1)
        s += f'<circle cx="{x:.0f}" cy="{y + 12 * (1 + t * 3):.0f}" r="{4 + t * 15:.0f}" fill="url(#g1)"/>'
    s += "</svg>"
    return s


G = ("#8b5cf6", "#4c1d95", "#1e1b4b")      # عنب أسود
GG = ("#bef264", "#65a30d", "#365314")     # عنب أخضر
GR = ("#fb7185", "#9f1239", "#3b0764")     # عنب أحمر
LF = ("#a3b83a", "#3a4a12")
SCENES = {
    "pergola-sunset":  lambda: pergola("p", ["#3b0764", "#be185d", "#fb923c"], "#fdba74", G, LF, 1),
    "pergola-ember":   lambda: pergola("p", ["#431407", "#c2410c", "#fcd34d"], "#fde68a", GR, LF, 2),
    "pergola-rose":    lambda: pergola("p", ["#4c1d95", "#c026d3", "#fda4af"], "#ffe4e6", G, LF, 3),
    "pergola-dawn":    lambda: pergola("p", ["#1e3a8a", "#8b5cf6", "#fde68a"], "#fef3c7", GG, LF, 4),
    "pergola-gold":    lambda: pergola("p", ["#78350f", "#d97706", "#fef9c3"], "#fffbeb", GR, LF, 5),
    "pergola-teal":    lambda: pergola("p", ["#042f2e", "#0f766e", "#fde68a"], "#fef08a", G, LF, 6),
    "pergola-dusk":    lambda: pergola("p", ["#020617", "#5b21b6", "#f97316"], "#fb923c", GR, LF, 7),
    "pergola-night":   lambda: pergola("p", ["#020617", "#1e1b4b", "#4c1d95"], "#c7d2fe", G, ("#166534", "#052e16"), 8),
    "pergola-green":   lambda: pergola("p", ["#052e16", "#15803d", "#fef08a"], "#fef9c3", GG, LF, 9),
    "pergola-wine":    lambda: pergola("p", ["#2e0219", "#9f1239", "#fdba74"], "#fed7aa", GR, LF, 10),
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, fn in SCENES.items():
        open(os.path.join(OUT, n + ".svg"), "w").write(fn())
        print(n, os.path.getsize(os.path.join(OUT, n + ".svg")))
