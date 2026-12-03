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

P = []
P.append('''<section class="cover">
  <div class="glow"></div>
  <img class="mark" src="cairn-men-mark-cream.svg" alt="">
  <div class="cname">CAIRN</div>
  <div class="ctag">A GATHERING OF MEN</div>
  <div class="crule"></div>
  <div class="ctitle">The Path</div>
  <div class="csub">Twelve conversations for a small group of men</div>
  <div class="ced">Founding Group &middot; Program Workbook</div>
  <div class="cfoot">EST. 2026 &middot; CAIRNMEN.COM</div>
</section>''')
P.append('''<section class="page inside-cover">
  <div class="found">
    <div class="ftitle">If you find this workbook...</div>
    <div class="fsub">Please return it to</div>
    <input class="fline" type="text" name="found1"><input class="fline" type="text" name="found2"><input class="fline" type="text" name="found3"><input class="fline" type="text" name="found4">
  </div>
  <div class="copy">&copy; 2026 CAIRN &middot; CAIRNMEN.COM</div>
</section>''')
P.append('''<section class="page welcome">
  <div class="whead">
    <img class="wphoto" src="jason-bw.jpg" alt="Jason">
    <div class="wtitle"><div class="eyebrow">A note from Jason</div><h1>Welcome <em>in.</em></h1><div class="wname">Your name</div><input class="nameline" type="text" name="name"></div>
  </div>
  <p class="lead">I&rsquo;m really glad you&rsquo;re here. Saying yes to something like this takes guts.</p>
  <p>Most of us were never taught how to talk about what&rsquo;s going on inside, or we learned it wasn&rsquo;t safe to. I know I did. So the fact that you&rsquo;re holding this means something.</p>
  <p>Over the next twelve weeks we&rsquo;ll talk about how we show up, play and adventure, where we come from, who we are underneath it all, being seen, friendship, our bodies, anger, courage, love, letting go, and what death can teach us about living. Each conversation builds on the last, and each one brings us a little closer.</p>
  <p>This workbook is yours. Each week gets two pages. The left page is for when we meet, with the question we&rsquo;ll start with and room for notes. The right page is for the days after, once it&rsquo;s had time to settle. Write in it before we meet, during, or a few days later. Scribble, skip pages, whatever helps.</p>
  <p>Don&rsquo;t feel buried by any of it. The readings and the things to try are invitations, not homework, and not getting to everything is fine. The real work happens when you show up... for yourself, for the group, and for the men next to you.</p>
  <p>Wherever you are right now is exactly where you&rsquo;re supposed to be. You&rsquo;re perfect as you are, and as you&rsquo;re not.</p>
  <p>Go slow. You can&rsquo;t do this work slow enough.</p>
  <p class="sign">With love,<br>Jason</p>
</section>''')
def tli(href, n, t, cls=""):
    return f'<li class="{cls}"><a href="#{href}"><span class="tn">{n}</span><span class="tt">{t}</span></a></li>'
toc = tli("start", "&middot;", "Where I&rsquo;m starting") + tli("trail", "&middot;", "The trail")
for i, c in enumerate(CONVERSATIONS, 1):
    toc += tli(f"w{i}", f"{i:02d}", c[0])
    if i == 6:
        toc += tli("overlook", "&middot;", "The aid station", "tov")
