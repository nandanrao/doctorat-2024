"""Slide 46 · Future: the feed experiment, replicated (card s2 · B · The feed experiment, replicated).
No data. Source: thesis 04-conclusion.tex §Future Research ("Reusable frameworks for evaluating ad
campaigns"): since the malaria study, the same feed-experiment methodology has been applied to vaccine
hesitancy in Nigeria, sexual and reproductive health in Kenya, early-childhood nutrition in Indonesia, and
vaping and smoking among teenagers in the United States. The thesis reports no results for the four, so none
are shown. India = Ch3, Mar–Apr 2021 (02-malaria/body.tex l. 42)."""
from house import Fig, T

ROWS = [('India', 'malaria prevention', 'in the thesis'),
        ('Nigeria', 'vaccine hesitancy', 'run since'),
        ('Kenya', 'sexual and reproductive health', 'run since'),
        ('Indonesia', 'early-childhood nutrition', 'run since'),
        ('United States', 'teen vaping and smoking', 'run since')]

f = Fig(grid=1.2)
Y0, P, RH = 4, 62, 52
for i, (country, topic, status) in enumerate(ROWS):
    y = Y0 + i * P
    first = i == 0
    f.rect(10, y, 940, RH, fill=T.ink if first else T.neu_tint, rx=6)
    fg = T.white if first else T.ink
    f.text(30, y + 35, country, size='label', weight='emph', color=fg)
    f.text(250, y + 35, topic, size='label', color=fg)
    f.text(930, y + 34, status, size='tick', color=T.white if first else T.mut, anchor='end')

f.text(10, Y0 + 5 * P + 50, 'Real ads in real feeds; outcomes measured through a channel', size='label')
f.text(10, Y0 + 5 * P + 84, 'unconnected to the advertiser.', size='label')
f.text(10, Y0 + 5 * P + 126, 'Next: a reusable framework that development and policy institutions can adopt.',
       size='tick', color=T.mut)
f.save('s46-future-the-feed-experiment-replicated')
