"""M9 moved up next to R1 (prices of recruiting, Ch1-style) with new options C, D; M10 new options built on the E3 iceberg.
Numbers: districts_characteristics_bystudy.tex (79 in, 42 out), body.tex §Cost-effectiveness. Re-runnable."""
import re
p='index.html'; s=open(p,encoding='utf-8').read()
def sec(): i=s.find('<section class="sec" id="ch2">'); return i,s.find('</section>',i)
def nb(k):
    a,b=sec(); i=s.find(f'<div class="need" id="{k}">',a); j=s.find('<div class="need"',i+10); return i,(b if j<0 or j>b else j)
def card(cls,fig,h,pp_,why,src,eff='done'):
    return f'<article class="card {cls} m910"><div class="fig">{fig}</div><h4>{h}</h4><p>{pp_}</p><p class="why">{why}</p><dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>{eff}</dd></dl></article>'

# ================= M9 C: Ch1-toy style, real numbers
W,H=960,400; g=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="included vs excluded districts">']
g.append('<text x="24" y="32" class="b" style="font-size:20px">Same malaria, five times the price</text><text x="24" y="54" class="tm s13">scoping survey, Aug 2020: the same recruitment ads in 121 districts of the three states</text>')
cols=[(330,'79 districts we could afford','in the study','var(--chp)'),(600,'42 districts we could not','excluded','var(--tgt)')]
for x,h1,h2,c in cols:
    g.append(f'<text x="{x}" y="92" class="mid b" style="fill:{c};font-size:16px">{h1}</text><text x="{x}" y="110" class="mid tm s13">{h2}</text>')
rows=[('Ad cost per completed survey','$0.84','$4.42','5.3×',True),('Cost per 1,000 impressions','$0.76','$1.34','1.8×',False),
      ('Malaria positivity (HMIS, 2019–20)','1.8%','1.9%','same',True),
      ('Households in solid houses','59%','32%','',False),('Rural population','71%','87%','',False),('Population per district','2.9M','1.2M','',False)]
y=150
for lab,a,b,r,big in rows:
    fs=24 if big else 17
    g.append(f'<text x="24" y="{y}" class="{"b" if big else ""}" style="font-size:{15 if big else 14}px">{lab}</text>')
    g.append(f'<text x="330" y="{y+2}" class="mid b" style="font-size:{fs}px;fill:var(--chp)">{a}</text><text x="600" y="{y+2}" class="mid b" style="font-size:{fs}px;fill:var(--tgt)">{b}</text>')
    if r: g.append(f'<text x="760" y="{y}" class="b" style="font-size:16px">{r}</text>')
    if lab.startswith('Malaria'): g.append(f'<line x1="24" x2="930" y1="{y+22}" y2="{y+22}" class="sm w1"/>')
    y+=44 if big else 36
g.append(f'<text x="24" y="{H-12}" class="tm s12">District means (annex table by study status). Positivity: health-facility records, Sep 2019 – Aug 2020. Excluded = too costly to recruit in.</text></svg>')
M9C=''.join(g)

# ================= M9 D: normalized differences
tr=[('Ad cost per completed survey',-1.053,'price'),('Population',1.173,'who'),('Solid houses',0.967,'who'),('Mobile phone',0.812,'who'),
    ('Rural population',-0.772,'who'),('Cost per 1,000 impressions',-0.744,'price'),('Malaria in last 5 years (survey)',-0.231,'mal'),
    ('Malaria in last 2 weeks (survey)',-0.096,'mal'),('Malaria positivity (HMIS)',-0.030,'mal')]
W,H=960,450; g=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="normalized differences">']
g.append('<text x="24" y="32" class="b" style="font-size:20px">What separates the districts we could afford: price and connectivity, not malaria</text>')
Z=640; S=200
g.append(f'<line x1="{Z}" x2="{Z}" y1="56" y2="{H-50}" class="sm w1"/><text x="{Z-S}" y="{H-32}" class="mid tm s12">−1</text><text x="{Z}" y="{H-32}" class="mid tm s12">0</text><text x="{Z+S}" y="{H-32}" class="mid tm s12">+1</text><text x="{Z}" y="{H-14}" class="mid tm s12">normalized difference, in-study minus excluded</text>')
y=96
for lab,v,k in tr:
    col={'price':'var(--chp)','who':'var(--ink)','mal':'var(--tgt)'}[k]
    g.append(f'<text x="{Z-S-70}" y="{y+5}" class="end s13">{lab}</text><line x1="{Z}" x2="{Z+S*v:.0f}" y1="{y}" y2="{y}" style="stroke:{col}" stroke-width="10"/><text x="{Z+S*v+(8 if v>0 else -8):.0f}" y="{y+5}" class="s12 tm {"" if v>0 else "end"}">{v:+.2f}</text>')
    y+=36
