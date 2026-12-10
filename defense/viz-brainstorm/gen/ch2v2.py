"""Ch2 v2: open with the two designs (external-validity callback), and replace MR with the recruitment
sequence R1 survey+regions, (M3 dwelling), R3 how we stratified, R4 did it work, R5 waves timeline.
Safe to re-run: removes its own needs first; never moves content outside <section id="ch2">."""
import re, datetime as dt
p='index.html'; s=open(p,encoding='utf-8').read()

def sec_bounds(s):
    i=s.find('<section class="sec" id="ch2">'); j=s.find('</section>',i); assert i>0 and j>i; return i,j
def need_bounds(s,k):
    a,b=sec_bounds(s); i=s.find(f'<div class="need" id="{k}">',a)
    if i<0 or i>b: return None
    j=s.find('<div class="need"',i+10); j=b if (j<0 or j>b) else j
    return i,j
def drop(s,k):
    r=need_bounds(s,k); return s if r is None else s[:r[0]]+s[r[1]:]
for k in ['m00','mr','mr1','mr3','mr4','mr5']: s=drop(s,k)

def img(src,cap,style=''):
    return f'<figure><a href="{src}" target="_blank"><img src="{src}" style="width:100%;border:1px solid var(--rule);{style}"></a><figcaption>{cap}</figcaption></figure>'
def card(cls,fig,h,p,why='',src='new',eff='low',idx=''):
    w=f'<p class="why">{why}</p>' if why else ''
    return f'<article class="card {cls}"{idx}>{fig}<h4>{h}</h4><p>{p}</p>{w}<dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>{eff}</dd></dl></article>'

# ---------- M00: two designs, back to the ladder
o=s.find('<div class="need" id="o3z">'); ob=s[o:s.find('<div class="need"',o+10)]
o3zfig=re.search(r'<article class="card[^"]*">\s*(<div class="fig">.*?</div>)\s*<h4>',ob,re.S).group(1)
rows=[('Who is treated','the people <i>we</i> chose, randomized one by one','whoever Meta serves in the 39 treated districts'),
      ('Stimulus','best-performing ads, 2 weeks, ~90% reached, 4.9 ads each','the campaign as run: 5 months, 3.6 impressions per reached user'),
      ('What we change','everything about delivery: our own copy of the campaign','almost nothing: we cut holes (control circles) in a live campaign'),
      ('Answers','does the content work when it is delivered?','does the campaign, as implemented, change health?')]
tr=''.join(f'<tr><td class="tm" style="padding:6px 8px 6px 0;vertical-align:top">{a}</td><td style="padding:6px 8px;vertical-align:top;border-left:3px solid var(--tgt)">{b}</td><td style="padding:6px 8px;vertical-align:top;border-left:3px solid var(--chp)">{c}</td></tr>' for a,b,c in rows)
tbl=f'''<div style="display:grid;grid-template-columns:1fr 2fr;gap:14px;align-items:start">{img('assets/m_india-targeting-ad-campaign-with-holes.jpg','The national campaign (blue) with our control circles cut out')}
<table style="border-collapse:collapse;font-size:15px;width:100%"><tr><td></td><th style="text-align:left;padding:0 8px;color:var(--tgt)">Feed experiment</th><th style="text-align:left;padding:0 8px;color:var(--chp)">Campaign evaluation</th></tr>{tr}</table></div>'''
m00=f'''<div class="need" id="m00"><h3>M00 · Two designs, back to the ladder <span class="pill">New need · opens Ch2</span></h3><p class="purpose">Before anything about malaria: this chapter runs two experiments on the same campaign. Both are natural field experiments on Harrison–List's ladder; they differ in who is treated and in the stimulus. The campaign evaluation barely touches a campaign running at scale (it only carves out holdout areas); the feed experiment rebuilds the campaign on people we chose. Neither alone is enough.</p><div class="grid">
{card('wide rec','<div class="fig">'+o3zfig+'</div>','A · The opening zoom, again <span class="pill">Recommended</span>','Reuse O3z from the introduction exactly as the committee saw it, now as the map of this chapter. Say: "Two natural field experiments. In one the platform decides who is treated; in the other we do."','Coming straight from Ch1, the committee is primed for "who is in the sample"; this slide turns that into "who is treated".','O3z (opening)')}
{card('wide',tbl,'B · Two ways to experiment on a live campaign','The holes map makes "manipulate a campaign at scale as little as possible" literal: the campaign ran everywhere except our control circles. The table states the two contrasts (who is treated, the stimulus) and what each design can answer. Orange = the platform decides; blue = we decide.','Could follow A as the second click, or replace it if the ladder feels repetitive.','02-malaria/figures/india-targeting-ad-campaign-with-holes.png; body.tex §Campaign Delivery, §Feed Experiment')}
</div></div>
'''

