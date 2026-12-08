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
<script>try{{var H=document.documentElement;H.classList.add("pl");var go=function(){{H.classList.remove("pl")}};addEventListener("load",go);addEventListener("pageshow",function(e){{if(e.persisted)go()}});setTimeout(go,2500)}}catch(e){{}}</script>
<style>html.pl body{{opacity:0}}body{{transition:opacity .35s ease}}</style>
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

def page_hero(eyebrow, h1, lede, orbs=True, top=""):
    glow = '<div class="orbs c-orbs" aria-hidden="true"><span></span><span></span><span></span></div>' if orbs else ''
    lp = f'<p class="lede">{lede}</p>' if lede else ''
    return f'''<section class="hero small c-hero{"" if orbs else " c-hero-plain"}">
  {glow}
  {top}
  <div class="inner">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{h1}</h1>
    {lp}
  </div>
</section>
'''

def write(path, html):
    d = os.path.dirname(path)
    if d: os.makedirs(d, exist_ok=True)
    open(path, "w").write(html)


def ordered(items):
    """Lighter first: articles, then listens, then videos, and a full-length film last."""
    film = lambda x: x[2] == "Watch" and bool(re.search(r"\b(19|20)\d\d$", x[1] or ""))
    rank = {"Read": 0, "Book": 0, "Listen": 1, "Watch": 2}
    return sorted(items, key=lambda x: (film(x), rank.get(x[2], 1)))

def item(t, who, kind, url, note):
    if url:
        u = url.lower()
        if "youtube.com" in u or "youtu.be" in u: act = "Watch on YouTube"
        elif "primevideo.com" in u or "amazon.com" in u: act = "Rent it on Prime Video"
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
    items = "".join(item(*x) for x in ordered(rd["items"]))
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
<section class="sec c-slate">
  <div class="wrap">
    <p class="eyebrow">For you to consider</p>
    <h2>A few <em>questions</em></h2>
    <div class="steps {"three" if len(qs) == 2 else "two"} reveal">{"".join(f'<div class="step"><p class="c-q">{q}</p></div>' for q in [opener] + list(qs))}</div>
    <p class="c-note c-note-wb">Write about these on pages {6+2*i+(2 if i>5 else 0)} and {7+2*i+(2 if i>5 else 0)} of your workbook, where you'll also find one thing to try this week. <a href="{r}{WORKBOOK}" download>Download the workbook</a></p>
  </div>
</section>
{wheel}
{deeper}
{walk}
{SHARE(wid(c[0]), r)}
{poem}
'''

SHARE = lambda sl, r: f'''<section class="sec c-share-end" hidden><div class="wrap">
  <p>Something from this week stick with you? Bring it to this week's thread in the group.</p>
  <a class="btn" href="{r}community/#s={sl}">Go to this week's thread</a>
</div></section>
<script>try{{if(localStorage.getItem("cairnMember")==="1")document.querySelector(".c-share-end").hidden=false}}catch(e){{}}</script>'''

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
      <p>Cairn is a small group of men who meet once a week for ten weeks to talk honestly about what it takes to live well. We talk about how we run on autopilot, what we feel and what scares us, our bodies, the people we love, and what we want to do with the time we've got. Nobody here is going to judge you, push you or try to fix you.</p>
      <p>You can share or just listen, and both are welcome every time. If you've never been in a men's group before, you're especially welcome here.</p>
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
      <p>That's what Cairn is, a place to come across other men on the same road. Every group takes its own shape from whoever shows up. There's nothing to build and nothing to prove.</p>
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
OVERLOOK = "Halfway through, we hit the aid station for a quick check-in on how things are going."
COMMIT = "We ask every man to make room for all ten gatherings and to be there on time. In ultras they say time on feet is what builds you. Same here. That's how trust gets built. Life happens, though. If you have to miss a week, just let me know. We'll be glad to see you when you're back."
RHYTHM = "We open with a hello and a short meditation, talk about the week's topic or whatever's going on, and close with a short reading."
OVERLOOK_LI = '<li class="c-overlook"><span class="n"><img src="../img/cairn-men-mark.svg" alt=""></span><div><b>The aid station</b><span>' + OVERLOOK + '</span></div></li>'
topics = "".join(f'<li><span class="n">{i:02d}</span><div><b>{c[0]}</b><span>{c[1]}</span></div></li>' + (OVERLOOK_LI if i == 5 else "") for i, c in enumerate(CONVERSATIONS, 1))
PAGES["path/index.html"] = ("path/", "The Path | Cairn",
"Ten conversations Cairn groups walk through together, and the workbook that goes with them.", "", page_hero(
"The Path", "Ten <em>conversations.</em>",
"A path we walk together, one conversation at a time. We start by looking inward, take it into the body and out into the world, and finish with what we want to do with the time we've got.") + f'''
<section class="sec c-sand">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">What we talk about</p><h2>One step <em>at a time</em></h2><p class="side-note">Each group finds its own pace. These are a starting place, not a syllabus.</p></div></div>
    <div class="main"><ol class="c-path">{topics}</ol></div>
  </div>
