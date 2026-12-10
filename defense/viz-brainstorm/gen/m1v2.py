"""M1 study-timeline options v2. Run from anywhere; writes gen/preview/m1v2-{a,b,c}.html, m1v2-cards.html, and .svg."""
import re, os, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
PREV = os.path.join(HERE, 'preview')
INDEX = os.path.join(HERE, '..', 'index.html')
head = open(INDEX, encoding='utf-8').read().split('<body>')[0] + '<body>'
defs = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs></defs></svg>'

D0 = dt.date(2020, 4, 1)
def mk(x0, x1, end=dt.date(2021, 6, 1)):
    span = (end - D0).days
    return lambda y, m, d=1: x0 + ((dt.date(y, m, d) - D0).days) / span * (x1 - x0)

def t(x, y, s, cls='', size=16, extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" style="font-size:{size}px" {extra}>{s}</text>'
def r(x0, y0, x1, y1, cls, rx=3, extra=''):
    return f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1-x0:.1f}" height="{y1-y0:.1f}" rx="{rx}" class="{cls}" {extra}/>'
def ln(x0, y0, x1, y1, cls='sk w1'):
    return f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" class="{cls}"/>'

MONTHS = [(2020, m) for m in range(4, 13)] + [(2021, m) for m in range(1, 6)]
MN = 'JFMAMJJASOND'
def axis(X, y, ticks_up=0, labels=True, lab_size=15, last=(2021, 5)):
    o = [ln(X(2020, 4), y, X(*last, 1) if last != (2021, 5) else X(2021, 6), y, 'sk w2')]
    for (yy, m) in [q for q in MONTHS if q <= last]:
        o.append(ln(X(yy, m), y - 4, X(yy, m), y + 4, 'sk w1'))
        if labels:
            cx = (X(yy, m) + X(yy + (m == 12), m % 12 + 1)) / 2
            o.append(t(cx, y + 22, MN[m - 1], 'tm mid', lab_size))
    # year labels
    o.append(t((X(2020, 4) + X(2021, 1)) / 2, y + 44, '2020', 'b mid', lab_size))
    o.append(t((X(2021, 1) + (X(2021, 6) if last == (2021, 5) else X(2021, 4))) / 2, y + 44, '2021', 'b mid', lab_size))
    o.append(ln(X(2021, 1), y - 4, X(2021, 1), y + 30, 'sk w1'))
    return o

def svg(w, h, body, label):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}">' + ''.join(body) + '</svg>'