toc += tli("lookback", "&middot;", "What I&rsquo;m carrying forward") + tli("tools", "&middot;", "Tools for the road") + tli("dump", "&middot;", "Brain dump") + tli("men", "&middot;", "The men in my group")
P.append(f'<section class="page"><div class="eyebrow">Inside</div><h1>The <em>path.</em></h1><ol class="toc">{toc}</ol></section>')
P.append('<section class="page"><div class="eyebrow">Every week</div><h1>How a gathering <em>goes.</em></h1>'
  '<p class="lead">About 90 minutes, with the room open ten minutes early.</p>'
  '<ul class="themes rhythm">'
  '<li><b>Settling in, the first 10 minutes.</b> Come say hi, grab a coffee, get settled.</li>'
  '<li><b>Warm-up, a few minutes.</b> A short guided meditation to land in the room.</li>'
  '<li><b>Check-in, one word each.</b> How you&rsquo;re arriving tonight, in a word. Say it or pass.</li>'
  '<li><b>Open floor, about 25 minutes.</b> Anything worth sharing with the group this week? One at a time, and the conversation builds from there. If you took a small step since last time, that&rsquo;s a stone on the pile.</li>'
  '<li><b>The conversation, about 45 minutes.</b> This week&rsquo;s topic. Maybe someone dug into the materials, maybe it opens up on its own.</li>'
  '<li><b>Cool-down, the last few minutes.</b> We close with a poem picked for the week.</li>'
  '</ul>'
  '<h2 class="carry">What we <em>carry.</em></h2>'
  '<p class="carry-note">How we look out for each other, so everyone feels safe to share.</p>'
  '<ul class="themes rhythm">'
  '<li><b>What&rsquo;s shared here stays here.</b> No names, no stories, nothing that points back to a man outside this group.</li>'
  '<li><b>We&rsquo;re not here to fix each other.</b> We make space and let each man be exactly where he&rsquo;s at.</li>'
  '<li><b>We&rsquo;re not here to compete.</b> Nobody here is ahead or behind.</li>'
  '<li><b>Pass anytime.</b> Listening counts as showing up.</li>'
  '<li><b>Speak from your own experience.</b> Just where you&rsquo;re at.</li>'
  '<li><b>Ask before advice.</b> Most of the time a man just wants to be heard.</li>'
  '<li><b>Let it be uncomfortable.</b> New muscles feel awkward at first.</li>'
  '</ul></section>')
P.append('<section class="page" id="start"><div class="eyebrow">Before we start</div><h1>Where I&rsquo;m <em>starting.</em></h1><p class="lead">Come back to this page at the end and see what&rsquo;s changed.</p>'
  + area("How I'm doing right now, honestly...", 1.6)
  + area("What brought me here...", 1.6)
  + area("What I'm hoping for, if anything...", 1.6) + '</section>')
P.append('<section class="page" id="trail"><div class="eyebrow">The trail</div><h1>Where we&rsquo;re <em>headed.</em></h1><p class="lead">Twelve conversations, with a stop halfway to catch our breath.</p><div class="map">' + trail_map([c[0] for c in CONVERSATIONS]) + '</div></section>')
for i, (title, opener, themes, further, qs) in enumerate(CONVERSATIONS, 1):
    bridge, follow, reflect, tryit = WORKBOOK[title]
    P.append(f'<section class="page" id="w{i}"><div class="band"><div class="bnum">WEEK {i:02d}</div><div class="btitle">{title}</div>{progress(i)}</div>'
      f'<div class="warm"><span class="mini">To warm up</span> {WARMUP[title]}</div>'
      f'<p class="bridge">{bridge}</p><p class="opener">{opener}</p>'
      f'<div class="follow"><span class="mini">Follow-up</span><br>{follow}</div>'
      + area("Notes from our gathering", 3.3) + '</section>')
    P.append(f'<section class="page"><div class="eyebrow">{i:02d} &middot; {title} &middot; After we meet</div>'
      + area(reflect, 4.6).replace('<div class="q">', '<div class="q big">')
      + '<div class="tryit"><div class="mini">If you want to try something</div>' + checks([tryit]) + '</div>'
      + area("A stone I laid this week...", 1.0) + f'<p class="aside">{ASIDE[title]}</p></section>')
    if i == 6:
        P.append('<section class="page" id="overlook"><div class="aid">' + aid_scene() + '<div class="aidtxt"><div class="anum">MILE 6 &middot; HALFWAY</div><div class="atitle">The aid station</div><div class="atag">Refuel &middot; Regroup &middot; Keep going</div></div></div>'
          '<p class="lead">In an ultra, the aid station is where you refuel, check in with your crew and get your head right before the next stretch. Halfway through, we do the same.</p>'
          + area("What's helped me feel at home here so far...", 1.6)
          + area("What would make it easier to speak, or to listen, in the second half...", 1.6)
          + area("How I want to show up for these men in the miles ahead...", 1.6) + '</section>')
        P.append('<section class="page"><div class="aid slim">' + aid_scene(slim=True) + '<div class="aidtxt"><div class="anum">HALFWAY &middot; THE AID STATION</div></div></div><h2>Looking back <em>down the trail.</em></h2>'
          + area("A moment from these six weeks that stayed with me...", 2.4)
          + area("Notes", 3.6) + '</section>')
