"""Slide 40a · What we asked (Bebbo): the eight outcomes, each with one of its survey questions.

Mirrors slide 25a (malaria "What we asked"). Same wording at baseline and endline. Question text is verbatim
from the survey instrument's English analysis key (vlab-research/projects/bebbo/data/raw/"Bebbo Evaluation
Survey - Serbia - English Analysis notes.xlsx - Baseline.csv"), with {{field:child_name}} shown as [child];
item counts and grouping from that key's construct_variable column, which code/data.R averages into each
outcome (practices_24 is summed). Domains: body.tex §Measurement and key outcomes (l. 114-130).
Outcome labels match slides 41-43. Attitude and hostility are scored so disagreeing = high (higher = better). Vaccine knowledge and breastfed: parents of 0-2-year-olds only.

NOTE: body.tex l. 118 words the child-development items as "I know how to monitor the ... development of my
child"; the instrument asks "I would be able to recognize if [child] lags behind in ... development". The slide
follows the instrument.
"""
from house import Fig, T, SIZES, measure, wrap

f = Fig(grid=1.2)
CAP = 0.70
LINE = 21


def em(size):
    return SIZES[size] / f.k


def item(x, y, w, name, meta, q):
    """Outcome name and its item count, then a bot bubble with one question. Returns the next y."""
    f.text(x, y + 16, name, size='label', weight='emph')
    nw = measure(name, SIZES['label'], T.weight_emph) / f.k
    f.text(x + nw + 10, y + 16, meta, size='tick', color=T.mut)
    lines = wrap(q, SIZES['tick'], (w - 70) * f.k)
    by = y + 28
    h = 16 + LINE * (len(lines) - 1) + CAP * em('tick') + 16
    f.circle(x + 12, by + h / 2, 10, fill=T.neu_tint)
    f.rect(x + 30, by, w - 30, h, fill=T.neu_tint, rx=14)
    b = by + 16 + CAP * em('tick')
    for i, s in enumerate(lines):
        f.text(x + 46, b + LINE * i, s, size='tick')
    return by + h + 12


def domain(x, y, title):
    f.text(x, y + 18, title, size='head', weight='emph')
    f.line(x, y + 26, x + W, y + 26, color=T.rule, sw=1)
    return y + 32


LX, RX, W = 10, 500, 450

y = domain(LX, 0, 'Knowledge and awareness')
y = item(LX, y, W, 'Vaccine knowledge*', '1 item · true / false / not sure',
         'I know which vaccine [child] needs to take next.')
y = item(LX, y, W, 'Child dev. knowledge', '4 items · language, cognitive, social-emotional, physical',
         'I would be able to recognize if [child] lags behind in language development.')
y = domain(LX, y + 4, 'Confidence and attitudes')
y = item(LX, y, W, 'Parenting confidence', '2 items · 4-point',
         'How confident do you feel in your ability to deal with [child]’s emotions?')
y = item(LX, y, W, 'Rejects phys. punishment', '1 item · 4-point, disagree = high',
         'Do you agree that in order to bring up, raise, or educate a child properly, '
         'the child needs to be physically punished?')

y = domain(RX, 0, 'Practices')
y = item(RX, y, W, 'Breastfed*', '1 item · yes / no',
         'Has [child] been breastfed in the last 24 hours?')
y = item(RX, y, W, 'Activities, past 24h', '6 items · yes / no, summed',
         'In the past 24 hours, did you read books or look at picture books with [child]?')
y = item(RX, y, W, 'Positive practices', '4 items · 4-point agree',
         'When [child] and I play together, we laugh a lot.')
y = item(RX, y, W, 'Non-hostile practices', '4 items · 4-point, disagree = high',
         'I snap at [child] when he/she gets on my nerves.')

f.text(RX, y + 14, 'Same questions at baseline and endline.', size='tick', color=T.mut)
f.text(RX, y + 36, '[child]: the survey used the child’s name.', size='tick', color=T.mut)
f.text(RX, y + 58, '* parents of 0–2-year-olds only', size='tick', color=T.mut)
f.save('s40a-what-we-asked')
