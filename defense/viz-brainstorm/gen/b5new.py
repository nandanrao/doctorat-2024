"""B5 new options: Bebbo endline regression results (ITT / TOT), in the malaria M4/M8 house style.

Writes gen/b5new.fragment.html (cards only; does NOT touch index.html), gen/preview/b5new.html (all cards with
index.html's <style>) and gen/preview/b5new-*.html (one 960-wide page per figure, for slide-size checks).
Data: ../../data/bebbo/itt_tot.csv, made by data/bebbo/itt_tot.py, which re-estimates the thesis regressions at full
precision and checks every coefficient, SE, N and FDR p against the thesis tables (0 mismatches).
Re-runnable. Run from defense/viz-brainstorm/:  python3 gen/b5new.py
"""
import csv, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
R = list(csv.DictReader(open(os.path.join(HERE, '..', '..', 'data', 'bebbo', 'itt_tot.csv'))))
for r in R:
    for k, v in r.items():
        if k not in ('sample', 'outcome', 'domain', 'model'): r[k] = float(v)
G = {(r['sample'], r['model'], r['outcome']): r for r in R}

DOM = [('Knowledge & awareness', ['health_knw', 'dev_knw_recog']),
       ('Confidence & attitudes', ['confidence', 'attitude']),
       ('Practices', ['was_breastfed', 'practices_24', 'practices_agree', 'practices_hostility'])]
LAB = {'health_knw': 'Vaccine knowledge', 'dev_knw_recog': 'Child dev. knowledge', 'confidence': 'Parenting confidence',
       'attitude': 'Attitude to phys. punishment', 'was_breastfed': 'Breastfed', 'practices_24': 'Activities past 24h',
       'practices_agree': 'Positive practices', 'practices_hostility': 'Hostile practices'}
SUB = {'health_knw': 'knows when next vaccine is due · 0–2 only', 'dev_knw_recog': 'share of 4 monitoring items',
       'confidence': 'mean, 1–4', 'attitude': '1–4, 4 = rejects it', 'was_breastfed': 'yes/no, past 24h · 0–2 only',
       'practices_24': 'of 6 activities with the child', 'practices_agree': 'mean, 1–4',
       'practices_hostility': '1–4, 4 = least hostile'}
PCT = {'health_knw', 'dev_knw_recog', 'was_breastfed'}
SCALE = {'confidence': '/4', 'attitude': '/4', 'practices_24': '/6', 'practices_agree': '/4', 'practices_hostility': '/4'}
TARGET = 0.15  # thesis body.tex l.228: powered for 0.5 SD of the change among the ~30% who used the app -> 0.5 x 0.30 on the ITT scale

def nat(o, v, se=None):  # effect in natural units
    if o in PCT: s = f'{v*100:+.1f} pp'; e = f'({se*100:.1f})' if se is not None else ''
    else: s = f'{v:+.2f}'; e = f'({se:.2f})' if se is not None else ''
    return s.replace('-', '−'), e
def cm(o, v): return f'{v*100:.0f}%' if o in PCT else f'{v:.2f}{SCALE[o]}'
def pf(p): return f'{p:.3f}'
def sd(v, d=2): return f'{v:+.{d}f}'.replace('-', '−')
def t(x, y, s, cls='', st=''):
    return f'<text x="{x:.1f}" y="{y:.1f}"' + (f' class="{cls}"' if cls else '') + (f' style="{st}"' if st else '') + f'>{s}</text>'
def svg(w, h, label, body): return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{"".join(body)}</svg>'

SRC_ITT = 'thesis tables “Pooled: OLS - Endline - {Knowledge and Awareness, Confidence and Attitudes, Practices}” (Tables in ch. 3 §Findings); body.tex l.338–358; re-estimated at full precision in data/bebbo/itt_tot.py (matches every coef, SE, N and adjusted p)'
SRC_TOT = 'thesis appendix tables “Pooled: 2SLS - Endline - …” (+ the OLS tables); body.tex l.357; data/bebbo/itt_tot.csv'
SPEC = 'ITT · OLS · y<tspan baseline-shift="sub" font-size="10">i,end</tspan> − y<tspan baseline-shift="sub" font-size="10">i,base</tspan> = α + β·T<tspan baseline-shift="sub" font-size="10">i</tspan> + γ′X<tspan baseline-shift="sub" font-size="10">i</tspan> + country + ε · 8 demographic controls · classical SE · 95% CI'

cards = []
def card(fig, h, p, why, src, eff='done', wide=True, cid=''):
    cards.append(f'<article class="card{" wide" if wide else ""}" id="{cid}"><div class="fig">{fig}</div><h4>{h}</h4><p>{p}</p>'
                 f'<p class="why">{why}</p><dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>{eff}</dd></dl></article>')

