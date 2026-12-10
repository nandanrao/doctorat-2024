"""B3 new options: Bebbo raw baseline -> endline data (priming / time + ceiling).

Writes gen/b3new.fragment.html (cards only; does NOT touch index.html) and
gen/preview/b3new.html (fragment wrapped with index.html's <style>, for screenshots).
Data: ../../data/bebbo/pre_post_means*.csv (made by data/bebbo/pre_post_means.py).
Re-runnable. Run from defense/viz-brainstorm/:  python3 gen/b3new.py
"""
import csv, math, os, re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', '..', 'data', 'bebbo')
M = list(csv.DictReader(open(os.path.join(D, 'pre_post_means.csv'))))
C = list(csv.DictReader(open(os.path.join(D, 'pre_post_means_change.csv'))))
DI = list(csv.DictReader(open(os.path.join(D, 'pre_post_means_dist.csv'))))

def f(r, k): return float(r[k])
mean = {(r['outcome'], r['group'], int(r['wave'])): r for r in M}
chg = {(r['outcome'], r['group']): r for r in C}
dist = defaultdict(list)
for r in DI: dist[(r['outcome'], r['group'], int(r['wave']))].append((float(r['value']), float(r['share'])))

OUT = ['health_knw', 'dev_knw_recog', 'confidence', 'attitude', 'was_breastfed', 'practices_24', 'practices_agree', 'practices_hostility']
LAB = {'health_knw': 'Vaccine knowledge', 'dev_knw_recog': 'Child dev. knowledge', 'confidence': 'Parenting confidence',
       'attitude': 'Rejects phys. punishment', 'was_breastfed': 'Breastfed (24h)', 'practices_24': 'Activities past 24h',
       'practices_agree': 'Positive practices', 'practices_hostility': 'Non-hostile practices'}
UNIT = {'health_knw': '% “I know the next vaccine”', 'dev_knw_recog': '% of 4 “I know how to…” items', 'confidence': 'mean, 1–4',
        'attitude': '1–4, 4 = reject fully', 'was_breastfed': '% yes', 'practices_24': 'of 6 activities',
        'practices_agree': 'mean, 1–4', 'practices_hostility': '1–4, 4 = least hostile'}
PCT = {'health_knw', 'dev_knw_recog', 'was_breastfed'}
G = ['control', 'treated-low-takeup', 'treated-high-takeup']
GC = {'control': 'var(--ink)', 'treated-low-takeup': 'var(--tgt)', 'treated-high-takeup': 'var(--chp)'}
GT = {'control': '', 'treated-low-takeup': 'tb', 'treated-high-takeup': 'to'}
GL = {'control': 'Control', 'treated-low-takeup': 'Encouraged, app ≤3 days', 'treated-high-takeup': 'Encouraged, app 4+ days'}
NG = {g: int(mean[('dev_knw_recog', g, 0)]['n']) for g in G}  # people in the endline sample

def rng(o):
    r = mean[(o, 'control', 0)]; return f(r, 'scale_min'), f(r, 'scale_max')
def fmt(o, v):
    return f'{v*100:.0f}%' if o in PCT else (f'{v:.1f}' if o == 'practices_24' else f'{v:.2f}')
def pomp(o, v):
    lo, hi = rng(o); return 100 * (v - lo) / (hi - lo)
def t(x, y, s, cls='', extra=''):
    c = f' class="{cls}"' if cls else ''
    return f'<text x="{x:.1f}" y="{y:.1f}"{c}{extra}>{s}</text>'
def ln(x1, y1, x2, y2, style, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"{c} style="{style}"/>'
def dot(x, y, col, r=4.5, hollow=False):
    if hollow: return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" class="fc" style="stroke:{col};stroke-width:2"/>'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" style="fill:{col}"/>'
def svg(w, h, label, body):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}">' + ''.join(body) + '</svg>'
def legend(x, y, gs=G, ns=True, gap=24):
    out = []
    for g in gs:
        lab = GL[g] + (f' (n={NG[g]:,})' if ns else '')
        out.append(ln(x, y - 4, x + 18, y - 4, f'stroke:{GC[g]};stroke-width:{3 if g != "treated-high-takeup" else 2}'))
        out.append(dot(x + 18, y - 4, GC[g], 3.5))
        out.append(t(x + 26, y, lab, 's13 ' + GT[g]))
        x += 26 + len(lab) * 7.0 + gap
    return out
def nice_lo(o, groups=G, pad=0.0):
    lo, hi = rng(o)
    m = min(max(lo, f(mean[(o, g, w)], 'lower_raw')) for g in groups for w in (0, 1))
    step = 0.1 if o in PCT else (0.5 if o == 'practices_24' else 0.25)
    v = math.floor((m - pad) / step + 1e-9) * step
    return max(lo, v)

def tick_step(o, ylo, yhi):
    r = yhi - ylo
    if o in PCT: return 0.1 if r <= 0.41 else 0.2
    if o == 'practices_24': return 0.5 if r <= 2.01 else 1.0
    return 0.25 if r <= 0.76 else 0.5

