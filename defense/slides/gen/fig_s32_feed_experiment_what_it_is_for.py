"""Slide 32 · Feed experiment: what it is for (card m7 · BC, phone + firewall + three goals, merged into one figure).
Schematic. Content: thesis ch2 body.tex §Individual-level Feed Experiment (l. 527-536): respondents of our survey
chatbot are randomized; an anonymous Custom Audience goes to Malaria No More, which runs its own best ads from its own
page in real feeds for two weeks; participants never learn the ads were linked to the survey.
Replaces the stopgap pair s32-...-a (phone) / -b (firewall): one figure, -a only; delete -b from the frame."""
from house import Fig, T

f = Fig(grid=1.2)
FW = 330                                   # the firewall
PX_C = 712 + 118                           # phone centre
# ---- column heads
f.text(20, 30, 'Research side', size='tick', weight='emph', color=T.mut)
f.text(FW + 30, 30, 'NGO side', size='tick', weight='emph', color=T.mut)
f.text(PX_C, 30, 'The feed', size='tick', weight='emph', color=T.mut, anchor='mid')
f.line(FW, 14, FW, 300, color=T.ink, sw=2.5, dash='9 7')

# ---- research side: chatbot, randomize
f.rect(20, 52, 250, 92, fill=T.bg, stroke=T.ink, sw=2.5, rx=8)
f.text(145, 92, 'Survey chatbot', size='label', weight='emph', anchor='mid')
f.text(145, 124, 'randomize respondents', size='tick', color=T.mut, anchor='mid')

# ---- NGO side
f.rect(FW + 30, 52, 260, 92, fill=T.bg, stroke=T.ink, sw=2.5, rx=8)
f.text(FW + 160, 92, 'Malaria No More', size='label', weight='emph', anchor='mid')
f.text(FW + 160, 124, 'own page, best ads', size='tick', color=T.mut, anchor='mid')

# ---- the only thing that crosses: an anonymous list (treated half)
f.arrow(270, 98, FW + 26, 98, sw=3)
f.text(FW - 6, 180, 'anonymous', size='tick', anchor='end', color=T.mut)
f.text(FW - 6, 204, 'list of treated', size='tick', anchor='end', color=T.mut)
f.line(FW - 30, 162, FW - 6, 106, color=T.mut, sw=1.5)

# ---- phone with feed
PX, PY, PW, PH = 712, 44, 236, 300
f.rect(PX, PY, PW, PH, fill=T.bg, stroke=T.ink, sw=3, rx=22)
cards = [('friend\'s post', None), ('Malaria No More', 'ad'), ('shop · Sponsored', None), ('friend\'s post', None)]
cy = PY + 22
for lab, kind in cards:
    h = 74 if kind else 52
    if kind:
        f.rect(PX + 14, cy, PW - 28, h, fill=T.ink, rx=6)
        f.text(PX + PW / 2, cy + 31, lab, size='tick', weight='emph', color=T.bg, anchor='mid')
        f.text(PX + PW / 2, cy + 57, 'Sponsored', size='floor', color=T.bg, anchor='mid')
    else:
        f.rect(PX + 14, cy, PW - 28, h, fill=T.neu_tint, rx=6)
        f.text(PX + PW / 2, cy + 33, lab, size='floor', color=T.mut, anchor='mid')
    cy += h + 10
ad_y = PY + 22 + 52 + 10 + 37
f.arrow(FW + 290, 98, PX + 12, ad_y, sw=3)
f.text(FW + 160, 180, 'real auction,', size='tick', color=T.mut, anchor='mid')
f.text(FW + 160, 204, 'among other ads', size='tick', color=T.mut, anchor='mid')

# ---- the survey reaches the same person on a separate channel
f.path(f'M145,144 L145,300 Q145,320 165,320 L{PX - 10},320', stroke=T.neu, sw=3, extra='stroke-dasharray="2 7"')
f.arrow(PX - 30, 320, PX - 4, 320, color=T.neu, sw=3)
f.text(165, 310, 'survey chat (Messenger)', size='tick', color=T.mut)

# ---- the three goals, under the part of the picture that delivers each
for x, l1, l2 in [(145, 'We choose', 'who is treated'), (FW + 135, 'Participants never', 'see the link'),
                  (PX_C, 'A real ad in', 'a real feed')]:
    f.text(x, 392, l1, size='label', weight='emph', anchor='mid')
    f.text(x, 424, l2, size='label', weight='emph', anchor='mid')
f.tag_schematic()
f.save('s32-feed-experiment-what-it-is-for')
