# The ten conversations, shared by the workbook and the weekly pages.
# (title, gathering question, themes kept for reference, [], up to two questions for the member page)
CONVERSATIONS = [
  ('Awareness', 'Where are you running on autopilot?',
   ['What brought each of us here, in a sentence or two', 'How we want to be with each other, like what stays in the room, asking before giving advice, and passing whenever you want', 'The habits, reactions and scripts that run our day before we even notice them', 'The ego and the self. The voice that needs to be right, and the guy underneath it', "The stories I tell about myself, and whether they're still true", "Stillness, whether it's a few quiet minutes or meditation, as a way to catch yourself", "Curiouser and curiouser. The minute I think I've got it all figured out, I stop growing"],
   [],
   ['Which part of your day do you move through the fastest?', 'Who sees a side of you that rarely shows up at work?']),
  ('Lineage', 'What did you learn about being a man before you were old enough to choose?',
   ['What I was taught about being a man, and about love', 'The wiring I got from home, and what it still does to me', 'Inheriting it and making it my own, including what I keep, what I change and what stops with me', 'Seeing my parents as people, with a lineage of their own'],
   [],
   ['Who got to ask for help in the home you grew up in?', 'What did the people around you praise you for?']),
  ('Emotion', "What did you feel this week that you didn't say?",
   ['Getting past fine, tired, stressed and pissed, the four words most of us use', "Anger as one feeling among many, and what's usually under it, like feeling wronged, disrespected, anxious or hurt", "Sitting with it. You can't think your way out of a feeling, so stay with it until you're back to neutral, without getting stuck there", 'Being emotional and getting judged for it either way', 'Feeling all of it without letting it drive'],
   [],
   ['Which feelings are you comfortable letting others see?', 'When someone around you is upset, what do you usually do first?']),
  ('Fear', 'What would you do, and what would your life look like, if fear had no say?',
   ["Anxiety as a signal. It's pointing at something real, but it only shows you half the picture", "Flipping it. If anxiety says you're about to screw it up, ask what brilliant would look like instead", "Getting comfortable being uncomfortable, because that's where change happens and where trust in myself gets built", 'The pain cave. In an ultra, the best runners stop avoiding the hardest stretch. They put their head down and take one more step', 'Fear as a doorway instead of a stop sign'],
   [],
   ['When has fear helped you pay attention to something that mattered?', "When you don't know how something will go, whose opinion carries the most weight?"]),
  ('Body', "How does your body let you know you've been carrying too much?",
   ['An honest check-in on sleep, food, movement and drinking', "What I reach for to numb it, and what I'd rather reach for", 'Breath as the fastest way back to yourself', 'Food as fuel and as comfort, without anybody preaching one way to eat', 'Taking care of myself as a way of respecting myself, not as a reward', 'Awe, wonder and the stuff we stopped noticing', 'Fractals, the branching shapes in trees, rivers and coastlines that only nature makes, and why they settle us', 'Green space, and why being around it calms people down', 'Play with no point to it, and adventure close to home'],
   [],
   ['When do you feel most at home in your body?', 'What changes in your attention when you spend time outside?']),
  ('Integrity', 'Where are you saying yes when you mean no?',
   ['Honesty, saying what I mean and meaning what I say', 'The small lies, and what they cost a relationship over time', "Boundaries, what I'm available for and what I'm not", "Doing what I said I'd do, especially when nobody's watching", 'Taking a stand with love and curiosity instead of a sword'],
   [],
   ['What makes a promise to yourself easy to break?', "What helps you tell someone that you've changed your mind?"]),
  ('Love', 'What kind of care is hardest for you to receive?',
   ["Worth, and the pressure to always bring value, and what happens when you can't", 'Healthy relationships, starting with the one I have with myself', "Why men need men. You don't need a crowd, just two or three who stay for the mess", 'Fighting without trying to win', 'Giving and receiving, saying thank you like I mean it and letting people give to me too', "Celebrating the small stuff, mine and other men's. A high five counts", 'Putting my energy where it grows, not where it disappears'],
   [],
   ["When has someone's care surprised you?", 'What helps you find your way back to someone after an argument?']),
  ('Leadership', 'When people take their cues from you, what do you make room for?',
   ['Leading by example, and inspiring people instead of forcing them', 'Using my strength to protect, not to win', "Never starting a fight, and knowing I could end one if it came to me. Strength I don't have to prove", "Leading and leaning. Going first when it's mine to go first, and letting someone else carry some of it when it isn't", 'How I come across, and the gap between what I mean and what lands'],
   [],
   ['How do you respond when someone with less experience disagrees with you?', 'What did someone in charge do that made you trust them?']),
  ('Death', 'What feels hardest to talk about when death comes up?',
   ['What I learned about death growing up, and what nobody taught me', 'The grief men carry quietly, and where it goes', 'What matters most when time is short'],
   [],
   ["What did you learn growing up about talking to someone who's grieving?", "When has someone's presence helped you through a goodbye?"]),
  ('Purpose', 'What deserves more of your attention now?',
   ["Purpose, trusting where it's taking me and taking the next step anyway"],
   [],
   ['What do you keep making time for even when nobody asks you to?', "Is there anything you're ready to give less of your time to?"]),
]

