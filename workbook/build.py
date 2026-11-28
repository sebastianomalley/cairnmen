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

# ---------- Tools at the back (after week 12 so week page numbers don't shift)
P.append('<section class="page"><div class="eyebrow">Tools for the road</div><h1>A few things <em>to reach for.</em></h1>'
  '<p class="lead">These pages aren\'t tied to one week. Come back to them whenever something comes up.</p>'
  '<ul class="themes">'
  '<li><b>Where it started.</b> What the house you grew up in taught you about saying no.</li>'
  '<li><b>What I\'m available for.</b> Getting clear on what you\'ll show up for, and what you won\'t.</li>'
  '<li><b>Complaint to need.</b> Turning what bugs you into what you actually need.</li>'
  '<li><b>Before a hard step.</b> Setting yourself up before you share or stand up for something.</li>'
  '<li><b>Help someone feel seen.</b> A small daily practice for letting people know they matter.</li>'
  '<li><b>Feelings and needs.</b> Words for when you can\'t find them.</li>'
  '</ul></section>')
P.append('<section class="page"><div class="eyebrow">Tools &middot; Where it started</div><h2>What home taught me <em>about no.</em></h2>'
  + '<p>Before we learn how to hold a line, it helps to see where we learned not to. Go easy. Write what comes.</p>'
  + area("Growing up, when I spoke up or said no, what happened was...", 0.85)
  + area("What I saw the adults around me do when someone crossed a line...", 0.85)
  + area("What I learned I had to do to stay safe, or to be loved...", 0.85)
  + area("Where I still do that today...", 0.85)
  + area("What I'd tell the boy I was, knowing what I know now...", 0.85) + '</section>')
P.append('<section class="page"><div class="eyebrow">Tools &middot; What I&rsquo;m available for</div><h2>Here&rsquo;s what <em>I&rsquo;m available for.</em></h2>'
  + '<p>Instead of making a list of everything someone does wrong, get clear on what you want. Then make the invitation, and let them choose whether to meet you there.</p>'
  + area("The relationship or situation...", 0.45)
  + area("What I value most here...", 0.45)
  + area("What I'm available for...", 0.65)
  + area("What I'm not available for anymore...", 0.65)
  + area("The invitation I want to make, in my own words...", 0.65)
  + area("However they respond, how I'll take care of myself...", 0.55) + '</section>')
rows3 = "".join(f'<tr><td><input type="text" name="{fid()}"></td><td><input type="text" name="{fid()}"></td><td><input type="text" name="{fid()}"></td></tr>' for _ in range(9))
P.append('<section class="page"><div class="eyebrow">Tools &middot; Complaint to need</div><h2>What bugs me, <em>and what&rsquo;s under it.</em></h2>'
  + '<p>Most complaints are a need in disguise. "He never calls" might be a need for connection. "She always cuts me off" might be a need to be heard. Write the complaint, find the need, then think about what you could actually ask for. The feelings and needs page can help.</p>'
  + f'<table><thead><tr><th style="width:36%">What bugs me</th><th style="width:28%">What I need</th><th>What I could ask for</th></tr></thead><tbody>{rows3}</tbody></table>'
  + area("What I noticed doing this...", 1.0) + '</section>')
P.append('<section class="page"><div class="eyebrow">Tools &middot; Before a hard step</div><h2>Set yourself <em>up.</em></h2>'
  + '<p>Some steps are harder than others. Sharing something you&rsquo;ve kept quiet, setting a boundary, having the conversation you&rsquo;ve been putting off. It&rsquo;s easy to psych yourself out and bail. That&rsquo;s biology. We&rsquo;re wired to fit in. A plan helps you follow through, and take care of yourself after.</p>'
  + area("The step I want to take...", 0.5)
  + area("When and where I'll do it...", 0.45)
  + area("What I'm afraid will happen...", 0.6)
  + area("Who I can tell before or after, if I want support...", 0.45)
  + area("Right after, I'll take care of myself by... (phone on silent, a walk, a run, time alone)", 0.6)
  + area("However it goes, I want to remember...", 0.55) + '</section>')
P.append('<section class="page"><div class="eyebrow">Tools &middot; Help someone feel seen</div><h2>Let people know <em>they matter.</em></h2>'
  + '<p>Here&rsquo;s something I do. Feel free to try it on. At the grocery store, Home Depot, in the elevator, wherever, I say hey and use the person&rsquo;s name. If I can see a name tag, I use it. If not, I find a natural way to ask, or ask how to pronounce it. You can watch people come back online. They&rsquo;re not just someone at the register nobody gives a shit about.</p>'
  + '<p>It took me a while to get fluent with it. The first few times will probably feel awkward. Expect that, so it doesn&rsquo;t catch you off guard. Keep it simple, and don&rsquo;t get attached to how it&rsquo;s supposed to look.</p>'
  + '<p>If using names doesn&rsquo;t feel like you, find something that does. Something small that fits easily into your day. We can come up with ideas together in group.</p>'
  + area("Small ways I could help someone feel seen...", 1.0)
  + area("What I tried, and what happened...", 1.1)
  + area("What it felt like for me...", 0.9) + '</section>')
