"""M8 v2: feed results in the M4 house style (A2 forest plot + B table), with the campaign evaluation's
bednet row beside the feed experiment's on one shared scale. Re-runnable.
Campaign: survey_outcomes_bySES (household share sleeping under net, panel during). Feed: bednets_careseeking_individual
(respondent slept under net, HH owning a net; care-seeking within 24h if high fever). Feed SEs heteroskedasticity-robust."""
import re
p='index.html'; s=open(p,encoding='utf-8').read()
# label, sub, design, All(b,se,st,N,mean), High(b,se,st,N,mean), Low(...), inter(coef,p,ptype)
O=[('Bednet use','campaign evaluation','HH share · during','camp',(0.025,0.017,'',3900,0.661),(0.067,0.024,'***',1929,0.614),(-0.016,0.019,'',1971,0.707),(0.084,0.006,'FDR')),
   ('Bednet use','feed experiment','own use · HH owns a net','feed',(0.069,0.029,'**',1043,0.654),(0.074,0.043,'*',520,0.599),(0.077,0.038,'**',523,0.704),(-0.006,0.911,''))]
pp=lambda x:100*x
W,H=960,360; g=[]
g.append('<text x="24" y="30" class="b" style="font-size:20px">Same content, two deliveries: the SES gap closes when we choose who is treated</text>')
X0,X1=250,610
g.append(f'<text x="{X0}" y="62" class="tm s13">effect, percentage points (95% CI) · bednet rows share one scale</text>')
g.append('<text x="700" y="62" class="tm s13 b">High − Low</text><text x="700" y="78" class="tm s12">T×High, p</text><text x="850" y="62" class="tm s13 b">Control</text><text x="850" y="78" class="tm s12">mean</text>')
rngs={'Bednet use':16}
y=96
for i,(lab,des,sub,kind,al,hi,lo,it) in enumerate(O):
    rng=rngs[lab]; X=lambda v:X0+(X1-X0)*(pp(v)+rng)/(2*rng)
    col='var(--chp)' if kind=='camp' else 'var(--tgt)'
    g.append('<g opacity=".38">' if kind=='camp' else '<g>')
    g.append(f'<text x="24" y="{y+14}" class="b" style="font-size:16px">{lab}</text><text x="24" y="{y+32}" class="s13 b">{des}</text><text x="24" y="{y+48}" class="tm s12">{sub}</text>')
    g.append(f'<line x1="{X(0):.1f}" x2="{X(0):.1f}" y1="{y-4}" y2="{y+78}" class="sm w1" stroke-dasharray="3 3"/>')
    for k,(nm,v,cls) in enumerate((('All',al,'k'),('High SES',hi,'o'),('Low SES',lo,'b'))):
        yy=y+8+k*22; a_,b_=v[0]-1.96*v[1],v[0]+1.96*v[1]
        g.append(f'<text x="{X0-10}" y="{yy+5}" class="end s13 {"" if cls=="k" else "t"+cls}">{nm}</text>')
        g.append(f'<line x1="{X(a_):.1f}" x2="{X(b_):.1f}" y1="{yy}" y2="{yy}" class="s{cls} w2"/><circle cx="{X(v[0]):.1f}" cy="{yy}" r="5" class="f{cls}"/>')
        g.append(f'<text x="{X(b_)+6:.1f}" y="{yy+4}" class="s12 tm">{pp(v[0]):+.1f}{v[2]}</text>')
    for t in ((-10,0,10) if rng>10 else (-5,0,5)): g.append(f'<text x="{X(t/100):.1f}" y="{y+86}" class="mid tm s12">{t:+g}</text>')
    sig=it[1]<0.05
    g.append(f'<text x="700" y="{y+30}" class="s13 {"b" if sig else "tm"}">{it[0]*100:+.1f} · p{"<sub>FDR</sub>" if it[2] else ""}={it[1]:.3f}</text>'.replace('<sub>FDR</sub>','<tspan baseline-shift="sub" font-size="10">FDR</tspan>'))
    g.append(f'<text x="850" y="{y+30}" class="s13 tm">{al[4]*100:.1f}%</text>')
    if kind=='camp': g.append(f'<text x="24" y="{y+66}" class="s12 tm">reference: the campaign (M4)</text>')
    g.append('</g>')
    y+=112
g.append(f'<text x="24" y="{H-42}" class="tm s12">Campaign evaluation: ITT, district-level T, state FE, SE clustered by district (79); SES split post hoc; High − Low p is Benjamini–Hochberg FDR.</text>')
g.append(f'<text x="24" y="{H-26}" class="tm s12">Feed experiment: OLS, y = α + β₁·Individual T + β₂·T(district) + θ(state) + ε; robust SE; N = 1,043 respondents in households owning a net.</text>')
g.append(f'<text x="24" y="{H-10}" class="tm s12">The two bednet outcomes differ slightly (household share vs the respondent\'s own use). * p&lt;0.1, ** p&lt;0.05, *** p&lt;0.01.</text>')
A2=f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="forest plot, campaign vs feed">{"".join(g)}</svg>'

