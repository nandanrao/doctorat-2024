"""Slide 19 · The survey and where we ran it (card mr1 · A · ad, chatbot, circles).

One canvas, three panels: what people saw (recruitment ad screenshot), where they answered (Messenger chatbot
screenshot), where we looked (India map with the 79 study districts' recruitment circles, REDRAWN from data instead of
the thesis raster india-targeting-surveys-only.png, which used green/red). One number under each panel.

Images (embedded as-is, base64): assets/s19-ad.jpg (= thesis figures/
ad-mobile-credit-screenshot.png), assets/s19-chatbot.png (= figures/payment-trimmed.gif, first frame).
Map: ch2map.py (cities.csv circles of the 79 analysed districts, Balrampur dropped; Esri India outline, illustrative).
Circles are drawn at true scale but with a minimum radius of 1.6 px so the smallest stay visible at India scale.
Numbers: thesis ch2 body.tex: 79 districts (Study Design), 8,253 people recruited (l. 25: 5,201 longitudinal, recruited
at baseline, + 3,052 cross-sectional, recruited after the campaign). The ad cost per survey is left off the slide.
"""
import base64, os
import house
from house import Fig, T, fmt

CD = house.load_yaml('thesis/ch2_design.yaml')
import ch2map as M

ASSETS = os.path.join(house.SLIDES, 'assets')


def image(f, name, mime, x, y, w, h):
    data = base64.b64encode(open(os.path.join(ASSETS, name), 'rb').read()).decode()
    f.raw(f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="xMidYMid meet" '
          f'href="data:{mime};base64,{data}"/>')
    f.rect(x, y, w, h, stroke=T.rule, sw=1.5)


f = Fig(grid=1.2)
TOP, IH = 46, 334
# ---------------------------------------------------------------- 1: the ad
w1 = IH * 286 / 497
x1 = 40
image(f, 's19-ad.jpg', 'image/jpeg', x1, TOP, w1, IH)
# ---------------------------------------------------------------- 2: the chatbot
x2, w2 = 300, 310
h2 = w2 * 253 / 356
image(f, 's19-chatbot.png', 'image/png', x2, TOP + (IH - h2) / 2, w2, h2)
# ---------------------------------------------------------------- 3: the circles
states = M.load_states(0.02)
circles, _ = M.load_circles()
P = M.Proj(68.0, 6.6, 97.5, 37.2, 0, TOP, IH)
P.x = 940 - P.w
x3 = P.x
f.path(M.path(states, P, 1), fill=T.neu_tint, stroke=T.bg, sw=0.8)
f.path(M.path([s for s in states if s['properties']['statename'] in M.STUDY], P, 1), stroke=T.ink, sw=1.2)
f.raw(''.join(M.circle_svg(c, P, fill=T.ink, rmin=1.6) for c in circles if c['grp'] != 'drop'))

# ---------------------------------------------------------------- headers and numbers
S = CD['samples']
for x, w, head, num, sub in [(x1, w1, 'What people saw', None, None),
                             (x2, w2, 'Where they answered', fmt(S['total']['value']), 'people recruited'),
                             (x3, P.w, 'Where we looked', str(CD['districts']['total']), 'districts')]:
    cx = x + w / 2
    f.text(cx, 28, head, size='tick', color=T.mut, anchor='mid')
    if num:
        f.text(cx, 404, num, size='label', weight='emph', anchor='mid')
        f.text(cx, 430, sub, size='tick', anchor='mid')
f.text(x2 + w2 / 2, 454, f"{fmt(S['panel']['value'])} longitudinal · {fmt(S['cross_section']['value'])} cross-sectional",
       size='floor', color=T.mut, anchor='mid')
f.save('s19-the-survey-and-where-we-ran-it')
