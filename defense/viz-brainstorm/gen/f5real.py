import csv,re
D='/home/nandan/Documents/survey-sampling-with-ads/us-production/data/derived/'
bins=list(csv.DictReader(open(D+'bins.csv')))
daily=sorted(csv.DictReader(open(D+'daily.csv')),key=lambda r:r['date'])
W1=1116; N=1538
# panel geometry
X0,X1=60,700
def X(n): return X0+(X1-X0)*n/N
# top: bars
T0,T1=30,190; ymax=22
def Y(v): return T1-(T1-T0)*v/ymax
g=[]
for y in [0,5,10,15,20]:
    g.append(f'<line x1="{X0}" x2="{X1}" y1="{Y(y):.1f}" y2="{Y(y):.1f}" class="sm grid w1"/><text x="{X0-6}" y="{Y(y)+4:.1f}" class="tm end s12">${y}</text>')
for b in bins:
    a,c,v=int(b['from']),int(b['to']),float(b['cost_per_respondent'])
    cls='fb' if c<=W1 else ('fo' if a>=W1 else 'fg')
    g.append(f'<rect x="{X(a)+1:.1f}" y="{Y(v):.1f}" width="{X(c)-X(a)-2:.1f}" height="{T1-Y(v):.1f}" class="{cls}"/>')
    g.append(f'<text x="{(X(a)+X(c))/2:.1f}" y="{Y(v)-4:.1f}" class="mid s12">{v:.0f}</text>')
g.append(f'<text x="{X0}" y="{T0-12}" class="b">Ad cost per respondent, each block of 100 respondents</text>')
# bottom: cumulative spend vs respondents
B0,B1=250,420; smax=9500
def YB(s): return B1-(B1-B0)*s/smax
for s in [0,3000,6000,9000]:
    g.append(f'<line x1="{X0}" x2="{X1}" y1="{YB(s):.1f}" y2="{YB(s):.1f}" class="sm grid w1"/><text x="{X0-6}" y="{YB(s)+4:.1f}" class="tm end s12">${s//1000}k</text>')
cn=cs=0; p1=[f'{X(0):.1f},{YB(0):.1f}']; p2=[]
for r in daily:
    cs+=float(r['ad_spend']); cn+=int(r['completed'])
    (p1 if r['wave']=='w1' else p2).append(f'{X(cn):.1f},{YB(cs):.1f}')
p2=[p1[-1]]+p2
g.append(f'<polyline points="{" ".join(p1)}" class="fn sb w3"/><polyline points="{" ".join(p2)}" class="fn so w3"/>')
g.append(f'<text x="{X0}" y="{B0-14}" class="b">Total ad spend against respondents (slope = cost of the next one)</text>')
g.append(f'<text x="{X(120):.1f}" y="{YB(3900):.1f}" class="tb s13">wave 1 · May–Aug 2024 · $6.43 avg</text>')
g.append(f'<text x="{X(1135):.1f}" y="{YB(5600):.1f}" class="to s13">wave 2 · Aug–Sep · $4.61 avg</text>')
# wave rule + x axis
g.append(f'<line x1="{X(W1):.1f}" x2="{X(W1):.1f}" y1="{T0-4}" y2="{B1}" class="sk dash w1"/><text x="{X(W1)+4:.1f}" y="{T0+6}" class="s12 tm">wave 2 launches</text>')
for n in [0,500,1000,1500]:
    g.append(f'<text x="{X(n):.1f}" y="{B1+18}" class="tm mid s12">{n:,}</text>')
g.append(f'<text x="{(X0+X1)/2}" y="{B1+36}" class="tm mid s13">completed respondents, both waves in calendar order</text>')
svg=f'<svg viewBox="0 0 720 470" style="max-width:780px" role="img" aria-label="real ad cost per respondent and cumulative spend">'+''.join(g)+'</svg>'
card=f'''<article class="card wide" id="f5real"><div class="fig">{svg}</div><h4>D · The real cost series: a sawtooth, not a line <span class="pill">New</span></h4>
<p>Built from the production database (optimizer reports, Meta daily spend per ad set and respondent timestamps). Spend reconciles to $7,173 + $1,947 and respondents to 1,116 + 422. Cost per respondent rises <i>within</i> each campaign as the cheap cells fill: wave 1 climbs from about $3 to $17 around n = 800–900, falls after a six-week pause, and wave 2 restarts at about $2 and ends at $21. A straight line through this hides what happened. The field log explains both spikes: the wave 1 spike (n ≈ 800–1,000) coincides with the 27 May – 14 June income exclusions and top-10% zip-code targeting, and the final wave 2 spike with the switch to Spanish-only ads on 6 September. So this chart can't be read purely as "cheap cells fill up".</p>
<p class="why">Top panel: the marginal cost, with no fit. Bottom panel: the same data as a cost curve; each wave bends upward. Either one can sit under the MAD panel on the same x-axis.</p>
<dl><dt>Source</dt><dd>survey-sampling-with-ads/us-production (pull.sh → data/raw/, derive.py → data/derived/bins.csv, daily.csv)</dd><dt>Effort</dt><dd>done (data); restyle for slide</dd></dl></article>
'''
p='index.html';s=open(p,encoding='utf-8').read()
s=re.sub(r'<article class="card wide" id="f5real">.*?</article>\n?','',s,flags=re.S)
m=re.search(r'<div class="need" id="f5">.*?<article class="card paper">.*?</article>\n?',s,re.S)
s=s[:m.end()]+card+s[m.end():]
open(p,'w',encoding='utf-8').write(s)