NEEDS = [("Connection", "acceptance, affection, appreciation, belonging, closeness, community, companionship, compassion, consistency, empathy, inclusion, intimacy, love, respect, safety, security, stability, support, to know and be known, to see and be seen, to understand and be understood, trust, warmth"),
 ("Physical well-being", "air, food, movement, rest, sleep, sexual expression, safety, shelter, touch, water"),
 ("Honesty", "authenticity, integrity, presence"),
 ("Play", "joy, humor"),
 ("Peace", "beauty, communion, ease, equality, harmony, inspiration, order"),
 ("Autonomy", "choice, freedom, independence, space, spontaneity"),
 ("Meaning", "awareness, celebration of life, challenge, clarity, competence, consciousness, contribution, creativity, discovery, efficacy, effectiveness, growth, hope, learning, mourning, participation, purpose, self-expression, stimulation, to matter, understanding")]
P.append('<section class="page"><div class="eyebrow">Tools &middot; Feelings and needs</div><h2>When you can&rsquo;t find <em>the words.</em></h2>'
  + '<p>Feelings point to needs. When a need is met, we feel good. When it isn&rsquo;t, we feel something hard. If you&rsquo;re stuck, scan this list for what you might need right now.</p>'
  + "".join(f'<p><b>{k}.</b> {v}</p>' for k, v in NEEDS)
  + '<p class="mini-note">Needs list &copy; 2005 by Center for Nonviolent Communication. Website: www.cnvc.org. Email: cnvc@cnvc.org. Phone: +1.505-244-4041. Their full feelings and needs inventory is free at cnvc.org.</p>'
  + '</section>')
P.append('<section class="page"><div class="eyebrow">Looking back</div><h1>Where I <em>am now.</em></h1><p class="lead">Read your first pages again before you write.</p>'
  + area("What's different from when I started...", 1.6)
  + area("What I want to remember...", 1.6)
  + area("What I'd tell a man thinking about joining...", 1.6) + '</section>')
rows = "".join(f'<tr><td><input type="text" name="{fid()}"></td><td><input type="text" name="{fid()}"></td></tr>' for _ in range(10))
P.append(f'''<section class="page"><div class="eyebrow">Stay in touch</div><h1>The men <em>I walked with.</em></h1>
  <table><thead><tr><th style="width:45%">Name</th><th>Phone or email</th></tr></thead><tbody>{rows}</tbody></table>
  {area("Notes", 2.0)}</section>''')
# ---------- Brain dump pages at the very end
P.append('<section class="page"><div class="eyebrow">Brain dump</div><h1>Get it all <em>out.</em></h1>'
  '<p class="lead">This one comes from a book called <i>The Artist&rsquo;s Way</i> by Julia Cameron. You don&rsquo;t need to read it. Some of you might already know it.</p>'
  '<p>One of the big things I took from it was what she calls morning pages. The way I use it, you just write down everything that&rsquo;s on your mind, unedited. It doesn&rsquo;t have to make sense or line up. No perfect sentences, no worrying about spelling or punctuation. Whatever thought comes, dump it on the page. Keep going until you feel like you&rsquo;ve got nothing left.</p>'
  '<p>I get the most out of it first thing in the morning. I&rsquo;ll be honest, I don&rsquo;t do it as often as I know I should. But every time I do, I feel lighter.</p>'
  '<p>I&rsquo;d invite you to try it at least once during our weeks together. Morning, night, in the car before you walk in somewhere. Whenever feels right. Nobody reads these but you.</p>'
  '<p class="sign">With love,<br>Jason</p>'
  + area("", 2.6) + '</section>')
for i in range(5):
    end = '<p class="end" style="margin-top:8pt">Cairn &middot; A gathering of men &middot; cairnmen.com</p>' if i == 4 else ''
    P.append(f'<section class="page"><div class="eyebrow">Brain dump</div>' + area("Date:", 0.3).replace('style="height:0.3in"', 'style="height:0.3in;width:40%"') + f'<textarea name="{fid()}" class="dump"' + (' style="height:521.2pt"' if i == 4 else '') + f'></textarea>{end}</section>')


CSS = '''
.dump { width: 100%; padding: 0; box-sizing: border-box; height: 547.2pt; margin-top: 4pt; background: #F7F3EC repeating-linear-gradient(transparent, transparent 25pt, #DDD5C6 25pt, #DDD5C6 26pt); border: .6pt solid #C8C0AE; border-radius: 4pt; }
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
