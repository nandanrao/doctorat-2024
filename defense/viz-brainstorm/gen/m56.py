"""Results plan: lock M5 paper figure (B.5); add slide-sized regression tables for M5 (DiD) and M6 (recall),
and a results-plan card at the top of M4. Re-runnable."""
import re
p='index.html'; s=open(p,encoding='utf-8').read()
def nb(k):
    i=s.find(f'<div class="need" id="{k}">'); return i,s.find('<div class="need"',i+10)
th='style="text-align:center;padding:4px 12px"'
def c(b,se,st='',bold=False,n=2):
    return f'<td style="text-align:center;{"font-weight:700" if bold else ""}">{b:+.{n}f}<sup>{st}</sup><br><span style="color:var(--mut);font-weight:400">({se:.{n}f})</span></td>'
TBL='border-collapse:collapse;width:100%;border-top:2px solid var(--ink);border-bottom:2px solid var(--ink)'
# ---- M5 table: specs x area
d={'o':[(-3.28,6.34,''),(-5.80,6.23,''),(-4.88,5.31,'')],'u':[(-6.10,3.41,'*'),(-6.96,2.92,'**'),(-6.21,2.86,'**')],'r':[(0.99,6.02,''),(-1.47,6.37,''),(-2.24,5.79,'')]}
specs=['Subdistrict + month FE','+ district controls × Post','+ subdistrict controls × Post']
rows=''.join(f'<tr><td style="padding:6px 10px 6px 0">{sp}</td>{c(*d["o"][k])}{c(*d["u"][k],bold=bool(d["u"][k][2]))}{c(*d["r"][k])}</tr>' for k,sp in enumerate(specs))
m5t=f'''<div style="font-size:15px;line-height:1.25;padding:6px 4px"><p style="margin:0 0 6px;font-weight:600">Malaria cases per million per month, T × Post (difference-in-differences)</p><table style="{TBL}">
<tr style="border-bottom:1px solid var(--ink)"><th style="text-align:left;padding:6px 0">Specification</th><th {th}>All facilities</th><th {th}><span style="color:var(--chp)">Urban</span></th><th {th}><span style="color:var(--tgt)">Rural</span></th></tr>{rows}
<tr style="border-top:1px solid var(--rule);color:var(--mut)"><td style="padding:6px 0">Baseline mean</td><td style="text-align:center">35.0</td><td style="text-align:center">18.8 <span style="font-size:13px">(−33%)</span></td><td style="text-align:center">27.8</td></tr>
<tr style="color:var(--mut)"><td style="padding:2px 0 6px">Subdistrict-months</td><td style="text-align:center">1,499</td><td style="text-align:center">791</td><td style="text-align:center">1,338</td></tr></table>
<p style="font-size:12px;color:var(--mut);margin:6px 0 0"><i>y<sub>sdt</sub> = α + β T<sub>d</sub>×Post<sub>t</sub> + γ x<sub>sd</sub>×Post<sub>t</sub> + δ w<sub>d</sub>×Post<sub>t</sub> + μ<sub>s</sub> + ψ<sub>t</sub> + ε<sub>sdt</sub></i> · HMIS, Apr 2020 – May 2021, Post = Sep 2020 on · 119 subdistricts with ≥50% of population inside the study circles · state FE × Post in all · SE clustered by district. * p&lt;0.1, ** p&lt;0.05.</p></div>'''
# ---- M6 table
m6t=f'''<div style="font-size:15px;line-height:1.25;padding:6px 4px"><p style="margin:0 0 6px;font-weight:600">Recalls seeing a Malaria No More ad on Facebook (endline, Dec 15 – Jan 31)</p><table style="{TBL}">
<tr style="border-bottom:1px solid var(--ink)"><th></th><th {th}>All</th><th {th}><span style="color:var(--chp)">High SES</span></th><th {th}><span style="color:var(--tgt)">Low SES</span></th><th {th}>T × High SES</th></tr>
<tr><td style="padding:6px 10px 6px 0">T</td>{c(0.030,0.014,'**',n=3)}{c(0.047,0.022,'**',True,n=3)}{c(0.010,0.021,n=3)}<td style="text-align:center">+0.039<br><span style="color:var(--mut);font-size:13px">p = 0.253</span></td></tr>
<tr style="border-top:1px solid var(--rule);color:var(--mut)"><td style="padding:6px 0">Control mean</td><td style="text-align:center">0.114</td><td style="text-align:center">0.111</td><td style="text-align:center">0.117</td><td></td></tr>
<tr style="color:var(--mut)"><td style="padding:2px 0 6px">N</td><td style="text-align:center">1,492</td><td style="text-align:center">744</td><td style="text-align:center">748</td><td></td></tr></table>
<p style="font-size:12px;color:var(--mut);margin:6px 0 0">ITT · OLS (LPM) · state FE · SE clustered by district. Logit (full sample): marginal effect 0.030**. +3.0 pp on 11.4% = +26%. ** p&lt;0.05.</p></div>'''
def card(cls,fig,h,p,why,src):
    return f'<article class="card wide {cls}">{fig}<h4>{h}</h4><p>{p}</p><p class="why">{why}</p><dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>done (HTML; Beamer: booktabs)</dd></dl></article>'
