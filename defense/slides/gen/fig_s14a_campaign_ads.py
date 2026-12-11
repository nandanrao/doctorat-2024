"""Slide 14a · Bite Ko Mat Lo Lite: six of the campaign's own ads, 3 x 2. Not data.
Images (embedded as-is, base64), cropped from the thesis's appendix figures (thesis/chapters/02-malaria/figures/):
  s14-ad-24hours, s14-ad-pregnant, s14-ad-temperature <- Women.jpg (persona sheet: women)
  s14-ad-bednet                                       <- Covid.jpg (COVID-period creatives)
  s14-ad-treated-timely, s14-ad-buri-nazar            <- TopPerforming.jpg (top-performing posts)
Sized for the right-hand column of a `cols` slide."""
import base64
import os

import house
from house import Fig, T

ASSETS = os.path.join(house.SLIDES, 'assets')
ADS = ['s14-ad-24hours', 's14-ad-treated-timely', 's14-ad-bednet',
       's14-ad-buri-nazar', 's14-ad-temperature', 's14-ad-pregnant']
S, G = 222, 12                               # tile side, gap (px)
f = Fig(w=3 * S + 2 * G, h=2 * S + G)
for i, name in enumerate(ADS):
    x, y = (i % 3) * (S + G), (i // 3) * (S + G)
    data = base64.b64encode(open(os.path.join(ASSETS, name + '.jpg'), 'rb').read()).decode()
    f.raw(f'<image x="{x}" y="{y}" width="{S}" height="{S}" preserveAspectRatio="xMidYMid slice" '
          f'href="data:image/jpeg;base64,{data}"/>')
    f.rect(x, y, S, S, stroke=T.rule, sw=1)
f.save('s14a-campaign-ads')
