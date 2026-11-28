# Cairn workbook. Edit conversations.py (shared with the weekly pages), then: cd workbook && python3 build.py && python3 ../weeks.py
import itertools, sys
OUT = "../files/cairn-workbook-r8m4.pdf"
from weasyprint import HTML
_n = itertools.count(1)
def fid(p="f"): return f"{p}{next(_n)}"
def area(label, h=1.0):
    return f'<div class="q"><label>{label}</label><textarea name="{fid()}" style="height:{h}in"></textarea></div>'
def checks(items):
    return '<div class="checks">' + "".join(f'<div class="ck"><input type="checkbox" name="{fid("c")}"><span>{i}</span></div>' for i in items) + '</div>'

from conversations import CONVERSATIONS

P = []
P.append('''<section class="cover">
  <img class="stones" src="cairn-men-mark-stone.svg" alt="">
  <img class="logo" src="cairn-men-logo-cream.svg" alt="Cairn, a gathering of men">
  <div class="ctitle">The Cairn Workbook</div>
  <div class="csub">A companion for the road</div>
  <div class="cfoot">CAIRNMEN.COM</div>
</section>''')
P.append('''<section class="page">
  <div class="eyebrow">Welcome</div>
  <h1>Glad you're <em>here.</em></h1>
  <p class="lead">This is yours. Write in it, scribble in it, skip pages. However you want to use it.</p>
  <p>Showing up already took something. A lot of us were never taught how to talk about what's going on inside, or we learned it wasn't safe to. I know I did. So go slow. You can't do this work slow enough.</p>
  <p>Each week has a few things we might talk about, a few things to try on, and some space to write. Keep what fits and leave what doesn't. Some weeks you'll fill pages. Some weeks you'll just show up. Both count.</p>
  <p>A few things we carry every week. Lay a brick and celebrate it, no matter how small. Stay curious. Speak from your own experience. Hold space for each other, and for yourself. Let it be uncomfortable sometimes. That's usually where the growth is.</p>
  <p>Nobody reads this but you, unless you choose to share it.</p>
  <p class="sign">With love,<br>Jason</p>
  <div class="rule"></div>
  <div class="eyebrow">Your name</div>
  <input class="nameline" type="text" name="name">
</section>''')
P.append('<section class="page"><div class="eyebrow">Before we start</div><h1>Where I&rsquo;m <em>starting.</em></h1><p class="lead">Come back to this page at the end and see what&rsquo;s changed.</p>'
  + area("How I'm doing right now, honestly...", 1.6)
  + area("What brought me here...", 1.6)
  + area("What I'm hoping for, if anything...", 1.6) + '</section>')
for i,(title, opener, themes, further, qs) in enumerate(CONVERSATIONS, 1):
    tone = "dark" if i % 2 else "light"
    P.append(f'''<section class="page">
  <div class="band {tone}"><div class="bnum">{i:02d}</div><div class="btitle">{title}</div></div>
  <p class="opener">{opener}</p>
  <div class="two">
    <div><div class="mini">What we might talk about</div><ul class="themes">{"".join(f"<li>{t}</li>" for t in themes)}</ul></div>
    <div><div class="mini">If you want to go further</div><div class="mini-note">Pick one, some, or none.</div>{checks(further)}</div>
  </div>
  {area("Notes", 3.3)}
</section>''')
    P.append('<section class="page"><div class="eyebrow">' + f'{i:02d} &middot; {title}' + '</div><h2>Reflections</h2>'
      + "".join(area(q, 1.45) for q in qs)
      + area("A brick I laid this week...", 1.0) + '</section>')
P.append('<section class="page"><div class="eyebrow">Looking back</div><h1>Where I <em>am now.</em></h1><p class="lead">Read your first pages again before you write.</p>'
  + area("What's different from when I started...", 1.6)
  + area("What I want to remember...", 1.6)
  + area("What I'd tell a man thinking about joining...", 1.6) + '</section>')
rows = "".join(f'<tr><td><input type="text" name="{fid()}"></td><td><input type="text" name="{fid()}"></td></tr>' for _ in range(10))
P.append(f'''<section class="page"><div class="eyebrow">Stay in touch</div><h1>The men <em>I walked with.</em></h1>
  <table><thead><tr><th style="width:45%">Name</th><th>Phone or email</th></tr></thead><tbody>{rows}</tbody></table>
  {area("Notes", 2.0)}
  <p class="end">Cairn &middot; A gathering of men &middot; cairnmen.com</p></section>''')

