"""Opening hook (new need o0, before o2) and synthesis options (S1-D/E/F, S2-B). Re-runnable.
Numbers: Ch1 per-cell price extremes $0.90 / $19.42 (US study, production data); 70 of 72 cells within ±25% of optimum.
Ch2 bednets: campaign High +6.7 / Low -1.6 (Table B.10), feed High +7.4 / Low +7.7 (Table B.13).
Ch3: 2.8% used the app on >3 days; wild 5.2% in first 30 days (B4-A2). Replications: thesis conclusion, Future Research."""
import re
p='index.html'; s=open(p,encoding='utf-8').read()
W,H=900,430
def svg(g,lab,h=H): return f'<svg viewBox="0 0 {W} {h}" role="img" aria-label="{lab}">{"".join(g)}</svg>'
def card(mk,cls,fig,h,pp,why,src):
    return (f'<article class="card wide {mk} {cls}"><div class="fig">{fig}</div><h4>{h}</h4><p>{pp}</p>'
            f'<p class="why">{why}</p><dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>done</dd></dl></article>')
def T(x,y,t,c='',st=''): return f'<text x="{x}" y="{y}" class="{c}" style="{st}">{t}</text>'

# ---------- shared: Ch2 hook numbers
CAMP=(('High SES',6.7,2.4,'o'),('Low SES',-1.6,1.9,'b'))
FEED=(('High SES',7.4,4.3,'o'),('Low SES',7.7,3.8,'b'))

# ---------- O0-A · One ad, two answers
def hook(compact=False):
    g=[]; X0,X1=340,820; R=18; X=lambda v:X0+(X1-X0)*(v+R)/(2*R)
    g.append(T(0,26,'Same malaria ads. Did they change bednet use in poorer households?','b',"font-size:20px"))
    rows=(('When we chose who saw them','feed experiment',FEED),('When the platform chose','the campaign as run',CAMP))
    y=86
    for nm,sub,dat in rows:
        g.append(T(0,y+8,nm,'b',"font-size:16px")); g.append(T(0,y+26,sub,'tm s13'))
        g.append(f'<line x1="{X(0):.0f}" x2="{X(0):.0f}" y1="{y-18}" y2="{y+64}" class="sm w1" stroke-dasharray="3 3"/>')
        for k,(lab,b,se,c) in enumerate(dat):
            yy=y+k*34; a_,b_=b-1.96*se,b+1.96*se
            g.append(T(X0-12,yy+5,lab,f'end s13 t{c}'))
            g.append(f'<line x1="{X(a_):.1f}" x2="{X(b_):.1f}" y1="{yy}" y2="{yy}" class="s{c} w3"/><circle cx="{X(b):.1f}" cy="{yy}" r="7" class="f{c}"/>')
            g.append(T(f'{X(b_)+8:.0f}',yy+5,f'{b:+.1f} pp','s13 b'))
        y+=128
    for t in (-10,0,10): g.append(T(f'{X(t):.0f}',y-36,f'{t:+d}','mid tm s12'))
    g.append(T(f'{X(0):.0f}',y-20,'effect on bednet use, percentage points (95% CI)','mid tm s12'))
    if not compact:
        g.append(T(0,y+20,'Which one is "the effect of the ads"? Both. They answer different external-validity questions,','b',"font-size:16px"))
        g.append(T(0,y+42,'and most studies only ever see one of them.','b',"font-size:16px"))
    return svg(g,'hook: feed vs campaign by SES')

# ---------- O0-B / S1-F · platform objective vs study objective
ROWS=(('Recruit','Ch1','the cheapest respondents','every group at its share','one respondent costs $0.90 in one cell, $19.42 in another',
       'Cost-aware allocation: 70 of 72 cells within ±25% of the optimum'),
      ('Deliver','Ch2','the cheapest engagement','the households most at risk','engagement-optimized delivery reaches connected, better-off users first',
       'Content works for low-SES households (+7.7 pp); delivery at scale missed them (−1.6 pp)'),
      ('Engage','Ch3','a loyal few (commercial logic)','broad use (public logic)','5% of downloaders in the wild use the app on more than 3 days',
       '2.8% kept using it: an unused app cannot show an effect'))