def cell(v,bold=False):
    w='font-weight:700' if bold else ''
    return f'<td style="text-align:center;{w}">{v[0]:.3f}<sup>{v[2]}</sup><br><span style="color:var(--mut);font-weight:400">({v[1]:.3f})</span></td>'
th='style="text-align:center;padding:4px 10px"'; rows=''
for i,(lab,des,sub,kind,al,hi,lo,it) in enumerate(O):
    col='var(--chp)' if kind=='camp' else 'var(--tgt)'
    if i==1: rows+='<tr><td colspan="6" style="border-top:1px solid var(--rule);padding-top:4px"></td></tr>'
    op=' style="opacity:.4"' if kind=='camp' else ''
    rows+=(f'<tr{op}><td style="padding:6px 10px 6px 0"><b>{lab}</b> · <b>{des}</b>{" <i>(reference)</i>" if kind=="camp" else ""}<br><span style="color:var(--mut);font-size:13px">{sub}</span></td>'
           f'{cell(al,bool(al[2]))}{cell(hi,kind=="camp")}{cell(lo,kind=="feed" and lab=="Bednet use")}'
           f'<td style="text-align:center;{"font-weight:700" if it[1]<0.05 else ""}">{it[0]:+.3f}<br><span style="color:var(--mut);font-weight:400;font-size:13px">p{"<sub>FDR</sub>" if it[2] else ""} = {it[1]:.3f}</span></td>'
           f'<td style="text-align:center;color:var(--mut)">{al[4]:.3f}<br><span style="font-size:12px">N = {al[3]:,}</span></td></tr>')
B=f'''<div style="font-size:15px;line-height:1.25;padding:6px 4px"><table style="border-collapse:collapse;width:100%;border-top:2px solid var(--ink);border-bottom:2px solid var(--ink)">
<tr style="border-bottom:1px solid var(--ink)"><th style="text-align:left;padding:6px 0">Outcome · design</th><th {th}>All</th><th {th}><span style="color:var(--chp)">High SES</span></th><th {th}><span style="color:var(--tgt)">Low SES</span></th><th {th}>T × High SES</th><th {th}>Control mean</th></tr>{rows}</table>
<p style="font-size:12px;color:var(--mut);margin:6px 0 0">Campaign row: Table B.10 (ITT, state FE, SE clustered by district; FDR p). Feed rows: Table B.13 (<i>y<sub>idz</sub> = α + β<sub>1</sub> Individual T<sub>idz</sub> + β<sub>2</sub> T<sub>dz</sub> + θ<sub>z</sub> + ε<sub>idz</sub></i>; robust SE; conventional p). The district T coefficient in the feed regressions is small and insignificant throughout. * p&lt;0.1, ** p&lt;0.05, *** p&lt;0.01.</p></div>'''

def card(cls,fig,h,pp_,why):
    return f'<article class="card wide m8v2 {cls}">{fig}<h4>{h}</h4><p>{pp_}</p><p class="why">{why}</p><dl><dt>Source</dt><dd>tables/survey_outcomes_bySES.tex, bednets_careseeking_individual.tex</dd><dt>Effort</dt><dd>done</dd></dl></article>'
cA=card('rec',f'<div class="fig">{A2}</div>','<span class="pill">Locked</span> A2 · Feed results in the house style, campaign greyed for reference','Exactly the M4-A2 layout (rows All / High / Low, interaction p and control mean at right, spec at the bottom), with the campaign evaluation\'s bednet row directly above the feed experiment\'s on the same −16 to +16 pp scale, greyed as a reference; the feed row is the result. Care-seeking moved to backup: the feed measured an intention, the campaign measured actual care-seeking after a fever, so they are not comparable. Design names in black so orange/blue keep meaning High/Low SES.','Reads as C did (blue moves from below zero to level with orange) but in the same grammar as every other result slide. The High − Low column carries the point: +8.4 pp (p<sub>FDR</sub> = 0.006) in the campaign, −0.6 pp (p = 0.911) in the feed.')
cB=card('',B,'<span class="pill">Locked</span> B · The matching table','Same columns as M4-B. Feed row from Table B.13; the campaign row (greyed) from Table B.10, for reference.','Click after A2. The footnote states which p-values are FDR (campaign) and which are conventional (feed), so nobody compares them as like for like without warning.')
a=s.find('<div class="need" id="m8">'); b=s.find('<div class="need"',a+10); blk=s[a:b]
blk=re.sub(r'<article class="card wide m8v2[^"]*">.*?</article>\n?','',blk,flags=re.S)
k=blk.find('</article>',blk.find('card paper'))+len('</article>')
blk=blk[:k]+'\n'+cA+'\n'+cB+'\n'+blk[k:]
blk=blk.replace('C · Delivery vs content, side by side <span class=pill>Recommended</span>','C · Delivery vs content, side by side (folded into A2)')
s=s[:a]+blk+s[b:]; open(p,'w',encoding='utf-8').write(s)
