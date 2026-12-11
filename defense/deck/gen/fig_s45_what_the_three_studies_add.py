"""Slide 45 · What the three studies add (card s1 · D · The tree, filled in).
The opening O2 tree (slide 1) cut to three branches, each with its chapter, one claim and its evidence.
Wording from viz-brainstorm/gen/bookend.py (S1-D, locked). Numbers: Ch1 70 of 72 cells within ±25% of the
cost-aware optimum (viz-brainstorm/gen/f4opt.py, US production data); Ch2 +7.7 p.p. bednet use for low-SES
in the feed experiment (02-malaria/body.tex l. 560); Ch3 2.8% = 29 of 1,020 used Bebbo on more than 3 days
(slide 39; 03-bebbo/body.tex "less than 3%")."""
import os
from PIL import ImageFont
from house import Fig, T

FONTS = os.path.expanduser('~/texmf/fonts/opentype/public/fira/FiraSans-{}.otf')


PLEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'marp', 'fonts', 'IBMPlexSans-{}.ttf')


def wrap(s, px, width, face='Regular'):
    import house
    path = PLEX.format({'Regular': 400, 'Medium': 500}[face]) if 'Plex' in house.FONT else FONTS.format(face)
    font = ImageFont.truetype(path, px)
    out, cur = [], ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= width or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out + [cur]


COLS = [(158, 'Representativity', 'who is in the sample', 'Ch1',
         'It can be a number, optimized under a budget.',
         'MAD falls as we recruit; 70 of 72 cells within ±25% of the optimum.'),
        (480, 'Ecological validity', 'who is treated, with what', 'Ch2',
         'The content and its delivery are separate questions.',
         'Low-SES households: +7.7 pp when we deliver the ads. The campaign as run missed them.'),
        (802, 'Ecological validity', 'would it be used', 'Ch3',
         'Offering an app is not the same as using it.',
         '2.8% kept using Bebbo: no detectable effect, and none could be detected.')]
CW = 312

f = Fig()
f.rect(330, 2, 300, 54, fill=T.bg, stroke=T.ink, sw=2.5, rx=8)
f.text(480, 38, 'External validity', size='label', weight='emph', anchor='mid')
HY, HH = 90, 70
for cx, name, gloss, ch, claim, ev in COLS:
    f.polyline([(480, 56), (480, 76), (cx, 76), (cx, HY)], color=T.neu, sw=2)
    f.rect(cx - CW / 2, HY, CW, HH, fill=T.neu_tint, rx=8)
    f.text(cx, HY + 31, name, size='label', weight='emph', anchor='mid')
    f.text(cx, HY + 58, gloss, size='tick', color=T.mut, anchor='mid')
    f.text(cx - CW / 2 + 4, HY + HH + 38, ch, size='label', weight='emph', color=T.mut)
    y = HY + HH + 76
    for ln in wrap(claim, 27, CW - 8, 'Medium'):
        f.text(cx - CW / 2 + 4, y, ln, size='label', weight='emph')
        y += 31
    y += 14
    for ln in wrap(ev, 22, CW - 8):
        f.text(cx - CW / 2 + 4, y, ln, size='tick', color=T.mut)
        y += 27
    assert y - 27 <= 450, (ch, y)
f.save('s45-what-the-three-studies-add')
