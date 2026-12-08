# Cairn workbook. Edit conversations.py (shared with the weekly pages), then: cd workbook && python3 build.py && python3 ../weeks.py
import itertools, sys
OUT = "../files/cairn-workbook-r8m4.pdf"
from weasyprint import HTML
_n = itertools.count(1)
def fid(p="f"): return f"{p}{next(_n)}"
def area(label, h=1.0):
    # Standard sizes so every page feels the same: 3, 4 or 5 lines, or a big open space
    if h <= 0.7: lines = 3
    elif h <= 1.1: lines = 4
    elif h <= 1.8: lines = 5
    else: lines = round(h * 72 / 20)
    pt = lines * 20
    return f'<div class="q"><label>{label}</label>' + lined(pt) + '</div>'
def lined(pt, cls=""):
    rules = "".join('<div class="rl"></div>' for _ in range(int(pt // 20)))
    return f'<div class="lined {cls}" style="height:{pt}pt">{rules}<textarea name="{fid()}"></textarea></div>'
def checks(items):
    return '<div class="checks">' + "".join(f'<div class="ck"><input type="checkbox" name="{fid("c")}"><span>{i}</span></div>' for i in items) + '</div>'

from conversations import CONVERSATIONS

from conversations import WORKBOOK, WARMUP, ASIDE
from fun import trail_map, cairn_tracker, progress, aid_scene
from wheel import wheel_svg, WHEEL_HOW
SIG = open('sig.svg').read()

P = []
P.append('''<section class="cover">
  <div class="glow"></div>
  <img class="mark" src="cairn-men-mark-cream.svg" alt="">
  <div class="cname">CAIRN</div>
  <div class="ctag">A GATHERING OF MEN</div>
  <div class="crule"></div>
  <div class="ctitle">The Path</div>
  <div class="csub">Ten conversations for a small group of men</div>
  <div class="ced">Founding Group &middot; Program Workbook</div>
  <div class="cfoot">EST. 2026 &middot; CAIRNMEN.COM</div>
</section>''')
P.append('''<section class="page inside-cover">
  <div class="found">
    <div class="ftitle">If you find this workbook</div>
    <div class="fsub">Please return it to</div>
    <input class="fline" type="text" name="found1"><input class="fline" type="text" name="found2"><input class="fline" type="text" name="found3"><input class="fline" type="text" name="found4">
  </div>
  <div class="copy">&copy; 2026 CAIRN &middot; CAIRNMEN.COM</div>
</section>''')
P.append('''<section class="page welcome">
  <div class="whead">
    <img class="wphoto" src="jason-bw.jpg" alt="Jason">
    <div class="wtitle"><h1>Welcome <em>in.</em></h1></div>
  </div>
  <p>I&rsquo;m really glad you&rsquo;re here. You may have a clear reason for coming, or you may just be curious about what happens when a few men keep making time to talk. Either is a good place to start.</p>
  <p>This workbook is yours. The first page of each week is for the conversation. The second is there for whatever stays with you afterward. Write a line, fill the margins or leave a page blank and come back to it.</p>
  <p>There&rsquo;s an optional practice each week. If you try one and something comes of it, jot it down under &ldquo;A stone I laid this week.&rdquo; It can be as small as catching yourself doing something you hadn&rsquo;t noticed before.</p>
  <p>I&rsquo;m glad we get to spend these weeks together.</p>
  <p class="signoff">With love,</p>@@SIG@@
</section>'''.replace('@@SIG@@', SIG))
def tli(href, n, t, cls=""):
    return f'<li class="{cls}"><a href="#{href}"><span class="tn">{n}</span><span class="tt">{t}</span></a></li>'
toc = "".join(tli(f"w{i}", f"{i:02d}", c[0]) for i, c in enumerate(CONVERSATIONS, 1))
P.append(f'<section class="page"><div class="eyebrow">Inside</div><h1>The <em>path.</em></h1><ol class="toc">{toc}</ol>'
  '<p class="toc-more">Plus a page to start, a breather halfway, and a few tools and some writing space at the back.</p></section>')
P.append('<section class="page"><div class="eyebrow">Every week</div><h1>How we spend <em>the time.</em></h1>'
  '<p class="lead">The room opens ten minutes early. Once we start, we&rsquo;ll take a few minutes to settle, check in and make space for anything someone is carrying into the room. Then we&rsquo;ll turn to the week&rsquo;s conversation and close with a reading.</p>'
  '<h2 class="carry">How we look out <em>for each other.</em></h2>'
  '<p class="lead">Keep other men&rsquo;s stories private. Speak from your own experience, give each other time to finish and ask before offering advice. You can pass at any point. If something lands badly, we can make room to talk about it.</p>'
  '</section>')
P.append('<section class="page" id="start"><div class="eyebrow">Before we start</div><h1>Where I&rsquo;m <em>starting.</em></h1><p class="lead">Come back to this page at the end and see what&rsquo;s changed.</p>'
  + area("What brought me here?", 2.6)
  + area("What would I like to make room for over these ten weeks?", 2.6) + '</section>')
P.append('<section class="page" id="trail"><div class="eyebrow">The trail</div><h1>Where we&rsquo;re <em>headed.</em></h1><p class="lead">Ten conversations, with a stop halfway to catch our breath.</p><div class="map">' + trail_map([c[0] for c in CONVERSATIONS]) + '</div></section>')
for i, (title, opener, themes, further, qs) in enumerate(CONVERSATIONS, 1):
    bridge, _, reflect, tryit = WORKBOOK[title]
    P.append(f'<section class="page" id="w{i}"><div class="band"><div class="bnum">WEEK {i:02d}</div><div class="btitle">{title}</div>{progress(i)}</div>'
      f'<div class="warm"><span class="mini">To warm up</span> {WARMUP[title]}</div>'
      f'<p class="bridge">{bridge}</p><p class="opener">{opener}</p>'
      + area("Notes from our gathering", 4.6) + '</section>')
    P.append(f'<section class="page"><div class="eyebrow">{i:02d} &middot; {title} &middot; After we meet</div>'
      + area(reflect, 4.6).replace('<div class="q">', '<div class="q big">')
      + '<div class="tryit"><div class="mini">Optional practice</div>' + checks(tryit if isinstance(tryit, list) else [tryit]) + '</div>'
      + area("A stone I laid this week", 1.0) + f'<p class="aside">{ASIDE[title]}</p></section>')
    if i == len(CONVERSATIONS) // 2:
        P.append('<section class="page" id="overlook"><div class="aid">' + aid_scene() + '<div class="aidtxt"><div class="anum">MILE 5 &middot; HALFWAY</div><div class="atitle">The aid station</div><div class="atag">Refuel &middot; Regroup &middot; Keep going</div></div></div>'
          '<p class="lead">In an ultra, the aid station is where you get some water, see how you&rsquo;re doing and head back out. Halfway through our ten weeks, we&rsquo;ll take a few minutes to check how the group is doing and make any adjustments we need.</p>'
          + area("What&rsquo;s helping you take part in the group?", 2.4)
          + area("What could we do differently for the next five weeks?", 2.4) + '</section>')
        P.append('<section class="page"><div class="aid slim">' + aid_scene(slim=True) + '<div class="aidtxt"><div class="anum">HALFWAY &middot; THE AID STATION</div></div></div><h2>Anything you want <em>to bring back to the group.</em></h2>'
          + lined(560, "dump") + '</section>')
P.append('<section class="page" id="lookback"><div class="eyebrow">Looking back</div><h1>What I&rsquo;m <em>carrying forward.</em></h1><p class="lead">Go back to page 6 and read what you wrote before the first gathering. Take a minute to look through any notes you want to keep.</p>'
  + area("What do I understand differently now?", 2.0)
  + area("What would help me keep showing up for what matters?", 2.0)
  + '<p class="closer">Take what mattered to you here and make a little more room for it in your life.</p><p class="closer-sign">With love, Jason</p></section>')

# ---------- Tools at the back
P.append('<section class="page" id="tools"><div class="eyebrow">Tools &middot; Where it started</div><h2>What I learned <em>about saying no.</em></h2>'
  + '<p>Think about a time you spoke up growing up. Who made room for what you said? Whose reaction still comes to mind today?</p>'
  + area("What I remember", 1.6)
  + area("What I learned to do in that situation", 1.6)
  + area("What I&rsquo;d like to try now", 1.6) + '</section>')
P.append('<section class="page" id="offer"><div class="eyebrow">Tools &middot; What I can offer</div><h2>What I can <em>offer.</em></h2>'
  + '<p>Pick one relationship and name what matters to you about it. Then write down what you can offer, what you need and what you&rsquo;d like to say. Give the other person room to answer in their own time.</p>'
  + area("The relationship and what I value", 0.65)
  + area("What I can offer", 0.65)
  + area("What I need", 0.65)
  + area("What I want to say", 0.65)
  + area("How I&rsquo;ll look after myself afterward", 0.65) + '</section>')
rows3 = "".join(f'<tr><td><input type="text" name="{fid()}"></td><td><input type="text" name="{fid()}"></td><td><input type="text" name="{fid()}"></td></tr>' for _ in range(12))
P.append('<section class="page"><div class="eyebrow">Tools &middot; What I could ask for</div><h2>What I could <em>ask for.</em></h2>'
  + '<p>A complaint can point to something you need. &ldquo;He never calls&rdquo; might mean &ldquo;I miss hearing from him.&rdquo; See whether you can make one request the other person can answer.</p>'
  + f'<table><thead><tr><th style="width:36%">What&rsquo;s bothering me</th><th style="width:28%">What I might need</th><th>What I could ask for</th></tr></thead><tbody>{rows3}</tbody></table>'
  + '</section>')
P.append('<section class="page" id="hardstep"><div class="eyebrow">Tools &middot; Before a hard step</div><h2>Before a <em>hard step.</em></h2>'
  + '<p>If there&rsquo;s a conversation you&rsquo;d like to have or a change you want to make, sketch out one step here. Think about what would help before and after.</p>'
  + area("The step and when I might take it", 0.85)
  + area("What feels uncertain", 0.85)
  + area("Who I could talk to", 0.85)
  + area("What would help afterward", 0.85) + '</section>')
P.append('<section class="page"><div class="eyebrow">Tools &middot; Help someone feel seen</div><h2>Let people know <em>they matter.</em></h2>'
  + '<p>Sometimes I use someone&rsquo;s name when I thank them. Other times I mention something specific they did that made my day easier. If it feels natural, try one small way of letting someone know you noticed them. Give them room to take it however they take it.</p>'
  + area("What I tried", 2.4)
  + area("What I noticed", 2.4) + '</section>')
P.append('<section class="page" id="wheel"><div class="eyebrow">Tools &middot; The feelings wheel</div><h2>Find a word <em>that fits.</em></h2>'
  + '<p>Start near the middle and work your way out. Try a word on and see if it fits what you&rsquo;re feeling. More than one might make sense.</p><div class="wheelbox">' + wheel_svg("7in") + '</div></section>')
# ---------- Brain dump pages at the very end
P.append('<section class="page" id="dump"><div class="eyebrow">Brain dump</div><h1>Get it all <em>out.</em></h1>'
  '<p class="lead">I picked this up from Julia Cameron&rsquo;s morning pages in <i>The Artist&rsquo;s Way</i>. My version is simple. I write whatever&rsquo;s on my mind for a few minutes and leave it as it comes. Some mornings I repeat myself for half a page before I hear what I&rsquo;ve been trying to say.</p>'
  '<p>Try it whenever you want a little space to think. These pages are yours to keep.</p>'
  '<p class="signoff">With love,</p>' + SIG
  + area("", 2.6) + '</section>')
for i in range(2):
    P.append(f'<section class="page"><div class="eyebrow">Brain dump</div>' + area("Date:", 0.3).replace('style="height:0.3in"', 'style="height:0.3in;width:40%"') + lined(540, "dump") + '</section>')
rows = "".join(f'<tr><td><input type="text" name="{fid()}"></td><td><input type="text" name="{fid()}"></td><td><input type="text" name="{fid()}"></td></tr>' for _ in range(12))
P.append(f'<section class="page" id="men"><div class="eyebrow">Keep in touch</div><h1>Keep <em>in touch.</em></h1>'
  '<p class="lead">If you&rsquo;d like to stay in touch with someone from the group, ask how they&rsquo;d like to be reached and write it here with their permission.</p>'
  f'<table><thead><tr><th style="width:30%">Name</th><th style="width:32%">How to reach him</th><th>Something I want to remember</th></tr></thead><tbody>{rows}</tbody></table>'
  '</section>')
P.append('<section class="page" id="notes"><div class="eyebrow">Notes</div>' + lined(600, "dump") + '<p class="end" style="margin-top:10pt">Cairn &middot; A gathering of men &middot; cairnmen.com</p></section>')


CSS = '''
.dump { margin-top: 4pt; }
@page { size: Letter; margin: 0.65in 0.75in 0.7in 0.75in; @bottom-center { content: counter(page); font-family: "DM Sans"; font-size: 7.5pt; color: #9A8F80; letter-spacing: .15em; } }
@page :left { margin-left: 0.6in; margin-right: 0.9in; }
@page :right { margin-left: 0.9in; margin-right: 0.6in; }
@page :first { margin: 0; @bottom-center { content: none; } }
@page bare { margin: 0; @bottom-center { content: none; } }
body { font-family: "DM Sans"; color: #1F2823; font-size: 10.5pt; line-height: 1.55; margin: 0; }
.page { page-break-before: always; }
.blank { page: bare; }
.cover, .backcover { page: bare; height: 11in; background: linear-gradient(165deg, #18221D, #22302A 60%, #2D3D33); color: #EFE8DA; position: relative; overflow: hidden; text-align: center; }
.backcover { page-break-before: always; }
.glow { position: absolute; left: 50%; top: 3.1in; width: 5in; height: 5in; margin-left: -2.5in; margin-top: -2.5in; border-radius: 50%; background: radial-gradient(circle, rgba(200,150,105,.40) 0%, rgba(200,150,105,.14) 38%, rgba(200,150,105,0) 68%); }
.backcover .glow { top: 2.6in; }
.cover .mark { position: relative; width: 1.9in; margin-top: 1.75in; }
.cname { position: relative; font-family: "Crimson Text"; font-size: 54pt; letter-spacing: .32em; margin: .3in 0 0 .32em; line-height: 1; }
.crule { position: relative; width: .6in; height: 1.5pt; background: #B0713E; margin: 22pt auto 18pt; }
.csub { position: relative; font-family: "Crimson Text"; font-style: italic; font-size: 17pt; color: #E4D9C6; }
.ced { position: relative; font-size: 8pt; letter-spacing: .3em; text-transform: uppercase; color: #C98A55; margin-top: 12pt; }
.cfoot { position: absolute; bottom: .6in; left: 0; right: 0; font-size: 7.5pt; letter-spacing: .3em; color: #87918B; }
.bmark { position: relative; width: 1.1in; margin-top: 3.6in; opacity: .9; }
.bline { position: relative; font-family: "Crimson Text"; font-style: italic; font-size: 17pt; line-height: 1.45; color: #E4D9C6; max-width: 4.6in; margin: 30pt auto 0; }
.eyebrow, .mini { font-size: 7.5pt; letter-spacing: .26em; text-transform: uppercase; color: #B0713E; font-weight: 600; }
h1 { font-family: "Crimson Text"; font-weight: 400; font-size: 34pt; line-height: 1.05; margin: 6pt 0 10pt; }
h1 em, h2 em { color: #B0713E; }
h2 { font-family: "Crimson Text"; font-weight: 400; font-size: 26pt; margin: 4pt 0 12pt; }
.lead { font-family: "DM Sans"; font-size: 10.5pt; line-height: 1.55; color: #1F2823; }
.sign { font-family: "Crimson Text"; font-style: italic; font-size: 16pt; color: #8A5A30; }
.rule { height: .6pt; background: #C8C0AE; margin: 26pt 0 14pt; }
.nameline { width: 100%; border: 0; border-bottom: .6pt solid #B0713E; height: 22pt; font-size: 12pt; background: transparent; }
.toc { list-style: none; padding: 0; margin: 18pt 0 0; }
.toc li { border-bottom: .5pt solid #DAD5CB; }
.toc a { display: block; padding: 7pt 0; color: #1F2823; text-decoration: none; font-family: "Crimson Text"; font-size: 15pt; }
.toc .tn { display: inline-block; width: 30pt; font-family: "DM Sans"; font-size: 8pt; letter-spacing: .15em; color: #B0713E; padding-top: 4pt; }
.toc .tt { }
.toc a::after { content: target-counter(attr(href), page); float: right; font-family: "DM Sans"; font-size: 9pt; color: #87918B; padding-top: 3pt; }
.toc li.tov a { font-style: italic; color: #8A5A30; }
.toc-more { margin-top: 16pt; font-size: 10pt; color: #6F7A73; font-style: italic; }
.aid { position: relative; height: 150pt; border-radius: 4pt; overflow: hidden; }
.aid.slim { height: 62pt; margin-bottom: 12pt; }
.aid .aidsvg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; }
.aidtxt { position: absolute; right: 22pt; top: 18pt; text-align: right; color: #1E2B24; }
.aid.slim .aidtxt { top: 12pt; }
.anum { font-size: 8pt; letter-spacing: .3em; font-weight: 600; color: #1E2B24; }
.atitle { font-family: "Crimson Text"; font-size: 34pt; line-height: 1.05; margin-top: 4pt; color: #1E2B24; }
.atag { font-size: 7.5pt; letter-spacing: .22em; text-transform: uppercase; color: #3F2A16; margin-top: 4pt; }
.band { background: linear-gradient(125deg, #1E2B24, #2D3D33); color: #EFE8DA; border-radius: 4pt; padding: 24pt 24pt 22pt; border-top: 2.5pt solid #B0713E; }
.bnum { font-size: 8pt; letter-spacing: .3em; color: #C98A55; }
.btitle { font-family: "Crimson Text"; font-size: 34pt; line-height: 1.05; margin-top: 6pt; }
.bridge { font-size: 9.5pt; color: #66726B; margin: 12pt 0 0; font-style: italic; }
.opener { font-family: "Crimson Text"; font-size: 21pt; line-height: 1.3; color: #1F2823; margin: 14pt 0 14pt; }
.follow { font-family: "Crimson Text"; font-size: 13pt; line-height: 1.4; color: #36423B; padding: 8pt 0 8pt 12pt; border-left: 1.5pt solid #B0713E; margin-bottom: 6pt; }
.follow .mini { font-family: "DM Sans"; font-size: 7pt; }
.q.big label { font-size: 17pt; font-weight: 400; line-height: 1.3; margin-bottom: 8pt; }
.tryit { margin: 14pt 0 6pt; padding: 10pt 12pt; background: #F3EFE8; border-radius: 4pt; }
.mini-note { font-size: 8.5pt; color: #7A6A55; margin: 2pt 0 4pt; font-style: italic; }
.checks .ck { display: flex; gap: 7pt; align-items: flex-start; margin: 5pt 0 0; }
.checks input { width: 10pt; height: 10pt; margin-top: 2pt; }
.themes { margin: 6pt 0 0; padding-left: 14pt; }
.themes li { margin-bottom: 4pt; }
.rhythm li { margin-bottom: 9pt; line-height: 1.5; }
.q { margin: 10pt 0; }
.q label { display: block; font-family: "Crimson Text"; font-size: 13.5pt; font-weight: 600; margin-bottom: 4pt; }
textarea { width: 100%; box-sizing: border-box; border: 0; border-top: .5pt solid #CFC6B6; border-radius: 0; background: repeating-linear-gradient(transparent, transparent 19.5pt, #CFC6B6 19.5pt, #CFC6B6 20pt); font-family: "DM Sans"; font-size: 10pt; line-height: 20pt; padding: 0 2pt; }
table { width: 100%; border-collapse: collapse; margin: 10pt 0; }
th { text-align: left; font-size: 7.5pt; letter-spacing: .2em; text-transform: uppercase; color: #B0713E; padding: 4pt 0; border-bottom: .8pt solid #B0713E; }
td { border-bottom: .5pt solid #D8D0C0; height: 22pt; }
td input { width: 96%; border: 0; height: 18pt; background: transparent; }
.finale { text-align: center; padding-top: 2.6in; }
.finale img { width: .9in; opacity: .7; }
.finale p { font-family: "Crimson Text"; font-size: 22pt; line-height: 1.35; max-width: 4.8in; margin: 22pt auto 0; color: #1F2823; }
.finale .sign { font-size: 16pt; margin-top: 26pt; color: #8A5A30; }

.map { margin: 4pt auto 0; width: 74%; }
.tracker { margin: 10pt auto 0; width: 62%; }
.prog { margin-top: 12pt; display: flex; align-items: center; gap: 5pt; }
.pd { width: 7pt; height: 5pt; border-radius: 50%; border: .8pt solid rgba(239,232,218,.45); }
.pd.past { background: rgba(239,232,218,.45); }
.pd.on { background: #C98A55; border-color: #C98A55; width: 10pt; height: 7pt; }
.pov { font-size: 6pt; color: #C98A55; margin: 0 1pt; }
.warm { margin: 12pt 0 0; padding: 7pt 10pt; background: #F3EFE8; border-radius: 3pt; font-family: "Crimson Text"; font-size: 12.5pt; color: #36423B; }
.warm .mini { font-family: "DM Sans"; font-size: 7pt; margin-right: 6pt; }
.aside { margin-top: 14pt; text-align: right; font-family: "Crimson Text"; font-style: italic; font-size: 12.5pt; color: #8A5A30; }

.inside-cover { page: bare; position: relative; height: 11in; }
.found { position: absolute; left: 1.2in; right: 1.2in; top: 3.4in; background: #F1EDE6; border-radius: 8pt; padding: 26pt 30pt 30pt; text-align: center; }
.ftitle { font-family: "Crimson Text"; font-size: 24pt; color: #1F2823; }
.fsub { font-size: 8pt; letter-spacing: .22em; text-transform: uppercase; color: #B0713E; margin: 6pt 0 14pt; }
.fline { display: block; width: 100%; border: 0; border-bottom: .6pt solid #A9A196; height: 24pt; background: transparent; font-size: 11pt; }
.copy { position: absolute; left: 0; right: 0; bottom: .7in; text-align: center; font-size: 7.5pt; letter-spacing: .25em; color: #87918B; }
.ctag { position: relative; font-size: 8pt; letter-spacing: .42em; color: #D9CBB4; margin-top: 4pt; }
.ctitle { position: relative; font-family: "Crimson Text"; font-size: 30pt; color: #EFE8DA; }
.whead { display: flex; gap: 20pt; align-items: flex-end; margin-bottom: 14pt; }
.wphoto { width: 2.9in; height: 2.9in; object-fit: cover; border-radius: 3pt; }
.wtitle { flex: 1; }
.wtitle h1 { font-size: 40pt; margin: 4pt 0 12pt; }
.wname { font-size: 7pt; letter-spacing: .22em; text-transform: uppercase; color: #87918B; margin-top: 8pt; }
.welcome p { margin: 0 0 9pt; font-size: 11.5pt; line-height: 1.55; }
.wheelbox { text-align: center; margin-top: 8pt; padding: 14pt 0; background: #F3ECDF; border-radius: 6pt; }
.welcome .sign { font-size: 18pt; }
.signoff { margin: 10pt 0 0; }
.wsig { display: block; width: 1.05in; height: 0.92in; margin: 4pt 0 0 -2pt; }
.whead { margin-bottom: 22pt !important; }

.lined { position: relative; width: 100%; border-top: .5pt solid #CFC6B6; }
.lined .rl { height: 19.5pt; border-bottom: .5pt solid #CFC6B6; }
.lined textarea { position: absolute; top: 0; left: 0; width: 100%; height: 100%; border: 0; background: transparent; padding: 0 2pt; }

.closer { margin-top: 18pt; text-align: center; font-family: "Crimson Text"; font-style: italic; font-size: 16pt; line-height: 1.4; color: #1F2823; }
.closer-sign { text-align: center; font-family: "Crimson Text"; font-style: italic; font-size: 13pt; color: #8A5A30; margin-top: 2pt; }
.blogo { position: relative; width: 2.9in; margin-top: 1.25in; }
.bhead { position: relative; font-family: "Crimson Text"; font-size: 30pt; color: #EFE8DA; margin-top: .55in; }
.bhead em { color: #D9A27A; }
.brule { position: relative; width: .6in; height: 1.5pt; background: #B0713E; margin: 14pt auto 18pt; }
.btext { position: relative; max-width: 4.9in; margin: 0 auto 12pt; font-size: 11.5pt; line-height: 1.65; color: #D8D2C7; }
.burl { position: relative; margin-top: 20pt; font-size: 13pt; letter-spacing: .22em; color: #D9A27A; text-transform: uppercase; }
.carry { margin-top: 26pt; }
.carry-note { margin: -4pt 0 8pt; color: #66726B; font-style: italic; }
.end { text-align: center; font-size: 7.5pt; letter-spacing: .25em; color: #9A8F80; margin-top: 24pt; text-transform: uppercase; }
'''
from weasyprint import HTML as _H
_probe = _H(string='<html><head><meta charset="utf-8"><style>' + CSS + '</style></head><body>' + "".join(P) + '</body></html>', base_url=".").render()
# (page count is checked after building; no blank pages)
P.append('<section class="backcover"><div class="glow"></div><img class="blogo" src="cairn-men-logo-cream.svg" alt="Cairn, a gathering of men">'
  '<div class="bhead">The trail <em>keeps going.</em></div><div class="brule"></div>'
  '<p class="btext">The ten weeks are up. You can still check in with the men you met here. Base Camp stays open after the last gathering.</p>'
  '<p class="btext">If something from these pages comes back to you, open the book and see what you notice now.</p>'
  '<div class="burl">cairnmen.com</div>'
  '<div class="cfoot">&copy; 2026 CAIRN &middot; ALL RIGHTS RESERVED</div></section>')

html = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(P)}</body></html>'
import os
os.makedirs("../files", exist_ok=True)
HTML(string=html, base_url=".").write_pdf(OUT, pdf_forms=True)
print("ok")