# One line for each topic on The Path
DESC = {
  'Awareness': 'Notice what you do on autopilot.',
  'Lineage': 'Look at what you inherited about being a man.',
  'Emotion': 'Find language for what you feel.',
  'Fear': 'Notice where fear has a say in your choices.',
  'Body': 'Pay attention to the signals you tend to push past.',
  'Integrity': 'Practice honesty and hold a boundary.',
  'Love': 'Explore care, closeness and receiving.',
  'Leadership': 'Notice what your influence makes possible for others.',
  'Death': 'Talk about mortality, grief and what can be hard to say.',
  'Purpose': 'Choose where to put your time and attention now.',
}

# The workbook spread for each week: (intro, unused, reflection for after, optional practice)
WORKBOOK = {
  'Awareness': ("We'll start by getting to know each other and noticing what we do without thinking much about it.", "", 'What did you notice about when you spoke, listened or held back?', 'Pick one routine moment this week, like getting home or opening your phone. Pause for a breath and notice what you were about to do.'),
  'Lineage': ('Some of our earliest ideas about being men came from watching the people around us. Some of those ideas still serve us.', "", 'Which of those lessons do you still want to live by?', 'Think of a person who showed you a different way to be a man. Write down one thing you saw him do.'),
  'Emotion': ('Anger can be easy to recognize. Some of the other feelings that come with it take longer to name.', "", 'Which feeling was easier to recognize once you had a word for it?', 'Open the feelings wheel on page 36 when you catch yourself saying &ldquo;I&rsquo;m fine.&rdquo; See whether a more specific word fits.'),
  'Fear': ("Fear can sharpen your attention. It can also make a choice feel settled before you've really made it.", "", 'How did you decide which worry deserved your attention?', "If there's a step you want to take, make it small enough to try. You could draft the message, ask a question or tell someone you trust what you're considering. Page 34 gives you a place to plan it."),
  'Body': ("Sometimes you realize you've been pushing through a hard day when you catch yourself clenching your jaw or holding your breath.", "", 'When did you respond to something your body was asking for?', "Spend a few minutes outside at a pace that feels right for you. Walk, move or sit somewhere you can pay attention to your breath and what's around you. If a boxing or movement class interests you, you can use it to notice when you tense up and when you settle."),
  'Integrity': ("It can take a while to hear your own answer when you're used to giving the one that keeps things easy.", "", 'What did you learn when you gave yourself time to decide?', 'Try &ldquo;Let me think about it and get back to you&rdquo; once this week. If you want to practice a longer conversation, turn to page 32.'),
  'Love': ("We'll talk about the ways care shows up in our lives, including the ways it can be hard to take in.", "", 'How did you speak to yourself the last time you let someone down?', 'Thank someone for one specific thing they did that mattered to you. A text, a call or a handwritten note will do.'),
  'Leadership': ("How we act when we're tired, irritated or in charge can change what other people feel free to say in the room.", "", 'When did you use your influence to make it easier for someone else to speak or act?', "Ask someone you trust what you're like to be around when things get tense. Give them time to answer."),
  'Death': ("This week we'll make room for what it's like to lose people and what it's like to know our own lives will end. Share as much as feels right to you.", "", 'What do you wish people understood about the way you meet loss?', 'If you feel drawn to it, write down a memory you want to keep, or spend a few minutes with an object that reminds you of someone.'),
  'Purpose': ("We'll finish by asking where we want to give more of our time and attention. Your answer can be as local as the people you see every week.", "", "What would tell you, a month from now, that you'd made room for it?", "Choose one small action and put it on your calendar. If it would help, tell a man from the group what you're making time for."),
}

# A light warm-up question for each gathering, and a short aside in the margin of the "after" page
WARMUP = {
  'Awareness': "What's one thing about you most people wouldn't guess?",
  'Lineage': 'What sound or smell takes you right back to growing up?',
  'Emotion': 'What song fits your mood today?',
  'Fear': 'What used to make you nervous that now feels ordinary?',
  'Body': 'What kind of movement do you actually look forward to?',
  'Integrity': "What's a small promise someone kept that meant something to you?",
  'Love': "What's one small thing someone does that makes you feel cared for?",
  'Leadership': 'Who made it easy for you to ask a question when you were new at something?',
  'Death': 'Is there a small ritual that helps you remember someone or mark a change?',
  'Purpose': "What's one ordinary thing you did recently that felt worth your time?",
}
ASIDE = {
  'Awareness': 'Nobody gets graded on this. Promise.',
  'Lineage': 'You can love your family and still not want their wiring.',
  'Emotion': 'Feelings are messengers. Hear them out, then decide.',
  'Fear': "Scared and doing it anyway. That's the whole trick.",
  'Body': 'Your body keeps the receipts.',
  'Integrity': "Small promises, kept. That's most of it.",
  'Love': "Text him first. He's probably waiting on you.",
  'Leadership': 'Nobody follows a speech. They follow what you do.',
  'Death': 'Call someone you love this week. No reason needed.',
  'Purpose': 'Small and steady beats big and someday.',
}

# Week ids stay fixed so links, group spaces and members' posts keep working when a title changes.
WEEK_ID = {
  'Awareness': 'how-we-show-up',
  'Lineage': 'where-i-come-from',
  'Emotion': 'what-anger-tells-us',
  'Fear': 'fear',
  'Body': 'body-and-breath',
  'Integrity': 'courage-and-integrity',
  'Love': 'love-conflict-and-growth',
  'Leadership': 'power',
  'Death': 'what-death-teaches-us',
  'Purpose': 'purpose',
}
