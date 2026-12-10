"""M7 v2: timeline views of the feed experiment (A2 swimlanes, A3 one person's six weeks). Re-runnable.
Dates: thesis gives months only (recruit top-up March 2021, ads 2 weeks, follow-up 2 weeks after); day positions are schematic."""
import re
p='index.html'; s=open(p,encoding='utf-8').read()
a=s.find('<div class="need" id="m7">'); b=s.find('<div class="need"',a+10); blk=s[a:b]
blk=re.sub(r'<article class="card wide m7v2[^"]*">.*?</article>\n?','',blk,flags=re.S)

# ---------- A2: swimlanes on a time axis, Jan 1 – May 15 2021 (day index)
W,L,R=980,150,960
def x(d):  # piecewise: Jan–Feb compressed to 22% of width, Mar 1 – May 15 gets the rest
    k=L+(R-L)*.22
    return L+(k-L)*d/59 if d<=59 else k+(R-k)*(d-59)/76
mon=[(0,'Jan'),(31,'Feb'),(59,'Mar'),(90,'Apr'),(120,'May')]
g=[f'<svg viewBox="0 0 {W} 400" width="100%" font-family="inherit" font-size="14">']
g.append(f'<text x="{x(59)-6}" y="52" text-anchor="end" class="tm s12">compressed</text>')
for d,m in mon:
    g.append(f'<line x1="{x(d)}" x2="{x(d)}" y1="40" y2="330" stroke="var(--rule)"/><text x="{x(d)+4}" y="34" class="tm s13">{m} 2021</text>')
lanes=[(70,'Baseline'),(140,'Assign'),(205,'Treatment'),(265,'Control'),(320,'Outcome')]
for y,l in lanes: g.append(f'<text x="{L-12}" y="{y+5}" text-anchor="end" class="b">{l}</text>')
# recruit: cross-section + opt-in, March top-up
g.append(f'<rect x="{x(0)}" y="56" width="{x(78)-x(0)}" height="26" rx="4" fill="var(--ink)" opacity=".18"/><text x="{x(4)}" y="74" class="s13">baseline survey → "OK to contact you again?"</text>')
# assign
ax=x(80)
g.append(f'<path d="M{ax} 128 l12 12 l-12 12 l-12 -12z" fill="var(--ink)"/><text x="{ax+18}" y="137" class="s13 b">randomize each person</text><text x="{ax+18}" y="153" class="s12 tm">balanced on dwelling, caste, education, gender, district T</text>')
g.append(f'<line x1="{ax}" y1="152" x2="{ax}" y2="265" stroke="var(--ink)" stroke-dasharray="3 3"/>')
# treatment flight
t0,t1=x(81),x(95)
g.append(f'<rect x="{t0}" y="190" width="{t1-t0}" height="30" rx="4" fill="var(--chp)"/>')
for k in range(9): g.append(f'<rect x="{t0+6+k*((t1-t0-14)/8)}" y="198" width="4" height="14" fill="var(--card)"/>')
g.append(f'<text x="{t0-8}" y="200" text-anchor="end" class="s13 to b">MNM page ads in real feeds</text><text x="{t0-8}" y="216" text-anchor="end" class="s12 tm">Custom Audience · 2,119 reached (~90%) · 4.9 ads each</text>')
# control
g.append(f'<rect x="{t0}" y="252" width="{t1-t0}" height="26" rx="4" fill="none" stroke="var(--mut)" stroke-dasharray="4 3"/><text x="{t0-8}" y="270" text-anchor="end" class="s13 tm">no ads (national campaign ended Jan 6)</text>')
# gap + follow-up
f0,f1=x(109),x(122)
g.append(f'<line x1="{t1}" x2="{f0}" y1="236" y2="236" stroke="var(--ink)" marker-end="url(#ar7)" marker-start="url(#ar7s)"/><text x="{(t1+f0)/2}" y="250" text-anchor="middle" class="s12">2 weeks</text>')
g.append(f'<rect x="{f0}" y="306" width="{f1-f0}" height="28" rx="4" fill="var(--tgt)"/><text x="{f0-8}" y="318" text-anchor="end" class="s13 tb b">follow-up survey, both arms</text><text x="{f0-8}" y="333" text-anchor="end" class="s12 tm">bednet use · would seek care for fever · N = 1,542</text>')
g.append('<defs><marker id="ar7" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--ink)"/></marker><marker id="ar7s" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M10 0L0 5L10 10z" fill="var(--ink)"/></marker></defs>')
g.append(f'<text x="{L}" y="370" class="tm s12">schematic: months only in the thesis (ads March–April 2021; 2-week flight; follow-up 2 weeks later). Jan–Feb compressed. Incl. a March top-up.</text>')
g.append(f'<text x="{L}" y="388" class="tm s12">Participants knew they were surveyed, not that the ads were linked to the survey. Outcomes asked once, at follow-up.</text></svg>')
A2=''.join(g)