def rows_layout(y0, dh=22, rh=38):
    """yield (kind, y, payload): domain headers then outcome rows."""
    y = y0; out = []
    for d, os_ in DOM:
        out.append(('dom', y, d)); y += dh
        for o in os_:
            out.append(('row', y, o)); y += rh
    return out, y

# ======================================================================================= B5-A forest plot (ITT)
W, H = 960, 540; b = []
PX0, PX1, LO, HI = 262, 585, -0.30, 0.30
X = lambda v: PX0 + (PX1 - PX0) * (v - LO) / (HI - LO)
b.append(t(24, 30, 'Encouragement to use Bebbo: no detectable effect on any of the 8 outcomes', 'b', 'font-size:20px'))
b.append(t((PX0 + PX1) / 2, 60, 'ITT effect, SD of the change (95% CI)', 'mid tm s13'))
COLS = [(648, 'Effect', 'natural units'), (722, 'p', 'raw'), (782, 'p', 'FDR-adjusted'), (858, 'Control', 'endline mean'), (936, 'N', '')]
for x, a, s in COLS:
    b.append(t(x, 60, a, ('end' if a == 'N' else 'mid') + ' b s13'))
    if s: b.append(t(x, 75, s, 'mid tm s12'))
lay, yend = rows_layout(98)
ytop, ybot = 84, yend - 16
b.append(f'<line x1="{X(0):.1f}" x2="{X(0):.1f}" y1="{ytop}" y2="{ybot}" class="sm w1" stroke-dasharray="3 3"/>')
for kind, y, v in lay:
    if kind == 'dom':
        b.append(t(24, y + 4, v, 'tm s13 b'))
        b.append(f'<line x1="24" x2="936" y1="{y-12}" y2="{y-12}" class="sm w1" stroke-opacity=".35"/>')
        continue
    o = v; r = G[('Pooled', 'ITT', o)]
    b.append(t(24, y + 2, LAB[o], 'b', 'font-size:15px')); b.append(t(24, y + 17, SUB[o], 'tm s12'))
    yy = y + 4
    b.append(f'<line x1="{X(r["lo95_sdchg"]):.1f}" x2="{X(r["hi95_sdchg"]):.1f}" y1="{yy}" y2="{yy}" class="sk w2"/>'
             f'<circle cx="{X(r["est_sdchg"]):.1f}" cy="{yy}" r="5" class="fk"/>')
    b.append(t(X(r['hi95_sdchg']) + 6, yy + 4, sd(r['est_sdchg']), 's12 tm'))
    e, _ = nat(o, r['est'])
    b.append(t(648, yy + 5, e, 'mid s13'))
    b.append(t(722, yy + 5, pf(r['p_raw']), 'mid s13 ' + ('b' if r['p_raw'] < 0.05 else 'tm')))
    b.append(t(782, yy + 5, pf(r['p_bh']), 'mid s13 tm'))
    b.append(t(858, yy + 5, cm(o, r['control_mean_endline']), 'mid s13 tm'))
    b.append(t(936, yy + 5, f'{int(r["n"]):,}', 'end s13 ' + ('b' if r['n'] < 1000 else 'tm')))
for v in (-0.3, -0.15, 0, 0.15, 0.3):
    b.append(t(X(v), ybot + 14, sd(v) if v else '0', 'mid tm s12'))
b.append(t(24, H - 32, SPEC + ' · pooled Serbia + Bulgaria, endline', 'tm s12'))
b.append(t(24, H - 14, 'p FDR: Benjamini–Hochberg across the 8 outcomes, as reported in the thesis. Bold p: raw p < 0.05. Bold N: outcomes asked only of parents of 0–2-year-olds.', 'tm s12'))
A = svg(W, H, 'forest plot of the Bebbo ITT effects', b)
card(A, 'B5-A · Forest plot: eight outcomes, ITT, <span class="pill">Recommended</span>',
     'The M4-A2 grammar with one ink row per outcome, grouped by domain (knowledge & awareness, confidence & attitudes, practices). The axis is in SD of the endline − baseline change, so outcomes measured on different scales (yes/no, 1–4, 0–6) can share one axis. This is also the unit of the thesis power analysis. On the right: the effect in natural units, raw and FDR-adjusted p, the control group\'s endline level, and N.',
     'Two outcomes have raw p &lt; 0.05 (attitude 0.039, activities 0.025); both rise to 0.157 after FDR. The slide shows this openly so the committee does not have to find it. The two 0–2-only outcomes (vaccine knowledge, breastfed) have about a third of the N and the widest CIs.',
     SRC_ITT, 'done', cid='b5new-a')

