# Cairn's own feelings wheel: six big feelings in the middle, closer words around the edge.
import math

WHEEL = [
  ("Glad",    "#C9895A", "#EBCDB4", ["grateful", "proud", "hopeful", "excited", "playful", "loved"]),
  ("Calm",    "#6F8A6A", "#C9D6C2", ["relaxed", "content", "safe", "present", "relieved", "grounded"]),
  ("Sad",     "#5D7486", "#C4D0DA", ["lonely", "let down", "grieving", "tired", "empty", "left out"]),
  ("Angry",   "#9C4E3B", "#E2BBAF", ["frustrated", "resentful", "irritated", "jealous", "betrayed", "fed up"]),
  ("Afraid",  "#7A6A8C", "#D3CCDD", ["anxious", "worried", "overwhelmed", "insecure", "stuck", "nervous"]),
  ("Ashamed", "#4E5A52", "#C5CBC6", ["embarrassed", "guilty", "not enough", "exposed", "regretful", "small"]),
]

def _pt(cx, cy, r, a):
    return cx + r * math.cos(a), cy + r * math.sin(a)

def _sector(cx, cy, r1, r2, a1, a2, fill):
    x1, y1 = _pt(cx, cy, r2, a1); x2, y2 = _pt(cx, cy, r2, a2)
    x3, y3 = _pt(cx, cy, r1, a2); x4, y4 = _pt(cx, cy, r1, a1)
    big = 1 if a2 - a1 > math.pi else 0
    return (f'<path d="M{x1:.1f},{y1:.1f} A{r2},{r2} 0 {big} 1 {x2:.1f},{y2:.1f} '
            f'L{x3:.1f},{y3:.1f} A{r1},{r1} 0 {big} 0 {x4:.1f},{y4:.1f} Z" fill="{fill}" stroke="#FBF8F1" stroke-width="2"/>')

def _label(cx, cy, r, a, text, size, color, weight=400, serif=False):
    x, y = _pt(cx, cy, r, a)
    deg = math.degrees(a)
    if 90 < deg % 360 < 270:
        deg += 180
    fam = "'Crimson Pro', Georgia, serif" if serif else "'DM Sans', Helvetica, Arial, sans-serif"
    return (f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({deg:.1f} {x:.1f} {y:.1f})" text-anchor="middle" '
            f'dominant-baseline="central" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{color}">{text}</text>')

def wheel_svg(size="100%"):
    cx = cy = 300
    r0, r1, r2 = 62, 150, 292
    out = [f'<svg class="fwheel" viewBox="0 0 600 600" width="{size}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="Feelings wheel. Six big feelings in the middle, each with closer words around the edge.">']
    n = len(WHEEL); seg = 2 * math.pi / n; start = -math.pi / 2 - seg / 2
    for i, (core, dark, light, words) in enumerate(WHEEL):
        a1 = start + i * seg; a2 = a1 + seg
        out.append(_sector(cx, cy, r0, r1, a1, a2, dark))
        sub = seg / len(words)
        for j, w in enumerate(words):
            b1 = a1 + j * sub
            out.append(_sector(cx, cy, r1, r2, b1, b1 + sub, light))
            out.append(_label(cx, cy, (r1 + r2) / 2 + 4, b1 + sub / 2, w, 15, "#23302A"))
        out.append(_label(cx, cy, (r0 + r1) / 2, a1 + seg / 2, core, 19, "#FBF8F1", 400, serif=True))
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r0 - 2}" fill="#1E2B24"/>')
    out.append(f'<text x="{cx}" y="{cy - 9}" text-anchor="middle" font-family="\'Crimson Pro\', Georgia, serif" font-size="17" fill="#EFE8DA">Right now</text>')
    out.append(f'<text x="{cx}" y="{cy + 13}" text-anchor="middle" font-family="\'Crimson Pro\', Georgia, serif" font-style="italic" font-size="17" fill="#D9A27A">I feel...</text>')
    out.append('</svg>')
    return "".join(out)

WHEEL_HOW = ("Most of us have about five words for what we feel. Start in the middle with the big one, "
             "then move out and look for the word that fits a little closer. The closer the word, "
             "the easier it is to know what you need. Nothing here is good or bad. It's just where you're at.")
