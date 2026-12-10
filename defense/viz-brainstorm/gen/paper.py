import re
p='index.html'; s=open(p,encoding='utf-8').read()
s=re.sub(r'<article class="card paper">.*?</article>\n?','',s,flags=re.S)
css='.card.paper{border:1px dashed var(--mut);background:var(--bg)}.card.paper figure{margin:0 0 10px}.card.paper img{width:100%;display:block;background:#fff;border:1px solid var(--rule);border-radius:3px}.card.paper figcaption{font-size:13px;color:var(--mut);margin-top:3px}.pill.pp{background:var(--mut)}\n'
if '.card.paper{' not in s: s=s.replace('</style>',css+'</style>',1)
M={
'f5':[(['f_mad_cost'],'Figure 2.4 · MAD for strata, socio-demographics and acquisition costs over time',48)],
'f6':[(['f_mad_cmp'],'Figure 2.6 · MAD comparison: Meta, Prolific, LLM samples',52),(['t_costs'],'Table 2.2 · Survey costs across sampling methods',54),(['f_mad_w'],'Figure B.10 (appendix) · Overall MAD over time, weighted and unweighted',63)],
'f7':[(['f_mad_dom'],'Figure 2.7 · MAD comparison by domain',53),(['t_mad_domain'],'Table 2.1 · MAD by domain (Meta)',49),(['f_mad_cat'],'Figure 2.5 · MAD for outcome domains over time',50)],
'f8':[(['t_countries'],'Table B.1 (appendix) · Results from 24 countries',72)],
'm1':[(['f_timeline'],'Figure B.2 · Study timeline',89)],
'm2':[(['f_clusters'],'Figure B.1 · Cluster-randomization of districts',86),(['t_district_bal'],'Table B.3 · District characteristics by experimental condition',88)],
'm3':[(['t_pairwise'],'Table B.2 · Pairwise correlations: malaria incidence, household characteristics, SES',86),(['t_hh_pred'],'Table N2 (appendix) · Household-level predictors of malaria incidence',127)],
'm4':[(['t_bednet'],'Table B.6 · Sleeping under bednet (during the campaign)',97),(['f_bymonth','f_byworried'],'Figure B.3 · Bednet-use effects by survey month and by malaria concern',97),(['t_ses'],'Table B.10 · Treatment-effect heterogeneity by household SES',102),(['f_bynet','f_bynumnet'],'Figure B.4 · Malaria-incidence effects by bednet ownership and coverage',100)],
'm5':[(['f_incid'],'Figure B.5 · Trends in malaria incidence, treated vs control',106),(['t_incid'],'Table B.11 · Malaria monthly incidence rates',104)],
'm6':[(['t_recall'],'Table B.12 · Ad recall at endline',109)],
'm8':[(['t_feed'],'Table B.13 · Feed experiment: bednet use and timely treatment seeking',112)],
'm9':[(['t_cost_corr'],'Table B.1 · District-level correlates of recruitment ad costs',84)],
'b1':[(['f_bb_design'],'Figure C3 · Study design',151),(['f_bb_toc'],'Figure B1 · Bebbo theory of change',147)],
'b2':[(['f_bb_takeup'],'Figure D4 · Days with a learning event',160),(['t_takeup'],'Table D9 · Treatment take-up',160),(['t_engage'],'Table D10 · App engagement (30 days)',160)],
'b3':[(['f_bb_know'],'Figure E5 · Knowledge and awareness, pre/post',165),(['f_bb_conf'],'Figure E6 · Confidence and attitudes, pre/post',166),(['f_bb_breast','f_bb_pos'],'Figure E7 · Practices, pre/post',167),(['t_ols_ka'],'Table E14 · OLS, knowledge and awareness',164),(['t_ols_ca'],'Table E15 · OLS, confidence and attitudes',165),(['t_ols_pr'],'Table E16 · OLS, practices',166),(['f_bb_coef1','f_bb_coef2'],'Figure 4.6.4 (appendix) · 2SLS coefficient plots',171)],
'b4':[(['t_funnel'],'Table D11 · App retention funnel (outside the study)',161)],
}
for gid,items in M.items():
    figs=''.join('<figure>'+''.join(f'<a href="paper/{i}.png" target="_blank"><img src="paper/{i}.png" alt="{c}" loading="lazy"></a>' for i in ims)+f'<figcaption>{c} · PDF p.{pg}</figcaption></figure>' for ims,c,pg in items)
    card=f'<article class="card paper"><h4><span class="pill pp">In the paper</span></h4>{figs}<p style="font-size:13px;color:var(--mut)">Click an image for full size.</p></article>\n'
    m=re.search(rf'<div class="need" id="{gid}">.*?<div class="grid">\n?',s,re.S); assert m,gid
    s=s[:m.end()]+card+s[m.end():]
# lock F4-A2
s=s.replace('<h4>A2 · The same grid, filled with real prices','<h4><span class="pill">Locked</span> A2 · The same grid, filled with real prices',1) if 'Locked</span> A2' not in s else s
open(p,'w',encoding='utf-8').write(s)
print(s.count('card paper'), 'Locked</span> A2' in s)