# ======================================================================================= B5-B matching table
th = 'style="text-align:center;padding:4px 8px"'; rows = ''
for d, os_ in DOM:
    rows += f'<tr><td colspan="7" style="padding-top:7px;color:var(--mut);font-size:13px;{"border-top:1px solid var(--rule)" if d != DOM[0][0] else ""}">{d}</td></tr>'
    for o in os_:
        r = G[('Pooled', 'ITT', o)]; e, se = nat(o, r['est'], r['se'])
        rows += (f'<tr><td style="padding:3px 10px 3px 0"><b>{LAB[o]}</b><br><span style="color:var(--mut);font-size:13px">{SUB[o]}</span></td>'
                 f'<td style="text-align:center">{e}<br><span style="color:var(--mut)">{se}</span></td>'
                 f'<td style="text-align:center">{sd(r["est_sdchg"])}<br><span style="color:var(--mut);font-size:13px">[{sd(r["lo95_sdchg"])}, {sd(r["hi95_sdchg"])}]</span></td>'
                 f'<td style="text-align:center;{"font-weight:700" if r["p_raw"] < .05 else ""}">{pf(r["p_raw"])}</td>'
                 f'<td style="text-align:center">{pf(r["p_bh"])}</td>'
                 f'<td style="text-align:center;color:var(--mut)">{cm(o, r["control_mean_endline"])}</td>'
                 f'<td style="text-align:right;color:var(--mut);{"font-weight:700" if r["n"] < 1000 else ""}">{int(r["n"]):,}</td></tr>')
TB = f'''<div style="font-size:15px;line-height:1.22;padding:6px 4px"><table style="border-collapse:collapse;width:100%;border-top:2px solid var(--ink);border-bottom:2px solid var(--ink)">
<tr style="border-bottom:1px solid var(--ink)"><th style="text-align:left;padding:6px 0">Outcome</th><th {th}>ITT effect<br><span style="font-weight:400;color:var(--mut);font-size:13px">natural units (SE)</span></th><th {th}>In SD of change<br><span style="font-weight:400;color:var(--mut);font-size:13px">[95% CI]</span></th><th {th}>p<br><span style="font-weight:400;color:var(--mut);font-size:13px">raw</span></th><th {th}>p<br><span style="font-weight:400;color:var(--mut);font-size:13px">FDR-adjusted</span></th><th {th}>Control<br><span style="font-weight:400;color:var(--mut);font-size:13px">endline mean</span></th><th style="text-align:right;padding:4px 0">N</th></tr>{rows}</table>
<p style="font-size:12px;color:var(--mut);margin:6px 0 0">ITT · OLS · <i>y<sub>i,end</sub> − y<sub>i,base</sub> = α + β T<sub>i</sub> + γ′X<sub>i</sub> + country + ε<sub>i</sub></i> · 8 demographic controls (child-age control dropped for the 0–2-only outcomes) · classical SE · pooled Serbia + Bulgaria, endline (4–9 weeks after baseline). pp = percentage points. FDR = Benjamini–Hochberg across the 8 outcomes (the thesis’s “Adjusted Treatment p-value”; the thesis tables put stars on the adjusted p, so they show none). Bold: raw p &lt; 0.05; N bold = parents of 0–2-year-olds only.</p></div>'''
card(TB, 'B5-B · The matching table (the click after B5-A)',
     'Same rows and columns as B5-A: β (SE) in natural units, the same in SD of the change with the 95% CI, raw and FDR-adjusted p, the control group\'s endline mean, and N. All three thesis OLS tables on one slide.',
     'Click after B5-A. The thesis tables round to two decimals and print only the adjusted p, so 0.12 (0.05) with no stars looks odd. This table shows the raw p next to it (0.025) and says in the footnote that the stars were on the adjusted p. Numbers are re-estimated from the data and match the thesis tables exactly.',
     SRC_ITT, 'done (HTML table; for Beamer: booktabs)', cid='b5new-b')

# ======================================================================================= B5-C ITT and TOT
W, H = 960, 540; b = []
PX0, PX1, LO, HI = 262, 640, -0.70, 0.90
X = lambda v: PX0 + (PX1 - PX0) * (v - LO) / (HI - LO)
fs = sum(G[('Pooled', 'ITT', o)]['first_stage'] for _, os_ in DOM for o in os_) / 8
rat = [G[('Pooled', 'TOT', o)]['se'] / G[('Pooled', 'ITT', o)]['se'] for _, os_ in DOM for o in os_]
b.append(t(24, 30, f'Scaled to app users (TOT), every interval is {min(rat):.0f}–{max(rat):.1f} times wider', 'b', 'font-size:20px'))
b.append(t((PX0 + PX1) / 2, 60, 'effect, SD of the change (95% CI)', 'mid tm s13'))
for x, a, s in [(710, 'ITT', 'SD'), (782, 'TOT', 'SD'), (862, 'TOT p', 'FDR-adjusted'), (936, 'N', '')]:
    b.append(t(x, 60, a, ('end' if a == 'N' else 'mid') + ' b s13'))
    if s: b.append(t(x, 75, s, 'mid tm s12'))