</section>

<section class="sec c-slate" id="every-week">
  <div class="wrap">
    <p class="eyebrow">Every week</p>
    <h2>How a gathering <em>goes.</em></h2>
    <p class="c-rhythm">{RHYTHM}</p>
    <div class="steps three reveal">
      <div class="step"><h3>Speak from your own experience</h3><p>Just where you're at. Nobody fixes and nobody gives advice unless it's asked for. Your own experience is the one thing only you can bring.</p></div>
      <div class="step"><h3>Try things on</h3><p>Every practice is something to try, like clothes in a fitting room. Keep what fits and leave what doesn't.</p></div>
      <div class="step"><h3>Go slow</h3><p>You can't do this work slow enough. It has to settle in before it becomes yours.</p></div>
    </div>
  </div>
</section>

<section class="sec c-moss" id="workbook">
  <div class="wrap c-wb">
    <div class="reveal">
      <p class="eyebrow">The workbook</p>
      <h2>Something to <em>write in.</em></h2>
      <p>Every man in a group gets the Cairn workbook. It's a quiet place for your own notes, with a page to write in for every gathering and a page for the days after.</p>
      <p>Nothing's required. Use it as much or as little as you like.</p>
    </div>
    <div class="c-wb-pages reveal">
      <img src="../img/wb-cover.jpg" alt="The Cairn Workbook cover">
      <img src="../img/wb-emotion.jpg" alt="A sample workbook page from the Emotion week">
      <img src="../img/wb-emotion-reflect.jpg" alt="A sample reflections page">
    </div>
    <div class="c-wb-cta"><a class="btn" href="../join/">Get on the list</a></div>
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
  <div class="c-who-photo"><img src="../img/jason.jpg" alt="Jason O'Malley, smiling, with a grey beard" width="900" height="900" fetchpriority="high" decoding="sync"></div>
  <div class="c-who-title"><h1>Who <em>am I?</em></h1></div>