m5card=card('m56',m5t,'T · The DiD table, slide-sized (click after the figure)','All facilities, urban and rural, under the three specifications of Table B.11 (rows), so robustness reads down a column. Urban: −6.1 to −7.0 cases per million per month in every spec; rural and overall: negative, wide, never significant.','The rows are the paper\'s columns (1)–(3), (4)–(6), (7)–(9) transposed: the committee sees that the urban result does not depend on the controls.','tables/incidence_dd.tex; body.tex eq. 3')
m6card=card('m56',m6t,'T · The recall table, slide-sized','Four numbers and the difference: +4.7 pp high-SES, +1.0 pp low-SES, +3.0 pp overall.','<b>Careful:</b> the high − low difference in recall is not significant (p = 0.253). Say "recall rose mainly among high-SES respondents" and show the p, rather than "low-SES didn\'t see the ads". This table makes that honesty easy; the coefficient-row picture (A) can hide it.','tables/mnmadrecall.tex')
for k,cd in (('m5',m5card),('m6',m6card)):
    i,j=nb(k); b=s[i:j]
    b=re.sub(r'<article class="card wide m56">.*?</article>\n?','',b,flags=re.S)
    if k=='m5':
        b=b.replace('<h4><span class="pill pp">In the paper</span></h4>','<h4><span class="pill pp">In the paper</span> <span class="pill">Locked: Figure B.5 (the event study)</span></h4>',1)
        b=re.sub(r'<figure>(?=(?:(?!</figure>).)*Table B\.11)','<figure style="opacity:.35">',b,flags=re.S)
        b=b.replace('<article class="card rec">','<article class="card">',1).replace(' <span class=pill>Recommended</span>','',1)
    k2=b.find('</article>',b.find('card paper'))+len('</article>')
    b=b[:k2]+'\n'+cd+'\n'+b[k2:]
    s=s[:i]+b+s[j:]
# ---- results plan card at top of M4
plan='''<article class="card wide rec" id="resplan"><h4>Results plan: picture first, the table on the next click <span class="pill">New</span></h4><table style="width:100%;border-collapse:collapse;font-size:14px">
<tr class="tm"><td>Result</td><td>Picture (the slide)</td><td>Table (next click, or backup)</td><td>Model on the slide</td></tr>
<tr><td><b>Surveys</b>: bednets, fever, malaria, retreatment</td><td>M4-A2 forest plot (All → High → Low)</td><td>M4-B, the SES table</td><td>one line under A2; M4-D as backup</td></tr>
<tr><td><b>Clinics</b>: HMIS incidence</td><td>M5: the paper's event-study figure (B.5), locked</td><td>M5-T, DiD by spec × area</td><td>one line under the table</td></tr>
<tr><td><b>Ad recall</b></td><td>(optional) M6-A rows</td><td>M6-T is enough on its own: four numbers</td><td>one line</td></tr></table>
<p class="why">Rule: plots where the point is a pattern (null vs split; before vs after), tables where the committee will want exact numbers. Every result has both, so either can lead.</p></article>'''
s=re.sub(r'<article class="card wide rec" id="resplan">.*?</article>\n?','',s,flags=re.S)
i,j=nb('m4'); k2=s.find('<div class="grid">',i)+len('<div class="grid">')
s=s[:k2]+'\n'+plan+'\n'+s[k2:]
open(p,'w',encoding='utf-8').write(s)