g.append('<text x="24" y="58" class="s13 to b">price</text><text x="70" y="58" class="s13 b">who lives there</text><text x="186" y="58" class="s13 tb b">malaria</text></svg>')
M9D=''.join(g)

# ================= M10: iceberg + math
def ice(w,h,tipcol='var(--ink)'):
    pass
W,H=960,470; g=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="iceberg with cost per case">']
WL=150
g.append(f'<rect x="0" y="{WL}" width="470" height="{H-WL}" class="fbs"/><line x1="0" x2="470" y1="{WL}" y2="{WL}" class="sb w2"/>')
g.append(f'<path d="M205,{WL} L235,{WL-62} L265,{WL}Z" class="fk"/><path d="M205,{WL} L265,{WL} L430,{H-30} L40,{H-30}Z" class="fn sk w2 dash"/>')
g.append(f'<text x="24" y="30" class="b" style="font-size:20px">Cases averted: the part we can see, and the rest</text>')
g.append(f'<text x="278" y="{WL-34}" class="b s13">recorded in clinics</text><text x="278" y="{WL-16}" class="s13">30,900 – 60,400 averted</text>')
g.append(f'<text x="235" y="{WL+150}" class="mid b" style="font-size:16px">× 22 true cases</text><text x="235" y="{WL+172}" class="mid s13">0.7M – 1.3M averted</text><text x="235" y="{H-6}" class="mid tm s12">ratio from India 2020: 186,000 recorded vs ~4.1M estimated (E3)</text>')
mx=510
g.append(f'<text x="{mx}" y="72" class="tm s13 b">the math</text>')
steps=[('−3.1 / −6.1','cases / million / month (overall / urban)'),('× 9 months','Sep 2020 – May 2021'),('× 1,100 M people','22 states, minus control districts'),
       ('= 30,900 / 60,400','recorded cases averted'),('$202,000 ÷ that','total ad spend'),('= $6.50 / $3.40','per recorded case averted'),('÷ 22','under-reporting'),('= $0.30 / $0.15','per true case averted')]
y=100
for i,(a,b) in enumerate(steps):
    bold=a.startswith('=')
    col='var(--chp)' if i==5 else ('var(--tgt)' if i==7 else 'var(--ink)')
    g.append(f'<text x="{mx}" y="{y}" class="{"b" if bold else ""}" style="font-size:{18 if bold else 15}px;fill:{col}">{a}</text><text x="{mx+175}" y="{y}" class="tm s12">{b}</text>')
    if i==5: g.append(f'<line x1="{mx}" x2="940" y1="{y+14}" y2="{y+14}" class="sb w1" stroke-dasharray="3 3"/><text x="940" y="{y+30}" class="end tm s12">waterline</text>')
    y+=40 if bold else 34
g.append(f'<text x="{mx}" y="{H-14}" class="tm s12">Assumes study-state effects extend to all 22 states (thesis: "interpret cautiously").</text></svg>')
M10A=''.join(g)

# M10 B: the chain
W,H=960,250; g=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="cost chain">']
g.append('<text x="24" y="32" class="b" style="font-size:20px">From one coefficient to a price per case (urban estimate)</text>')
box=[('6.1','cases / M / month','DiD, urban'),('54.9','cases / M','× 9 months'),('60,400','cases averted','× 1,100 M people'),('$3.40','per recorded case','$202k ÷'),('$0.15','per true case','÷ 22')]
x=24; bw=160
for i,(n,u,o) in enumerate(box):
    col='var(--chp)' if i==3 else ('var(--tgt)' if i==4 else 'var(--ink)')
    g.append(f'<rect x="{x}" y="80" width="{bw}" height="100" rx="8" class="fn sk w2"/><text x="{x+bw/2}" y="128" class="mid b" style="font-size:26px;fill:{col}">{n}</text><text x="{x+bw/2}" y="152" class="mid s13">{u}</text><text x="{x+bw/2}" y="70" class="mid tm s13">{o}</text>')
    if i<4: g.append(f'<text x="{x+bw+12}" y="136" class="b" style="font-size:22px">→</text>')
    x+=bw+28
g.append(f'<text x="24" y="{H-30}" class="tm s12">Overall estimate: 3.1 → 28.1 → 30,900 → $6.50 → $0.30. Build left to right, one click per box.</text><text x="24" y="{H-12}" class="tm s12">Ad spend only; the agency\'s implementation support ($44,200) and ad design are excluded, as is standard in the marketing literature.</text></svg>')
M10B=''.join(g)