P.append('<section class="page" id="lookback"><div class="eyebrow">Looking back</div><h1>What I&rsquo;m <em>carrying forward.</em></h1><p class="lead">Read your first pages again, and flip back through your notes, before you write.</p>'
  + area("What I've learned over these twelve weeks, about myself and about the men next to me...", 1.0)
  + area("What's shifted in how I see myself, and the people in my life...", 1.0)
  + area("What I want to keep doing, and what I'm making more room for...", 1.0)
  + area("The support I'll need going forward, and who I'll reach out to...", 1.0)
  + '<p class="closer">Take what mattered to you here and make a little more room for it in your life.</p><p class="closer-sign">With love, Jason</p></section>')

# ---------- Tools at the back
P.append('<section class="page" id="tools"><div class="eyebrow">Tools for the road</div><h1>A few things <em>to reach for.</em></h1>'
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
  + area("The relationship, and what I value most in it...", 0.45)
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
  + area("The step I want to take, and when and where I'll do it...", 0.5)
  + area("What I'm afraid will happen...", 0.6)
  + area("Who I can tell before or after, if I want support...", 0.45)
  + area("Right after, I'll take care of myself by... (phone on silent, a walk, a run, time alone)", 0.6)
  + area("However it goes, I want to remember...", 0.55) + '</section>')
