import re,os
# tiny math markup: W_h -> W with sub h; x^2 -> sup; {b:..} blue, {o:..} orange
def m(t):
    t=t.replace('{b:','<tspan class="tb">').replace('{o:','<tspan class="to">').replace('}','</tspan>')
    for a,b in (('_h','ₕ'),('_k','ₖ'),('^2','²'),('^*','*')): t=t.replace(a,b)
    return t
def T(x,y,t,size=22,cls='ser',anchor=''):
    return f'<text x="{x}" y="{y}" class="{cls} {anchor}" style="font-size:{size}px">{m(t)}</text>'
def G(x,y,t,size=13): return f'<text x="{x}" y="{y}" class="tm" style="font-size:{size}px">{t}</text>'
VAR='Σ_h {b:W_h^2} σ_h^2 / n_h'
# slide 1
s1=['<svg viewBox="0 0 760 428" role="img" aria-label="slide 1: the problem">',
'<rect x="2" y="2" width="756" height="424" rx="4" class="fn sm w1"/>',
'<text x="30" y="46" class="b" style="font-size:22px">How many to recruit in each stratum?</text>',
G(30,92,'variance of the stratified mean',14),
T(30,128,'V[ȳ] = '+VAR,28),
'<line x1="30" y1="160" x2="730" y2="160" class="sg w1"/>',
'<text x="30" y="194" class="b" style="font-size:16px">Neyman (1934)</text>',
G(30,214,'every respondent costs the same'),
T(30,258,'min  '+VAR,21),
T(30,298,'s.t.  Σ_h n_h = n',21),
T(30,350,'⟹  n_h ∝ {b:W_h} σ_h',23),
'<line x1="385" y1="178" x2="385" y2="390" class="sg w1"/>',
'<text x="410" y="194" class="b" style="font-size:16px">With a budget (Cochran 1977)</text>',
G(410,214,'respondents cost different amounts: price per respondent'),
T(410,258,'min  '+VAR,21),
T(410,298,'s.t.  Σ_h {o:p_h} n_h ≤ B',21),
T(410,350,'⟹  n_h ∝ {b:W_h} σ_h / √{o:p_h}',23),
G(30,410,'W = population share (who we need) · σ = outcome spread within stratum · p = price per respondent (set by the platform)',12),
'</svg>']
# slide 2
s2=['<svg viewBox="0 0 760 428" role="img" aria-label="slide 2: the solution">',
'<rect x="2" y="2" width="756" height="424" rx="4" class="fn sm w1"/>',
'<text x="30" y="46" class="b" style="font-size:22px">The known answer, if you know the prices</text>',
G(30,74,'Cochran (1977), §5.5: optimum allocation with a cost per unit',14),
T(70,170,'n_h^* ∝ {b:W_h} σ_h / √{o:p_h}',40,'ser b'),
G(70,210,'Neyman’s W σ, discounted by the square root of the price',16),
'<line x1="30" y1="252" x2="730" y2="252" class="sg w1"/>',
'<text x="30" y="296" class="b" style="font-size:18px">On an ad platform, p<tspan class="to">ₕ</tspan> is not known.</text>',
G(30,326,'It is set by the auction, differs by stratum, and drifts as audiences are used up.',15),
G(30,350,'So we learn it while recruiting, and re-solve as we go: next slide.',15),
'</svg>']
def card(svg,title,body,why,src):
    return ('<article class="card rec wide"><div class="fig">'+''.join(svg)+f'</div><h4>{title} <span class=pill>Recommended</span></h4>{body}<p class="why">{why}</p><dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>low (Beamer)</dd></dl></article>')
c1=card(s1,'A1 · Slide 1: two textbook problems',
 '<p>Variance of the stratified mean on top, then the two optimization problems side by side. The objective is identical; the only difference is the constraint: Neyman fixes the number of respondents; with a budget, the price p (orange) enters, and the answer is Cochran\'s textbook optimum allocation. Both are known results: the slide sets up what is new (next).</p><p>The sample cap Σ nₕ ≤ N_d from the chapter is left off the slide (backup): when it binds instead of the budget, price drops out and the answer is Neyman again.</p>',
 'Suggested speech: "Neyman asks how to split a fixed number of interviews. Cochran asks the same with a budget and a price per interview, and the answer is to discount by the square root of the price. Both are textbook."',
 '01-survey-sampling/body.tex 206–245')
c2=card(s2,'A2 · Slide 2: the answer, and why it is not enough',
 '<p>No derivation on screen (Lagrangian goes to backup). The result, credited to Cochran, then the turn: on a platform the price is unknown and moving, which is the chapter\'s contribution and leads into the loop (F2). Use the E toy example between A1 and A2, or after A2, to make the square root concrete.</p>',
 'Suggested speech: "Twice as expensive does not mean half as many; it means about 30% fewer. That is textbook, if you know the prices. On Meta you don\'t: the auction sets them, and they move. So the problem becomes learning prices while you spend."',
 '01-survey-sampling/body.tex 247–253; Cochran, Sampling Techniques (1977) §5.5')
s=open('index.html',encoding='utf-8').read()
old=re.search(r'<article class="card rec wide"><div class="fig"><svg viewBox="0 0 760 462" role="img" aria-label="four-click build.*?</article>',s,re.S)
if old: s=s.replace(old.group(0),c1+'\n '+c2,1)
else:
    for pat in (r'<article class="card rec wide"><div class="fig"><svg viewBox="0 0 760 428" role="img" aria-label="slide 1: the problem">.*?</article>',r'<article class="card rec wide"><div class="fig"><svg viewBox="0 0 760 428" role="img" aria-label="slide 2: the solution">.*?</article>'):
        o=re.search(pat,s,re.S).group(0); s=s.replace(o,c1 if 'slide 1' in pat else c2,1)
open('index.html','w',encoding='utf-8').write(s)
f1=re.search(r'<div class="need" id="f1">.*?(?=<div class="need" id="f2">)',s,re.S).group(0)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'preview','')+'f1all.html','w').write(s.split('</head>')[0]+'</head><body style="width:900px;padding:20px">'+f1+'</body></html>')
