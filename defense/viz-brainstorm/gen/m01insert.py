"""Insert the M01 scale-slide options (built by gen/m00map.py, m00feed.py, m00slide.py) after M00, inside Ch2. Re-runnable."""
import re
p='index.html'; s=open(p,encoding='utf-8').read()
a=s.find('<section class="sec" id="ch2">'); b=s.find('</section>',a)
def need(k):
    a=s.find('<section class="sec" id="ch2">'); b=s.find('</section>',a)
    i=s.find(f'<div class="need" id="{k}">',a)
    if i<0 or i>b: return None
    j=s.find('<div class="need"',i+10); return i,(b if j<0 or j>b else j)
r=need('m01')
if r: s=s[:r[0]]+s[r[1]:]
def arts(f): return re.findall(r'<article.*?</article>',open(f'gen/preview/{f}',encoding='utf-8').read(),re.S)
sl,mp,fd=arts('m00slide-cards.html'),arts('m00map-cards.html'),arts('m00feed-cards.html')
def rec(x): return x.replace('class="card wide"','class="card wide rec"',1).replace('</h4>',' <span class="pill">Recommended</span></h4>',1)
sl[0]=rec(sl[0]); mp[0]=rec(mp[0]); fd[0]=rec(fd[0])
sub=lambda t,d: f'<p class="purpose" style="margin-top:18px"><b>{t}</b> {d}</p>'
blk=f'''<div class="need" id="m01"><h3>M01 · The scale slide: same circles, two designs <span class="pill">New need · slide 2 of Ch2</span></h3><p class="purpose">Slide 1 (M00-A) is the ladder. This slide makes it concrete: the campaign evaluation is a live national campaign we barely touched (holes cut in it, comparison only inside the circles); the feed experiment is 1,542 people we recruited in the same circles and randomized one by one. Proposed build: <b>click 1</b> blue India + 130M · <b>click 2</b> zoom, circles go green/red ("we only compare inside the circles") · <b>click 3</b> feed map + 1,542. Treatment colouring is real: district arms from the baseline balance file, Balrampur dropped as in the thesis (→ 39/40), cross-checked against the thesis map (79 of 80 agree, 1 unreadable).</p>
{sub('Whole-slide layouts.','The recommended layout (SA) is the frame; the detailed maps below can drop into its two halves.')}<div class="grid">{"".join(sl)}</div>
{sub('Campaign-evaluation map (left half / clicks 1–2).','A fixes "treatment looks like all of blue" with a zoom inset; D does it with a spotlight; C keeps the original look and relies on a sentence.')}<div class="grid">{"".join(mp)}</div>
{sub('Feed-experiment side (right half / click 3).','Dot positions and per-person arms are schematic: the feed microdata isn\'t in the files found, so dots are spread by baseline counts and rescaled to the real 804 / 738 split by campaign-district arm.')}<div class="grid">{"".join(fd)}</div>
</div>
'''
r=need('m00'); s=s[:r[1]]+blk+s[r[1]:]
open(p,'w',encoding='utf-8').write(s)
a=s.find('<section class="sec" id="ch2">'); b=s.find('</section>',a)
print(re.findall(r'<div class="need" id="(\w+)">',s[a:b]), len(s), s.rstrip()[-7:])
