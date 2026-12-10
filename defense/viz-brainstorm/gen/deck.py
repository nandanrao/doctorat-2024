"""Add a 'Current deck' tab: only decided visuals, in slide order. Re-runnable; edit DECK to reorder.
Each entry: (slide title, need id, heading substring | ('fig', caption substring) | ('text', html))."""
import re, html
p='index.html'; s=open(p,encoding='utf-8').read()
s=re.sub(r'<div id="deckview".*?<!--/deckview-->','',s,flags=re.S)
s=re.sub(r'<span class="tabs">.*?</span>','',s,flags=re.S)
s=re.sub(r'<script id="decktab">.*?</script>','',s,flags=re.S)
s=s.replace('<label><input type="checkbox" id="frames"> 16:9 frames</label>','')
def need(k):
    a=s.find(f'<div class="need" id="{k}">'); assert a>0,k
    b=s.find('<div class="need"',a+10); e=s.find('</section>',a); b=e if b<0 or b>e else b
    return s[a:b]
def card(k,h):
    blk=need(k)
    hs=[m for m in re.finditer(r'<h4>.*?</h4>',blk,re.S) if h.replace('<h4>','') in re.sub(r'<[^>]+>','',m.group(0)) or h in m.group(0)]
    assert hs,(k,h); i=hs[0].start()
    st=blk.rfind('<article',0,i); en=blk.find('</article>',i)+len('</article>')
    art=blk[st:en]
    art=re.sub(r'<article([^>]*?) style="opacity:[^"]*"',r'<article\1',art)
    art=re.sub(r'<article([^>]*?) id="[^"]*"',r'<article\1',art)
    art=re.sub(r'\s*<span class="?pill"?>(Recommended|New|Liked|Updated)</span>','',art)
    art=art.replace('<span class="pill">Locked</span> ','').replace('<span class="pill">Locked</span>','')
    return art
def visual(art):
    inner=re.sub(r'^<article[^>]*>','',art); inner=inner[:inner.find('<h4>')] if '<h4>' in inner else inner
    notes=art[art.find('<h4>'):art.rfind('</article>')] if '<h4>' in art else ''
    return inner,notes
def fig(k,cap):
    blk=need(k)
    for f in re.findall(r'<figure.*?</figure>',blk,re.S):
        if cap in f:
            img=re.search(r'<img[^>]*>',f).group(0); c=re.search(r'<figcaption>(.*?)</figcaption>',f,re.S)
            return f'<article class="card wide"><div class="fig">{img}</div><h4>From the paper</h4><p>{c.group(1) if c else ""}</p></article>'
    raise SystemExit(('fig',k,cap))
DECK=[
 ('Opening',None,None),
 ('What external validity means here','o2','A · Decomposition tree'),
 ('The Harrison–List ladder','o3','A · The ladder as cumulative dimensions'),
 ('Zoom into "natural"','o3z','A · Ladder, then zoom'),
 ('Ch1 · Survey sampling with ads',None,None),
 ('Two textbook problems','f1','Slide 1 · Two textbook problems'),
 ('Toy example','f1','Slide 2 · Toy example'),
 ('Price as a posterior','f2','Slide 3 · Price as a posterior'),
 ('The loop, every 2 hours','f3','Slide 4 · The loop'),
 ('US design: 72 cells, real prices','f4','A2 · The same grid, filled with real prices'),
 ('How close did we get?','f4','E · How close did we get?'),
 ('MAD falls as we recruit','f5','E · One chart: MAD falls'),
 ('Meta vs Prolific vs LLM twins','f6','A · Price–accuracy plane'),
 ('By domain','f7',('fig','Figure 2.7')),
 ('What a respondent costs, 44 studies','f8','D · What a respondent costs'),
 ('Future work','f9',('text','<b>Bullet slide, no visual:</b> learn the stratification variables live.')),
 ('Ch2 · Malaria',None,None),
 ('Two designs, back to the ladder','m00','A · The opening zoom, again'),
 ('Campaign evaluation: three clicks','m01','B · Three-frame build'),
 ('Feed experiment: same circles, 1,542 people','m01','A · Dot map: 1,542 people'),
 ('(optional) Both side by side','m01','A · Two maps side by side'),
 ('The survey and where we ran it','mr1','A · Ad, chatbot, circles'),
 ('Dwelling type as a risk proxy','m3','A · One question, three answers'),
 ('How we stratified','mr3','A · Two ad sets, one question, one loop'),
 ('Price and dwelling mix per district','m9','D1 · Price ladder'),
 ('Did the boost work?','mr4','A · Naive vs optimized'),
 ('The waves, against the ads','mr5','A · Waves and ad flights'),
 ('The model','m4','D · The model, spelled out'),
 ('Survey outcomes','m4','A2 · A, extended'),
 ('Survey outcomes: the table','m4','B · The regression table'),
 ('Clinic records: event study','m5',('fig','Figure B.5')),
 ('Clinic records: the DiD table','m5','T · The DiD table'),
 ('Ad recall','m6','A · Recall coefficient rows'),
 ('Ad recall: the table','m6','T · The recall table'),
 ('Feed experiment: what it is for','m7','BC · What the design is for'),
 ('Feed experiment: timeline','m7','A2 · The design on a time axis'),
 ('Feed experiment: results','m8','A2 · Feed results in the house style'),
 ('Feed experiment: the table','m8','B · The matching table'),
 ('Cost-effectiveness vs malaria interventions','m10','D3 · Against standard malaria'),
 ('Cost-effectiveness vs other campaigns','m10','G3 · Against other health-behaviour'),
 ('Ch3 · Bebbo',None,None),
 ('The encouragement design','b1','<h4>B1-G'),
 ('Who used the app','b2','A · Funnel bars'),
 ('The model','b5','<h4>B5-D'),
 ('Results: no detectable effect','b5','<h4>B5-A'),
 ('Sanity check: the raw data','b3','<h4>B3-A4'),
 ('The ceiling problem','b3','<h4>B3-D'),
 ('Retention: our users vs the wild','b4','<h4>B4-A2'),
 ('Synthesis',None,None),
 ('What the three studies add','s1','D · The tree, filled in'),
 ('Future: the feed experiment, replicated','s2','B · The feed experiment, replicated'),
]
out=['<div id="deckview" hidden><main><section class="sec"><h2>Current deck</h2><p class="intro">Only the decided visuals, in slide order. Everything else, including discarded options, stays in the "All options" tab.</p>']
n=0
for t,k,h in DECK:
    if k is None:
        out.append(f'<h2 style="margin-top:40px">{t}</h2>'+(f'<p class="intro">{h}</p>' if h else '')); continue
    n+=1
    body=f'<article class="card wide"><p>{h[1]}</p></article>' if isinstance(h,tuple) and h[0]=='text' else (fig(k,h[1]) if isinstance(h,tuple) else card(k,h))
    vis,notes=visual(body)
    out.append(f'<div class="slideblock"><div class="slidewrap"><div class="slide"><div class="stitle">{html.escape(t)}</div><div class="stage"><div class="fitbox">{vis}</div></div><div class="snum">{n}</div></div></div><details class="snotes"><summary>Slide {n} · notes</summary>{notes}</details></div>')