</section>
<section class="sec c-about-sec">
  <div class="wrap c-about-one">
    <div class="reveal c-about-text">
      <p>I'm Jason. I run ultramarathons, I sit with people at the end of their lives as an end-of-life doula, and I started Cairn because I needed something like it long before I ever built it.</p>
      <p>By trade I run <a href="https://adigitalmediastudio.com" target="_blank" rel="noopener">A Digital Media Studio</a>, and at heart I'm a documentary filmmaker drawn to stories of adventure and perseverance.</p>
      <p>I grew up an athlete. Then I lost someone close to me, and I didn't have the tools to carry it, so I numbed out. First it was a prescription I didn't know could hook me, then it was drinking, and eventually I hit bottom.</p>
      <p>The climb back was slow, and a lot of it was physical. Running and boxing, therapy, and every book I could get my hands on. Cairn is the room I wish I'd had along the way.</p>
      <p class="c-inside">See you inside.</p>
      <p class="c-with">With love,</p>
      <p class="c-sig"><svg class="sig-svg sig-real" viewBox="85 64 1180 1035" role="img" aria-label="Jason"><path class="sig-ink" fill="currentColor" fill-rule="evenodd" d="M170 1089C160 1088 150 1084 142 1078C140 1077 137 1074 134 1073C126 1069 108 1041 111 1036C112 1036 111 1032 110 1029C108 1026 107 1022 107 1021C107 1021 106 1016 104 1011C102 1005 102 1001 102 995C102 990 101 985 100 981C99 976 98 972 99 968C99 964 99 962 97 957C94 950 94 904 97 897C98 894 99 890 99 885C99 879 100 876 100 874C101 872 102 868 102 860C102 850 102 848 104 844C107 839 108 834 106 827C105 823 105 823 107 819C108 816 109 814 109 813C109 812 110 807 112 800C114 794 115 787 116 785C116 783 119 774 121 765C124 754 125 749 124 746C124 743 124 741 127 736C128 733 130 728 130 724C130 721 131 718 131 718C132 716 136 710 140 702C141 700 142 696 142 694C142 689 144 684 147 682C148 681 150 677 150 675C151 671 153 668 155 666C157 665 159 662 160 660C161 659 163 655 165 653C168 650 171 646 173 644C178 638 187 633 199 631C204 630 211 628 215 627C226 624 257 624 270 627C275 628 281 629 284 630C291 632 302 635 315 640C325 644 336 647 344 649C347 649 349 646 352 637C356 626 362 611 365 607C367 604 368 602 368 601C368 596 387 564 397 552C407 539 410 535 414 529C417 526 420 521 421 520C423 519 426 515 428 512C436 500 447 486 450 484C452 483 455 479 458 476C460 472 466 466 470 461C474 457 481 449 485 444C489 440 495 433 498 430C501 426 507 419 511 414C516 410 525 400 532 392C539 385 545 379 545 378C545 377 599 325 604 322C606 321 611 316 616 312C621 307 627 302 630 299C632 297 639 292 644 287C654 278 663 270 673 264C676 261 683 255 688 250C693 246 699 240 703 238C706 236 713 231 716 227C720 224 728 218 733 214C738 210 746 204 751 200C756 197 762 192 764 190C767 189 773 185 777 181C781 177 787 173 790 171C794 169 799 164 802 161C805 158 811 153 816 150C821 146 828 142 832 139C835 136 841 132 844 130C848 128 852 125 854 124C856 122 861 118 866 115C870 112 879 106 886 102C892 97 902 91 908 87C915 84 922 80 925 78C932 74 932 74 943 77C950 79 952 83 953 93C953 100 953 100 949 105C946 108 943 113 941 116C939 118 936 121 935 123C934 124 930 128 926 132C913 148 908 155 904 163C902 167 899 171 897 174C895 176 892 180 892 182C891 184 889 186 887 188C886 190 883 194 882 196C880 199 878 203 876 204C875 206 872 210 870 214C868 217 865 222 863 224C861 227 858 231 856 234C852 240 849 245 843 253C841 255 837 260 835 264C833 268 830 273 829 276C827 279 824 283 823 285C821 288 819 290 815 292C808 295 797 305 797 307C797 307 796 308 796 309C795 310 794 312 794 314C793 319 789 330 786 337C785 340 784 342 784 343C784 345 774 364 770 369C767 373 764 378 763 381C759 389 730 428 708 456C706 458 703 463 701 466C699 469 695 473 692 476C689 480 685 486 681 490C669 508 667 512 663 518C660 521 658 525 657 526C655 529 649 537 644 543C642 545 638 549 636 553C633 556 628 564 624 570C620 576 614 583 611 587C608 590 604 596 602 599C600 603 596 609 593 613C587 621 586 624 586 628C586 629 585 632 584 634C582 636 581 639 581 640C581 642 578 647 572 654C569 657 566 662 565 665C563 668 559 673 556 676C545 688 549 695 564 692C568 691 573 690 596 686C601 686 608 684 612 683C617 681 621 680 623 681C625 681 627 680 631 677C634 675 638 672 641 672C643 671 651 668 658 665C664 663 674 659 679 657C684 655 691 653 693 651C698 648 719 638 723 637C725 636 729 633 733 629C737 625 741 621 744 620C747 619 750 617 751 615C752 614 756 609 760 605C764 601 770 594 772 590C778 581 778 580 781 583C784 587 785 587 787 584C791 578 788 573 783 575C780 575 778 575 776 574C774 574 770 573 766 574C762 574 760 574 756 572C754 571 751 570 751 570C750 570 747 568 744 565C738 560 738 560 739 554C739 550 739 547 739 546C740 543 760 529 769 526C772 525 776 523 777 522C782 518 794 512 797 512C806 510 816 509 821 509C826 508 836 506 838 504C840 503 843 503 849 505C862 507 869 522 863 535C860 544 866 546 876 540C879 539 881 538 886 538C896 538 913 531 918 525C925 515 928 511 933 500C939 490 940 488 943 487C945 486 948 484 950 482C954 477 964 473 969 475C970 476 973 477 973 477C977 477 993 491 995 497C998 503 1003 504 1014 500C1015 499 1017 499 1018 498C1019 498 1026 496 1033 493C1062 481 1073 479 1087 483C1097 486 1099 486 1106 481C1109 479 1113 477 1114 476C1116 475 1121 473 1125 470C1129 468 1134 466 1136 466C1138 465 1141 463 1144 459C1148 456 1151 453 1153 452C1159 451 1169 455 1171 460C1171 462 1173 464 1174 467C1177 470 1177 471 1177 476C1176 487 1189 485 1200 472C1204 467 1226 450 1231 448C1232 447 1235 447 1236 448C1237 448 1241 447 1243 447C1249 444 1252 446 1255 454C1256 459 1256 459 1242 474C1234 482 1227 489 1226 490C1224 491 1220 494 1216 498C1208 506 1202 511 1200 511C1198 511 1186 510 1184 509C1184 509 1184 509 1183 509C1183 509 1182 508 1181 508C1181 507 1180 507 1179 507C1178 507 1174 505 1170 504C1163 501 1160 499 1157 498C1156 498 1156 498 1156 498C1155 498 1155 498 1154 498C1154 498 1153 497 1152 497C1152 496 1149 497 1147 499C1143 501 1142 502 1137 502C1134 501 1131 502 1128 503C1127 504 1124 505 1123 505C1122 505 1121 505 1121 506C1120 506 1119 506 1119 507C1118 507 1114 509 1111 511C1107 513 1103 515 1103 515C1102 515 1101 515 1101 516C1099 518 1094 517 1087 513C1083 511 1079 509 1078 509C1075 509 1056 515 1048 519C1043 521 1037 524 1034 524C1031 525 1024 527 1020 529C1012 532 1009 532 1003 532C992 532 986 534 977 541C973 544 968 547 967 547C964 548 964 548 956 550C954 550 952 551 950 551C945 555 938 555 931 552C925 549 925 549 916 551C908 554 886 562 877 566C861 573 846 572 836 563C831 558 831 558 825 558C814 559 804 567 802 577C794 605 781 628 768 636C766 638 761 643 756 647C751 652 746 656 746 656C745 656 742 658 739 660C732 664 705 678 698 681C695 681 690 684 686 686C682 688 676 691 672 692C668 693 661 695 656 697C650 700 646 701 642 701C639 701 636 702 635 703C625 709 593 715 560 717C546 717 546 717 543 714C541 712 540 711 539 711C537 711 517 732 514 737C513 740 510 744 508 746C506 749 502 754 499 758C490 771 481 784 474 793C469 801 463 809 458 817C454 824 446 835 434 849C431 853 427 858 424 862C421 866 417 872 413 876C410 880 404 887 399 892C394 897 388 905 385 909C380 917 373 925 343 956C337 963 328 973 324 978C315 987 304 999 286 1015C279 1021 272 1028 269 1031C267 1035 263 1038 262 1039C260 1040 255 1045 250 1049C220 1078 194 1091 170 1089ZM180 1059C183 1058 190 1055 194 1052C199 1049 205 1045 208 1044C211 1042 214 1039 216 1037C218 1034 221 1031 224 1029C226 1027 231 1024 234 1020C237 1017 241 1014 243 1013C245 1012 249 1009 251 1006C253 1004 257 1000 259 998C261 997 265 993 267 990C269 986 273 983 277 980C284 976 320 939 320 937C320 937 322 934 324 931C333 921 338 916 341 914C347 910 350 907 353 901C354 898 357 895 360 891C363 889 366 886 366 885C366 885 368 882 370 880C373 877 376 874 377 872C378 871 383 865 388 860C393 854 400 845 403 840C406 836 411 829 413 827C416 823 420 817 427 804C430 800 434 795 437 792C440 788 444 783 446 781C450 774 458 764 462 762C464 761 466 758 469 753C471 749 474 745 476 743C480 740 489 728 490 724C492 719 489 717 478 713C473 711 467 709 466 708C462 707 458 706 446 704C442 704 437 702 434 702C432 701 429 700 427 700C425 700 422 699 420 697C417 695 410 692 408 693C404 693 399 694 398 694C396 695 395 694 394 694C394 693 393 693 392 693C392 693 391 693 391 693C390 693 390 693 389 693C387 692 384 690 379 686C374 682 373 682 368 682C364 682 360 682 359 681C355 679 324 669 318 668C314 667 307 665 300 663C294 661 285 658 278 658C272 657 264 655 260 654C248 652 227 653 219 656C215 658 209 661 204 662C191 667 185 671 183 677C183 679 182 681 181 682C180 683 176 691 172 699C165 713 162 720 156 740C154 744 152 751 150 756C147 764 144 777 142 788C142 790 140 796 139 801C137 806 136 814 135 818C135 823 133 829 132 833C131 837 130 844 129 850C129 856 128 862 127 865C126 868 125 874 125 883C124 890 123 899 122 903C119 920 122 969 128 1008C135 1049 154 1068 180 1059ZM513 693C514 692 517 687 519 681C522 676 525 671 526 671C531 668 530 662 525 659C520 656 518 656 512 661C507 665 501 669 487 677C476 682 474 684 476 687C477 689 487 693 493 694C496 694 499 695 500 695C503 696 510 695 513 693ZM442 668C445 667 450 665 452 665C458 664 483 651 488 647C491 645 496 641 500 638C508 633 533 609 538 602C540 599 543 596 565 573C570 568 576 560 579 557C582 553 586 548 589 546C592 543 608 525 615 517C616 515 624 506 632 497C661 465 687 433 692 424C693 423 695 419 697 417C701 412 707 403 712 396C713 393 716 389 717 387C719 385 721 381 722 378C726 371 735 357 742 349C746 345 749 341 750 340C750 337 755 329 762 317C766 311 766 310 766 306C765 300 765 300 773 299C789 298 793 296 792 284C792 275 793 274 800 266C803 263 805 258 810 251C811 248 814 244 816 241C818 239 821 233 823 229C825 226 829 220 832 216C838 207 849 192 854 184C856 181 859 176 861 174C863 171 866 167 868 164C869 161 872 156 875 153C882 144 883 142 881 140C879 138 871 141 866 146C863 148 860 150 858 151C856 152 849 157 844 163C833 173 818 185 808 191C805 193 801 196 800 197C797 201 780 213 775 215C773 216 770 219 768 220C766 222 762 225 760 226C757 228 751 233 747 237C744 241 740 244 739 244C739 244 736 246 733 249C729 252 726 254 726 254C725 254 721 258 717 262C712 267 707 271 704 272C702 274 697 278 692 283C687 287 681 292 679 294C673 299 657 312 645 324C640 329 632 335 628 338C624 341 621 345 621 346C620 346 617 349 614 352C606 357 589 374 587 379C585 381 553 414 530 435C528 437 523 443 520 448C512 459 509 462 503 466C499 468 496 471 491 478C487 484 483 489 482 490C480 491 477 495 476 497C474 500 470 505 467 509C464 513 460 517 458 520C457 522 452 528 447 534C442 540 438 546 436 548C435 550 432 555 428 559C425 564 421 569 420 571C419 573 415 579 412 584C406 592 401 600 392 617C390 622 387 627 386 628C380 636 377 652 380 657C382 662 397 671 402 670C404 670 408 671 412 672C416 672 421 673 423 673C426 672 429 673 430 674C432 675 433 675 435 673C436 671 440 669 442 668Z"/></svg></p>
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
      <p class="c-story-link"><a href="../story/">Read my full story <span aria-hidden="true">&rarr;</span></a></p>
      <p class="c-about-join"><a class="btn" href="../join/">Join the next group</a></p>
    </div>
  </div>
