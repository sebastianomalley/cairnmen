# Builds every page of cairnmen.com: Home, The Path, Resources, About, Join,
# plus the hidden weekly pages (/w/<slug>/).
# Edit the words here, the topics in workbook/conversations.py, the books in books.py.
# Run: python3 build.py
import os, re, sys, hashlib
sys.path.insert(0, "workbook")
from conversations import CONVERSATIONS
import books
from readings import READINGS, BOOKS

# Release schedule for the group page. First gathering date, YYYY-MM-DD.
# Each week unlocks 7 days after the last. Leave blank until the date is set.
START = ""
# Group chat invite link (WhatsApp, Signal, GroupMe). Leave blank until set.
GROUP_CHAT = ""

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
<html lang="en" class="c-html">
<head>
<meta charset="utf-8">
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
      <a class="btn{" is-here" if active == "join/" else ""}" href="{r}join/">Join</a>
    </nav>
  </div>
</header>
<main id="main">
'''

def footer(r):
    links = "".join(f'<a href="{r}{h or "./"}">{t}</a>' for h, t in NAV) + f'<a href="{r}join/">Join the list</a><a href="{r}community/">Member sign in</a>'
    return f'''</main>
<footer class="foot c-foot">
  <div class="wrap">
    <div class="row">
      <div>
        <a class="brand" href="{r or "./"}" aria-label="Cairn home"><img src="{r}img/cairn-men-horizontal-cream.svg" alt="Cairn, a gathering of men" width="200" height="54"></a>
        <p style="margin-top:20px;max-width:38ch">A gathering of men, wherever you are.</p>
      </div>
      <div class="c-foot-links">{links}</div>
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
    <p class="eyebrow">If you want to go deeper</p>
    <h2>{"A book" if len(bt) == 1 else "Books"} for <em>this week</em></h2>
    {books.week_books(bt, r)}
  </div>
</section>''' if bt else ""
    chat = f'<p class="c-chat"><a class="btn btn-stone" href="{GROUP_CHAT}" target="_blank" rel="noopener">Talk about it in the group chat</a></p>' if GROUP_CHAT else ''
    return f'''
<section class="sec c-sand">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">This week</p><h2>What we might <em>talk about</em></h2><p class="side-note">Starting points, not answers. Come at it from wherever you are.</p></div></div>
    <ul class="main fit-list one reveal">{"".join(f"<li>{t}</li>" for t in themes)}</ul>
  </div>
</section>
<section class="sec c-moss">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">Between gatherings</p><h2>Things to <em>try on</em></h2><p class="side-note">Pick one, or none. Showing up is enough.</p></div></div>
    <ul class="main fit-list one reveal">{tries}</ul>
  </div>
</section>
<section class="sec c-sand">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">Only if you want</p><h2>Read, watch <em>or listen</em></h2></div></div>
    <ul class="main c-reads reveal">{items}</ul>
  </div>
</section>
{bk}
<section class="sec c-slate">
  <div class="wrap">
    <p class="eyebrow">To sit with</p>
    <h2>A few <em>questions</em></h2>
    <div class="steps three reveal">{"".join(f'<div class="step"><p class="c-q">{q}</p></div>' for q in qs)}</div>
    <p class="c-note">There's space for these on pages {2*i+2} and {2*i+3} of your workbook. <a href="{r}{WORKBOOK}" download style="color:inherit">Download it here</a>.</p>
    {SHARE(slug(c[0]), r)}
  </div>
