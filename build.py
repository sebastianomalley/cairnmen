# Builds every page of cairnmen.com: Home, The Path, Resources, About, Join,
# plus the hidden weekly pages (/w/<slug>/).
# Edit the words here, the topics in workbook/conversations.py, the books in books.py.
# Run: python3 build.py
import os, re, sys, hashlib
sys.path.insert(0, "workbook")
from conversations import CONVERSATIONS, WEEK_ID
import books
from notes import FROM_JASON
from readings import READINGS, BOOKS
from closing import POEMS, QUOTES
from wheel import wheel_svg, WHEEL_HOW

# Release schedule for the group page. First gathering date, YYYY-MM-DD.
# Each week unlocks 7 days after the last. Leave blank until the date is set.
START = ""
# Group chat invite link (WhatsApp, Signal, GroupMe). Leave blank until set.
GROUP_CHAT = ""

WORKBOOK = "files/cairn-workbook-r8m4.pdf"
FORM_KEY = "19f84a20-0e99-46cd-95c0-8a7e95db971e"

def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
def wid(t): return WEEK_ID.get(t, slug(t))
def booklink(titles, r):
    if not titles: return ""
    ls = [f'<a href="{r}resources/#{books.bslug(t)}">{t}</a>' for t in titles]
    joined = ls[0] if len(ls) == 1 else ", ".join(ls[:-1]) + " and " + ls[-1]
    return f'<p class="c-booklink">{"The book" if len(ls) == 1 else "Books"} for this week {"is" if len(ls) == 1 else "are"} in the <a href="{r}resources/#books">library</a>. {joined}.</p>'
def ver(*fs): return hashlib.md5(b"".join(open(f, "rb").read() for f in fs)).hexdigest()[:8]
V = ver("css/style.css", "css/cairn.css"); J = ver("js/main.js")
WALK_V = ver("js/walk.js", "js/firebase-config.js")
LOGO_HEAD = open("parts/logo-head.svg").read()
LOGO_BIG = open("parts/logo-big.svg").read()
N = len(CONVERSATIONS)

NAV = [("", "Home"), ("path/", "The Path"), ("resources/", "Resources"), ("about/", "About")]

def head(r, title, desc, body=""):
    return f'''<!DOCTYPE html>
<html lang="en" class="c-html">
<head>
<meta charset="utf-8">
<script>try{{var D=document.documentElement;if(document.fonts&&document.fonts.load){{D.classList.add("fwait");var R=function(){{D.classList.remove("fwait")}};document.fonts.load('400 1em "Crimson Text"').then(R,R);setTimeout(R,2500)}}}}catch(e){{}}</script>
<script>try{{if(sessionStorage.getItem("cairnLogo"))document.documentElement.classList.add("logo-seen");sessionStorage.setItem("cairnLogo","1")}}catch(e){{}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#EEE8DC">
<script>if(/^#book-/.test(location.hash)){{var d=document.documentElement;d.style.scrollBehavior="auto";addEventListener("load",function(){{var t=document.querySelector(location.hash);if(t){{t.classList.add("in","is-in","visible");t.scrollIntoView({{block:"center"}});}}setTimeout(function(){{d.style.scrollBehavior="";}},300);}});}}</script>
<meta name="robots" content="noindex, nofollow">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="{r}img/cairn-men-mark.svg" type="image/svg+xml">
<link rel="manifest" href="{r}manifest.webmanifest">
<link rel="apple-touch-icon" href="{r}img/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Cairn">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Crimson+Text:ital,wght@0,400;0,600;1,400;1,600&family=Cinzel:wght@500&family=DM+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}css/style.css?v={V}">
<link rel="stylesheet" href="{r}css/cairn.css?v={V}">
</head>
<body class="cairn{body}">
<a class="skip" href="#main">Skip to content</a>
<div class="mock-bar">Preview build. Not public yet.</div>
'''

def header(r, active):
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{r}{h or "./"}"{cur if h and h == active else ""}>{t}</a>' for h, t in NAV)
    return f'''<header class="head">
  <div class="wrap">
    <a class="brand" href="{r or "./"}" aria-label="Cairn home">{LOGO_HEAD}</a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
    <nav class="nav" id="site-nav" aria-label="Main">
      {links}
      <a class="nav-signin" href="{r}community/" data-member-link><span>Sign in</span></a>
      <a class="btn{" is-here" if active == "join/" else ""}" href="{r}join/">Join</a>
    </nav>
  </div>
</header>
<main id="main">
'''

def footer(r):
    return f'''</main>
<footer class="foot c-foot c-foot-min">
  <div class="wrap">
    <a class="brand" href="{r or "./"}" aria-label="Cairn home"><img src="{r}img/cairn-men-horizontal-cream.svg" alt="Cairn, a gathering of men" width="200" height="54"></a>
    <p class="c-foot-tag">A gathering of men, wherever you are.</p>
    <div class="c-foot-rule" aria-hidden="true"></div>
    <p class="fine"><span>&copy; <span id="year">2026</span> Cairn</span><b aria-hidden="true">&middot;</b><span>A peer group, not therapy or counseling.</span></p>
  </div>
</footer>
<script src="{r}js/main.js?v={J}"></script>
</body>
</html>
'''

def page_hero(eyebrow, h1, lede):
    return f'''<section class="hero small c-hero">
  <div class="orbs c-orbs" aria-hidden="true"><span></span><span></span><span></span></div>
  <div class="inner">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{h1}</h1>
    <p class="lede">{lede}</p>
  </div>
</section>
'''

def write(path, html):
    d = os.path.dirname(path)
    if d: os.makedirs(d, exist_ok=True)
    open(path, "w").write(html)


def item(t, who, kind, url, note):
    if url:
        u = url.lower()
        if "youtube.com" in u or "youtu.be" in u: act = "Watch on YouTube"
        elif u.endswith(".pdf"): act = "Open the PDF"
        elif kind == "Watch": act = "Watch it"
        elif kind == "Listen": act = "Listen"
        else: act = "Read it"
        link = f'<a class="c-go" href="{url}" target="_blank" rel="noopener">{act} <span aria-hidden="true">&#8599;</span></a>'
        head_ = f'<a href="{url}" target="_blank" rel="noopener">{t}</a>'
    else:
        link = '<span class="c-soon">Link coming</span>'
        head_ = t
    by = f'<span class="by">{who}</span>' if who else ''
    return f'<li><span class="c-kind">{kind}</span><div><b>{head_}</b>{by}<p>{note}</p>{link}</div></li>'

def week_body(i, c, r):
    title, opener, themes, further, qs = c
    rd = READINGS.get(title, {"try": [], "items": []})
    tries = "".join(f"<li>{t}</li>" for t in rd["try"])
    items = "".join(item(*x) for x in rd["items"])
    bt = BOOKS.get(title, [])
    bk = f'''<section class="sec c-steel">
  <div class="wrap">
    <p class="eyebrow">For the bookshelf</p>
    <h2>{"A book" if len(bt) == 1 else "Books"} for <em>this week</em></h2>
    {books.week_books(bt, r)}
  </div>
</section>''' if bt else ""
    qt = QUOTES.get(title)
    epi = f'''<section class="c-epi"><div class="wrap"><blockquote><p>&ldquo;{qt[0]}&rdquo;</p><cite>{qt[1]}</cite></blockquote></div></section>''' if qt else ""
    pm = POEMS.get(title)
    def verse(t):
        out = []
        for st in t.split("\n\n"):
            ls = [('<span class="ln ind">' + l.strip() + '</span>') if l.startswith("  ") else ('<span class="ln">' + l + '</span>') for l in st.split("\n")]
            out.append("<p>" + "".join(ls) + "</p>")
        return "".join(out)
    if pm and pm[4]:
        pbody = f'''<div class="c-verse">{verse(pm[4])}</div>'''
        pfoot = f'''<a class="c-poem-src" href="{pm[2]}" target="_blank" rel="noopener">Source &#8599;</a>'''
    elif pm:
        pbody = f'''<p class="c-poem-note">{pm[3]}</p><p class="c-poem-why">Still under copyright, so we link to it instead of printing it here.</p>'''
        pfoot = f'''<a class="c-poem-go" href="{pm[2]}" target="_blank" rel="noopener">Read it &#8599;</a>'''
    poem = f'''<section class="sec c-poem" hidden>
  <div class="wrap">
    <p class="eyebrow">Only you see this</p>
    <h2>The closing <em>poem</em></h2>
    <p class="c-poem-lede">Read it out loud to close the gathering.</p>
    <article class="c-poem-card">
      <h3>{pm[0]}</h3>
      <p class="c-poem-by">{pm[1]}</p>
      {pbody}
      {pfoot}
    </article>
  </div>
</section>
<script>try{{if(localStorage.getItem("cairnHost")==="1")document.querySelector(".c-poem").hidden=false}}catch(e){{}}</script>''' if pm else ""
    walk = f'''<section class="sec c-walk" data-week="{i}" data-total="{len(CONVERSATIONS)}" hidden>
  <div class="wrap">
    <p class="eyebrow">Close the week</p>
    <h2>Lay your <em>stone</em></h2>
    <div class="c-cairn" aria-hidden="true"></div>
    <p class="c-cairn-n"></p>
    <p class="c-walk-lede">When this week feels done to you, mark it walked. It adds a stone to your trail. It's just for you, and no one's keeping score.</p>
    <button class="c-walk-btn" type="button" aria-pressed="false"><span class="c-walk-stone" aria-hidden="true"></span><span class="c-walk-label">Mark this week walked</span></button>
    <p class="c-walk-msg" role="status"></p>
  </div>
</section>
<script type="module" src="{r}js/walk.js?v={WALK_V}"></script>'''
    chat = f'<p class="c-chat"><a class="btn btn-stone" href="{GROUP_CHAT}" target="_blank" rel="noopener">Talk about it in the group chat</a></p>' if GROUP_CHAT else ''
    wheel = f'''<section class="sec c-wheel">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">A tool for this week</p><h2>The feelings <em>wheel</em></h2><p class="side-note">{WHEEL_HOW}</p></div></div>
    <div class="main reveal"><div class="c-wheelbox">{wheel_svg()}</div><a class="c-wheel-dl" href="{r}files/cairn-feelings-wheel.png" download="Cairn feelings wheel.png"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M12 4v11m0 0l-4.5-4.5M12 15l4.5-4.5M5 19.5h14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>Save the wheel</a></div>
  </div>
</section>''' if title == "Emotion" else ""
    nread = len(rd["items"])
    deeper = f'''<section class="sec c-deeper">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">If you want more</p><h2>This week's <em>readings</em></h2><p class="side-note">A few to choose from. Start with whatever pulls at you, or none at all.</p></div></div>
    <div class="main reveal">
      <ul class="c-reads">{items}</ul>
      {booklink(bt, r)}
    </div>
  </div>
</section>''' if nread else ""
    fj = FROM_JASON.get(title)
    fromj = ('<section class="sec c-from"><div class="wrap"><article class="c-from-card reveal"><p class="eyebrow">From Jason</p>'
             + "".join(f'<p>{t}</p>' for t in fj[:-1]) + f'<p class="c-from-q">{fj[-1]}</p></article></div></section>') if fj else ""
    return f'''{epi}
{fromj}
<section class="sec c-sand">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">When we gather</p><h2>What we might <em>talk about</em></h2><p class="side-note">Starting points, not answers. Come at it from wherever you are.</p></div></div>
    <ul class="main fit-list one reveal">{"".join(f"<li>{t}</li>" for t in themes)}</ul>
  </div>
</section>
<section class="sec c-slate">
  <div class="wrap">
    <p class="eyebrow">To sit with</p>
    <h2>A few <em>questions</em></h2>
    <div class="steps three reveal">{"".join(f'<div class="step"><p class="c-q">{q}</p></div>' for q in qs)}</div>
    <p class="c-note">There's space for these on pages {6+2*i+(2 if i>5 else 0)} and {7+2*i+(2 if i>5 else 0)} of your workbook. <a href="{r}{WORKBOOK}" download style="color:inherit">Download it here</a>.</p>
    {SHARE(wid(c[0]), r)}
  </div>
</section>
<section class="sec c-moss">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">Between gatherings</p><h2>Things to <em>try on</em></h2><p class="side-note">Pick one, or none. They're here if you want them.</p></div></div>
    <ul class="main fit-list one reveal">{tries}</ul>
  </div>
</section>
{wheel}
{deeper}
{walk}
{poem}
'''

