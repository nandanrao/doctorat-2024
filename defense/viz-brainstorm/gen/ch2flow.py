"""Ch2: lock M2 (paper map) and M3-A, add the proposed flow card, add new needs M0 (campaign as run) and MR (recruitment),
and reorder the Ch2 needs into talk order. Idempotent."""
import re
p='index.html'; s=open(p,encoding='utf-8').read()
def need(k):
    i=s.find(f'<div class="need" id="{k}">'); assert i>0,k
    j=s.find('<div class="need"',i+10); e=s.find('</section>',i)
    j=e if (j<0 or e<j) else j
    return i,j
# ---- locks
i,j=need('m2'); b=s[i:j]; o=b
b=b.replace('<h4><span class="pill pp">In the paper</span></h4>','<h4><span class="pill pp">In the paper</span> <span class="pill">Locked: the map (Figure B.1)</span></h4>',1)
b=re.sub(r'<figure>(?=(?:(?!</figure>).)*Table B\.3)','<figure style="opacity:.35">',b,flags=re.S)
b=b.replace('<article class="card rec">','<article class="card">').replace(' <span class=pill>Recommended</span>','')
s=s[:i]+b+s[j:]
i,j=need('m3'); b=s[i:j]
b=b.replace('<h4>A · One question, three answers <span class=pill>Recommended</span>','<h4><span class="pill">Locked</span> A · One question, three answers',1)
s=s[:i]+b+s[j:]
# ---- new needs
def img(src,cap,w='100%'):
    return f'<figure><a href="{src}" target="_blank"><img src="{src}" style="width:{w};border:1px solid var(--rule)"></a><figcaption>{cap}</figcaption></figure>'
src_m='<dl><dt>Source</dt><dd>thesis/chapters/02-malaria/figures/ (existing assets, mostly appendix)</dd><dt>Effort</dt><dd>low</dd></dl>'
m0=f'''<div class="need" id="m0"><h3>M0 · The campaign as run <span class="pill">New need</span></h3><p class="purpose">What was actually delivered, before any design: Malaria No More's "Bite Ko Mat Lo Lite", 22 states, six personas, Meta optimizing for engagement. 130M users reached, 3.6 impressions per reached user, $202k of ads.</p><div class="grid">
<article class="card wide rec"><div style="display:grid;grid-template-columns:1fr 2fr;gap:12px;align-items:start">{img('assets/m_mnm-phone-edited.jpg','What a user saw in their feed')}{img('assets/m_TopPerforming.jpg','Top-performing creatives (appendix figure)')}</div><h4>A · Phone + the creatives that won <span class="pill">Recommended</span></h4><p>Real ads, in the feed. Say the two facts that matter later: targeting was broad personas (age × gender × urban/rural), and within them Meta chose who saw what, optimizing for engagement. The top-performing creatives are what the feed experiment reused.</p><p class="why">Sets up the whole chapter: this is the stimulus, and its delivery was not ours.</p>{src_m}</article>
<article class="card"><div class="fig">{img('assets/m_Women.jpg','Persona creatives: women (one of six persona figures)')}</div><h4>B · Persona strip</h4><p>One row of persona creatives, with the six personas listed underneath. More about the content design than the delivery; good if a committee member asks how messages were tailored.</p>{src_m}</article>
</div></div>
'''
mr=f'''<div class="need" id="mr"><h3>MR · Recruitment: an ad, a chatbot, two samples <span class="pill">New need</span></h3><p class="purpose">How respondents were reached: Meta ads in the geofenced circles → Messenger chatbot ("Global Insights" page) → mobile credit. Stratified by district × dwelling type, re-optimized live (the Ch1 method). Longitudinal sample N = 5,201 (baseline + 8 short waves + endline); cross-section N = 3,052; ~$0.85 ad cost per completed survey.</p><div class="grid">
<article class="card wide rec"><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start">{img('assets/m_ad-mobile-credit-screenshot.jpg','The recruitment ad: "300 INR mobile credit for your opinion"')}{img('assets/m_payment.gif','The survey runs inside Messenger; credit is paid at the end')}</div><h4>A · The ad and the chatbot <span class="pill">Recommended</span></h4><p>Two screenshots, then one line of numbers: 8,253 respondents, 79 districts, two samples. The ad is a different page from the campaign (no Malaria No More branding), which is why survey answers aren't primed by the campaign.</p><p class="why">The committee has never seen a Messenger survey; ten seconds of this removes a lot of doubt.</p>{src_m}</article>
<article class="card"><div class="fig">{img('assets/m_Optimization.jpg','Share of respondents in non-solid dwellings, per district: naive vs optimized recruitment')}</div><h4>B · Ch1's method, in use here (not in the thesis)</h4><p>Per-district share of non-solid-dwelling respondents under naive vs optimized recruitment: the optimizer pulls every district toward its target. A direct bridge from Ch1. <b>Caution:</b> this figure is commented out of the malaria chapter (body.tex ~line 783), so it's not in the thesis; confirm what "naive" was (the scoping survey?) before using it.</p>{src_m}</article>
</div></div>
'''
for k,blk in (('m0',m0),('mr',mr)):
    if f'id="{k}"' in s:
        i,j=need(k); s=s[:i]+s[j:]