</section>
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
"Cairn is a small gathering of men, wherever they are. A place to show up as you are, be heard, and sit alongside other men.", " is-home", f'''
<section class="c-land">
  <div class="orbs c-orbs" aria-hidden="true"><span></span><span></span><span></span></div>
  <div class="c-land-inner">
    <div class="c-biglogo-wrap">{LOGO_BIG}</div>
    <p class="c-land-lede">A place to show up as you are, be heard, and sit alongside other men doing the same.</p>
    <p class="c-land-sub">Six to eight men. Once a week for twelve weeks. Share, listen, or pass.</p>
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
      <p>Cairn is a small men's group for honest conversation. Six to eight of us meet once a week for twelve weeks and talk about the things that matter... friendship, family, anger, loss, and what we want to make more room for. No judgment, no pressure, no one trying to fix anyone.</p>
      <p>You can share, listen, or pass. Both are welcome, every time. And if you've never been in a men's group before, you're especially welcome here.</p>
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
OVERLOOK = "Halfway through, we stop at the aid station. In an ultra, it's where you refuel, check in with your crew and get your head right before the next stretch. At the end of Week 6 we take a few minutes to talk about the group itself... what's helped you feel at home, what would make it easier to speak or listen, and how we want to show up for each other in the miles ahead."
COMMIT = "We ask every man to make room for all twelve gatherings and to be there on time. In ultras they say time on feet is what builds you. Same here. That's how trust gets built. Life happens, though. If you have to miss a week, just let me know. We'll be glad to see you when you're back."
RHYTHM = "About 90 minutes. A warm-up where we check in, one main conversation, and a cool-down where we say what we're taking with us."
OVERLOOK_LI = '<li class="c-overlook"><span class="n"><img src="../img/cairn-men-mark.svg" alt=""></span><div><b>The aid station</b><span>' + OVERLOOK + '</span></div></li>'
topics = "".join(f'<li><span class="n">{i:02d}</span><div><b>{c[0]}</b><span>{c[1]}</span></div></li>' + (OVERLOOK_LI if i == 6 else "") for i, c in enumerate(CONVERSATIONS, 1))
PAGES["path/index.html"] = ("path/", "The Path | Cairn",
"Twelve conversations Cairn groups walk through together, and the workbook that goes with them.", "", page_hero(
"The Path", "Twelve <em>conversations.</em>",
"A loose path we walk together, one conversation at a time. It starts with who you are, goes deeper as the group builds trust, and ends with what death can teach us about living.") + f'''
<section class="sec c-sand">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">What we talk about</p><h2>One step <em>at a time</em></h2><p class="side-note">Each group finds its own pace. These are a starting place, not a syllabus.</p></div></div>
    <div class="main"><ol class="c-path">{topics}</ol><div class="c-commit"><p class="mini-h">Showing up</p><p>{COMMIT}</p></div></div>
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
      <div class="step"><h3>Take a Cairn Walk or Run</h3><p>Walk, hike or run until your body goes quiet. Then look around. Bring back one thing that stopped you, like a stone for the pile.</p></div>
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
"A few that have meant something to me and to men I've sat with. Pick one up if it calls to you.") + shelves)

