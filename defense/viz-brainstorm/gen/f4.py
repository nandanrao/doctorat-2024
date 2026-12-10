import re,os
ages=['18–29','30–44','45–64','65+'];edus=['low','mid','high'];sets=['U','S','R']
cw,ch,gap,egap=22,22,2,10
o=['<svg viewBox="0 0 760 330" role="img" aria-label="72 strata grid">',
'<text x="10" y="20" class="b s13">2 gender × 4 age × 3 education × 3 settlement = 72 strata, one Meta ad set each</text>']
def block(x0,title,male):
    y0=78
    o.append(f'<text x="{x0+ (3*(3*cw+2*gap)+2*egap)/2}" y="48" class="mid b" style="font-size:15px">{title}</text>')
    for e,ed in enumerate(edus):
        ex=x0+e*(3*cw+2*gap+egap)
        o.append(f'<text x="{ex+(3*cw+2*gap)/2}" y="64" class="mid s12">edu {ed}</text>')
        for k,st in enumerate(sets):
            o.append(f'<text x="{ex+k*(cw+gap)+cw/2}" y="{y0+4*(ch+gap)+14}" class="mid tm" style="font-size:11px">{st}</text>')
    for a,ag in enumerate(ages):
        y=y0+a*(ch+gap)
        if male or x0<200: pass
        for e in range(3):
            for k in range(3):
                x=x0+e*(3*cw+2*gap+egap)+k*(cw+gap)
                cls='fgs'
                if male and a==0 and e==1 and k==0: cls='fo'
                if male and a==1 and e==0 and k==0: cls='fb'
                o.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="2" class="{cls}"/>')
bw=3*(3*cw+2*gap)+2*egap
for a,ag in enumerate(ages): o.append(f'<text x="80" y="{78+a*(ch+gap)+15}" class="end s12">{ag}</text>')
block(92,'Men',True); block(92+bw+40,'Women',False)
for a,ag in enumerate(ages): o.append(f'<text x="{92+2*bw+48}" y="{78+a*(ch+gap)+15}" class="s12">{ag}</text>')
y=78+4*(ch+gap)+40
o.append(f'<text x="92" y="{y}" class="tm s12">U = urban · S = suburban · R = rural · rows = age</text>')
o.append(f'<rect x="92" y="{y+18}" width="14" height="14" rx="2" class="fo"/><text x="112" y="{y+30}" class="s13">$0.70 per respondent: urban, young, mid-education men</text>')
o.append(f'<rect x="92" y="{y+42}" width="14" height="14" rx="2" class="fb"/><text x="112" y="{y+54}" class="s13">$20 per respondent: urban, middle-aged, low-education men</text>')
o.append(f'<text x="92" y="{y+80}" class="s13">Same study, same ads: a 28× price gap between two cells.</text>')
o.append('</svg>')
card=('<article class="card rec wide" id="f4grid"><div class="fig">'+''.join(o)+'</div><h4>A · 72-cell strata grid <span class=pill>Recommended</span></h4>'
'<p>Every stratum is one cell: Men and Women side by side, age down the rows, education across, and each education block split into urban, suburban and rural. You can count 72. The two colored cells are the cheapest and the most expensive stratum from the chapter footnote, in the toy-example colors (cheap orange, expensive blue), so the $0.70 vs $20 contrast lands on a real cell.</p>'
'<p><b>Check:</b> the middle-aged cell is drawn as 30–44; the footnote says only "middle-aged", which could also be 45–64.</p>'
'<dl><dt>Source</dt><dd>body.tex 376 (72 strata), strata.pdf (category labels), footnote at body.tex 431 (prices)</dd><dt>Effort</dt><dd>low</dd></dl></article>')
s=open('index.html',encoding='utf-8').read()
old=re.search(r'<article class="card rec(?: wide)?"(?: id="f4grid")?><div class="fig"><svg viewBox="0 0 [0-9]+ [0-9]+" role="img" aria-label="(?:strata grid|72 strata grid)[^"]*">.*?</article>',s,re.S)
if not old:
    m=re.search(r'(<div class="need" id="f4">.*?<div class="grid">)\s*(<article.*?</article>)',s,re.S); old_txt=m.group(2)
else: old_txt=old.group(0)
s=s.replace(old_txt,card,1)
open('index.html','w',encoding='utf-8').write(s)
f=re.search(r'<div class="need" id="f4">.*?(?=<div class="need" id="f5">)',s,re.S).group(0)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'preview','')+'f4.html','w').write(s.split('</head>')[0]+'</head><body style="width:900px;padding:20px">'+f+'</body></html>')
