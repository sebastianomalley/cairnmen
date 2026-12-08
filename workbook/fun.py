import random

def _smooth(pts):
    """Catmull-Rom curve through the points, as an SVG path."""
    d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C {c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d

def trail_map(titles):
    """A switchback trail up the page: one stop a week, the overlook halfway, labels on the outside."""
    W, H = 500, 640
    N = len(titles); half = N // 2; step = 47 * 12 / N
    xs = [170, 330]
    pts = [(250, H - 18)]
    stops = []
    for i in range(N):
        y = H - 62 - i * step - (14 if i >= half else 0)
        x = xs[i % 2] + random.Random(i).uniform(-12, 12)
        stops.append((x, y)); pts.append((x, y))
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg">',
           f'<path d="{_smooth(pts)}" fill="none" stroke="#C9BFAE" stroke-width="2.4" stroke-dasharray="0.5 7" stroke-linecap="round"/>']
    for i, (x, y) in enumerate(stops):
        left = (i % 2 == 0)
        tx = x - 20 if left else x + 20
        anchor = "end" if left else "start"
        out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="11" ry="7" fill="#FFFFFF" stroke="#B0713E" stroke-width="1.5"/>')
        out.append(f'<text x="{tx:.1f}" y="{y-4:.1f}" text-anchor="{anchor}" font-family="DM Sans" font-size="7" letter-spacing="1.6" fill="#B0713E">WEEK {i+1:02d}</text>')
        out.append(f'<text x="{tx:.1f}" y="{y+10:.1f}" text-anchor="{anchor}" font-family="Crimson Text" font-size="13.5" fill="#1F2823">{titles[i]}</text>')
    oy = (stops[half - 1][1] + stops[half][1]) / 2
    out.append(f'<line x1="70" y1="{oy:.1f}" x2="430" y2="{oy:.1f}" stroke="#E2D6C5" stroke-width="1" stroke-dasharray="3 4"/>')
    out.append(f'<path d="M 244 {oy+6:.1f} L 250 {oy-5:.1f} L 256 {oy+6:.1f} Z" fill="#B0713E"/>')
    out.append(f'<text x="436" y="{oy+4:.1f}" font-family="Crimson Text" font-style="italic" font-size="13" fill="#8A5A30">Aid station</text>')
    out.append(f'<text x="250" y="{H-2}" text-anchor="middle" font-family="DM Sans" font-size="7" letter-spacing="2.4" fill="#87918B">TRAILHEAD</text>')
    # a small cairn at the summit
    sy = stops[-1][1] + 4
    for k, (rw, rh) in enumerate([(16, 6), (12, 5), (8, 4.2)]):
        out.append(f'<ellipse cx="{110 + k*1.5:.1f}" cy="{sy - k*10:.1f}" rx="{rw}" ry="{rh}" fill="#B0713E" opacity="{.9 - k*.15:.2f}"/>')
    out.append('</svg>')
    return "".join(out)

def _stone(cx, cy, rx, ry, rnd):
    """A rounded, slightly lumpy stone: an ellipse with each side nudged a little."""
    K = 0.62
    t = ry * rnd.uniform(.9, 1.15); bt = ry * rnd.uniform(.8, 1.0)
    l = rx * rnd.uniform(.92, 1.05); r = rx * rnd.uniform(.92, 1.05)
    sh = rnd.uniform(-.15, .15) * rx
    tilt = rnd.uniform(-2.5, 2.5)
    d = (f"M {cx-l:.1f} {cy:.1f} "
         f"C {cx-l:.1f} {cy-t*K:.1f} {cx-l*K+sh:.1f} {cy-t:.1f} {cx+sh:.1f} {cy-t:.1f} "
         f"C {cx+r*K+sh:.1f} {cy-t:.1f} {cx+r:.1f} {cy-t*K:.1f} {cx+r:.1f} {cy:.1f} "
         f"C {cx+r:.1f} {cy+bt*K:.1f} {cx+r*K:.1f} {cy+bt:.1f} {cx:.1f} {cy+bt:.1f} "
         f"C {cx-l*K:.1f} {cy+bt:.1f} {cx-l:.1f} {cy+bt*K:.1f} {cx-l:.1f} {cy:.1f} Z")
    return f'<path transform="rotate({tilt:.1f} {cx:.1f} {cy:.1f})" d="{d}" fill="#FFFFFF" stroke="#B0713E" stroke-width="1.4"/>'

def cairn_tracker(n=10):
    """Outlined stones, one per week, stacked into a cairn, numbered from the bottom, ready to color in."""
    rnd = random.Random(11)
    W, H = 380, 600
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg">',
           f'<line x1="40" y1="{H-14}" x2="{W-40}" y2="{H-14}" stroke="#D9CFBF" stroke-width="1.2"/>']
    y = H - 14
    k = 12 / n
    for i in range(n):
        rx = 120 - i * 7.2 * k + rnd.uniform(-9, 9)
        ry = (21 - i * 0.6 * k) * k ** 0.5
        cx = W / 2 + rnd.uniform(-10, 10)
        y -= ry
        out.append(_stone(cx, y, rx, ry, rnd))
        out.append(f'<text x="{cx:.1f}" y="{y+3:.1f}" text-anchor="middle" font-family="DM Sans" font-size="8" letter-spacing="1.6" fill="#C9BFAE">{i+1:02d}</text>')
        y -= ry + 1
    out.append('</svg>')
    return "".join(out)

