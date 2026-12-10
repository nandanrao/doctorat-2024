"""B1 new: timeline variants of the Bebbo study design (paper Fig. C3 style). Writes gen/b1new.fragment.html. Re-runnable.
Every number is from thesis/chapters/03-bebbo/body.tex or its tables (see SRC)."""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b1new.fragment.html')

# ---- facts (thesis/chapters/03-bebbo) ----
N_START_BL, N_BL, N_EL = 9715, 5077, 1894          # Attrition: Pooled table
SR = dict(bl=3352, el=1270)                         # Attrition: Serbia table
BG = dict(bl=1725, el=624)                          # Attrition: Bulgaria table
W = 960
XEND = 935                                          # axis arrow tip (continues past endline)

def T(x, y, s, cls='', fs=None, extra=''):
    st = f' style="font-size:{fs}px"' if fs else ''
    c = f' class="{cls}"' if cls else ''
    return f'<text x="{x}" y="{y}"{c}{st}{extra}>{s}</text>'

def fmt(n): return f'{n:,}'

def grad(gid, var, a0=1.0, a1=0.0, mid=0.35):
    return (f'<defs><linearGradient id="{gid}" x1="0" x2="1" y1="0" y2="0">'
            f'<stop offset="0" style="stop-color:var({var});stop-opacity:{a0}"/>'
            f'<stop offset="{mid}" style="stop-color:var({var});stop-opacity:{a0*0.75:.2f}"/>'
            f'<stop offset="1" style="stop-color:var({var});stop-opacity:{a1}"/></linearGradient></defs>')

def axis(x0, y, x1=XEND):
    return (f'<line x1="{x0}" y1="{y}" x2="{x1-10}" y2="{y}" class="sk" style="stroke-width:4"/>'
            f'<polygon points="{x1},{y} {x1-16},{y-9} {x1-16},{y+9}" class="fk"/>')

def tick(x, y, h=26, cls='sk', w=4): return f'<line x1="{x}" y1="{y-h}" x2="{x}" y2="{y}" class="{cls}" style="stroke-width:{w}"/>'

def bracket(x0, x1, y, label, cls='sm', tcls='tm', fs=24, h=12):
    xm = (x0 + x1) / 2
    return (f'<path d="M{x0} {y} V{y+h} H{x1} V{y}" class="fn {cls}" style="stroke-width:2.5"/>'
            f'<line x1="{xm}" y1="{y+h}" x2="{xm}" y2="{y+h+10}" class="{cls}" style="stroke-width:2.5"/>'
            + T(xm, y + h + 36, label, f'mid b {tcls}', fs))

def guide(x, y0, y1, cls='sm'): return f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" class="{cls} dash" style="stroke-width:1.5;stroke-opacity:.6"/>'

def svg(h, body, label, y0=0): return f'<svg viewBox="0 {y0} {W} {h-y0}" role="img" aria-label="{label}">' + ''.join(body) + '</svg>'

# ================= A: paper figure, redrawn =================
def var_a():
    xb, xe, y = 130, 740, 220
    b = [grad('b1a-g', '--tgt')]
    b.append(T(40, 50, 'Bebbo invitation', 'b tb', 28))
    b.append(f'<rect x="{xb}" y="68" width="{XEND-xb}" height="20" rx="3" fill="url(#b1a-g)"/>')
    b.append(f'<line x1="{xb}" y1="88" x2="{xb}" y2="{y}" class="sb" style="stroke-width:3"/>')
    for x, lab in [(xb, 'Baseline'), (xe, 'Endline')]:
        b.append(tick(x, y, 36))
        b.append(T(x, y - 52, lab, 'b mid', 32))
    b.append(axis(30, y))
    b.append(bracket(xb, xe, y + 24, '4+ weeks', fs=28))
    return svg(330, b, 'study timeline, paper figure redrawn')

