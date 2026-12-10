"""M4 v2: survey outcomes. A2 forest plot (4 outcomes x All/High/Low) with spec, B slide regression table,
C table with inline CIs, D the model card. Numbers from thesis tables bednets_ols (col 3), fever_malaria_panel (col 1),
malaria_xsection (col 3, col 4) for 'All'; survey_outcomes_bySES for the split. Inserts cards into #m4. Re-runnable."""
import re
O=[ # label, period, All(b,se,stars,N,mean), High(b,se,stars,N,mean,pFDR), Low(...), inter(coef,p,pFDR)
 ('Bednet use','share of HH members','during',(0.025,0.017,'',3900,0.661),(0.067,0.024,'***',1929,0.614,0.048),(-0.016,0.019,'',1971,0.707,0.651),(0.084,0.001,0.006)),
 ('Fever','any HH member','during',(0.007,0.017,'',5158,0.202),(0.003,0.020,'',2579,0.190,0.866),(0.011,0.022,'',2579,0.213,0.689),(-0.006,0.820,0.820)),
 ('Malaria','share of HH members','after',(-0.002,0.003,'',3052,0.016),(-0.009,0.004,'**',1517,0.016,0.061),(0.005,0.005,'',1535,0.016,0.601),(-0.014,0.011,0.022)),
 ('Net retreated','any bednet','after',(0.051,0.027,'*',2017,0.409),(0.082,0.036,'**',989,0.406,0.064),(0.021,0.035,'',1028,0.412,0.689),(0.062,0.187,0.249)),
]
SPEC='ITT · OLS (LPM) · y = α + β·T<tspan baseline-shift="sub" font-size="10">d</tspan> + state FE + ε · SE clustered by district (79) · 95% CI'
SPECH='ITT · OLS (linear probability) · <i>y<sub>idz</sub> = α + β T<sub>dz</sub> + θ<sub>z</sub> + ε<sub>idz</sub></i> · state FE · SE clustered by district (79 clusters)'
pp=lambda x:100*x
# ---------------- A2 forest plot
W,H=960,580; g=[]
g.append('<text x="24" y="30" class="b" style="font-size:20px">Survey outcomes: no average effect; the split is by household SES</text>')
cols_x=(250,640); g.append(f'<text x="{cols_x[0]}" y="62" class="tm s13">effect of the campaign, percentage points (95% CI)</text>')
g.append('<text x="700" y="62" class="tm s13 b">High − Low</text><text x="700" y="78" class="tm s12">T×High, FDR p</text><text x="830" y="62" class="tm s13 b">Control</text><text x="830" y="78" class="tm s12">mean</text>')
y=96
for lab,sub,per,al,hi,lo,it in O:
    rng=max(abs(pp(v[0]))+1.96*pp(v[1]) for v in (al,hi,lo))*1.08
    X=lambda v:cols_x[0]+(cols_x[1]-cols_x[0])*(pp(v)+rng)/(2*rng)
    g.append(f'<text x="24" y="{y+14}" class="b" style="font-size:16px">{lab}</text><text x="24" y="{y+32}" class="tm s12">{sub}</text>')
    g.append(f'<line x1="{X(0):.1f}" x2="{X(0):.1f}" y1="{y-4}" y2="{y+78}" class="sm w1" stroke-dasharray="3 3"/>')
    for k,(nm,v,cls) in enumerate((('All',al,'k'),('High SES',hi,'o'),('Low SES',lo,'b'))):
        yy=y+8+k*22
        lo_,hi_=v[0]-1.96*v[1],v[0]+1.96*v[1]
        g.append(f'<text x="{cols_x[0]-10}" y="{yy+5}" class="end s13 {"" if cls=="k" else "t"+cls}">{nm}</text>')
        g.append(f'<line x1="{X(lo_):.1f}" x2="{X(hi_):.1f}" y1="{yy}" y2="{yy}" class="s{cls} w2"/><circle cx="{X(v[0]):.1f}" cy="{yy}" r="5" class="f{cls}"/>')
        g.append(f'<text x="{X(hi_)+6:.1f}" y="{yy+4}" class="s12 tm">{pp(v[0]):+.1f}{v[2]}</text>')
    for t in (-rng*0.66,0,rng*0.66):
        pass
    tk=[x for x in (-10,-5,-2,-1,0,1,2,5,10) if abs(x)<=rng]
    step=[x for x in tk if x>0]; step=step[-1] if step else 1
    for t in (-step,0,step): g.append(f'<text x="{X(t/100):.1f}" y="{y+86}" class="mid tm s12">{t:+g}</text>')
    pstr=f'{it[0]*100:+.1f} pp · p={it[2]:.3f}'
    g.append(f'<text x="700" y="{y+30}" class="s13 {"b" if it[2]<0.05 else "tm"}">{pstr}</text>')
    g.append(f'<text x="830" y="{y+30}" class="s13 tm">{al[4]*100:.1f}%</text>')
    if per=='during' and lab=='Bednet use': g.append(f'<text x="940" y="{y+10}" class="end tm s12">panel · during</text>')
    if per=='after' and lab=='Malaria': g.append(f'<text x="940" y="{y+10}" class="end tm s12">cross-section · after</text>')
    y+=108
    if lab=='Fever': g.append(f'<line x1="24" x2="940" y1="{y-14}" y2="{y-14}" class="sm w1"/>')
