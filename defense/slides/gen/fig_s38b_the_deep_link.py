"""Slide 38b · The deep link: how encouragement turns into a per-person measure of take-up.

Left: mock-up of the chatbot's last message to the encouraged arm, text verbatim from body.tex l.195 (the gift-card
amount "of X" dropped), ending in a button. Right: the button is a link to Bebbo's download page carrying a
tracking id (body.tex l.198), so every app event we log is tied to one participant; take-up is a "learning event"
(one of six content events, l.202) and gives take-up and usage intensity per person (which the TOT estimate uses). Lower bound: anyone who found the app by
another route is not linked (l.198).
Schematic: the URL form, the participant id and the log rows are illustrative, not real records.
Colour: ink / grey only (encouraged = ink); no SES or platform hue.
"""
from house import Fig, T, SIZES, measure, wrap

f = Fig(grid=1.2)
CAP = 0.70
LINE = 21


def em(size):
    return SIZES[size] / f.k


def tw(s, size='tick', weight='normal'):
    w = T.weight_emph if weight == 'emph' else T.weight_label
    return measure(s, SIZES[size], w) / f.k


# ------------------------------------------------------------------ phone
PX, PY, PW, PH = 14, 0, 300, 467
f.rect(PX, PY, PW, PH, fill=T.bg, stroke=T.rule, sw=2, rx=26)
f.line(PX, PY + 58, PX + PW, PY + 58, color=T.rule, sw=1)
f.circle(PX + 36, PY + 30, 14, fill=T.neu_tint)
f.text(PX + 60, PY + 36, 'Bebbo study', size='tick', weight='emph')

MSG = ('There is just one more step to qualify for the Visa gift card. Please download Bebbo, the free '
       'parenting app, and discover how it can help you. Using Bebbo regularly can improve your interactions '
       'with your children and help you support their development better! You can do so by clicking the '
       'link below:')
BX, BY, BW = PX + 18, PY + 78, PW - 46
lines = wrap(MSG, SIZES['tick'], (BW - 32) * f.k)
bh = 16 + LINE * (len(lines) - 1) + CAP * em('tick') + 16
f.rect(BX, BY, BW, bh, fill=T.neu_tint, rx=14)
b = BY + 16 + CAP * em('tick')
for i, s in enumerate(lines):
    f.text(BX + 16, b + LINE * i, s, size='tick')

# the button
KY, KH = BY + bh + 12, 46
f.rect(BX, KY, BW, KH, fill=T.ink, rx=12)
f.text(BX + BW / 2, KY + KH / 2 + 7, 'Download Bebbo', size='label', weight='emph', color=T.bg, anchor='mid')
f.rect(PX + 18, PH - 92, PW - 36, 40, fill=T.bg, stroke=T.rule, sw=1.5, rx=20)
f.text(PX + 38, PH - 66, 'Type a message', size='tick', color=T.mut)
f.text(PX + PW / 2, PH - 16, 'encouraged arm, end of the baseline survey', size='floor', color=T.mut,
       anchor='mid')

# ------------------------------------------------------------------ right: three steps
RX, RW = 392, 958 - 392
NUM_R = 15


def step(y, n, title):
    f.circle(RX + NUM_R, y + 11, NUM_R, fill=T.ink)
    f.text(RX + NUM_R, y + 18, str(n), size='tick', weight='emph', color=T.bg, anchor='mid')
    f.text(RX + 2 * NUM_R + 14, y + 19, title, size='label', weight='emph')


CX = RX + 2 * NUM_R + 14

# 1 · the link
Y1 = 6
step(Y1, 1, 'The button is a link that carries their ID')
uy, uh = Y1 + 40, 44
f.rect(CX, uy, RW - (CX - RX), uh, fill=T.bg, stroke=T.rule, sw=1.5, rx=8)
part = 'link to Bebbo’s download page  +'
f.text(CX + 16, uy + uh / 2 + 6, part, size='tick', color=T.mut)
chip_x = CX + 16 + tw(part) + 10
chip = 'participant ID'
f.rect(chip_x, uy + 9, tw(chip, weight='emph') + 24, uh - 18, fill=T.ink, rx=6)
f.text(chip_x + 12, uy + uh / 2 + 6, chip, size='tick', weight='emph', color=T.bg)
f.text(CX, uy + uh + 26, 'app store  →  install  →  open: the ID travels with them', size='tick', color=T.mut)

# arrow from the button to the link
f.arrow(BX + BW + 8, KY + KH / 2, CX - 10, uy + uh / 2, color=T.ink, sw=2.5, head=12)

# 2 · the logs
Y2 = 140
step(Y2, 2, 'The app logs what they do, under that ID')
rows = [('ID 4821', 'day 1', 'opened an advice article'),
        ('ID 4821', 'day 1', 'tracked a milestone'),
        ('ID 4821', 'day 9', 'opened a game')]
ly = Y2 + 40
for i, (pid, day, ev) in enumerate(rows):
    yy = ly + 30 * i
    if i % 2 == 0:
        f.rect(CX, yy, RW - (CX - RX), 30, fill=T.neu_tint, rx=4)
    f.text(CX + 14, yy + 21, pid, size='tick', weight='emph')
    f.text(CX + 110, yy + 21, day, size='tick', color=T.mut)
    f.text(CX + 190, yy + 21, ev, size='tick')
f.text(CX, ly + 90 + 24, 'six kinds of content event count as use', size='tick', color=T.mut)

# 3 · take-up → TOT
Y3 = 318
step(Y3, 3, 'So we measure use per person, not guess it')
for i, (k, v) in enumerate((('Take-up', 'did they use the app at all?'),
                            ('Intensity', 'on how many days, and how much?'))):
    yy = Y3 + 54 + 32 * i
    f.text(CX, yy, k, size='label', weight='emph')
    f.text(CX + 110, yy, v, size='tick')
f.text(CX, Y3 + 140, 'Take-up is a lower bound: anyone who found Bebbo another way is not linked.', size='floor',
       color=T.mut)

f.tag_schematic()
f.save('s38b-the-deep-link')