lay, yend = rows_layout(98)
ytop, ybot = 84, yend - 12
b.append(f'<rect x="{X(-0.5):.1f}" y="{ytop}" width="{X(0.5)-X(-0.5):.1f}" height="{ybot-ytop}" class="fgs"/>')
b.append(f'<line x1="{X(0):.1f}" x2="{X(0):.1f}" y1="{ytop}" y2="{ybot}" class="sm w1" stroke-dasharray="3 3"/>')
for kind, y, v in lay:
    if kind == 'dom':
        b.append(t(24, y + 4, v, 'tm s13 b')); b.append(f'<line x1="24" x2="936" y1="{y-12}" y2="{y-12}" class="sm w1" stroke-opacity=".35"/>'); continue
    o = v; ri = G[('Pooled', 'ITT', o)]; rt = G[('Pooled', 'TOT', o)]
    b.append(t(24, y + 2, LAB[o], 'b', 'font-size:15px')); b.append(t(24, y + 17, SUB[o], 'tm s12'))
    for k, (r, cls) in enumerate(((ri, 'k'), (rt, 'g'))):
        yy = y - 2 + k * 12
        b.append(f'<line x1="{X(r["lo95_sdchg"]):.1f}" x2="{X(r["hi95_sdchg"]):.1f}" y1="{yy}" y2="{yy}" class="s{cls} w2"/>')
        b.append(f'<circle cx="{X(r["est_sdchg"]):.1f}" cy="{yy}" r="{4.5 if k == 0 else 4}" class="{"fk" if k == 0 else "fc sg w2"}"/>')
    b.append(t(710, y + 9, sd(ri['est_sdchg']), 'mid s13'))
    b.append(t(782, y + 9, sd(rt['est_sdchg']), 'mid s13 tm'))
    b.append(t(862, y + 9, pf(rt['p_bh']), 'mid s13 tm'))
    b.append(t(936, y + 9, f'{int(rt["n"]):,}', 'end s13 tm'))
for v in (-0.5, 0, 0.5):
    b.append(t(X(v), ybot + 14, sd(v, 1) if v else '0', 'mid tm s12'))
b.append(f'<line x1="24" x2="44" y1="{H-56}" y2="{H-56}" class="sk w2"/><circle cx="34" cy="{H-56}" r="4.5" class="fk"/>')
b.append(t(52, H - 52, 'ITT: effect of being encouraged', 's12'))
b.append(f'<line x1="240" x2="260" y1="{H-56}" y2="{H-56}" class="sg w2"/><circle cx="250" cy="{H-56}" r="4" class="fc sg w2"/>')
b.append(t(268, H - 52, 'TOT (2SLS): effect of using the app, “used” instrumented by encouragement', 's12 tm'))
b.append(f'<rect x="740" y="{H-62}" width="22" height="11" class="fgs"/>')
b.append(t(768, H - 52, '±0.5 SD: design target', 's12 tm'))
b.append(t(24, H - 32, f'First stage: encouragement raised “used the app” (≥1 learning event) from 0% (control; use not tracked) to {fs*100:.0f}%, so TOT ≈ ITT ÷ {fs:.2f} ≈ {1/fs:.1f} × ITT, CI included.', 'tm s12'))
b.append(t(24, H - 14, 'Same controls and sample as the ITT; classical (ivreg) SE; FDR across the 8 outcomes. The TOT assumes encouragement works only through app use (exclusion).', 'tm s12'))
C = svg(W, H, 'ITT and TOT forest plot', b)
card(C, 'B5-C · ITT and TOT on the same rows',
     'Each outcome has two rows: ITT (ink, filled) and TOT (grey, hollow) from the thesis’s 2SLS tables, on one axis in SD of the change. The band is now ±0.5 SD, the medium effect among users that the design targeted. The footer gives the first stage (29% used the app) and says the TOT is the ITT scaled by 1/0.29.',
     'Makes the take-up story visible: the TOT is the same estimate stretched 3–3.5×, CI included, so it cannot be "more significant" than the ITT. The adjusted p values are almost identical (0.157 → 0.162). Five of eight TOT CIs still exclude +0.5 SD on users. Use as backup, or as the bridge to the take-up result.',
     SRC_TOT, 'done', cid='b5new-c')