# ---------- A3: one person's six weeks, treated vs control
W3=980; X0,X1=200,940
def u(w): return X0+(X1-X0)*w/6
h=[f'<svg viewBox="0 0 {W3} 330" width="100%" font-family="inherit" font-size="14">']
for w in range(7): h.append(f'<line x1="{u(w)}" x2="{u(w)}" y1="40" y2="270" stroke="var(--rule)"/><text x="{u(w)}" y="34" text-anchor="middle" class="tm s13">week {w}</text>')
def person(y,lab,col,treated):
    o=[f'<text x="{X0-14}" y="{y+5}" text-anchor="end" class="b" fill="{col}">{lab}</text>',f'<line x1="{u(0)}" x2="{u(6)}" y1="{y}" y2="{y}" stroke="var(--ink)" stroke-width="1.5"/>']
    o.append(f'<circle cx="{u(0)}" cy="{y}" r="9" fill="var(--ink)"/><text x="{u(0)+4}" y="{y+28}" text-anchor="end" class="s12">opts in</text>')
    o.append(f'<path d="M{u(.25)} {y-9} l9 9 l-9 9 l-9 -9z" fill="var(--ink)"/><text x="{u(.25)}" y="{y+28}" text-anchor="start" class="s12 tm">· assigned</text>')
    if treated:
        o.append(f'<rect x="{u(.5)}" y="{y-14}" width="{u(2.5)-u(.5)}" height="28" rx="4" fill="var(--chp-s)"/>')
        for d in [0.8,1.1,1.5,1.8,2.2]:
            o.append(f'<rect x="{u(d)-7}" y="{y-11}" width="14" height="22" rx="3" fill="var(--chp)"/>')
        o.append(f'<text x="{u(1.5)}" y="{y-22}" text-anchor="middle" class="s12 to b">~5 MNM ads in their feed, among friends\' posts</text>')
    else:
        o.append(f'<rect x="{u(.5)}" y="{y-14}" width="{u(2.5)-u(.5)}" height="28" rx="4" fill="var(--card)" stroke="var(--mut)" stroke-dasharray="4 3"/><text x="{u(1.5)}" y="{y+5}" text-anchor="middle" class="s12 tm">ordinary feed, no MNM ads</text>')
    o.append(f'<text x="{u(3.5)}" y="{y-12}" text-anchor="middle" class="s12 tm">nothing from us</text>')
    o.append(f'<rect x="{u(4.5)-46}" y="{y-14}" width="92" height="28" rx="14" fill="var(--tgt)"/><text x="{u(4.5)}" y="{y+5}" text-anchor="middle" class="s13 tc b">follow-up</text>')
    return ''.join(o)
h.append(person(110,'Treated person','var(--chp)',True)); h.append(person(220,'Control person','var(--mut)',False))
h.append(f'<text x="{u(4.5)}" y="262" text-anchor="middle" class="s12 tb">"Did you sleep under a net last night?"</text>')
h.append(f'<text x="{X0}" y="300" class="tm s12">schematic: weeks from opt-in; the thesis gives the 2-week flight and 2-week gap, not dates. 4.9 ads per reached person.</text></svg>')
A3=''.join(h)

