"""Slide 38 · The encouragement design (card b1 · B1-G · two arms + Ns + recruitment).
Numbers: thesis/chapters/03-bebbo/body.tex l.140, l.180-186, l.198; Attrition: Pooled table
(5,077 completed baseline, 1,894 completed endline; pooled counts before the 9-week exclusion), as in
viz-brainstorm/gen/b1new.py. Schematic timeline (not to scale).
Colour: encouraged arm = ink, control arm = grey (the deck's treated = ink / control = grey rule); the arms are
neither SES groups nor the platform, so no semantic hue (the brainstorm's slate lane is dropped).
Cut to notes: "app use logged via tracking link" / "website use not observed", the follow-up wave."""
from house import Fig, T

f = Fig(grid=1.2)
XB, XE, XR = 280, 760, 304          # baseline, endline, randomisation
YA = 342                            # time axis
L1, L2, LH = 120, 228, 56           # lane tops, lane height

f.raw('<defs>'
      f'<linearGradient id="s38t" x1="{XB + 48}" x2="950" y1="0" y2="0" gradientUnits="userSpaceOnUse">'
      f'<stop offset="0" stop-color="{T.ink}"/><stop offset="{(XE - XB - 48) / (950 - XB - 48):.3f}" stop-color="{T.ink}"/>'
      f'<stop offset="1" stop-color="{T.ink}" stop-opacity="0"/></linearGradient>'
      f'<linearGradient id="s38c" x1="{XB + 48}" x2="950" y1="0" y2="0" gradientUnits="userSpaceOnUse">'
      f'<stop offset="0" stop-color="{T.neu_tint}"/><stop offset="{(XE - XB - 48) / (950 - XB - 48):.3f}" stop-color="{T.neu_tint}"/>'
      f'<stop offset="1" stop-color="{T.neu_tint}" stop-opacity="0"/></linearGradient></defs>')

# recruitment box
f.rect(24, L1, 200, L2 + LH - L1, fill=T.neu_tint, rx=6)
f.text(42, L1 + 44, 'Meta ads', size='label', weight='emph')
f.text(42, L1 + 76, '→ chatbot survey', size='tick', color=T.mut)
f.text(42, L1 + 124, 'parents of a', size='tick', color=T.mut)
f.text(42, L1 + 150, 'child aged 0–6', size='tick', color=T.mut)

# guides from the survey headers down to the axis
for x, lab in ((XB, 'Baseline'), (XE, 'Endline')):
    f.text(x, 34, lab, size='label', weight='emph', anchor='mid')
    f.line(x, 46, x, YA, color=T.rule, sw=1.5, dash='5 5')

# the two arms
f.rect(XB + 48, L1, 950 - XB - 48, LH, fill='url(#s38t)', rx=4)
f.text(XB + 64, L1 + LH / 2 + 9, 'Invited to download Bebbo', size='label', weight='emph', color=T.bg)
f.text(XB + 48, L1 - 10, 'Encouraged', size='tick', weight='emph')
f.rect(XB + 48, L2, 950 - XB - 48, LH, fill='url(#s38c)', rx=4)
f.text(XB + 64, L2 + LH / 2 + 9, 'Link to a parenting website', size='label')
f.text(XB + 48, L2 - 10, 'Control: treatment as usual', size='tick', weight='emph', color=T.mut)

# randomisation node
ym = (L1 + LH + L2) / 2
f.line(XR, L1 + LH / 2, XR, L2 + LH / 2, color=T.ink, sw=2.5)
f.line(XR, L1 + LH / 2, XB + 48, L1 + LH / 2, color=T.ink, sw=2.5)
f.line(XR, L2 + LH / 2, XB + 48, L2 + LH / 2, color=T.ink, sw=2.5)
f.circle(XR, ym, 17, fill=T.ink)
f.text(XR, ym + 8, 'R', size='tick', weight='emph', color=T.bg, anchor='mid')

# time axis with the completed-survey counts
f.arrow(24, YA, 945, YA, color=T.ink, sw=3, head=16)
for x, n in ((XB, '5,077'), (XE, '1,894')):
    f.line(x, YA - 12, x, YA + 12, color=T.ink, sw=3)
    f.text(x, YA + 50, n, size='big', weight='emph', anchor='mid')
    f.text(x, YA + 78, 'completed', size='tick', color=T.mut, anchor='mid')
f.text((XB + XE) / 2, YA + 50, '4+ weeks', size='label', color=T.mut, anchor='mid')
f.text(42, YA + 50, 'Recruit', size='label', color=T.mut)
f.tag_schematic()
f.save('s38-the-encouragement-design')