# ======================================================================================= B5-D model
W, H = 960, 400; b = []
b.append(t(24, 30, 'The model (Bebbo, endline)', 'b', 'font-size:18px'))
sub = lambda s, fz=20: f'<tspan font-size="{fz}" baseline-shift="sub">{s}</tspan>'
b.append(t(480, 100, f'y{sub("i,end")} − y{sub("i,base")} = α + β T{sub("i")} + γ′X{sub("i")} + ε{sub("i")}', 'mid', 'font-size:34px;font-family:var(--serif);font-style:italic'))
DR = [('β', 'intent-to-treat effect of being encouraged to use Bebbo (assignment, not use)'),
      (f'T{sub("i", 11)}', '1 if randomized to the Bebbo invitation at the end of baseline; control got a static parenting website'),
      ('y', 'the change, endline (4–9 weeks after baseline) minus baseline, for the same person; 8 outcomes in 3 domains'),
      (f'X{sub("i", 11)}', 'woman, university, dominant language, is parent, child 0–2 vs 2–6*, # children, parent ≤ 35, urban; + country'),
      ('ε', 'classical (homoskedastic) standard errors; individual randomization, no clustering'),
      ('Inference', 'Benjamini–Hochberg FDR across the 8 outcomes (“Adjusted Treatment p-value”)'),
      ('Sample', 'pooled Serbia + Bulgaria, endline: N = 1,900–1,996; 682–719 for the 0–2-only outcomes'),
      ('TOT', '2SLS: “used the app” (≥ 1 learning event) instrumented by T; first stage 0.29')]
for i, (k, v) in enumerate(DR):
    yy = 150 + i * 28
    b.append(t(200, yy, k, 'end b', f'font-family:var(--serif);font-style:{"italic" if i < 5 else "normal"}') + t(216, yy, v, 's13'))
b.append(t(216, H - 14, '* child-age control dropped for vaccine knowledge and breastfeeding (asked only of parents of 0–2-year-olds)', 'tm s12'))
D = svg(W, H, 'the regression model', b)
card(D, 'B5-D · The model, spelled out',
     'The equation as written in the thesis (body.tex l.341–343) and as estimated in regressions.R: a change-score regression. The outcome is the endline − baseline difference; baseline is not entered as a regressor. One line per term: what T is (the encouragement), what the control arm got (a static website, so "treatment as usual"), the controls, the SEs, the FDR adjustment, N and the TOT.',
     'A 20-second slide before B5-A, or backup. Note: this is a change score, not ANCOVA (y on T + baseline y). If someone asks, ANCOVA is usually more efficient, and with randomization both are unbiased. The SEs are classical, not robust. Both are fair questions; the slide states them rather than hiding them.',
     'body.tex l.338–358; vlab-research/projects/bebbo/code/regressions.R (run_regression, run_tot_regression, pick_controls), data.R (control_cols)', 'done', cid='b5new-d')

# ======================================================================================= B5-E Serbia | Bulgaria
W, H = 960, 540; b = []
LO, HI = -0.45, 0.60
P = {'Serbia': (238, 488, 540), 'Bulgaria': (612, 862, 914)}
b.append(t(24, 30, 'By country: the same null in Serbia and in Bulgaria', 'b', 'font-size:20px'))
for c, (a, z, px) in P.items():
    b.append(t((a + z) / 2, 58, c, 'mid b', 'font-size:16px')); b.append(t((a + z) / 2, 74, 'ITT, SD of the change (95% CI)', 'mid tm s12'))
    b.append(t(px, 58, 'p', 'mid b s13')); b.append(t(px, 74, 'FDR · N', 'mid tm s12'))
lay, yend = rows_layout(98)
ytop, ybot = 84, yend - 12
for c, (a, z, px) in P.items():
    X = lambda v, a=a, z=z: a + (z - a) * (v - LO) / (HI - LO)
    b.append(f'<rect x="{X(-TARGET):.1f}" y="{ytop}" width="{X(TARGET)-X(-TARGET):.1f}" height="{ybot-ytop}" class="fgs"/>')
    b.append(f'<line x1="{X(0):.1f}" x2="{X(0):.1f}" y1="{ytop}" y2="{ybot}" class="sm w1" stroke-dasharray="3 3"/>')
    for v in (-0.3, 0, 0.3): b.append(t(X(v), ybot + 14, sd(v, 1) if v else '0', 'mid tm s12'))