SHARE = lambda sl, r: f'''<div class="c-share">
  <p class="mini-h">Share a reflection</p>
  <p>Read something, tried something, noticed something? Share it with the group. What stood out, what it stirred up, what you're sitting with.</p>
  <p>If it feels right, end with a question for the other men. It's an invitation, not homework. If nothing comes, that's fine too. It's a muscle, and it gets easier.</p>
  <p><a class="btn btn-stone" href="{r}community/#s={sl}">Share in the group</a></p>
</div>'''

PAGES = {}

# ---------------------------------------------------------------- HOME
PAGES["index.html"] = ("", "Cairn | A gathering of men",
"Cairn is a small gathering of men, wherever they are. Shoulder to shoulder. Breath to breath.", " is-home", f'''
<section class="c-land">
  <div class="orbs c-orbs" aria-hidden="true"><span></span><span></span><span></span></div>
  <div class="c-land-inner">
    <div class="c-biglogo-wrap">{LOGO_BIG}</div>
    <p class="c-land-lede">Shoulder to shoulder. Breath to breath.</p>
    <p class="c-land-sub">Once a week for ten weeks. Share or just listen.</p>
    <div class="btn-row c-land-btns">
      <a class="btn btn-stone" href="join/">Get on the list</a>
      <a class="btn btn-line" href="#what">What it is</a>
    </div>
  </div>
  <a class="c-land-down" href="#what" aria-label="Scroll down">&darr;</a>
</section>

<section class="sec c-sand" id="what">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">What it is</p><h2>A gathering, <em>not a class.</em></h2></div></div>
    <div class="main reveal">
      <p>Cairn is a small men's group for honest conversation. We meet once a week for ten weeks and talk about what it takes to live well... how we run, what we feel, what scares us, our bodies, the people we love, and what we want to do with the time we've got. No judgment, no pressure, no one trying to fix anyone.</p>
      <p>You can share or just listen. Both are welcome, every time. And if you've never been in a men's group before, you're especially welcome here.</p>
    </div>
  </div>
</section>

<section class="sec c-slate">
  <div class="wrap">
    <p class="eyebrow">Come as you are</p>
    <h2>All you have to do <em>is show up.</em></h2>
    <div class="steps three reveal">
      <div class="step"><h3>Listen</h3><p>Some nights you'll just want to take it in. That's enough.</p></div>
      <div class="step"><h3>Share</h3><p>When you're ready, say what's true for you, wherever you're at.</p></div>
      <div class="step"><h3>Belong</h3><p>The same faces, week after week, and a room where you don't have to perform.</p></div>
    </div>
  </div>
</section>

<section class="sec c-moss" id="meaning">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">Why Cairn</p><h2>Markers <em>along the way.</em></h2></div></div>
    <div class="main reveal">
      <p>A cairn is a small stack of stones left by people who walked a path before you. You come across one and you know someone's been here. You're not lost, and you're not the first.</p>
      <p>That's all Cairn is. A place to come across other men on the same road. Every group finds its own shape, made by whoever shows up. Nothing to build, nothing to prove.</p>
    </div>
  </div>
</section>

<section class="sec c-sand">
  <div class="wrap">
    <p class="eyebrow">Find your way around</p>
    <h2>Where to <em>go next</em></h2>
    <div class="c-doors reveal">
      <a class="c-door" href="path/"><span class="n">01</span><b>The Path</b><span>Ten conversations and the workbook we use along the way.</span><i aria-hidden="true">&rarr;</i></a>
      <a class="c-door" href="resources/"><span class="n">02</span><b>Resources</b><span>Books that have meant something to me and to men I've sat with.</span><i aria-hidden="true">&rarr;</i></a>
      <a class="c-door" href="about/"><span class="n">03</span><b>About</b><span>Who I am, and why I started Cairn.</span><i aria-hidden="true">&rarr;</i></a>
    </div>
  </div>
</section>
''')

# ---------------------------------------------------------------- THE PATH
OVERLOOK = "Halfway through, we hit the aid station. In an ultra, you don't stop there. You keep moving... refuel, check in with your crew and get back out on the trail. At the end of Week 5 we take a few minutes to talk about the group itself... what's helped you feel at home, what would make it easier to speak or listen, and how we want to show up for each other in the miles ahead."
COMMIT = "We ask every man to make room for all ten gatherings and to be there on time. In ultras they say time on feet is what builds you. Same here. That's how trust gets built. Life happens, though. If you have to miss a week, just let me know. We'll be glad to see you when you're back."
RHYTHM = "About 90 minutes. The room opens ten minutes early to say hi and settle in. We start with a short guided meditation and a one-word check-in, then open the floor... anything worth sharing with the group this week? From there we get into the week's conversation, and we close with a poem."
OVERLOOK_LI = '<li class="c-overlook"><span class="n"><img src="../img/cairn-men-mark.svg" alt=""></span><div><b>The aid station</b><span>' + OVERLOOK + '</span></div></li>'
topics = "".join(f'<li><span class="n">{i:02d}</span><div><b>{c[0]}</b><span>{c[1]}</span></div></li>' + (OVERLOOK_LI if i == 5 else "") for i, c in enumerate(CONVERSATIONS, 1))
PAGES["path/index.html"] = ("path/", "The Path | Cairn",
"Ten conversations Cairn groups walk through together, and the workbook that goes with them.", "", page_hero(
"The Path", "Ten <em>conversations.</em>",
"A loose path we walk together, one conversation at a time. It starts with who you are, goes deeper as the group builds trust, and ends with what death can teach us about living.") + f'''
<section class="sec c-sand">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">What we talk about</p><h2>One step <em>at a time</em></h2><p class="side-note">Each group finds its own pace. These are a starting place, not a syllabus.</p></div></div>
    <div class="main"><ol class="c-path">{topics}</ol></div>
  </div>
</section>

<section class="sec c-slate" id="every-week">
  <div class="wrap">
    <p class="eyebrow">Every week</p>
    <h2>A few things <em>we try to carry.</em></h2>
    <p class="c-rhythm">{RHYTHM}</p>
    <div class="steps three reveal">
      <div class="step"><h3>Lay a stone</h3><p>We open by checking in. How are you showing up today? If there's a small step you took since last time, that's a stone on the pile. Big or small, it counts. Growth is slow, like turning a big ship, so we notice every step.</p></div>
      <div class="step"><h3>Stay curious</h3><p>None of us has it all figured out, and that's kind of the point. There's always more going on than we can see.</p></div>
      <div class="step"><h3>Speak from your own experience</h3><p>Just where you're at, no fixing and no advice unless someone asks. Your own experience is the thing only you can bring.</p></div>
      <div class="step"><h3>Try things on</h3><p>Every practice is something to try, like clothes in a fitting room. Keep what fits. Leave what doesn't.</p></div>
      <div class="step"><h3>Go slow</h3><p>You can't do this work slow enough. It has to settle in before it becomes yours.</p></div>
      <div class="step"><h3>Hold space</h3><p>We don't fix and we don't rush to fill the silence. We let each man have his own experience, and we do the same for ourselves.</p></div>
      <div class="step"><h3>Let it be uncomfortable</h3><p>New muscles and new wiring feel awkward at first. Don't react. Let it move through you.</p></div>
      <div class="step"><h3>Set yourself up</h3><p>Before a hard step, make a plan. When, where, who you'll tell, and how you'll take care of yourself after. There's a page for it at the back of the workbook.</p></div>
      <div class="step"><h3>Take a Cairn Walk or Run</h3><p>Get out of your head and into your body. A quick brain dump first helps, if you have the time. Then walk, hike or run until things go quiet, look around, and bring back one thing that stopped you, like a stone for the pile.</p></div>
    </div>
  </div>
</section>

<section class="sec c-moss" id="workbook">
  <div class="wrap c-wb">
    <div class="reveal">
      <p class="eyebrow">The workbook</p>
      <h2>Something to <em>write in.</em></h2>
      <p>Every man who joins a group gets the Cairn workbook. It's a quiet place for your own notes, with a few questions for each conversation and a few ideas if you want to go further.</p>
      <p>Nothing's required. Use it as much or as little as you like.</p>
      <div class="btn-row"><a class="btn" href="../join/">Get on the list</a></div>
    </div>
    <div class="c-wb-pages reveal">
      <img src="../img/wb-cover.jpg" alt="The Cairn Workbook cover">
      <img src="../img/wb-anger.jpg" alt="A sample workbook page on anger">
      <img src="../img/wb-anger-reflect.jpg" alt="A sample reflections page">
    </div>
  </div>
</section>
''')