# insert, then reorder Ch2 needs into talk order
i=s.find('<div class="need" id="m1">'); s=s[:i]+m0+mr+s[i:]
order=['m0','m2','mr','m3','m1','m4','m5','m6','m7','m8','m9','m10']
blocks={}
for k in order:
    i,j=need(k); blocks[k]=s[i:j]; s=s[:i]+'\x00'+k+'\x00'+s[j:]
first=min(s.find('\x00'+k+'\x00') for k in order)
for k in order: s=s.replace('\x00'+k+'\x00','',1)
s=s[:first]+''.join(blocks[k] for k in order)+s[first:]
# ---- flow card
rows=[('Setup','6 min',[('The question','0.5','text','Platforms judge campaigns by clicks; does a real one change offline health, and for whom?'),
 ('The campaign as run','1.5','M0','MNM, 22 states, six personas, Meta optimizes engagement; 130M users, 3.6 impressions each'),
 ('Design: campaign evaluation','1.5','M2 (map)','3 states held back; 79 districts, 39 ads / 40 none, geofenced circles. One line: districts were screened on ad cost, so they skew advantaged'),
 ('Recruitment & samples','1.5','MR → M3-A','ad → Messenger chatbot → credit; stratified district × dwelling (Ch1 method); panel 5,201 + cross-section 3,052 + HMIS'),
 ('What we measured when','1','M1','timeline: during / after / mechanisms')]),
 ('Results','4 min',[('Surveys: null on average, split by SES','1.5','M4','bednets +6.7pp high-SES, malaria −56% high-SES; low-SES ≈ 0 (post hoc)'),
 ('Clinics: urban −6.2 cases/M, rural none','1.5','M5','HMIS DiD, population level'),
 ('The puzzle: content or delivery?','1','M6','recall +4.7pp high-SES vs +1pp low-SES')]),
 ('Mechanism','4 min',[('Feed experiment design','1.5','M7 (+ O3z callback)','we choose who is treated; ~90% reached, 4.9 ads each'),
 ('Feed results: content works for both','1.5','M8-C','+6.9pp bednets; low-SES 7.7 vs high-SES 7.4'),
 ('Why delivery skews','1','M9','cheaper impressions in richer, denser districts; we saw it ourselves when recruiting')]),
 ('Close','1 min',[('Cost-effectiveness + what to do','1','M10 + text','$3.40–6.50 per recorded case averted; target deliberately, accept higher cost')])]
tr=''
for act,t,items in rows:
    tr+=f'<tr><th colspan="4" style="text-align:left;padding-top:10px">{act} · {t}</th></tr>'
    for a,m,v,d in items: tr+=f'<tr><td>{a}</td><td style="text-align:right">{m}</td><td><b>{v}</b></td><td class="tm">{d}</td></tr>'
flow=f'''<article class="card wide rec" id="ch2flow"><h4>Proposed flow · 13 slides, 15 min <span class="pill">New</span></h4><table style="width:100%;border-collapse:collapse;font-size:14px"><tr class="tm"><td>Slide</td><td style="text-align:right">min</td><td>Visual</td><td>Says</td></tr>{tr}</table><p class="why">The needs below are now in this order. New: M0 (the campaign as run) and MR (recruitment). The old jump from design straight to results is filled by those two plus the timeline.</p></article>
'''
s=re.sub(r'<article class="card wide rec" id="ch2flow">.*?</article>\n?','',s,flags=re.S)
i=s.find('<div class="need" id="m0">'); s=s[:i]+flow+s[i:]
open(p,'w',encoding='utf-8').write(s)
print([k for k in re.findall(r'<div class="need" id="(m\w+)">',s)])
