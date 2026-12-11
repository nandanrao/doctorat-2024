"""Charts for palette-test.tex and compare-palettes.tex (invented numbers).

    FONTCONFIG_FILE=/path/to/fonts.conf python3 brand/palette_test_figs.py
writes brand/palette-test-figs/*.{svg,pdf} for the ACTIVE option/background and
brand/compare-figs/{forest,ladder}-<option>-<bg>.{svg,pdf} for the comparison deck.
SVGs have no background rectangle; label halos use the slide background colour.
"""
import math
import os
import random
import subprocess

import tokens as T

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'palette-test-figs')
P = T.palette()  # current palette; draw() swaps it

# font sizes in px. 960x540 canvas -> tokens values; 960x457 canvas -> same pt sizes
FS540 = dict(min=T.font_min_px, tick=T.font_tick_px, lab=T.font_label_px)
FS457 = dict(min=20, tick=22, lab=27)


def svg(name, w, h, body):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
         f'{T.svg_style()}{body}</svg>')
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    open(p + '.svg', 'w').write(s)
    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', p + '.pdf', p + '.svg'], check=True)


def text(x, y, s, size, fill=None, anchor='start', weight=None, halo=False):
    st = f'font-size:{size}px'
    if halo:  # knock out gridlines behind the label
        st += f';stroke:{P["bg"]};stroke-width:7px;paint-order:stroke;stroke-linejoin:round'
    if fill:
        st += f';fill:{fill}'
    if weight:
        st += f';font-weight:{weight}'
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" style="{st}">{s}</text>'


def line(x1, y1, x2, y2, col, w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" '
            f'stroke-width="{w}" stroke-linecap="round"{d}/>')


def rect(x, y, w, h, fill, stroke=None, sw=0):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{s}/>'


# ------------------------------------------------------------------ (c) forest plot, 960x540
def forest(name='forest', note='palette test · invented numbers · 960×540 canvas'):
    W, H, F = 960, 540, FS540
    rows = [('All', P['ink']), ('High SES', P['chp']), ('Low SES', P['tgt'])]
    # (estimate, lo, hi) per outcome per row; invented
    data = {'Outcome A': [(2.1, 0.6, 3.6), (0.8, -1.3, 2.9), (3.6, 1.5, 5.7)],
            'Outcome B': [(-0.4, -1.9, 1.1), (-1.6, -3.8, 0.6), (0.9, -1.2, 3.0)]}
    o = []
    X0, gap, pw = 190, 50, 330
    y0, dy = 130, 105
    for r, (lab, col) in enumerate(rows):
        o.append(text(X0 - 24, y0 + r * dy + 10, lab, F['lab'], col, 'end', T.weight_emph))
    lo, hi = -5, 7
    for p, (oname, est) in enumerate(data.items()):
        x0 = X0 + p * (pw + gap)
        sx = lambda v: x0 + (v - lo) / (hi - lo) * pw  # noqa: E731
        o.append(text(x0 + pw / 2, 52, oname, F['lab'], P['ink'], 'middle', T.weight_emph))
        for v in (-4, -2, 0, 2, 4, 6):
            o.append(line(sx(v), 80, sx(v), y0 + 2 * dy + 40, P['ink'] if v == 0 else P['rule'], 2 if v == 0 else 1.5))
            o.append(text(sx(v), y0 + 2 * dy + 80, (f'{v:+d}' if v else '0').replace('-', '−'), F['tick'], P['mut'], 'middle'))
        for r, ((e, l, h), (lab, col)) in enumerate(zip(est, rows)):
            y = y0 + r * dy
            o.append(line(sx(l), y, sx(h), y, col, 5))
            o.append(f'<circle cx="{sx(e):.1f}" cy="{y}" r="11" fill="{col}" stroke="{P['bg']}" stroke-width="3"/>')
            o.append(text(sx(e), y - 22, f'{e:+.1f}'.replace('-', '−'), F['tick'], col, 'middle', T.weight_emph, halo=True))
    o.append(text(X0 + pw + gap / 2, y0 + 2 * dy + 122, 'effect, percentage points (95% CI)', F['tick'], P['mut'], 'middle'))
    if note:
        o.append(text(W - 10, H - 8, note, F['min'], P['mut'], 'end'))
    svg(name, W, H, ''.join(o))