# ---------------------------------------------------------------- RESOURCES
shelves, nbooks = books.render()
PAGES["resources/index.html"] = ("resources/", "Resources | Cairn",
"Books that have meant something to Cairn men, on knowing yourself, being a man, body and mind, love and meaning.", "", page_hero(
"Resources", "Books that <em>helped.</em>",
"A few that have meant something to me and to men I've sat with. Pick one up if it calls to you.") + shelves + f'''
<section class="sec c-wheel-pointer" id="tools">
  <div class="wrap"><p class="eyebrow">Tools to keep handy</p><p class="c-wheel-go">The feelings wheel lives in <a href="../w/{wid("Emotion")}/">Week 03, Emotion</a>, with a version you can download for your phone.</p></div>
</section>''')

# ---------------------------------------------------------------- ABOUT
PAGES["about/index.html"] = ("about/", "About | Cairn",
"Jason O'Malley on who he is and why he started Cairn, a gathering of men.", "", '''<section class="c-who">
  <div class="c-who-photo"><img src="../img/jason.jpg" alt="Jason O'Malley, smiling, with a grey beard" width="900" height="900"></div>
  <div class="c-who-title"><h1>Who <em>am I?</em></h1></div>
</section>
<section class="sec c-about-sec">
  <div class="wrap c-about-one">
    <div class="reveal c-about-text">
      <p class="c-lede-big">I'm Jason. I run ultramarathons, I sit with people at the end of their lives as an end-of-life doula, and I started Cairn because I needed it before I ever built it.</p>
      <p>I was an athletic kid. Then I lost someone close to me and didn't have the tools to carry it. I numbed out, first with a prescription I didn't know could hook me, then with drinking, until I hit bottom.</p>
      <p>The climb back was slow, and it was physical. Running, boxing, therapy, and every book I could get my hands on. Cairn is the room I wish I'd had along the way.</p>
      <p class="c-story-link"><a href="../story/">Jason's full story <span aria-hidden="true">&rarr;</span></a></p>
      <p class="c-inside">See you inside.</p>
      <p class="c-with">With love,</p>
      <p class="c-sig"><svg class="sig-svg" viewBox="-60 440 4760 2260" role="img" aria-label="Jason"><defs><mask id="sig-ink" maskUnits="userSpaceOnUse" x="-60" y="440" width="4760" height="2260"><g class="sig-pen" fill="none" stroke="#fff" stroke-width="260" stroke-linecap="round" stroke-linejoin="round"><path pathLength="1" style="--d:0.99s;--t:0.00s" d="M732 1446 L693 1506 L654 1542 L612 1569 L579 1581 L531 1590 L513 1590 L510 1593 L489 1593 L486 1596 L441 1596 L402 1587 L348 1557 L315 1524 L297 1485 L288 1449 L288 1431 L291 1428 L303 1347 L327 1287 L369 1221 L429 1152 L507 1077 L573 1020 L660 954 L732 906 L810 858 L951 783 L957 783 L1038 744 L1107 720 L1131 708 L1233 675 L1302 660 L1326 651 L1386 642 L1416 633 L1512 627 L1515 624 L1554 624 L1557 621 L1617 618 L1632 633 L1650 621 L1686 615 L1650 621 L1632 633 L1620 621 L1632 633 L1590 777 L1575 792 L1434 981 L1332 1128 L1275 1203 L1266 1221 L1239 1254 L1230 1272 L1188 1326 L1179 1344 L1167 1356 L1158 1374 L1080 1485 L1053 1518 L1023 1566 L1005 1587 L975 1707 L969 1719 L969 1725 L975 1731 L969 1725 L960 1731 L855 1821 L828 1833 L729 1920 L720 1926 L717 1923 L720 1932 L711 1956 L687 2058 L681 2067 L630 2136 L528 2262 L471 2325 L399 2394 L330 2448 L261 2484 L219 2493 L177 2496 L174 2499 L129 2496 L96 2484 L81 2463 L75 2409 L90 2334 L102 2316 L102 2310 L150 2250 L201 2202 L249 2166 L282 2136 L354 2082 L471 2004 L573 1944 L687 1920 L702 1920 L720 1926 L828 1833 L855 1821 L969 1725 L981 1737 L990 1737 L1110 1707 L1197 1644 L1242 1605"/><path pathLength="1" style="--d:0.83s;--t:1.15s" d="M2064 1344 L2031 1311 L2016 1311 L1995 1299 L1953 1287 L1899 1284 L1815 1311 L1746 1347 L1677 1395 L1635 1431 L1533 1536 L1494 1587 L1452 1653 L1422 1713 L1413 1749 L1407 1758 L1404 1803 L1401 1806 L1401 1845 L1410 1887 L1416 1893 L1416 1902 L1428 1914 L1452 1923 L1485 1929 L1560 1914 L1578 1905 L1674 1833 L1797 1716 L1902 1680 L1908 1662 L1914 1656 L1941 1599 L1974 1545 L1983 1524 L2034 1443 L2034 1437 L2061 1398 L2064 1371 L2070 1356 L2070 1350 L2064 1344 L2070 1350 L2097 1338 L2118 1308 L2139 1287 L2148 1284 L2139 1287 L2118 1308 L2097 1338 L2070 1350 L2064 1344 L2070 1350 L2070 1356 L2064 1371 L2061 1398 L2034 1437 L2034 1443 L1983 1524 L1902 1677 L1917 1695 L1911 1866 L1920 1905 L1941 1932 L1977 1941 L1995 1941 L2076 1923 L2118 1899 L2139 1881 L2235 1854 L2238 1851 L2235 1827 L2262 1743 L2265 1713 L2268 1710 L2265 1713 L2262 1743 L2235 1827 L2235 1839 L2238 1851 L2253 1863 L2253 1872 L2265 1899 L2289 1923 L2301 1929 L2346 1938 L2370 1938 L2373 1941 L2406 1941 L2409 1938 L2484 1932 L2499 1926 L2514 1926 L2523 1920 L2538 1920 L2610 1896 L2658 1875 L2697 1851 L2730 1818 L2751 1746 L2748 1725 L2736 1689 L2694 1662 L2634 1641 L2478 1605 L2445 1593 L2421 1590 L2373 1569 L2364 1560 L2355 1536 L2352 1524 L2355 1497 L2373 1437 L2439 1371 L2514 1320 L2592 1281 L2643 1260 L2652 1260 L2661 1254 L2712 1239 L2727 1239 L2739 1233 L2832 1224 L2835 1221 L2865 1221 L2868 1218 L2877 1221 L2886 1239 L2889 1242 L2895 1239 L2886 1245 L2877 1272 L2853 1320 L2838 1341 L2805 1347"/><path pathLength="1" style="--d:0.29s;--t:2.14s" d="M3495 1248 L3447 1254 L3396 1275 L3354 1299 L3285 1347 L3228 1395 L3165 1458 L3093 1551 L3063 1599 L3033 1659 L3021 1689 L3006 1749 L3000 1821 L2997 1824 L3000 1827 L3003 1863 L3015 1899 L3039 1923 L3084 1935 L3105 1935 L3108 1932 L3177 1923 L3237 1896 L3297 1857 L3342 1821 L3417 1746 L3480 1674 L3549 1578 L3582 1524 L3612 1461 L3621 1401 L3627 1383 L3630 1341 L3618 1308 L3606 1296 L3579 1293 L3567 1287"/><path pathLength="1" style="--d:0.49s;--t:2.59s" d="M4125 1209 L4095 1233 L4056 1275 L3990 1374 L3969 1479 L3963 1503 L3957 1512 L3903 1578 L3900 1587 L3879 1611 L3810 1707 L3807 1716 L3795 1728 L3792 1737 L3762 1776 L3759 1785 L3744 1803 L3699 1875 L3675 1905 L3672 1914 L3624 1929 L3672 1914 L3675 1905 L3699 1875 L3762 1776 L3792 1737 L3795 1728 L3807 1716 L3840 1665 L3963 1500 L3966 1503 L3978 1500 L3993 1503 L4089 1470 L4194 1365 L4245 1323 L4275 1302 L4341 1284 L4353 1284 L4383 1275 L4401 1275 L4410 1284 L4383 1404 L4341 1473 L4260 1593 L4203 1695 L4185 1734 L4173 1773 L4170 1806 L4164 1827 L4164 1848 L4161 1851 L4173 1902 L4200 1929 L4212 1935 L4254 1944 L4341 1929 L4374 1917 L4437 1875 L4536 1788 L4551 1770 L4566 1743 L4572 1728 L4578 1692"/></g></mask></defs><path d="M1059 1662Q1096 1644 1162.5 1617.5Q1229 1591 1247 1591Q1260 1591 1260.0 1605.0Q1260 1619 1253.0 1634.0Q1246 1649 1238.5 1660.0Q1231 1671 1219 1687L1204 1707Q1156 1775 1066 1820Q1035 1836 976.5 1862.0Q918 1888 895 1900L842 1980Q673 2230 559.5 2355.0Q446 2480 349.5 2536.0Q253 2592 125 2592Q63 2592 31.5 2538.5Q0 2485 0.0 2418.5Q0 2352 41.5 2281.0Q83 2210 156.0 2145.5Q229 2081 309.0 2023.5Q389 1966 486 1912Q643 1827 791 1759Q1155 1223 1530 720Q1538 712 1538.0 708.0Q1538 704 1508.0 704.0Q1478 704 1374 724Q1147 770 923.0 890.5Q699 1011 539.0 1166.5Q379 1322 379 1419Q379 1468 421.0 1499.5Q463 1531 511.5 1531.0Q560 1531 611.5 1506.5Q663 1482 697.0 1457.5Q731 1433 736.0 1433.0Q741 1433 741 1447Q741 1520 702.5 1572.5Q664 1625 596.0 1651.0Q528 1677 465.5 1677.0Q403 1677 338.0 1651.0Q273 1625 227.5 1570.0Q182 1515 182 1445Q182 1415 195 1374Q294 1052 842 753Q1030 651 1262.5 588.5Q1495 526 1702 526Q1740 526 1768.0 550.0Q1796 574 1796.0 601.0Q1796 628 1792.0 639.0Q1788 650 1756.0 696.0Q1724 742 1691 785Q1600 903 1536.0 988.0Q1472 1073 1059 1662ZM635 1996Q143 2301 143 2404Q143 2426 177.5 2426.0Q212 2426 268.0 2391.0Q324 2356 373.5 2309.0Q423 2262 479 2196Q560 2100 635 1996ZM2139 1230Q2215 1230 2215 1282Q2215 1310 2202.0 1323.0Q2189 1336 2146.5 1409.5Q2104 1483 2052.5 1597.5Q2001 1712 1986 1793Q1983 1803 1983 1821Q1983 1876 2013.0 1876.0Q2043 1876 2084.0 1847.5Q2125 1819 2157.0 1786.5Q2189 1754 2219.5 1720.0Q2250 1686 2256.0 1681.0Q2262 1676 2274 1676Q2293 1676 2297.0 1705.0Q2301 1734 2301.0 1765.0Q2301 1796 2295 1808Q2266 1865 2167.5 1945.0Q2069 2025 1988.5 2025.0Q1908 2025 1870.0 1976.0Q1832 1927 1832.0 1867.5Q1832 1808 1852 1763Q1769 1871 1661.5 1946.0Q1554 2021 1486.0 2021.0Q1418 2021 1375 1980Q1320 1929 1320.0 1838.5Q1320 1748 1360.5 1656.5Q1401 1565 1467.0 1489.5Q1533 1414 1612 1352Q1778 1222 1918 1222Q1972 1222 2006.0 1240.0Q2040 1258 2049 1285Q2073 1249 2089.5 1239.5Q2106 1230 2139 1230ZM2006 1341Q1835 1341 1652 1531Q1587 1599 1532.5 1694.0Q1478 1789 1478.0 1824.0Q1478 1859 1498 1859Q1526 1859 1654.0 1748.5Q1782 1638 1824 1586Q1870 1528 2006 1341ZM2320 1790 2319 1806Q2319 1831 2338.0 1849.0Q2357 1867 2373 1867Q2493 1867 2585.5 1831.0Q2678 1795 2678 1759Q2678 1742 2644.5 1729.5Q2611 1717 2531.5 1698.5Q2452 1680 2416.0 1669.5Q2380 1659 2359.0 1650.0Q2338 1641 2316 1625Q2269 1592 2269.0 1526.5Q2269 1461 2317.5 1396.5Q2366 1332 2439.0 1286.0Q2512 1240 2596 1205Q2762 1136 2875 1136Q2986 1136 3012 1184Q3020 1201 3020 1222V1229Q3020 1282 2997.5 1312.0Q2975 1342 2926.5 1366.0Q2878 1390 2849.5 1390.0Q2821 1390 2813.5 1386.0Q2806 1382 2801.0 1375.5Q2796 1369 2788.5 1366.0Q2781 1363 2781.0 1351.0Q2781 1339 2791.0 1326.5Q2801 1314 2805 1300Q2739 1303 2667.0 1330.5Q2595 1358 2543.5 1392.0Q2492 1426 2458.0 1457.0Q2424 1488 2424.0 1502.5Q2424 1517 2470 1526Q2677 1567 2742.0 1597.0Q2807 1627 2832.0 1665.0Q2857 1703 2857 1734Q2857 1798 2806.0 1855.0Q2755 1912 2680 1948Q2519 2027 2399.5 2027.0Q2280 2027 2234.5 1990.5Q2189 1954 2189.0 1904.0Q2189 1854 2214.5 1811.5Q2240 1769 2280.0 1769.0Q2320 1769 2320 1790ZM3219 1312Q3382 1181 3505 1181Q3560 1181 3588 1208Q3598 1217 3598 1224V1230Q3612 1228 3642.0 1228.0Q3672 1228 3703.5 1255.0Q3735 1282 3735.0 1337.5Q3735 1393 3696.0 1481.5Q3657 1570 3589.0 1661.5Q3521 1753 3439.5 1833.5Q3358 1914 3263.5 1965.5Q3169 2017 3092.0 2017.0Q3015 2017 2968.5 1968.5Q2922 1920 2922.0 1833.5Q2922 1747 2964.5 1642.0Q3007 1537 3074.0 1456.5Q3141 1376 3219 1312ZM3541 1361H3534Q3499 1361 3499 1310Q3426 1334 3346.0 1394.0Q3266 1454 3203 1536Q3075 1700 3073 1813Q3073 1869 3114.0 1869.0Q3155 1869 3236.0 1815.0Q3317 1761 3396.5 1661.0Q3476 1561 3515.5 1487.5Q3555 1414 3555.0 1387.5Q3555 1361 3541 1361ZM4235 1836Q4235 1880 4295 1880Q4327 1880 4375.5 1848.0Q4424 1816 4463 1778Q4567 1675 4581 1675Q4607 1675 4607.0 1750.0Q4607 1825 4560 1853Q4417 1982 4339 2010Q4295 2025 4242.0 2024.0Q4189 2023 4137.0 1978.0Q4085 1933 4085.0 1868.5Q4085 1804 4119.0 1722.0Q4153 1640 4188.5 1581.5Q4224 1523 4276.0 1445.5Q4328 1368 4331 1349L4329 1347Q4296 1350 4165.5 1477.0Q4035 1604 3950.0 1698.0Q3865 1792 3747 1949Q3714 1992 3693.0 1992.0Q3672 1992 3636.5 1978.5Q3601 1965 3593.0 1959.0Q3585 1953 3585.0 1941.0Q3585 1929 3592.0 1911.5Q3599 1894 3605.5 1882.5Q3612 1871 3627.0 1847.0Q3642 1823 3686.5 1745.5Q3731 1668 3823.0 1514.0Q3915 1360 3933 1328Q3971 1262 3995 1232Q4040 1175 4147 1175Q4171 1175 4171 1205Q4171 1252 4084 1382L4042 1445Q4215 1253 4334 1202Q4392 1177 4438.5 1177.0Q4485 1177 4512.5 1202.0Q4540 1227 4540.0 1257.5Q4540 1288 4519.0 1330.5Q4498 1373 4476.5 1406.5Q4455 1440 4420.0 1491.0Q4385 1542 4382.0 1546.5Q4379 1551 4366.5 1570.5Q4354 1590 4348.0 1599.0Q4342 1608 4328.0 1630.5Q4314 1653 4305.5 1668.0Q4297 1683 4284.5 1705.0Q4272 1727 4264.5 1743.0Q4257 1759 4249 1778Q4235 1813 4235 1836Z" fill="currentColor" mask="url(#sig-ink)"/></svg></p>
      <script>
      // Sign "Jason" once, the first time someone scrolls to it. After that it's just there.
      (function () {
        var el = document.querySelector(".c-sig svg"); if (!el) return;
        var seen = false; try { seen = localStorage.getItem("cairnSignedPen") === "1"; } catch (e) {}
        var still = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
        if (seen || still || !("IntersectionObserver" in window)) return;
        el.classList.add("sig-wait");
        var io = new IntersectionObserver(function (es) {
          if (!es[0].isIntersecting) return;
          io.disconnect();
          setTimeout(function () { el.classList.add("sig-go"); }, 350);
          try { localStorage.setItem("cairnSignedPen", "1"); } catch (e) {}
        }, { threshold: 0, rootMargin: "0px 0px -15% 0px" });
        io.observe(el.parentNode);
      })();
      </script>
      <p class="c-about-join"><a class="btn" href="../join/">Join the next group</a></p>
    </div>
  </div>
</section>

''')

