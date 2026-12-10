"""Insert the M9 brainstorm cards (gen/preview/m9brain-cards.html) at the top of M9; E marked superseded. Re-runnable."""
import re
p='index.html'; s=open(p,encoding='utf-8').read()
cards=open('gen/preview/m9brain-cards.html',encoding='utf-8').read()
cards=re.sub(r'<article class="card wide"','<article class="card wide m9b"',cards)
for k in ['D1 · Price ladder','B1 · Two price histograms','A3 · Need vs price, decision region']:
    i=cards.find(k); st=cards.rfind('<article',0,i)
    cards=cards[:st]+cards[st:i].replace('class="card wide m9b"','class="card wide rec m9b"',1)+cards[i:]
a=s.find('<div class="need" id="m9">'); b=s.find('<div class="need"',a+10); blk=s[a:b]
blk=re.sub(r'<article class="card wide[^"]*m9b".*?</article>\n?','',blk,flags=re.S)
blk=blk.replace('E · The strata, Ch1-style grid, with real district prices <span class="pill">New</span>','E · The strata grid (superseded: confusing bottom row)').replace('<article class="card wide rec m9e">','<article class="card wide m9e" style="opacity:.4">')
g0=blk.find('<div class="grid">')+len('<div class="grid">'); blk=blk[:g0]+'\n'+cards+'\n'+blk[g0:]
s=s[:a]+blk+s[b:]; open(p,'w',encoding='utf-8').write(s)
print(blk.count('m9b'))
