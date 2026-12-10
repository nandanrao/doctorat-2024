import re,os,json
J=os.path.join(os.path.dirname(os.path.abspath(__file__)),'preview','')+''
H=json.load(open(J+'sim.json'))
def G(x,y,t,size=13,cls='tm'): return f'<text x="{x}" y="{y}" class="{cls}" style="font-size:{size}px">{t}</text>'
# ---- slide 4: loop
o=['<svg viewBox="0 0 760 428" role="img" aria-label="slide 4: the loop">',
'<rect x="2" y="2" width="756" height="424" rx="4" class="fn sm w1"/>',
'<text x="30" y="46" class="b" style="font-size:22px">Every two hours, the loop runs once</text>']
cx,cy=380,240
boxes=[(cx,100,'1 · Read','spend per ad set (Meta API)','completes per stratum (survey)','fn sk'),
       (cx+220,240,'2 · Estimate','update p̂ₕ for every stratum','(previous slide)','fn sk'),
       (cx,380,'3 · Re-solve','cost-aware optimal allocation','remaining budget, counts so far','fbs sb'),
       (cx-220,240,'4 · Push','new budget to each ad set','one ad set = one stratum','fos so')]
for x,y,h,a,b,c in boxes:
    o.append(f'<rect x="{x-105}" y="{y-34}" width="210" height="68" rx="6" class="{c} w2"/>')
    o.append(f'<text x="{x}" y="{y-12}" class="mid b" style="font-size:15px">{h}</text><text x="{x}" y="{y+7}" class="mid s12">{a}</text><text x="{x}" y="{y+23}" class="mid s12 tm">{b}</text>')
arrows=['M488,110 Q590,120 600,200','M600,280 Q590,370 488,378','M272,378 Q170,370 160,280','M160,200 Q170,120 272,110']
for d in arrows: o.append(f'<path d="{d}" class="fn sk w2" marker-end="url(#ar)"/>')
o.append(f'<text x="{cx}" y="{cy-8}" class="mid ser b" style="font-size:30px">2 h</text><text x="{cx}" y="{cy+16}" class="mid tm s13">12 times a day</text>')
o.append('</svg>')
c4=('<article class="card rec wide"><div class="fig">'+''.join(o)+'</div><h4>A · Slide 4: the loop, every 2 hours <span class=pill>Recommended</span></h4>'
'<p>Four steps, read clockwise: read spend and completes, re-estimate prices, re-solve the allocation, push budgets to Meta. Step 3 is the textbook formula from slide 1, applied to the remaining budget with the respondents already recruited counted in (strata already above their share get nothing new). Blue is the researcher\'s optimizer, orange is the platform.</p>'
'<p class="why">Suggested speech: "Every two hours the system reads what was spent and who answered, updates its price estimate for each stratum, re-solves the allocation for the money that is left, and pushes new budgets to Meta. Nobody touches it."</p>'
'<dl><dt>Source</dt><dd>adopt/budget.py get_budget_lookup (closed form with current counts and shifted budget); cadence: currently every 2 h (the thesis text says every four hours, body.tex 364)</dd><dt>Effort</dt><dd>low</dd></dl></article>')
# ---- slide 5: simulated run
o=['<svg viewBox="0 0 760 428" role="img" aria-label="slide 5: a simulated run">',
'<rect x="2" y="2" width="756" height="424" rx="4" class="fn sm w1"/>',
'<text x="30" y="46" class="b" style="font-size:22px">The toy example, run through the loop</text>',
G(30,68,'$1,200 over 4 days, $25 per 2-hour round · true prices $1 and $9, unknown to the optimizer · prior $2',13)]
# left: budget share per round
x0,x1,y0,y1=60,360,110,330;n=len(H);w=(x1-x0)/n
o.append(G(x0,100,'share of each round’s budget',13,'b'))
for i,h in enumerate(H):
    c=h['share'][0];x=x0+i*w;yc=y1-c*(y1-y0)
    o.append(f'<rect x="{x:.1f}" y="{yc:.1f}" width="{w-1:.1f}" height="{y1-yc:.1f}" class="fo"/><rect x="{x:.1f}" y="{y0}" width="{w-1:.1f}" height="{yc-y0:.1f}" class="fb"/>')