def card(fig,hh,pp,why,src):
    return f'<article class="card wide m7v2 rec"><div class="fig">{fig}</div><h4>{hh}</h4><p>{pp}</p><p class="why">{why}</p><dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>done (schematic dates)</dd></dl></article>'
c2=card(A2,'A2 · The design on a time axis (after BC) <span class="pill">Liked</span>','Five lanes on one calendar: baseline (survey respondents who agreed to be contacted again), randomize, a treatment lane with the two-week MNM ad flight, a dashed empty control lane, and the follow-up survey two weeks later. Click-build lane by lane.','Same content as A, but the order and the gaps are visible: the ads stop, two quiet weeks pass, then we ask. Also shows the national campaign was already over, so control means no ads at all.','body.tex §Individual-level Feed Experiment (l. 527–536)')
c3=card(A3,'A3 · One person\'s six weeks, treated vs control <span class="pill">New</span>','The same design told as two individual timelines: both opt in and get assigned; one sees about five MNM ads among friends\' posts, the other an ordinary feed; both get the same follow-up. Pairs naturally with C (the phone view) for the treated row.','More human than A2; loses the calendar (recruitment waves, the top-up) and the sample sizes. Could be the click after C.','body.tex §Individual-level Feed Experiment')
def svg_of(key):
    i=blk.find(key); st=blk.rfind('<article',0,i); return re.search(r'<svg.*?</svg>',blk[st:i],re.S).group(0)
SB,SC=svg_of('B · The firewall'),svg_of('C · The phone')
G=f'''<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px;align-items:start;padding:4px">
<div>{SC}</div><div>{SB}</div>
<div style="font-size:15px;line-height:1.35"><p style="font-size:18px;font-weight:700;margin:0 0 10px">Goal: the same ads, the same feeds, but <i>we</i> choose who is treated</p>
<p style="margin:0 0 10px"><b style="color:var(--tgt)">1 · Equal exposure across SES.</b> Randomize individuals (balanced on dwelling, caste, education); retargeting reaches ~90% of the treated.</p>
<p style="margin:0 0 10px"><b style="color:var(--chp)">2 · A real stimulus.</b> Malaria No More's own page and best-performing ads, in the real feed, through the real auction.</p>
<p style="margin:0"><b>3 · Participants unaware.</b> Only an anonymous audience list crosses from us to the NGO; the ad never mentions the survey.</p></div></div>'''
c1=f'<article class="card wide m7v2 rec"><div class="fig">{G}</div><h4>BC · What the design is for: B and C on one slide (comes first) <span class="pill">New</span></h4><p>The phone (what a treated person sees), the firewall (how they got it without knowing why), and the three goals. Then A2 shows when it all happened.</p><p class="why">Order: BC → A2. The goals map onto O3z: goal 1 is "who is treated", goal 2 is the stimulus, goal 3 is awareness.</p><dl><dt>Source</dt><dd>body.tex §Individual-level Feed Experiment</dd><dt>Effort</dt><dd>done</dd></dl></article>'
k=blk.find('</article>',blk.find('card paper'))+len('</article>') if 'card paper' in blk else blk.find('<div class="grid">')+len('<div class="grid">')
blk=blk[:k]+'\n'+c1+'\n'+c2+'\n'+c3+'\n'+blk[k:]
# old A: no longer recommended; B and C liked
blk=blk.replace('A · Four-panel strip <span class=pill>Recommended</span>','A · Four-panel strip (superseded by A2)')
blk=blk.replace('<h4>B · The firewall','<h4><span class="pill">Liked</span> B · The firewall',1).replace('<h4>C · The phone','<h4><span class="pill">Liked</span> C · The phone',1)
s=s[:a]+blk+s[b:]; open(p,'w',encoding='utf-8').write(s)
