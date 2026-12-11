"""Slide 37b · A framed field experiment (Ch4 opener; the Bebbo counterpart of slide 3's zoom into "Natural").
The same four-rung strip as slide 3 (fig_s03_zoom_into_natural.strip, here with Framed highlighted); Framed opens
into a box about our trial only: four rows of what is real, then the one row that keeps it from being natural.

Colour: none of the deck's two meanings applies, so ink / grey only. Real rows = grey-tinted cells; the
not-natural row = an empty cell with a dashed grey outline.

Wording and numbers, from thesis 03-bebbo/body.tex unless marked intro (00-introduction.tex):
  caregivers of 0-6-year-olds, Serbia and Bulgaria (l. 25, 41); recruited with Meta ads (l. 140);
  5,077 completed baseline, 1,894 completed endline (Attrition: Pooled table, input at l. 265; rows
  "Finished Baseline" / "Finished Endline"; intro l. 80, 84 round this to "1,900 parents");
  Bebbo is UNICEF's app, launched in 11 countries (l. 66; intro l. 84 "publicly available across 11 countries
  ... a real commodity, not a research instrument"); control = link to a basic parenting website (l. 182, 213);
  asked once, at the end of the baseline survey, to download it and use it regularly (l. 180, 193-196);
  own phone, own time, no reminders (intro l. 84); usage from app logs via tracking ids (l. 198, 202; intro l. 84
  "app logs rather than self-report"); benchmarked against users outside the study (l. 293);
  endline survey 4 weeks after baseline (l. 166); consent via chat (l. 162);
  knowing they are in a study keeps it framed, and discovery in the wild is not captured (intro l. 84).
Notes: intro l. 84 says "no prompts"; the slide does not, because treatment was asked at enrolment to use the
app regularly (l. 180, 195). "No reminders" means none from the study: the app itself can send push
notifications (l. 433)."""

from house import Fig, T
from fig_s03_zoom_into_natural import RX, SY, strip

BOX = (12, 118, 948, 448)  # x0, y0, x1, y1 of the opened box (960-unit grid, as slide 3)
LX, TX, DX = 22, 120, 334  # row label, row title, row detail (left edges)
CX0, CX1 = 106, 934  # cell extent
RH, GAP = 46, 6  # row height, gap between rows

REAL = [
    ("WHO", "Real parents",
     ["Caregivers of 0–6-year-olds in Serbia and Bulgaria, recruited with Meta ads",
      "5,077 at baseline → 1,894 at endline"]),
    ("WHAT", "The real app",
     ["Bebbo, UNICEF’s public app, live in 11 countries: not a research build",
      "Control arm: a link to a basic parenting-information website"]),
    ("HOW", "Used their own way",
     ["On their own phone, in their own time",
      "Asked once at enrolment, no reminders from us after"]),
    ("MEASURED", "Real usage",
     ["From app logs, not self-report; compared with app users outside the study",
      "Outcomes by survey at endline, 4 weeks later"]),
]
NOT = ("WHY NOT", "They know it’s a study",
       ["They consented, and the app was handed to them:",
        "how people find it in the wild is not measured"])


def row(f, y, lab, title, lines, real):
    if real:
        f.rect(CX0, y, CX1 - CX0, RH, fill=T.neu_tint, rx=6)
    else:
        f.rect(CX0, y, CX1 - CX0, RH, fill=T.bg, stroke=T.neu, sw=1.5, rx=6, extra='stroke-dasharray="5 4"')
    f.text(LX, y + 28, lab, size="tick", weight="emph", color=T.mut)
    f.text(TX, y + 28, title, size="label", weight="emph", color=T.ink)
    for i, s in enumerate(lines):
        f.text(DX, y + 19 + i * 18, s, size="tick", color=T.ink if real else T.mut)


def box(f):
    x0, y0, x1, y1 = BOX
    # zoom wedge from the Framed node to the box
    f.path(
        f"M{RX[2] - 11},{SY} L{x0},{y0} L{x1},{y0} L{RX[2] + 11},{SY} Z",
        fill=T.neu_tint,
        extra='fill-opacity="0.45"',
    )
    f.rect(x0, y0, x1 - x0, y1 - y0, fill=T.bg, stroke=T.ink, sw=2, rx=8)
    f.text(TX, y0 + 30, "What is real", size="tick", weight="emph", color=T.mut)
    y = y0 + 42
    for lab, title, lines in REAL:
        row(f, y, lab, title, lines, True)
        y += RH + GAP
    f.text(TX, y + 18, "What is not", size="tick", weight="emph", color=T.mut)
    row(f, y + 26, *NOT, False)


def build():
    f = Fig(grid=1.2)
    box(f)
    strip(f, 2)
    return f


if __name__ == "__main__":
    build().save("s37b-zoom-into-framed")