# ---------------------------------------------------------------- A
def opt_a():
    X = mk(40, 930); o = []
    # HMIS
    o.append(r(X(2020, 4), 8, X(2020, 9), 50, 'fgs sm w1'))
    o.append(r(X(2020, 9), 8, X(2021, 6), 50, 'fgs sm w1', extra='style="fill:var(--neu);fill-opacity:.45"'))
    o.append(t((X(2020, 4) + X(2020, 9)) / 2, 36, 'before', 'tm mid', 15))
    o.append(t((X(2020, 9) + X(2021, 6)) / 2, 36, 'Hospital records (HMIS): recorded malaria, every subdistrict, every month', 'b mid', 16))
    o.append(t(X(2020, 4) + 6, 24, 'Apr 2020', 'tm', 13))
    o.append(t(X(2021, 6) - 6, 24, 'May 2021', 'tm end', 13))
    # question bands
    yb0, yb1 = 62, 118
    o.append(r(X(2020, 8, 19), yb0, X(2021, 1, 7), yb1, 'fgs sk w2'))
    o.append(t((X(2020, 8, 19) + X(2021, 1, 7)) / 2, 88, 'Behaviours <tspan font-style="italic">during</tspan> the campaign', 'b mid', 18))
    o.append(t((X(2020, 8, 19) + X(2021, 1, 7)) / 2, 108, 'bednet use, care-seeking', 'tm mid', 14))
    o.append(r(X(2021, 1, 7), yb0, X(2021, 3, 29), yb1, 'fgs sk w2'))
    o.append(t((X(2021, 1, 7) + X(2021, 3, 29)) / 2, 84, 'Malaria', 'b mid', 17))
    o.append(t((X(2021, 1, 7) + X(2021, 3, 29)) / 2, 104, '<tspan font-style="italic">after</tspan> campaign', 'b mid', 17))
    # survey bars
    y = 130
    o.append(r(X(2020, 8, 1), y, X(2021, 2, 1), y + 30, 'fgs sm w1'))
    o.append(r(X(2020, 9, 1), y, X(2021, 2, 1), y + 30, 'fgs sk w2'))
    # waves (schematic)
    for i in range(8):
        xx = X(2020, 9, 1) + (i + .5) * (X(2021, 1, 6) - X(2020, 9, 1)) / 8
        o.append(f'<circle cx="{xx:.1f}" cy="{y+15}" r="4" class="fk"/>')
    o.append(t(X(2020, 8, 1) - 4, y + 21, 'Panel', 'b end', 16))
    o.append(r(X(2021, 1, 1), y + 38, X(2021, 3, 29), y + 68, 'fk'))
    o.append(t(X(2021, 1, 1) - 4, y + 59, 'One-off survey', 'b end', 16))
    o.append(t(X(2021, 1, 1) + 8, y + 59, '', 'tc', 14))
    o.append(r(X(2021, 3, 1), y + 76, X(2021, 5, 1), y + 106, 'fk'))
    o.append(t(X(2021, 3, 1) - 4, y + 97, 'Feed survey', 'b end', 16))
    # ads in feed (orange)
    # axis
    ya = 262
    o += axis(X, ya)
    # design rows
    y1 = 322
    o.append(r(X(2020, 7, 1), y1, X(2020, 8, 19), y1 + 26, 'fgs sm w1'))
    o.append(t(X(2020, 7, 1) - 4, y1 + 19, 'Scoping survey', 'b end', 16))
    o.append(f'<path d="M{X(2020,8,19)-14:.1f},{y1+13} l7,-9 l7,9 l-7,9z" class="fk"/>')
    o.append(r(X(2020, 8, 19), y1 + 34, X(2021, 1, 7), y1 + 60, 'fo'))
    o.append(t(X(2020, 8, 19) - 4, y1 + 54, 'Ads live', 'b end to', 16))
    o.append(t((X(2020, 8, 19) + X(2021, 1, 7)) / 2, y1 + 53, 'Aug 19 – Jan 6', 'mid', 15, 'style="font-size:15px;fill:#fff;font-weight:600"'))
    o.append(r(X(2021, 3, 1), y1 + 34, X(2021, 4, 1), y1 + 60, 'fo', extra='fill-opacity:.0'))
    # bracket designs
    yd = 410
    o.append(f'<path d="M{X(2020,7,1):.1f},{yd} v10 H{X(2021,3,29):.1f} v-10" class="fn sk w3"/>')
    o.append(t((X(2020, 7, 1) + X(2021, 3, 29)) / 2, yd + 42, 'Campaign evaluation', 'b mid', 22))
    o.append(t((X(2020, 7, 1) + X(2021, 3, 29)) / 2, yd + 66, 'districts randomized: 39 ads, 40 no ads', 'mid', 17))
    o.append(f'<path d="M{X(2021,3,1)+4:.1f},{yd+86} v10 H{X(2021,5,1):.1f} v-10" class="fn sk w3" transform="translate(0,-0)"/>')
    # feed bracket goes on right, same row but offset
    return o