# ---------- R1: the survey and where
mr1=f'''<div class="need" id="mr1"><h3>R1 · The survey and where we ran it</h3><p class="purpose">Same machinery as Ch1: Meta ads → Messenger chatbot → mobile credit. Ads were shown only inside geofenced circles around each district's towns (Meta could not target districts), the same circles later used to deliver or withhold the campaign.</p><div class="grid">
{card('wide rec','<div style="display:grid;grid-template-columns:1fr 1fr 1.1fr;gap:12px;align-items:start">'+img('assets/m_ad-mobile-credit-screenshot.jpg','The recruitment ad: mobile credit for your opinion')+img('assets/m_payment.gif','The survey runs inside Messenger')+img('assets/m_india-targeting-surveys-only.jpg','Survey circles in 79 districts, three states')+'</div>','A · Ad, chatbot, circles <span class="pill">Recommended</span>','Three images left to right: what people saw, where they answered, where we looked. One line of numbers: 79 districts, 8,253 respondents, about $0.85 of ads per completed survey.','The recruitment ad comes from a neutral survey page, not from Malaria No More (the screenshot shows "Virtual Lab"; the thesis says "Global Insights": check which).','02-malaria/figures/ (ad-mobile-credit-screenshot, payment-trimmed.gif, india-targeting-surveys-only)')}
</div></div>
'''