g.append(f'<text x="24" y="{H-26}" class="tm s12">{SPEC}</text><text x="24" y="{H-10}" class="tm s12">SES = median split of a PCA index, post hoc · stars: conventional p · High − Low column: Benjamini–Hochberg FDR p</text>')
A2=f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="forest plot of survey outcomes">{"".join(g)}</svg>'

# ---------------- B slide regression table
def cell(v,bold=False):
    b,se,st=v[0],v[1],v[2]
    w='font-weight:700' if bold else ''
    return f'<td style="text-align:center;{w}">{b:.3f}<sup>{st}</sup><br><span style="color:var(--mut);font-weight:400">({se:.3f})</span></td>'
th='style="text-align:center;padding:4px 10px"'
rows=''
for i,(lab,sub,per,al,hi,lo,it) in enumerate(O):
    if i==0: rows+='<tr><td colspan="6" style="padding-top:6px;color:var(--mut);font-size:13px">During the campaign · panel (Sep 2020 – Jan 2021)</td></tr>'
    if i==2: rows+='<tr><td colspan="6" style="padding-top:10px;color:var(--mut);font-size:13px;border-top:1px solid var(--rule)">After the campaign · cross-section (Jan – Mar 2021)</td></tr>'
    rows+=(f'<tr><td style="padding:6px 10px 6px 0"><b>{lab}</b><br><span style="color:var(--mut);font-size:13px">{sub}</span></td>'
           f'{cell(al)}{cell(hi,hi[5]<0.1)}{cell(lo)}'
           f'<td style="text-align:center;{"font-weight:700" if it[2]<0.05 else ""}">{it[0]:+.3f}<br><span style="color:var(--mut);font-weight:400;font-size:13px">p<sub>FDR</sub> = {it[2]:.3f}</span></td>'
           f'<td style="text-align:center;color:var(--mut)">{al[4]:.3f}<br><span style="font-size:12px">N = {al[3]:,}</span></td></tr>')
B=f'''<div style="font-size:15px;line-height:1.25;padding:6px 4px"><table style="border-collapse:collapse;width:100%;border-top:2px solid var(--ink);border-bottom:2px solid var(--ink)">
<tr style="border-bottom:1px solid var(--ink)"><th style="text-align:left;padding:6px 0">Outcome</th><th {th}>All</th><th {th}><span style="color:var(--chp)">High SES</span></th><th {th}><span style="color:var(--tgt)">Low SES</span></th><th {th}>T × High SES</th><th {th}>Control mean</th></tr>{rows}</table>
<p style="font-size:12px;color:var(--mut);margin:6px 0 0">{SPECH}. Split at the median of a PCA SES index (post hoc). * p&lt;0.1, ** p&lt;0.05, *** p&lt;0.01; FDR = Benjamini–Hochberg across the eight subgroup estimates and the four interactions.</p></div>'''