def slope_panel(o, x, y, w, h, groups=G, big=False, ticks=3, show_ci=True, end_labels=False, title=True):
    """Natural-scale slope panel. x,y = top-left of plot area."""
    lo_s, hi_s = rng(o); yhi = hi_s; ylo = nice_lo(o, groups)
    st = tick_step(o, ylo, yhi); ylo = max(lo_s, yhi - math.ceil((yhi - ylo) / st - 1e-9) * st)
    Y = lambda v: y + h - (min(max(v, lo_s), hi_s) - ylo) / (yhi - ylo) * h
    xb, xe = x + w * 0.22, x + w * 0.78
    out = []
    fs = 's13' if not big else ''
    if title:
        out.append(t(x, y - 26 if big else y - 22, LAB[o], 'b' + ('' if big else ' s13'), ' style="font-size:17px"' if big else ''))
        out.append(t(x, y - 9, UNIT[o], 'tm s12'))
    # axis ticks
    nt = int(round((yhi - ylo) / st))
    for k in range(nt + 1):
        v = ylo + st * k
        out.append(ln(x, Y(v), x + w, Y(v), 'stroke-width:1', 'sm grid'))
        out.append(t(x - 5, Y(v) + 4, fmt(o, v), 'end tm s12'))
    out.append(ln(x, Y(yhi), x + w, Y(yhi), 'stroke-width:1.5;stroke-dasharray:5 4', 'sk'))
    if big: out.append(t(x + w, Y(yhi) - 5, 'max', 'end tm s12'))
    out.append(t(xb, y + h + 16, 'baseline', 'mid tm s12'))
    out.append(t(xe, y + h + 16, 'endline', 'mid tm s12'))
    dodge = {'control': -6, 'treated-low-takeup': 0, 'treated-high-takeup': 6} if show_ci else {g: 0 for g in G}
    for g in groups:
        a, b = mean[(o, g, 0)], mean[(o, g, 1)]
        col = GC[g]; hi_ = g == 'treated-high-takeup'
        dx = dodge[g]
        if show_ci:
            for xx, r in ((xb + dx, a), (xe + dx, b)):
                out.append(ln(xx, Y(f(r, 'lower_raw')), xx, Y(f(r, 'upper_raw')), f'stroke:{col};stroke-width:{1.2 if hi_ else 2};stroke-opacity:{0.55 if hi_ else 0.8}'))
        out.append(ln(xb + dx, Y(f(a, 'mean_raw')), xe + dx, Y(f(b, 'mean_raw')), f'stroke:{col};stroke-width:{2 if hi_ else 3}' + (';stroke-dasharray:4 3' if hi_ else '')))
        out.append(dot(xb + dx, Y(f(a, 'mean_raw')), col, 4 if not big else 5))
        out.append(dot(xe + dx, Y(f(b, 'mean_raw')), col, 4 if not big else 5))
    return out, Y, xb, xe

cards = []
def card(fig, title, what, why, source, effort, wide=True, rec=False, cid=''):
    cl = 'card' + (' wide' if wide else '') + (' rec' if rec else '') + ' b3new'
    cards.append(f'<article class="{cl}" id="{cid}"><div class="fig">{fig}</div><h4>{title}</h4><p>{what}</p><p class="why">{why}</p><dl><dt>Source</dt><dd>{source}</dd><dt>Effort</dt><dd>{effort}</dd></dl></article>')

SRC = 'defense/data/bebbo/pre_post_means.csv (Python port of bebbo/code/pre_post.R; matches the paper\'s Figs E5–E7)'
FOOT = 'Pooled Serbia + Bulgaria, people who answered the endline. Bars = 95% CI.'

# ---------------------------------------------------------------- A: slope small multiples, natural scale
b = [t(24, 30, 'Between baseline and endline, all three groups moved', 'b', ' style="font-size:20px"'),
     t(24, 50, 'Mean per group, natural units. Dashed top line in each panel = highest possible score (the ceiling).', 'tm s13')]