PAGES["story/index.html"] = ("about/", "Jason's story | Cairn",
"The full story of how Jason O'Malley got here, and why he started Cairn.", "", '''<section class="c-who">
  <div class="c-who-photo"><img src="../img/jason.jpg" alt="Jason O'Malley, smiling, with a grey beard" width="900" height="900"></div>
  <div class="c-who-title"><h1>The full <em>story.</em></h1></div>
</section>
<section class="sec c-about-sec">
  <div class="wrap c-about-one">
    <div class="reveal c-about-text">
      <p>Some days I feel like I have a pretty good grasp on that. Other days I feel like I know absolutely nothing about who I am. I used to think I'd get more certain as I got older. Turns out the more I learn, the less I feel like I know, and I've gotten comfortable with that.</p>
      <p>I grew up an athlete. Sports were where I made the most sense to myself.</p>
      <p>Almost twenty years ago, a loss in my family knocked the light out of me. I didn't want to feel any of it, so for a long time I didn't. I numbed out and kept going. It started with a prescription. Nobody told me I could get hooked on something a doctor handed me, or what it would take to come off it. Then it was drinking. Eventually I hit bottom, and thankfully, I bounced off of it. I consider that a gift, because I've known plenty of people who weren't as fortunate. From there, I started living my life with intention. I got into therapy. I read every book and listened to every podcast on health and well-being I could get my hands on. I made that my main priority and began rebuilding my life brick by brick.</p>
      <p>My body came back first, through running and boxing. And slowly I started facing the fears I'd spent years outrunning.</p>
      <p>The more I did that work, the more I learned about myself, or at least the more it challenged who I thought I was. And somewhere in there, I started seeing people differently. I could hear them better. I could see them more clearly. We're all human, and life is hard. While we're all doing the best we can with the tools we've been given, there's a lot of this life stuff we just haven't had the tools for. That opened me up to more compassion for other people, and eventually for myself too.</p>
      <p>Loss kept showing up. As people close to me came to the end of their lives, I brought that compassion into the room with me, and I saw what a difference it made. So many people at the end of life don't feel seen, heard or valued. Understanding that, I wanted to show up better, so I became a certified end-of-life doula. Among many things, it taught me how to hold space for someone. Oftentimes that just means sitting in it with them, whatever they're navigating.</p>
      <p>Around the same time, I realized I needed a deeper connection with other men. That's not always easy to find, and breaking through that barrier with men can be hard. It had always come fairly easy for me with women, and as a result, I never really felt like one of the guys. The men in my life are awesome. I just had a need that wasn't being met, connecting with like-minded men on a deeper level. I went looking and found a men's group built around the same kind of work I'd been doing. Then I sat on it. I had a lot going on at the time, and I figured if I walked in carrying all of it, it was going to come up, and that wouldn't be good for me or for the group. So I decided to wait until I had it all figured out, but that day never came. Two or three years had gone by, and I had applied every tool I had learned up to that point, but none of them were able to get me unstuck. Eventually, I decided to just jump in, and I joined the group. Sure enough, all of it came up. As it turned out, the group was exactly the right place for that to happen, and exactly what I needed to finally work through what I'd been stuck in.</p>
      <p>In a lot of places in my life, with family, friends and in my partnership, I find myself in a leadership role. Reading <em>Becoming a Buffalo</em> helped me realize that when I needed someone to lean on, most of the time I only had myself. I understand now that's why I joined that group. Not to lean, per se, or put all my shit on another man or a group of men, but to charge through the fucking storm together, shoulder to shoulder, breath to breath.</p>
      <p>When the group ended, I knew I wanted that kind of connection to be a regular part of my life, and I figured other men probably did too. That's why I started Cairn. Not because I've got it all figured out, but because I don't, and I'd rather do life with other people. The everyday stuff is great. I love it. But we've all got a lot going on, and we need each other on a deeper level too. There's something kind of magical that happens when a few of us sit down and get real.</p>
      <p class="c-inside">See you inside.</p>
      <p class="c-with">With love,</p>
      <p class="c-sig"><svg class="sig-svg" viewBox="-60 440 4760 2260" role="img" aria-label="Jason"><defs><mask id="sig-ink" maskUnits="userSpaceOnUse" x="-60" y="440" width="4760" height="2260"><g class="sig-pen" fill="none" stroke="#fff" stroke-width="260" stroke-linecap="round" stroke-linejoin="round"><path pathLength="1" style="--d:0.99s;--t:0.00s" d="M732 1446 L693 1506 L654 1542 L612 1569 L579 1581 L531 1590 L513 1590 L510 1593 L489 1593 L486 1596 L441 1596 L402 1587 L348 1557 L315 1524 L297 1485 L288 1449 L288 1431 L291 1428 L303 1347 L327 1287 L369 1221 L429 1152 L507 1077 L573 1020 L660 954 L732 906 L810 858 L951 783 L957 783 L1038 744 L1107 720 L1131 708 L1233 675 L1302 660 L1326 651 L1386 642 L1416 633 L1512 627 L1515 624 L1554 624 L1557 621 L1617 618 L1632 633 L1650 621 L1686 615 L1650 621 L1632 633 L1620 621 L1632 633 L1590 777 L1575 792 L1434 981 L1332 1128 L1275 1203 L1266 1221 L1239 1254 L1230 1272 L1188 1326 L1179 1344 L1167 1356 L1158 1374 L1080 1485 L1053 1518 L1023 1566 L1005 1587 L975 1707 L969 1719 L969 1725 L975 1731 L969 1725 L960 1731 L855 1821 L828 1833 L729 1920 L720 1926 L717 1923 L720 1932 L711 1956 L687 2058 L681 2067 L630 2136 L528 2262 L471 2325 L399 2394 L330 2448 L261 2484 L219 2493 L177 2496 L174 2499 L129 2496 L96 2484 L81 2463 L75 2409 L90 2334 L102 2316 L102 2310 L150 2250 L201 2202 L249 2166 L282 2136 L354 2082 L471 2004 L573 1944 L687 1920 L702 1920 L720 1926 L828 1833 L855 1821 L969 1725 L981 1737 L990 1737 L1110 1707 L1197 1644 L1242 1605"/><path pathLength="1" style="--d:0.83s;--t:1.15s" d="M2064 1344 L2031 1311 L2016 1311 L1995 1299 L1953 1287 L1899 1284 L1815 1311 L1746 1347 L1677 1395 L1635 1431 L1533 1536 L1494 1587 L1452 1653 L1422 1713 L1413 1749 L1407 1758 L1404 1803 L1401 1806 L1401 1845 L1410 1887 L1416 1893 L1416 1902 L1428 1914 L1452 1923 L1485 1929 L1560 1914 L1578 1905 L1674 1833 L1797 1716 L1902 1680 L1908 1662 L1914 1656 L1941 1599 L1974 1545 L1983 1524 L2034 1443 L2034 1437 L2061 1398 L2064 1371 L2070 1356 L2070 1350 L2064 1344 L2070 1350 L2097 1338 L2118 1308 L2139 1287 L2148 1284 L2139 1287 L2118 1308 L2097 1338 L2070 1350 L2064 1344 L2070 1350 L2070 1356 L2064 1371 L2061 1398 L2034 1437 L2034 1443 L1983 1524 L1902 1677 L1917 1695 L1911 1866 L1920 1905 L1941 1932 L1977 1941 L1995 1941 L2076 1923 L2118 1899 L2139 1881 L2235 1854 L2238 1851 L2235 1827 L2262 1743 L2265 1713 L2268 1710 L2265 1713 L2262 1743 L2235 1827 L2235 1839 L2238 1851 L2253 1863 L2253 1872 L2265 1899 L2289 1923 L2301 1929 L2346 1938 L2370 1938 L2373 1941 L2406 1941 L2409 1938 L2484 1932 L2499 1926 L2514 1926 L2523 1920 L2538 1920 L2610 1896 L2658 1875 L2697 1851 L2730 1818 L2751 1746 L2748 1725 L2736 1689 L2694 1662 L2634 1641 L2478 1605 L2445 1593 L2421 1590 L2373 1569 L2364 1560 L2355 1536 L2352 1524 L2355 1497 L2373 1437 L2439 1371 L2514 1320 L2592 1281 L2643 1260 L2652 1260 L2661 1254 L2712 1239 L2727 1239 L2739 1233 L2832 1224 L2835 1221 L2865 1221 L2868 1218 L2877 1221 L2886 1239 L2889 1242 L2895 1239 L2886 1245 L2877 1272 L2853 1320 L2838 1341 L2805 1347"/><path pathLength="1" style="--d:0.29s;--t:2.14s" d="M3495 1248 L3447 1254 L3396 1275 L3354 1299 L3285 1347 L3228 1395 L3165 1458 L3093 1551 L3063 1599 L3033 1659 L3021 1689 L3006 1749 L3000 1821 L2997 1824 L3000 1827 L3003 1863 L3015 1899 L3039 1923 L3084 1935 L3105 1935 L3108 1932 L3177 1923 L3237 1896 L3297 1857 L3342 1821 L3417 1746 L3480 1674 L3549 1578 L3582 1524 L3612 1461 L3621 1401 L3627 1383 L3630 1341 L3618 1308 L3606 1296 L3579 1293 L3567 1287"/><path pathLength="1" style="--d:0.49s;--t:2.59s" d="M4125 1209 L4095 1233 L4056 1275 L3990 1374 L3969 1479 L3963 1503 L3957 1512 L3903 1578 L3900 1587 L3879 1611 L3810 1707 L3807 1716 L3795 1728 L3792 1737 L3762 1776 L3759 1785 L3744 1803 L3699 1875 L3675 1905 L3672 1914 L3624 1929 L3672 1914 L3675 1905 L3699 1875 L3762 1776 L3792 1737 L3795 1728 L3807 1716 L3840 1665 L3963 1500 L3966 1503 L3978 1500 L3993 1503 L4089 1470 L4194 1365 L4245 1323 L4275 1302 L4341 1284 L4353 1284 L4383 1275 L4401 1275 L4410 1284 L4383 1404 L4341 1473 L4260 1593 L4203 1695 L4185 1734 L4173 1773 L4170 1806 L4164 1827 L4164 1848 L4161 1851 L4173 1902 L4200 1929 L4212 1935 L4254 1944 L4341 1929 L4374 1917 L4437 1875 L4536 1788 L4551 1770 L4566 1743 L4572 1728 L4578 1692"/></g></mask></defs><path d="M1059 1662Q1096 1644 1162.5 1617.5Q1229 1591 1247 1591Q1260 1591 1260.0 1605.0Q1260 1619 1253.0 1634.0Q1246 1649 1238.5 1660.0Q1231 1671 1219 1687L1204 1707Q1156 1775 1066 1820Q1035 1836 976.5 1862.0Q918 1888 895 1900L842 1980Q673 2230 559.5 2355.0Q446 2480 349.5 2536.0Q253 2592 125 2592Q63 2592 31.5 2538.5Q0 2485 0.0 2418.5Q0 2352 41.5 2281.0Q83 2210 156.0 2145.5Q229 2081 309.0 2023.5Q389 1966 486 1912Q643 1827 791 1759Q1155 1223 1530 720Q1538 712 1538.0 708.0Q1538 704 1508.0 704.0Q1478 704 1374 724Q1147 770 923.0 890.5Q699 1011 539.0 1166.5Q379 1322 379 1419Q379 1468 421.0 1499.5Q463 1531 511.5 1531.0Q560 1531 611.5 1506.5Q663 1482 697.0 1457.5Q731 1433 736.0 1433.0Q741 1433 741 1447Q741 1520 702.5 1572.5Q664 1625 596.0 1651.0Q528 1677 465.5 1677.0Q403 1677 338.0 1651.0Q273 1625 227.5 1570.0Q182 1515 182 1445Q182 1415 195 1374Q294 1052 842 753Q1030 651 1262.5 588.5Q1495 526 1702 526Q1740 526 1768.0 550.0Q1796 574 1796.0 601.0Q1796 628 1792.0 639.0Q1788 650 1756.0 696.0Q1724 742 1691 785Q1600 903 1536.0 988.0Q1472 1073 1059 1662ZM635 1996Q143 2301 143 2404Q143 2426 177.5 2426.0Q212 2426 268.0 2391.0Q324 2356 373.5 2309.0Q423 2262 479 2196Q560 2100 635 1996ZM2139 1230Q2215 1230 2215 1282Q2215 1310 2202.0 1323.0Q2189 1336 2146.5 1409.5Q2104 1483 2052.5 1597.5Q2001 1712 1986 1793Q1983 1803 1983 1821Q1983 1876 2013.0 1876.0Q2043 1876 2084.0 1847.5Q2125 1819 2157.0 1786.5Q2189 1754 2219.5 1720.0Q2250 1686 2256.0 1681.0Q2262 1676 2274 1676Q2293 1676 2297.0 1705.0Q2301 1734 2301.0 1765.0Q2301 1796 2295 1808Q2266 1865 2167.5 1945.0Q2069 2025 1988.5 2025.0Q1908 2025 1870.0 1976.0Q1832 1927 1832.0 1867.5Q1832 1808 1852 1763Q1769 1871 1661.5 1946.0Q1554 2021 1486.0 2021.0Q1418 2021 1375 1980Q1320 1929 1320.0 1838.5Q1320 1748 1360.5 1656.5Q1401 1565 1467.0 1489.5Q1533 1414 1612 1352Q1778 1222 1918 1222Q1972 1222 2006.0 1240.0Q2040 1258 2049 1285Q2073 1249 2089.5 1239.5Q2106 1230 2139 1230ZM2006 1341Q1835 1341 1652 1531Q1587 1599 1532.5 1694.0Q1478 1789 1478.0 1824.0Q1478 1859 1498 1859Q1526 1859 1654.0 1748.5Q1782 1638 1824 1586Q1870 1528 2006 1341ZM2320 1790 2319 1806Q2319 1831 2338.0 1849.0Q2357 1867 2373 1867Q2493 1867 2585.5 1831.0Q2678 1795 2678 1759Q2678 1742 2644.5 1729.5Q2611 1717 2531.5 1698.5Q2452 1680 2416.0 1669.5Q2380 1659 2359.0 1650.0Q2338 1641 2316 1625Q2269 1592 2269.0 1526.5Q2269 1461 2317.5 1396.5Q2366 1332 2439.0 1286.0Q2512 1240 2596 1205Q2762 1136 2875 1136Q2986 1136 3012 1184Q3020 1201 3020 1222V1229Q3020 1282 2997.5 1312.0Q2975 1342 2926.5 1366.0Q2878 1390 2849.5 1390.0Q2821 1390 2813.5 1386.0Q2806 1382 2801.0 1375.5Q2796 1369 2788.5 1366.0Q2781 1363 2781.0 1351.0Q2781 1339 2791.0 1326.5Q2801 1314 2805 1300Q2739 1303 2667.0 1330.5Q2595 1358 2543.5 1392.0Q2492 1426 2458.0 1457.0Q2424 1488 2424.0 1502.5Q2424 1517 2470 1526Q2677 1567 2742.0 1597.0Q2807 1627 2832.0 1665.0Q2857 1703 2857 1734Q2857 1798 2806.0 1855.0Q2755 1912 2680 1948Q2519 2027 2399.5 2027.0Q2280 2027 2234.5 1990.5Q2189 1954 2189.0 1904.0Q2189 1854 2214.5 1811.5Q2240 1769 2280.0 1769.0Q2320 1769 2320 1790ZM3219 1312Q3382 1181 3505 1181Q3560 1181 3588 1208Q3598 1217 3598 1224V1230Q3612 1228 3642.0 1228.0Q3672 1228 3703.5 1255.0Q3735 1282 3735.0 1337.5Q3735 1393 3696.0 1481.5Q3657 1570 3589.0 1661.5Q3521 1753 3439.5 1833.5Q3358 1914 3263.5 1965.5Q3169 2017 3092.0 2017.0Q3015 2017 2968.5 1968.5Q2922 1920 2922.0 1833.5Q2922 1747 2964.5 1642.0Q3007 1537 3074.0 1456.5Q3141 1376 3219 1312ZM3541 1361H3534Q3499 1361 3499 1310Q3426 1334 3346.0 1394.0Q3266 1454 3203 1536Q3075 1700 3073 1813Q3073 1869 3114.0 1869.0Q3155 1869 3236.0 1815.0Q3317 1761 3396.5 1661.0Q3476 1561 3515.5 1487.5Q3555 1414 3555.0 1387.5Q3555 1361 3541 1361ZM4235 1836Q4235 1880 4295 1880Q4327 1880 4375.5 1848.0Q4424 1816 4463 1778Q4567 1675 4581 1675Q4607 1675 4607.0 1750.0Q4607 1825 4560 1853Q4417 1982 4339 2010Q4295 2025 4242.0 2024.0Q4189 2023 4137.0 1978.0Q4085 1933 4085.0 1868.5Q4085 1804 4119.0 1722.0Q4153 1640 4188.5 1581.5Q4224 1523 4276.0 1445.5Q4328 1368 4331 1349L4329 1347Q4296 1350 4165.5 1477.0Q4035 1604 3950.0 1698.0Q3865 1792 3747 1949Q3714 1992 3693.0 1992.0Q3672 1992 3636.5 1978.5Q3601 1965 3593.0 1959.0Q3585 1953 3585.0 1941.0Q3585 1929 3592.0 1911.5Q3599 1894 3605.5 1882.5Q3612 1871 3627.0 1847.0Q3642 1823 3686.5 1745.5Q3731 1668 3823.0 1514.0Q3915 1360 3933 1328Q3971 1262 3995 1232Q4040 1175 4147 1175Q4171 1175 4171 1205Q4171 1252 4084 1382L4042 1445Q4215 1253 4334 1202Q4392 1177 4438.5 1177.0Q4485 1177 4512.5 1202.0Q4540 1227 4540.0 1257.5Q4540 1288 4519.0 1330.5Q4498 1373 4476.5 1406.5Q4455 1440 4420.0 1491.0Q4385 1542 4382.0 1546.5Q4379 1551 4366.5 1570.5Q4354 1590 4348.0 1599.0Q4342 1608 4328.0 1630.5Q4314 1653 4305.5 1668.0Q4297 1683 4284.5 1705.0Q4272 1727 4264.5 1743.0Q4257 1759 4249 1778Q4235 1813 4235 1836Z" fill="currentColor" mask="url(#sig-ink)"/></svg></p>
      <script>
      // Sign "Jason" once, the first time someone scrolls to it. After that it's just there.
      (function () {
        var el = document.querySelector(".c-sig svg"); if (!el) return;
        var seen = false; try { seen = localStorage.getItem("cairnSignedPen") === "1"; } catch (e) {}
        var still = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
        if (seen || still || !("IntersectionObserver" in window)) return;
        el.classList.add("sig-wait");
        var io = new IntersectionObserver(function (es) {
          if (!es[0].isIntersecting) return;
          io.disconnect();
          setTimeout(function () { el.classList.add("sig-go"); }, 350);
          try { localStorage.setItem("cairnSignedPen", "1"); } catch (e) {}
        }, { threshold: 0, rootMargin: "0px 0px -15% 0px" });
        io.observe(el.parentNode);
      })();
      </script>
      <p class="c-about-join"><a class="btn" href="../join/">Join the next group</a></p>
    </div>
  </div>
</section>

''')

