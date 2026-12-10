import re
p1,p2=1.0,9.0
def V(a): return (p1**a+p2**a)*(p1**(1-a)+p2**(1-a))
V0=V(0)
def idx(a): return 36/4*V(a)/1200
def ppl(a): return p1**-a/(p1**-a+p2**-a)
def dol(a): return p1**(1-a)/(p1**(1-a)+p2**(1-a))
# panel geometry
L=dict(x0=60,x1=350,y0=60,y1=300)   # left: variance 60..105
R=dict(x0=440,x1=730,y0=60,y1=300)  # right: share 0..100
def X(P,a): return P['x0']+a*(P['x1']-P['x0'])
def YL(v): return L['y1']-(v-0.11)/(0.155-0.11)*(L['y1']-L['y0'])
def YR(s): return R['y1']-s/100*(R['y1']-R['y0'])
N=60; As=[i/N for i in range(N+1)]
o=[]
o.append('<svg viewBox="0 0 760 372" role="img" aria-label="interpolating between equal people and equal dollars">')
for P,title in((L,'Variance of ȳ'),(R,'Cheap group’s share ($1)')):
    o.append(f'<text x="{P["x0"]}" y="{P["y0"]-26}" class="b">{title}</text>')
    o.append(f'<line x1="{P["x0"]}" y1="{P["y1"]}" x2="{P["x1"]}" y2="{P["y1"]}" class="sk w1"/>')
    for a,lab in((0,'0'),(.5,'½'),(1,'1')):
        x=X(P,a); o.append(f'<line x1="{x}" y1="{P["y1"]}" x2="{x}" y2="{P["y1"]+5}" class="sk w1"/><text x="{x}" y="{P["y1"]+20}" class="mid s13">{lab}</text>')
    o.append(f'<text x="{P["x0"]}" y="{P["y1"]+38}" class="s12 tm">people 50/50</text><text x="{P["x1"]}" y="{P["y1"]+38}" class="s12 tm end">dollars 50/50</text>')
    o.append(f'<text x="{(P["x0"]+P["x1"])/2}" y="{P["y1"]+56}" class="mid s13 ser">nₕ ∝ 1/pₕ<tspan baseline-shift="super" font-size="10">α</tspan>   (α = how much price counts)</text>')
    o.append(f'<line x1="{X(P,.5)}" y1="{P["y0"]-8}" x2="{X(P,.5)}" y2="{P["y1"]}" class="sm w1 dash"/>')
# left gridlines
for v in (0.12,0.13,0.14,0.15):
    o.append(f'<line x1="{L["x0"]}" y1="{YL(v):.1f}" x2="{L["x1"]}" y2="{YL(v):.1f}" class="sg w1 grid"/><text x="{L["x0"]-6}" y="{YL(v)+4:.1f}" class="end s12 tm">{v:.2f}</text>')
pts=' '.join(f'{X(L,a):.1f},{YL(idx(a)):.1f}' for a in As)
o.append(f'<polyline points="{pts}" class="fn sk w3"/>')
for a in (0,1): o.append(f'<circle cx="{X(L,a)}" cy="{YL(0.15):.1f}" r="5" class="fk"/>')
o.append(f'<circle cx="{X(L,.5)}" cy="{YL(idx(.5)):.1f}" r="6" class="fo"/>')
o.append(f'<text x="{X(L,.5)}" y="{YL(idx(.5))+24:.1f}" class="mid b to" style="paint-order:stroke;stroke:var(--card);stroke-width:6px;stroke-linejoin:round">0.12 at α = ½: the √p rule</text>')
o.append(f'<text x="{X(L,.5)}" y="{YL(0.15)-10:.1f}" class="mid s12 tm" style="paint-order:stroke;stroke:var(--card);stroke-width:6px;stroke-linejoin:round">same height: V(α) = V(1−α)</text>')
# right
for s in (0,25,50,75,100):
    o.append(f'<line x1="{R["x0"]}" y1="{YR(s):.1f}" x2="{R["x1"]}" y2="{YR(s):.1f}" class="sg w1 grid"/><text x="{R["x0"]-6}" y="{YR(s)+4:.1f}" class="end s12 tm">{s}%</text>')
pp=' '.join(f'{X(R,a):.1f},{YR(100*ppl(a)):.1f}' for a in As)
pd=' '.join(f'{X(R,a):.1f},{YR(100*dol(a)):.1f}' for a in As)
o.append(f'<polyline points="{pp}" class="fn sk w3"/><polyline points="{pd}" class="fn so w3 dash"/>')
o.append(f'<circle cx="{X(R,.5)}" cy="{YR(100*ppl(.5)):.1f}" r="5" class="fk"/><circle cx="{X(R,.5)}" cy="{YR(100*dol(.5)):.1f}" r="5" class="fo"/>')
o.append(f'<text x="{X(R,.5)-16}" y="{YR(100*ppl(.5))-8:.1f}" class="s13 b end" style="paint-order:stroke;stroke:var(--card);stroke-width:6px;stroke-linejoin:round">people 75%</text>')
o.append(f'<text x="{X(R,.5)+8}" y="{YR(100*dol(.5))+18:.1f}" class="s13 b to" style="paint-order:stroke;stroke:var(--card);stroke-width:6px;stroke-linejoin:round">dollars 25%</text>')
o.append('</svg>')
svg=''.join(o)
card=('<article class="card rec wide"><div class="fig">'+svg+'</div><h4>D · One dial from people 50/50 to dollars 50/50 <span class=pill>Recommended</span></h4>'
'<p>Same toy as E ($1 vs $9, σ = 6, $1,200). Index plans by how much price counts: nₕ ∝ 1/pₕ<sup>α</sup>. α = 0 splits the people evenly, α = 1 splits the dollars evenly. Variance is a symmetric U, so the two ends tie at 0.15, and the bottom is exactly halfway: α = ½ is the square-root rule, at 0.12. The right panel is the flip from E, now continuous: the people line and the dollar line are mirror images around α = ½.</p>'
'<p><b>Why it is symmetric, always.</b> Take the family nₕ ∝ Wₕσₕ/pₕ<sup>α</sup>. Then V(α) = Σ Wσ p<sup>α</sup> · Σ Wσ p<sup>1−α</sup> / B, which is unchanged when α ↔ 1−α, and log-convex, so the minimum is always at ½. With unequal need the endpoints are “Neyman, ignoring price” and “dollars ∝ Wσ”; they coincide with people 50/50 and dollars 50/50 here because Wσ is equal.</p>'
'<p class="why">Suggested speech: "Think of one dial for how much price should matter. Turn it all the way down and you ignore price; all the way up and you ignore need. Both ends are equally bad, and the best setting is exactly in the middle: the square root."</p>'
'<dl><dt>Source</dt><dd>new: computed from the closed form with the E toy numbers</dd><dt>Effort</dt><dd>low; could replace or follow B</dd></dl></article>')
s=open('index.html',encoding='utf-8').read()
s=re.sub(r'<article class="card rec wide"><div class="fig"><svg viewBox="0 0 760 372" role="img" aria-label="interpolating.*?</article>\n?','',s,flags=re.S)
anchor='<article class="card"><div class="fig"><svg viewBox="0 0 360 226" role="img" aria-label="square root curve">'
assert s.count(anchor)==1
s=s.replace(anchor,card+'\n '+anchor)
open('index.html','w',encoding='utf-8').write(s)
print(round(idx(.5),1),round(100*ppl(.5)),round(100*dol(.5)),round(idx(.25),1),round(idx(.75),1))