out.append('</section></main></div><!--/deckview-->')
s=s.replace('<main>','<span class="tabs"></span>'+''.join(out)+'<main id="allview">',1) if '<main id="allview">' not in s else s.replace('<main id="allview">',''.join(out)+'<main id="allview">',1)
s=s.replace('<span class="tabs"></span>','',1)
s=s.replace('<span class="tools">','<span class="tabs"><button type="button" id="tab-all" class="on">All options</button><button type="button" id="tab-deck">Current deck</button></span><span class="tools"><label><input type="checkbox" id="frames"> 16:9 frames</label>',1)
js='''<script id="decktab">{const A=document.getElementById('allview'),D=document.getElementById('deckview'),ta=document.getElementById('tab-all'),td=document.getElementById('tab-deck');
function show(d){D.hidden=!d;A.hidden=d;ta.classList.toggle('on',!d);td.classList.toggle('on',d);document.querySelectorAll('nav a').forEach(a=>a.style.display=d?'none':'');window.scrollTo(0,0);if(d){history.replaceState(null,'','#deck');requestAnimationFrame(fit);}else if(location.hash==='#deck')history.replaceState(null,'',' ');}
function fit(){document.querySelectorAll('.slidewrap').forEach(w=>{const k=w.clientWidth/960;const sl=w.firstElementChild;sl.style.transform='scale('+k+')';const st=sl.querySelector('.stage'),fb=sl.querySelector('.fitbox');fb.style.transform='none';const sc=Math.min(st.clientWidth/fb.offsetWidth,st.clientHeight/fb.offsetHeight,1.25);fb.style.transform='scale('+sc+')';});}
window.addEventListener('resize',fit);window.addEventListener('load',fit);
const fr=document.getElementById('frames');if(fr)fr.addEventListener('change',()=>document.body.classList.toggle('frames',fr.checked));
ta.addEventListener('click',()=>show(false));td.addEventListener('click',()=>show(true));if(location.hash==='#deck')show(true);}</script>'''
s=s.replace('</body>',js+'</body>',1)
CSS='.slideblock{max-width:1000px;margin:0 auto 28px}.slidewrap{width:100%;aspect-ratio:16/9;position:relative;overflow:hidden;border:1px solid var(--rule);background:var(--card);border-radius:6px;box-shadow:0 1px 3px rgba(0,0,0,.08)}.slide{position:absolute;top:0;left:0;width:960px;height:540px;transform-origin:0 0}.stitle{position:absolute;left:36px;top:22px;right:36px;font-family:var(--serif,inherit);font-size:30px;font-weight:600;line-height:1.15}.stage{position:absolute;left:30px;right:30px;top:78px;bottom:26px;display:flex;align-items:center;justify-content:center;overflow:hidden}.fitbox{width:900px;transform-origin:center center;flex:none}.fitbox img{width:900px;height:auto;display:block}.fitbox figure{margin:0}.snum{position:absolute;right:18px;bottom:8px;font-size:12px;color:var(--mut)}.snotes{font-size:13px;color:var(--mut);margin:6px 2px}.snotes h4{font-size:14px}.frames .card .fig{aspect-ratio:16/9;overflow:hidden;display:flex;align-items:center;justify-content:center;outline:1px dashed var(--rule)}.frames .card .fig>svg,.frames .card .fig>img{max-height:100%;width:auto;max-width:100%}'
s=re.sub(r'<style id="deckcss">.*?</style>','',s,flags=re.S)
s=s.replace('</head>',f'<style id="deckcss">{CSS}</style></head>',1)
if '.tabs button' not in s:
    s=s.replace('</style>','.tabs{display:flex;gap:4px;margin-left:16px}.tabs button{font:inherit;font-size:14px;padding:3px 10px;border:1px solid var(--rule);background:var(--card);color:var(--ink);border-radius:6px;cursor:pointer}.tabs button.on{background:var(--ink);color:var(--card);border-color:var(--ink)}</style>',1)
open(p,'w',encoding='utf-8').write(s); print('slides',n)
