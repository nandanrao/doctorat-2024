"""Slide 25a · What we asked: the campaign evaluation's outcomes, as the chatbot's own questions.

Left: the panel survey during the campaign (every ~17 days); right: the cross-section after it, and the clinic
records. Each bubble is the question text verbatim from the thesis appendix (02-malaria body.tex, Appendix B,
"Longitudinal Survey" b, d, e and "Cross-sectional Survey" b, e); under it, the outcome built from it
(body.tex §Outcome Measures). The fever question is the fever half of item d (asked separately for fever and
malaria). HMIS: body.tex §Survey Samples and Administrative Data (tests and positive cases, subdistrict-month,
urban and rural facilities, Apr 2020 - May 2021).
"""
from house import Fig, T, SIZES

f = Fig(grid=1.2)
CAP = 0.70
LINE = 22                     # question line pitch


def em(size):
    return SIZES[size] / f.k


def ask(x, y, w, lines, outcome):
    """A bot bubble with the question, then the outcome under it. Returns the next y."""
    h = 20 + LINE * (len(lines) - 1) + CAP * em('tick') + 20
    f.circle(x + 12, y + h / 2, 11, fill=T.neu_tint)
    f.rect(x + 32, y, w - 32, h, fill=T.neu_tint, rx=16)
    b = y + 20 + CAP * em('tick')
    for i, s in enumerate(lines):
        f.text(x + 50, b + LINE * i, s, size='tick')
    f.text(x + 50, y + h + 24, '→ ' + outcome, size='tick', weight='emph')
    return y + h + 50


# ---------------------------------------------------------------- during: the panel
LX, W = 10, 455
f.text(LX, 30, 'During the campaign', size='label', weight='emph')
f.text(LX + 196, 30, 'panel survey, every ~17 days', size='tick', color=T.mut)
y = 50
y = ask(LX, y, W, ['How many family members that live in your house',
                   '(including yourself) slept under a mosquito net last night?'],
        'share of the household under a net')
y = ask(LX, y, W, ['Have you/someone in your family had a fever',
                   '(100.4°F / 38°C or above) in the last two weeks?'],
        'any fever in the household')
y = ask(LX, y, W, ['Did you seek medical help?',
                   'How long after the onset of the fever?'],
        'care within 24 hours of a fever')

# ---------------------------------------------------------------- after: the cross-section, and the clinics
RX = 500
f.text(RX, 30, 'After the campaign', size='label', weight='emph')
f.text(RX + 172, 30, 'cross-section', size='tick', color=T.mut)
y = 50
y = ask(RX, y, W, ['How many family members (including yourself)',
                   'have had Malaria since last August?'],
        'share of the household with malaria')
y = ask(RX, y, W, ['Has your mosquito net been re-treated with an',
                   'insecticide since last August?'],
        'net re-treated (net owners)')
# clinic records: not a question, so a plain box
f.rect(RX + 32, y, W - 32, 96, stroke=T.ink, sw=2, rx=10)
f.text(RX + 50, y + 32, 'Clinic records (HMIS)', size='tick', weight='emph')
f.text(RX + 50, y + 58, 'malaria tests and positive cases,', size='tick')
f.text(RX + 50, y + 80, 'per subdistrict and month, urban and rural', size='tick')
f.save('s25a-what-we-asked')
