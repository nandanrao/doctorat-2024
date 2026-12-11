"""Slide 24 · The waves, against the ads (card mr5 · A · Waves and ad flights on one axis).
Dates:
- Campaign ads Aug 19 2020 - Jan 6 2021; endline Dec 15 - Jan 31; cross-section Jan - late Mar 2021; feed experiment
  Mar - Apr 2021 with a two-week remarketing flight: thesis body.tex (Study Timeline, Survey Samples, Ad recall,
  Feed experiment).
- Panel baseline and the 8 short waves: launch date of each form = first response in
  malaria-no-more/analysis/analysis/data/final/responses/malaria-no-more.csv (UTC): baseline Jul 23,
  waves Aug 9, Aug 27, Sep 15, Oct 2, Oct 19, Nov 5, Nov 22, Dec 9; endline Dec 15. Baseline drawn to Aug 31
  (the panel's analysis window starts Sep 1). Cross-section start Jan 6 = first response of extrabasehin
  (data/final/responses/MNM.csv).
- The position of the feed experiment's two-week flight inside Mar - Apr is NOT in the thesis or the data
  (recruitment and follow-up dates overlap); it is drawn mid-March and tagged as approximate on the slide."""
import datetime as dt
import house
from house import Fig, T, fmt

D = dt.date
CD = house.load_yaml('thesis/ch2_design.yaml')
WD = {(r['source'], r['wave_or_form']): D.fromisoformat(r['first_response'])
      for r in house.read_csv('derived/mnm_wave_dates.csv', 'mnm_districts.py')}
WAVES = [WD[('panel', f'wave {i}')] for i in range(1, 9)]
BASE, END = WD[('panel', 'wave 0')], WD[('panel', 'wave 9')]
XS0 = WD[('cross-section', 'extrabasehin')]
C0, C1 = CD['campaign']['start'], CD['campaign']['end']
NS = CD['samples']
d0, d1 = D(2020, 7, 1), D(2021, 5, 1)
f = Fig(grid=1.2)
L, R = 250, 945
X = lambda d: L + (R - L) * (d - d0).days / (d1 - d0).days
H = 34


def bar(y, a, b, c, txt=''):
    f.rect(X(a), y - H / 2, X(b) - X(a), H, fill=c, rx=3)
    if txt:
        f.text((X(a) + X(b)) / 2, y + 8, txt, size='tick', weight='emph', color=T.white, anchor='mid')


def label(y, t, sub):
    f.text(L - 22, y + 2, t, size='label', weight='emph', anchor='end')
    f.text(L - 22, y + 26, sub, size='tick', color=T.mut, anchor='end')


# month grid
m = d0
while m < d1:
    nx = D(m.year + (m.month == 12), m.month % 12 + 1, 1)
    f.line(X(m), 40, X(m), 392, color=T.rule, sw=1)
    f.text((X(m) + X(nx)) / 2, 420, m.strftime('%b'), size='tick', color=T.mut, anchor='mid')
    m = nx
f.line(X(d1), 40, X(d1), 392, color=T.rule, sw=1)
f.text(X(D(2020, 7, 1)) + 2, 450, '2020', size='floor', color=T.mut)
f.text(X(D(2021, 1, 1)) + 2, 450, '2021', size='floor', color=T.mut)

Y = {'ads': 72, 'panel': 168, 'xs': 262, 'feed': 350}
label(Y['ads'], 'Campaign ads', f"{CD['districts']['treated']} districts")
bar(Y['ads'], C0, C1, T.chp, f"{C0:%b} {C0.day} – {C1:%b} {C1.day}")

label(Y['panel'], 'Panel', f"N = {fmt(NS['panel']['value'])}")
y = Y['panel']
f.line(X(BASE), y, X(D(2021, 1, 31)), y, color=T.ink, sw=2.5)
bar(y, BASE, D(2020, 8, 31), T.ink)
bar(y, END, D(2021, 1, 31), T.ink)
for w in WAVES:
    f.circle(X(w), y, 8, fill=T.ink, stroke=T.bg, sw=2.5)
f.text(X(D(2020, 8, 10)), y - 28, 'baseline', size='tick', color=T.mut, anchor='mid')
f.text(X(D(2020, 10, 24)), y - 28, '8 waves, every 17 days', size='tick', color=T.mut, anchor='mid')
f.text(X(D(2021, 1, 8)), y - 28, 'endline', size='tick', color=T.mut, anchor='mid')

label(Y['xs'], 'Cross-section', f"N = {fmt(NS['cross_section']['value'])}")
bar(Y['xs'], XS0, D(2021, 3, 31), T.ink, 'one survey')

label(Y['feed'], 'Feed experiment', f"N = {fmt(NS['feed']['value'])}")
y = Y['feed']
f.rect(X(D(2021, 3, 1)), y - H / 2, X(D(2021, 4, 30)) - X(D(2021, 3, 1)), H, fill=T.ink, rx=3)
f.rect(X(D(2021, 3, 14)), y - H / 2 + 4, X(D(2021, 3, 28)) - X(D(2021, 3, 14)), H - 8, fill=T.chp)
f.text(X(D(2021, 3, 1)) - 14, y - 2, '2 wks of ads', size='tick', weight='emph', color=T.chp, anchor='end')
f.text(X(D(2021, 3, 1)) - 14, y + 20, 'position approx.', size='floor', color=T.mut, anchor='end')
f.save('s24-the-waves-against-the-ads')