# ---------------------------------------------------------------- ABOUT
PAGES["about/index.html"] = ("about/", "About | Cairn",
"Jason O'Malley on who he is and why he started Cairn, a gathering of men.", "", '''<section class="hero small c-hero c-about-hero">
  <div class="orbs c-orbs" aria-hidden="true"><span></span><span></span><span></span></div>
  <div class="inner">
    <img class="c-about-photo" src="../img/jason.jpg" alt="Jason O'Malley, smiling, with a grey beard" width="300" height="375">
    <p class="eyebrow">About</p>
    <h1>Who <em>am I?</em></h1>
  </div>
</section>
<section class="sec c-sand c-about-sec">
  <div class="wrap c-about-one">
    <div class="reveal c-about-text">
      <p class="c-open">Some days I feel like I have a pretty good grasp on that. Other days I feel like I know absolutely nothing about who I am. I used to think I'd get more certain as I got older. Turns out the more I learn, the less I feel like I know... and I've gotten comfortable with that.</p>
      <p>Almost twenty years ago, a loss in my family knocked the light out of me. I didn't want to feel any of it, so for a long time I didn't. I numbed out and kept going. Eventually I hit bottom, and thankfully, I bounced off of it. I consider that a gift, because I've known plenty of people who weren't as fortunate. From there, I started living my life with intention. I got into therapy. I read every book and listened to every podcast on health and well-being I could get my hands on. I made that my main priority and began rebuilding my life brick by brick.</p>
      <p>The more I did that work, the more I learned about myself, or at least the more it challenged who I thought I was. And somewhere in there, I started seeing people differently. I could hear them better. I could see them more clearly. We're all human, and life is hard. While we're all doing the best we can with the tools we've been given, there's a lot of this life stuff we just haven't had the tools for. That opened me up to more compassion for other people, and eventually for myself too. That last part's still very much a work in progress.</p>
      <p>Loss kept showing up. As people close to me came to the end of their lives, I brought that compassion into the room with me, and I saw what a difference it made. So many people at the end of life don't feel seen, heard or valued. Understanding that, I wanted to show up better, so I became a certified end-of-life doula. Among many things, it taught me how to hold space for someone. Oftentimes that just means sitting in it with them, whatever they're navigating.</p>
      <p>Around the same time, I realized I needed a deeper connection with other men. That's not always easy to find, and breaking through that barrier with men can be hard. It had always come fairly easy for me with women, and as a result, I never really felt like one of the guys. The men in my life are awesome. I just had a need that wasn't being met... connecting with like-minded men on a deeper level. I went looking and found a men's group built around the same kind of work I'd been doing. Then I sat on it. I had a lot going on at the time, and I figured if I walked in carrying all of it, it was going to come up, and that wouldn't be good for me or for the group. So I decided to wait until I had it all figured out, but that day never came. Two or three years had gone by, and I had applied every tool I had learned up to that point, but none of them were able to get me unstuck. Eventually, I decided to just jump in, and I joined the group. Sure enough, all of it came up. As it turned out, the group was exactly the right place for that to happen, and exactly what I needed to finally work through what I'd been stuck in.</p>
      <p>When the group ended, I knew I wanted that kind of connection to be a regular part of my life, and I figured other men probably did too. That's why I started Cairn. Not because I've got it all figured out, but because I don't, and I'd rather do life with other people. The everyday stuff is great. I love it. But we've all got a lot going on, and we need each other on a deeper level too. There's something kind of magical that happens when a few of us sit down and get real.</p>
      <p>Here's where I'm at. I've lived a pretty full life, and the only thing that really seems to matter is love. I don't know what else there is, and honestly, I don't feel like I need anything else. That's what I bring into every gathering, and I hope to see you inside.</p>
      <p class="c-sign">With love,<br>Jason</p>
    </div>
  </div>
</section>

<section class="sec c-steel">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">What I believe</p><h2>Room for <em>both stories.</em></h2></div></div>
    <div class="main reveal">
      <p>We all go through things, some small and some that knock us flat. It's easy to get stuck in the story where it happened to us and that's all it is. If that's where you are right now, that's all right. You're welcome here exactly as you are.</p>
      <p>I just want to offer another lens. Alongside the story where you got hurt, what's the story where you're not only the one it happened to? You don't have to pick one and throw out the other. There's room for both.</p>
      <p>That's what a cairn is. You don't knock down what's already there. You build on it, one stone at a time. Stay curious, keep seeing things a little differently, and keep building on what you know.</p>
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
"The first Cairn group is forming now. Filling out the form isn't a commitment. It just starts a conversation.") + f'''
<section class="sec c-steel" id="founding">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">The first group</p><h2>The founding <em>group</em></h2></div></div>
    <div class="main reveal c-price">
      <p>The first Cairn group is small on purpose, and the men in it help shape what Cairn becomes. It's priced that way.</p>
      <ul class="fit-list one">
        <li>12 weekly gatherings, about 90 minutes each, with an aid station at the halfway point to refuel and look back</li>
        <li>6 to 8 men</li>
        <li>The Cairn workbook and weekly pages included</li>
      </ul>
      <p class="c-price-num"><b>$175</b> <span>for all 12 weeks</span></p>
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
def week(i, title, opener, themes, further, qs):
    r = "../../"
    prev_ = f'<a href="../{slug(CONVERSATIONS[i-2][0])}/">&larr; {CONVERSATIONS[i-2][0]}</a>' if i > 1 else '<span></span>'
    next_ = f'<a href="../{slug(CONVERSATIONS[i][0])}/">{CONVERSATIONS[i][0]} &rarr;</a>' if i < N else '<span></span>'
    back = f'<div class="c-memberbar" hidden><div class="wrap"><a href="{r}community/#s={slug(title)}">&larr; Back to Week {i:02d} in the group</a></div></div>\n'
    return head(r, f"{title} | Cairn", opener) + header(r, None) + back + page_hero(f"Week {i:02d} of {N:02d}", title, opener) + week_body(i, (title, opener, themes, further, qs), r) + f'<nav class="c-weeknav"><div class="wrap">{prev_}{next_}</div></nav>\n' + footer(r)

for i, c in enumerate(CONVERSATIONS, 1):
    write(f"w/{slug(c[0])}/index.html", week(i, *c))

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
    {('<p class="mini-h">Go deeper</p>' + books.week_books(BOOKS.get(c[0], []), "../")) if BOOKS.get(c[0]) else ""}
    {SHARE(slug(c[0]), "../")}
    <p><a class="btn btn-line" href="../w/{slug(c[0])}/">The full week, with questions</a></p>
  </div>
</article>''')
blocks.insert(6, '<aside class="c-overlook-band"><div class="wrap"><p class="eyebrow">Halfway</p><h2>The aid <em>station.</em></h2><p>' + OVERLOOK + '</p><p class="c-overlook-q">What&rsquo;s helped you feel at home in this group? What would make the second half even better?</p></div></aside>')
chat = f'<a class="btn btn-stone" href="{GROUP_CHAT}" target="_blank" rel="noopener">Join the group chat</a>' if GROUP_CHAT else ''
group = head("../", "Your group | Cairn", "Weekly topics for Cairn members.") + header("../", None) + page_hero(
"For Cairn members", "Your <em>group.</em>",
"A new conversation shows up here each week. These are starting points, not answers. Come at each one from wherever you are, explore what calls to you, and leave the rest.") + f'''
<section class="sec c-steel" id="how-we-share">
  <div class="wrap split">
    <div class="side"><div class="stick"><p class="eyebrow">Tips for sharing</p><h2>Try these <em>on.</em></h2><p class="side-note">These aren't rules. They're suggestions, and some of them are muscles to build. For a lot of us this is a new way of doing things, so it's a place to practice laying stones. Use what works for you.</p></div></div>
    <div class="main reveal">
      <ul class="fit-list one">
        <li><b>Build on each other.</b> Share your own reflection without putting anyone else's down. Let every man have his take.</li>
        <li><b>Come from curiosity.</b> If you respond to someone, ask before you assume. We're not here to correct anyone or tell them they're wrong.</li>
        <li><b>Hold space.</b> You don't have to fix anything or fill the silence. Sometimes "I hear you, man" is plenty.</li>
        <li><b>Ask a question, if one comes.</b> Ending with "What do you guys think?" invites the others in. If nothing comes, that's fine.</li>
        <li><b>Set yourself up.</b> If you're about to share something hard, take a minute to plan it. Pick a good time, and know how you'll take care of yourself after. There's a page for this in the workbook.</li>
        <li><b>Let it be a little uncomfortable.</b> Wanting to fit in is wired into all of us. Sharing anyway is how new muscles get built. Go at your own pace.</li>
        <li><b>Respect each man's road.</b> Everyone's somewhere different. Support him where he is, and trust he'll lay his next stone when he's ready.</li>
        <li><b>Pass anytime.</b> Listening counts as showing up. Nobody has to share to belong here.</li>
        <li><b>Ask before advice.</b> If you want to offer a suggestion, ask first. Most of the time a man just wants to be heard.</li>
        <li><b>What's shared here stays here.</b></li>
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
import json as _json
_spaces = [{"id": "general", "name": "Base Camp", "short": "Base Camp", "blurb": "Whatever's on your mind. Wins, rough days, a question, a photo from the trail. No topic needed."}]
for _i, _c in enumerate(CONVERSATIONS, 1):
    _spaces.append({"id": slug(_c[0]), "name": _c[0], "short": _c[0], "week": _i, "blurb": _c[1]})
_JS = ver("js/community.js", "js/firebase-config.js")
_cm = head("../", "Community | Cairn", "The private space for Cairn members.", " cm-body") + header("../", None) + f'''
<section class="cm-wrap">
  <div id="cm-app" class="cm-app" data-spaces='{_json.dumps(_spaces).replace("'", "&#39;")}' data-start="{START}" data-home="../">
    <div class="cm-loading">Opening the door…</div>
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

# ---------------------------------------------------------------- SURVEY (anonymous, end of the twelve weeks)
# Lives inside the community as a hidden tab. Jason opens it from Host after Week 12.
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
        {_pick("length", "Twelve weeks felt...", [("long", "Too long"), ("right", "About right"), ("short", "Could&rsquo;ve gone longer")])}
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