# ================= shared lane drawing (B, E, F, G) =================
def lanes(stage=3, ads=False, R=False, n=False, weeks='4+ weeks', gid='b1x', ads_detail=False, h=440):
    """stage: 1 baseline only, 2 + arms, 3 + endline."""
    xb = 260 if ads else 110
    xe = 760 if ads else 720
    ya = 330                      # axis
    yt, yc, bh = 150, 232, 46     # lane tops, bar height
    b = [grad(gid + 't', '--tgt', mid=0.45), grad(gid + 'c', '--neu', mid=0.45)]
    b.append(axis(30, ya))
    surveys = [(xb, 'Baseline', N_BL, 1), (xe, 'Endline', N_EL, 3)]
    if ads:
        by = 112 if ads_detail else yt
        b.append(f'<rect x="34" y="{by}" width="{xb-64}" height="{(ya-14-by) if ads_detail else (yc+bh-yt)}" rx="6" class="fgs"/>')
        if ads_detail:
            for k, (s, cls, fs) in enumerate([('Meta ads', 'b', 24), ('Facebook,', 'tm', 18), ('Instagram', 'tm', 18),
                                              ('→ Messenger', 'tm', 18), ('chatbot', 'tm', 18), ('parents of a', 'tm', 18), ('child aged 0–6', 'tm', 18)]):
                b.append(T(48, by + 32 + k * 25, s, cls, fs))
        else:
            b.append(T(48, yt + 48, 'Meta ads', 'b', 24))
            b.append(T(48, yt + 78, '→ chatbot', 'tm', 20))
            b.append(T(48, yt + 104, 'survey', 'tm', 20))
        b.append(T(34, ya + 36, 'Recruit', 'b tm', 22))
    if stage >= 2:
        x0 = xb + (30 if R else 0)
        b.append(f'<rect x="{x0}" y="{yt}" width="{XEND-x0}" height="{bh}" rx="4" fill="url(#{gid}t)"/>')
        b.append(f'<rect x="{x0}" y="{yc}" width="{XEND-x0}" height="{bh}" rx="4" fill="url(#{gid}c)"/>')
        b.append(T(x0 + 14, yt + 31, 'Invited to download Bebbo', 'b tc', 23))
        b.append(T(x0 + 14, yc + 31, 'Link to a parenting website', 'b tc', 23))
        b.append(T(x0, yt - 12, 'Treatment', 'b tb', 22))
        b.append(T(x0, yc - 12, 'Control · treatment as usual', 'b tm', 22))
        if stage >= 3:   # right-aligned just left of the endline guide: nothing crosses them
            b.append(T(xe - 14, yt - 12, 'app use logged (tracking link)', 'end tb', 18))
            b.append(T(xe - 14, yc - 12, 'use not observed', 'end tm', 18))
        if R:
            ry = (yt + bh + yc) / 2
            b.append(f'<path d="M{xb} {ry} C{xb+16} {ry} {xb+10} {yt+bh/2} {x0} {yt+bh/2}" class="fn sk w2"/>')
            b.append(f'<path d="M{xb} {ry} C{xb+16} {ry} {xb+10} {yc+bh/2} {x0} {yc+bh/2}" class="fn sk w2"/>')
            b.append(f'<circle cx="{xb}" cy="{ry}" r="18" class="fk"/>' + T(xb, ry + 7, 'R', 'b mid tc', 21))
    for x, lab, nn, st in surveys:
        if stage < st: continue
        b.append(guide(x, 100, ya - 30 if not (R and lab == 'Baseline') else (yt + bh + yc) / 2 - 19, 'sm'))
        b.append(tick(x, ya, 30))
        b.append(T(x, 88, lab, 'b mid', 30))
        if n:
            b.append(T(x, ya + 40, fmt(nn), 'b mid', 30))
            b.append(T(x, ya + 63, 'completed', 'mid tm', 18))
    if stage >= 3:
        b.append(bracket(xb + 6, xe - 6, ya + (80 if n else 22), weeks))
    return svg(h, b, 'study timeline with two arms', y0=52)

def var_b(): return lanes(gid='b1b', h=420)

def var_e():
    s = lanes(ads=True, R=True, ads_detail=True, weeks='4–9 weeks', gid='b1e', h=470)
    return s.replace('</svg>', T(30, 455, 'rolling enrollment, March–October 2023 · $4 gift card per survey', 'tm', 18) + '</svg>')

def var_g(): return lanes(ads=True, R=True, n=True, gid='b1g', h=480)

