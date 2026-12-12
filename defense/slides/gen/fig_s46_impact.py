"""Slide 46 · Impact: who uses the methods. One page, one row per country or region.

Two square columns, one square per item, coloured by design (dark = feed experiment, light = survey):
  published   peer-reviewed articles whose methods say they recruited (or delivered ads) through Virtual Lab;
  in the works   signed engagements not (yet) in such an article (purchase orders 2021-2026, project folders).
Researchers / organisations: the articles' affiliations (most frequent first), then the engagements' clients; two
lines at most, then "+ n more". Footer: unsigned 2026 proposals.
Data: data/thesis/impact.yaml (status: not-in-thesis), 2026-12-12.
"""
from collections import Counter
import house
from house import Fig, T

D = house.load_yaml('thesis/impact.yaml')
papers, works, rows = D['papers'], D['works'], D['rows']
orgs_all = {o for p in papers for o in p['orgs']}
n_feed = sum(p['feed'] for p in papers)

f = Fig(1152, 560)
C_CTRY, C_TOPIC, C_PUB, C_WORK, C_ORG = 0, 130, 370, 545, 730
SQ, SG, ORG_W, LH, FS = 16, 4, 1152 - 730, 17, 15

new_orgs = {w['org'] for w in works} - orgs_all
f.text(0, 24, f'{len(papers)} peer-reviewed articles, 2021–2026, by researchers at {len(orgs_all)} organisations',
       size='head', weight='emph')
f.text(0, 48, f'{n_feed} of the articles rest on a feed experiment · in the works: {len(works)} more studies, '
       f'with {len(new_orgs)} further partners', size=16, color=T.mut)

HY = 88
for x, s in [(C_CTRY, 'country'), (C_TOPIC, 'behaviour'), (C_PUB, 'published articles'), (C_WORK, 'in the works'),
             (C_ORG, 'researchers and partners')]:
    f.text(x, HY, s, size=FS, color=T.mut)
f.line(0, HY + 10, 1152, HY + 10, color=T.rule, sw=1)


def squares(x, y, feeds):
    for k, fd in enumerate(sorted(feeds, reverse=True)):
        f.rect(x + k * (SQ + SG), y - 13, SQ, SQ, fill=T.tgt if fd else T.neu_tint, rx=2)


def org_lines(orgs, max_lines=2):
    for k in range(len(orgs), 0, -1):
        s = ', '.join(orgs[:k]) + (f' + {len(orgs) - k} more' if k < len(orgs) else '')
        ls = house.wrap(s, FS, ORG_W)
        if len(ls) <= max_lines:
            return ls
    return []


y = HY + 34
for r in rows:
    ps = [p for p in papers if p['country'] == r['country']]
    ws = [w for w in works if w['country'] == r['country']]
    f.text(C_CTRY, y, r.get('label', r['country']), size='label', weight='emph')
    f.text(C_TOPIC, y, r['topic'], size=FS)
    if ps:
        squares(C_PUB, y, [p['feed'] for p in ps])
    elif r.get('own'):
        f.rect(C_PUB, y - 13, SQ, SQ, fill=T.tgt, rx=2)
        f.text(C_PUB + SQ + 8, y, r['own'], size=FS, color=T.mut)
    squares(C_WORK, y, [w['design'] == 'feed' for w in ws])
    orgs = [o for o, _ in Counter(o for p in ps for o in p['orgs']).most_common()]
    orgs += [o for o in r.get('orgs', []) + [w['org'] for w in ws] if o not in orgs]
    orgs = list(dict.fromkeys(orgs))
    ls = org_lines(orgs)
    for i, ln in enumerate(ls):
        f.text(C_ORG, y + i * LH, ln, size=FS)
    y += max(1, len(ls)) * LH + 12

f.rect(0, 528, 14, 14, fill=T.tgt, rx=2)
f.text(20, 540, 'feed experiment', size=12, color=T.mut)
f.rect(130, 528, 14, 14, fill=T.neu_tint, rx=2)
f.text(150, 540, 'survey', size=12, color=T.mut)
f.save('s46-impact')
