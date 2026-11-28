# Book data and the Resources page shelves. Edit SHELVES, then run: python3 build.py
# (build.py imports this file)
import re
BOOKSHOP_ID = "132116"
AMAZON_TAG = ""   # add your Amazon Associates tag here when you have one, e.g. "yourname-20"

SHELVES = [
  ('Knowing yourself', 'Looking honestly at the patterns, parts and shadows that run the show.', [
    ('Dealing with Feeling', 'Marc Brackett', '9781250329592', 'How to work with your emotions instead of against them. It helped me with anger.'),
    ('No Bad Parts', 'Richard C. Schwartz', '9781683646686', 'Meeting every part of yourself with curiosity instead of a fight.'),
    ('How to Do the Work', 'Nicole LePera', '9780063012097', 'Seeing your patterns, and starting to change them.'),
    ('Inner Work', 'Robert A. Johnson', '9780062504319', 'Using dreams and imagination to listen inward.'),
    ('Meeting the Shadow', 'Connie Zweig and Jeremiah Abrams', '9780874776188', "Essays on the parts of us we'd rather not look at."),
  ]),
  ('Being a man', 'What it means to be a man now, and what so many of us carry quietly.', [
    ('King, Warrior, Magician, Lover', 'Robert Moore and Douglas Gillette', '9780062506061', 'Four sides of a mature man, and what each looks like when it goes wrong.'),
    ('Of Boys and Men', 'Richard V. Reeves', '9780815740667', 'Why so many men are struggling, and what helps.'),
    ("I Don't Want to Talk About It", 'Terrence Real', '9780684835396', 'The quiet pain many men carry, and a way through it.'),
    ('The Backyard Adventurer', 'Beau Miles', '9781922267306', 'Adventure close to home, with a tin of beans and some elbow grease.'),
    ('Finding Ultra', 'Rich Roll', '9780307952202', 'Hitting bottom at 40 and rebuilding body and life.'),
  ]),
  ('Mind and body', 'Steadying the nervous system, the mind and the habits.', [
    ('From Panic to Power', 'Lucinda Bassett', '9780060927585', 'Practical tools for anxiety and fear.'),
    ('Meditation for Beginners', 'Jack Kornfield', '9781591799429', 'A simple, warm start to sitting still.'),
    ('Breath', 'James Nestor', '9780735213623', 'How the way you breathe changes your body and mind.'),
    ('The Heart of Yoga', 'T. K. V. Desikachar', '9780892817641', 'A gentle, personal yoga practice, built for your body.'),
    ('The Let Them Theory', 'Mel Robbins', '9781401971366', "Letting go of what you can't control."),
  ]),
  ('Love and connection', 'Partners, closeness and the courage it takes to be known.', [
    ('Daring Greatly', 'Brené Brown', '9781592408412', 'Vulnerability as courage, not weakness.'),
    ('The Seven Principles for Making Marriage Work', 'John Gottman and Nan Silver', '9780553447712', 'What decades of research say keeps couples close.'),
    ('Eight Dates', 'John Gottman and Julie Schwartz Gottman', '9781523504466', 'Eight conversations to have with your partner, on trust, conflict, money, dreams and more.'),
    ('Fight Right', 'Julie Schwartz Gottman and John Gottman', '9780593579657', 'How to argue so it brings you closer instead of further apart.'),
    ('Mating in Captivity', 'Esther Perel', '9780060753641', 'Keeping desire alive in long love.'),
  ]),
  ('Meaning and spirit', 'Purpose, faith in whatever form, and the quiet stuff.', [
    ('Let Your Life Speak', 'Parker J. Palmer', '9781394235100', 'Listening to your life to find your calling.'),
    ("Man's Search for Meaning", 'Viktor E. Frankl', '9780807014271', 'Finding purpose in the hardest places.'),
    ('Think Like a Monk', 'Jay Shetty', '9781982134488', 'Ancient wisdom for a calmer, clearer mind.'),
    ('The Book of Awakening', 'Mark Nepo', '9781590035009', 'A short reading for every day of the year.'),
    ('Water, Water', 'Billy Collins', '9780593731048', 'Poems about the small wonders of ordinary days.'),
    ('The Five Invitations', 'Frank Ostaseski', '9781250076748', 'What sitting with the dying teaches us about living.'),
  ]),
]
SPINES = ["#3A4032", "#5E6B4C", "#7A6A55", "#4B5560", "#8C7A5C", "#2F3A33"]

def isbn10(i13):
    core = i13[3:12]; s = sum((10-i)*int(d) for i, d in enumerate(core)) % 11; c = (11-s) % 11
    return core + ("X" if c == 10 else str(c))

def book(n, title, author, isbn, why):
    bs = f"https://bookshop.org/a/{BOOKSHOP_ID}/{isbn}"
    az = f"https://www.amazon.com/dp/{isbn10(isbn)}" + (f"?tag={AMAZON_TAG}" if AMAZON_TAG else "")
    last = author.split(" and ")[0].split()[-1]
    return (f'<li><a class="cover spine" href="{bs}" target="_blank" rel="noopener sponsored" style="--c:{SPINES[n % len(SPINES)]}"><span class="st">{title}</span><span class="sa">{last}</span>'
            f'<img src="https://images-us.bookshop.org/ingram/{isbn}.jpg?width=300" alt="Cover of {title}" loading="lazy" onerror="this.remove()"></a>'
            f'<div class="info"><b><i>{title}</i></b><span class="by">{author}</span><span class="why">{why}</span>'
            f'<span class="buy"><a href="{bs}" target="_blank" rel="noopener sponsored">Bookshop.org</a>'
            f'<a href="{az}" target="_blank" rel="noopener sponsored">Amazon</a></span></div></li>')


def by_title(t):
    for _, _, items in SHELVES:
        for it in items:
            if it[0] == t: return it
    raise KeyError(t)

def week_books(titles):
    if not titles: return ""
    return '<div class="shelf c-wk-books"><ul>' + "".join(book(i, *by_title(t)) for i, t in enumerate(titles)) + '</ul></div>'

def render():
    n = 0; shelves = []
    TONES = ["t1", "t2", "t3", "t4", "t5"]
    for k, (name, blurb, items) in enumerate(SHELVES):
        lis = []
        for t in items:
            lis.append(book(n, *t)); n += 1
        shelves.append(f'<div class="shelf-panel {TONES[k % len(TONES)]}"><div class="wrap"><div class="shelf-head reveal"><span class="shelf-num">0{k+1}</span><h3>{name}</h3><p>{blurb}</p></div><div class="shelf"><ul>{"".join(lis)}</ul></div></div></div>')
    note = "Some of these are affiliate links. If you buy through them I may earn a small commission, at no extra cost to you."
    if AMAZON_TAG: note += " As an Amazon Associate I earn from qualifying purchases."
    return f'''<section class="c-books" id="books">
  {"".join(shelves)}
  <div class="books-note"><div class="wrap"><p class="small">{note}</p></div></div>
</section>''', n
