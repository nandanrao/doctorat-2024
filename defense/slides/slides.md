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

<!-- _class: section p20 -->

# Opening

What external validity means here

---

<!-- _class: figure -->

## Survey outcomes

![](figs/s26-survey-outcomes.svg)

---

<!-- _class: table -->

## Survey outcomes: the table

<!-- table: survey_outcomes -->

---

<!-- _class: model -->

## The model

$$
y_{idz} \;=\; \alpha + \beta\, T_{dz} + \theta_z + \varepsilon_{idz}
$$

<div class="terms">

| | |
|--:|:--|
| $\beta$ | ITT: the district’s assignment, not seeing an ad |
| $T_{dz}$ | 1 if district $d$ is one of the 39 treated (of 79) |
| <span class="mut">Testing</span> | FDR (Benjamini–Hochberg) across outcomes |

</div>