# rebuild A cleanly with feed bracket on the same row (right of campaign evaluation bracket doesn't fit): stack
def opt_a2():
    X = mk(40, 930); o = []
    o.append(r(X(2020, 4), 8, X(2020, 9), 50, 'fgs sm w1'))
    o.append(r(X(2020, 9), 8, X(2021, 6), 50, 'fgs sm w1', extra='style="fill:var(--neu);fill-opacity:.4"'))
    o.append(t((X(2020, 4) + X(2020, 9)) / 2, 36, 'before', 'tm mid', 15))
    o.append(t((X(2020, 9) + X(2021, 6)) / 2, 36, 'Hospital records (HMIS), every subdistrict-month', 'b mid', 17))
    o.append(t(X(2020, 4) + 4, 22, '', 'tm', 12))
    # bands
    yb0, yb1 = 62, 120
    xa, xb, xc = X(2020, 8, 19), X(2021, 1, 7), X(2021, 3, 29)
    o.append(r(xa, yb0, xb, yb1, 'fgs sk w2'))
    o.append(t((xa + xb) / 2, 88, 'Behaviours <tspan font-style="italic">during</tspan> the campaign', 'b mid', 18))
    o.append(t((xa + xb) / 2, 108, 'bednet use, care-seeking', 'tm mid', 15))
    o.append(r(xb, yb0, xc, yb1, 'fgs sk w2'))
    o.append(t((xb + xc) / 2, 86, 'Malaria', 'b mid', 17))
    o.append(t((xb + xc) / 2, 106, '<tspan font-style="italic">after</tspan>', 'b mid', 17))
    xe = X(2021, 5, 1)
    xm = X(2021, 6, 1)
    o.append(r(xc + 6, yb0, xm, yb1, 'fgs sk w2'))
    o.append(t((xc + 6 + xm) / 2, 96, 'Mechanisms', 'b mid', 17))
    # surveys
    y = 132
    o.append(r(X(2020, 8, 1), y, X(2021, 2, 1), y + 30, 'fgs sm w1'))
    o.append(r(X(2020, 9, 1), y, X(2021, 2, 1), y + 30, 'fgs sk w2'))
    for i in range(8):
        xx = X(2020, 9, 1) + (i + .5) * (X(2021, 1, 6) - X(2020, 9, 1)) / 8
        o.append(f'<circle cx="{xx:.1f}" cy="{y+15}" r="4" class="fk"/>')
    o.append(t(X(2020, 8, 1) - 6, y + 22, 'Panel survey', 'b end', 16))
    o.append(r(X(2021, 1, 1), y + 38, xc, y + 68, 'fk'))
    o.append(t(X(2021, 1, 1) - 6, y + 60, 'One-off survey', 'b end', 16))
    o.append(r(X(2021, 3, 1), y + 76, xe, y + 106, 'fk'))
    o.append(t(X(2021, 3, 1) - 6, y + 98, 'Feed survey', 'b end', 16))
    # axis
    ya = 262
    o += axis(X, ya)
    # design rows
    y1 = 320
    o.append(r(X(2020, 7, 1), y1, xa - 12, y1 + 26, 'fgs sm w1'))
    o.append(t(X(2020, 7, 1) - 6, y1 + 19, 'Scoping survey', 'b end', 16))
    o.append(f'<path d="M{xa:.1f},{y1+1} l10,12 l-10,12 l-10,-12z" class="fk"/>')
    o.append(t(xa + 18, y1 + 20, 'randomize districts', 'b', 16))
    o.append(r(xa, y1 + 34, xb, y1 + 60, 'fo'))
    o.append(t(xa - 6, y1 + 53, 'Ads live', 'b end to', 16))
    o.append(f'<text x="{(xa+xb)/2:.1f}" y="{y1+53}" class="mid" style="font-size:15px;fill:#fff;font-weight:600">Aug 19 – Jan 6</text>')
    # brackets
    yd = 400
    o.append(f'<path d="M{X(2020,7,1):.1f},{yd} v10 H{xc:.1f} v-10" class="fn sk w3"/>')
    o.append(t((X(2020, 7, 1) + xc) / 2, yd + 38, 'Campaign evaluation', 'b mid', 22))
    o.append(t((X(2020, 7, 1) + xc) / 2, yd + 62, 'districts randomized: 39 ads, 40 no ads', 'mid', 17))
    xf0 = X(2021, 3, 1)
    o.append(f'<path d="M{xf0:.1f},{yd+78} v10 H{xe:.1f} v-10" class="fn sk w3"/>')
    o.append(t(xe, yd + 120, 'Feed experiment', 'b end', 22))
    o.append(t(xe, yd + 142, 'individuals randomized, 2 weeks of ads', 'end', 17))
    return o

