"""Slide 18 · (optional) Both side by side (card m01 · M00-SA A · two maps, same frame).

Left: campaign evaluation as in s16-c (faint T.chp campaign wash, treated circles solid T.chp = campaign kept,
control circles hollow = cut out). Right: feed experiment as in s17 (no wash, 1,542 person-dots, ink = ads,
hollow grey = no ads). One number and one sentence under each: the platform's side in T.chp, ours in ink.

Data: ch2map.py (circles, arms, outline) and fig_s17_feed_experiment_map.py (dots: real count, proxy per-district
allocation, schematic positions and arms). 130M reached is national (thesis ch2), the map shows three states.
"""
from house import Fig, T
import ch2map as M
from fig_s17_feed_experiment_map import draw_map, FS
import house

circles, _ = M.load_circles()
states = M.load_states(0.02)
camp = [f for f in states if f['properties']['statename'] in M.CAMPAIGN_STATES]
other = [f for f in states if f['properties']['statename'] not in M.CAMPAIGN_STATES]
study = [f for f in states if f['properties']['statename'] in M.STUDY]

BOX = (76.9, 18.8, 88.1, 30.5)
MH = 340
f = Fig(grid=1.2)

# ---------------------------------------------------------------- left: campaign evaluation
P = M.Proj(*BOX, 10, 0, MH)
M.clip(f, P, 's18l')
f.path(M.path(other, P), fill=T.neu_tint, stroke=T.bg, sw=1)
f.path(M.path(camp, P), fill=T.chp_ramp[0], stroke=T.bg, sw=1)
f.path(M.path(study, P), stroke=T.ink, sw=1.3)
f.raw(''.join(M.circle_svg(c, P, fill=T.bg, stroke=T.neu, sw=1.4, rmin=1.3) for c in circles if c['grp'] == 'C'))
f.raw(''.join(M.circle_svg(c, P, fill=T.chp, rmin=1.3) for c in circles if c['grp'] == 'T'))
f.raw('</g>')
LX = P.x + P.w + 16
f.circle(LX + 9, 104, 9, fill=T.chp)
f.text(LX + 26, 112, 'campaign', size='tick', color=T.chp, weight='emph')
f.text(LX + 26, 136, 'kept', size='tick', color=T.chp, weight='emph')
f.circle(LX + 9, 168, 9, fill=T.bg, stroke=T.neu, sw=1.8)
f.text(LX + 26, 176, 'cut out', size='tick')
f.text(10, 385, house.load_yaml('thesis/ch2_design.yaml')['campaign']['reached']['label'], size='big', weight='emph', color=T.chp)
f.text(140, 385, 'reached nationally', size='tick', color=T.mut)
f.text(10, 422, 'The platform chose who saw the ads.', size='label', weight='emph', color=T.chp)

# ---------------------------------------------------------------- right: feed experiment
R = M.Proj(*BOX, 490, 0, MH)
draw_map(f, R, 's18r', states, r=1.7, labels=False)
RX = R.x + R.w + 16
f.circle(RX + 9, 104, 6, fill=T.ink)
f.text(RX + 26, 112, 'ads', size='tick')
f.circle(RX + 9, 140, 5.4, fill=T.bg, stroke=T.neu, sw=1.6)
f.text(RX + 26, 148, 'no ads', size='tick')
f.text(490, 385, house.fmt(FS['total']), size='big', weight='emph')
f.text(590, 385, 'people', size='tick', color=T.mut)
f.text(490, 422, 'We chose who saw the ads.', size='label', weight='emph')

f.text(950, 452, 'dot positions schematic · boundaries illustrative', size='floor', color=T.mut, italic=True,
       anchor='end')
f.save('s18-optional-both-side-by-side')
