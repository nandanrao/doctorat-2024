"""Insert a fragment's cards at the top of a need's first grid. Re-runnable: removes cards tagged with the same marker first.
Usage: python3 gen/fraginsert.py <need_id> <fragment.html> <marker> [rec heading substr ...]"""
import re,sys
need,frag,mk=sys.argv[1:4]; recs=sys.argv[4:]
p='index.html'; s=open(p,encoding='utf-8').read()
cards=open(frag,encoding='utf-8').read()
cards=re.sub(r'<article class="card',f'<article class="card {mk}',cards)
for k in recs:
    i=cards.find(k); assert i>0,k; st=cards.rfind('<article',0,i)
    cards=cards[:st]+cards[st:i].replace(f'class="card {mk}',f'class="card {mk} rec',1)+cards[i:]
a=s.find(f'<div class="need" id="{need}">'); assert a>0
b=s.find('<div class="need"',a+10)
if b<0: b=s.find('</section>',a)
blk=s[a:b]
blk=re.sub(rf'<article class="card {mk}.*?</article>\n?','',blk,flags=re.S)
g=blk.find('<div class="grid">'); assert g>0
g0=g+len('<div class="grid">'); blk=blk[:g0]+'\n'+cards+'\n'+blk[g0:]
s=s[:a]+blk+s[b:]; open(p,'w',encoding='utf-8').write(s)
print(need, blk.count(f'class="card {mk}'))
