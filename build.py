# Builds every page of cairnmen.com: Home, The Path, Resources, About, Join,
# plus the hidden weekly pages (/w/<slug>/).
# Edit the words here, the topics in workbook/conversations.py, the books in books.py.
# Run: python3 build.py
import os, re, sys, hashlib
sys.path.insert(0, "workbook")
from conversations import CONVERSATIONS
import books

WORKBOOK = "files/cairn-workbook-r8m4.pdf"
FORM_KEY = "19f84a20-0e99-46cd-95c0-8a7e95db971e"

def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
def ver(*fs): return hashlib.md5(b"".join(open(f, "rb").read() for f in fs)).hexdigest()[:8]
V = ver("css/style.css", "css/cairn.css"); J = ver("js/main.js")
LOGO_HEAD = open("parts/logo-head.svg").read()
LOGO_BIG = open("parts/logo-big.svg").read()
N = len(CONVERSATIONS)

NAV = [("", "Home"), ("path/", "The Path"), ("resources/", "Resources"), ("about/", "About")]

def head(r, title, desc, body=""):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>try{{if(sessionStorage.getItem("cairnLogo"))document.documentElement.classList.add("logo-seen");sessionStorage.setItem("cairnLogo","1")}}catch(e){{}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="{r}img/cairn-men-mark.svg" type="image/svg+xml">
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
    links = "".join(f'<a href="{r}{h or "./"}"{cur if h == active else ""}>{t}</a>' for h, t in NAV)
    return f'''<header class="head">
  <div class="wrap">
    <a class="brand" href="{r or "./"}" aria-label="Cairn home">{LOGO_HEAD}</a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
    <nav class="nav" id="site-nav" aria-label="Main">
      {links}
      <a class="btn{" is-here" if active == "join/" else ""}" href="{r}join/">Join</a>
    </nav>
  </div>
</header>
<main id="main">
'''

def footer(r):
    links = "".join(f'<a href="{r}{h or "./"}">{t}</a>' for h, t in NAV) + f'<a href="{r}join/">Join the list</a>'
    return f'''</main>
<footer class="foot c-foot">
  <div class="wrap">
    <div class="row">
      <div>
        <a class="brand" href="{r or "./"}" aria-label="Cairn home"><img src="{r}img/cairn-men-horizontal-cream.svg" alt="Cairn, a gathering of men" width="200" height="54"></a>
        <p style="margin-top:20px;max-width:38ch">A gathering of men, wherever you are.</p>
      </div>
      <div><h4>Cairn</h4>{links}</div>
    </div>
    <div class="fine"><span>&copy; <span id="year">2026</span> Cairn</span><span>A peer group, not therapy or counseling.</span></div>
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

PAGES = {}

# ---------------------------------------------------------------- HOME
PAGES["index.html"] = ("", "Cairn | A gathering of men",
"Cairn is a small gathering of men, wherever they are. A place to show up as you are, be heard, and sit alongside other men.", " is-home", f'''
<section class="c-land">
  <div class="orbs c-orbs" aria-hidden="true"><span></span><span></span><span></span></div>
  <div class="c-land-inner">
    <div class="c-biglogo-wrap">{LOGO_BIG}</div>
    <p class="c-land-lede">A place to show up as you are, be heard, and sit alongside other men doing the same.</p>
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
      <p>Cairn is a small group of like-minded men who meet regularly to talk about the things that matter. No judgment, no pressure, no one trying to fix anyone.</p>
      <p>There's a loose path we walk together, but nothing is asked of you except showing up. Share where you're at, or just sit and listen. Both are welcome, every time.</p>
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
      <a class="c-door" href="path/"><span class="n">01</span><b>The Path</b><span>Twelve conversations and the workbook we use along the way.</span><i aria-hidden="true">&rarr;</i></a>
      <a class="c-door" href="resources/"><span class="n">02</span><b>Resources</b><span>Books that have meant something to me and to men I've sat with.</span><i aria-hidden="true">&rarr;</i></a>
      <a class="c-door" href="about/"><span class="n">03</span><b>About</b><span>Who I am, and why I started Cairn.</span><i aria-hidden="true">&rarr;</i></a>
    </div>
  </div>
</section>
''')

# ---------------------------------------------------------------- THE PATH
topics = "".join(f'<li><span class="n">{i:02d}</span><div><b>{c[0]}</b><span>{c[1]}</span></div></li>' for i, c in enumerate(CONVERSATIONS, 1))
PAGES["path/index.html"] = ("path/", "The Path | Cairn",
"Twelve conversations Cairn groups walk through together, and the workbook that goes with them.", "", page_hero(
"The Path", "Twelve <em>conversations.</em>",
"A loose path we walk together, one conversation at a time. It starts easy and goes deeper as the group gets to know each other.") + f'''
<section class="sec c-sand">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">What we talk about</p><h2>One step <em>at a time</em></h2><p class="side-note">Each group finds its own pace. These are a starting place, not a syllabus.</p></div></div>
    <ol class="main c-path">{topics}</ol>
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
"A few that have meant something to me and to men I've sat with. No homework. Pick one up if it calls to you.") + shelves)

