"""M10 benchmarks: our cost per case averted vs published malaria interventions (Conteh et al. 2021, 2018 USD)
and vs digital/behavioural health campaigns (as summarized in Athey et al. 2023 PNAS). Re-runnable."""
import re, math
p='index.html'; s=open(p,encoding='utf-8').read()
def lx(v,a,b,lo=0.1,hi=500): return a+(b-a)*(math.log10(v)-math.log10(lo))/(math.log10(hi)-math.log10(lo))
def axis(g,a,b,y,lo=0.1,hi=500,ticks=(0.1,0.3,1,3,10,30,100,300)):
    g.append(f'<line x1="{a}" x2="{b}" y1="{y}" y2="{y}" class="sm w1"/>')
    for t in ticks:
        x=lx(t,a,b,lo,hi); g.append(f'<line x1="{x:.0f}" x2="{x:.0f}" y1="{y}" y2="{y+5}" class="sm w1"/><text x="{x:.0f}" y="{y+20}" class="mid tm s12">${t:g}</text>')
def row(g,a,b,y,lab,sub,lo_,hi_,kind):
    col={'us':'var(--chp)','true':'var(--tgt)','bm':'var(--ink)','oth':'var(--mut)'}[kind]
    g.append(f'<text x="{a-14}" y="{y+1}" class="end {"b" if kind in ("us","true") else ""}" style="font-size:14px;{"fill:"+col if kind in ("us","true") else ""}">{lab}</text><text x="{a-14}" y="{y+16}" class="end tm s12">{sub}</text>')
    x1,x2=lx(lo_,a,b),lx(hi_,a,b)
    if hi_>lo_: g.append(f'<line x1="{x1:.0f}" x2="{x2:.0f}" y1="{y-4}" y2="{y-4}" style="stroke:{col}" stroke-width="8" stroke-linecap="round"/>')
    else: g.append(f'<circle cx="{x1:.0f}" cy="{y-4}" r="6" style="fill:{col}"/>')
    t=f'${lo_:g}' if hi_==lo_ else f'${lo_:g}–{hi_:g}'
    g.append(f'<text x="{max(x1,x2)+12:.0f}" y="{y}" class="s13 {"b" if kind in ("us","true") else "tm"}">{t}</text>')

# ---------- D3: malaria interventions
A,B=330,900
g=['<svg viewBox="0 0 960 470" role="img" aria-label="cost per malaria case averted vs other interventions">','<text x="24" y="30" class="b" style="font-size:20px">Cost per malaria case averted: the campaign vs standard interventions</text><text x="24" y="50" class="tm s13">log scale, US dollars</text>']
R=[('Facebook campaign','recorded cases (clinic data)',3.4,6.5,'us'),('Facebook campaign','true cases (÷22 under-reporting)',0.15,0.30,'true'),
   ('Bednets (ITN vs none)','per episode averted · 1 study',5.85,5.85,'bm'),('Larviciding','Tanzania · societal',2.62,2.62,'bm'),
   ('IPT in infants','per episode averted · 2 studies',0.86,22.46,'bm'),('Seasonal chemoprevention','Ghana · median',121.5,121.5,'bm')]
y=96
for i,r in enumerate(R):
    row(g,A,B,y,*r); y+=48 if i!=1 else 62
    if i==1: g.append(f'<line x1="24" x2="940" y1="{y-30}" y2="{y-30}" class="sm w1"/><text x="24" y="{y-14}" class="tm s12">published (Conteh et al. 2021, systematic review; 2018 USD; mostly sub-Saharan Africa; provider perspective unless noted)</text>'); y+=14
axis(g,A,B,y-10)
g.append(f'<text x="24" y="{y+40}" class="tm s12">Campaign: ad spend only ($202k), extrapolated to 22 states. Trials count episodes by active surveillance: closer to "true" than "recorded".</text></svg>')
D3=''.join(g)

# ---------- G3: other digital/behavioural health campaigns (different outcomes)
g=['<svg viewBox="0 0 960 450" role="img" aria-label="cost per outcome, other health campaigns">','<text x="24" y="30" class="b" style="font-size:20px">Other health-behaviour campaigns: cost per extra outcome</text><text x="24" y="50" class="tm s13">log scale, US dollars · outcomes differ, so read orders of magnitude only</text>']
R=[('Facebook malaria campaign','per recorded case averted (ours)',3.4,6.5,'us'),
   ('YouTube ads, COVID vaccine','per extra vaccination · Larsen et al.',1,1,'bm'),('Meta ads, COVID vaccine','per extra vaccination · Athey et al. 2023',5.68,5.68,'bm'),
   ('Vax-a-Million lottery (Ohio)','per extra vaccination · 2 studies',49,68,'bm'),('Flu outreach, US seniors','per extra vaccination · Krieger et al.',88,380,'bm'),('Cash for COVID vaccine (Sweden)','per extra vaccination · Campos-Mercade',400,400,'bm')]
y=96
for i,r in enumerate(R):
    row(g,A,B,y,*r); y+=48
    if i==0: g.append(f'<line x1="24" x2="940" y1="{y-26}" y2="{y-26}" class="sm w1"/>'); y+=8
axis(g,A,B,y-10,ticks=(0.1,0.3,1,3,10,30,100,300))
g.append(f'<text x="24" y="{y+40}" class="tm s12">Comparators as summarized in Athey et al. (2023, PNAS), p. 2. Meta figure: $3.41 per influenced person × survey-to-vaccination bridge.</text></svg>')
G3=''.join(g)

