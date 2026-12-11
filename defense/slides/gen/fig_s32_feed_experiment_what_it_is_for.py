"""Slide 32 · Feed experiment: what it is for. One person's path, four screens, two pages that never meet.

1 our recruitment ad (assets/s19-ad.jpg = thesis figures/ad-mobile-credit-screenshot.png)
2 our chatbot, baseline (assets/s32-chat-baseline.png: thesis figures/payment.gif frame 36, cropped below the page
  header, which names a real person)
3 Malaria No More's ad in the same person's feed, treated half only (assets/s32-mnm-phone.jpg, cropped from thesis
  figures/mnm-phone-edited.jpg: "Malaria No More India · Sponsored")
4 our chatbot again, follow-up two weeks later (assets/s32-chat-followup.png: payment.gif frame 106)
Between 2 and 3 the only thing that crosses: a list-based Custom Audience of the treated half.
Page chips under each screen: ours (ink) vs MNM's (T.chp, the platform/campaign side).
Content: thesis ch2 body.tex §Individual-level Feed Experiment (l. 42, 527-536): randomized respondents of our
survey chatbot; Meta Custom Audience -> MNM remarketing campaign on Facebook and Instagram, two weeks; follow-up
two weeks later. The chat screenshots illustrate the bot, not the follow-up questionnaire itself (schematic).
"""
import base64, os
import house
from house import Fig, T

ASSETS = os.path.join(house.SLIDES, 'assets')
f = Fig(grid=1.2)


def image(name, mime, x, y, w, h, frame=T.rule):
    data = base64.b64encode(open(os.path.join(ASSETS, name), 'rb').read()).decode()
    f.raw(f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="xMidYMid slice" '
          f'href="data:{mime};base64,{data}"/>')
    f.rect(x, y, w, h, stroke=frame, sw=1.5)


CY = 214                     # centre line of the screens
PANELS = [  # file, mime, width, height, step, what, page
    ('s19-ad.jpg', 'image/jpeg', 150, 150 * 497 / 286, 'Sees our ad', 'and clicks', 'ours'),
    ('s32-chat-baseline.png', 'image/png', 200, 200 * 295 / 356, 'Answers our chatbot', 'baseline survey', 'ours'),
    ('s32-mnm-phone.jpg', 'image/jpeg', 194, 260, 'Sees MNM’s ads', 'in their feed, two weeks', 'mnm'),
    ('s32-chat-followup.png', 'image/png', 200, 200 * 335 / 356, 'Answers our chatbot', 'two weeks later', 'ours'),
]
GAPS = [44, 122, 44]
x = (960 - sum(p[2] for p in PANELS) - sum(GAPS)) / 2
xs = []
for i, (fn, mime, w, h, step, what, page) in enumerate(PANELS):
    cx = x + w / 2
    xs.append((x, w))
    f.text(cx, 34, f'{i + 1}  {step}', size='label', weight='emph', anchor='mid')
    f.text(cx, 60, what, size='tick', color=T.mut, anchor='mid')
    image(fn, mime, x, CY - h / 2, w, h, frame=T.chp if page == 'mnm' else T.rule)
    # page chip
    lab, fill, ink = (('Malaria No More’s page', T.chp, T.bg) if page == 'mnm' else ('our page', T.neu_tint, T.ink))
    cw = len(lab) * 7.6 + 28
    f.rect(cx - cw / 2, 362, cw, 30, fill=fill, rx=15)
    f.text(cx, 382, lab, size='tick', color=ink, anchor='mid', weight='emph' if page == 'mnm' else 'normal')
    x += w + (GAPS[i] if i < len(GAPS) else 0)

# arrows between screens
for i in range(3):
    x0 = xs[i][0] + xs[i][1] + 8
    x1 = xs[i + 1][0] - 8
    f.arrow(x0, CY, x1, CY, color=T.ink, sw=2.5)

# the list-based custom audience, on the arrow from 2 to 3
mx = (xs[1][0] + xs[1][1] + xs[2][0]) / 2
CW, CH = 52, 48
f.rect(mx - CW / 2, CY - CH / 2, CW, CH, fill=T.bg, stroke=T.ink, sw=2, rx=5)
for k in range(3):
    f.line(mx - CW / 2 + 10, CY - 12 + k * 12, mx + CW / 2 - 10, CY - 12 + k * 12, color=T.neu, sw=2.5)
f.text(mx, CY + CH / 2 + 24, 'list-based', size='tick', anchor='mid')
f.text(mx, CY + CH / 2 + 46, 'custom audience', size='tick', anchor='mid')
f.text(mx, CY - CH / 2 - 34, 'treated', size='tick', color=T.mut, anchor='mid')
f.text(mx, CY - CH / 2 - 12, 'half only', size='tick', color=T.mut, anchor='mid')

f.text(480, 440, 'Two pages that never mention each other: nothing tells them the ads and the survey are linked.',
       size='tick', color=T.mut, anchor='mid')
f.save('s32-feed-experiment-what-it-is-for')
