import json,math,re,os,csv
D='/home/nandan/Documents/survey-sampling-with-ads/us-production/data/'
# realized cost per cell, rebuilt from production data by us-production/derive.py
A={}
for r in csv.DictReader(open(D+'derived/cell_costs.csv')):
    A[(r['gender'],r['age'],r['education'],r['location'])]=[float(r['ad_spend_usd']),int(r['respondents_raw'])]
P={k:sp/n for k,(sp,n) in A.items()}
lo,hi=math.log(0.9),math.log(20)
def t(p): return min(1,max(0,(math.log(p)-lo)/(hi-lo)))
# sequential orange ramp: light -> dark
def col(p):
    u=t(p); a=(253,236,222); b=(120,40,10)
    return '#%02x%02x%02x'%tuple(round(a[i]+(b[i]-a[i])*u) for i in range(3))
ages=['18-29','30-44','45-64','65+'];edus=['low','medium','high'];locs=['urban','suburban','rural']
cw,ch,g,eg=30,26,2,10
bw=3*(3*cw+2*g)+2*eg
o=['<svg viewBox="0 0 760 360" role="img" aria-label="72 strata cost heat map">',
'<text x="10" y="20" class="b s13">Ad cost per respondent, by stratum · US study (both waves), $9,120 over 1,534 respondents</text>']
x0s=[70,70+bw+36]
mn=min(P,key=P.get); mx=max(P,key=P.get)
for gi,(gname,glab) in enumerate((('men','Men'),('women','Women'))):
    x0=x0s[gi]
    o.append(f'<text x="{x0+bw/2}" y="50" class="mid b" style="font-size:15px">{glab}</text>')
    for e,ed in enumerate(edus):
        ex=x0+e*(3*cw+2*g+eg)
        o.append(f'<text x="{ex+(3*cw+2*g)/2}" y="68" class="mid s12">edu {"mid" if ed=="medium" else ed}</text>')
        for k,l in enumerate(locs):
            o.append(f'<text x="{ex+k*(cw+g)+cw/2}" y="{80+4*(ch+g)+14}" class="mid tm" style="font-size:11px">{l[0].upper()}</text>')
    for a,ag in enumerate(ages):
        y=80+a*(ch+g)
        for e,ed in enumerate(edus):
            for k,l in enumerate(locs):
                x=x0+e*(3*cw+2*g+eg)+k*(cw+g); key=(gname,ag,ed,l); p=P[key]
                stroke=' stroke="var(--ink)" stroke-width="2.5"' if key in (mn,mx) else ''
                tc='#fff' if t(p)>0.55 else 'var(--ink)'
                o.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="2" fill="{col(p)}"{stroke}/><text x="{x+cw/2}" y="{y+17}" class="mid" style="font-size:10.5px;fill:{tc}">{p:.0f}</text>')
for a,ag in enumerate(ages):
    o.append(f'<text x="{x0s[0]-8}" y="{80+a*(ch+g)+17}" class="end s12">{ag.replace("-","–")}</text>')
# legend
ly=80+4*(ch+g)+44
o.append(f'<text x="70" y="{ly}" class="tm s12">U / S / R = urban / suburban / rural · numbers = dollars per respondent · log color scale</text>')
lx=70;ly2=ly+16
for i in range(60):
    p=math.exp(lo+(hi-lo)*i/59); o.append(f'<rect x="{lx+i*4}" y="{ly2}" width="4" height="12" fill="{col(p)}"/>')
for v in (1,2,5,10,20):
    x=lx+240*t(v); o.append(f'<text x="{x:.1f}" y="{ly2+26}" class="mid tm s12">${v}</text>')
o.append(f'<text x="330" y="{ly2+10}" class="s13">cheapest ${P[mn]:.2f} ({mn[3]}, {mn[1]}, {"mid" if mn[2]=="medium" else mn[2]}-edu {mn[0]})</text>')
o.append(f'<text x="330" y="{ly2+28}" class="s13">priciest ${P[mx]:.2f} ({mx[3]}, {mx[1]}, {"mid" if mx[2]=="medium" else mx[2]}-edu {mx[0]}) · median ${sorted(P.values())[36]:.2f}</text>')
o.append('</svg>')
svg=''.join(o).replace('viewBox="0 0 760 360"',f'viewBox="0 0 760 {ly2+44}"')
card=('<article class="card rec wide" id="f4heat"><div class="fig">'+svg+'</div><h4>A2 · The same grid, filled with real prices <span class=pill>Recommended</span></h4>'
f'<p>Realized ad cost per respondent in each of the 72 cells: ad spend over respondents, both US waves pooled (raw counts, before the outlier cleaning that takes 1,534 to 1,447). Darker is more expensive; outlined cells are the extremes. The pattern to point at: older and lower-education men are dark, young mid-education cells are pale. A 20× spread inside one study.</p>'
'<p><b>Data:</b> vlab <code>stats</code> for survey-sampling-reproduction-us and -us-ii, saved with the optimizer history in survey-sampling-with-ads/us-production (data/derived/cell_costs.csv has the 72 numbers).</p>'
'<dl><dt>Source</dt><dd>vlab API, pulled 2026-12-10; spend from recruitment_data_events, respondents from the last adopt report</dd><dt>Effort</dt><dd>low</dd></dl></article>')
s=open('index.html',encoding='utf-8').read()
s=re.sub(r'<article class="card rec wide" id="f4heat">.*?</article>\n?','',s,flags=re.S)
g4=re.search(r'<article class="card rec wide" id="f4grid">.*?</article>',s,re.S).group(0)
s=s.replace(g4,g4+'\n '+card,1)
open('index.html','w',encoding='utf-8').write(s)
f=re.search(r'<div class="need" id="f4">.*?(?=<div class="need" id="f5">)',s,re.S).group(0)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'preview','')+'f4.html','w').write(s.split('</head>')[0]+'</head><body style="width:900px;padding:20px">'+f+'</body></html>')
print(mn,P[mn],mx,P[mx])