for kind, y, v in lay:
    if kind == 'dom':
        b.append(t(24, y + 4, v, 'tm s13 b')); b.append(f'<line x1="24" x2="936" y1="{y-12}" y2="{y-12}" class="sm w1" stroke-opacity=".35"/>'); continue
    o = v
    b.append(t(24, y + 2, LAB[o], 'b', 'font-size:15px')); b.append(t(24, y + 17, SUB[o], 'tm s12'))
    yy = y + 4
    for c, (a, z, px) in P.items():
        X = lambda v, a=a, z=z: a + (z - a) * (v - LO) / (HI - LO)
        r = G[(c, 'ITT', o)]; pr = G[('Pooled', 'ITT', o)]
        b.append(f'<line x1="{X(pr["est_sdchg"]):.1f}" x2="{X(pr["est_sdchg"]):.1f}" y1="{yy-8}" y2="{yy+8}" class="sg w2"/>')
        b.append(f'<line x1="{X(r["lo95_sdchg"]):.1f}" x2="{X(r["hi95_sdchg"]):.1f}" y1="{yy}" y2="{yy}" class="sk w2"/><circle cx="{X(r["est_sdchg"]):.1f}" cy="{yy}" r="4.5" class="fk"/>')
        b.append(t(px, yy + 1, pf(r['p_bh']), 'mid s13 ' + ('b' if r['p_bh'] < 0.1 else 'tm')))
        b.append(t(px, yy + 15, f'{int(r["n"]):,}', 'mid s12 tm'))
b.append(f'<line x1="30" x2="30" y1="{H-62}" y2="{H-48}" class="sg w2"/>')
b.append(t(40, H - 51, 'pooled estimate, for reference', 's12 tm'))
b.append(f'<rect x="250" y="{H-61}" width="22" height="11" class="fgs"/>')
b.append(t(280, H - 51, f'±{TARGET} SD design target · bold p: FDR-adjusted p < 0.10', 's12 tm'))
b.append(t(24, H - 32, 'Same model without the country term; FDR across the 8 outcomes within each country. Serbia excludes respondents who got a mis-coded', 'tm s12'))
b.append(t(24, H - 14, '(“switched”) endline survey, as in the thesis; the pooled sample keeps them. Bulgaria: low p on the baseline balance omnibus test.', 'tm s12'))
E = svg(W, H, 'Serbia and Bulgaria side by side', b)
sv = G[('Serbia', 'ITT', 'health_knw')]
card(E, 'B5-E · Serbia | Bulgaria side by side',
     'Two panels on the same axis, one row per outcome. The grey tick marks the pooled estimate. FDR p and N are given for each country. The thesis reports both countries in the appendix; this puts them on one slide.',
     f'Backup for "is the pooled null hiding a country effect?" Mostly no. One cell stands out: vaccine knowledge in Serbia, {sd(sv["est_sdchg"])} SD ({sv["est"]*100:+.1f} pp), raw p = {sv["p_raw"]:.3f}, FDR p = {sv["p_bh"]:.3f}, N = {int(sv["n"])}. That is the only adjusted p below 0.10 in the endline tables (with its TOT twin, 0.095). Bulgaria goes the other way ({sd(G[("Bulgaria","ITT","health_knw")]["est_sdchg"])}). Be ready to call it a subgroup of a 0–2-only outcome, after a multiple-testing correction within the country only.',
     'thesis appendix tables “Serbia: OLS - Endline - …”, “Bulgaria: OLS - Endline - …”; data/bebbo/itt_tot.csv', 'done', cid='b5new-e')

# ======================================================================================= B5-F precision
W, H = 960, 540; b = []
PX0, PX1, LO, HI = 262, 640, -0.25, 0.30
X = lambda v: PX0 + (PX1 - PX0) * (v - LO) / (HI - LO)
b.append(t(24, 30, 'How precise is the null? For five of eight outcomes, the target effect is ruled out', 'b', 'font-size:20px'))
b.append(t((PX0 + PX1) / 2, 60, 'ITT, SD of the change: 95% CI and the ex-post MDE', 'mid tm s13'))
for x, a, s in [(708, 'MDE', '80% power'), (790, 'CI upper', 'bound'), (880, 'Rules out', f'+{TARGET} SD?')]:
    b.append(t(x, 60, a, 'mid b s13')); b.append(t(x, 75, s, 'mid tm s12'))
