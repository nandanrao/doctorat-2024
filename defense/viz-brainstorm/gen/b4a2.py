"""B4-A2: retention in the wild vs in our study (Bebbo's own app analytics, analysed after the fact). Writes gen/b4a2.fragment.html."""
W,H=960,540
INK='var(--ink)'; ORG='var(--chp)'; GR='var(--muted, #888)'
o=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Bebbo retention in the wild vs in the study">']
T=lambda x,y,t,c='',st='': o.append(f'<text x="{x}" y="{y}" class="{c}" style="{st}">{t}</text>')
T(24,34,"Our users started keener, then fell to the same 5% as users in the wild",'b','font-size:22px')
T(24,58,"After the fact: Bebbo’s own app analytics (2023 installs, Serbia + Bulgaria) compared with the parents we encouraged",'tm','font-size:13px')
# left panel
x0,x1,yt,yb=80,440,110,430
def Y(v): return yb-(yb-yt)*v/100
for v in (0,25,50,75,100):
    o.append(f'<line x1="{x0}" x2="{x1}" y1="{Y(v)}" y2="{Y(v)}" style="stroke:#ccc;stroke-width:1"/>'); T(x0-8,Y(v)+4,f'{v}%','end tm','font-size:12px')
T(x0,96,'First 30 days after download · % of downloaders','b','font-size:14px')
labs=['downloaded','used','&gt; 1 day','&gt; 3 days']; xs=[x0+20+i*(x1-x0-40)/3 for i in range(4)]
for x,l in zip(xs,labs): T(x,yb+22,l,'mid tm','font-size:13px')
series=[('In our study (n = 561 downloaders)',INK,[100,54.4,23.4,5.2],''),('In the wild (n = 42,281)',ORG,[100,26.8,13.8,5.2],'stroke-dasharray:6 4')]
for name,c,vals,da in series:
    pts=' '.join(f'{x},{Y(v)}' for x,v in zip(xs,vals))
    o.append(f'<polyline points="{pts}" style="fill:none;stroke:{c};stroke-width:3;{da}"/>')
    for x,v in zip(xs,vals):
        o.append(f'<circle cx="{x}" cy="{Y(v)}" r="5" style="fill:{c}"/>')
    for i,(x,v) in enumerate(zip(xs,vals)):
        if i in (1,2): T(x+(9 if c==INK else -9),Y(v)+(-8 if c==INK else 22),f'{v:g}%','b'+('' if c==INK else ' end'),f'fill:{c};font-size:14px')
T(xs[3]+8,Y(5.2)-12,'5.2% both','b','font-size:14px')
o.append(f'<line x1="{x0+150}" x2="{x0+178}" y1="{yt+8}" y2="{yt+8}" style="stroke:{INK};stroke-width:3"/>'); T(x0+184,yt+13,series[0][0],'','font-size:13px')
o.append(f'<line x1="{x0+150}" x2="{x0+178}" y1="{yt+28}" y2="{yt+28}" style="stroke:{ORG};stroke-width:3;stroke-dasharray:6 4"/>'); T(x0+184,yt+33,series[1][0],'',f'fill:{ORG};font-size:13px')
# right panel
X0,X1=540,920
o.append(f'<line x1="500" x2="500" y1="90" y2="470" style="stroke:#ddd"/>')
for v in (0,25,50,75,100):
    o.append(f'<line x1="{X0}" x2="{X1}" y1="{Y(v)}" y2="{Y(v)}" style="stroke:#ccc;stroke-width:1"/>'); T(X0-8,Y(v)+4,f'{v}%','end tm','font-size:12px')
T(X0,96,'In the wild: came back at least once after… · % of 42,281','b','font-size:14px')
lab2=['dl','used','1 d','30 d','60 d','90 d']; v2=[100,29.1,20.3,16.1,13.6,11.5]
X=[X0+15+i*(X1-X0-30)/5 for i in range(6)]
for x,l in zip(X,lab2): T(x,yb+22,l,'mid tm','font-size:13px')
pts=' '.join(f'{x},{Y(v)}' for x,v in zip(X,v2))
o.append(f'<polygon points="{X[0]},{yb} {pts} {X[-1]},{yb}" style="fill:{ORG};opacity:.12"/>')
o.append(f'<polyline points="{pts}" style="fill:none;stroke:{ORG};stroke-width:3;stroke-dasharray:6 4"/>')
for x,v in zip(X,v2): o.append(f'<circle cx="{x}" cy="{Y(v)}" r="5" style="fill:{ORG}"/>')
T(X[-1],Y(11.5)-12,'11.5%','end b',f'fill:{ORG};font-size:15px')
T(X[1]+20,Y(80),'Commercial reading: 11.5% still return','b','font-size:14px')
T(X[1]+20,Y(80)+18,'after 3 months, a base to build on','','font-size:14px')
T(X[1]+20,Y(62),'Public reading: the other 88.5%','b','font-size:14px')
T(X[1]+20,Y(62)+18,'are the people a program must reach','','font-size:14px')
T(24,512,'Study: encouraged parents who downloaded. Wild: everyone outside the study who first opened Bebbo Jan–Sep 2023 (Serbia, Bulgaria).','tm','font-size:11.5px')
T(24,530,'“Used” = logged a learning event. Left: days of use in the first 30 days. Right: any learning event at least N days after first open (one return counts).','tm','font-size:11.5px')
o.append('</svg>')
card=f'''<article class="card wide"><div class="fig">{''.join(o)}</div><h4>B4-A2 · Our users vs Bebbo’s users in the wild (after-the-fact app analytics)</h4><p>Left: in the first 30 days, the parents we encouraged were about twice as likely as ordinary downloaders to use the app at all (54% vs 27%) or on more than one day (23% vs 14%), but by “more than 3 days” both are at 5.2%. Right: the share who logged any learning event at least 1/30/60/90 days after first opening the app (a single return counts, so this is not “active users”).</p><p class="why">External-validity check: the study population engaged <i>more</i> at first, not less, then converged on the same small core. So the null isn’t because our sample was unusually disengaged; if anything, effects in the wild would be smaller (thesis §Take-up: “upward bias on effect sizes”). The two panels use different definitions (activity within 30 days vs still active at 30/60/90 days), so they are kept separate.</p><dl><dt>Source</dt><dd>Bebbo app analytics (BigQuery export, bq-results-retention-funnel-2024-04.csv), via thesis tables App Engagement (30 days), App Retention Funnel (Non Study); body.tex l.290–296</dd><dt>Effort</dt><dd>done</dd></dl></article>'''
open('gen/b4a2.fragment.html','w').write(card)