def progress(i, n=10):
    """A little trail of dots, one per week, with this week marked."""
    dots = []
    for k in range(1, n + 1):
        cls = "on" if k == i else ("past" if k < i else "")
        dots.append(f'<span class="pd {cls}"></span>')
        if k == n // 2:
            dots.append('<span class="pov">&#9650;</span>')
    return '<div class="prog">' + "".join(dots) + '</div>'


def _treeline(w, base, rnd, hmin, hmax, step, color, clear=None, cap=None):
    # Firs with stacked tiers, varied heights and gaps, so it reads as a forest
    parts = [f'<rect x="0" y="{base - 2:.1f}" width="{w}" height="60" fill="{color}"/>']
    x = rnd.uniform(-step, 0)
    while x < w + step:
        h = rnd.uniform(hmin, hmax)
        if cap and x > cap[0]: h = min(h, cap[1])
        if clear and clear[0] < x < clear[1]:
            x += step * rnd.uniform(0.55, 1.5); continue
        wid = h * rnd.uniform(0.42, 0.55)
        tiers = 3
        d = ""
        for t in range(tiers):
            top = base - h + t * h * 0.26
            bot = base - h * 0.08 if t == tiers - 1 else top + h * 0.42
            ww = wid * (0.45 + 0.28 * t)
            d += f"M{x:.1f} {top:.1f} L{x + ww / 2:.1f} {bot:.1f} L{x - ww / 2:.1f} {bot:.1f} Z "
        parts.append(f'<path d="{d}" fill="{color}"/><rect x="{x - 0.8:.1f}" y="{base - h * 0.12:.1f}" width="1.6" height="{h * 0.14:.1f}" fill="{color}"/>')
        x += step * rnd.uniform(0.55, 1.5)
    return "".join(parts)


def aid_scene(w=470, h=150, slim=False):
    """Header art for the aid station: dusk sky, ridge, tree lines, and a little aid tent with a flag."""
    rnd = random.Random(7)
    if slim:
        h = 70
    sky = ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
           '<stop offset="0" stop-color="#8A5A30"/><stop offset=".55" stop-color="#B0713E"/><stop offset="1" stop-color="#D9A26E"/></linearGradient>'
           '<radialGradient id="sun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#F4DDB8" stop-opacity=".95"/><stop offset="1" stop-color="#F4DDB8" stop-opacity="0"/></radialGradient></defs>')
    out = [sky, f'<rect width="{w}" height="{h}" fill="url(#sky)"/>']
    sx = w * 0.46
    out.append(f'<circle cx="{sx}" cy="{h*0.62}" r="{h*0.55}" fill="url(#sun)"/>')
    out.append(f'<circle cx="{sx}" cy="{h*0.66}" r="{h*0.13}" fill="#F6E6C8"/>')
    # far ridge
    out.append(f'<path d="M0 {h*0.7} Q{w*0.18} {h*0.5} {w*0.35} {h*0.64} T{w*0.7} {h*0.6} T{w} {h*0.58} L{w} {h} L0 {h} Z" fill="#6E5A3E" opacity=".55"/>')
    out.append(_treeline(w, h * 0.88, rnd, h * 0.16, h * 0.3, 15, "#4A5F4F", cap=(w * 0.6, h * 0.24)))
    out.append(_treeline(w, h * 0.99, rnd, h * 0.22, h * 0.5, 22, "#1E2B24", clear=None if slim else (w * 0.16 - 38, w * 0.16 + 52), cap=(w * 0.6, h * 0.36)))
    out.append(f'<rect y="{h*0.97}" width="{w}" height="{h*0.05}" fill="#1E2B24"/>')
    if not slim:
        # aid tent: canopy, two poles, a table, a flag on a pole
        tx, ty = w * 0.16, h * 0.9
        out.append(f'<g fill="#EFE8DA">'
                   f'<path d="M{tx-30} {ty-30} L{tx} {ty-44} L{tx+30} {ty-30} Z"/>'
                   f'<rect x="{tx-28}" y="{ty-30}" width="1.6" height="30"/><rect x="{tx+26.4}" y="{ty-30}" width="1.6" height="30"/>'
                   f'<rect x="{tx-20}" y="{ty-13}" width="40" height="2.4"/>'
                   f'<rect x="{tx-17}" y="{ty-11}" width="1.4" height="11"/><rect x="{tx+15.6}" y="{ty-11}" width="1.4" height="11"/>'
                   f'<rect x="{tx-12}" y="{ty-19}" width="4" height="6" rx=".8"/><rect x="{tx-5}" y="{ty-20}" width="4" height="7" rx=".8"/><rect x="{tx+3}" y="{ty-18}" width="5" height="5" rx="2.5"/>'
                   f'</g>'
                   f'<rect x="{tx+44}" y="{ty-50}" width="1.6" height="50" fill="#EFE8DA"/>'
                   f'<path d="M{tx+45.6} {ty-50} L{tx+64} {ty-45} L{tx+45.6} {ty-40} Z" fill="#B0713E" stroke="#EFE8DA" stroke-width=".8"/>')
    return f'<svg class="aidsvg" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">{"".join(out)}</svg>'