def diverge(resolved=False):
    g=[]; hh=470 if resolved else H
    g.append(T(0,24,'Every platform optimizes for something. External validity asks whether it is what the study needs.','b',"font-size:17px"))
    g.append(T(250,58,'what the platform optimizes','to b s13')); g.append(T(250,74,'what the study needs','tb b s13'))
    y=110
    for verb,ch,plat,need,fact,res in ROWS:
        g.append(T(0,y+6,verb,'b ser',"font-size:24px")); g.append(T(0,y+26,ch,'tm s13'))
        ox,oy=150,y+8
        g.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+170}" y2="{oy-26}" class="so w3"/><circle cx="{ox+170}" cy="{oy-26}" r="5" class="fo"/>')
        g.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+170}" y2="{oy+26}" class="sb w3"/><circle cx="{ox+170}" cy="{oy+26}" r="5" class="fb"/>')
        g.append(f'<circle cx="{ox}" cy="{oy}" r="5" class="fk"/>')
        g.append(T(ox+182,oy-21,plat,'to b',"font-size:15px")); g.append(T(ox+182,oy+31,need,'tb b',"font-size:15px"))
        if resolved:
            g.append(f'<line x1="560" x2="560" y1="{y-26}" y2="{y+46}" class="sm w1"/>')
            g.append(T(576,oy-10,'what we found','tm s12'))
            for j,t in enumerate(wrap(res,40)): g.append(T(576,oy+8+j*18,t,'s13 b'))
        else:
            g.append(T(ox+182,oy+6,fact,'tm s12'))
        y+=118 if resolved else 112
    if resolved: g.append(T(0,hh-10,'Numbers: US study per-cell prices and allocation (Ch1); bednet use by SES, Tables B.10 / B.13 (Ch2); app use on >3 days (Ch3).','tm s12'))
    return svg(g,'platform objective vs study objective',hh)

# ---------- O0-C · three questions
def questions():
    g=[]; g.append(T(0,26,'Three questions anyone scaling a study result should ask','b',"font-size:20px"))
    Q=(('Who did you study?','Is the sample the population you want to talk about?','representativity','Ch1'),
       ('Was it the real thing?','The real setting, the real stimulus, people unaware?','ecological validity','Ch2'),
       ('Would people use it?','Offered is not the same as used.','ecological validity','Ch3'))
    for i,(q,sub,br,ch) in enumerate(Q):
        x=i*300; g.append(f'<rect x="{x+4}" y="70" width="284" height="250" rx="8" class="fc sk w1"/>')
        g.append(T(x+24,128,q,'b ser',"font-size:22px"));
        words=sub.split(' '); l=['']
        for w_ in words:
            if len(l[-1]+' '+w_)>30: l.append(w_)
            else: l[-1]=(l[-1]+' '+w_).strip()
        for j,t in enumerate(l): g.append(T(x+24,170+j*22,t,'s13 tm',"font-size:15px"))
        g.append(T(x+24,282,br,'tb b s13')); g.append(T(x+24,302,ch,'b',"font-size:16px"))
    g.append(T(0,370,'The first is about who; the other two are about how. The taxonomy that follows names them.','tm',"font-size:15px"))
    return svg(g,'three questions')

# ---------- S1-D · the tree, filled in
def tree():
    g=[]; g.append(f'<rect x="300" y="6" width="300" height="50" rx="8" class="fc sk w3"/>')
    g.append(T(450,38,'External validity','mid b',"font-size:22px"))
    g.append('<path d="M450 56 V76 M150 76 H750 M150 76 V96 M450 76 V96 M750 76 V96" class="sk w1" fill="none"/>')
    C=((150,'Representativity','who is in the sample','Ch1','It can be a number, and optimized under a budget.','MAD falls as we recruit; allocation lands within ±25% of the optimum in 70 of 72 cells.'),
       (450,'Ecological validity','who is treated, with what','Ch2','The content and its delivery are separate questions.','Ads work for low-SES households (+7.7 pp) when we deliver them; the campaign as run missed them.'),
       (750,'Ecological validity','would it be used','Ch3','Offering an app is not the same as using it.','2.8% kept using Bebbo; no detectable effect, and none could be detected.'))
    for x,br,sub,ch,claim,ev in C:
        g.append(f'<rect x="{x-140}" y="96" width="280" height="62" rx="6" style="fill:var(--tgt);fill-opacity:.12"/>')
        g.append(T(x,122,br,'mid b tb',"font-size:17px")); g.append(T(x,144,sub,'mid tm s13'))
        g.append(T(x,192,ch,'mid b ser',"font-size:24px"))
        for j,t in enumerate(wrap(claim,30)): g.append(T(x,226+j*21,t,'mid b',"font-size:15px"))
        for j,t in enumerate(wrap(ev,36)): g.append(T(x,292+j*19,t,'mid tm s13'))
    g.append(T(450,410,'The same three-branch map as the opening, now with what each chapter found.','mid tm s13'))
    return svg(g,'tree filled in')