ty=y1-0.25*(y1-y0)
o.append(f'<line x1="{x0}" y1="{ty:.1f}" x2="{x1}" y2="{ty:.1f}" class="sk w1 dash"/><text x="{x0-6}" y="{ty+4:.1f}" class="s12 b end">25%</text>')
for d in range(5): o.append(G(x0+d*12*w-4,y1+18,f'day {d}',11))
o.append(G(x0,y1+40,'cheap ($1)',12,'to')); o.append(G(x0+90,y1+40,'expensive ($9)',12,'tb'))
o.append(G(x0,y1+58,'round 1: both priced at the $2 prior, so 50/50',11))
# right: cumulative respondents
X0,X1=470,730
def X(i): return X0+(i+1)/n*(X1-X0)
def Y(v): return y1-v/320*(y1-y0)
o.append(G(X0,100,'respondents so far',13,'b'))
for v in (100,200,300):
    o.append(f'<line x1="{X0}" y1="{Y(v):.1f}" x2="{X1}" y2="{Y(v):.1f}" class="sg w1 grid"/><text x="{X0-6}" y="{Y(v)+4:.1f}" class="end tm s12">{v}</text>')
o.append(f'<line x1="{X0}" y1="{y1}" x2="{X1}" y2="{y1}" class="sk w1"/>')
for k,cls in ((0,'o'),(1,'b')):
    pts=f'{X0},{y1} '+' '.join(f'{X(i):.1f},{Y(h["tot"][k]):.1f}' for i,h in enumerate(H))
    o.append(f'<polyline points="{pts}" class="fn s{cls} w2"/>')
f=H[-1]
o.append(f'<text x="{X1+6}" y="{Y(f["tot"][0])+4:.1f}" class="s12 b to">{f["tot"][0]:.0f}</text><text x="{X1+6}" y="{Y(f["tot"][1])+4:.1f}" class="s12 b tb">{f["tot"][1]:.0f}</text>')
for d in range(5): o.append(G(X0+d*(X1-X0)/4-4,y1+18,f'day {d}',11))
o.append(G(X0,y1+40,f'end: {f["tot"][0]:.0f} | {f["tot"][1]:.0f} people, ${f["spent"][0]:.0f} | ${f["spent"][1]:.0f}',12,'b'))
o.append(G(X0,y1+58,'known-price optimum: 300 | 100, $300 | $900',11))
o.append('</svg>')
c5=('<article class="card rec wide"><div class="fig">'+''.join(o)+'</div><h4>B · Slide 5: the toy example, run through the loop <span class=pill>Recommended</span></h4>'
f'<p>Simulation of the slide-2 toy with the production optimizer (adopt/budget.py: estimate_price + proportional_opt_closed_form), Poisson arrivals, one seed. Prices start unknown; after the first round the expensive stratum gets most of each round\'s budget and settles near 25% cheap / 75% expensive. It ends at {f["tot"][0]:.0f} | {f["tot"][1]:.0f} respondents and ${f["spent"][0]:.0f} | ${f["spent"][1]:.0f}, next to the known-price optimum of 300 | 100 and $300 | $900. This closes the loop back to the toy: the algorithm finds the answer without being told the prices.</p>'
'<p class="why">Suggested speech: "Same toy, but now the optimizer does not know the prices. It starts at an even split, learns within a few rounds that one group is nine times more expensive, and ends up within a few respondents of the answer it would have picked had it known."</p>'
'<dl><dt>Source</dt><dd>new: simulation with adopt/budget.py (equal goals, σ equal, prior $2, κ = 0.5, n0 = 1), seed 1; other seeds end at 287–291 | 94–97</dd><dt>Effort</dt><dd>low</dd></dl></article>')
s=open('index.html',encoding='utf-8').read()
for lab in ('slide 4: the loop','slide 5: a simulated run'):
    s=re.sub(r'<article class="card rec wide"><div class="fig"><svg viewBox="0 0 760 428" role="img" aria-label="'+lab+r'">.*?</article>\n?','',s,flags=re.S)
m=re.search(r'<div class="need" id="f3">.*?<div class="grid">',s,re.S)
s=s[:m.end()]+'\n '+c4+'\n '+c5+s[m.end():]
# demote old four-station card
s=re.sub(r'(<div class="need" id="f3">.*?)<article class="card rec"><div class="fig"><svg viewBox="0 0 360 300"',r'\1<article class="card"><div class="fig"><svg viewBox="0 0 360 300"',s,count=1,flags=re.S)
s=s.replace('<h4>A · Four-station loop <span class=pill>Recommended</span></h4>','<h4>Old A · Four-station loop</h4>')
open('index.html','w',encoding='utf-8').write(s)
f3=re.search(r'<div class="need" id="f3">.*?(?=<div class="need" id="f4">)',s,re.S).group(0)
open(J+'f3.html','w').write(s.split('</head>')[0]+'</head><body style="width:900px;padding:20px">'+f3+'</body></html>')
