#!/usr/bin/env python3
"""يولّد خلفيات صفحة الدخول (البند 114): مشاهد عنب بـSVG خفيف في static/img/login/."""
import math, os, random

W, H = 1600, 1000
OUT = os.path.join(os.path.dirname(__file__), "..", "static", "img", "login")


def cluster(cx, cy, n_rows, r, uid, rnd):
    """عنقود معلّق بشكل كتف ثم مخروط: حبّات متراكبة بظلّ وبريق وطبقة غبار ناعمة."""
    pts = []
    for row in range(n_rows + 3):
        prof = min(1.0, (row + 2.2) / 3.2) * max(.28, 1 - row / (n_rows + 3.5)) ** .8
        cnt = max(1, round((n_rows + 1) * prof * 1.15))
        for k in range(cnt):
            x = cx + (k - (cnt - 1) / 2) * r * 1.7 + rnd.uniform(-r * .18, r * .18)
            y = cy + row * r * 1.38 + rnd.uniform(-r * .15, r * .15)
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


def pergola(name, sky, sun, grape, leafc, seed):
    rnd = random.Random(seed)
    leaf_c, leaf_d = leafc
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice"><defs>{defs(sky, grape, 1)}</defs>'
    s += f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    s += f'<circle cx="{W * .5}" cy="{H * .58}" r="130" fill="{sun}" opacity=".9"/><circle cx="{W * .5}" cy="{H * .58}" r="230" fill="{sun}" opacity=".25"/>'
    for k in range(-6, 7):
        a1, a2 = math.radians(k * 14 - 5), math.radians(k * 14 + 5)
        s += f'<path d="M{W * .5} {H * .58} L{W * .5 + math.sin(a1) * 2200:.0f} {H * .58 - math.cos(a1) * 2200:.0f} L{W * .5 + math.sin(a2) * 2200:.0f} {H * .58 - math.cos(a2) * 2200:.0f}Z" fill="{sun}" opacity=".10"/>'
    s += f'<path d="M0 {H * .66} Q{W * .25} {H * .56} {W * .5} {H * .64} T{W} {H * .62} V{H} H0Z" fill="{leaf_d}" opacity=".85"/>'
    s += f'<path d="M0 {H * .74} Q{W * .3} {H * .68} {W * .6} {H * .75} T{W} {H * .72} V{H} H0Z" fill="{leaf_d}"/>'
    # أعمدة وعوارض العريشة
    for x in (60, W - 60):
        s += f'<rect x="{x - 18}" y="120" width="36" height="{H}" fill="#3b2a14"/>'
    for y in (90, 150):
        s += f'<rect x="0" y="{y}" width="{W}" height="26" fill="#4a3519"/>'
    for x in range(120, W, 190):
        s += f'<rect x="{x}" y="70" width="22" height="130" fill="#4a3519"/>'
    # ورق متدلٍ في الأعلى وعناقيد معلّقة (الوسط فارغ ليبقى صندوق الدخول واضحاً)
    for i in range(46):
        x = rnd.uniform(0, W)
        s += leaf(x, rnd.uniform(110, 230), rnd.uniform(90, 160), rnd.uniform(150, 210), leaf_c, leaf_d)
    for x in list(range(110, 520, 120)) + list(range(1090, 1500, 120)):
        s += cluster(x + rnd.uniform(-30, 30), rnd.uniform(250, 360), rnd.randint(4, 6), rnd.uniform(17, 24), 1, rnd)
    s += "</svg>"
    return s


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


G = ("#e9d5ff", "#7e22ce", "#3b0764")      # عنب أسود
GG = ("#ecfccb", "#84cc16", "#3f6212")     # عنب أخضر
GR = ("#fecdd3", "#e11d48", "#4c1d95")     # عنب أحمر
LF = ("#4d7c0f", "#1a2e05")
SCENES = {
    "pergola-sunset":  lambda: pergola("p", ["#7c2d12", "#ea580c", "#fbbf24"], "#fde68a", G, LF, 1),
    "pergola-crimson": lambda: pergola("p", ["#3b0764", "#be185d", "#fb923c"], "#fed7aa", GG, LF, 2),
    "pergola-gold":    lambda: pergola("p", ["#78350f", "#d97706", "#fef3c7"], "#fffbeb", GR, ("#65a30d", "#2a3a0a"), 3),
    "pergola-rose":    lambda: pergola("p", ["#4c1d95", "#e879f9", "#fecdd3"], "#fff1f2", G, ("#65a30d", "#14301a"), 4),
    "pergola-dawn":    lambda: pergola("p", ["#1e3a8a", "#a78bfa", "#fde68a"], "#fffbeb", GG, ("#65a30d", "#14301a"), 5),
    "pergola-dusk":    lambda: pergola("p", ["#020617", "#6d28d9", "#f97316"], "#fdba74", GR, ("#166534", "#052e16"), 6),
    "pergola-night":   lambda: pergola("p", ["#020617", "#1e1b4b", "#4c1d95"], "#e0e7ff", G, ("#166534", "#052e16"), 7),
    "cluster-black":   lambda: big_cluster(["#faf5ff", "#e9d5ff"], G, ("#65a30d", "#365314"), 8),
    "cluster-green":   lambda: big_cluster(["#fefce8", "#d9f99d"], GG, ("#4d7c0f", "#1a2e05"), 9),
    "vineyard-sunset": lambda: vineyard(["#4c1d95", "#db2777", "#fb923c"], "#fef08a", G, LF, 10),
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, fn in SCENES.items():
        open(os.path.join(OUT, n + ".svg"), "w").write(fn())
        print(n, os.path.getsize(os.path.join(OUT, n + ".svg")))