# ---------------------------------------------------------------- JOIN
PAGES["join/index.html"] = ("join/", "Join | Cairn",
"The first Cairn group is forming now. Leave your details and Jason will reach out.", "", page_hero(
"The first gathering", "Get on <em>the list.</em>",
"The first Cairn group is forming now. Filling out the form isn't a commitment. It just starts a conversation.") + f'''
<section class="sec c-steel" id="founding">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">The first group</p><h2>The founding <em>group</em></h2></div></div>
    <div class="main reveal c-price">
      <p>The men in the first Cairn group are its founding members. What they bring to the room helps shape what Cairn becomes.</p>
      <ul class="fit-list one">
        <li>10 weekly gatherings, about 90 minutes each, with an aid station at the halfway point to refuel and look back</li>
        <li>Up to 20 men</li>
        <li>The Cairn workbook and weekly pages included</li>
      </ul>
      <p class="c-price-num"><b>$395</b> <span>for all 10 weeks</span></p>
      <p class="c-price-note">{COMMIT}</p>
      <p class="c-price-note">A couple of seats are pay what you can. If money's the only thing in the way, just tell me.</p>
    </div>
  </div>
</section>
<section class="sec c-slate" id="how">
  <div class="wrap">
    <p class="eyebrow">How it works</p>
    <h2>From hello <em>to your first gathering.</em></h2>
    <div class="steps three reveal">
      <div class="step"><h3>Say hello</h3><p>Fill out the form below. It just tells me you're interested. Nothing's reserved and nothing's owed.</p></div>
      <div class="step"><h3>We talk</h3><p>I'll reach out personally. We'll have a short call so you can ask anything, and I'll share the dates, the time and where we meet.</p></div>
      <div class="step"><h3>Your seat</h3><p>If it feels right, your seat is held once you say yes and pay, any time before the first gathering. Pay what you can is a private conversation, just between us.</p></div>
    </div>
  </div>
</section>
<section class="sec c-sand" id="join">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">What happens next</p><h2>A simple <em>hello.</em></h2><p class="c-side-note">Most of us have plenty of people around and not many we really talk to. If you're ready to go a little deeper, say hello and I'll be in touch personally.</p></div></div>
    <form class="main c-form" id="contactForm">
      <input type="hidden" name="access_key" value="{FORM_KEY}">
      <input type="hidden" name="subject" value="New Cairn interest from the website">
      <input type="hidden" name="from_name" value="Cairn website">
      <input type="checkbox" name="botcheck" style="display:none">
      <div class="field"><label for="name">Name</label><input id="name" name="name" required autocomplete="name"></div>
      <div class="field"><label for="email">Email</label><input id="email" name="email" type="email" required autocomplete="email"></div>
      <div class="field"><label for="phone">Phone <span>(optional)</span></label><input id="phone" name="phone" type="tel" autocomplete="tel"></div>
      <div class="field"><label for="msg">What's drawing you here? <span>(optional)</span></label><textarea id="msg" name="message" rows="4"></textarea></div>
      <button class="btn btn-stone" type="submit">Say hello</button>
      <p class="form-status" id="formStatus" role="status"></p>
    </form>
    <template id="thanksTpl"><div class="main c-thanks" role="status" tabindex="-1">
      <img class="c-thanks-mark" src="../img/cairn-men-mark-stone.svg" alt="" width="64" height="64">
      <p class="eyebrow">Got it</p>
      <h3>Thank you<span data-first></span>.</h3>
      <p>Reaching out takes something, and I don't take it lightly. I'll get back to you personally soon with dates and next steps.</p>
      <p>In the meantime, there's nothing you need to do. If you're curious, take a look at <a href="../path/">The Path</a>.</p>
      <p class="c-thanks-sign">With love,<br>Jason</p>
    </div></template>
  </div>
</section>
''')