# ---------------------------------------------------------------- B (split)
def opt_b():
    W, H = 960, 540
    X = mk(36, 640, end=dt.date(2021, 4, 1))   # to-scale part: Apr 2020 – Mar 2021
    o = []
    xr0, xr1 = 690, 930
    # HMIS across all
    o.append(r(X(2020, 4), 8, X(2020, 9), 52, 'fgs sm w1'))
    o.append(r(X(2020, 9), 8, xr1, 52, 'fgs sm w1', extra='style="fill:var(--neu);fill-opacity:.4"'))
    o.append(t((X(2020, 4) + X(2020, 9)) / 2, 36, 'before', 'tm mid', 15))
    o.append(t((X(2020, 9) + xr1) / 2, 36, 'Hospital records (HMIS), every subdistrict-month, Apr 2020 – May 2021', 'b mid', 17))
    # Left panel header
    o.append(t(X(2020, 4), 92, 'Campaign evaluation', 'b', 24))
    o.append(t(X(2020, 4), 116, 'districts randomized: 39 ads, 40 no ads', '', 17))
    o.append(t(xr0, 92, 'Feed experiment', 'b', 24))
    o.append(t(xr0, 116, 'individuals randomized', '', 17))
    # divider
    o.append(ln(660, 70, 660, 520, 'sm w2 dash'))
    # left: to-scale rows
    xa, xb = X(2020, 8, 19), X(2021, 1, 7)
    # live shading
    o.append(r(xa, 134, xb, 392, 'fos', rx=0, extra='fill-opacity:.5'))
    o.append(t((xa + xb) / 2, 154, 'Ads live', 'b mid to', 17))
    o.append(t((xa + xb) / 2, 172, 'Aug 19 – Jan 6', 'mid', 15))
    y = 190
    o.append(r(X(2020, 7, 1), y, X(2020, 8, 19), y + 28, 'fgs sm w1'))
    o.append(t(X(2020, 7, 1) - 4, y + 20, 'Scoping', 'b end', 16))
    # panel
    y = 244
    o.append(t(X(2020, 8, 1) - 4, y - 8, 'Panel survey', 'b end', 16, 'style="font-size:16px" transform="translate(0,0)"'))
    return o

def opt_b2():
    X = mk(30, 630, end=dt.date(2021, 4, 1)); o = []
    xr0, xr1 = 700, 935
    xa, xb, xc = X(2020, 8, 19), X(2021, 1, 7), X(2021, 3, 29)
    # HMIS
    o.append(r(X(2020, 4), 8, X(2020, 9), 52, 'fgs sm w1'))
    o.append(r(X(2020, 9), 8, xr1, 52, 'fgs sm w1', extra='style="fill:var(--neu);fill-opacity:.4"'))
    o.append(t((X(2020, 4) + X(2020, 9)) / 2, 36, 'before', 'tm mid', 15))
    o.append(t((X(2020, 9) + xr1) / 2, 36, 'Hospital records (HMIS): every subdistrict, every month', 'b mid', 17))
    # panel headers
    o.append(t(30, 92, 'Campaign evaluation', 'b', 24))
    o.append(t(30, 116, 'districts randomized: 39 ads, 40 no ads', '', 17))
    o.append(t(xr0, 92, 'Feed experiment', 'b', 24))
    o.append(t(xr0, 116, 'individuals randomized', '', 17))
    o.append(ln(668, 74, 668, 500, 'sm w2 dash'))
    # live shading
    o.append(r(xa, 134, xb, 372, 'fos', rx=0, extra='style="fill-opacity:.7"'))
    o.append(t(xb - 8, 156, 'Ads live', 'b end to', 18))
    o.append(t(xb - 8, 176, 'Aug 19 – Jan 6', 'end', 15))
    # rows (labels at left inside bars where room: use labels above bars)
    def row(y, x0, x1, label, cls, lx=None, anchor=''):
        o.append(r(x0, y, x1, y + 26, cls))
    # scoping + randomize
    y = 196
    o.append(r(X(2020, 7, 1), y, xa - 10, y + 26, 'fgs sm w1'))
    o.append(t(X(2020, 7, 1), y - 6, 'Scoping survey', 'b', 15))
    o.append(f'<path d="M{xa+14:.1f},{y+1} l10,12 l-10,12 l-10,-12z" class="fk"/>')
    o.append(t(xa + 30, y + 19, 'randomize', 'b', 15))
    # panel
    y = 252
    o.append(r(X(2020, 8, 1), y, X(2021, 2, 1), y + 26, 'fgs sm w1'))
    o.append(r(X(2020, 9, 1), y, X(2021, 2, 1), y + 26, 'fgs sk w2'))
    for i in range(8):
        xx = X(2020, 9, 1) + (i + .5) * (X(2021, 1, 6) - X(2020, 9, 1)) / 8
        o.append(f'<circle cx="{xx:.1f}" cy="{y+13}" r="4" class="fk"/>')
    o.append(t(X(2020, 8, 1), y - 6, 'Panel survey: 8 waves', 'b', 15))
    y = 312
    o.append(r(X(2021, 1, 1), y, xc, y + 26, 'fk'))
    o.append(t(X(2021, 1, 1) - 6, y - 6, 'One-off survey', 'b end', 15))
    # axis
    o += axis(X, 400, lab_size=14, last=(2021, 3))
    # right panel: steps schematic
    steps = [('Recruit', 'March 2021'), ('Randomize', 'each person'), ('2 weeks of ads', 'in their feed'), ('Follow-up survey', '2 weeks later')]
    sy = 150
    for i, (a, b) in enumerate(steps):
        yy = sy + i * 62
        fill = 'fo' if i == 2 else 'fk'
        o.append(f'<circle cx="{xr0+14}" cy="{yy+16}" r="14" class="{fill}"/>')
        o.append(f'<text x="{xr0+14}" y="{yy+22}" class="mid" style="font-size:16px;font-weight:700;fill:#fff">{i+1}</text>')
        o.append(t(xr0 + 38, yy + 14, a, 'b', 18))
        o.append(t(xr0 + 38, yy + 34, b, 'tm', 15))
        if i < 3: o.append(ln(xr0 + 14, yy + 32, xr0 + 14, yy + 48, 'sm w2'))
    o.append(t(xr0, 440, 'Mar – Apr 2021, not to scale', 'tm', 15))
    o.append(t(xr0, 460, 'N = 1,542 after cleaning', 'tm', 15))
    # time bracket link from axis
    o.append(t(X(2021, 3, 1) + 2, 440, '', '', 12))
    return o