# ---------- R3: how we stratified (schematic)
W,H=900,360
g=[]
g.append('<text x="20" y="26" class="b">In each of 79 districts: two ad sets on the same circles</text>')
# district box
g.append('<rect x="20" y="50" width="250" height="200" rx="8" fill="none" class="sm w1"/>')
g.append('<text x="145" y="74" class="mid b">one district</text>')
g.append('<rect x="40" y="92" width="210" height="58" rx="6" fill="none" class="sk w2"/><text x="145" y="116" class="mid b">Broad ad set</text><text x="145" y="136" class="mid tm s13">everyone 20+ in the circles</text>')
g.append('<rect x="40" y="164" width="210" height="72" rx="6" fill="none" class="sb w2"/><text x="145" y="186" class="mid b tb">Lookalike ad set</text><text x="145" y="206" class="mid tm s13">people like our non-solid</text><text x="145" y="224" class="mid tm s13">(kutcha) respondents</text>')
# arrow to chatbot question
g.append('<line x1="270" y1="150" x2="350" y2="150" class="sk w2"/><polygon points="350,144 362,150 350,156" class="fk"/>')
g.append('<rect x="366" y="100" width="220" height="90" rx="8" fill="none" class="sk w1"/><text x="476" y="126" class="mid b">Chatbot asks:</text><text x="476" y="150" class="mid">"What is your house</text><text x="476" y="170" class="mid">made of?"</text><text x="476" y="212" class="mid tm s12">the answer, not the ad set,</text><text x="476" y="227" class="mid tm s12">sets the stratum</text>')
g.append('<line x1="586" y1="150" x2="650" y2="150" class="sk w2"/><polygon points="650,144 662,150 650,156" class="fk"/>')
g.append('<rect x="666" y="70" width="214" height="70" rx="6" fill="none" class="sk w1"/><text x="773" y="98" class="mid b">solid / semi-solid</text><text x="773" y="120" class="mid tm s13">quota 70%</text>')
g.append('<rect x="666" y="160" width="214" height="70" rx="6" fill="none" class="sb w2"/><text x="773" y="188" class="mid b tb">non-solid</text><text x="773" y="210" class="mid tm s13">quota 30%</text>')
# loop back
g.append('<path d="M773,232 C773,290 145,290 145,252" fill="none" class="so w2" stroke-dasharray="6 4"/><polygon points="139,256 145,244 151,256" class="fo"/>')
g.append('<text x="460" y="318" class="mid to b">the Ch1 loop: price per respondent in each stratum → move budget between ad sets and districts</text>')
g.append('<text x="20" y="348" class="tm s12">schematic · from the recruitment configs for the cross-section and feed experiment (confirm the panel used the same) · quotas 70/30 per district</text>')
svg=f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="stratified recruitment by dwelling type">{"".join(g)}</svg>'
mr3=f'''<div class="need" id="mr3"><h3>R3 · How we stratified on something Meta can't target</h3><p class="purpose">Meta has no "house material" targeting. So each district got two ad sets: a broad one, and a lookalike audience seeded with respondents who had already said "non-solid". The chatbot's dwelling question decides which stratum a respondent counts toward, and the cost-aware loop from Ch1 moves budget between them.</p><div class="grid">
{card('wide rec','<div class="fig">'+svg+'</div>','A · Two ad sets, one question, one loop <span class="pill">Recommended</span>','The ad set only shifts the odds; the respondent\'s own answer sets the stratum. That is exactly the Ch1 setup: strata defined by survey answers, prices learned per stratum, budget re-allocated. New here: a lookalike audience as a lever to make the expensive stratum cheaper.','The committee has just seen the Ch1 loop; this shows it doing real work on a variable the platform can\'t see.','vlab-research/campaigns/mnm-one-shot-make-strata.ipynb, mnm-ind-effect-make-strata.ipynb (stratum + audience configs)','med')}
</div></div>
'''

# ---------- R4: did it work
mr4=f'''<div class="need" id="mr4"><h3>R4 · Did the stratification work?</h3><p class="purpose">Per-district share of respondents living in non-solid (kutcha) homes, before and after the dwelling quotas were switched on. Outcome in both final samples: about 55% in non- or semi-solid homes.</p><div class="grid">
{card('wide rec','<div class="fig">'+img('assets/m_Optimization.jpg','Share of respondents in non-solid dwellings, per district: naive (July 2020) vs optimized (through August 2020)')+'</div>','A · Naive vs optimized, per district <span class="pill">Recommended</span>','Before (July, no dwelling quotas) districts spread widely around ~15% non-solid; after the quotas the distribution moves to ~22% and tightens. One picture that says "the Ch1 method moved the sample where we wanted it".','Not in the thesis (commented out of the malaria chapter). How it was made: descriptives.ipynb, cell 185. "Naive" = respondents from July 2020; the "optimized" curve is <b>cumulative July–August</b>, so it still contains the naive respondents and understates the shift. Worth redrawing as July vs August only, from the response data.','vlab-research/campaigns/descriptives.ipynb (cell 185); 02-malaria/figures/Optimization.png')}
</div></div>
'''

# ---------- R5: waves + ads timeline
d0=dt.date(2020,7,1); d1=dt.date(2021,5,1)
L,R=150,860
X=lambda d:L+(R-L)*((d-d0).days)/((d1-d0).days)
g=[]
mon=dt.date(2020,7,1)
while mon<=d1:
    x=X(mon); g.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="40" y2="300" class="sm grid w1"/>')
    if mon<d1:
        nx=dt.date(mon.year+(mon.month==12),mon.month%12+1,1)
        g.append(f'<text x="{(X(mon)+X(nx))/2:.1f}" y="320" class="mid tm s13">{mon.strftime("%b")}</text>')
    mon=dt.date(mon.year+(mon.month==12),mon.month%12+1,1)