b += legend(24, 76)
PW, PH = 168, 128
for i, o in enumerate(OUT):
    cx, cy = 70 + (i % 4) * 228, 138 + (i // 4) * 210
    p, *_ = slope_panel(o, cx, cy, PW, PH)
    b += p
b.append(t(24, 528, FOOT + ' Vaccine, breastfed: parents of 0–2-year-olds (n≈430/440/20). Axes do not start at 0.', 'tm s12'))
card(svg(960, 540, 'slope chart small multiples', b),
     'B3-A · Slope chart, 8 outcomes, natural units <span class="pill">New</span>',
     'Each outcome gets a baseline→endline slope per group, with the dashed top line at the maximum score. Knowledge, confidence and activities rise in the control group too. Attitude to punishment and the practice scales hardly move.',
     'The most direct “show the data” version. Natural units make the ceiling literal: control parents’ child-development knowledge goes from 88% to 92% of items. At slide size the 8 panels are small; use it as the backup or appendix version of B3-E. The orange group has n=29 (n=20 on the 0–2 items), so its whiskers are wide; it is dashed so it reads as secondary.',
     SRC, 'done', cid='b3new-a')

# ---------------------------------------------------------------- B: paper layout redrawn (normalized, groups dodged)
b = [t(24, 30, 'The paper’s pre/post figure, redrawn: one axis per outcome, groups side by side', 'b', ' style="font-size:20px"'),
     t(24, 50, 'Paper’s scale: 0 = control-group baseline mean; units = control-baseline SD.', 'tm s13')]
b += legend(24, 76)
for i, o in enumerate(OUT):
    x0, y0, w, h = 66 + (i % 4) * 228, 128 + (i // 4) * 206, 180, 140
    vals = [f(mean[(o, g, wv)], k) for g in G for wv in (0, 1) for k in ('lower_norm', 'upper_norm')]
    lo, hi = min(vals), max(vals)
    lo, hi = min(lo, -0.25), max(hi, 0.25)
    step = 0.25 if hi - lo < 1.3 else 0.5
    import math
    lo, hi = math.floor(lo / step) * step, math.ceil(hi / step) * step
    Y = lambda v, lo=lo, hi=hi, y0=y0, h=h: y0 + h - (v - lo) / (hi - lo) * h
    b.append(t(x0, y0 - 10, LAB[o], 'b s13'))
    v = lo
    while v <= hi + 1e-9:
        b.append(ln(x0, Y(v), x0 + w, Y(v), 'stroke-width:1', 'sm grid' if abs(v) > 1e-9 else 'sk'))
        b.append(t(x0 - 5, Y(v) + 4, f'{v:+.2f}'.replace('+0.00', '0').replace('-', '−'), 'end tm s12'))
        v += step
    for j, g in enumerate(G):
        gx = x0 + 14 + j * 60
        a, e = mean[(o, g, 0)], mean[(o, g, 1)]
        col = GC[g]
        for xx, r in ((gx, a), (gx + 30, e)):
            b.append(ln(xx, Y(f(r, 'lower_norm')), xx, Y(f(r, 'upper_norm')), f'stroke:{col};stroke-width:1.6'))
            b.append(ln(xx - 4, Y(f(r, 'lower_norm')), xx + 4, Y(f(r, 'lower_norm')), f'stroke:{col};stroke-width:1.6'))
            b.append(ln(xx - 4, Y(f(r, 'upper_norm')), xx + 4, Y(f(r, 'upper_norm')), f'stroke:{col};stroke-width:1.6'))
        b.append(ln(gx, Y(f(a, 'mean_norm')), gx + 30, Y(f(e, 'mean_norm')), f'stroke:{col};stroke-width:2.5'))
        b.append(dot(gx, Y(f(a, 'mean_norm')), col, 3.8, hollow=True))
        b.append(dot(gx + 30, Y(f(e, 'mean_norm')), col, 3.8))
    b.append(t(x0 + w / 2, y0 + h + 15, '○ baseline   ● endline', 'mid tm s12'))
b.append(t(24, 528, FOOT + ' Y-axis range differs by outcome (fit to the CIs); the 0 line is the control baseline.', 'tm s12'))
card(svg(960, 540, 'paper pre post redrawn', b),
     'B3-B · The paper’s figure, redrawn in house style <span class="pill">New</span>',
     'Same numbers as Figures E5–E7: each outcome is one panel with one y-axis, and the three groups sit side by side, each with a baseline○→endline● segment. No grey background, no 24 facets.',
     'Use it if the committee knows the paper figure: it is recognisably the same chart. The normalized scale hides the ceiling, so it shows priming/time but not the ceiling, and it needs a spoken note that 0 = control baseline. The orange group’s whiskers dominate several panels (n=29).',
     SRC, 'done', cid='b3new-b')

# ---------------------------------------------------------------- C: change only
b = [t(24, 30, 'How much did each group move? About the same, except where n is tiny', 'b', ' style="font-size:20px"'),
     t(24, 50, 'Within-person change, endline − baseline, in control-baseline SDs (people who answered the item in both waves).', 'tm s13')]
b += legend(24, 76)
X0, X1, lo, hi = 250, 900, -0.6, 0.8
X = lambda v: X0 + (min(max(v, lo), hi) - lo) / (hi - lo) * (X1 - X0)
top, rh = 108, 46
for k in range(-6, 9, 2):
    v = k / 10
    b.append(ln(X(v), top - 6, X(v), top + rh * 8 - 6, 'stroke-width:1', 'sm grid' if k else 'sk'))
    b.append(t(X(v), top + rh * 8 + 12, f'{v:+.1f}'.replace('+0.0', '0').replace('-', '−'), 'mid tm s12'))
b.append(t(X(0) + 6, top + rh * 8 + 30, 'no change', 'tm s12'))
b.append(t(X(0.8), top + rh * 8 + 30, 'rose →', 'end tm s12'))
b.append(t(X(-0.6), top + rh * 8 + 30, '← fell', 'tm s12'))
for i, o in enumerate(OUT):
    yc = top + i * rh + 14
    sd = f(mean[(o, 'control', 0)], 'norm_sd')
    b.append(t(24, yc + 4, LAB[o], 's13'))
    if i % 2 == 0: b.insert(3, f'<rect x="20" y="{yc - 21:.1f}" width="900" height="{rh}" class="fgs" style="opacity:.45"/>')
    for j, g in enumerate(G):
        r = chg[(o, g)]; yy = yc - 10 + j * 10
        m, l, u = f(r, 'change_raw') / sd, f(r, 'change_lower') / sd, f(r, 'change_upper') / sd
        hi_ = g == 'treated-high-takeup'
        b.append(ln(X(l), yy, X(u), yy, f'stroke:{GC[g]};stroke-width:{1.4 if hi_ else 2.4};stroke-opacity:{0.6 if hi_ else 1}'))
        if u > hi: b.append(t(X(hi) + 3, yy + 4, '›', 'to s12'))
        if l < lo: b.append(t(X(lo) - 8, yy + 4, '‹', 'to s12'))
        b.append(dot(X(m), yy, GC[g], 3.6, hollow=hi_))
    cm = f(chg[(o, 'control')], 'change_raw') / sd
    b.append(t(X1 + 50, yc + 4, f'{cm:+.2f}'.replace('-', '−'), 'end s12 b'))
b.append(t(X1 + 50, top - 12, 'control', 'end tm s12'))
b.append(t(24, 528, 'Pooled Serbia + Bulgaria. Lines = 95% CI; orange CIs that run off the axis are marked ‹ ›. Attitude/practices scored so that higher = better.', 'tm s12'))
card(svg(960, 540, 'change per group', b),
     'B3-C · Change only: how far each group moved <span class="pill">New</span>',
     'One row per outcome; three dots for how much each group changed from baseline to endline. Control (black) and low-use (blue) lie almost on top of each other for every outcome. The column at right is the control group’s own change.',
     'Makes the ITT logic visible: the effect is the gap between the dots, and the gap is near zero. It hides levels, so it does not show the ceiling; pair it with B3-D or B3-F. It uses within-person change rather than the paper’s cross-sectional means, so the numbers differ slightly from Figs E5–E7. The two places where groups differ (activities: blue rose more; attitude: control fell) are the two the thesis discusses.',
     'defense/data/bebbo/pre_post_means_change.csv', 'done', cid='b3new-c')

# ---------------------------------------------------------------- D: ceiling view (distributions)
b = [t(24, 30, 'Most parents were already at the top of the scale before the app', 'b', ' style="font-size:20px"'),
     t(24, 50, 'Distribution of scores, all three groups pooled. Dark segment = maximum possible score.', 'tm s13')]
DO = [('health_knw', 'Vaccine knowledge', '“I know” (yes/no item)'), ('dev_knw_recog', 'Child dev. knowledge', 'all 4 items “know”'),
      ('practices_24', 'Activities past 24h', 'all 6 activities'), ('confidence', 'Parenting confidence', '“very confident” on both')]
BX0, BX1 = 250, 800
BW = BX1 - BX0
y = 92
for o, lab, maxlab in DO:
    b.append(t(24, y + 26, lab, 'b s13'))
    b.append(t(24, y + 42, 'max = ' + maxlab, 'tm s12'))
    for wv, wl in ((0, 'baseline'), (1, 'endline')):
        yy = y + wv * 34
        b.append(t(BX0 - 8, yy + 19, wl, 'end tm s12'))
        segs = sorted(dist[(o, 'all', wv)])
        vmax = rng(o)[1]
        nseg = len(segs)
        xx = BX0
        below = [s for s in segs if abs(s[0] - vmax) > 1e-6]
        atmax = [s for s in segs if abs(s[0] - vmax) <= 1e-6]
        for k, (v, sh) in enumerate(below):
            wd = sh * BW
            op = 0.15 + 0.5 * (k / max(1, len(below) - 1)) if len(below) > 1 else 0.3
            b.append(f'<rect x="{xx:.1f}" y="{yy:.1f}" width="{max(wd - 1, 0.5):.1f}" height="26" class="fg" style="opacity:{op:.2f}"/>')
            xx += wd
        sh = sum(s[1] for s in atmax)
        b.append(f'<rect x="{xx:.1f}" y="{yy:.1f}" width="{sh * BW:.1f}" height="26" class="fk"/>')
        b.append(t(xx + sh * BW - 8, yy + 18, f'{sh * 100:.0f}%', 'end tc b s13'))
        b.append(t(BX0 + 4, yy + 18, f'{(1 - sh) * 100:.0f}% below max', 's12'))
    y += 100
b.append(ln(BX1, 84, BX1, y - 30, 'stroke-width:1.5;stroke-dasharray:5 4', 'sk'))
b.append(t(BX1 + 8, 100, 'ceiling', 'tm s12'))
b.append(t(BX1 + 8, 116, '(nobody can', 'tm s12'))
b.append(t(BX1 + 8, 130, 'score higher)', 'tm s12'))
sm = lambda o, g, w: f'{f(mean[(o, g, w)], "share_at_max") * 100:.0f}'
b.append(t(24, 508, f'Share at max rises in the control group too (vaccine {sm("health_knw","control",0)}→{sm("health_knw","control",1)}%, child dev. {sm("dev_knw_recog","control",0)}→{sm("dev_knw_recog","control",1)}%), leaving little room to show an app effect.', 's13'))
b.append(t(24, 528, 'Pooled Serbia + Bulgaria, endline respondents (n≈2,060; vaccine items: parents of 0–2-year-olds, n≈890–1,000). Lighter grey = further below max.', 'tm s12'))
card(svg(960, 540, 'ceiling distributions', b),
     'B3-D · The ceiling: share already at the maximum <span class="pill">New</span>',
     'Stacked bars of the score distribution at baseline and endline for four outcomes. The black segment is the share at the maximum possible score: 73% (vaccine) and 75% (child dev.) at baseline, 80% and 82% at endline.',
     'The clearest picture of the ceiling, and it needs no stats vocabulary. It does not split by group, so it says nothing about priming on its own. Pair it with B3-C or B3-A, or use B3-F, which does both. Confidence is less of a ceiling (33% at max); include it so the slide does not overclaim.',
     'defense/data/bebbo/pre_post_means_dist.csv', 'done', cid='b3new-d')

# ---------------------------------------------------------------- E: hero (2 knowledge + activities) + strip
b = [t(24, 30, 'Control parents learned too: knowledge rose in every group', 'b', ' style="font-size:20px"'),
     t(24, 50, 'Mean at baseline and endline, natural units; dashed line = highest possible score.', 'tm s13')]
b += legend(24, 76)
HERO = ['health_knw', 'dev_knw_recog', 'practices_24']
for i, o in enumerate(HERO):
    x0 = 70 + i * 300
    p, Y, xb, xe = slope_panel(o, x0, 136, 210, 230, big=True, ticks=4)
    b += p
    # end labels for control and low
    for g in ('control', 'treated-low-takeup'):
        a, e = mean[(o, g, 0)], mean[(o, g, 1)]
    ca, ce = mean[(o, 'control', 0)], mean[(o, 'control', 1)]
    b.append(t(x0 + 105, 136 + 230 + 36, f'control {fmt(o, f(ca, "mean_raw"))} → {fmt(o, f(ce, "mean_raw"))}', 'mid s13 b'))
# strip
SY = 440
b.append(ln(24, SY - 22, 936, SY - 22, 'stroke-width:1', 'sm grid'))
b.append(t(24, SY - 6, 'The other five:', 'b s13'))
STR = ['confidence', 'attitude', 'was_breastfed', 'practices_agree', 'practices_hostility']
for i, o in enumerate(STR):
    x0 = 140 + i * 162
    b.append(t(x0, SY - 6, LAB[o], 's12 b'))
    for k, g in enumerate(G):
        a_, e_ = f(mean[(o, g, 0)], 'mean_raw'), f(mean[(o, g, 1)], 'mean_raw')
        b.append(t(x0, SY + 14 + k * 17, f'{fmt(o, a_)} → {fmt(o, e_)}', 's13 ' + GT[g] + (' b' if g == 'control' else '')))
b.append(t(24, SY + 14, 'baseline → endline', 'tm s12'))
b.append(t(24, 528, FOOT + ' Strip: group means (black control, blue app ≤3 days, orange app 4+ days, n≈27).', 'tm s12'))
card(svg(960, 540, 'hero slope with strip', b),
     'B3-E · Hero: 2 knowledge outcomes + activities, the rest as a strip <span class="pill">New</span>',
     'Three large slope panels: vaccine knowledge, child-development knowledge, activities in the past 24h. Each shows all three groups, CIs and the ceiling line. A strip below gives the other five outcomes as baseline → endline numbers per group.',
     'Sized for the 960×540 frame: the hero panels are readable from the back of the room. It carries both messages: everyone rose (priming or time) and the ceiling is close. The strip of numbers is honest that attitude and practices barely moved and that control’s attitude fell (3.21→3.12), without zoomed mini-axes that would exaggerate those moves.',
     SRC, 'done', rec=True, cid='b3new-e')

# ---------------------------------------------------------------- F: arrows on percent-of-maximum axis, ceiling wall
b = [t(24, 30, 'Every outcome started high on its scale; knowledge rose in every group', 'b', ' style="font-size:20px"'),
     t(24, 50, 'Arrow = baseline → endline group mean, as % of the possible range (0 = lowest score, 100 = highest). Black wall = ceiling.', 'tm s13')]
b += legend(24, 76)
X0, X1, lo, hi = 250, 860, 30, 100
X = lambda v: X0 + (v - lo) / (hi - lo) * (X1 - X0)
top, rh = 106, 47
for v in range(30, 101, 10):
    b.append(ln(X(v), top - 8, X(v), top + 8 * rh - 6, 'stroke-width:1', 'sm grid'))
    b.append(t(X(v), top + 8 * rh + 10, f'{v}', 'mid tm s12'))
b.append(f'<rect x="{X(100):.1f}" y="{top - 8}" width="10" height="{8 * rh + 2}" class="fk"/>')
b.append(t(X(100) + 5, top - 14, 'ceiling', 'mid b s13'))
b.append(t(X(100) + 18, top + 8 * rh + 10, 'at max,', 'tm s12'))
b.append(t(X(100) + 18, top + 8 * rh + 24, 'baseline', 'tm s12'))
b.append(t(X(30), top + 8 * rh + 26, 'axis starts at 30% of range', 'tm s12'))
b.append('<defs>' + ''.join(f'<marker id="ah{k}" viewBox="0 0 10 10" refX="8" refY="5" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" style="fill:{GC[g]}"/></marker>' for k, g in enumerate(G)) + '</defs>')
for i, o in enumerate(OUT):
    yc = top + i * rh + 12
    if i % 2 == 0: b.insert(3, f'<rect x="20" y="{yc - 20:.1f}" width="{X(100) - 20:.1f}" height="{rh}" class="fgs" style="opacity:.45"/>')
    b.append(t(24, yc + 4, LAB[o], 's13'))
    sm = f(mean[(o, 'all', 0)], 'share_at_max')
    b.append(t(X(100) + 18, yc + 4, f'{sm * 100:.0f}%', 's13 b' if o in ('health_knw', 'dev_knw_recog') else 's13'))
    for k, g in enumerate(G):
        yy = yc - 9 + k * 9
        a, e = pomp(o, f(mean[(o, g, 0)], 'mean_raw')), pomp(o, f(mean[(o, g, 1)], 'mean_raw'))
        hi_ = g == 'treated-high-takeup'
        if abs(e - a) < 0.6:
            b.append(dot(X(a), yy, GC[g], 3, hollow=hi_))
        else:
            b.append(f'<line x1="{X(a):.1f}" y1="{yy}" x2="{X(e):.1f}" y2="{yy}" style="stroke:{GC[g]};stroke-width:{1.6 if hi_ else 2.6}{";stroke-dasharray:3 2" if hi_ else ""}" marker-end="url(#ah{k})"/>')
b.append(t(24, 528, 'Pooled, endline respondents; group means without CIs (see B3-A). Higher = better on every row. Right column: all groups, share at the maximum score at baseline.', 'tm s12'))
card(svg(960, 540, 'arrows to the ceiling', b),
     'B3-F · All 8 outcomes on one axis: arrows toward the ceiling <span class="pill">New</span>',
     'Each outcome is rescaled to 0–100% of its possible range, so all 8 share one x-axis. Each group is an arrow from baseline to endline. The black wall is the maximum, with the share already at the maximum beside it. Every row sits in the top third; the knowledge arrows all point right, control included.',
     'One chart for both messages (ceiling and everyone moved), with all 8 outcomes and no facets. Readable at slide size. Costs: no CIs, so the orange n=29 arrows look as solid as the others (they are dashed and thin to signal that), and “% of possible range” needs one sentence of explanation. Axis starts at 30.',
     SRC, 'done', rec=True, cid='b3new-f')

# ---------------------------------------------------------------- G: control rose too (explicit)
b = [t(24, 30, 'The control group was never offered the app, and it improved too', 'b', ' style="font-size:20px"'),
     t(24, 50, 'Knowledge, baseline → endline. Left: control alone. Right: the encouraged groups on the same axis.', 'tm s13')]
KO = ['health_knw', 'dev_knw_recog']
for i, o in enumerate(KO):
    y0 = 110 + i * 200
    b.append(t(24, y0 - 14, LAB[o], 'b', ' style="font-size:17px"'))
    b.append(t(24, y0 + 2, UNIT[o], 'tm s12'))
    lo_v, hi_v = 0.5, 1.0
    for side, gs, x0 in (('control', ['control'], 250), ('treated', ['treated-low-takeup', 'treated-high-takeup'], 610)):
        X = lambda v, x0=x0: x0 + (v - lo_v) / (hi_v - lo_v) * 300
        for v in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
            b.append(ln(X(v), y0 + 12, X(v), y0 + 132, 'stroke-width:1', 'sm grid' if v < 1 else 'sk'))
            b.append(t(X(v), y0 + 148, f'{v * 100:.0f}%', 'mid tm s12'))
        b.append(t(X(1.0) - 4, y0 + 8, 'max', 'end tm s12'))
        for k, g in enumerate(gs):
            for wv in (0, 1):
                r = mean[(o, g, wv)]
                yy = y0 + 34 + k * 56 + wv * 22
                l, u, m = f(r, 'lower_raw'), min(f(r, 'upper_raw'), 1), f(r, 'mean_raw')
                b.append(ln(X(max(l, lo_v)), yy, X(u), yy, f'stroke:{GC[g]};stroke-width:2;stroke-opacity:.6'))
                b.append(dot(X(m), yy, GC[g], 5, hollow=(wv == 0)))
                b.append(t(x0 - 8, yy + 4, ('baseline' if wv == 0 else 'endline'), 'end tm s12'))
                if wv == 1:
                    b.append(t(X(m) + (10 if m < 0.95 else -10), yy - 9, f'{f(mean[(o, g, 0)], "mean_raw") * 100:.0f}→{m * 100:.0f}%', 's12 b ' + GT[g] + ('' if m < 0.95 else ' end')))
            b.append(t(x0, y0 + 26 + k * 56, GL[g] + f' (n={int(mean[(o, g, 0)]["n"])})', 's12 ' + GT[g]))
b.append(t(24, 528, 'Pooled, endline respondents; ○ baseline ● endline, lines = 95% CI (clipped at 100%). Vaccine item: parents of 0–2-year-olds only.', 'tm s12'))
card(svg(960, 540, 'control rose too', b),
     'B3-G · “Control rose too”, control panel first <span class="pill">New</span>',
     'Two knowledge outcomes. Left: the control group alone, baseline ○ → endline ●, with CIs: vaccine 75→80%, child dev. 88→92%. Right, on the same axis: the two encouraged groups, rising by a similar amount.',
     'Makes the priming/time point first: the people never offered the app improved. Good as a build (left half first, then right). Knowledge only, which is where the claim is strongest; it does not show the 6 other outcomes. Orange (n=20–29) starts lower on vaccine (50%) and rises 50→64%: consistent with lower-knowledge parents using the app more, but the CIs overlap heavily.',
     SRC, 'done', cid='b3new-g')

# ================================================================ A variants (A2-A6): more room for the changes
n_before_A = len(cards)
SHORT = {'health_knw': ['Vaccine', 'knowledge'], 'dev_knw_recog': ['Child dev.', 'knowledge'], 'was_breastfed': ['Breastfed', '(24h)'],
         'practices_24': ['Activities', 'past 24h'], 'confidence': ['Parenting', 'confidence'], 'attitude': ['Rejects phys.', 'punishment'],
         'practices_agree': ['Positive', 'practices'], 'practices_hostility': ['Non-hostile', 'practices']}
FAM_PCT = ['health_knw', 'dev_knw_recog', 'was_breastfed']
FAM_LIK = ['confidence', 'attitude', 'practices_agree', 'practices_hostility']
FAM_ACT = ['practices_24']
GREY = {'control': 'var(--neu)', 'treated-low-takeup': 'var(--neu)', 'treated-high-takeup': 'var(--neu)'}

def dfmt(o, d, conv_pomp=False):
    if conv_pomp or o in PCT: return f'{d * (1 if conv_pomp else 100):+.0f}'.replace('-', '−')
    return f'{d:+.2f}'.replace('-', '−')

def tri(x, y, up, col, op=1):
    s = -1 if up else 1
    return f'<path d="M{x - 4:.1f},{y:.1f} L{x + 4:.1f},{y:.1f} L{x:.1f},{y + 6 * s:.1f} z" style="fill:{col};opacity:{op}"/>'

def ppanel(o, px, py, pw, h, ylo, yhi, ticks, labels, tfmt, conv=lambda o, v: v, mode='clip', grey=False,
           title=True, xl=('base', 'end'), deltas=True, pomp_units=False, tick_every=1):
    """One packed slope panel. ylo/yhi in axis units (after conv). labels: draw tick labels at left."""
    out = []
    Y = lambda v: py + h - (v - ylo) / (yhi - ylo) * h
    inside = lambda v: ylo - 1e-9 <= v <= yhi + 1e-9
    cl = lambda v: min(max(v, ylo), yhi)
    for k, v in enumerate(ticks):
        out.append(ln(px, Y(v), px + pw, Y(v), 'stroke-width:1', 'sm grid'))
        if labels and k % tick_every == 0: out.append(t(px - 5, Y(v) + 4, tfmt(v), 'end tm s12'))
    cv = conv(o, rng(o)[1])
    if inside(cv):
        out.append(ln(px, Y(cv), px + pw, Y(cv), 'stroke-width:1.5;stroke-dasharray:5 4', 'sk'))
    if title:
        out.append(t(px + pw / 2, py - 24, SHORT[o][0], 'mid b s12'))
        out.append(t(px + pw / 2, py - 10, SHORT[o][1], 'mid b s12'))
    xb, xe = px + pw * 0.27, px + pw * 0.73
    out.append(t(xb, py + h + 14, xl[0], 'mid tm s12'))
    out.append(t(xe, py + h + 14, xl[1], 'mid tm s12'))
    dodge = {'control': -5, 'treated-low-takeup': 0, 'treated-high-takeup': 5}
    for g in G:
        hi_ = g == 'treated-high-takeup'
        col = (GREY if grey else GC)[g]
        op = {'control': 1, 'treated-low-takeup': .55, 'treated-high-takeup': .4}[g] if grey else (0.45 if (hi_ and mode == 'ghost') else 1)
        a, e = mean[(o, g, 0)], mean[(o, g, 1)]
        dx = dodge[g]
        pts = []
        for xx, r in ((xb + dx, a), (xe + dx, e)):
            m, l, u = conv(o, f(r, 'mean_raw')), conv(o, f(r, 'lower_raw')), conv(o, f(r, 'upper_raw'))
            pts.append((xx, m))
            if hi_ and mode == 'ghost': continue
            out.append(ln(xx, Y(cl(l)), xx, Y(cl(u)), f'stroke:{col};stroke-width:{1.2 if hi_ else 2};stroke-opacity:{(0.6 if hi_ else 0.8) * op}'))
            if u > yhi: out.append(tri(xx, Y(yhi) - 1, True, col, op))
            if l < ylo: out.append(tri(xx, Y(ylo) + 1, False, col, op))
        (x1, m1), (x2, m2) = pts
        out.append(ln(x1, Y(cl(m1)), x2, Y(cl(m2)), f'stroke:{col};stroke-width:{1.8 if hi_ else 3};stroke-opacity:{op}' + (';stroke-dasharray:4 3' if hi_ else '')))
        for xx, m in pts:
            if inside(m): out.append(f'<circle cx="{xx:.1f}" cy="{Y(m):.1f}" r="{3.2 if hi_ else 4}" style="fill:{col};opacity:{op}"/>')
            else: out.append(tri(xx, Y(cl(m)) + (-1 if m > yhi else 1), m > yhi, col, op))
    if deltas:
        ds = [dfmt(o, conv(o, f(mean[(o, g, 1)], 'mean_raw')) - conv(o, f(mean[(o, g, 0)], 'mean_raw')), pomp_units) for g in ('control', 'treated-low-takeup')]
        c1, c2 = ('tm', 'tm') if grey else ('b', 'tb')
        out.append(f'<text x="{px + pw / 2:.1f}" y="{py + h + 32:.1f}" class="mid s12"><tspan class="{c1}">{ds[0]}</tspan><tspan class="tm"> · </tspan><tspan class="{c2}">{ds[1]}</tspan></text>')
    return out

def pctf(v): return f'{v * 100:.0f}%'
def frange(a, b, s): 
    n = int(round((b - a) / s)); return [a + s * k for k in range(n + 1)]

def fam_block(os_, x, py, pw, h, ylo, yhi, ticks, tfmt, gap=0, header=None, note=None, **kw):
    out = []
    for i, o in enumerate(os_):
        out += ppanel(o, x + i * (pw + gap), py, pw, h, ylo, yhi, ticks, i == 0, tfmt, **kw)
        if i: out.append(ln(x + i * (pw + gap), py - 4, x + i * (pw + gap), py + h, 'stroke-width:1', 'sm grid'))
    if header: out.append(t(x, py - 44, header, 'tm s12'))
    if note: out.append(t(x + len(os_) * (pw + gap) - gap, py - 44, note, 'end tm s12 b'))
    return out

LEG = lambda: legend(24, 76)
CLIPNOTE = 'Orange (app 4+ days, n=20–29) whiskers that leave the axis are cut and marked ▲▼.'
DELTANOTE = 'Under each panel: change, control (black) · app ≤3 days (blue).'

# ---- A2: shared axes by scale family, 2 rows
b = [t(24, 30, 'Between baseline and endline, all three groups moved', 'b', ' style="font-size:20px"'),
     t(24, 50, 'Panels that share a scale share one y-axis. Dashed line = highest possible score.', 'tm s13')]
b += LEG()
PW, PH = 150, 118
b += fam_block(FAM_PCT, 72, 136, PW, PH, 0.3, 1.0, frange(0.3, 1.0, 0.1), pctf, header='share of parents / items', tick_every=1)
b += fam_block(FAM_ACT, 600, 136, PW, PH, 4.2, 5.4, frange(4.2, 5.4, 0.2), lambda v: f'{v:.1f}', header='of 6 · zoomed, max 6 off top')
b += fam_block(FAM_LIK, 72, 352, PW, PH, 2.9, 3.6, frange(3.0, 3.6, 0.1), lambda v: f'{v:.1f}', header='1–4 scales, higher = better · axis zoomed to 2.9–3.6, max 4 off top')
for k, line in enumerate(['Under each panel: change,', 'control (black) · app ≤3 days', '(blue); % outcomes in points.', '', 'Orange whiskers cut at', 'the axis are marked ▲▼.']):
    b.append(t(700, 400 + k * 16, line, 'tm s12'))
b.append(t(24, 528, FOOT + ' Vaccine, breastfed: parents of 0–2-year-olds.', 'tm s12'))
card(svg(960, 540, 'slope panels with shared axes by family', b),
     'B3-A2 · Slope panels, shared y-axis per scale family <span class="pill">New</span>',
     'Same as A, but the three 0–100% outcomes share one axis, the four 1–4 scales share one axis zoomed to 2.9–3.6, and activities has its own. Tick labels only on the first panel of each family; panels are packed. The change for control and app ≤3 days is printed under each panel.',
     'Comparable heights inside a family: knowledge rises about 4–9 points in both main groups, while breastfeeding is flat, and the 1–4 scales move by ≤0.1. The shared % axis has to span breastfed (≈40%) to child dev. (≈90%), so the knowledge rises are still only ~8 px tall; the zoomed 1–4 axis makes the ceiling invisible (stated on the slide).',
     SRC, 'done', cid='b3new-a2')

# ---- A3: one row, 8 tall panels, families
def one_row(title, sub, mode='clip', grey_set=(), pct_lo=0.3, lik=(2.9, 3.6), act=(4.2, 5.4), cid='', extra_note=''):
    b = [t(24, 30, title, 'b', ' style="font-size:20px"'), t(24, 50, sub, 'tm s13')]
    b += LEG()
    PW, PY, PH = 92, 150, 290
    x = 64
    def fb(os_, x, lo, hi, ticks, tf, header, note=None, te=1):
        out = []
        for i, o in enumerate(os_):
            out += ppanel(o, x + i * PW, PY, PW, PH, lo, hi, ticks, i == 0, tf, mode=mode, grey=o in grey_set, tick_every=te)
            if i: out.append(ln(x + i * PW, PY - 4, x + i * PW, PY + PH, 'stroke-width:1', 'sm grid'))
        out.append(t(x, PY - 55, header, 'tm s12'))
        if note: out.append(t(x, PY - 42, note, 'tm s12'))
        return out
    b += fb(FAM_PCT, x, pct_lo, 1.0, frange(pct_lo, 1.0, 0.05), pctf, '% of parents / items', te=2)
    x2 = x + 3 * PW + 46
    b += fb(FAM_ACT, x2, act[0], act[1], frange(act[0], act[1], 0.1), lambda v: f'{v:.1f}', 'of 6 activities', 'zoomed; max 6 off top', te=2)
    x3 = x2 + PW + 46
    b += fb(FAM_LIK, x3, lik[0], lik[1], frange(lik[0], lik[1], 0.05), lambda v: f'{v:.1f}', '1–4 scales, higher = better', f'axis zoomed to {lik[0]}–{lik[1]}; max 4 off top', te=2)
    b.append(t(24, 508, DELTANOTE + ' ' + (CLIPNOTE if mode == 'clip' else 'Orange (app 4+ days, n=20–29) drawn faint, without CIs.') + extra_note, 'tm s12'))
    b.append(t(24, 526, FOOT.replace(' Bars', ' Whiskers') + ' Vaccine, breastfed: parents of 0–2-year-olds. Dashed = ceiling.', 'tm s12'))
    return b

b = one_row('Between baseline and endline, all three groups moved', 'One row, tall panels: the height goes to the y-axis. One shared axis per scale family.', cid='a3')
card(svg(960, 540, 'one row of tall slope panels', b),
     'B3-A3 · One row, 8 tall narrow panels <span class="pill">New</span>',
     'All eight outcomes in one row. Each panel is narrow because baseline→endline needs little width; the height (290 px) goes to the y-axis. Three families, each with one shared, labelled axis: % (30–100%), activities (4.2–5.4), 1–4 scales (2.9–3.6).',
     'About twice the vertical resolution of A: the knowledge rises are now ~20 px and visibly parallel for control and app ≤3 days, and the flat practice scales read as flat. Reading order left→right matches the story (knowledge first). Narrow panels need two-line titles at 12 px: fine in the frame, tight on a projector.',
     SRC, 'done', rec=True, cid='b3new-a3')

# ---- A4: one row, common % of possible range axis
b = [t(24, 30, 'Every outcome starts high on its scale; knowledge rises in every group', 'b', ' style="font-size:20px"'),
     t(24, 50, 'One shared axis for all 8: group mean as % of the possible range (0 = lowest score, 100 = highest = dashed line).', 'tm s13')]
b += LEG()
PW, PY, PH = 104, 150, 290
order = FAM_PCT + FAM_ACT + FAM_LIK
ticks = frange(0.30, 1.0, 0.05)
for i, o in enumerate(order):
    px = 70 + i * PW
    b += ppanel(o, px, PY, PW, PH, 30, 100, [v * 100 for v in ticks], i == 0, lambda v: f'{v:.0f}', conv=lambda o, v: pomp(o, v), mode='ghost', pomp_units=True, tick_every=2)
    if i: b.append(ln(px, PY - 4, px, PY + PH, 'stroke-width:1', 'sm grid'))
b.append(t(70, PY - 46, 'axis starts at 30% of range', 'tm s12'))
b.append(t(24, 508, 'Under each panel: change in % of range, control (black) · app ≤3 days (blue). Orange (app 4+ days, n=20–29) drawn faint, without CIs.', 'tm s12'))
b.append(t(24, 526, FOOT.replace(' Bars', ' Whiskers') + ' 1–4 scales: 3.0 = 67%, 3.5 = 83%.', 'tm s12'))
card(svg(960, 540, 'one row on percent of range', b),
     'B3-A4 · One row, one axis: % of possible range <span class="pill">New</span>',
     'Like A3, but every outcome is rescaled to 0–100% of its possible range, so all 8 panels share one axis and one ceiling line at the top. Same rescaling as F, drawn as slopes with CIs.',
     'The only variant where the ceiling is drawn for every outcome and the panels compare directly: everything sits between ~40% and ~92% of the range. One axis means no zoom per family, so the 1–4 moves (≈1–3 pts) look tiny; that is honest, but the knowledge rises (+4–9 pts) are only ~20 px. “% of range” needs one spoken sentence. Orange is faint here (no CIs) so it does not compete.',
     SRC, 'done', cid='b3new-a4')

# ---- A5: knowledge emphasis (A3 layout, others greyed)
b = one_row('Knowledge rose in every group, control included; attitudes and practices barely moved',
            'Same panels as A3. The two knowledge outcomes in colour; the other six greyed.',
            grey_set=set(OUT) - {'health_knw', 'dev_knw_recog'}, cid='a5')
b[0] = t(24, 30, 'Knowledge rose in every group, control included; the rest barely moved', 'b', ' style="font-size:20px"')
card(svg(960, 540, 'knowledge emphasis', b),
     'B3-A5 · Knowledge in colour, the rest greyed <span class="pill">New</span>',
     'The A3 layout with only vaccine and child-development knowledge in colour. Breastfed, activities and the four 1–4 scales are drawn in grey (all three groups) with their numbers in grey.',
     'Says the defense claim in one look: colour where the rise is, grey where nothing (or little) happens. Honest caveats it hides by greying: activities did rise (+0.10 control, +0.24 app ≤3 days), and control’s attitude to physical punishment fell (−0.10). Use A3 for the build’s first click, A5 as the second.',
     SRC, 'done', rec=True, cid='b3new-a5')

# ---- A6: same scale per family, each panel its own window; orange faint
b = [t(24, 30, 'Between baseline and endline, all three groups moved', 'b', ' style="font-size:20px"'),
     t(24, 50, 'Each panel zoomed to its own data, but on the same scale within a family (25 pts; 0.5 on 1–4; 1.0 activity).', 'tm s13')]
b += LEG()
PW, PY, PH = 84, 150, 290
def win(o, span, step):
    vals = [f(mean[(o, g, w)], k) for g in ('control', 'treated-low-takeup') for w in (0, 1) for k in ('lower_raw', 'upper_raw')]
    mid = (min(vals) + max(vals)) / 2
    lo = math.floor((mid - span / 2) / step + 1e-9) * step
    hi = lo + span
    mx = rng(o)[1]
    if hi > mx: hi, lo = mx, mx - span
    return lo, hi
x = 30
fams = [(FAM_PCT, 0.25, 0.05, pctf, '% of parents / items'), (FAM_ACT, 1.0, 0.2, lambda v: f'{v:.1f}', 'of 6'),
        (FAM_LIK, 0.5, 0.1, lambda v: f'{v:.1f}', '1–4 scales, higher = better')]
for os_, span, step, tf, hdr in fams:
    b.append(t(x + 30, PY - 50, hdr, 'tm s12'))
    for i, o in enumerate(os_):
        lo, hi = win(o, span, step)
        px = x + i * (PW + 30)
        b += ppanel(o, px + 30, PY, PW, PH, lo, hi, frange(lo, hi, step), True, tf, mode='ghost')
    x += len(os_) * (PW + 30) + 8
b.append(t(24, 508, DELTANOTE + ' Orange (app 4+ days) faint, no CIs; ▲▼ = off the panel. Dashed = ceiling (shown where it fits).', 'tm s12'))
b.append(t(24, 526, FOOT.replace(' Bars', ' Whiskers') + ' Every panel has its own labelled axis: compare slopes, not heights.', 'tm s12'))
card(svg(960, 540, 'floating windows same scale', b),
     'B3-A6 · Floating windows: same scale, own offset <span class="pill">New</span>',
     'Every panel is zoomed onto its own data, but with the same span inside a family (25 % points; 0.5 on the 1–4 scales; 1.0 activity). Slopes are therefore comparable across panels of a family, and each gets the full height.',
     'The most room for the changes: control and app ≤3 days separate cleanly and the knowledge rises are ~50 px. Costs: every panel needs its own tick labels, the ceiling is only visible where it falls inside the window (child dev.), and orange often leaves the window (drawn faint, marked ▲▼). Best as a backup if A3 still looks too flat.',
     SRC, 'done', cid='b3new-a6')

# put the A variants right after A
new = cards[n_before_A:]; del cards[n_before_A:]
ia = next(i for i, c in enumerate(cards) if 'id="b3new-a"' in c)
cards[ia + 1:ia + 1] = new

frag = '\n'.join(cards)
open(os.path.join(HERE, 'b3new.fragment.html'), 'w', encoding='utf-8').write(frag + '\n')
idx = open(os.path.join(HERE, '..', 'index.html'), encoding='utf-8').read()
style = idx[idx.find('<style'):idx.find('</style>') + 8]
os.makedirs(os.path.join(HERE, 'preview'), exist_ok=True)
page = f'<!doctype html><html><head><meta charset="utf-8">{style}<style>.slide{{width:960px;margin:8px;background:var(--card);border:1px solid var(--rule)}}</style></head><body><main><div class="grid">{frag}</div></main></body></html>'
open(os.path.join(HERE, 'preview', 'b3new.html'), 'w', encoding='utf-8').write(page)
# one page per SVG at exactly 960x540, to check slide-size legibility
for m in re.finditer(r'<article class="[^"]*" id="(b3new-\w+)"><div class="fig">(<svg.*?</svg>)', frag):
    open(os.path.join(HERE, 'preview', f'{m.group(1)}.html'), 'w', encoding='utf-8').write(
        f'<!doctype html><html><head><meta charset="utf-8">{style}<style>body{{margin:0;background:var(--card)}}svg{{width:960px}}</style></head><body>{m.group(2)}</body></html>')
print(len(cards), 'cards')