CSS = '''
@font-face { font-family: "Cinzel"; src: url("/home/claude/brand/fonts/Cinzel-500.ttf"); }
@page { size: Letter; margin: 0.65in 0.7in 0.7in; @bottom-center { content: counter(page); font-family: "DM Sans"; font-size: 7.5pt; color: #8E9A78; letter-spacing: .15em; } }
@page :first { margin: 0; @bottom-center { content: none; } }
body { font-family: "DM Sans"; color: #23261F; font-size: 10.5pt; line-height: 1.55; margin: 0; }
.page { page-break-before: always; }
.cover { height: 11in; background: linear-gradient(160deg, #23261F, #343A2E 70%, #4A5340); color: #EFE8DA; position: relative; overflow: hidden; text-align: center; }
.cover .stones { position: absolute; width: 6.2in; right: -1.4in; bottom: -0.6in; opacity: .08; }
.cover .logo { width: 2.6in; margin-top: 2.5in; }
.ctitle { font-family: "Crimson Text"; font-size: 40pt; margin-top: .55in; }
.csub { font-family: "Crimson Text"; font-style: italic; font-size: 17pt; color: #D9CBB4; margin-top: 4pt; }
.cfoot { position: absolute; bottom: .6in; left: 0; right: 0; font-size: 7.5pt; letter-spacing: .3em; color: #8E9A78; }
.eyebrow, .mini { font-size: 7.5pt; letter-spacing: .26em; text-transform: uppercase; color: #5E6B4C; font-weight: 600; }
h1 { font-family: "Crimson Text"; font-weight: 400; font-size: 34pt; line-height: 1.05; margin: 6pt 0 10pt; }
h1 em, h2 em { color: #7A6A55; }
h2 { font-family: "Crimson Text"; font-weight: 400; font-size: 26pt; margin: 4pt 0 12pt; }
.lead, .opener { font-family: "Crimson Text"; font-size: 15pt; line-height: 1.35; color: #3A4032; }
.opener { font-style: italic; margin: 14pt 0 12pt; font-size: 17pt; }
.sign { font-family: "Crimson Text"; font-style: italic; font-size: 16pt; color: #5E6B4C; }
.rule { height: .6pt; background: #C8C0AE; margin: 26pt 0 14pt; }
.nameline { width: 100%; border: 0; border-bottom: .6pt solid #8E9A78; height: 22pt; font-size: 12pt; background: transparent; }
.band { border-radius: 4pt; padding: 26pt 24pt; }
.band.dark { background: linear-gradient(125deg, #23261F, #3A4032); color: #EFE8DA; }
.band.light { background: linear-gradient(125deg, #DDE2CF, #E9DCCB); color: #23261F; }
.bnum { font-size: 8pt; letter-spacing: .3em; color: #8E9A78; }
.btitle { font-family: "Crimson Text"; font-size: 36pt; line-height: 1.05; margin-top: 6pt; }
.two { display: flex; gap: 22pt; margin-bottom: 10pt; }
.two > div { flex: 1; }
.themes { margin: 6pt 0 0; padding-left: 14pt; }
.themes li { margin-bottom: 4pt; }
.mini-note { font-size: 8.5pt; color: #7A6A55; margin: 2pt 0 4pt; font-style: italic; }
.checks .ck { display: flex; gap: 7pt; align-items: flex-start; margin: 5pt 0; }
.checks input { width: 10pt; height: 10pt; margin-top: 2pt; }
.q { margin: 10pt 0; }
.q label { display: block; font-family: "Crimson Text"; font-size: 13.5pt; font-weight: 600; margin-bottom: 4pt; }
textarea { width: 100%; border: .6pt solid #C8C0AE; background: #F7F3EC; border-radius: 4pt; font-family: "DM Sans"; font-size: 10pt; padding: 5pt; }
table { width: 100%; border-collapse: collapse; margin: 10pt 0; }
th { text-align: left; font-size: 7.5pt; letter-spacing: .2em; text-transform: uppercase; color: #5E6B4C; padding: 4pt 0; border-bottom: .8pt solid #8E9A78; }
td { border-bottom: .5pt solid #D8D0C0; height: 22pt; }
td input { width: 96%; border: 0; height: 18pt; background: transparent; }
.end { text-align: center; font-size: 7.5pt; letter-spacing: .25em; color: #8E9A78; margin-top: 24pt; text-transform: uppercase; }
'''
html = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(P)}</body></html>'
import os
os.makedirs("../files", exist_ok=True)
HTML(string=html, base_url=".").write_pdf(OUT, pdf_forms=True)
print("ok")
