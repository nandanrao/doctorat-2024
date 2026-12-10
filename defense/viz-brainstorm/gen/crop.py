import subprocess,re,sys,os,html
PDF='/home/nandan/Documents/doctorat/thesis/rao-thesis-2026.pdf'
OUT='/home/nandan/Documents/doctorat/defense/viz-brainstorm/paper'
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'preview')
DPI=110
def capline(page,q):
    x=subprocess.run(['pdftotext','-bbox-layout','-f',str(page),'-l',str(page),PDF,'-'],capture_output=True,text=True).stdout
    for m in re.finditer(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>',x,re.S):
        words=' '.join(html.unescape(w) for w in re.findall(r'>([^<]+)</word>',m.group(5)))
        if words.startswith('Table') and q in words: return float(m.group(2))
    raise SystemExit(f'no caption {q} p{page}')
def crop(name,page,q,g=17):
    y=capline(page,q)
    png=f'{T}/pg{page}'
    subprocess.run(['pdftoppm','-r',str(DPI),'-f',str(page),'-l',str(page),'-gray','-singlefile','-png',PDF,png],check=True)
    # row ink profile via magick: output each row's mean
    rows=subprocess.run(['magick',png+'.png','-negate','-scale','1x!','-depth','8','txt:-'],capture_output=True,text=True).stdout.splitlines()[1:]
    ink=[int(re.search(r'\((\d+)',r).group(1)) for r in rows]
    top=int(y*DPI/72)-6; gap=0; end=len(ink)-1; seen=0
    for i in range(top,len(ink)):
        if ink[i]>0: gap=0; seen+=1
        else:
            gap+=1
            if gap>=int(g*DPI/72) and i-top>int(60*DPI/72): end=i-gap+4; break
    subprocess.run(['magick',png+'.png','-crop',f'x{end-top}+0+{top}','+repage','-trim','-bordercolor','white','-border','8',f'{OUT}/{name}.png'],check=True)
    print(name, end-top)
def fig(name,src,w=900):
    src='/home/nandan/Documents/doctorat/thesis/chapters/'+src
    if src.endswith('.pdf'):
        subprocess.run(['pdftoppm','-r','150','-singlefile','-png',src,f'{T}/f'],check=True); src=f'{T}/f.png'
    subprocess.run(['magick',src,'-flatten','-trim','-resize',f'{w}x>','-bordercolor','white','-border','8',f'{OUT}/{name}.png'],check=True); print(name)
for a in [('t_costs',54,'Comparison of Survey Costs'),('t_countries',72,'Results from 24'),('t_mad_domain',49,'by Domain'),
          ('t_cost_corr',84,'District-level correlates'),('t_pairwise',86,'Pairwise correlations'),('t_district_bal',88,'District characteristics by exp'),
          ('t_bednet',97,'under bednet (during'),('t_ses',102,'heterogeneity by Household'),('t_incid',104,'monthly incidence rates (N'),
          ('t_recall',109,'Ad recall at endline'),('t_feed',112,'timely treatment seeking (individual'),('t_hh_pred',127,'Household-level predictors'),
          ('t_takeup',160,'Treatment Takeup'),('t_engage',160,'App Engagement'),('t_funnel',161,'Retention Funnel'),
          ('t_ols_ka',164,'Pooled: OLS - Endline - Knowledge',22),('t_ols_ca',165,'Pooled: OLS - Endline - Confidence',22),('t_ols_pr',166,'Pooled: OLS - Endline - Practices',22)]:
    crop(*a)
for a in [('f_mad_cost','01-survey-sampling/figures/mad_linear_acquisition_costs_strata and demo.png'),('f_mad_cat','01-survey-sampling/figures/MAD_categories.pdf'),
          ('f_mad_cmp','01-survey-sampling/figures/mad_grouped_meta_prolific_llm.pdf'),('f_mad_dom','01-survey-sampling/figures/mad_grouped_meta_prolific_llm_bydomain.pdf'),
          ('f_mad_w','01-survey-sampling/figures/MAD_weighted_unweighted.pdf'),
          ('f_timeline','02-malaria/figures/Timeline.pdf'),('f_clusters','02-malaria/figures/clusters_wb.pdf'),
          ('f_bymonth','02-malaria/figures/bednets_ols_bymonth.pdf'),('f_byworried','02-malaria/figures/bednets_ols_byworried.pdf'),
          ('f_incid','02-malaria/figures/incidence_dd_trends.pdf'),('f_bynet','02-malaria/figures/share_malaria_bynet.pdf'),('f_bynumnet','02-malaria/figures/share_malaria_bynumnet.pdf'),
          ('f_bb_design','03-bebbo/images/design-timeline.png'),('f_bb_toc','03-bebbo/images/bebbo-toc.png'),('f_bb_takeup','03-bebbo/plots/Treatment Takeup Baseline - Endline.png'),
          ('f_bb_know','03-bebbo/plots/pre_post/Pooled: Vaccine Knowledge.png'),('f_bb_conf','03-bebbo/plots/pre_post/Pooled: Parenting Confidence.png'),
          ('f_bb_breast','03-bebbo/plots/pre_post/Pooled: Breastfed.png'),('f_bb_pos','03-bebbo/plots/pre_post/Pooled: Positive Practices.png'),
          ('f_bb_coef1','03-bebbo/plots/Adjusted Coefficient Plot Knowledge and Attitudes.png'),('f_bb_coef2','03-bebbo/plots/Adjusted Coefficient Plot Practices.png')]:
    fig(*a)