for path, (active, title, desc, body, content) in PAGES.items():
    r = "../" * path.count("/")
    write(path, head(r, title, desc, body) + header(r, active) + content + footer(r))

# ---------------------------------------------------------------- HIDDEN WEEKLY PAGES
def weeknav_btn(n, way):
    if n < 1 or n > N: return '<span></span>'
    t = CONVERSATIONS[n - 1][0]
    lab = "Previous" if way == "prev" else "Next"
    arrow = '<span class="wn-arrow" aria-hidden="true">' + ("&larr;" if way == "prev" else "&rarr;") + '</span>'
    return (f'<a class="wn wn-{way}" href="../{wid(t)}/">' + (arrow if way == "prev" else "")
            + f'<span class="wn-txt"><small><span class="wn-lab">{lab} &middot; </span>Week {n:02d}</small><b>{t}</b></span>' + (arrow if way == "next" else "") + '</a>')

def week(i, title, opener, themes, further, qs):
    r = "../../"
    prev_ = weeknav_btn(i - 1, "prev")
    next_ = weeknav_btn(i + 1, "next")
    back = f'<div class="c-memberbar" hidden><div class="wrap"><a href="{r}community/#s={wid(title)}">&larr; Back to Week {i:02d} in the group</a></div></div>\n'
    return head(r, f"{title} | Cairn", opener) + header(r, None) + back + page_hero(f"Week {i:02d} of {N:02d}", title, opener) + week_body(i, (title, opener, themes, further, qs), r) + f'<nav class="c-weeknav"><div class="wrap">{prev_}{next_}</div></nav>\n' + footer(r)