# ---------------------------------------------------------------- ABOUT
PAGES["about/index.html"] = ("about/", "About | Cairn",
"Jason O'Malley on why he started Cairn, a gathering of men.", "", page_hero(
"About", "Why I started <em>Cairn.</em>",
"Not a leader. Someone who holds the door open and sits alongside you.") + '''
<section class="sec c-sand">
  <div class="wrap c-about">
    <img class="c-photo reveal" src="../img/jason.jpg" alt="Jason O'Malley, smiling, with a grey beard">
    <div class="reveal">
      <p>Being part of a men's group changed something in me. Sitting in a room with like-minded men, with no judgment and no pressure, I found I could just be where I was. Some weeks I shared. Some weeks I listened. Both were enough.</p>
      <p>It changed how I show up, for myself and for the people in my life. Cairn is my way of making that kind of space for other men.</p>
      <p>I'm not here to lead anyone anywhere. I'm here to open the door, hold the space, and sit alongside you.</p>
      <p class="c-sign">Jason O'Malley</p>
    </div>
  </div>
</section>

<section class="sec c-slate">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">Good to know</p><h2>What Cairn <em>is and isn't</em></h2></div></div>
    <ul class="main fit-list one reveal">
      <li>A peer group. Men supporting men, with someone there to hold the space.</li>
      <li>Open to men from anywhere, of any faith or none.</li>
      <li>Not therapy or counseling. If you need more support, I'm happy to help you find it.</li>
      <li>No pressure to share. Listening is always enough.</li>
    </ul>
  </div>
</section>
''')

# ---------------------------------------------------------------- JOIN
PAGES["join/index.html"] = ("join/", "Join | Cairn",
"The first Cairn group is forming now. Leave your details and Jason will reach out.", "", page_hero(
"The first gathering", "Get on <em>the list.</em>",
"The first Cairn group is forming now. Leave your details and I'll reach out with dates, cost and next steps. No pressure.") + f'''
<section class="sec c-slate" id="join">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">What happens next</p><h2>A simple <em>hello.</em></h2><p class="c-side-note">I'll write back personally. If it feels right, you'll get the details for the next group. If not, no hard feelings.</p></div></div>
    <form class="main c-form" id="contactForm">
      <input type="hidden" name="access_key" value="{FORM_KEY}">
      <input type="hidden" name="subject" value="New Cairn interest from the website">
      <input type="hidden" name="from_name" value="Cairn website">
      <input type="checkbox" name="botcheck" style="display:none">
      <div class="field"><label for="name">Name</label><input id="name" name="name" required autocomplete="name"></div>
      <div class="field"><label for="email">Email</label><input id="email" name="email" type="email" required autocomplete="email"></div>
      <div class="field"><label for="phone">Phone <span>(optional)</span></label><input id="phone" name="phone" type="tel" autocomplete="tel"></div>
      <div class="field"><label for="msg">What's drawing you here? <span>(optional)</span></label><textarea id="msg" name="message" rows="4"></textarea></div>
      <button class="btn btn-stone" type="submit">Add me to the list</button>
      <p class="form-status" id="formStatus" role="status"></p>
    </form>
  </div>
</section>
''')

for path, (active, title, desc, body, content) in PAGES.items():
    r = "../" * path.count("/")
    write(path, head(r, title, desc, body) + header(r, active) + content + footer(r))

# ---------------------------------------------------------------- HIDDEN WEEKLY PAGES
def week(i, title, opener, themes, further, qs):
    r = "../../"
    prev_ = f'<a href="../{slug(CONVERSATIONS[i-2][0])}/">&larr; {CONVERSATIONS[i-2][0]}</a>' if i > 1 else '<span></span>'
    next_ = f'<a href="../{slug(CONVERSATIONS[i][0])}/">{CONVERSATIONS[i][0]} &rarr;</a>' if i < N else '<span></span>'
    return head(r, f"{title} | Cairn", opener) + header(r, None) + page_hero(f"Week {i:02d} of {N:02d}", title, opener) + f'''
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
    <p class="c-note">There's space for these on pages {2*i+2} and {2*i+3} of your workbook. <a href="{r}{WORKBOOK}" download style="color:inherit">Download it here</a>.</p>
  </div>
</section>
<nav class="c-weeknav"><div class="wrap">{prev_}{next_}</div></nav>
''' + footer(r)

for i, c in enumerate(CONVERSATIONS, 1):
    write(f"w/{slug(c[0])}/index.html", week(i, *c))

print("pages:", ", ".join(PAGES), "| books:", nbooks, "| weeks:", N)