# ---------- H3: compact waterline + benchmarks on one ruler
A,B=250,900
g=['<svg viewBox="0 0 960 300" role="img" aria-label="waterline on a cost ruler">','<text x="24" y="30" class="b" style="font-size:20px">Below the waterline, cheaper than a bednet</text>']
yA=150
g.append(f'<rect x="{A}" y="{yA}" width="{B-A}" height="70" class="fbs"/><line x1="{A}" x2="{B}" y1="{yA}" y2="{yA}" class="sb w2"/><text x="{B-4}" y="{yA+62}" class="end tm s12">underwater: ×22 under-reporting</text>')
xr1,xr2=lx(3.4,A,B),lx(6.5,A,B); xt1,xt2=lx(0.15,A,B),lx(0.30,A,B)
g.append(f'<line x1="{xr1:.0f}" x2="{xr2:.0f}" y1="{yA-34}" y2="{yA-34}" style="stroke:var(--chp)" stroke-width="10" stroke-linecap="round"/><text x="{xr2+12:.0f}" y="{yA-29}" class="b to">$3.40–6.50 per recorded case</text>')
g.append(f'<line x1="{xt1:.0f}" x2="{xt2:.0f}" y1="{yA+38}" y2="{yA+38}" style="stroke:var(--tgt)" stroke-width="10" stroke-linecap="round"/><text x="{xt2+12:.0f}" y="{yA+43}" class="b tb">$0.15–0.30 per true case</text>')
g.append(f'<path d="M{(xr1+xr2)/2:.0f} {yA-26} C {(xr1+xr2)/2-60:.0f} {yA}, {(xt1+xt2)/2+60:.0f} {yA+10}, {(xt1+xt2)/2+8:.0f} {yA+30}" fill="none" class="sk w1" marker-end="url(#arh3)"/><text x="{(xr1+xt2)/2:.0f}" y="{yA+20}" class="mid tm s12">÷ 22</text>')
for v,l,yy,an in [(5.85,'bednets $5.85',74,'start'),(2.62,'larviciding $2.62',74,'end'),(121.5,'chemoprevention $121.5',74,'middle')]:
    x=lx(v,A,B); dx={'start':4,'end':-4,'middle':0}[an]; g.append(f'<line x1="{x:.0f}" x2="{x:.0f}" y1="60" y2="{yA+70}" class="sm w1" stroke-dasharray="3 3"/><text x="{x+dx:.0f}" y="{yy}" text-anchor="{an}" class="s13">{l}</text>')
axis(g,A,B,yA+70)
g.append('<defs><marker id="arh3" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--ink)"/></marker></defs>')
g.append(f'<text x="24" y="{yA+120}" class="tm s12">The iceberg (A3) folded into one ruler: the tip and the underwater part become two bars, with published interventions as reference lines.</text><text x="24" y="{yA+136}" class="tm s12">Benchmarks: Conteh et al. (2021), per episode/case averted, 2018 USD. Ours: ad spend only.</text></svg>')
H3=''.join(g)

def card(cls,fig,h,pp_,why,src):
    return f'<article class="card wide {cls} m10b"><div class="fig">{fig}</div><h4>{h}</h4><p>{pp_}</p><p class="why">{why}</p><dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>done</dd></dl></article>'
a=s.find('<div class="need" id="m10">'); b=s.find('<div class="need"',a+10); e=s.find('</section>',a); b=e if b<0 or b>e else b
blk=re.sub(r'<article class="card wide[^"]*m10b">.*?</article>\n?','',s[a:b],flags=re.S)
blk=blk.replace('<span class="pill">New</span>\',\'E3','x') 
blk=blk.replace('A3 · The iceberg, with the math beside it <span class="pill">New</span>','A3 · The iceberg, with the math beside it <span class="pill">Liked; too big</span>')
blk=blk.replace('<article class="card wide rec m910">','<article class="card wide m910">',1)
g0=blk.find('<div class="grid">')+len('<div class="grid">')
blk=blk[:g0]+'\n'+card('rec',H3,'H3 · The waterline on one ruler, with benchmarks <span class="pill">New</span>','A3\'s iceberg compressed into a single log-dollar ruler: our cost per recorded case above the waterline, per true case below it, an arrow ÷22 between, and bednets, larviciding and SMC as reference lines.','Keeps the iceberg idea in a third of the space and answers "compared to what?" on the same axis. The math can be spoken or put in B3 as the next click.','body.tex §Cost-effectiveness; Conteh et al. 2021 Table 1 / text (2018 USD)')+'\n'+card('',D3,'<span class="pill">Locked</span> D3 · Against standard malaria interventions','Cost per case/episode averted on a log scale: the campaign (recorded and true) above the rule; published bednet, larviciding, IPTi and SMC estimates below it.','The fairest comparison is the true-case figure, since trials count episodes by active surveillance. Even recorded-case cost sits in the range of bednets.','Conteh et al. 2021 (Value in Health), §Unit cost and cost-effectiveness')+'\n'+card('',G3,'<span class="pill">Locked</span> G3 · Against other health-behaviour campaigns','Cost per extra outcome for digital and incentive campaigns: YouTube $1 and Meta $5.68 per COVID vaccination, lotteries $49–68, flu outreach $88–380, cash $400. Ours sits with the ad campaigns.','Different outcomes (vaccinations vs malaria cases), so it is orders of magnitude only; the thesis makes this same comparison in prose.','Athey et al. 2023 PNAS, p. 2 (local PDF)')+'\n'+blk[g0:]
s=s[:a]+blk+s[b:]; open(p,'w',encoding='utf-8').write(s)