lay, yend = rows_layout(98)
ytop, ybot = 84, yend - 12
b.append(f'<line x1="{X(0):.1f}" x2="{X(0):.1f}" y1="{ytop}" y2="{ybot}" class="sm w1" stroke-dasharray="3 3"/>')
b.append(f'<line x1="{X(TARGET):.1f}" x2="{X(TARGET):.1f}" y1="{ytop}" y2="{ybot}" class="sk w2"/>')
b.append(t(X(TARGET) + 5, ytop + 8, f'design target +{TARGET}', 's12 b'))
nyes = 0
for kind, y, v in lay:
    if kind == 'dom':
        b.append(t(24, y + 4, v, 'tm s13 b')); b.append(f'<line x1="24" x2="936" y1="{y-12}" y2="{y-12}" class="sm w1" stroke-opacity=".35"/>'); continue
    o = v; r = G[('Pooled', 'ITT', o)]
    b.append(t(24, y + 2, LAB[o], 'b', 'font-size:15px')); b.append(t(24, y + 17, SUB[o], 'tm s12'))
    yy = y + 4
    b.append(f'<rect x="{X(0):.1f}" y="{yy-7}" width="{X(r["mde80_sdchg"])-X(0):.1f}" height="14" class="fgs"/>')
    b.append(f'<line x1="{X(r["lo95_sdchg"]):.1f}" x2="{X(r["hi95_sdchg"]):.1f}" y1="{yy}" y2="{yy}" class="sk w2"/><circle cx="{X(r["est_sdchg"]):.1f}" cy="{yy}" r="4.5" class="fk"/>')
    yes = r['hi95_sdchg'] < TARGET; nyes += yes
    b.append(t(708, yy + 5, f'{r["mde80_sdchg"]:.2f}', 'mid s13 ' + ('b' if r['mde80_sdchg'] > TARGET else 'tm')))
    b.append(t(790, yy + 5, sd(r['hi95_sdchg']), 'mid s13 tm'))
    b.append(t(880, yy + 5, 'yes' if yes else 'no', 'mid s13 ' + ('tm' if yes else 'b')))
for v in (-0.2, -0.1, 0, 0.1, 0.2, 0.3):
    b.append(t(X(v), ybot + 14, sd(v, 1) if v else '0', 'mid tm s12'))
b.append(f'<rect x="24" y="{H-61}" width="22" height="11" class="fgs"/>')
b.append(t(54, H - 51, 'ex-post minimum detectable effect, ITT (80% power, 5% two-sided) = 2.8 × SE', 'tm s12'))
b.append(t(24, H - 32, f'Design target: 0.5 SD among app users × 30% take-up = {TARGET} SD on the ITT scale (thesis §Power Analysis). “Rules out” = upper end of the 95% CI below +{TARGET}.', 'tm s12'))
b.append(t(24, H - 14, 'Bold MDE: above the target, so underpowered for it. These are the two outcomes asked only of parents of 0–2-year-olds (N ≈ 700).', 'tm s12'))
F = svg(W, H, 'precision of the null', b)
card(F, 'B5-F · Precision: what effect can we rule out?',
     'Same eight rows. Each row has its 95% CI, a grey bar from 0 to the ex-post MDE (80% power, 5%), and a vertical line at the +0.15 SD design target. On the right: the MDE, the upper CI bound, and whether the target is ruled out.',
     f'The "is this a precise null or an uninformative one?" slide. For {nyes} of 8 outcomes the CI excludes +0.15 SD. The MDE is about 0.13 SD on the six full-sample outcomes and 0.21–0.22 SD on the two 0–2-only outcomes. That qualifies the thesis line "well powered … to detect 0.5 SD among the 30%": it holds for six outcomes, not for vaccine knowledge or breastfeeding. Attitude and activities fail to rule it out for the opposite reason: their point estimates are about +0.10.',
     SRC_ITT + '; body.tex l.224–229 (power)', 'done', cid='b5new-f')

# ======================================================================================= B5-G FDR adjustment (Benjamini–Hochberg)
W, H = 960, 450; b = []
import math
pts = sorted([(G[('Pooled', 'ITT', o)]['p_raw'], o) for _, os_ in DOM for o in os_])
PX0, PX1, PY0, PY1 = 90, 560, 70, 350  # y: log10 p from 1 (top) to 0.005 (bottom)
LY0, LY1 = 0, math.log10(0.005)
Y = lambda p: PY0 + (PY1 - PY0) * (math.log10(p) - LY0) / (LY1 - LY0)
Xr = lambda k: PX0 + (PX1 - PX0) * (k - 0.5) / 8
b.append(t(24, 30, 'Why two raw p < 0.05 become 0.157: the Benjamini–Hochberg step-up, 8 outcomes', 'b', 'font-size:20px'))
for p in (1, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01):
    b.append(f'<line x1="{PX0}" x2="{PX1}" y1="{Y(p):.1f}" y2="{Y(p):.1f}" class="sm w1 grid"/>')
    b.append(t(PX0 - 8, Y(p) + 4, f'{p:g}', 'end tm s12'))
