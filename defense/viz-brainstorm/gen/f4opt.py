import csv,math,re
rows=[r for r in csv.DictReader(open('/home/nandan/Documents/survey-sampling-with-ads/us-production/data/derived/optimum_vs_actual.csv')) if r['price_incl_incentive']=='True']
L,R,T,B=70,430,20,380; lo,hi=math.log(5),math.log(60)
X=lambda v:L+(R-L)*(math.log(v)-lo)/(hi-lo); Y=lambda v:B-(B-T)*(math.log(v)-lo)/(hi-lo)
pmin=min(float(r['price']) for r in rows); pmax=max(float(r['price']) for r in rows)
g=[]
for t in [5,10,20,40]:
    g.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{T}" y2="{B}" class="sm grid w1"/><line x1="{L}" x2="{R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" class="sm grid w1"/>')
    g.append(f'<text x="{X(t):.1f}" y="{B+16}" class="tm mid s12">{t}</text><text x="{L-6}" y="{Y(t)+4:.1f}" class="tm end s12">{t}</text>')
# band ±25%
pts=lambda f:' '.join(f'{X(v):.1f},{Y(v*f):.1f}' for v in [5,60])
g.append(f'<polygon points="{X(5):.1f},{Y(5*1.25):.1f} {X(60/1.25):.1f},{Y(60):.1f} {X(60):.1f},{Y(60):.1f} {X(60):.1f},{Y(60*0.75):.1f} {X(5/0.75):.1f},{Y(5):.1f} {X(5):.1f},{Y(5):.1f}" class="fgs"/>')
g.append(f'<line x1="{X(5)}" y1="{Y(5)}" x2="{X(60)}" y2="{Y(60)}" class="sk w1 dash"/>')
for r in rows:
    p=float(r['price']); t=(math.log(p)-math.log(pmin))/(math.log(pmax)-math.log(pmin))
    g.append(f'<circle cx="{X(float(r["n_optimum"])):.1f}" cy="{Y(int(r["n_actual"])):.1f}" r="4.5" class="fo" fill-opacity="{0.3+0.7*t:.2f}"/>')
g.append(f'<text x="{X(44):.1f}" y="{Y(52):.1f}" class="s12 tm end">actual = optimum</text><text x="{X(7.5):.1f}" y="{Y(11.5):.1f}" class="s12 tm">±25%</text>')
g.append(f'<text x="{(L+R)/2}" y="{B+34}" class="tm mid s13">optimal respondents, given each cell\'s realized price</text>')
g.append(f'<text x="{L-46}" y="{(T+B)/2}" class="tm mid s13" transform="rotate(-90 {L-46} {(T+B)/2})">actual respondents</text>')
g.append(f'<text x="{R+14}" y="{T+20}" class="s13 b">70 of 72 cells</text><text x="{R+14}" y="{T+38}" class="s13">within ±25%</text>')
g.append(f'<text x="{R+14}" y="{T+74}" class="s13 b">Variance 1.1%</text><text x="{R+14}" y="{T+92}" class="s13">above the optimum</text>')
g.append(f'<text x="{R+14}" y="{T+128}" class="s13 tm">ignoring price:</text><text x="{R+14}" y="{T+146}" class="s13 tm">2.6% above</text>')
g.append(f'<text x="{R+14}" y="{T+190}" class="s12 tm">darker = pricier cell</text>')
svg=f'<svg viewBox="0 0 580 420" style="max-width:620px" role="img" aria-label="actual vs optimal respondents per cell">{"".join(g)}</svg>'
card=f'''<article class="card wide" id="f4opt"><div class="fig">{svg}</div><h4>E · How close did we get? Actual vs optimal, 72 cells <span class="pill">New</span></h4>
<p>For each cell, the optimum is the cost-aware closed form n<sub>h</sub>* ∝ W<sub>h</sub>/√p<sub>h</sub> (equal σ), using that cell's realized price (ad cost + $5 incentive, as the optimizer priced it) and the same total budget. 70 of 72 cells land within ±25% of the optimum; the realized allocation's variance is 1.1% above the optimum's. Using ad cost alone (no incentive), 64 of 72 are within ±25% and variance is 2.2% above, against 8.6% for an allocation that ignores price.</p>
<p class="why">Caveat for the committee: realized prices are partly a result of the allocation (cost rises as a cell is pushed), so this is a consistency check, not an independent benchmark.</p>
<dl><dt>Source</dt><dd>survey-sampling-with-ads/us-production/optimum_vs_actual.py → data/derived/optimum_vs_actual.csv</dd><dt>Effort</dt><dd>done (data)</dd></dl></article>
'''
p='index.html';s=open(p,encoding='utf-8').read()
s=re.sub(r'<article class="card wide" id="f4opt">.*?</article>\n?','',s,flags=re.S)
i=s.index('<div class="need" id="f5">'); j=s.rindex('</div></div>',0,i)
s=s[:j]+card+s[j:]
open(p,'w',encoding='utf-8').write(s)