# ---------------- C hybrid: table rows with inline CI bars
W,H=960,430; g=[]
g.append('<text x="24" y="28" class="b" style="font-size:18px">Same numbers, read as a table, with the interval drawn in</text>')
heads=[('All',250,'k'),('High SES',460,'o'),('Low SES',670,'b')]
for nm,x,c in heads: g.append(f'<text x="{x+90}" y="58" class="mid b {"" if c=="k" else "t"+c}">{nm}</text>')
g.append('<text x="940" y="58" class="end b s13">T×High p<tspan font-size="10" baseline-shift="sub">FDR</tspan></text>')
y=78
for i,(lab,sub,per,al,hi,lo,it) in enumerate(O):
    if i==2: g.append(f'<line x1="24" x2="940" y1="{y-6}" y2="{y-6}" class="sm w1"/>')
    rng=max(abs(pp(v[0]))+1.96*pp(v[1]) for v in (al,hi,lo))*1.1
    g.append(f'<text x="24" y="{y+22}" class="b">{lab}</text><text x="24" y="{y+40}" class="tm s12">{sub}</text>')
    for (nm,x,c),v in zip(heads,(al,hi,lo)):
        X=lambda t:x+180*(pp(t)+rng)/(2*rng)
        g.append(f'<line x1="{X(0):.1f}" x2="{X(0):.1f}" y1="{y+30}" y2="{y+50}" class="sm w1" stroke-dasharray="2 3"/>')
        g.append(f'<line x1="{X(v[0]-1.96*v[1]):.1f}" x2="{X(v[0]+1.96*v[1]):.1f}" y1="{y+40}" y2="{y+40}" class="s{c} w3" stroke-linecap="round"/><circle cx="{X(v[0]):.1f}" cy="{y+40}" r="4.5" class="f{c}"/>')
        g.append(f'<text x="{x+90}" y="{y+22}" class="mid s13">{pp(v[0]):+.1f} pp{v[2]} <tspan class="tm">({pp(v[1]):.1f})</tspan></text>')
    g.append(f'<text x="940" y="{y+30}" class="end s13 {"b" if it[2]<0.05 else "tm"}">{it[2]:.3f}</text>')
    y+=74
g.append(f'<text x="24" y="{H-12}" class="tm s12">{SPEC}; bars span ±1.96 SE, each row on its own scale (dashed line = 0)</text>')
C=f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="table with inline confidence intervals">{"".join(g)}</svg>'

# ---------------- D the model card
W,H=960,330; g=[]
g.append('<text x="24" y="30" class="b" style="font-size:18px">The model (survey outcomes)</text>')
g.append('<text x="480" y="104" class="mid" style="font-size:34px;font-family:serif;font-style:italic">y<tspan font-size="20" baseline-shift="sub">idz</tspan> = α + β T<tspan font-size="20" baseline-shift="sub">dz</tspan> + θ<tspan font-size="20" baseline-shift="sub">z</tspan> + ε<tspan font-size="20" baseline-shift="sub">idz</tspan></text>')
ann=[(380,'β: intent to treat','assignment of the district, not exposure; OLS, linear probability for 0/1 outcomes'),
     (527,'T: 39 of 79 districts','randomized; balance checked on district and individual covariates'),
     (618,'θ: state fixed effects','3 states'),
     (720,'ε: clustered by district','79 clusters')]
for i,(x,t,s) in enumerate(ann):
    yy=150+i*36
    g.append(f'<line x1="{x}" x2="{x}" y1="116" y2="{yy-6}" class="sm w1"/><line x1="{x}" x2="{x+8 if x<600 else x-8}" y1="{yy-6}" y2="{yy-6}" class="sm w1"/>')