def wrap(t,n):
    l=['']
    for w_ in t.split(' '):
        if len(l[-1]+' '+w_)>n: l.append(w_)
        else: l[-1]=(l[-1]+' '+w_).strip()
    return l

# ---------- S1-E · the ladder, extended
def ladder():
    g=[]; cols=('Lab','Artefactual','Framed','Natural'); cx=[470,560,650,740]
    g.append(T(0,24,'Harrison–List grade how an experiment is run. The thesis adds three questions they leave open.','b',"font-size:17px"))
    for x,c in zip(cx,cols): g.append(T(x+30,62,c,'mid b s13'))
    old=(('intentional subject pool',(0,1,1,1)),('natural context',(0,0,.5,1)),('subjects unaware',(0,0,0,1)))
    y=80
    for lab,v in old:
        g.append(T(0,y+26,lab,'tm',"font-size:15px"))
        for x,f in zip(cx,v):
            g.append(f'<rect x="{x}" y="{y}" width="60" height="40" rx="3" style="fill:var(--neu);fill-opacity:.35"/>')
            if f: g.append(f'<rect x="{x}" y="{y}" width="{60*f:.0f}" height="40" rx="3" style="fill:var(--mut)"/>')
        y+=50
    g.append(f'<line x1="0" x2="{W}" y1="{y+4}" y2="{y+4}" class="sk w1"/>')
    g.append(T(0,y+26,'+ added by this thesis','tb b s13'))
    new=(('Is the pool representative of the target?','Ch1: a number you can optimize, at any rung'),
         ('Who is treated: you, or the platform?','Ch2: delivery at scale is part of the treatment'),
         ('Is the intervention actually used?','Ch3: offered ≠ used; compare with use in the wild'))
    y+=44
    for q,a in new:
        g.append(f'<rect x="0" y="{y-4}" width="{W}" height="56" rx="6" style="fill:var(--tgt);fill-opacity:.10"/>')
        g.append(T(14,y+20,q,'b',"font-size:16px")); g.append(T(14,y+40,a,'tb s13'))
        y+=64
    return svg(g,'ladder extended',y+4)

# ---------- S2-B · the feed experiment, replicated
def reps():
    g=[]; g.append(T(0,26,'The feed experiment is becoming a standard instrument','b',"font-size:20px"))
    R=(('India','malaria prevention','Ch2 · 2021',True),('Nigeria','vaccine hesitancy','since',False),('Kenya','sexual and reproductive health','since',False),
       ('Indonesia','early-childhood nutrition','since',False),('United States','teen vaping and smoking','since',False))
    for i,(c,t,w_,done) in enumerate(R):
        x=i*180; g.append(f'<rect x="{x+4}" y="70" width="168" height="200" rx="8" class="{"fk" if done else "fc sk w1"}"/>')
        cls='tc' if done else ''
        g.append(T(x+20,112,c,f'b ser {cls}',"font-size:21px"))
        for j,l in enumerate(wrap(t,18)): g.append(T(x+20,146+j*20,l,f'{cls}',"font-size:15px"))
        g.append(T(x+20,250,'in the thesis' if done else 'run since',f's13 {"tc" if done else "tm"}'))
    g.append(T(0,320,'Real ads, real feeds, outcomes measured through a channel the advertiser never sees.','',"font-size:16px"))
    g.append(T(0,346,'Next: a reusable framework that health agencies can run themselves.','tm',"font-size:16px"))
    return svg(g,'feed experiment replications')