g.append(f'<text x="{X(dt.date(2020,7,1)):.1f}" y="340" class="tm s12">2020</text><text x="{X(dt.date(2021,1,1)):.1f}" y="340" class="tm s12">2021</text>')
def bar(y,a,b,cls,txt='',tcls='',h=24):
    g.append(f'<rect x="{X(a):.1f}" y="{y}" width="{X(b)-X(a):.1f}" height="{h}" rx="3" class="{cls}"/>')
    if txt: g.append(f'<text x="{(X(a)+X(b))/2:.1f}" y="{y+h/2+5}" class="mid b s13" style="fill:#fff">{txt}</text>')
def lab(y,t,sub=''):
    g.append(f'<text x="{L-10}" y="{y+12}" class="end b">{t}</text>')
    if sub: g.append(f'<text x="{L-10}" y="{y+28}" class="end tm s12">{sub}</text>')
# ads
lab(52,'Campaign ads','39 districts'); bar(50,dt.date(2020,8,19),dt.date(2021,1,6),'fo','live Aug 19 – Jan 6')
# panel
lab(112,'Panel','N = 5,201')
g.append(f'<rect x="{X(dt.date(2020,8,1)):.1f}" y="110" width="{X(dt.date(2020,9,1))-X(dt.date(2020,8,1)):.1f}" height="24" rx="3" class="fk"/><text x="{X(dt.date(2020,8,15)):.1f}" y="104" class="mid s12 tm">baseline</text>')
a=dt.date(2020,9,6); b=dt.date(2020,12,10)
for k in range(8):
    d=a+(b-a)*k/7; g.append(f'<circle cx="{X(d):.1f}" cy="122" r="7" class="fk"/>')
g.append(f'<text x="{(X(a)+X(b))/2:.1f}" y="104" class="mid s12 tm">8 short waves, ~every 17 days</text>')
bar(110,dt.date(2020,12,15),dt.date(2021,1,31),'fk'); g.append(f'<text x="{X(dt.date(2021,1,7)):.1f}" y="104" class="mid s12 tm">endline</text>')
# cross-section
lab(172,'Cross-section','N = 3,052'); bar(170,dt.date(2021,1,1),dt.date(2021,3,28),'fk','one survey')
# feed
lab(232,'Feed experiment','N = 1,542')
bar(230,dt.date(2021,3,1),dt.date(2021,3,12),'fk'); g.append(f'<text x="{X(dt.date(2021,3,6)):.1f}" y="224" class="mid s12 tm">recruit</text>')
bar(230,dt.date(2021,3,14),dt.date(2021,3,28),'fo'); g.append(f'<text x="{X(dt.date(2021,3,21)):.1f}" y="270" class="mid s12 to">2 wks of ads</text>')
bar(230,dt.date(2021,4,11),dt.date(2021,4,30),'fk'); g.append(f'<text x="{X(dt.date(2021,4,20)):.1f}" y="224" class="mid s12 tm">follow-up</text>')
g.append(f'<text x="{L}" y="24" class="b">Survey waves and ads, Jul 2020 – Apr 2021</text>')
g.append(f'<text x="{L}" y="362" class="tm s12">schematic: wave dots evenly spaced; feed-experiment dates approximate (months only in the thesis).</text><text x="{L}" y="378" class="tm s12">Exact: ads Aug 19 – Jan 6; endline Dec 15 – Jan 31.</text>')
svg5=f'<svg viewBox="0 0 900 388" role="img" aria-label="survey waves and ad timing">{"".join(g)}</svg>'
mr5=f'''<div class="need" id="mr5"><h3>R5 · The waves, against the ads</h3><p class="purpose">Only survey waves and ad flights, nothing else (no HMIS, no question bands): when each sample was in the field relative to when ads were on. Shows the panel measuring <i>during</i>, the cross-section <i>after</i>, and the feed experiment's own short ad flight.</p><div class="grid">
{card('wide rec','<div class="fig">'+svg5+'</div>','A · Waves and ad flights on one axis <span class="pill">Recommended</span>','Orange = ads on (the campaign, then the feed experiment\'s own flight). Black = a survey in the field. Can replace the big M1 timeline, or follow it.','Exact wave dates are in the response data; I can pull them (read-only) to replace the schematic dots.','body.tex §Study Timeline, §Survey Samples, §Post-Campaign Recall (endline Dec 15 – Jan 31), §Feed Experiment','low')}
</div></div>
'''