</section>

''')

PAGES["story/index.html"] = ("about/", "Jason's story | Cairn",
"The full story of how Jason O'Malley got here, and why he started Cairn.", "", '''<section class="c-who">
  <div class="c-who-photo"><img src="../img/jason.jpg" alt="Jason O'Malley, smiling, with a grey beard" width="900" height="900" fetchpriority="high" decoding="sync"></div>
  <div class="c-who-title"><h1>Who <em>am I?</em></h1></div>
</section>
<section class="sec c-about-sec">
  <div class="wrap c-about-one">
    <div class="reveal c-about-text">
      <p>Some days I feel like I have a pretty good grasp on that. Other days I feel like I know absolutely nothing about who I am. I used to think I'd get more certain as I got older. Turns out the more I learn, the less I feel like I know, and I've made my peace with that.</p>
      <p>I grew up an athlete. Sports were where I made the most sense to myself. Then, almost twenty years ago, a loss in my family knocked the light out of me. I didn't want to feel any of it, so for a long time I didn't. It started with a prescription. Nobody told me you could get hooked on something a doctor handed you, or what it would take to come off it. Then came the drinking. The athlete in me got buried, and I kept going like that until I hit bottom. Thankfully, I bounced off of it. I consider that a gift, because I've known plenty of people who weren't as fortunate.</p>
      <p>From there, I started living my life with intention. I got into therapy. I read every book and listened to every podcast on health and well-being I could get my hands on, and I began rebuilding my life brick by brick. My body came back first, through running and boxing, and slowly I found the nerve to face the fears I'd spent years outrunning.</p>
      <p>The more I did that work, the more it challenged who I thought I was. Somewhere along the way, I started seeing people differently. I could hear them better and see them more clearly. We're all human, and life is hard. We're all doing the best we can with the tools we were given, and for a lot of this life stuff, nobody handed us the tools. That opened me up to more compassion for other people, and eventually for myself too.</p>
      <p>Loss kept showing up. As people close to me came to the end of their lives, I brought that compassion into the room with me, and I saw what a difference it made. So many people at the end of life don't feel seen, heard or valued. I wanted to show up better for them, so I became a certified end-of-life doula. Among many things, it taught me how to hold space for someone. Most of the time, that just means sitting in it with them, whatever they're facing.</p>
      <p>Around the same time, I got curious about friendship, the different roles our friends play, and what it might look like to go deeper. Connection had always come easier for me with women, and I wanted to understand that about myself and show up more fully with the men in my life. I love my friends. This was about me wanting to do relationships better, with them and with myself. I kept feeling pulled toward a men's group. Part of me was scared of it and part of me was excited, which is usually a sign worth following. I found one built around the same kind of work I'd been doing, and then I sat on it for two or three years. I had a lot going on, and I figured if I walked in carrying all of it, it would all come up. So I waited until I had it all figured out. That day never came, and none of the tools I'd learned could get me unstuck. Eventually, I just jumped in. Sure enough, all of it came up, and the group turned out to be exactly the right place for it.</p>
      <p>In a lot of places in my life, with family, with friends and in my partnership, I end up in a leadership role. Reading <em>Becoming a Buffalo</em> helped me see that when I needed someone to lean on, most of the time I only had myself. I understand now that's why I joined that group. Not to lean, per se, or put all my shit on another man or a group of men, but to charge through the fucking storm together, shoulder to shoulder, breath to breath.</p>
      <p>When the group ended, I knew I wanted that kind of connection to be a regular part of my life, and I figured other men probably did too. That's why I started Cairn. Not because I've got it all figured out, but because I don't, and I'd rather do life with other people. The everyday stuff is great, and I love it. But we've all got a lot going on, and we need each other on a deeper level too. There's something kind of magical that happens when a few of us sit down and get real.</p>
      <p class="c-inside">See you inside.</p>
      <p class="c-with">With love,</p>
      <p class="c-sig"><svg class="sig-svg sig-real" viewBox="85 64 1180 1035" role="img" aria-label="Jason"><path class="sig-ink" fill="currentColor" fill-rule="evenodd" d="M170 1089C160 1088 150 1084 142 1078C140 1077 137 1074 134 1073C126 1069 108 1041 111 1036C112 1036 111 1032 110 1029C108 1026 107 1022 107 1021C107 1021 106 1016 104 1011C102 1005 102 1001 102 995C102 990 101 985 100 981C99 976 98 972 99 968C99 964 99 962 97 957C94 950 94 904 97 897C98 894 99 890 99 885C99 879 100 876 100 874C101 872 102 868 102 860C102 850 102 848 104 844C107 839 108 834 106 827C105 823 105 823 107 819C108 816 109 814 109 813C109 812 110 807 112 800C114 794 115 787 116 785C116 783 119 774 121 765C124 754 125 749 124 746C124 743 124 741 127 736C128 733 130 728 130 724C130 721 131 718 131 718C132 716 136 710 140 702C141 700 142 696 142 694C142 689 144 684 147 682C148 681 150 677 150 675C151 671 153 668 155 666C157 665 159 662 160 660C161 659 163 655 165 653C168 650 171 646 173 644C178 638 187 633 199 631C204 630 211 628 215 627C226 624 257 624 270 627C275 628 281 629 284 630C291 632 302 635 315 640C325 644 336 647 344 649C347 649 349 646 352 637C356 626 362 611 365 607C367 604 368 602 368 601C368 596 387 564 397 552C407 539 410 535 414 529C417 526 420 521 421 520C423 519 426 515 428 512C436 500 447 486 450 484C452 483 455 479 458 476C460 472 466 466 470 461C474 457 481 449 485 444C489 440 495 433 498 430C501 426 507 419 511 414C516 410 525 400 532 392C539 385 545 379 545 378C545 377 599 325 604 322C606 321 611 316 616 312C621 307 627 302 630 299C632 297 639 292 644 287C654 278 663 270 673 264C676 261 683 255 688 250C693 246 699 240 703 238C706 236 713 231 716 227C720 224 728 218 733 214C738 210 746 204 751 200C756 197 762 192 764 190C767 189 773 185 777 181C781 177 787 173 790 171C794 169 799 164 802 161C805 158 811 153 816 150C821 146 828 142 832 139C835 136 841 132 844 130C848 128 852 125 854 124C856 122 861 118 866 115C870 112 879 106 886 102C892 97 902 91 908 87C915 84 922 80 925 78C932 74 932 74 943 77C950 79 952 83 953 93C953 100 953 100 949 105C946 108 943 113 941 116C939 118 936 121 935 123C934 124 930 128 926 132C913 148 908 155 904 163C902 167 899 171 897 174C895 176 892 180 892 182C891 184 889 186 887 188C886 190 883 194 882 196C880 199 878 203 876 204C875 206 872 210 870 214C868 217 865 222 863 224C861 227 858 231 856 234C852 240 849 245 843 253C841 255 837 260 835 264C833 268 830 273 829 276C827 279 824 283 823 285C821 288 819 290 815 292C808 295 797 305 797 307C797 307 796 308 796 309C795 310 794 312 794 314C793 319 789 330 786 337C785 340 784 342 784 343C784 345 774 364 770 369C767 373 764 378 763 381C759 389 730 428 708 456C706 458 703 463 701 466C699 469 695 473 692 476C689 480 685 486 681 490C669 508 667 512 663 518C660 521 658 525 657 526C655 529 649 537 644 543C642 545 638 549 636 553C633 556 628 564 624 570C620 576 614 583 611 587C608 590 604 596 602 599C600 603 596 609 593 613C587 621 586 624 586 628C586 629 585 632 584 634C582 636 581 639 581 640C581 642 578 647 572 654C569 657 566 662 565 665C563 668 559 673 556 676C545 688 549 695 564 692C568 691 573 690 596 686C601 686 608 684 612 683C617 681 621 680 623 681C625 681 627 680 631 677C634 675 638 672 641 672C643 671 651 668 658 665C664 663 674 659 679 657C684 655 691 653 693 651C698 648 719 638 723 637C725 636 729 633 733 629C737 625 741 621 744 620C747 619 750 617 751 615C752 614 756 609 760 605C764 601 770 594 772 590C778 581 778 580 781 583C784 587 785 587 787 584C791 578 788 573 783 575C780 575 778 575 776 574C774 574 770 573 766 574C762 574 760 574 756 572C754 571 751 570 751 570C750 570 747 568 744 565C738 560 738 560 739 554C739 550 739 547 739 546C740 543 760 529 769 526C772 525 776 523 777 522C782 518 794 512 797 512C806 510 816 509 821 509C826 508 836 506 838 504C840 503 843 503 849 505C862 507 869 522 863 535C860 544 866 546 876 540C879 539 881 538 886 538C896 538 913 531 918 525C925 515 928 511 933 500C939 490 940 488 943 487C945 486 948 484 950 482C954 477 964 473 969 475C970 476 973 477 973 477C977 477 993 491 995 497C998 503 1003 504 1014 500C1015 499 1017 499 1018 498C1019 498 1026 496 1033 493C1062 481 1073 479 1087 483C1097 486 1099 486 1106 481C1109 479 1113 477 1114 476C1116 475 1121 473 1125 470C1129 468 1134 466 1136 466C1138 465 1141 463 1144 459C1148 456 1151 453 1153 452C1159 451 1169 455 1171 460C1171 462 1173 464 1174 467C1177 470 1177 471 1177 476C1176 487 1189 485 1200 472C1204 467 1226 450 1231 448C1232 447 1235 447 1236 448C1237 448 1241 447 1243 447C1249 444 1252 446 1255 454C1256 459 1256 459 1242 474C1234 482 1227 489 1226 490C1224 491 1220 494 1216 498C1208 506 1202 511 1200 511C1198 511 1186 510 1184 509C1184 509 1184 509 1183 509C1183 509 1182 508 1181 508C1181 507 1180 507 1179 507C1178 507 1174 505 1170 504C1163 501 1160 499 1157 498C1156 498 1156 498 1156 498C1155 498 1155 498 1154 498C1154 498 1153 497 1152 497C1152 496 1149 497 1147 499C1143 501 1142 502 1137 502C1134 501 1131 502 1128 503C1127 504 1124 505 1123 505C1122 505 1121 505 1121 506C1120 506 1119 506 1119 507C1118 507 1114 509 1111 511C1107 513 1103 515 1103 515C1102 515 1101 515 1101 516C1099 518 1094 517 1087 513C1083 511 1079 509 1078 509C1075 509 1056 515 1048 519C1043 521 1037 524 1034 524C1031 525 1024 527 1020 529C1012 532 1009 532 1003 532C992 532 986 534 977 541C973 544 968 547 967 547C964 548 964 548 956 550C954 550 952 551 950 551C945 555 938 555 931 552C925 549 925 549 916 551C908 554 886 562 877 566C861 573 846 572 836 563C831 558 831 558 825 558C814 559 804 567 802 577C794 605 781 628 768 636C766 638 761 643 756 647C751 652 746 656 746 656C745 656 742 658 739 660C732 664 705 678 698 681C695 681 690 684 686 686C682 688 676 691 672 692C668 693 661 695 656 697C650 700 646 701 642 701C639 701 636 702 635 703C625 709 593 715 560 717C546 717 546 717 543 714C541 712 540 711 539 711C537 711 517 732 514 737C513 740 510 744 508 746C506 749 502 754 499 758C490 771 481 784 474 793C469 801 463 809 458 817C454 824 446 835 434 849C431 853 427 858 424 862C421 866 417 872 413 876C410 880 404 887 399 892C394 897 388 905 385 909C380 917 373 925 343 956C337 963 328 973 324 978C315 987 304 999 286 1015C279 1021 272 1028 269 1031C267 1035 263 1038 262 1039C260 1040 255 1045 250 1049C220 1078 194 1091 170 1089ZM180 1059C183 1058 190 1055 194 1052C199 1049 205 1045 208 1044C211 1042 214 1039 216 1037C218 1034 221 1031 224 1029C226 1027 231 1024 234 1020C237 1017 241 1014 243 1013C245 1012 249 1009 251 1006C253 1004 257 1000 259 998C261 997 265 993 267 990C269 986 273 983 277 980C284 976 320 939 320 937C320 937 322 934 324 931C333 921 338 916 341 914C347 910 350 907 353 901C354 898 357 895 360 891C363 889 366 886 366 885C366 885 368 882 370 880C373 877 376 874 377 872C378 871 383 865 388 860C393 854 400 845 403 840C406 836 411 829 413 827C416 823 420 817 427 804C430 800 434 795 437 792C440 788 444 783 446 781C450 774 458 764 462 762C464 761 466 758 469 753C471 749 474 745 476 743C480 740 489 728 490 724C492 719 489 717 478 713C473 711 467 709 466 708C462 707 458 706 446 704C442 704 437 702 434 702C432 701 429 700 427 700C425 700 422 699 420 697C417 695 410 692 408 693C404 693 399 694 398 694C396 695 395 694 394 694C394 693 393 693 392 693C392 693 391 693 391 693C390 693 390 693 389 693C387 692 384 690 379 686C374 682 373 682 368 682C364 682 360 682 359 681C355 679 324 669 318 668C314 667 307 665 300 663C294 661 285 658 278 658C272 657 264 655 260 654C248 652 227 653 219 656C215 658 209 661 204 662C191 667 185 671 183 677C183 679 182 681 181 682C180 683 176 691 172 699C165 713 162 720 156 740C154 744 152 751 150 756C147 764 144 777 142 788C142 790 140 796 139 801C137 806 136 814 135 818C135 823 133 829 132 833C131 837 130 844 129 850C129 856 128 862 127 865C126 868 125 874 125 883C124 890 123 899 122 903C119 920 122 969 128 1008C135 1049 154 1068 180 1059ZM513 693C514 692 517 687 519 681C522 676 525 671 526 671C531 668 530 662 525 659C520 656 518 656 512 661C507 665 501 669 487 677C476 682 474 684 476 687C477 689 487 693 493 694C496 694 499 695 500 695C503 696 510 695 513 693ZM442 668C445 667 450 665 452 665C458 664 483 651 488 647C491 645 496 641 500 638C508 633 533 609 538 602C540 599 543 596 565 573C570 568 576 560 579 557C582 553 586 548 589 546C592 543 608 525 615 517C616 515 624 506 632 497C661 465 687 433 692 424C693 423 695 419 697 417C701 412 707 403 712 396C713 393 716 389 717 387C719 385 721 381 722 378C726 371 735 357 742 349C746 345 749 341 750 340C750 337 755 329 762 317C766 311 766 310 766 306C765 300 765 300 773 299C789 298 793 296 792 284C792 275 793 274 800 266C803 263 805 258 810 251C811 248 814 244 816 241C818 239 821 233 823 229C825 226 829 220 832 216C838 207 849 192 854 184C856 181 859 176 861 174C863 171 866 167 868 164C869 161 872 156 875 153C882 144 883 142 881 140C879 138 871 141 866 146C863 148 860 150 858 151C856 152 849 157 844 163C833 173 818 185 808 191C805 193 801 196 800 197C797 201 780 213 775 215C773 216 770 219 768 220C766 222 762 225 760 226C757 228 751 233 747 237C744 241 740 244 739 244C739 244 736 246 733 249C729 252 726 254 726 254C725 254 721 258 717 262C712 267 707 271 704 272C702 274 697 278 692 283C687 287 681 292 679 294C673 299 657 312 645 324C640 329 632 335 628 338C624 341 621 345 621 346C620 346 617 349 614 352C606 357 589 374 587 379C585 381 553 414 530 435C528 437 523 443 520 448C512 459 509 462 503 466C499 468 496 471 491 478C487 484 483 489 482 490C480 491 477 495 476 497C474 500 470 505 467 509C464 513 460 517 458 520C457 522 452 528 447 534C442 540 438 546 436 548C435 550 432 555 428 559C425 564 421 569 420 571C419 573 415 579 412 584C406 592 401 600 392 617C390 622 387 627 386 628C380 636 377 652 380 657C382 662 397 671 402 670C404 670 408 671 412 672C416 672 421 673 423 673C426 672 429 673 430 674C432 675 433 675 435 673C436 671 440 669 442 668Z"/></svg></p>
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
        <li>10 weekly gatherings, about 90 minutes each, with a check-in at the halfway point</li>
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

