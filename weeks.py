# Builds the hidden weekly pages (/w/<slug>/) and the workbook preview on the home page,
# from workbook/conversations.py. Run: python3 weeks.py
import os, re, sys, hashlib
sys.path.insert(0, "workbook")
from conversations import CONVERSATIONS

WORKBOOK = "files/cairn-workbook-r8m4.pdf"
def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
def ver(*fs): return hashlib.md5(b"".join(open(f, "rb").read() for f in fs)).hexdigest()[:8]
V = ver("css/style.css", "css/cairn.css"); J = ver("js/main.js")
N = len(CONVERSATIONS)

def page(i, title, opener, themes, further, qs):
    prev_ = f'<a href="../{slug(CONVERSATIONS[i-2][0])}/">&larr; {CONVERSATIONS[i-2][0]}</a>' if i > 1 else '<span></span>'
    next_ = f'<a href="../{slug(CONVERSATIONS[i][0])}/">{CONVERSATIONS[i][0]} &rarr;</a>' if i < N else '<span></span>'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<title>{title} | Cairn</title>
<link rel="icon" href="../../img/cairn-men-mark.svg" type="image/svg+xml">
<link href="https://fonts.googleapis.com/css2?family=Crimson+Text:ital,wght@0,400;0,600;1,400;1,600&family=Cinzel:wght@500&family=DM+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../css/style.css?v={V}">
<link rel="stylesheet" href="../../css/cairn.css?v={V}">
</head>
<body class="cairn">
<header class="head"><div class="wrap">
  <a class="brand" href="../../" aria-label="Cairn home"><img src="../../img/cairn-men-horizontal-ink.svg" alt="Cairn, a gathering of men" style="height:50px;width:auto"></a>
  <a class="btn" href="../../{WORKBOOK}" download>Workbook</a>
</div></header>
<main>
<section class="hero small c-hero">
  <div class="orbs c-orbs" aria-hidden="true"><span></span><span></span><span></span></div>
  <div class="inner">
    <p class="eyebrow">Week {i:02d} of {N:02d}</p>
    <h1>{title}</h1>
    <p class="lede">{opener}</p>
  </div>
</section>
<section class="sec c-sand">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">This week</p><h2>What we might <em>talk about</em></h2></div></div>
    <ul class="main fit-list one reveal">{"".join(f"<li>{t}</li>" for t in themes)}</ul>
  </div>
</section>
<section class="sec c-moss">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">Only if you want</p><h2>Going <em>further</em></h2><p class="side-note">Pick one, some or none. Showing up is enough.</p></div></div>
    <ul class="main fit-list one reveal">{"".join(f"<li>{t}</li>" for t in further)}</ul>
  </div>
</section>
<section class="sec c-slate">
  <div class="wrap">
    <p class="eyebrow">To sit with</p>
    <h2>A few <em>questions</em></h2>
    <div class="steps three reveal">{"".join(f'<div class="step"><p class="c-q">{q}</p></div>' for q in qs)}</div>
    <p class="c-note">There's space for these on pages {2*i+2} and {2*i+3} of your workbook. <a href="../../{WORKBOOK}" download style="color:inherit">Download it here</a>.</p>
  </div>
</section>
<nav class="c-weeknav"><div class="wrap">{prev_}{next_}</div></nav>
</main>
<footer class="foot c-foot"><div class="wrap"><div class="fine"><span>&copy; 2026 Cairn</span><span>A peer group, not therapy or counseling.</span></div></div></footer>
<script src="../../js/main.js?v={J}"></script>
</body>
</html>'''

for i, c in enumerate(CONVERSATIONS, 1):
    d = f"w/{slug(c[0])}"; os.makedirs(d, exist_ok=True)
    open(f"{d}/index.html", "w").write(page(i, *c))

topics = "".join(f'<li><span class="n">{i:02d}</span>{c[0]}</li>' for i, c in enumerate(CONVERSATIONS, 1))
section = f'''<!-- WORKBOOK:START -->
<section class="sec c-sand" id="workbook">
  <div class="wrap c-wb">
    <div class="reveal">
      <p class="eyebrow">The workbook</p>
      <h2>Something to <em>write in.</em></h2>
      <p>Every man who joins a group gets the Cairn workbook. It's a quiet place for your own notes, with a few questions for each conversation and a few ideas if you want to go further. Nothing's required. Use it as much or as little as you like.</p>
      <p class="mini-h">What we talk about</p>
      <ol class="c-topics">{topics}</ol>
      <p class="small">Each group finds its own pace. These are a starting place, not a syllabus.</p>
    </div>
    <div class="c-wb-pages reveal">
      <img src="img/wb-cover.jpg" alt="The Cairn Workbook cover" loading="lazy">
      <img src="img/wb-anger.jpg" alt="A sample workbook page on anger" loading="lazy">
      <img src="img/wb-anger-reflect.jpg" alt="A sample reflections page" loading="lazy">
    </div>
  </div>
</section>
<!-- WORKBOOK:END -->'''
h = open("index.html").read()
if "<!-- WORKBOOK:START -->" in h:
    h = re.sub(r"<!-- WORKBOOK:START -->.*?<!-- WORKBOOK:END -->", section, h, flags=re.S)
else:
    h = h.replace('<section class="sec c-sand" id="about">', section + '\n\n<section class="sec c-sand" id="about">', 1)
open("index.html", "w").write(h)
print("weeks:", N); [print(f"  /w/{slug(c[0])}/") for c in CONVERSATIONS]