# ---------- insert in order: m00 first; mr1 before m3; mr3, mr4, mr5 after m3
a,b=sec_bounds(s); i=s.find('<article class="card wide rec" id="ch2flow">',a)
k=s.find('</article>',i)+len('</article>')
s=s[:k]+'\n'+m00+s[k:]
r=need_bounds(s,'m3'); s=s[:r[0]]+mr1+s[r[0]:]
r=need_bounds(s,'m3'); s=s[:r[1]]+mr3+mr4+mr5+s[r[1]:]
# M3 heading tweak: R2
s=s.replace('<h3>M3 · Dwelling type as a one-question risk proxy','<h3>R2 (M3) · Dwelling type as a one-question risk proxy',1)

# ---------- flow card
rows=[('Frame','2 min',[('Two designs, back to the ladder','1','M00-A (O3z)','both natural field experiments; differ in who is treated and the stimulus'),
 ('The campaign as run','1','M0-A','MNM, 22 states, personas; Meta optimizes engagement; 130M users')]),
 ('Campaign evaluation & recruitment','6 min',[('Design: holes in a live campaign','1','M2 (map)','79 districts, 39 ads / 40 none, geofenced circles; districts screened on ad cost → skew advantaged'),
 ('The survey and where','0.75','R1','ad → chatbot → credit; same circles'),
 ('What to stratify on','1','R2 (M3-A)','dwelling type: one question, tracks malaria risk'),
 ('How we stratified','1.25','R3','broad + lookalike ad set per district; answer sets the stratum; Ch1 loop'),
 ('Did it work','1','R4','naive vs optimized per district → ~55% non/semi-solid'),
 ('Waves against ads','1','R5','panel during, cross-section after, feed flight')]),
 ('Results','4 min',[('Surveys: null on average, split by SES','1.5','M4',''),('Clinics: urban yes, rural no','1.5','M5',''),('Content or delivery? recall','1','M6','')]),
 ('Mechanism','2.5 min',[('Feed experiment: design → results','1.5','M7 → M8-C','content works for low- and high-SES alike'),('Why delivery skews','1','M9','')]),
 ('Close','0.5 min',[('Cost-effectiveness, what to do','0.5','M10','')])]
tr=''
for act,t,items in rows:
    tr+=f'<tr><th colspan="4" style="text-align:left;padding-top:10px">{act} · {t}</th></tr>'
    for a_,m,v,d in items: tr+=f'<tr><td>{a_}</td><td style="text-align:right">{m}</td><td><b>{v}</b></td><td class="tm">{d}</td></tr>'
flow=f'''<article class="card wide rec" id="ch2flow"><h4>Proposed flow v2 · 16 slides, 15 min <span class="pill">Updated</span></h4><table style="width:100%;border-collapse:collapse;font-size:14px"><tr class="tm"><td>Slide</td><td style="text-align:right">min</td><td>Visual</td><td>Says</td></tr>{tr}</table><p class="why">Opens on the two designs (callback to the introduction). Recruitment is now the Ch1 story told on a real study: where → what to stratify on → how → did it work → when. The big M1 timeline becomes optional; R5 covers waves and ads. 16 slides is tight for 15 min: M0 and M6 are the first to merge or cut.</p></article>'''
s=re.sub(r'<article class="card wide rec" id="ch2flow">.*?</article>',flow,s,count=1,flags=re.S)
open(p,'w',encoding='utf-8').write(s)
a,b=sec_bounds(s)
print(re.findall(r'<div class="need" id="(\w+)">',s[a:b]), s.rstrip()[-10:])
