import re,os
W=(.5,.5);p=(1,9);B=1200;sig=6
def alpha(a):
    k=[W[i]/p[i]**a for i in range(2)];s=B/sum(k[i]*p[i] for i in range(2));return [k[i]*s for i in range(2)]
def V(n): return sum(W[i]**2*sig**2/n[i] for i in range(2))
rows=[('People 50/50','ignores price',alpha(0),''),
      ('Dollars 50/50','over-weights price',alpha(1),''),
      ('Quota 500/500','cheap first, rest to expensive',[500,700/9],' · 422 short of quota'),
      ('Cost-aware','nₕ ∝ 1/√pₕ',alpha(.5),None)]
o=['<svg viewBox="0 0 760 400" role="img" aria-label="toy example 50/50, $1 vs $9">',
'<text x="10" y="20" class="b s13">$1,200 · two equal groups · cheap $1 · expensive $9 · σ = 6 in both</text>',
'<text x="10" y="40" class="ser" style="font-size:15px">minimize  1/n₁ + 1/n₂   subject to   <tspan class="to">1</tspan>·n₁ + <tspan class="to">9</tspan>·n₂ = 1,200</text>',
'<text x="245" y="72" class="mid tm s12">people (cheap | expensive)</text><text x="495" y="72" class="mid tm s12">dollars (cheap | expensive)</text><text x="700" y="58" class="mid tm s12">variance of ȳ</text><text x="700" y="73" class="mid tm" style="font-size:11px">9·(1/n₁ + 1/n₂)</text>']
y=88
for name,sub,n,note in rows:
    best=note is None
    d=[n[0]*p[0],n[1]*p[1]];N=sum(n);D=sum(d)
    o.append(f'<text x="10" y="{y+13}" class="{"b" if best else ""}" style="font-size:14px">{name}</text><text x="10" y="{y+29}" class="tm" style="font-size:11px">{sub}</text>')
    w0=150*n[0]/N
    o.append(f'<rect x="170" y="{y}" width="{w0:.1f}" height="18" class="fo"/><rect x="{170+w0:.1f}" y="{y}" width="{150-w0:.1f}" height="18" class="fb"/>')
    o.append(f'<text x="166" y="{y+14}" class="end s12">{n[0]:.0f}</text><text x="324" y="{y+14}" class="s12">{n[1]:.0f}</text><text x="245" y="{y+33}" class="mid tm" style="font-size:11px">{N:.0f} total{note or ""}</text>')
    w1=150*d[0]/D
    o.append(f'<rect x="420" y="{y}" width="{w1:.1f}" height="18" class="fo"/><rect x="{420+w1:.1f}" y="{y}" width="{150-w1:.1f}" height="18" class="fb"/>')
    o.append(f'<text x="414" y="{y+14}" class="end s12">${d[0]:,.0f}</text><text x="576" y="{y+14}" class="s12">${d[1]:,.0f}</text>')
    if best:
        o.append(f'<text x="700" y="{y+16}" class="mid ser b" style="font-size:22px">{V(n):.3f}</text>')
    else:
        o.append(f'<text x="700" y="{y+16}" class="mid ser tm" style="font-size:20px">{V(n):.3f}</text>')
    y+=56
o.append('</svg>')
svg=''.join(o).replace('viewBox="0 0 760 400"',f'viewBox="0 0 760 {y-8}"')
card=('<article class="card rec wide" id="f1e"><div class="fig">'+svg+'</div><h4>E · Toy example: 50/50, $1 vs $9 <span class=pill>Recommended</span></h4>'
'<p>With equal weights and equal σ, the whole problem is: minimize 1/n₁ + 1/n₂ subject to n₁ + 9n₂ = 1,200 (variance is just 9 times that sum). Prices chosen so √p is whole (1 and 3). The three familiar plans come first: split the people (0.150), split the dollars (0.150), and quota sampling, which fills the cheap group first and leaves the expensive group 422 short (0.134). The cost-aware plan comes last: 300 | 100 people, $300 | $900, variance 0.120, 20% below the naive splits, or their precision for $960 instead of $1,200.</p>'
'<p class="why">Suggested speech: "Here is the whole problem: minimize one over n-one plus one over n-two, given that the second group costs nine times more. Split the people and you spend 90% of the money on them. Split the money and you hear from nine cheap people for every expensive one. A quota lands wherever the quota happens to put it. The square root gives three to one in people, one to three in money, and the lowest variance."</p>'
'<dl><dt>Source</dt><dd>new: closed form, illustrative prices, σ and budget</dd><dt>Effort</dt><dd>low</dd></dl></article>')
s=open('index.html',encoding='utf-8').read()
old=re.search(r'<article class="card rec wide" id="f1e">.*?</article>',s,re.S).group(0)
s=s.replace(old,card,1)
open('index.html','w',encoding='utf-8').write(s)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'preview','')+'f1e.html','w').write(s.split('</head>')[0]+'</head><body style="width:900px;padding:20px">'+card+'</body></html>')