# M10 C: two icebergs, same shape
W,H=960,330; g=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="two icebergs">']
g.append('<text x="24" y="32" class="b" style="font-size:20px">The same 1-in-22 waterline applies to the cases we averted</text>')
for cx,top,bot,t1,t2 in [(240,'186,000 recorded','~4.1M estimated','Malaria in India, 2020',''),(700,'60,400 recorded','~1.3M true','Cases the campaign averted','(urban estimate)')]:
    WL=120
    g.append(f'<rect x="{cx-200}" y="{WL}" width="400" height="{H-WL-40}" class="fbs"/><line x1="{cx-200}" x2="{cx+200}" y1="{WL}" y2="{WL}" class="sb w2"/>')
    g.append(f'<path d="M{cx-18},{WL} L{cx},{WL-40} L{cx+18},{WL}Z" class="fk"/><path d="M{cx-18},{WL} L{cx+18},{WL} L{cx+130},{H-50} L{cx-130},{H-50}Z" class="fn sk w2 dash"/>')
    g.append(f'<text x="{cx+26}" y="{WL-14}" class="b s13">{top}</text><text x="{cx}" y="{WL+120}" class="mid b">{bot}</text><text x="{cx}" y="68" class="mid tm s13">{t1} {t2}</text>')
g.append(f'<text x="24" y="{H-14}" class="tm s12">Left is E3. Right reuses the shape for our estimate: $202k buys $3.40 per recorded case, $0.15 per true case.</text></svg>')
M10C=''.join(g)

# ---- insert M9 (and move need after mr1)
i,j=nb('m9'); blk=s[i:j]; s=s[:i]+s[j:]
blk=re.sub(r'<article class="card[^"]*m910">.*?</article>\n?','',blk,flags=re.S)
blk=re.sub(r'<h3>M9 · [^<]*</h3>','<h3>M9 · What it costs to recruit where (Ch1-style, comes right after R1)</h3>',blk)
blk=blk.replace('A · Direction table <span class=pill>Recommended</span>','A · Direction table')
k=blk.find('</article>',blk.find('card paper'))+len('</article>')
blk=blk[:k]+'\n'+card('wide rec',M9C,'C · Same malaria, five times the price <span class="pill">New</span>','The Ch1 toy ($1 vs $9) with real numbers: the 79 districts we could afford vs the 42 we dropped. Recruiting cost $0.84 vs $4.42 per completed survey, malaria positivity identical, and the cheap districts are the solid-house, urban, populous ones.','This is the Ch1 price slide transplanted: prices first, then who they select. It sets up the whole chapter: the platform\'s prices sort places the same way they will later sort people.','tables/districts_characteristics_bystudy.tex; body.tex §District selection')+'\n'+card('wide',M9D,'D · One chart of everything that differs <span class="pill">New</span>','Normalized differences, in-study minus excluded: price (orange) and connectivity/wealth (black) differ by about one standard deviation; malaria (blue) by almost nothing.','Like a balance plot the economists know. Less memorable than C; good as the backup or the click after.','tables/districts_characteristics_bystudy.tex')+'\n'+blk[k:]
a,b=nb('mr1'); s=s[:b]+blk+s[b:]
# ---- M10
i,j=nb('m10'); blk=s[i:j]
blk=re.sub(r'<article class="card[^"]*m910">.*?</article>\n?','',blk,flags=re.S)
blk=blk.replace('A · Cost ladder <span class=pill>Recommended</span>','A · Cost ladder')
g0=blk.find('<div class="grid">')+len('<div class="grid">')
blk=blk[:g0]+'\n'+card('wide rec',M10A,'A3 · The iceberg, with the math beside it <span class="pill">New</span>','E3\'s iceberg, now for cases averted: the tip is what clinics recorded (30,900–60,400), underwater is ×22. The math runs down the right and crosses the waterline exactly where the price drops from $3.40–6.50 to $0.15–0.30.','The picture explains the ×22 before the arithmetic needs it; the waterline in the math column is the same line as in the water.','body.tex §Cost-effectiveness; E3')+'\n'+card('wide',M10B,'B3 · The chain, one click per box <span class="pill">New</span>','6.1 → 54.9 → 60,400 → $3.40 → $0.15, each arrow labelled with its operation. Overall-estimate chain in the footnote.','Easiest to defend line by line; pairs with the iceberg as the next click if you want the math on its own slide.','body.tex §Cost-effectiveness')+'\n'+card('wide',M10C,'C3 · Two icebergs, same waterline <span class="pill">New</span>','India\'s 2020 malaria iceberg (E3) next to ours, so the ×22 is visibly the same ratio applied to the campaign\'s estimate.','Pure intuition; no arithmetic on screen. Use if the math goes in speech only.','E3; body.tex §Cost-effectiveness')+'\n'+blk[g0:]
s=s[:i]+blk+s[j:]
open(p,'w',encoding='utf-8').write(s)
