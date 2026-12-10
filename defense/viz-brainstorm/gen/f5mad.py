import csv,re
D='/home/nandan/Documents/doctorat/defense/data/mad/'
o=list(csv.DictReader(open(D+'outcome_mad_by_n.csv'))); s=list(csv.DictReader(open(D+'strata_demo_mad_by_n.csv')))
L,R,T,B=60,560,30,330; y0,y1=2.5,11
X=lambda n:L+(R-L)*(n-100)/1400; Y=lambda v:B-(B-T)*(v-y0)/(y1-y0)
g=[]
for v in [3,5,7,9,11]:
    g.append(f'<line x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="sm grid w1"/><text x="{L-8}" y="{Y(v)+4:.1f}" class="tm end s12">{v}</text>')
for n in [100,500,1000,1500]:
    g.append(f'<text x="{X(n):.1f}" y="{B+18}" class="tm mid s12">{n:,}</text>')
g.append(f'<text x="{(L+R)/2}" y="{B+38}" class="tm mid s13">respondents recruited so far</text>')
g.append(f'<text x="{L-8}" y="{T-12}" class="tm s13">MAD vs benchmarks (percentage points)</text>')
def line(rows,col,cls,w='w3',dash=''):
    pts=' '.join(f'{X(int(r["n"])):.1f},{Y(float(r[col])):.1f}' for r in rows)
    return f'<polyline points="{pts}" class="fn {cls} {w} {dash}"/>'
g.append(line(s,'sociodemo_mad_unweighted_pp','sg','w2'))
g.append(line(o,'outcome_mad_unweighted_pp','sk','w2','dash'))
g.append(line(s,'strata_mad_unweighted_pp','sb','w3'))
g.append(line(o,'outcome_mad_weighted_pp','sk','w3'))
for r in o: g.append(f'<circle cx="{X(int(r["n"])):.1f}" cy="{Y(float(r["outcome_mad_weighted_pp"])):.1f}" r="3.2" class="fk"/>')
lab=lambda col,rows,dy,txt,cls: f'<text x="{R+8}" y="{Y(float(rows[-1][col]))+dy:.1f}" class="s13 {cls}">{txt}</text>'
g.append(f'<text x="{R+8}" y="{Y(5.75):.1f}" class="s13 b">Outcomes, weighted</text>')
g.append(f'<text x="{R+8}" y="{Y(5.75)+15:.1f}" class="s12 tm">10.3 → 6.1</text>')
g.append(f'<text x="{R+8}" y="{Y(6.55):.1f}" class="s13 tm">Outcomes, unweighted</text>')
g.append(f'<text x="{R+8}" y="{Y(7.25):.1f}" class="s13 tm">Other demographics</text>')
g.append(lab('strata_mad_unweighted_pp',s,4,'Stratification variables','tb b'))
g.append(f'<text x="{R+8}" y="{Y(float(s[-1]["strata_mad_unweighted_pp"]))+18:.1f}" class="s12 tb">(targeting check) 7.1 → 3.5</text>')
g.append(f'<text x="{X(130):.1f}" y="{Y(10.6):.1f}" class="s12 tm">the result: answers vs GSS / CPS / Pew</text>')
svg=f'<svg viewBox="0 0 760 380" style="max-width:820px" role="img" aria-label="MAD falls as recruitment continues">{"".join(g)}</svg>'
card=f'''<article class="card wide rec" id="f5mad"><div class="fig">{svg}</div><h4>E · One chart: MAD falls as we keep recruiting <span class="pill">Recommended</span></h4>
<p>Combines the paper's Figure 2.4 (stratification and other demographic variables) and Figure B.10 (outcome MAD, weighted and unweighted) on one axis, in percentage points. The outcome line is the result, so it is the heaviest; the stratification line is labelled as what it is, a check that targeting worked. No cost line.</p>
<p class="why">Talking line: MAD includes both bias and sampling variance, and we are working on decomposing the two; as an overall rule it keeps falling as we recruit. Unlike a fixed panel, online recruitment can keep going to whatever sample size is needed.</p>
<dl><dt>Source</dt><dd>values read from the thesis figures: B.10 exactly from its vector paths, 2.4 digitized from the PNG (±0.05 pp) → defense/data/mad/*.csv</dd><dt>Effort</dt><dd>done (data); restyle for slide</dd></dl></article>
'''
p='index.html';t=open(p,encoding='utf-8').read()
t=re.sub(r'<article class="card wide rec" id="f5mad">.*?</article>\n?','',t,flags=re.S)
# demote the old A recommendation and D
blk=re.search(r'<div class="need" id="f5">.*?<div class="need" id="f6">',t,re.S).group(0)
nb=blk.replace('<article class="card rec">','<article class="card">',1).replace('<span class="pill">Recommended</span>','',1)
nb=nb.replace('<article class="card wide rec" id="f5real">','<article class="card wide" id="f5real">')
nb=nb.replace('<h3>F5 · MAD falls while cost per respondent rises</h3>','<h3>F5 · MAD falls as recruitment continues</h3>')
m=re.search(r'<article class="card paper">.*?</article>\n?',nb,re.S); nb=nb[:m.end()]+card+nb[m.end():]
t=t.replace(blk,nb); open(p,'w',encoding='utf-8').write(t)
