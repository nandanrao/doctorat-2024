---
marp: true
theme: defense
paginate: true
math: mathjax
---

<!-- _class: title -->

# Representativity and Ecological Validity in Online Studies

PhD defense

<hr>

<p class="who">Nandan Rao</p>
<p class="where">Universitat Autònoma de Barcelona · Advisor: Caterina Calsamiglia</p>

---

<!-- _class: section -->
<!-- _style: "--p: 20%" -->

# Opening

What external validity means here

---

## Zoom into “natural”

![](figs/s03-zoom-into-natural-a.svg)

---

## Zoom into “natural”

![](figs/s03-zoom-into-natural-b.svg)

---

## Zoom into “natural”

![](figs/s03-zoom-into-natural-c.svg)

---

## Who used the app

![](figs/s39-who-used-the-app.svg)

---

## The model

$$
y_{idz} \;=\; \alpha + \beta\, T_{dz} + \theta_z + \varepsilon_{idz}
$$

<div class="terms">

| | |
|--:|:--|
| $\beta$ | ITT: the district’s assignment, not seeing an ad |
| $T_{dz}$ | 1 if district $d$ is one of the 39 treated (of 79) |
| $\theta_z$ | state fixed effects (3 states) |
| $\varepsilon_{idz}$ | clustered by district (79 clusters) |
| <span class="mut">Estimator</span> | OLS; linear probability for 0/1 outcomes |
| <span class="mut">SES split</span> | <span class="hi">High</span> / <span class="lo">Low</span>: median split of a PCA index (post hoc) |
| <span class="mut">Testing</span> | FDR (Benjamini–Hochberg) across outcomes |

</div>

---

## Survey outcomes

![](figs/s26-survey-outcomes.svg)

---

## Survey outcomes: the table

<table class="reg">
<tr><th>Outcome</th><th>All</th><th class="hi">High SES</th><th class="lo">Low SES</th><th>T × High SES</th><th>Control mean</th></tr>
<tr><td colspan="6" class="sec">During the campaign · panel (Sep 2020 – Jan 2021)</td></tr>
<tr><td class="out"><b>Bednet use</b><small>share of HH members</small></td><td>0.025<small>(0.017)</small></td><td><span class="s">0.067<sup>***</sup></span><small>(0.024)</small></td><td>−0.016<small>(0.019)</small></td><td><span class="s">+0.084</span><small>p<sub>FDR</sub> = 0.006</small></td><td class="ctl">0.661<small>N = 3,900</small></td></tr>
<tr><td class="out"><b>Fever</b><small>any HH member</small></td><td>0.007<small>(0.017)</small></td><td>0.003<small>(0.020)</small></td><td>0.011<small>(0.022)</small></td><td>−0.006<small>p<sub>FDR</sub> = 0.820</small></td><td class="ctl">0.202<small>N = 5,158</small></td></tr>
<tr class="rule"><td colspan="6" class="sec">After the campaign · cross-section (Jan – Mar 2021)</td></tr>
<tr><td class="out"><b>Malaria</b><small>share of HH members</small></td><td>−0.002<small>(0.003)</small></td><td><span class="s">−0.009<sup>**</sup></span><small>(0.004)</small></td><td>0.005<small>(0.005)</small></td><td><span class="s">−0.014</span><small>p<sub>FDR</sub> = 0.022</small></td><td class="ctl">0.016<small>N = 3,052</small></td></tr>
<tr><td class="out"><b>Net retreated</b><small>any bednet</small></td><td>0.051<sup>*</sup><small>(0.027)</small></td><td><span class="s">0.082<sup>**</sup></span><small>(0.036)</small></td><td>0.021<small>(0.035)</small></td><td>+0.062<small>p<sub>FDR</sub> = 0.249</small></td><td class="ctl">0.409<small>N = 2,017</small></td></tr>
</table>

<p class="note">ITT · OLS (LPM) · state FE · SE clustered by district (79) · SES: median split of a PCA index, post hoc · FDR across the eight subgroup estimates and four interactions · * p &lt; 0.1, ** p &lt; 0.05, *** p &lt; 0.01</p>

---

<!-- _class: standout -->

# Thank you