MK='bkend'
o0=[card(MK,'rec',hook(),'A · One ad, two answers (the Ch2 result as the hook)',
     'Open with the thesis\'s sharpest finding before any definitions: the same ads raised bednet use for low-SES households by 7.7 pp when we chose who saw them, and by −1.6 pp when the platform chose. Then "which is the effect?" leads into the tree.',
     'Concrete and surprising; the committee has a puzzle to hold for 45 minutes. Cost: it spoils the Ch2 reveal, so Ch2 becomes "here is how we got that" rather than a surprise.','Tables B.10 (campaign, High/Low SES) and B.13 (feed, High/Low SES)'),
    card(MK,'rec',diverge(),'B · What the platform optimizes vs what the study needs',
     'One row per chapter: the platform (or the app market) pulls toward one target, the study needs another. Facts only, no results. The closing slide (S1-F) is the same picture with a "what we found" column.',
     'Gives the thesis one through-line the committee can carry into every chapter, taken straight from the conclusion\'s three lessons. Pairs as a bookend with S1-F.','Conclusion §Implications; US per-cell prices; B4-A2'),
    card(MK,'',questions(),'C · Three questions',
     'Plain-language version of the tree: who did you study, was it the real thing, would people use it. Each card names its branch and chapter.',
     'Simplest; good for a mixed audience. Least distinctive of the three.','Introduction')]
s1=[card(MK,'rec',diverge(True),'F · Platform vs study, resolved (bookend to opening B)',
     'The opening divergence picture again, with a third column: what each chapter found.',
     'If the talk opens with O0-B, this closes the loop exactly; nothing new to learn on the last slide.','as O0-B; Tables B.10/B.13; Ch1 allocation'),
    card(MK,'rec',tree(),'<span class="pill">Locked</span> D · The tree, filled in',
     'The opening O2 tree, simplified to three branches, each with its chapter, the one-sentence claim, and the evidence.',
     'Returns to the vocabulary the committee saw first. Works whatever the opening is.','O2; chapter results'),
    card(MK,'',ladder(),'E · The ladder, extended',
     'Harrison–List\'s three rows greyed, then three rows the thesis adds, one per chapter: is the pool representative, who is treated, is it used.',
     'Strongest contribution claim, so expect pushback on "adds to Harrison–List". The conclusion supports rows 1 and 2 directly; row 3 is our framing of Ch3.','O3; conclusion')]
s2=[card(MK,'rec',reps(),'<span class="pill">Locked</span> B · The feed experiment, replicated',
     'India (in the thesis) plus the four applications since: vaccine hesitancy in Nigeria, sexual and reproductive health in Kenya, early-childhood nutrition in Indonesia, teen vaping and smoking in the US.',
     'The most concrete future-work evidence in the conclusion. No results are shown for the four, because the thesis reports none.','Conclusion §Future Research')]

def put(need,cards,title=None,before=None):
    global s
    a=s.find(f'<div class="need" id="{need}">')
    if a<0:
        b=s.find(f'<div class="need" id="{before}">'); assert b>0
        s=s[:b]+f'<div class="need" id="{need}"><h3>{title}</h3><div class="grid">\n</div></div>\n'+s[b:]
        a=s.find(f'<div class="need" id="{need}">')
    b=s.find('<div class="need"',a+10); e=s.find('</section>',a); b=e if b<0 or b>e else b
    blk=re.sub(rf'<article class="card wide {MK}.*?</article>\n?','',s[a:b],flags=re.S)
    g=blk.find('<div class="grid">')+len('<div class="grid">'); blk=blk[:g]+'\n'+''.join(cards)+'\n'+blk[g:]
    s=s[:a]+blk+s[b:]
put('o0',o0,'O0 · Opening hook <span class="pill">New</span>',before='o2')
put('s1',s1); put('s2',s2)
open(p,'w',encoding='utf-8').write(s)
open('gen/preview/bookend.html','w').write('<html><head>'+re.search(r'<style>.*?</style>',s,re.S).group(0)+'</head><body style="width:960px">'+''.join(o0+s1+s2)+'</body></html>')
print('ok')