for i, c in enumerate(CONVERSATIONS, 1):
    write(f"w/{wid(c[0])}/index.html", week(i, *c))

# ---------------------------------------------------------------- EDITIONS
# Every version of the program content gets a permanent snapshot under e/{edition}/.
# A finished group stays pinned to the edition it walked, so later changes never touch it.
# Snapshots are written once and never overwritten.
import json as _json, shutil as _shutil
_spaces = [{"id": "general", "name": "Base Camp", "short": "Base Camp", "blurb": "Whatever's on your mind. Wins, rough days, a question, a photo from the trail. No topic needed."}]
for _i, _c in enumerate(CONVERSATIONS, 1):
    _spaces.append({"id": wid(_c[0]), "name": _c[0], "short": _c[0], "week": _i, "blurb": _c[1]})
_content = _json.dumps(_spaces) + "".join(week_body(i, c, "../../") for i, c in enumerate(CONVERSATIONS, 1))
EDITION = hashlib.md5(_content.encode() + open(WORKBOOK, "rb").read()).hexdigest()[:8]
_ed = f"e/{EDITION}"
if not os.path.exists(f"{_ed}/spaces.json"):
    def _frozen_week(i, title, opener, themes, further, qs):
        r = "../../../../"
        prev_ = weeknav_btn(i - 1, "prev")
        next_ = weeknav_btn(i + 1, "next")
        back = f'<div class="c-memberbar" hidden><div class="wrap"><a href="{r}community/#s={wid(title)}">&larr; Back to Week {i:02d} in the group</a></div></div>\n'
        return (head(r, f"{title} | Cairn", opener).replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1) + header(r, None) + back
                + page_hero(f"Week {i:02d} of {N:02d}", title, opener) + week_body(i, (title, opener, themes, further, qs), r).replace(r + WORKBOOK, "../../workbook.pdf")
                + f'<nav class="c-weeknav"><div class="wrap">{prev_}{next_}</div></nav>\n' + footer(r))
    for i, c in enumerate(CONVERSATIONS, 1):
        write(f"{_ed}/w/{wid(c[0])}/index.html", _frozen_week(i, *c))
    _shutil.copyfile(WORKBOOK, f"{_ed}/workbook.pdf")
    write(f"{_ed}/spaces.json", _json.dumps(_spaces))
    print("edition: saved new snapshot", EDITION)
else:
    print("edition:", EDITION)

# ---------------------------------------------------------------- GROUP PAGE (hidden)
blocks = []
for i, c in enumerate(CONVERSATIONS, 1):
    rd = READINGS.get(c[0], {"try": [], "items": []})
    blocks.append(f'''<article class="c-wk" data-week="{i}">
  <div class="wrap">
    <p class="eyebrow">Week {i:02d}</p>
    <h2>{c[0]}</h2>
    <p class="c-wk-open">{c[1]}</p>
    <div class="c-wk-grid">
      <div><p class="mini-h">Things to try on</p><ul class="fit-list one">{"".join(f"<li>{t}</li>" for t in rd["try"])}</ul></div>
      <div><p class="mini-h">Read, watch or listen</p><ul class="c-reads">{"".join(item(*x) for x in rd["items"])}</ul></div>
    </div>
    {booklink(BOOKS.get(c[0], []), "../")}
    {SHARE(wid(c[0]), "../")}
    <p><a class="btn btn-line" href="../w/{wid(c[0])}/">The full week, with questions</a></p>
  </div>
</article>''')
blocks.insert(5, '<aside class="c-overlook-band"><div class="wrap"><p class="eyebrow">Halfway</p><h2>The aid <em>station.</em></h2><p>' + OVERLOOK + '</p><p class="c-overlook-q">What&rsquo;s helped you feel at home in this group? What would make the second half even better?</p></div></aside>')
chat = f'<a class="btn btn-stone" href="{GROUP_CHAT}" target="_blank" rel="noopener">Join the group chat</a>' if GROUP_CHAT else ''
group = head("../", "Your group | Cairn", "Weekly topics for Cairn members.") + header("../", None) + page_hero(
"For Cairn members", "Your <em>group.</em>",
"A new conversation shows up here each week. These are starting points, not answers. Come at each one from wherever you are, explore what calls to you, and leave the rest.") + f'''
<section class="sec c-steel" id="how-we-share">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">Tips for sharing</p><h2>Try these <em>on.</em></h2><p class="side-note">These aren't rules. They're suggestions, and some of them are muscles to build. For a lot of us this is a new way of doing things, so it's a place to practice laying stones. Use what works for you.</p></div></div>
    <div class="main reveal">
      <ul class="fit-list one">
        <li><b>What's shared here stays here.</b> No names, no stories, nothing that points back to a man outside this group.</li>
        <li><b>We're not here to fix each other.</b> We make space and let each man be exactly where he's at.</li>
        <li><b>We're not here to compete.</b> Nobody here is ahead or behind.</li>
        <li><b>Build on each other.</b> Share your own reflection without putting anyone else's down. Let every man have his take.</li>
        <li><b>Come from curiosity.</b> If you respond to someone, ask before you assume. We're not here to correct anyone or tell them they're wrong.</li>
        <li><b>Hold space.</b> You don't have to fix anything or fill the silence. Sometimes "I hear you, man" is plenty.</li>
        <li><b>Ask a question, if one comes.</b> Ending with "What do you guys think?" invites the others in. If nothing comes, that's fine.</li>
        <li><b>Set yourself up.</b> If you're about to share something hard, take a minute to plan it. Pick a good time, and know how you'll take care of yourself after. There's a page for this in the workbook.</li>
        <li><b>Let it be a little uncomfortable.</b> Wanting to fit in is wired into all of us. Sharing anyway is how new muscles get built. Go at your own pace.</li>
        <li><b>Respect each man's road.</b> Everyone's somewhere different. Support him where he is, and trust he'll lay his next stone when he's ready.</li>
        <li><b>Pass anytime.</b> Listening counts as showing up. Nobody has to share to belong here.</li>
        <li><b>Ask before advice.</b> If you want to offer a suggestion, ask first. Most of the time a man just wants to be heard.</li>
      </ul>
    </div>
  </div>
</section>
<section class="c-group" data-start="{START}">
  <div class="wrap c-group-bar"><p class="c-group-status" id="groupStatus"></p>{chat}<a class="btn" href="../{WORKBOOK}" download>Download the workbook</a></div>
  <div class="c-stack">{"".join(blocks)}</div>
</section>
<script>
(function(){{
  var g=document.querySelector('.c-group'), start=g.dataset.start, all=/all/.test(location.search+location.hash);
  var weeks=[].slice.call(document.querySelectorAll('.c-wk')), n=0, st=document.getElementById('groupStatus');
  if(all){{ n=weeks.length; st.textContent='Preview. Showing all '+n+' weeks.'; }}
  else if(start){{ var d=Math.floor((Date.now()-new Date(start+'T00:00:00'))/864e5); n=d<0?0:Math.min(weeks.length,Math.floor(d/7)+1);
    st.textContent = n ? 'Week '+n+' of '+weeks.length : 'The first week opens soon.'; }}
  else {{ st.textContent='The first week opens soon.'; }}
  weeks.forEach(function(w){{ if(+w.dataset.week>n) w.remove(); }});
  if(n<6) document.querySelectorAll('.c-overlook-band').forEach(function(b){{ b.remove(); }});
  var last=document.querySelector('.c-wk[data-week="'+n+'"]');
  if(last && n>1){{ last.classList.add('is-new'); last.id='this-week'; var a=document.createElement('a'); a.href='#this-week'; a.className='c-jump'; a.textContent='Jump to this week \u2193'; st.appendChild(document.createTextNode(' ')); st.appendChild(a); }}
  else if(last) last.classList.add('is-new');
}})();
</script>
''' + footer("../")
write("group/index.html", group)

print("pages:", ", ".join(PAGES), "| books:", nbooks, "| weeks:", N)