# ================= C: attrition on the timeline =================
def var_c():
    xb, xe, ya = 210, 720, 340
    sc = 250 / N_START_BL
    bw = 90
    b = [grad('b1c-g', '--tgt')]
    b.append(T(40, 34, 'Bebbo invitation', 'b tb', 22))
    b.append(f'<rect x="{xb}" y="46" width="{XEND-xb}" height="14" rx="3" fill="url(#b1c-g)"/>')
    b.append(axis(30, ya))

    def stack(x, key):
        hs, hb = SR[key] * sc, BG[key] * sc
        return [f'<rect x="{x-bw/2}" y="{ya-hs}" width="{bw}" height="{hs}" class="fk"/>',
                f'<rect x="{x-bw/2}" y="{ya-hs-hb}" width="{bw}" height="{hb}" class="fg"/>']
    hst = N_START_BL * sc
    xs, xc = xb - 52, xb + 52
    b.append(f'<rect x="{xs-bw/2}" y="{ya-hst}" width="{bw}" height="{hst}" class="fn sm w2 dash"/>')
    b.append(T(xs, ya - hst - 10, f'{fmt(N_START_BL)} started', 'mid tm', 19))
    b += stack(xc, 'bl')
    b.append(T(xc, ya - N_BL * sc - 12, fmt(N_BL), 'b mid', 30))
    b += stack(xe, 'el')
    b.append(T(xe, ya - N_EL * sc - 12, fmt(N_EL), 'b mid', 30))
    for x, lab in [(xb, 'Baseline'), (xe, 'Endline')]:
        b.append(T(x, ya + 36, lab, 'b mid', 28))
    b.append(T(xc, ya + 60, 'completed', 'mid tm', 18))
    b.append(T(xe, ya + 60, 'completed', 'mid tm', 18))
    b.append(bracket(xb + 6, xe - 6, ya + 74, '4+ weeks'))
    b.append(f'<rect x="660" y="96" width="20" height="20" class="fk"/>' + T(688, 113, 'Serbia', '', 20))
    b.append(f'<rect x="780" y="96" width="20" height="20" class="fg"/>' + T(808, 113, 'Bulgaria', '', 20))
    return svg(480, b, 'timeline with completed surveys per wave')

# ================= D: what is measured where =================
def var_d():
    xb, xe, ya = 190, 720, 240
    b = [grad('b1d-t', '--tgt', mid=0.45), grad('b1d-c', '--neu', mid=0.45)]
    b.append(f'<path d="M{xb} 64 V52 H{xe} V64" class="fn sk" style="stroke-width:2.5"/>')
    b.append(T((xb + xe) / 2, 40, 'analysis: change from baseline to endline', 'b mid', 22))
    for x, lab in [(xb, 'Baseline'), (xe, 'Endline')]:
        b.append(f'<rect x="{x-120}" y="76" width="240" height="84" rx="6" class="fc sk w2"/>')
        b.append(T(x, 106, '8 outcomes', 'b mid', 24))
        b.append(T(x, 136, 'knowledge, attitudes, practices', 'mid tm', 16))
        b.append(f'<line x1="{x}" y1="160" x2="{x}" y2="{ya}" class="sk" style="stroke-width:3"/>')
        b.append(T(x, ya + 36, lab, 'b mid', 28))
        b.append(f'<rect x="{x-28}" y="{ya-50}" width="56" height="28" rx="4" class="fos"/>' + T(x, ya - 30, '$4', 'b mid to', 18))
    b.append(axis(30, ya))
    b.append(f'<rect x="{xb}" y="{ya+56}" width="{XEND-xb}" height="44" rx="4" fill="url(#b1d-t)"/>')
    b.append(T(xb + 14, ya + 85, 'Treatment: 6 in-app learning events, logged continuously', 'b tc', 20))
    b.append(f'<rect x="{xb}" y="{ya+110}" width="{XEND-xb}" height="44" rx="4" fill="url(#b1d-c)"/>')
    b.append(T(xb + 14, ya + 139, 'Control: website visits not observed', 'b tc', 20))
    b.append(T(30, ya + 184, '$ = gift card paid at the end of each survey', 'tm', 18))
    return svg(440, b, 'timeline with measurements')

