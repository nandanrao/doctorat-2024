import re,os,math
import numpy as np
from scipy.stats import gamma
k,b=0.5,1.0
def path(true,seed):
    rng=np.random.default_rng(seed);B=0;n=0;out=[(0,0,b/k,None,None)]
    for t in range(20):
        B+=10;n+=rng.poisson(10/true);a,r=k+n,b+B
        out.append((B,n,r/a,1/gamma.ppf(.95,a,scale=1/r),1/gamma.ppf(.05,a,scale=1/r)))
    return out
cheap=path(1,11);exp=path(9,6)
x0,x1,y0,y1=430,730,110,330
lo,hi=math.log(0.5),math.log(40)
X=lambda B:x0+B/200*(x1-x0)
Y=lambda p:y1-(math.log(min(max(p,0.5),40))-lo)/(hi-lo)*(y1-y0)
def ser(t):
    t=t.replace('{b:','<tspan class="tb">').replace('{o:','<tspan class="to">').replace('}','</tspan>')
    for a,c in (('_h','ₕ'),('^2','²')): t=t.replace(a,c)
    return t
def T(x,y,t,size=20,cls='ser'): return f'<text x="{x}" y="{y}" class="{cls}" style="font-size:{size}px">{ser(t)}</text>'
def G(x,y,t,size=13,cls='tm'): return f'<text x="{x}" y="{y}" class="{cls}" style="font-size:{size}px">{t}</text>'
o=['<svg viewBox="0 0 760 428" role="img" aria-label="slide 3: learning the price">',
'<rect x="2" y="2" width="756" height="424" rx="4" class="fn sm w1"/>',
'<text x="30" y="46" class="b" style="font-size:22px">But we don’t know the price, so we learn it</text>',
G(30,96,'people per dollar in stratum h',13), T(30,122,'λ_h ~ Gamma(κ, β)',20), G(250,122,'prior',13),
G(30,156,'respondents after spending Bₕ',13), T(30,182,'n_h ~ Poisson(λ_h B_h)',20), G(250,182,'data',13),
'<line x1="30" y1="206" x2="390" y2="206" class="sg w1"/>',
G(30,234,'posterior estimate of the price',13),
T(30,272,'{o:p̂_h} = (B_h + β) / (n_h + κ)',26,'ser b'),
G(30,300,'= dollars spent ÷ people found, plus a small prior',14,''),
G(30,330,'prior: κ = ½ person for β = $1, a $2 guess worth half a respondent',12),
G(30,348,'conjugate: closed form, re-computed every round',12),
G(30,404,'Gamma–Poisson; ch. 1 §3. Prior from code defaults (adopt/budget.py).',11),
]
# chart
for p in (1,3,9,27):
    o.append(f'<line x1="{x0}" y1="{Y(p):.1f}" x2="{x1}" y2="{Y(p):.1f}" class="sg w1 grid"/><text x="{x0-6}" y="{Y(p)+4:.1f}" class="end tm s12">${p}</text>')
o.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" class="sk w1"/>')
for B in (0,50,100,150,200): o.append(f'<text x="{X(B):.1f}" y="{y1+18}" class="mid tm s12">${B}</text>')
o.append(f'<text x="{(x0+x1)/2}" y="{y1+38}" class="mid tm s12">spent in the stratum so far</text>')
o.append(f'<text x="{x0}" y="{y0-22}" class="b s13">estimated price per respondent</text><text x="{x0}" y="{y0-6}" class="tm s12">90% band · log scale</text>')
for pth,true,cls,lab in ((cheap,1,'o','cheap stratum (true $1)'),(exp,9,'b','expensive stratum (true $9)')):
    band=[(X(B),Y(h)) for B,n,p,l,h in pth[1:]]+[(X(B),Y(l)) for B,n,p,l,h in reversed(pth[1:])]
    o.append('<polygon points="'+' '.join(f'{a:.1f},{c:.1f}' for a,c in band)+f'" class="f{cls}s" opacity=".7"/>')
    o.append(f'<line x1="{x0}" y1="{Y(true):.1f}" x2="{x1}" y2="{Y(true):.1f}" class="s{cls} w1 dash"/>')
    o.append('<polyline points="'+' '.join(f'{X(B):.1f},{Y(p):.1f}' for B,n,p,l,h in pth)+f'" class="fn s{cls} w2"/>')
    o.append(f'<text x="{x1}" y="{Y(true)+(16 if true==1 else -8):.1f}" class="end s12 t{cls}">{lab}</text>')
o.append(f'<circle cx="{X(0)}" cy="{Y(2):.1f}" r="4" class="fk"/><text x="{X(0)+8}" y="{Y(2)-6:.1f}" class="s12">prior $2</text>')
o.append('</svg>')
card=('<article class="card rec wide"><div class="fig">'+''.join(o)+'</div><h4>B · Slide 3: price as a posterior <span class=pill>Recommended</span></h4>'
'<p>Left: the model in three lines, ending in the one formula worth leaving on screen: the price estimate is just dollars spent over people found, with a small prior added to both. Right: two simulated strata matching the toy example ($1 and $9), $10 a round for 20 rounds. Both start at the $2 prior; the cheap one locks on within a few rounds, the expensive one takes longer and its band stays wider. That gap is the reason to re-estimate every round instead of guessing prices up front.</p>'
'<p class="why">Suggested speech: "We don\'t know the prices, so we treat them as unknowns. The estimate is what you would guess anyway, money spent over people found, with a small prior so a stratum with no recruits yet does not get an infinite price."</p>'
'<dl><dt>Source</dt><dd>01-survey-sampling/body.tex 268–275; prior κ = 0.5, prior price $2 from adopt/budget.py estimate_price; curves simulated (Poisson draws, fixed seed)</dd><dt>Effort</dt><dd>low</dd></dl></article>')
s=open('index.html',encoding='utf-8').read()
s=re.sub(r'<article class="card rec wide"><div class="fig"><svg viewBox="0 0 760 428" role="img" aria-label="slide 3: learning the price">.*?</article>\n?','',s,flags=re.S)
m=re.search(r'(<div class="need" id="f2">.*?<div class="grid">)',s,re.S)
s=s[:m.end()]+'\n '+card+s[m.end():]
# demote old posterior-tightening card
s=re.sub(r'(<div class="need" id="f2">.*?)<article class="card rec">',r'\1<article class="card">',s,count=1,flags=re.S)
open('index.html','w',encoding='utf-8').write(s)
f2=re.search(r'<div class="need" id="f2">.*?(?=<div class="need" id="f3">)',s,re.S).group(0)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'preview','')+'f2.html','w').write(s.split('</head>')[0]+'</head><body style="width:900px;padding:20px">'+f2+'</body></html>')
print([ (B,n,round(p,2)) for B,n,p,l,h in exp][::4]); print([ (B,n,round(p,2)) for B,n,p,l,h in cheap][::4])