g=g[:2]
rows=[('β','intent-to-treat effect of the district\'s assignment (not of seeing an ad)'),('T<tspan font-size="11" baseline-shift="sub">dz</tspan>','1 if district d was one of the 39 treated (of 79)'),('θ<tspan font-size="11" baseline-shift="sub">z</tspan>','state fixed effects (3 states); no other controls in the main spec'),('ε','standard errors clustered by district: 79 clusters'),('SES split','median of a PCA index (housing, distance to care, education, caste, AC, HH size): post hoc'),('Inference','Benjamini–Hochberg FDR across outcomes; robustness: controls, logit, individual-wave with wave FE')]
for i,(k,v) in enumerate(rows):
    yy=150+i*28
    g.append(f'<text x="200" y="{yy}" class="end b" style="font-family:serif;font-style:{"italic" if i<4 else "normal"}">{k}</text><text x="216" y="{yy}" class="s13">{v}</text>')
D=f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="the regression model">{"".join(g)}</svg>'

src='thesis tables: survey_outcomes_bySES, bednets_ols (col 3), fever_malaria_panel (col 1), malaria_xsection (cols 3, 4); body.tex §Empirical Specifications'
def card(cls,fig,h,p,why,eff='done'):
    return f'<article class="card wide {cls}">{fig}<h4>{h}</h4><p>{p}</p><p class="why">{why}</p><dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>{eff}</dd></dl></article>'
cards=[
 card('rec m4v2',f'<div class="fig">{A2}</div>','A2 · A, extended: four outcomes, All → High → Low, with the spec <span class="pill">Recommended</span>','A, kept as the primary picture, but with all four outcomes from the SES table (not just the two that move), the pooled "All" row for each, the interaction test (High − Low, FDR p) and the control mean at right, and the model in one line at the bottom. Each outcome has its own x-scale (malaria is a 1.6% base; nets 41–66%).','Showing fever and retreatment too (one null, one weak) answers "did you pick the outcomes that moved?" before it is asked. The interaction column is the real evidence for heterogeneity, not the subgroup stars.'),
 card('m4v2',B,'B · The regression table, slide-sized','The paper\'s Table B.10, rebuilt for a slide: one row per outcome, All | High SES | Low SES | T × High SES | control mean, coefficients with stars and SEs, FDR p for the difference. Same numbers economists expect, without the eight-column Stata layout.','Use as the main slide if the committee is table-first, or as the click after A2 ("here are the numbers"). Bold marks the high-SES cells at p&lt;0.1 (FDR) and the interactions at p&lt;0.05.','done (HTML table; for Beamer: booktabs)'),
 card('m4v2',f'<div class="fig">{C}</div>','C · Hybrid: table with the interval drawn in','Each cell keeps the number (pp, SE) and adds its 95% interval underneath; FDR p for the interaction at right. Reads like a table, scans like a plot.','Densest of the three; best as a backup or handout slide.'),
 card('m4v2',f'<div class="fig">{D}</div>','D · The model, spelled out','Equation plus one line per term: β is intent to treat (assignment, not exposure), 39 of 79 districts, state FE, district-clustered SEs, the post-hoc SES split, and the multiple-testing correction.','Either a 20-second slide before the results, or a backup. A2 and B already carry the one-line version.'),
]
p='index.html'; s=open(p,encoding='utf-8').read()
i=s.find('<div class="need" id="m4">'); j=s.find('<div class="need"',i+10); b=s[i:j]
b=re.sub(r'<article class="card wide (?:rec )?m4v2">.*?</article>\n?','',b,flags=re.S)
b=b.replace('<h4>A · Coefficient plot: all, then split <span class=pill>Recommended</span>','<h4>A · Coefficient plot: all, then split <span class="pill">liked</span>',1)
b=b.replace('<article class="card rec"><div class="fig">','<article class="card"><div class="fig">',1)
k=b.find('</article>',b.find('card paper'))+len('</article>')
b=b[:k]+'\n'+'\n'.join(cards)+'\n'+b[k:]
s=s[:i]+b+s[j:]; open(p,'w',encoding='utf-8').write(s)
print(re.findall(r'<h4>(.*?)</h4>',b))
