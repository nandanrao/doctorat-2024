"""Slide 17 · Feed experiment: same circles, 1,542 people (card m01 · A · dot map).

Same zoom, projection and placement as s16 frames -b/-c, so the slide reads as "same place, campaign gone".
No campaign wash (it is over). Circles are the place (neutral tint); each dot is one person in the final feed sample:
filled ink = shown MNM ads (treated), hollow grey = no ads (control). Carries the "schematic" tag.

Data: circles and districts as in ch2map.py. Dots: 1,542 = final feed sample, data/thesis/feed_sample.yaml
(tables/bednets_careseeking_individual_extra.tex cols 7-8: 804 in CONTROL districts, 738 in campaign-TREATED districts;
the Beamer version of this script had the two swapped). Per-district counts are a PROXY: each arm's total split
proportional to the district's Jul-Sep 2020 baseline respondents (data/derived/mnm_district_n.csv, from
individual-for-balance.csv; not the feed sample), then across a district's circles by area. Individual ads / no-ads
inside each district: random ~50/50 (schematic; the real per-district split is not available). Positions: random
inside the circle, then relaxed apart (dots spill beyond small circles). Same allocation as viz-brainstorm m00feed.py.
"""
import numpy as np
import house
from house import Fig, T
import ch2map as M

FS = house.load_yaml('thesis/feed_sample.yaml')
TX = 590
ZOOM = (74.9, 18.6, 90.1, 30.8)
DOT_R = 2.0


def lr_alloc(total, w):
    w = np.asarray(w, float); q = total * w / w.sum(); base = np.floor(q).astype(int)
    base[np.argsort(-(q - base))[:total - base.sum()]] += 1
    return base


def people(P, seed=7):
    """x, y, treated for 1,542 dots (see docstring: proxy counts, schematic arms and positions)."""
    rng = np.random.default_rng(seed)
    circles, arm = M.load_circles()
    n = {r['disthash']: int(r['n_balance']) for r in house.read_csv('derived/mnm_district_n.csv', 'mnm_geography.py')}
    hs = sorted(n)
    feed = {}
    for t, tot in ((1, FS['treated_districts']), (0, FS['control_districts'])):
        g = [h for h in hs if arm[h] == t]
        feed.update(zip(g, lr_alloc(tot, [n[h] for h in g])))
    assert sum(feed.values()) == FS['total']
    X, Y, TR, AX, AY, AR = [], [], [], [], [], []
    for h in hs:
        cs = [c for c in circles if c['disthash'] == h]
        k = int(feed[h])
        per = lr_alloc(k, [c['rad'] ** 2 for c in cs])
        tr = rng.permutation(np.arange(k) < round(k / 2 + rng.uniform(-.5, .5)))
        i = 0
        for c, m in zip(cs, per):
            cx, cy = P(c['lng'], c['lat']); r = P.km(c['rad'])
            for _ in range(m):
                a = rng.uniform(0, 2 * np.pi); rr = r * np.sqrt(rng.uniform())
                X.append(cx + rr * np.cos(a)); Y.append(cy + rr * np.sin(a)); TR.append(bool(tr[i])); i += 1
                AX.append(cx); AY.append(cy); AR.append(r)
    X, Y, AX, AY, AR = map(np.array, (X, Y, AX, AY, AR))
    dmin = 2 * DOT_R + 0.9
    for _ in range(150):
        dx = X[:, None] - X[None, :]; dy = Y[:, None] - Y[None, :]
        d = np.hypot(dx, dy) + np.eye(len(X)) * 99
        ov = np.clip(dmin - d, 0, None) / d * 0.5
        X += (dx * ov).sum(1); Y += (dy * ov).sum(1)
        ex, ey = X - AX, Y - AY; de = np.hypot(ex, ey)
        out = de > AR
        X[out] -= ex[out] * 0.06; Y[out] -= ey[out] * 0.06
    return X, Y, np.array(TR), circles


def dots(X, Y, TR, r=DOT_R):
    o = []
    for x, y, t in zip(X, Y, TR):
        if t:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{T.ink}"/>')
        else:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - .55:.2f}" fill="{T.bg}" stroke="{T.neu}" stroke-width="1.1"/>')
    return ''.join(o)


def draw_map(f, P, cid, states, r=DOT_R, labels=True):
    """The feed map on Fig f: outlines, circles as places, 1,542 dots."""
    study = [s for s in states if s['properties']['statename'] in M.STUDY]
    rest = [s for s in states if s['properties']['statename'] not in M.STUDY]
    X, Y, TR, circles = people(P)
    M.clip(f, P, cid)
    f.path(M.path(rest, P), stroke=T.rule, sw=1)
    f.path(M.path(study, P), fill=T.bg, stroke=T.ink, sw=1.5)
    f.raw(''.join(M.circle_svg(c, P, fill=T.neu_tint, rmin=1.2) for c in circles if c['grp'] != 'drop'))
    f.raw(dots(X, Y, TR, r))
    f.raw('</g>')
    if labels:
        for n, lng, lat in M.STATE_LABELS:
            M.halo_text(f, *P(lng, lat), n, color=T.ink)


if __name__ == '__main__':
    states = M.load_states(0.02)
    f = Fig(grid=1.2)
    P = M.Proj(*ZOOM, 0, 0, 457)
    draw_map(f, P, 's17', states)
    f.text(TX, 70, house.fmt(FS['total']), size='big', weight='emph')
    f.text(TX, 108, 'people · Mar–Apr 2021', size='label')
    f.circle(TX + 12, 152, 7, fill=T.ink)
    f.text(TX + 30, 160, 'shown MNM ads, 2 weeks', size='tick')
    f.circle(TX + 12, 188, 6.4, fill=T.bg, stroke=T.neu, sw=1.8)
    f.text(TX + 30, 196, 'no ads', size='tick')
    f.text(TX, 256, 'Randomized person', size='label', weight='emph')
    f.text(TX, 290, 'by person, inside', size='label', weight='emph')
    f.text(TX, 324, 'the same circles.', size='label', weight='emph')
    for i, s in enumerate(('one dot = one person', 'positions schematic', 'boundaries illustrative')):
        f.text(TX, 397 + 25 * i, s, size='floor', color=T.mut, italic=True)
    f.save('s17-feed-experiment-same-circles-1-542-peopl')