# ---------------------------------------------------------------- C (question-first bracket + simplified)
def opt_c():
    X = mk(40, 930); o = []
    xa, xb, xc = X(2020, 8, 19), X(2021, 1, 7), X(2021, 3, 29)
    xf0, xe = X(2021, 3, 1), X(2021, 5, 1)
    x0 = X(2020, 7, 1)
    # design headers
    o.append(r(x0, 10, xc, 66, 'fgs sk w2'))
    o.append(t((x0 + xc) / 2, 36, 'Campaign evaluation', 'b mid', 24))
    o.append(t((x0 + xc) / 2, 58, 'districts randomized: 39 ads, 40 no ads', 'mid', 17))
    xh = X(2021, 1, 20)
    o.append(r(xh, 76, xe, 132, 'fk'))
    o.append(f'<text x="{(xh+xe)/2:.1f}" y="101" class="mid" style="font-size:22px;font-weight:700;fill:var(--card)">Feed experiment</text>')
    o.append(f'<text x="{(xh+xe)/2:.1f}" y="123" class="mid" style="font-size:16px;fill:var(--card)">individuals randomized</text>')
    o.append(ln((xf0 + xe) / 2, 132, (xf0 + xe) / 2, 168, 'sk w2'))
    # axis
    ya = 224
    o += axis(X, ya)
    o.append(r(x0, ya - 52, xa - 3, ya - 18, 'fgs sm w1'))
    o.append(t((x0 + xa) / 2 - 1, ya - 29, 'Scoping', 'mid', 16))
    o.append(f'<path d="M{xa-1:.1f},{ya-84} l9,11 l-9,11 l-9,-11z" class="fk"/>')
    o.append(ln(xa - 1, ya - 62, xa - 1, ya - 52, 'sk w1'))
    o.append(t(xa - 16, ya - 67, 'randomize', 'b end', 16))
    o.append(r(xa, ya - 52, xb, ya - 18, 'fo'))
    o.append(f'<text x="{(xa+xb)/2:.1f}" y="{ya-28}" class="mid" style="font-size:18px;font-weight:700;fill:#fff">Ads live  Aug 19 &#8211; Jan 6</text>')
    o.append(r(xf0 + 8, ya - 52, xe, ya - 18, 'fos sm w1'))
    o.append(t((xf0 + 8 + xe) / 2, ya - 29, 'Ads 2 wks', 'mid to b', 16))
    # data rows
    y = 292
    o.append(r(X(2020, 4), y, X(2020, 9), y + 40, 'fgs sm w1'))
    o.append(r(X(2020, 9), y, X(2021, 6), y + 40, 'fgs sm w1', extra='style="fill:var(--neu);fill-opacity:.4"'))
    o.append(t(X(2020, 4) + 8, y + 26, 'before', 'tm', 15))
    o.append(t((X(2020, 9) + X(2021, 6)) / 2, y + 27, 'Hospital records (HMIS), every month', 'b mid', 17))
    y = 342
    o.append(r(X(2020, 8, 1), y, X(2021, 2, 1), y + 40, 'fk'))
    o.append(f'<text x="{(X(2020,8,1)+X(2021,2,1))/2:.1f}" y="{y+26}" class="mid" style="font-size:17px;font-weight:700;fill:var(--card)">Panel survey</text>')
    o.append(t(X(2020, 8, 1) - 8, y + 26, 'behaviours during', 'b end', 17))
    y = 392
    o.append(r(X(2021, 1, 1), y, xc, y + 40, 'fk'))
    o.append(f'<text x="{(X(2021,1,1)+xc)/2:.1f}" y="{y+26}" class="mid" style="font-size:16px;font-weight:700;fill:var(--card)">One-off survey</text>')
    o.append(t(X(2021, 1, 1) - 8, y + 26, 'malaria after', 'b end', 17))
    y = 442
    o.append(r(xf0 + 8, y, xe, y + 40, 'fk'))
    o.append(f'<text x="{(xf0+8+xe)/2:.1f}" y="{y+26}" class="mid" style="font-size:16px;font-weight:700;fill:var(--card)">Follow-up</text>')
    o.append(t(xf0 + 8 - 8, y + 26, 'mechanisms', 'b end', 17))
    return o

