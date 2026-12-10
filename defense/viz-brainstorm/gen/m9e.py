"""M9 E: the 158 strata (79 districts x 2 dwelling strata) as a Ch1-style grid; C moved to appendix; iceberg cards dropped. Re-runnable."""
import re
p='index.html'; s=open(p,encoding='utf-8').read()
# --- drop iceberg cards in M10 and E3
for h in ['A3 · The iceberg, with the math beside it','H3 · The waterline on one ruler, with benchmarks','C3 · Two icebergs, same waterline','B3 · The chain, one click per box','A · Cost ladder','B · The arithmetic']:
    i=s.find(h)
    if i<0: continue
    st=s.rfind('<article',0,i); e=s.find('</article>',i)
    art=s[st:e]
    if 'Dropped' in art: continue
    art2=re.sub(r'<article class="card([^"]*)"',lambda m:'<article class="card'+m.group(1).replace(' rec','')+'" style="opacity:.35"',art,count=1)
    art2=art2.replace(h,'<span class="pill">Dropped</span> '+h,1)
    s=s[:st]+art2+s[e:]
s=s.replace('<h3>E3 · Under-reporting iceberg</h3>','<h3>E3 · Under-reporting iceberg <span class="pill">Dropped</span></h3>')
# --- M9
a=s.find('<div class="need" id="m9">'); b=s.find('<div class="need"',a+10); blk=s[a:b]
blk=re.sub(r'<article class="card[^"]*m9e">.*?</article>\n?','',blk,flags=re.S)
blk=blk.replace('C · Same malaria, five times the price <span class="pill">New</span>','<span class="pill">Appendix</span> C · Same malaria, five times the price')
blk=blk.replace('<article class="card wide rec m910">','<article class="card wide m910">')
blk=re.sub(r'<h3>M9 · [^<]*</h3>','<h3>M9 · The strata: districts × dwelling, each with its own price (right after R1)</h3>',blk)
import csv, math
MA='/home/nandan/Documents/malaria-no-more/analysis/analysis/data/raw/ma.csv'
rows=sorted(csv.DictReader(open(MA)),key=lambda r:float(r['cost_per_completion']))
N=len(rows); x0=150; cw=9.6; W=960
lo,hi=math.log(min(float(r['cost_per_completion']) for r in rows)),math.log(max(float(r['cost_per_completion']) for r in rows))
g=[f'<svg viewBox="0 0 {W} 360" role="img" aria-label="strata grid with prices">',
 f'<text x="24" y="30" class="b" style="font-size:20px">{2*N} strata: {N} districts × 2 dwelling types, each priced separately</text>',
 '<text x="24" y="50" class="tm s13">districts sorted by what a completed survey cost in the 2020 scoping run: an 18× spread, same ads and budget everywhere</text>']
g.append(f'<text x="{x0-8}" y="104" class="end s13 b">solid / semi-solid</text><text x="{x0-8}" y="120" class="end tm s12">quota 70%</text>')
g.append(f'<text x="{x0-8}" y="164" class="end s13 b">non-solid</text><text x="{x0-8}" y="180" class="end tm s12">quota 30%</text>')
for k,r in enumerate(rows):
    x=x0+k*cw; c=float(r['cost_per_completion']); t=(math.log(c)-lo)/(hi-lo)
    sh=float(r['kutchas'])
    g.append(f'<rect x="{x:.1f}" y="82" width="{cw-1.6:.1f}" height="52" rx="2" style="fill:var(--chp);fill-opacity:{0.12+0.88*t:.2f}"/>')
    g.append(f'<rect x="{x:.1f}" y="142" width="{cw-1.6:.1f}" height="52" rx="2" class="sb w1" style="fill:var(--tgt);fill-opacity:{min(1,sh/0.5):.2f}"/>')
    if r['audienced']=='True': g.append(f'<circle cx="{x+(cw-1.6)/2:.1f}" cy="206" r="2.6" class="fk"/>')
xe=x0+N*cw
g.append(f'<text x="{x0}" y="76" class="s12 to">₹18 per completed survey (~$0.24)</text><text x="{xe}" y="76" class="end s12 to">₹333 (~$4.50)</text>')
g.append(f'<text x="{x0}" y="226" class="s12 tm">orange = cost per completed survey (log) · blue = non-solid share of scoping respondents · ● = lookalike ad set added</text>')
g.append(f'<text x="24" y="262" class="s13"><tspan class="b">How a cell is reached:</tspan> solid row = broad ad set on the district\'s circles; non-solid row = a lookalike of earlier non-solid respondents.</text>')
g.append(f'<text x="24" y="282" class="s13">The chatbot\'s dwelling question assigns each respondent to a cell; 70/30 quotas set each district\'s target.</text>')
g.append(f'<text x="24" y="312" class="tm s12">Data: malaria-no-more …/data/raw/ma.csv ({N} districts as run; thesis analyses 79). Prices per district (scoping); per-cell prices not saved.</text>')
g.append(f'<text x="24" y="330" class="tm s12">INR→USD at ~74. Lookalike rule (monitor.ipynb): non-solid share under 30%, and saturated or affordable.</text></svg>')
SV=''.join(g)
card=f'<article class="card wide rec m9e"><div class="fig">{SV}</div><h4>E · The strata, Ch1-style grid, with real district prices <span class="pill">New</span></h4><p>The Ch1 72-cell grid, now 80 districts as run × 2 dwelling strata (the thesis analyses 79). Same story: each cell is an ad set, each has a price, the optimizer reallocates. R3 then shows the mechanism in detail and R4 whether it worked.</p><p class="why">Prices are the August 2020 scoping cost per completed survey, per district (ma.csv in the paper repo). Prices vary 18× across districts. Non-solid share barely tracks price (corr 0.11); solid-house share does (−0.34), so claim only that prices differ a lot. Dots: where the non-solid lookalike was added.</p><dl><dt>Source</dt><dd>malaria-no-more/analysis/analysis/data/raw/ma.csv; recruitment configs; monitor.ipynb</dd><dt>Effort</dt><dd>done; within-district (per-cell) prices were not saved</dd></dl></article>'
g0=blk.find('<div class="grid">')+len('<div class="grid">'); blk=blk[:g0]+'\n'+card+'\n'+blk[g0:]
s=s[:a]+blk+s[b:]; open(p,'w',encoding='utf-8').write(s)