b.append(t(24, PY0 - 16, 'raw p (log scale)', 'tm s12'))
b.append(f'<line x1="{PX0}" x2="{PX1}" y1="{Y(0.05):.1f}" y2="{Y(0.05):.1f}" class="sm w1" stroke-dasharray="5 4"/>')
for q, cls in ((0.10, 'sk w2'), (0.05, 'sk w1')):
    pts_ = ' '.join(f'{Xr(k):.1f},{Y(q*k/8):.1f}' for k in range(1, 9))
    b.append(f'<polyline points="{pts_}" class="fn {cls}"/>')
    b.append(t(Xr(8) + 8, Y(q) + 4, f'Benjamini–Hochberg, FDR {q:.0%}', 's12 b' if q == .1 else 's12'))
b.append(t(Xr(6.3), Y(0.05 * 6.3 / 8) + 20, 'Benjamini–Hochberg line: p ≤ FDR × k / 8', 'mid s12'))
LX = 650
b.append(t(LX, 66, 'k', 'mid b s13')); b.append(t(LX + 14, 66, 'outcome', 'b s13')); b.append(t(936, 66, 'raw → FDR p', 'end b s13'))
for k, (p, o) in enumerate(pts, 1):
    rr = G[('Pooled', 'ITT', o)]
    b.append(f'<circle cx="{Xr(k):.1f}" cy="{Y(p):.1f}" r="5.5" class="fk"/>')
    b.append(t(Xr(k), Y(p) - 10, f'{p:.3f}', 'mid s12 ' + ('b' if p < .05 else 'tm')))
    b.append(t(Xr(k), PY1 + 18, str(k), 'mid tm s12'))
    yy = 92 + (k - 1) * 26
    b.append(t(LX, yy, str(k), 'mid s13 tm')); b.append(t(LX + 14, yy, LAB[o].replace('punishment', 'pun.'), 's13' + (' b' if p < .05 else '')))
    b.append(t(936, yy, f'{p:.3f} → {rr["p_bh"]:.3f}', 'end s13 ' + ('b' if p < .05 else 'tm')))
b.append(t((PX0 + PX1) / 2, PY1 + 34, 'rank k of the raw p-value', 'mid tm s12'))
b.append(t(24, H - 14, 'None is, at FDR 5% or 10%: the smallest adjusted p is 0.039 × 8 / 2 = 0.157.', 'tm s12'))
b.append(t(24, H - 32, 'Pooled ITT, endline. Dashed: p = 0.05 with no correction. A test is a discovery if its p lies below the Benjamini–Hochberg line at its rank or any later rank.', 'tm s12'))
Gs = svg(W, H, 'Benjamini-Hochberg ladder', b)
card(Gs, 'B5-G · The FDR adjustment (Benjamini–Hochberg): where the two "significant" outcomes go',
     'The eight raw p-values, ranked, on a log scale, with the Benjamini–Hochberg lines at FDR 5% and 10% (p ≤ q·k/8). Activities past 24h (0.025) and attitude to physical punishment (0.039) are under the 0.05 line but well above the Benjamini–Hochberg lines at ranks 1 and 2.',
     'Backup for "but two outcomes were significant". Shows in one picture why the adjusted p is 0.157 (0.039 × 8/2). The thesis adds a second reason: the raw pre/post data suggest the activities gain comes from encouraged people who never used the app, and the attitude effect from the control group getting worse (body.tex l.385, 400). Pair with B3.',
     SRC_ITT, 'done', cid='b5new-g')

# ======================================================================================= write
frag = '\n'.join(cards)
open(os.path.join(HERE, 'b5new.fragment.html'), 'w', encoding='utf-8').write(frag + '\n')
idx = open(os.path.join(HERE, '..', 'index.html'), encoding='utf-8').read()
style = idx[idx.find('<style'):idx.find('</style>') + 8]
os.makedirs(os.path.join(HERE, 'preview'), exist_ok=True)
open(os.path.join(HERE, 'preview', 'b5new.html'), 'w', encoding='utf-8').write(
    f'<!doctype html><html><head><meta charset="utf-8">{style}</head><body><main><div class="grid">{frag}</div></main></body></html>')
for m in re.finditer(r'<article class="[^"]*" id="(b5new-\w)"><div class="fig">(.*?)</div><h4>', frag, flags=re.S):
    open(os.path.join(HERE, 'preview', f'{m.group(1)}.html'), 'w', encoding='utf-8').write(
        f'<!doctype html><html><head><meta charset="utf-8">{style}<style>body{{margin:0;background:var(--card)}}svg{{width:960px}}.fig{{width:960px}}</style></head><body><div class="fig">{m.group(2)}</div></body></html>')
print(len(cards), 'cards')
