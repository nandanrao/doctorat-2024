"""Slide 46 · Impact: who uses the methods. One page, one row per country.

Peer-reviewed articles whose methods say they recruited (or delivered ads) through Virtual Lab: one square per article,
dark = built on a feed experiment; the researchers' organisations from the papers' affiliations; and the state of
the feed experiment in that country. Rows below the rule are feed experiments in the field, unpublished, named by
country and topic only. Data: data/thesis/impact.yaml (status: not-in-thesis), checked in the full text 2026-12-12.
"""
from collections import Counter
import house
from house import Fig, T

D = house.load_yaml('thesis/impact.yaml')
papers, rows = D['papers'], D['countries']
orgs_all = {o for p in papers for o in p['orgs']}
n_feed = sum(p['feed'] for p in papers)

f = Fig(1152, 560)
C_CTRY, C_TOPIC, C_SQ, C_ORG, C_FEED = 0, 150, 400, 590, 1000
SQ, SG, ORG_W = 18, 5, 390

f.text(0, 26, f'{len(papers)} peer-reviewed articles, 2021–2026, that recruited with the method',
       size='head', weight='emph')
f.text(0, 52, f'researchers at {len(orgs_all)} organisations · {n_feed} of the articles rest on a feed experiment',
       size=16, color=T.mut)

HY = 96
for x, s in [(C_CTRY, 'country'), (C_TOPIC, 'behaviour'), (C_SQ, 'articles'), (C_ORG, 'researchers at'),
             (C_FEED, 'feed experiment')]:
    f.text(x, HY, s, size=15, color=T.mut)
f.line(0, HY + 10, 1152, HY + 10, color=T.rule, sw=1)


def chip(x, y, status):
    col = {'published': T.tgt, 'in the field': T.chp}.get(status)
    if col is None:
        f.text(x, y, '—', size=15, color=T.mut)
        return
    w = house.measure(status, 15) + 20
    f.rect(x, y - 16, w, 23, fill=col, rx=11)
    f.text(x + 10, y, status, size=15, color=T.white)


y = HY + 44
in_field_started = False
for r in rows:
    ps = sorted([p for p in papers if p['country'] == r['country']], key=lambda p: p['feed'])
    if not ps and 'own' not in r and not in_field_started:
        in_field_started = True
        f.line(0, y - 22, 1152, y - 22, color=T.rule, sw=1)
        f.text(C_CTRY, y + 2, 'In the field, not yet published', size=15, color=T.mut)
        y += 36
    f.text(C_CTRY, y, r['country'], size='label', weight='emph')
    f.text(C_TOPIC, y, r['topic'], size='label')
    if ps:
        for k, p in enumerate(ps):
            f.rect(C_SQ + k * (SQ + SG), y - 14, SQ, SQ, fill=T.tgt if p['feed'] else T.neu_tint, rx=2)
    elif 'own' in r:
        f.text(C_SQ, y, r['own'], size=15, color=T.mut)
    orgs = [o for o, _ in Counter(o for p in ps for o in p['orgs']).most_common()] or r.get('orgs', [])
    lines = house.wrap(', '.join(orgs), 15, ORG_W) if orgs else []
    for i, ln in enumerate(lines):
        f.text(C_ORG, y + i * 20, ln, size=15)
    chip(C_FEED, y, r['feed'])
    if r.get('note'):
        f.text(C_FEED, y + 24, r['note'], size=12, color=T.mut)
    y += max(1, len(lines)) * 20 + (26 if ps or 'own' in r else 14)

f.rect(0, 528, 14, 14, fill=T.tgt, rx=2)
f.text(20, 540, 'built on a feed experiment', size=12, color=T.mut)
f.rect(190, 528, 14, 14, fill=T.neu_tint, rx=2)
f.text(210, 540, 'survey', size=12, color=T.mut)
f.text(1152, 540, 'Methods text and affiliations, Europe PMC and OpenAlex full text, Dec 2026', size=12, color=T.mut,
       anchor='end')
f.save('s46-impact')
