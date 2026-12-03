# Cairn's own feelings wheel: six big feelings in the middle, closer words around the edge.
import math

# (big feeling, dark, light, lighter, [(closer word, [two more specific words]), ...])
WHEEL = [
  ("Glad", "#D48A2E", "#EBCDB4", "#F6E8DC", [
    ("grateful", ["appreciative", "moved"]), ("proud", ["confident", "accomplished"]),
    ("hopeful", ["optimistic", "encouraged"]), ("excited", ["eager", "energized"]),
    ("playful", ["silly", "free"]), ("loved", ["cared for", "close"])]),
  ("Calm", "#4F8A5B", "#C9D6C2", "#E5ECE1", [
    ("relaxed", ["at ease", "rested"]), ("content", ["satisfied", "fulfilled"]),
    ("safe", ["secure", "protected"]), ("present", ["focused", "aware"]),
    ("relieved", ["unburdened", "lighter"]), ("grounded", ["steady", "centered"])]),
  ("Sad", "#3E6E9C", "#C4D0DA", "#E3E9EE", [
    ("lonely", ["isolated", "unseen"]), ("let down", ["disappointed", "discouraged"]),
    ("grieving", ["heartbroken", "missing"]), ("tired", ["drained", "worn out"]),
    ("empty", ["numb", "hollow"]), ("left out", ["excluded", "ignored"])]),
  ("Angry", "#B4442F", "#E2BBAF", "#F2DED8", [
    ("frustrated", ["blocked", "impatient"]), ("resentful", ["bitter", "slighted"]),
    ("irritated", ["annoyed", "on edge"]), ("jealous", ["envious", "threatened"]),
    ("betrayed", ["hurt", "used"]), ("fed up", ["done", "disrespected"])]),
  ("Afraid", "#6E5AA0", "#D3CCDD", "#EAE6EF", [
    ("anxious", ["restless", "tense"]), ("worried", ["uneasy", "doubtful"]),
    ("overwhelmed", ["buried", "scattered"]), ("insecure", ["unsure", "inadequate"]),
    ("stuck", ["trapped", "helpless"]), ("nervous", ["jittery", "on guard"])]),
  ("Ashamed", "#2F7E7B", "#C5CBC6", "#E3E6E3", [
    ("embarrassed", ["awkward", "self-conscious"]), ("guilty", ["sorry", "remorseful"]),
    ("not enough", ["worthless", "inferior"]), ("exposed", ["vulnerable", "judged"]),
    ("regretful", ["heavy", "conflicted"]), ("small", ["invisible", "powerless"])]),
]

def _mix(hexc, t):
    """Blend a color toward warm white. t=0 is the color, t=1 is white."""
    r, g, b = (int(hexc[i:i+2], 16) for i in (1, 3, 5))
    w = (251, 247, 238)
    return "#%02X%02X%02X" % tuple(round(c + (wc - c) * t) for c, wc in zip((r, g, b), w))

def _pt(cx, cy, r, a):
    return cx + r * math.cos(a), cy + r * math.sin(a)

def _sector(cx, cy, r1, r2, a1, a2, fill):
    x1, y1 = _pt(cx, cy, r2, a1); x2, y2 = _pt(cx, cy, r2, a2)
    x3, y3 = _pt(cx, cy, r1, a2); x4, y4 = _pt(cx, cy, r1, a1)
    big = 1 if a2 - a1 > math.pi else 0
    return (f'<path d="M{x1:.1f},{y1:.1f} A{r2},{r2} 0 {big} 1 {x2:.1f},{y2:.1f} '
            f'L{x3:.1f},{y3:.1f} A{r1},{r1} 0 {big} 0 {x4:.1f},{y4:.1f} Z" fill="{fill}" stroke="#FBF8F1" stroke-width="1.6"/>')

def _label(cx, cy, r, a, text, size, color, weight=400, serif=False):
    x, y = _pt(cx, cy, r, a)
    deg = math.degrees(a)
    if 90 < deg % 360 < 270:
        deg += 180
    fam = "'Crimson Pro', Georgia, serif" if serif else "'DM Sans', Helvetica, Arial, sans-serif"
    return (f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({deg:.1f} {x:.1f} {y:.1f})" text-anchor="middle" '
            f'dominant-baseline="central" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{color}">{text}</text>')

def wheel_svg(size="100%"):
    cx = cy = 330
    r0, r1, r2, r3 = 54, 136, 224, 326
    out = [f'<svg class="fwheel" viewBox="-12 -12 684 684" width="{size}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="Feelings wheel. Six big feelings in the middle, closer words around them, and more specific words at the edge.">']
    n = len(WHEEL); seg = 2 * math.pi / n; start = -math.pi / 2 - seg / 2
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r3 + 12}" fill="#E4D8C3"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r3 + 12}" fill="none" stroke="#C9B898" stroke-width="1.5"/>')
    for i, (core, dark, _l, _ll, words) in enumerate(WHEEL):
        light, lighter = _mix(dark, 0.42), _mix(dark, 0.70)
        a1 = start + i * seg
        out.append(_sector(cx, cy, r0, r1, a1, a1 + seg, dark))
        sub = seg / len(words)
        for j, (w, outer) in enumerate(words):
            b1 = a1 + j * sub
            out.append(_sector(cx, cy, r1, r2, b1, b1 + sub, light))
            out.append(_label(cx, cy, (r1 + r2) / 2, b1 + sub / 2, w, 13.5, "#17201B", 600))
            sub2 = sub / len(outer)
            for k, o in enumerate(outer):
                c1 = b1 + k * sub2
                out.append(_sector(cx, cy, r2, r3, c1, c1 + sub2, lighter))
                out.append(_label(cx, cy, (r2 + r3) / 2, c1 + sub2 / 2, o, 12, "#17201B", 500))
        out.append(_label(cx, cy, (r0 + r1) / 2, a1 + seg / 2, core, 17, "#FBF8F1", 400, serif=True))
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r0 - 1}" fill="#1E2B24"/>')
    out.append(f'<text x="{cx}" y="{cy - 8}" text-anchor="middle" font-family="\'Crimson Pro\', Georgia, serif" font-size="14.5" fill="#EFE8DA">Right now</text>')
    out.append(f'<text x="{cx}" y="{cy + 12}" text-anchor="middle" font-family="\'Crimson Pro\', Georgia, serif" font-style="italic" font-size="14.5" fill="#D9A27A">I feel...</text>')
    out.append('</svg>')
    return "".join(out)

WHEEL_HOW = ("Most of us have about five words for what we feel. Start in the middle with the big one, "
             "then move out, ring by ring, and look for the word that fits a little closer. The closer the word, "
             "the easier it is to know what you need. Nothing here is good or bad. It's just where you're at.")