BUILD = [
 ('a', opt_a2, 960, 560, 'Paper figure, to scale, with the design added',
  'Keeps the paper&rsquo;s logic (what each source answers on top, one time axis) but draws it to scale from Apr 2020 to May 2021. Adds what the paper omits: HMIS before/after, the scoping survey, the exact ad dates (Aug 19 &ndash; Jan 6), and two brackets under the axis that name the two designs. The feed experiment gets its own bracket, so it is no longer &ldquo;just another tick&rdquo;. Panel waves are schematic (8 dots evenly spaced); scoping end date and survey end dates are approximate (months only in the thesis).'),
 ('b', opt_b2, 960, 520, 'Two designs side by side: the feed experiment is its own panel',
  'Left panel is the campaign evaluation on a to-scale axis (scoping, ads live Aug 19 &ndash; Jan 6, panel survey, one-off survey). Right panel is the feed experiment as a separate four-step design (recruit, randomize each person, 2 weeks of ads, follow-up), deliberately not on the axis because it is a different design, tagged &ldquo;not to scale&rdquo;. HMIS runs across the top and spans both panels. Best at making &ldquo;two separate designs&rdquo; instantly visible.'),
 ('c', opt_c, 960, 520, 'Designs on top, data underneath (simplified, talk-sized)',
  'Two header blocks name the designs (the feed one sits lower and right, tied to its own ads bar); they share one to-scale axis; the ads-live bar (orange) sits on the axis; data sources hang below with the question each answers (&ldquo;behaviours during&rdquo;, &ldquo;malaria after&rdquo;, &ldquo;mechanisms&rdquo;). Fewer details than A (no waves, no pre/post marking) so type is larger. The 2-week feed ads bar is drawn across all of Mar&ndash;Apr (schematic).'),
]

cards = []
for k, fn, w, h, title, desc in BUILD:
    s = svg(w, h, fn(), 'study timeline option ' + k.upper())
    open(os.path.join(PREV, f'm1v2-{k}.svg'), 'w').write(s)
    art = f'<article class="card wide rec"><div class="fig">{s}</div><h4><span class="pill">M1-{k.upper()}2</span>{title}</h4><p>{desc}</p></article>'
    cards.append(art)
    open(os.path.join(PREV, f'm1v2-{k}.html'), 'w').write(head + '<main style="padding:16px">' + art + '</main></body></html>')
open(os.path.join(PREV, 'm1v2-cards.html'), 'w').write('\n'.join(cards))
print('ok')