P.append('<section class="page"><div class="eyebrow">Tools &middot; Help someone feel seen</div><h2>Let people know <em>they matter.</em></h2>'
  + '<p>Here&rsquo;s something I do. Feel free to try it on. Anywhere someone&rsquo;s wearing a name tag, the grocery store, a restaurant, Home Depot, I work their name into the conversation. If I can, I read the tag without them noticing. The end works, like &ldquo;Thanks, Mike, have a great day.&rdquo; Even better is early, like &ldquo;Hey Maria, how&rsquo;s your day going?&rdquo;</p>'
  + '<p>Then pay attention to what comes after. You can watch people come back online. They&rsquo;re not just someone at the register nobody gives a shit about. Notice how it feels compared to the times you don&rsquo;t use someone&rsquo;s name. Strangers are the point, people who might feel invisible most of their day at work. Nine times out of ten, it has an impact.</p>'
  + '<p>It took me a while to get fluent with it. The first few times will probably feel awkward. Expect that, so it doesn&rsquo;t catch you off guard. Keep it simple, and don&rsquo;t get attached to how it&rsquo;s supposed to look.</p>'
  + '<p>This is just my version. I&rsquo;ve been building on it for years. If you come up with your own, or using names doesn&rsquo;t feel like you, find something small that does. We can come up with ideas together in group.</p>'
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
P.append('<section class="page" id="wheel"><div class="eyebrow">Tools &middot; The feelings wheel</div><h2>Name it <em>a little closer.</em></h2>'
  + f'<p>{WHEEL_HOW}</p><div class="wheelbox">' + wheel_svg("7in") + '</div></section>')
P.append('<section class="page"><div class="eyebrow">Tools &middot; Feelings and needs</div><h2>When you can&rsquo;t find <em>the words.</em></h2>'
  + '<p>Feelings point to needs. When a need is met, we feel good. When it isn&rsquo;t, we feel something hard. If you&rsquo;re stuck, scan this list for what you might need right now.</p>'
  + "".join(f'<p><b>{k}.</b> {v}</p>' for k, v in NEEDS)
  + '<p class="mini-note">Needs list &copy; 2005 by Center for Nonviolent Communication. Website: www.cnvc.org. Email: cnvc@cnvc.org. Phone: +1.505-244-4041. Their full feelings and needs inventory is free at cnvc.org.</p>'
  + '</section>')
# ---------- Brain dump pages at the very end
P.append('<section class="page" id="dump"><div class="eyebrow">Brain dump</div><h1>Get it all <em>out.</em></h1>'
  '<p class="lead">This one comes from a book called <i>The Artist&rsquo;s Way</i> by Julia Cameron. You don&rsquo;t need to read it. Some of you might already know it.</p>'
  '<p>One of the big things I took from it was what she calls morning pages. The way I use it, you just write down everything that&rsquo;s on your mind, unedited. It doesn&rsquo;t have to make sense or line up. No perfect sentences, no worrying about spelling or punctuation. Whatever thought comes, dump it on the page. Keep going until you feel like you&rsquo;ve got nothing left.</p>'
  '<p>I get the most out of it first thing in the morning. I&rsquo;ll be honest, I don&rsquo;t do it as often as I know I should. But every time I do, I feel lighter.</p>'
  '<p>I&rsquo;d invite you to try it at least once during our weeks together. Morning, night, in the car before you walk in somewhere. Whenever feels right. Nobody reads these but you.</p>'
  '<p class="sign">With love,<br>Jason</p>'
  + area("", 2.6) + '</section>')
for i in range(4):
    P.append(f'<section class="page"><div class="eyebrow">Brain dump</div>' + area("Date:", 0.3).replace('style="height:0.3in"', 'style="height:0.3in;width:40%"') + lined(540, "dump") + '</section>')
rows = "".join(f'<tr><td><input type="text" name="{fid()}"></td><td><input type="text" name="{fid()}"></td><td><input type="text" name="{fid()}"></td></tr>' for _ in range(12))
P.append(f'<section class="page" id="men"><div class="eyebrow">Keep in touch</div><h1>The men <em>in my group.</em></h1>'
  '<p class="lead">Write their names down at our first gathering, and use them. Add a way to reach each other whenever you&rsquo;re ready.</p>'
  f'<table><thead><tr><th style="width:30%">Name</th><th style="width:32%">Phone or email</th><th>Something I learned about him</th></tr></thead><tbody>{rows}</tbody></table>'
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
.lead { font-family: "Crimson Text"; font-size: 15pt; line-height: 1.35; color: #36423B; }
.sign { font-family: "Crimson Text"; font-style: italic; font-size: 16pt; color: #8A5A30; }
.rule { height: .6pt; background: #C8C0AE; margin: 26pt 0 14pt; }
.nameline { width: 100%; border: 0; border-bottom: .6pt solid #B0713E; height: 22pt; font-size: 12pt; background: transparent; }
.toc { list-style: none; padding: 0; margin: 18pt 0 0; }
.toc li { border-bottom: .5pt solid #DAD5CB; }
.toc a { display: block; padding: 4.5pt 0; color: #1F2823; text-decoration: none; font-family: "Crimson Text"; font-size: 13.5pt; }
.toc .tn { display: inline-block; width: 30pt; font-family: "DM Sans"; font-size: 8pt; letter-spacing: .15em; color: #B0713E; padding-top: 4pt; }
.toc .tt { }
.toc a::after { content: target-counter(attr(href), page); float: right; font-family: "DM Sans"; font-size: 9pt; color: #87918B; padding-top: 3pt; }
.toc li.tov a { font-style: italic; color: #8A5A30; }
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
.welcome p { margin: 0 0 11pt; font-size: 11.5pt; line-height: 1.6; }
.wheelbox { text-align: center; margin-top: 8pt; padding: 14pt 0; background: #F3ECDF; border-radius: 6pt; }
.welcome .sign { font-size: 18pt; }
.welcome .lead { margin-bottom: 12pt; font-size: 17pt; }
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
  '<p class="btext">Twelve weeks ends. What you built with these men doesn&rsquo;t have to. Base Camp stays open, so you can keep checking in with the guys you walked with, long after the last gathering.</p>'
  '<p class="btext">If something from these pages comes back to you, open to it and see what you notice now. And if you know a man who could use a room like this, send him our way.</p>'
  '<div class="burl">cairnmen.com</div>'
  '<div class="cfoot">&copy; 2026 CAIRN &middot; ALL RIGHTS RESERVED</div></section>')

html = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(P)}</body></html>'
import os
os.makedirs("../files", exist_ok=True)
HTML(string=html, base_url=".").write_pdf(OUT, pdf_forms=True)
print("ok")