# ================= F: progressive build (3 clicks) =================
def var_f():
    pw, ph, s = 470, 235, 0.48
    out = [f'<svg viewBox="0 0 {W} {2*ph+20}" role="img" aria-label="progressive build in three clicks">']
    caps = ['1 · recruit, baseline', '2 · randomize: app vs website', '3 · endline, 4+ weeks later']
    pos = [(0, 0), (pw + 20, 0), ((W - pw) / 2, ph + 20)]
    for k in range(3):
        ox, oy = pos[k]
        inner = lanes(stage=k + 1, ads=True, R=True, n=True, gid=f'b1f{k}', h=480)
        inner = inner[inner.find('>') + 1:-len('</svg>')]
        out.append(f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="6" class="fn sm w1"/>')
        out.append(f'<g transform="translate({ox+8},{oy+28-52*s:.1f}) scale({s})">{inner}</g>')
        out.append(T(ox + 10, oy + 20, 'Click ' + caps[k], 'b s13'))
    out.append('</svg>')
    return ''.join(out)

def card(cls, svgs, title, what, why, src, effort):
    return (f'<article class="card {cls}"><div class="fig">{svgs}</div><h4>{title}</h4><p>{what}</p>'
            f'<p class="why">{why}</p><dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>{effort}</dd></dl></article>')

SRC = 'thesis/chapters/03-bebbo/body.tex'
FU = ' A follow-up wave was attempted; not analysed here.'
cards = [
 card('wide', var_a(), 'B1-A · Paper figure, redrawn',
      'Fig. C3 cut to the two surveys the defense uses: baseline and endline on one axis, 4+ weeks apart, with the invitation fading out from baseline.',
      'Familiar and quick. Purple becomes the deck blue (the palette has no purple; blue = Bebbo arm on every B1 card). The bar is relabelled "Bebbo invitation": a one-time push whose use decays. It does not show the control arm.' + FU,
      f'{SRC} l.43, l.166; paper/f_bb_design.png', 'low'),
 card('wide', var_b(), 'B1-B · Two arms on one axis',
      'Each arm gets a lane on the same baseline→endline axis. Treatment: invited to download Bebbo, with app use logged through the tracking link. Control: a link to a static parenting website, with use not observed.',
      'The paper figure plus the counterfactual. The audience sees that the comparison is app vs website, not app vs nothing, and that only the app side has usage data.',
      f'{SRC} l.180–182, l.186, l.198, l.211–213', 'low'),
 card('wide', var_c(), 'B1-C · Attrition on the timeline',
      'Bars split Serbia / Bulgaria: 9,715 started baseline (ghost bar), 5,077 completed it (Serbia 3,352, Bulgaria 1,725), and 1,894 completed endline (Serbia 1,270, Bulgaria 624).',
      'Shows the online-panel attrition honestly, on the timeline itself. Caveat: the prose at l.261 (52% / 54%) does not match the table ratios (48% / 59% stage attrition). Quote counts, not those percentages. Counts are before the 9-week exclusion (l.272), so they differ slightly from regression Ns (e.g. 1,903).' + FU,
      'Attrition tables: Pooled / Serbia / Bulgaria (03-bebbo/descriptives/tables); body.tex l.261', 'low'),
 card('wide', var_d(), 'B1-D · What is measured where',
      'The 8 survey outcomes (knowledge, attitudes, practices) at baseline and endline. A bracket marks the analysed change. Underneath, the continuous app-event stream exists only for the treatment arm. A $4 gift card is paid at each survey.',
      'Answers "what is your data?" in one picture: surveys are snapshots, app logs are a stream on one side only. More text than the others. Drop the $ badges if it feels busy.',
      f'{SRC} l.43, l.142, l.202, l.340–349', 'low–medium'),
 card('wide', var_e(), 'B1-E · Recruitment first, randomization marked',
      'Adds a "Recruit" segment before baseline (Meta ads → Messenger chatbot, parents of a child 0–6) and an R node at the end of baseline that splits into the two arms. The gap is labelled 4–9 weeks, the window kept after exclusions.',
      'Connects to Ch1/Ch2 (same Meta + chatbot pipeline) and makes "randomized at the end of baseline" visible. "4–9 weeks" is more precise than "4+" but asks for a footnote: people past 9 weeks were dropped; median gap 29 days.',
      f'{SRC} l.140, l.142, l.162, l.164, l.166, l.178, l.272; Time Gap Descriptives table', 'low'),
 card('wide', var_f(), 'B1-F · Progressive build (3 clicks)',
      'Click 1: recruitment + baseline (5,077). Click 2: R splits into the app and website lanes. Click 3: endline after 4+ weeks (1,894), with "app use logged / use not observed".',
      'Builds B1-G in the order you narrate it. Each click adds one idea, so you never talk over a full diagram. Implement as 3 overlay states of the same SVG.',
      'same as B1-G', 'low (reuses G)'),
 card('wide rec', var_g(), 'B1-G · Two arms + Ns + recruitment <span class="pill">Recommended</span>',
      'Combines B, C and E on one axis: Meta-ads recruitment, R at baseline, the app and website lanes, and completed-survey counts under each tick (5,077 → 1,894).',
      'The paper timeline is still recognisable, and it now answers the committee\'s three usual questions: who, compared with what, and how many stayed. Ns are pooled table counts (before the 9-week exclusion).' + FU,
      f'{SRC} l.140, l.180–186, l.198; Attrition: Pooled table', 'low'),
]
open(OUT, 'w', encoding='utf-8').write('\n'.join(cards) + '\n')
print('wrote', OUT)
