"""Slide 16 · Campaign evaluation: three clicks (card m01 · B · three-frame build).

Three overlay frames, each filling the canvas:
  -a  India: the 22 campaign states as a terracotta (T.chp family) area with the control circles as holes + 130M reached.
  -b  Zoom to the three study states, legacy look: campaign everywhere, control circles cut out as holes.
  -c  Same zoom: the campaign outside the circles fades to a faint wash; treated circles keep the campaign
      (solid T.chp), control circles are hollow holes (T.neu ring). "We compare only inside the circles."
Colour: the campaign is what the platform did, so it is T.chp throughout; treated circles are the campaign
showing through (same hue, full strength), control is the absence of it (hollow, grey). Filled vs hollow keeps
the two arms apart without relying on hue.

Data: see ch2map.py (cities.csv circles, individual-for-balance.csv arm per cluster, Balrampur dropped -> 39/40;
Esri India state outline, illustrative). 130M, 22 states, 3.6 impressions per user, Aug 2020 - Jan 2021:
thesis ch2 introduction / campaign section. Same projection and placement for -b and -c so the overlay is seamless.
"""
import house
from house import Fig, T
import ch2map as M

CD = house.load_yaml('thesis/ch2_design.yaml')['campaign']

circles, _ = M.load_circles()
states = M.load_states(0.02)
camp = [f for f in states if f['properties']['statename'] in M.CAMPAIGN_STATES]
other = [f for f in states if f['properties']['statename'] not in M.CAMPAIGN_STATES]
study = [f for f in states if f['properties']['statename'] in M.STUDY]
Tc = [c for c in circles if c['grp'] == 'T']
Cc = [c for c in circles if c['grp'] == 'C']

WASH = T.chp_ramp[2]      # the campaign as an area (frames a, b)
FADE = T.chp_ramp[0]      # the campaign outside the circles once it is not the point (frame c)
TX = 590                  # text column
ZOOM = (74.9, 18.6, 90.1, 30.8)


def zoom_proj():
    return M.Proj(*ZOOM, 0, 0, 457)


def base(f, P, cid, wash):
    M.clip(f, P, cid)
    f.path(M.path(other, P), fill=T.neu_tint, stroke=T.bg, sw=1)
    f.path(M.path(camp, P), fill=wash, stroke=T.bg, sw=1)
    f.path(M.path(study, P), stroke=T.ink, sw=1.5)


def note(f, s='boundaries illustrative · circles to scale'):
    f.text(TX, 447, s, size='floor', color=T.mut, italic=True)


# ---------------------------------------------------------------- a: the campaign at scale
def frame_a():
    f = Fig(grid=1.2)
    P = M.Proj(68.0, 6.6, 97.5, 37.2, 60, 6, 445)
    M.clip(f, P, 's16a')
    f.path(M.path(other, P, 1), fill=T.neu_tint, stroke=T.bg, sw=0.8)
    f.path(M.path(camp, P, 1), fill=WASH, stroke=T.bg, sw=0.8)
    f.raw(''.join(M.circle_svg(c, P, fill=T.bg) for c in Cc))   # the holes, as in -b
    f.raw('</g>')
    # where the next click zooms to
    x0, y0 = P(ZOOM[0], ZOOM[3]); x1, y1 = P(ZOOM[2], ZOOM[1])
    f.rect(x0, y0, x1 - x0, y1 - y0, stroke=T.ink, sw=2, extra='stroke-dasharray="6 4"')
    f.text(TX, 150, CD['reached']['label'], size='big', weight='emph', color=T.chp)
    f.text(TX, 190, 'people reached', size='label')
    f.text(TX, 240, f"{CD['states']['value']} states", size='tick', color=T.mut)
    f.text(TX, 270, f"{CD['start']:%b %Y} – {CD['end']:%b %Y}", size='tick', color=T.mut)
    f.text(TX, 300, f"{CD['impressions_per_user']['value']} impressions per person", size='tick', color=T.mut)
    note(f, 'boundaries illustrative')
    f.save('s16-campaign-evaluation-three-clicks-a')


# ---------------------------------------------------------------- b: zoom, legacy look
def frame_b():
    f = Fig(grid=1.2)
    P = zoom_proj()
    base(f, P, 's16b', WASH)
    f.raw(''.join(M.circle_svg(c, P, fill=T.bg) for c in Cc))
    f.raw('</g>')
    for n, lng, lat in M.STATE_LABELS:
        M.halo_text(f, *P(lng, lat), n, color=T.ink)
    f.text(TX, 150, 'Three study states', size='label', weight='emph')
    f.circle(TX + 12, 196, 11, fill=T.bg, stroke=T.neu, sw=2)
    f.text(TX + 34, 204, 'holes: control circles', size='tick')
    f.text(TX + 34, 232, 'cut out of the campaign', size='tick')
    note(f)
    f.save('s16-campaign-evaluation-three-clicks-b')


# ---------------------------------------------------------------- c: what we compare
def frame_c():
    f = Fig(grid=1.2)
    P = zoom_proj()
    base(f, P, 's16c', FADE)
    f.raw(''.join(M.circle_svg(c, P, fill=T.bg, stroke=T.neu, sw=1.6, rmin=1.4) for c in Cc))
    f.raw(''.join(M.circle_svg(c, P, fill=T.chp, rmin=1.4) for c in Tc))
    f.raw('</g>')
    for n, lng, lat in M.STATE_LABELS:
        M.halo_text(f, *P(lng, lat), n, color=T.ink)
    f.circle(TX + 12, 141, 11, fill=T.chp)
    f.text(TX + 34, 149, '39 districts: campaign kept', size='tick', weight='emph', color=T.chp)
    f.circle(TX + 12, 181, 11, fill=T.bg, stroke=T.neu, sw=2)
    f.text(TX + 34, 189, '40 districts: cut out', size='tick')
    f.text(TX, 262, 'We compare only', size='label', weight='emph')
    f.text(TX, 296, 'inside the circles.', size='label', weight='emph')
    f.text(TX, 336, 'The rest is the campaign,', size='tick', color=T.mut)
    f.text(TX, 364, 'not the study.', size='tick', color=T.mut)
    note(f)
    f.save('s16-campaign-evaluation-three-clicks-c')


frame_a(); frame_b(); frame_c()