def hero_back(r):
    # Members go back to the group; anyone else goes back to The Path
    return (f'<a class="c-hero-back" href="{r}path/" data-member-href="{r}community/">&larr; <span>The Path</span></a>'
            '<script>try{if(localStorage.getItem("cairnMember")==="1"){var a=document.currentScript.previousElementSibling;a.href=a.dataset.memberHref;a.lastChild.textContent="The group"}}catch(e){}</script>')

def hero_quote(title, fallback):
    qt = QUOTES.get(title)
    if not qt: return fallback
    return f'<span class="c-hq">&ldquo;{qt[0]}&rdquo;</span><span class="c-hq-by">{qt[1]}</span>'

def week(i, title, opener, themes, further, qs):
    r = "../../"
    prev_ = weeknav_btn(i - 1, "prev")
    next_ = weeknav_btn(i + 1, "next")
    back = ''
    return head(r, f"{title} | Cairn", opener) + header(r, None) + back + page_hero(f"Week {i:02d} of {N:02d}", title, "", orbs=False, top=hero_back(r)) + week_body(i, (title, opener, themes, further, qs), r) + f'<nav class="c-weeknav"><div class="wrap">{prev_}{next_}</div></nav>\n' + footer(r)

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
        back = ''
        return (head(r, f"{title} | Cairn", opener).replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1) + header(r, None) + back
                + page_hero(f"Week {i:02d} of {N:02d}", title, "", orbs=False, top=hero_back(r)) + week_body(i, (title, opener, themes, further, qs), r).replace(r + WORKBOOK, "../../workbook.pdf")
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
      <div><p class="mini-h">Read, watch or listen</p><ul class="c-reads">{"".join(item(*x) for x in ordered(rd["items"]))}</ul></div>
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
        {_pick("length", "How did ten weeks feel?", [("long", "Too long"), ("right", "About right"), ("short", "Could&rsquo;ve gone longer")])}
        {_pick("meeting", "How did each gathering feel?", [("short", "Too short"), ("right", "About right"), ("long", "Too long")])}
        {_pick("size", "How did the size of the group feel?", [("small", "Too small"), ("right", "About right"), ("big", "Too big")])}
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