# ------------------------------------------------------------------ (d) price ladder + strata strip, 960x457
def ladder(name='ladder', note='palette test · invented numbers · 960×457 canvas'):
    W, H, F = 960, 457, FS457
    rnd = random.Random(7)
    N = 40
    prices = sorted(math.exp(rnd.uniform(math.log(15), math.log(400))) for _ in range(N))
    mix = [min(0.6, max(0.03, rnd.gauss(0.27, 0.12))) for _ in range(N)]
    added = [m < 0.22 and rnd.random() < 0.7 for m in mix]
    X0, X1 = 200, 900
    cw = (X1 - X0) / N
    yb, hmax = 200, 160
    lo, hi = math.log(10), math.log(500)
    tl = lambda p: (math.log(p) - lo) / (hi - lo)  # noqa: E731
    o = []
    for c in (20, 50, 100, 300):
        y = yb - tl(c) * hmax
        o.append(line(X0, y, X1, y, P['rule'], 1.5))
        o.append(text(X0 - 10, y + 7, f'₹{c}', F['tick'], P['mut'], 'end'))
    for i, p in enumerate(prices):
        x = X0 + i * cw
        h = tl(p) * hmax
        o.append(rect(x + 1, yb - h, cw - 3, h, T.seq_at(tl(p), P['seq'])))
    o.append(line(X0, yb, X1, yb, P['ink'], 2))
    top, hh = 222, 150
    for i, (m, a) in enumerate(zip(mix, added)):
        x = X0 + i * cw
        ns = m * hh
        o.append(rect(x + 1, top, cw - 3, hh - ns, P['band']))
        o.append(rect(x + 1, top + hh - ns, cw - 3, ns, P['tgt'] if a else P['tgt_tint']))
    yq = top + hh * 0.7
    o.append(line(X0 - 6, yq, X1 + 6, yq, P['ink'], 2.5, '9 7'))
    o.append(text(X1 + 12, yq + 8, '30%', F['tick'], P['ink'], 'start', T.weight_emph))
    o.append(text(X0, 26, 'price per survey (log scale)', F['tick'], P['ink'], 'start', T.weight_emph))
    o.append(text(X0 - 10, top + 40, 'solid / semi', F['tick'], P['chp_dark'], 'end', T.weight_emph))
    o.append(text(X0 - 10, top + 64, 'quota 70%', F['min'], P['mut'], 'end'))
    o.append(text(X0 - 10, top + hh - 34, 'non-solid', F['tick'], P['tgt_dark'], 'end', T.weight_emph))
    o.append(text(X0 - 10, top + hh - 10, 'quota 30%', F['min'], P['mut'], 'end'))
    o.append(text(X0, top + hh + 34, 'columns = districts sorted by price · dark blue = lookalike ad set added',
                  F['min'], P['mut']))
    if note:
        o.append(text(W - 10, H - 6, note, F['min'], P['mut'], 'end'))
    svg(name, W, H, ''.join(o))


# ------------------------------------------------------------------ (e) choropleth-ish grids, 960x457
def grids():
    W, H, F = 960, 457, FS457
    cols, rws, cs = 15, 11, 26
    rnd = random.Random(3)
    bumps = [(rnd.uniform(0, cols), rnd.uniform(0, rws), rnd.uniform(-1, 1), rnd.uniform(2, 5)) for _ in range(6)]

    def field(i, j):
        return sum(a * math.exp(-((i - x) ** 2 + (j - y) ** 2) / (2 * s * s)) for x, y, a, s in bumps)

    def inside(i, j):  # blobby country outline
        dx, dy = (i - 7) / 7.6, (j - 5) / 5.4
        return dx * dx + dy * dy + 0.25 * math.sin(i * 0.9) * math.cos(j * 1.1) < 1

    cells = [(i, j, field(i, j)) for i in range(cols) for j in range(rws) if inside(i, j)]
    vs = sorted(v for *_, v in cells)
    vmax = max(abs(vs[0]), abs(vs[-1]))
    o = []
    for p, (title, ramp, kind) in enumerate([('seq · 7 classes (chp_ramp)', P['seq'], 'seq'),
                                             ('div · 9 classes (tgt ← → chp)', P['div'], 'div')]):
        x0, y0 = 50 + p * 470, 50
        o.append(text(x0, 32, title, F['tick'], P['ink'], 'start', T.weight_emph))
        for i, j, v in cells:
            if kind == 'seq':
                k = min(6, int(vs.index(v) / len(vs) * 7))
            else:
                k = min(8, max(0, int(round((v / vmax) * 4)) + 4))
            o.append(rect(x0 + i * cs, y0 + j * cs, cs, cs, ramp[k], P['bg'], 1.5))
        ly = y0 + rws * cs + 28
        lw = 390 / len(ramp)
        for k, c in enumerate(ramp):
            o.append(rect(x0 + k * lw, ly, lw - 3, 24, c))
        lab = ('low', 'high') if kind == 'seq' else ('target side', 'platform side')
        o.append(text(x0, ly + 52, lab[0], F['min'], P['tgt'] if kind == 'div' else P['mut']))
        o.append(text(x0 + 390 - 3, ly + 52, lab[1], F['min'], P['chp'] if kind == 'div' else P['mut'], 'end'))
    o.append(text(W - 10, H - 6, 'palette test · invented field · 960×457 canvas', F['min'], P['mut'], 'end'))
    svg('grids', W, H, ''.join(o))


def draw_compare():
    global P, OUT
    OUT = os.path.join(HERE, 'compare-figs')
    for opt in T.OPTIONS:
        for bgname in T.BGS:
            P = T.palette(opt, bgname)
            forest(f'forest-{opt}-{bgname}', None)
            ladder(f'ladder-{opt}-{bgname}', None)
    print('wrote', OUT)


if __name__ == '__main__':
    forest()
    ladder()
    grids()
    print('wrote', OUT)
    draw_compare()