# ---------------------------------------------------------------- COMMUNITY (members only, Firebase)
_JS = ver("js/community.js", "js/firebase-config.js")
_cm = head("../", "Community | Cairn", "The private space for Cairn members.", " cm-body cm-gate") + header("../", None) + f'''
<section class="cm-wrap">
  <script>try{{if(sessionStorage.getItem("cairnOpened")==="1")document.documentElement.classList.add("cm-quick")}}catch(e){{}}</script>
  <div id="cm-app" class="cm-app" data-spaces='{_json.dumps(_spaces).replace("'", "&#39;")}' data-start="{START}" data-home="../" data-edition="{EDITION}">
    <div class="cm-loading" role="status"><div class="cm-load-stones" aria-hidden="true"><span></span><span></span><span></span></div><p>Opening the door</p></div>
  </div>
  <noscript><p class="cm-loading">The community needs JavaScript turned on.</p></noscript>
</section>
<script type="module" src="../js/community.js?v={_JS}"></script>
''' + footer("../")
write("community/index.html", _cm)
print("community: ok")

# ---------------------------------------------------------------- GET THE APP (home screen install helper)
_SHARE = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V3M8 7l4-4 4 4"/><path d="M7 10H5v11h14V10h-2"/></svg>'
_ADD = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="3"/><path d="M12 8v8M8 12h8"/></svg>'
_DOTS = '<svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><circle cx="12" cy="5" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="12" cy="19" r="1.8"/></svg>'
def _steps(*items):
    return '<ol class="ap-steps">' + "".join(f'<li><span class="ap-ic">{ic}</span><span>{t}</span></li>' for ic, t in items) + '</ol>'
_app = head("../", "Get the app | Cairn", "Put Cairn on your home screen.", " cm-body") + header("../", None) + f'''
<section class="cm-wrap ap-wrap">
  <div class="ap">
    <img class="ap-icon" src="../img/icon-192.png" alt="" width="96" height="96">
    <p class="eyebrow">Cairn on your phone</p>
    <h1>One tap <em>away.</em></h1>

    <div class="ap-pane" data-for="android" hidden>
      <p class="ap-lead">Add Cairn to your home screen. It opens full screen, just like any other app.</p>
      <button class="cm-btn ap-install" type="button">Install Cairn</button>
      <p class="ap-small">Nothing popped up? Tap the {_DOTS} menu in Chrome, then <b>Install app</b> or <b>Add to Home screen</b>.</p>
    </div>

    <div class="ap-pane" data-for="ios-safari" hidden>
      <p class="ap-lead">Three taps and Cairn lives on your home screen, full screen like any other app.</p>
      {_steps((_SHARE, "Tap the <b>Share</b> button at the bottom of Safari."), (_ADD, "Scroll down and tap <b>Add to Home Screen</b>."), ("✓", "Tap <b>Add</b>. That's it!"))}
    </div>

    <div class="ap-pane" data-for="ios-chrome" hidden>
      <p class="ap-lead">Three taps and Cairn lives on your home screen, full screen like any other app.</p>
      {_steps((_SHARE, "Tap the <b>Share</b> button at the top right, next to the address bar."), (_ADD, "Scroll down and tap <b>Add to Home Screen</b>."), ("✓", "Tap <b>Add</b>. That's it!"))}
    </div>

    <div class="ap-pane" data-for="ios" hidden>
      <p class="ap-small ap-note">Don't see <b>Add to Home Screen</b>? You might be inside another app, like Gmail. Open this page in Safari or Chrome first.
        <button class="ap-copy" type="button">Copy the link</button></p>
    </div>

    <div class="ap-pane" data-for="desktop" hidden>
      <p class="ap-lead">Open this page on your phone to put Cairn on your home screen:</p>
      <p class="ap-link"></p>
    </div>

    <div class="ap-pane" data-for="installed" hidden>
      <p class="ap-lead">You've got it. Welcome in.</p>
    </div>

    <p class="ap-small ap-skip"><a href="../community/">Or go straight to the community →</a></p>
  </div>
</section>
<script>
(function(){{
  var ua=navigator.userAgent, ios=/iPhone|iPad|iPod/.test(ua)||(navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1);
  var app=matchMedia("(display-mode: standalone)").matches||navigator.standalone===true;
  if(app){{ location.replace("../community/"); return; }}
  function show(k){{ var el=document.querySelector('[data-for="'+k+'"]'); if(el) el.hidden=false; }}
  if(ios){{ show(/CriOS/.test(ua)?"ios-chrome":"ios-safari"); show("ios"); }}
  else if(/Android/.test(ua)) show("android");
  else show("desktop");
  var link=location.href.split("#")[0]; var l=document.querySelector(".ap-link"); if(l) l.textContent=link;
  var copy=document.querySelector(".ap-copy");
  if(copy) copy.addEventListener("click",function(){{ (navigator.clipboard?navigator.clipboard.writeText(link):Promise.reject()).then(function(){{copy.textContent="Copied ✓";}},function(){{copy.textContent=link;}}); }});
  var prompt=null, btn=document.querySelector(".ap-install");
  addEventListener("beforeinstallprompt",function(e){{ e.preventDefault(); prompt=e; }});
  addEventListener("appinstalled",function(){{ document.querySelectorAll(".ap-pane").forEach(function(p){{p.hidden=true;}}); show("installed"); }});
  if(btn) btn.addEventListener("click",function(){{ if(prompt){{ prompt.prompt(); prompt=null; }} else {{ btn.textContent="Use the menu below"; }} }});
  if("serviceWorker" in navigator) navigator.serviceWorker.register("../sw.js").catch(function(){{}});
}})();
</script>
''' + footer("../")
write("app/index.html", _app)
print("app page: ok")

# ---------------------------------------------------------------- SURVEY (anonymous, end of the ten weeks)
# Lives inside the community as a hidden tab. Jason opens it from Host after the last week.
def _stones(name, label):
    btns = "".join(f'<button type="button" class="sv-stone" data-v="{v}" aria-label="{v} of 5"><span></span></button>' for v in range(1, 6))
    return f'<div class="sv-q sv-rate" data-name="{name}"><p class="sv-label">{label}</p><div class="sv-stones" role="group" aria-label="{label}">{btns}</div><div class="sv-ends"><span>Rough going</span><span>Strong</span></div></div>'
def _parts():
    rows = [("gatherings", "The gatherings"), ("workbook", "The workbook"), ("pages", "The weekly pages online"), ("basecamp", "Base Camp and the app")]
    out = ""
    for k, t in rows:
        dots = "".join(f'<button type="button" class="sv-pip" data-v="{v}" aria-label="{t} {v} of 5"></button>' for v in range(1, 6))
        out += f'<div class="sv-part sv-rate" data-name="{k}"><span class="sv-pname">{t}</span><span class="sv-pips">{dots}</span><button type="button" class="sv-skip" data-v="0">Didn&rsquo;t use</button></div>'
    return out
def _pick(name, label, opts, multi=False):
    t = "checkbox" if multi else "radio"
    o = "".join(f'<label class="sv-chip"><input type="{t}" name="{name}" value="{v}"><span>{l}</span></label>' for v, l in opts)
    return f'<div class="sv-q"><p class="sv-label">{label}</p><div class="sv-chips">{o}</div></div>'
def _text(name, label, hint=""):
    return f'<div class="sv-q"><label class="sv-label" for="sv-{name}">{label}</label>{f"<p class=sv-hint>{hint}</p>" if hint else ""}<textarea id="sv-{name}" name="{name}" rows="4" maxlength="3000"></textarea></div>'
_wk = [(str(i), f"{i:02d} &middot; {c[0]}") for i, c in enumerate(CONVERSATIONS, 1)]
_svform = f'''<template id="sv-tpl">
<div class="sv-in">
    <div class="sv-promise">
      <p><b>This is anonymous.</b> Your name isn&rsquo;t attached to anything you write here. I&rsquo;ll see who&rsquo;s laid a stone, never who said what, so say it straight. Every question is optional and it takes about five minutes.</p>
    </div>
    <form class="sv-form" novalidate>
      <fieldset class="sv-leg"><legend><span>01</span>The trail overall</legend>
        {_stones("overall", "How was the trail for you, overall?")}
        {_text("got", "What did you get out of it?", "Something you see differently, something you&rsquo;re carrying forward, a moment that stuck.")}
      </fieldset>
      <fieldset class="sv-leg"><legend><span>02</span>The gear</legend>
        <p class="sv-label">How much did each of these help? Five stones is a lot.</p>
        <div class="sv-partlist">{_parts()}</div>
      </fieldset>
      <fieldset class="sv-leg"><legend><span>03</span>The route</legend>
        {_pick("stayed", "Which conversations stayed with you?", _wk, True)}
        {_pick("missed", "Any that didn&rsquo;t land?", _wk, True)}
        {_pick("length", "Ten weeks felt...", [("long", "Too long"), ("right", "About right"), ("short", "Could&rsquo;ve gone longer")])}
        {_pick("meeting", "Each gathering felt...", [("short", "Too short"), ("right", "About right"), ("long", "Too long")])}
        {_pick("size", "The size of the group felt...", [("small", "Too small"), ("right", "About right"), ("big", "Too big")])}
      </fieldset>
      <fieldset class="sv-leg"><legend><span>04</span>Trail work</legend>
        {_text("worked", "What worked for you?")}
        {_text("change", "What would you change, cut or add?")}
        {_text("host", "How could I host better?", "Be honest. I can take it!!")}
      </fieldset>
      <fieldset class="sv-leg"><legend><span>05</span>The next stretch</legend>
        {_pick("next", "What would you want next?", [("round", "Another round"), ("monthly", "A monthly drop-in"), ("basecamp", "Base Camp is enough for me"), ("none", "Not right now")], True)}
        {_pick("friend", "Would you send a friend our way?", [("yes", "Yes"), ("maybe", "Maybe"), ("no", "Not yet")])}
        {_text("note", "A note for the men who come next", "What would you tell a guy about to start Week 1?")}
        <label class="sv-ok"><input type="checkbox" name="share" value="1"><span>It&rsquo;s fine to share my note, without my name, with future groups.</span></label>
      </fieldset>
      <div class="sv-send">
        <button class="btn sv-btn" type="submit">Lay my stone</button>
        <p class="sv-err" role="status"></p>
      </div>
    </form>
</div>
</template>'''
_c = open("community/index.html").read().replace("</section>\n<script type=\"module\"", _svform + "\n</section>\n<script type=\"module\"", 1)
assert "sv-tpl" in _c
write("community/index.html", _c)
print("survey (in community): ok")
