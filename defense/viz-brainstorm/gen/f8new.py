"""F8 options from vlab.digital's verified production figures (CLAIMS.md C-010/016/017/019/089/090/091/098)."""
import json,re
V='/home/nandan/Documents/vlab-research/vlab.digital/scripts/data/'
ac=json.load(open(V+'ad-cost.json')); th=json.load(open(V+'throughput.json')); cv=json.load(open(V+'coverage.json'))
tot=cv['totals']
# ---- B2: big numbers (as of 2026-08)
nums=[('175','studies fielded'),(f"{tot['countries']}",'countries'),(f"{tot['respondents']:,}",'respondents'),(f"{tot['responses']/1e6:.1f}M",'survey responses')]
g=[]
for i,(n,l) in enumerate(nums):
    x=20+i*170
    g.append(f'<text x="{x}" y="60" class="xl">{n}</text><text x="{x}" y="86" class="tm s13">{l}</text>')
g.append('<text x="20" y="128" class="tm s12">Virtual Lab production database, 2022 → Aug 2026 (vlab.digital, claims C-010, C-016, C-017, C-019)</text>')
big=f'<svg viewBox="0 0 700 140" style="max-width:760px" role="img" aria-label="platform scale">{"".join(g)}</svg>'
# ---- D: ad cost per new respondent across 44 studies, with the US study marked
p=ac['percentiles']; L,R=40,660; mx=9.0
X=lambda v:L+(R-L)*v/mx
g=[]
for v in range(0,10):
    g.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="40" y2="110" class="sm grid w1"/><text x="{X(v):.1f}" y="128" class="tm mid s12">${v}</text>')
g.append(f'<line x1="{X(ac["min"]):.1f}" x2="{X(ac["max"]):.1f}" y1="75" y2="75" class="sm w1"/>')
g.append(f'<line x1="{X(p["p10"]):.1f}" x2="{X(p["p90"]):.1f}" y1="75" y2="75" class="sk w2"/>')
g.append(f'<rect x="{X(p["p25"]):.1f}" y="63" width="{X(p["p75"])-X(p["p25"]):.1f}" height="24" class="fk"/>')
g.append(f'<rect x="{X(p["median"])-2:.1f}" y="59" width="4" height="32" class="fo"/>')
g.append(f'<text x="{X(p["median"]):.1f}" y="52" class="mid s13 b to">median ${p["median"]:.2f}</text>')
g.append(f'<text x="{X(ac["max"]):.1f}" y="70" class="end s12 tm">max ${ac["max"]}</text>')
g.append(f'<line x1="{X(6.30):.1f}" x2="{X(6.30):.1f}" y1="40" y2="110" class="sb w3"/><text x="{X(6.30)+6:.1f}" y="104" class="s13 tb b">our US study $6.30</text>')
g.append(f'<text x="{L}" y="24" class="b">Ad cost per new respondent, 44 production studies</text>')
g.append(f'<text x="{L}" y="150" class="tm s12">box = middle half (${p["p25"]}–${p["p75"]}); line = p10–p90 (${p["p10"]}–${p["p90"]}); advertising only, no incentives</text>')
cost=f'<svg viewBox="0 0 700 160" style="max-width:760px" role="img" aria-label="ad cost per respondent across studies">{"".join(g)}</svg>'
# ---- E: regions (C-098)
reg=[('MENA',311363),('Sub-Saharan Africa',143816),('Americas',136558),('South & SE Asia',113460),('Europe & C. Asia',30573),('Pacific',2838)]
g=[];W=420
for i,(n,v) in enumerate(reg):
    y=20+i*30; w=W*v/reg[0][1]
    g.append(f'<text x="150" y="{y+15}" class="end s13">{n}</text><rect x="160" y="{y}" width="{w:.1f}" height="20" class="fk"/><text x="{166+w:.1f}" y="{y+15}" class="s13 tm">{v:,}</text>')
g.append('<text x="160" y="205" class="tm s12">respondents attributable to a country: 738,608 of 841,660 (C-097, C-098)</text>')
regs=f'<svg viewBox="0 0 700 215" style="max-width:760px" role="img" aria-label="respondents by region">{"".join(g)}</svg>'
src='<dl><dt>Source</dt><dd>vlab.digital scripts/data/*.json + CLAIMS.md (VERIFIED, read-only production DB, as of 2026-08-20/25)</dd><dt>Effort</dt><dd>done (data)</dd></dl>'
cards=f'''<article class="card wide rec" id="f8big"><div class="fig">{big}</div><h4>C · The platform today: four numbers, updated <span class="pill">New</span></h4><p>Replaces the thesis appendix (33 studies, 23 countries, 166,535 respondents) with the current production totals. Say "as of August 2026" so the gap with the thesis table is explained, not discovered.</p>{src}</article>
<article class="card wide" id="f8cost"><div class="fig">{cost}</div><h4>D · What a respondent costs, across 44 studies <span class="pill">New</span></h4><p>Per-study ad cost per newly recruited respondent (studies with 200+ new respondents). Median $1.05; our US validation study, at $6.30, sits in the expensive tail because of the tight 72-cell stratification in a high-cost market. Pre-empts "is $6.30 typical?".</p><p class="why">Advertising only. vlab.digital's own rule: never present this as a price.</p>{src}</article>
<article class="card wide" id="f8reg"><div class="fig">{regs}</div><h4>E · Where the respondents are <span class="pill">New</span></h4><p>Respondents by region. Simpler than a map and readable in five seconds.</p>{src}</article>
'''
p='index.html';s=open(p,encoding='utf-8').read()
s=re.sub(r'<article class="card wide(?: rec)?" id="f8(big|cost|reg)">.*?</article>\n?','',s,flags=re.S)
m=re.search(r'<div class="need" id="f8">.*?<article class="card paper">.*?</article>\n?',s,re.S)
s=s[:m.end()]+cards+s[m.end():]
blk=re.search(r'<div class="need" id="f8">.*?<div class="need" id="f9">',s,re.S).group(0)
nb=blk.replace('<article class="card rec">','<article class="card">').replace('<span class="pill">Recommended</span>','')
s=s.replace(blk,nb); open(p,'w',encoding='utf-8').write(s)
