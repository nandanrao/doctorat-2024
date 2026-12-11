---
marp: true
theme: defense
paginate: true
math: mathjax
title: Representativity and Ecological Validity in Online Studies
---

<!-- _class: title -->

# Representativity and Ecological Validity in Online Studies

PhD defense · December, 2026

<hr>

<p class="who">Nandan Rao</p>
<p class="where">Universitat Autònoma de Barcelona · Advisor: Caterina Calsamiglia · Tutor: Francesc Trillas</p>

---

<!-- _class: text -->

## Outline

- Opening: what external validity means here
- Survey sampling with ads
- Malaria: a Facebook campaign
- Bebbo: a parenting app
- Synthesis

---

<!-- _class: section -->

# Introduction

External Validity and Representativity

---

<!-- _class: text -->

## Overview

- **Randomized control trials:** Economists like 'em.
- Historically, the field focused more on **internal validity** compared to **external validity** [TODO: add references deaton / heckman / manski]
- This thesis focuses on external validity, specifically in **online studies**.
- Order:
  - General framework for external validity.
  - Optimizing representativity in online recruitment
  - Two field experiments with high-ecological validity, and their results for Malaria prevention.
  - One field experiment for app usage


<!--
Placeholder. The opening hook is the user's call (defense/README.md §2).
-->

---

<!-- _class: figure -->

## External Validity and Experiment types

![](figs/s01-what-external-validity-means-here.svg)

<p class="note">Campbell, D. T. &amp; Stanley, J. C. (1963). Experimental and Quasi-Experimental Designs for Research. Rand McNally. · Neyman, J. (1934). On the two different aspects of the representative method. JRSS 97, 558–625. · Schmuckler, M. A. (2001). What is ecological validity? A dimensional analysis. Infancy 2, 419–436. · Harrison, G. W. &amp; List, J. A. (2004). Field experiments. JEL 42, 1009–1055.</p>

<!--
It answers "where do your terms come from?" on the slide itself. Campbell & Stanley split external validity into populations, settings, treatments and measures. Representativity is the population dimension (Neyman). Ecological validity is the other three, which are Schmuckler's setting, stimulus and response.

Source: 00-introduction.tex §Defining External Validity, ¶1.
-->

---

<!-- _class: figure -->

## The Harrison–List ladder

![](figs/s02-the-harrison-list-ladder.svg)

<!--
Harrison & List define each rung as the previous one plus one thing (2004, p. 1014). Rows in our wording: an intentional subject pool (artefactual); natural context, partial at framed (real commodity, task or information set) and full at natural (the real setting); and subjects unaware (natural). Their term "nonstandard subject pool" is deliberately not used. An intentional pool is not necessarily representative: representativity sits underneath as a separate question, which is Ch2.

The labels stay within Harrison–List and do not mix in Schmuckler. The feed experiment's partial awareness comes up on the next slide.

Source: 00-introduction.tex, Harrison–List paragraph.
-->

---

<!-- _class: section -->

# Survey sampling with ads

Chapter 2 · representativity

---

<!-- _class: model -->

## Why are we collecting samples?

<p class="claim">The sample (<em>source</em>) is a means to infer about<br>the population we care about (<em>target</em>).</p>

$$
\mathbb{E}\big[(\hat\theta_S - \theta_T)^2\big]
\;=\; \underbrace{\big(\mathbb{E}[\hat\theta_S] - \theta_T\big)^2}_{\class{hi}{\text{bias}^2}}
\;+\; \underbrace{\mathbb{V}[\hat\theta_S]}_{\text{variance}}
$$

<!--
Terms from transfer learning and domain adaptation. The source is where we run the study: the sample, the experiment. The target is the population whose effect we want to predict. What we care about is the error of our prediction in the target, and that decomposes into bias and variance.

External validity is about both. But variance is well understood: the statistical tools that come with running an experiment and estimating an effect (sample size, power, standard errors) manage it. Bias is not: nothing in the standard toolkit measures the gap between source and target. Its two parts map onto the decomposition on the earlier slides: who is sampled (representativity, Ch2) and the setting, stimulus and response (ecological validity, Ch3 and Ch4).

Framing added for the defense; the thesis introduction does not use the domain-adaptation vocabulary. No numbers on this slide.
-->

---

<!-- _class: model -->

## Weighting removes bias

<p class="lead">the outcome is a weighted mean over strata h of the variables that matter</p>

$$
\bar y_w \;=\; \sum_h W_h\, \bar y_h
$$

<div class="pair">
<div>

<p class="head">Assume</p>
<p class="sub">we know the variables that matter, and condition on them</p>

$$
\mathbb{E}_S[\,y \mid h\,] \;=\; \mathbb{E}_T[\,y \mid h\,]
$$

</div>
<div>

<p class="head">Then</p>
<p class="sub">the weighted sample is unbiased for the target</p>

$$
\mathbb{E}[\bar y_w] \;=\; \sum_h W_h\, \mu_h \;=\; \mu_T
$$

</div>
</div>

<p class="note">W<sub>h</sub> target-population share of stratum h · μ<sub>h</sub> target mean in h · bars are sample means</p>

<!--
We assume the estimate is a weighted mean. The purpose of weighting: there are some variables that matter, and if we condition on them, the sample's bias goes away. Within a stratum, respondents in our sample look like people in the target, so reweighting the strata to their target shares makes the sample mean unbiased for the target mean.

The condition is knowing which variables matter. Weighting cannot remove bias along a variable we did not condition on. It also needs every stratum to have respondents (n_h > 0).

With bias handled by weighting, what is left is variance: the next slide.

Source: 01-survey-sampling/body.tex 79, 104-109 (reweighting to remove sample bias; poststratification weights).
-->

---

<!-- _class: model compact -->

## The Setup


$$
\mathbb{V}[\bar y] \;=\; \sum_h \frac{W_h^2\,\sigma_h^2}{n_h}
$$

<p class="defs">W<sub>h</sub> population share · σ<sub>h</sub> outcome spread in stratum h · <span class="hi">p<sub>h</sub></span> price per respondent, set by the platform</p>

<div class="pair">
<div>

<p class="head">Unconstrained</p>
<p class="sub">every respondent costs the same</p>

$$
\begin{aligned}
&\min_n \; \sum_h \frac{W_h^2\sigma_h^2}{n_h} \\[38pt]
&\Longrightarrow\;\; n_h \propto W_h\,\sigma_h
\end{aligned}
$$

</div>
<div>

<p class="head">Budget constrained</p>
<p class="sub">respondents cost different amounts</p>

$$
\begin{aligned}
&\min_n \; \sum_h \frac{W_h^2\sigma_h^2}{n_h} \\[2pt]
&\text{s.t.} \;\; \sum_h \class{hi}{p_h}\, n_h \le B \\[4pt]
&\Longrightarrow\;\; n_h \propto \frac{W_h\,\sigma_h}{\sqrt{\class{hi}{p_h}}}
\end{aligned}
$$

</div>
</div>


<p class="refs">Neyman, J. (1934). On the two different aspects of the representative method. JRSS 97, 558–625. · Cochran, W. G. (1977). Sampling Techniques, 3rd ed. Wiley.</p>

<!--
The objective is identical; the only difference is the constraint. Neyman fixes the number of respondents. With a budget, the price p (terracotta) enters, and the answer is Cochran's textbook optimum allocation. Both are known results: the slide sets up what is new (next).

The sample cap Σ n_h ≤ N_d from the chapter is left off the slide (backup): when it binds instead of the budget, price drops out and the answer is Neyman again.

Source: 01-survey-sampling/body.tex 206–245.
-->

---

<!-- _class: figure -->

## Toy example

![build](figs/s05-toy-example-{a,b}.svg)

<!--
With equal weights and equal σ, the whole problem is: minimize 1/n₁ + 1/n₂ subject to n₁ + 9n₂ = 1,200. Prices chosen so √p is whole (1 and 3). The three familiar plans first: split the people (0.150), split the dollars (0.150), quota sampling, which fills the cheap group first and leaves the expensive group 422 short (0.134). The cost-aware plan last: 300 | 100 people, $300 | $900, variance 0.120, 20% below the naive splits.

Suggested speech: "Here is the whole problem: minimize one over n-one plus one over n-two, given that the second group costs nine times more. Split the people and you spend 90% of the money on them. Split the money and you hear from nine cheap people for every expensive one. A quota lands wherever the quota happens to put it. The square root gives three to one in people, one to three in money, and the lowest variance."

Source: closed form; illustrative prices, σ and budget.
-->

---

## Dynamic pricing

<div class="cols">
<div class="narrow">

<ul class="pts">
<li>In ad-based recruiting, we don't know a segment's price until its ads are running</li>
<li>The price changes over time</li>
<li>So we continually update our estimate of the price</li>
</ul>

<p class="lead">people per dollar in stratum h</p>

$$
\lambda_h \sim \mathrm{Gamma}(\kappa,\beta)
$$

<p class="lead">respondents after spending B<sub>h</sub></p>

$$
n_h \sim \mathrm{Poisson}(\lambda_h B_h)
$$

<p class="lead">posterior estimate of the price</p>

$$
\class{hi}{\hat p_h} = \frac{B_h+\beta}{n_h+\kappa}
$$

<p class="small">dollars spent over people found, plus a small prior <span class="mut">(κ = ½, β = $1)</span></p>

</div>
<div>

![](figs/s06-price-as-a-posterior.svg)

</div>
</div>

<!--
Right: two simulated strata matching the toy example ($1 and $9), $10 a round for 20 rounds. Both start at the $2 prior; the cheap one locks on within a few rounds, the expensive one takes longer and its band stays wider. That gap is the reason to re-estimate every round instead of guessing prices up front.

Suggested speech: "We don't know the prices, so we treat them as unknowns. The estimate is what you would guess anyway, money spent over people found, with a small prior so a stratum with no recruits yet does not get an infinite price."

Source: 01-survey-sampling/body.tex 268–275; prior κ = 0.5, prior price $2 from adopt/budget.py estimate_price; curves simulated (Poisson draws, fixed seeds).
-->

---

<!-- _class: figure -->

## The loop, every 2 hours

![](figs/s07-the-loop-every-2-hours.svg)

<!--
Four steps, read clockwise; the maths in each box stands in for the paper's pseudocode. Read B_h and n_h, spend and completes so far per stratum. Estimate each price, p̂_h = (B_h + β)/(n_h + κ), as on the dynamic-pricing slide. Re-solve n*_h ∝ W_h σ_h/√p̂_h on the money left. Push p̂_h (n*_h − n_h)⁺ to each ad set: the cost of the respondents still missing, zero for strata already above their share. Step 3 is the textbook formula, applied to the remaining budget with the respondents already recruited counted in (strata already above their share get nothing new). Terracotta is the platform.

Suggested speech: "Every two hours the system reads what was spent and who answered, updates its price estimate for each stratum, re-solves the allocation for the money that is left, and pushes new budgets to Meta. Nobody touches it."

OPEN QUESTION: production runs every 2 hours; the thesis text says every four hours (body.tex 364).

Source: adopt/budget.py get_budget_lookup.
-->

---

<!-- _class: table -->

## The benchmarks, and the samples compared to them

<style scoped>
table.reg.src { font-size: var(--fs-small); line-height: 1.3; margin-top: 4px; }
table.reg.src th { text-align: left; font-size: var(--fs-small); padding: 10px 12px 10px; }
table.reg.src th.num, table.reg.src td.num { text-align: right; white-space: nowrap; }
table.reg.src td { text-align: left; padding: 12px 12px 11px; }
table.reg.src th:first-child, table.reg.src td:first-child { padding-left: 0; }
table.reg.src td small { font-size: var(--fs-note); margin-top: 2px; }
table.reg.src td.out b { font-size: var(--fs-small); }
table.reg.src td.sec { font-size: var(--fs-note); padding: 18px 0 0; letter-spacing: 0.02em; }
table.reg.src tr.rule td.sec { padding-top: 18px; }
table.reg.src td.out { width: 180px; }
table.reg.src td.who { width: 330px; }
table.reg.src tr.ours td.out b, table.reg.src tr.ours td.num b { color: var(--chp); }
section.table p.note { margin-top: 12px; font-size: var(--fs-note); }
</style>

<table class="reg src">
<tr><th>Source</th><th>Who / how</th><th>What it covers · how recruited</th><th class="num">n</th><th class="num">Fielded</th></tr>
<tr><td colspan="5" class="sec">Benchmarks · the truth · official survey weights, US adults 18+</td></tr>
<tr><td class="out"><b>GSS</b><small>General Social Survey</small></td><td class="who">NORC at the University of Chicago</td><td>Attitudes, trust, institutions, health, voting<small>11 items · 4 more from 2022 (not asked in 2024)</small></td><td class="num"><b>3,309</b><small>2022: 4,149</small></td><td class="num">2024<small>+ 2022</small></td></tr>
<tr><td class="out"><b>CPS</b><small>Current Population Survey</small></td><td class="who">Census Bureau + BLS<small>basic monthly</small></td><td>Business ownership, class of worker, school<small>3 socioeconomic items</small></td><td class="num"><b>≈ 90,000</b><small>persons</small></td><td class="num">Apr 2024</td></tr>
<tr><td class="out"><b>Pew ATP</b><small>American Trends Panel</small></td><td class="who">Pew Research Center<small>probability-based panel</small></td><td>Privacy: company data use<small>TikTok ban</small></td><td class="num"><b>5,101</b><small>TikTok: 3,576</small></td><td class="num">May 2023<small>TikTok: Mar 2023</small></td></tr>
<tr class="rule"><td colspan="5" class="sec">Samples · compared to it</td></tr>
<tr class="ours"><td class="out"><b>Meta</b><small>ours</small></td><td class="who">Facebook + Instagram ads → Messenger bot<small>$5 Amazon gift card · English and Spanish</small></td><td>72 cells: gender × age × educ. × settlement<small>2020 Census targets · budgets set by the loop</small></td><td class="num"><b>1,447</b><small>after cleaning</small></td><td class="num">May–Jun 2024</td></tr>
<tr><td class="out"><b>Prolific</b><small>online panel</small></td><td class="who">Prolific participants</td><td>Quotas: age, gender, race (2020 Census)<small>nothing else at recruitment</small></td><td class="num"><b>1,197</b></td><td class="num">Jun–Jul 2025</td></tr>
<tr><td class="out"><b>LLM twins</b><small>Twin-2K-500</small></td><td class="who">Toubia et al. (2025), <i>Marketing Science</i><small>twins of ~2,000 people, from 500+ answers each</small></td><td>Matched to Prolific's demographics<small>a similar number, all synthetic</small></td><td class="num"><b>1,198</b></td><td class="num">synthetic</td></tr>
</table>

<p class="note">All three samples answer the same 20 outcomes in 7 domains and are post-stratified the same way (age, gender, education, settlement, income, race, ethnicity, marital status)</p>

<!--
Say: "Two roles. The benchmarks are the truth: three probability surveys with their official weights. The samples are what we compare to them: our Meta sample, a Prolific sample, and LLM digital twins. Same 20 outcomes, same post-stratification, so the only difference is how the people were found."

OPEN QUESTION: numbers marked are not in the thesis text (from defense/data/sample_sizes.md): GSS 2024 n ≈ 3,309; GSS 2022 n = 4,149; CPS April 2024 n ≈ 90,000 persons; Pew ATP May 2023 n = 5,101 (privacy); Pew ATP March 2023 n = 3,576 (TikTok); LLM twins n = 1,198. Keep, or drop?

Sources: thesis/chapters/01-survey-sampling/body.tex lines 374–382 (Meta sample, benchmarks), 512–516 (Prolific, twins); defense/data/sample_sizes.md (the n not in the thesis).
-->

---


<!-- _class: model -->

<style scoped>
div.defs { text-align: center; color: var(--mut); font-size: var(--fs-defs); margin: 0 0 30px; }
div.defs p { margin: 0; }
div.defs mjx-container { color: var(--ink); }
div.outcomes { display: grid; grid-template-columns: repeat(4, 1fr); gap: 22px 32px; text-align: left; }
div.outcomes > div { border-top: 1px solid var(--rule); padding-top: 8px; font-size: var(--fs-note); line-height: 1.45;
  color: var(--ink); }
div.outcomes b { display: block; font-size: var(--fs-small); margin-bottom: 2px; }
div.outcomes i { font-style: normal; color: var(--mut); }
div.outcomes div.total { border-top: 2px solid var(--ink); }
div.outcomes div.total b { font-family: var(--serif); font-size: var(--fs-body); }
</style>

## The Measuring Stick

$$
\text{MAD} \;=\; \frac{1}{C} \sum_{c=1}^{C} \big|\, \bar z_c - z_c \,\big|
$$

<div class="defs">

$\bar z_c$: the sample's share in answer category $c$ · $z_c$: the benchmark's share · $c$ runs over every answer category of the 20 outcomes

</div>

<div class="outcomes">
<div><b>Socioeconomic status</b>household business<br>enrolled in school<br>any work last week <i>· CPS</i></div>
<div><b>Social attitudes</b>family life and women's full-time work<br>affirmative action<br>immigrants and jobs <i>· GSS</i></div>
<div><b>Internet use</b>web hours per week<br>health information online <i>· GSS</i></div>
<div><b>Privacy</b>concern about company data use<br>support for a TikTok ban <i>· Pew</i></div>
<div><b>Trust</b>interpersonal trust<br>confidence in major companies<br>confidence in the press <i>· GSS</i></div>
<div><b>Life satisfaction</b>self-rated health · poorer service<br>financial satisfaction<br>layoff likely in 12 months <i>· GSS</i></div>
<div><b>Past voting</b>voted in 2020<br>2020 vote choice<br>hypothetical 2020 choice <i>· GSS</i></div>
<div class="total"><b>20 outcomes</b>in 7 domains: the same items, the same weighting, for Meta, Prolific and the twins</div>
</div>

<!--
The definition behind every MAD number in this chapter (thesis eq. 1). Each categorical item becomes one 0/1 indicator per answer category ("Don't know" and missing dropped), so C counts categories, not questions: a three-option item contributes three terms. The one exception is internet minutes per day, kept continuous but min–max normalised to [0, 1]. MAD is then in percentage points: 6.1 means the sample's shares are off by 6.1 points on average.

Pew uses it too (Mercer et al. 2017), which is why it is the standard yardstick here.

Sources: 01-survey-sampling/body.tex 410–418 (definition, coding); appendix 751–954 (the 20 outcomes, their domains and benchmark sources).
-->

---

<!-- _class: figure -->

## US design: 72 cells, real prices

![](figs/s08-us-design-72-cells-real-prices.svg)

<!--
Realized ad cost per respondent in each of the 72 cells: ad spend over respondents, both US waves pooled (raw counts, before the outlier cleaning that takes 1,534 to 1,447). Darker is more expensive; outlined cells are the extremes. Older and lower-education men are dark, young mid-education cells are pale. A 20× spread inside one study.

OPEN QUESTION: the thesis says $0.70–$20, average $6.30; this data gives $0.90–$19.42, average $5.95 (raw 1,534 vs cleaned 1,447?).

Source: vlab API, pulled 2026-12-10 → data/derived/ch1_cell_costs.csv.
-->

---

<!-- _class: figure -->

## How close did we get?

![](figs/s09-how-close-did-we-get.svg)

<!--
The same 72 cells, in the same places, as the previous slide: flip back and forth. There each cell was coloured by its price; here by how far the respondents we got are from the ideal number given that price. In each cell: the ideal (top), what we got (bold), and the difference (bottom). Darker = further off.

The ideal is the cost-aware closed form n_h* ∝ W_h/√p_h (equal σ), using that cell's realized price (ad cost + $5 incentive, as the optimizer priced it) and the same budget; rounded to whole respondents. 70 of 72 cells land within 5 respondents of it. The realized allocation's variance is 1.1% above the optimum's; an allocation that ignores price is 2.6% above.

Caveat for the committee: realized prices are partly a result of the allocation (cost rises as a cell is pushed), so this is a consistency check, not an independent benchmark.

FLAG: "70 of 72 cells within 5 respondents" and the variance figures are not in the thesis text.

Source: survey-sampling-with-ads/us-production/optimum_vs_actual.py → data/derived/ch1_optimum_vs_actual.csv; grid shared with slide 8 (gen/ch1grid.py).
-->
---


<!-- _class: figure -->

## Meta vs Prolific vs LLM twins

![](figs/s11-meta-vs-prolific-vs-llm-twins.svg)

<!--
Cost per question on a log x-axis against MAD. Meta sits between cheap-but-worse Prolific and the GSS benchmark. LLM twins are drawn in the margin because the thesis gives no cost for them. Accuracy and cost on one slide: the trade-off the chapter argues.

Note: Prolific costs $0.10 per question in the text and $0.095 in the cost table.

Source: 01-survey-sampling/body.tex §Comparison and the cost table → data/thesis/ch1_comparison.yaml.
-->

---



<!-- _class: figure -->

## MAD by domain

![](figs/s12-by-domain.svg)

<!--
MAD by domain for Meta, Prolific and LLM digital twins (thesis Figure 2.7, grouped bars as in the paper, in percentage points). Meta is lowest or near-lowest in most domains; twins do well only on socioeconomic status, where employment status was built into the personas.

Source: 01-survey-sampling/body.tex 529, Figure 2.7 → data/thesis/ch1_by_domain.yaml.
-->

---


<!-- _class: figure -->

## MAD falls as we recruit

![](figs/s10-mad-falls-as-we-recruit.svg)

<p class="note"><b>Stratification variables</b> (the 72 cells): gender, age, education, settlement type · <b>Other demographics</b>, not stratified on: income, race, country of birth, marital status · both unweighted · <b>Outcomes</b>: the 20 survey outcomes, weighted by raking on both sets</p>

<!--
Combines the paper's Figure 2.4 (stratification and other demographic variables) and Figure B.10 (outcome MAD, weighted and unweighted) on one axis, in percentage points. The outcome line is the result, so it is the heaviest; the stratification line is labelled as what it is, a check that targeting worked.

Talking line: MAD includes both bias and sampling variance, and we are working on decomposing the two; as an overall rule it keeps falling as we recruit. Unlike a fixed panel, online recruitment can keep going to whatever sample size is needed.

OPEN QUESTION: the stratification line is slate (reads as "targeting worked"); proposed grey.

Source: thesis Fig. B.10 (vector paths) and Fig. 2.4 (digitized, ±0.05 pp) → data/derived/ch1_mad_*.csv.
-->

---


<!-- _class: figure -->

## What a respondent costs, 44 studies

![](figs/s13-what-a-respondent-costs-44-studies.svg)

<!--
Per-study ad cost per newly recruited respondent (studies with 200+ new respondents). Median $1.05; our US validation study, at $6.30, sits in the expensive tail because of the tight 72-cell stratification in a high-cost market. Pre-empts "is $6.30 typical?".

Advertising only. vlab.digital's own rule: never present this as a price.

Source: vlab.digital scripts/data/ad-cost.json, CLAIMS.md C-091 (read-only production DB) → data/derived/vlab_ad_cost.json.
-->

---

<!-- _class: text -->

## Future work

- Learn the stratification variables live, instead of fixing them up front.
- Learning price as a function of spend.
- Identity verification without Meta.


---

<!-- _class: section -->

# Facebook Ads vs. Malaria

Chapter 3 · natural experiments to maximize ecological validity

---

<!-- _class: text -->

## Malaria in India

<div class="stats">
<div><b>4.1 M</b><span>estimated cases in 2020</span></div>
<div><b>7,300</b><span>deaths in 2020</span></div>
<div><b>1 in 22</b><span>cases officially recorded</span></div>
<div><b>11 days</b><span>of work or school lost per episode</span></div>
</div>

<p class="lead">Bed nets are cheap, they cost $1.5–5, most people have them already. Now how do we get people to actually use them? </p>

<p class="sub">What preventing one case costs by other routes</p>

<div class="stats small">
<div><b>$2.62</b><span>larviciding: killing mosquito larvae in standing water</span></div>
<div><b>$5.85</b><span>bed nets, against no net</span></div>
<div><b>$0.86–22.46</b><span>preventive malaria treatment for infants</span></div>
<div><b>$121.50</b><span>seasonal chemoprevention: monthly antimalarials for children</span></div>
</div>

<p class="note">WHO World Malaria Report 2021 · days lost: Singh et al. (2019) · cost per case averted, 2018 USD: Conteh et al. (2021), Value in Health</p>

<!--
Set the stakes before the ads. Malaria has fallen a lot in India (19.9 cases per 1,000 at risk in 2000, 3.2 in 2020), but 93% of the population lives in at-risk areas, and it hits the poorer and rural hardest. Most cases are never recorded: about 186,000 of an estimated 4.1 million.

The bottom row sets up the end of the chapter: those are the costs to beat. We come back to them on the cost-effectiveness slide.

OPEN QUESTION: the four cost-per-case numbers (Conteh et al. 2021) are as transcribed for the brainstorm; not yet re-checked against the paper (same as on the cost-effectiveness slide). The one-line glosses of larviciding, infant preventive treatment and seasonal chemoprevention are mine.

Sources: 02-malaria/body.tex 77 (burden; WHO World Malaria Report 2021; 11 days: Singh et al. 2019), 95 footnote (net cost $1.5–5); data/thesis/cost_effectiveness.yaml (Conteh et al. 2021).
-->

---

<!-- _class: text -->

## Bite Ko Mat Lo Lite

<div class="cols">
<div class="narrow">

<p class="lead">"Don't take the bite lightly"</p>

<ul class="pts">
<li>Malaria No More, on Facebook and Instagram, with ad credits from Facebook</li>
<li>Aug 2020 – Jan 2021, in 22 states: 86% of India's population</li>
<li>Two asks: sleep under a bed net, and get tested early for fever</li>
<li>Ads tailored to six personas, by age, gender and urban or rural</li>
</ul>

<p class="claim">Do ads like these change what people do?</p>

</div>
<div>

![](figs/s14a-campaign-ads.svg)

</div>
</div>

<!--
Six of the campaign's own ads. Top: "24 hours: that's all you have to save your family from malaria"; "Getting them treated timely is as important as making them sleep on time"; "Maintain social distancing from mosquitoes and chill inside a bed net" (a COVID-era ad). Bottom: "Buri nazar se toh bacha loge, par malaria se?" ("You'll protect them from the evil eye, but from malaria?"); "When seasons change, keep a check on your temperature"; "For the sake of your child's safety, get tested within 24 hours of high fever".

The evaluation team had no role in designing or running the campaign. Next: how we tested whether it worked.

Sources: 02-malaria/body.tex 89-99 (the campaign), appendix figures Women, Covid, TopPerforming (the ads).
-->

---

<!-- _class: figure -->

## Two natural field experiments

![](figs/s15-two-designs-back-to-the-ladder.svg)

<!--
Reuse the opening zoom exactly as the committee saw it, now as the map of this chapter. Say: "Two natural field experiments. In one the platform decides who is treated; in the other we do."

Coming straight from Ch2, the committee is primed for "who is in the sample"; this slide turns that into "who is treated".

Source: slide 3 (fig_s03 build c).
-->

---

<!-- _class: figure -->

## Recruitment map

![build](figs/s16-campaign-evaluation-three-clicks-{a,b,c}.svg)

<!--
Click 1: India, the 22 campaign states, 130M reached; the control circles already show as holes. Click 2: zoom to the three study states, where the holes cut out of the campaign are visible. Click 3: the campaign outside the circles fades; treated circles keep it (solid), control circles are hollow. Say "this is not the study" at click 3: we compare only inside the circles.

Source: circles cities.csv (399 circles, real lat/lng/radius); arm per district from individual-for-balance.csv (Balrampur dropped → 39/40); Esri India outline (illustrative); 130M, 22 states, 3.6: thesis ch2 → data/derived/mnm_*.
-->

---

<!-- _class: figure -->

## Survey recruitment

![](figs/s19-the-survey-and-where-we-ran-it.svg)

<!--
What people saw, where they answered, where we looked. 79 districts; 8,253 people recruited in two samples: 5,201 longitudinal (recruited at baseline, before or at the start of the campaign) and 3,052 cross-sectional (recruited one to three months after it ended). Ad cost, if asked: about $0.85 per completed survey (thesis, district balance paragraph). The recruitment ad comes from a neutral survey page, not from Malaria No More.

OPEN QUESTIONS: the screenshot shows the page "Virtual Lab"; the thesis says "Global Insights". The ad offers ₹300 of credit (≈ $4); the thesis text says $2.60–3.60.

Source: 02-malaria/figures (ad-mobile-credit-screenshot, payment-trimmed.gif); map redrawn from data/derived/mnm_circles.csv; numbers data/thesis/ch2_design.yaml.
-->

---

<!-- _class: figure -->

## Dwelling type as a risk proxy

![](figs/s20-dwelling-type-as-a-risk-proxy.svg)

<!--
The baseline survey (Jul–Aug 2020). One cheap chatbot question, three answers. In every group of districts, households in non-solid homes (mud, tin, straw) report the most malaria in the last 2 weeks: 4.8% in the most malaria-prone quarter of districts, against 0.5–0.6% for solid homes in the least prone quarter, about 8×. Hence the lever: one question we can ask at recruitment, which tracks risk.

FLAG: these rates are not in the thesis. They are read off the project's Baseline Note chart ("Malaria incidence and dwelling type", ±0.05 pp); the note's text gives 4.8% and 0.6%, "an 8x increase in risk", and calls them preliminary. The thesis itself has only the pairwise correlations (tables/malaria_correlates.tex: solid −0.056, semi-solid +0.031 with malaria in the last 5 years, N = 7,548) and the sentence that solid homes had lower past and current incidence than non- and semi-solid homes (body.tex l. 152). If asked for a thesis number: a one-SD higher SES index goes with 2.2 pp less malaria in the last 5 years and 0.4 pp less in the last 2 weeks (body.tex l. 142; dwelling type loads most on the index: solid 0.66, semi-solid −0.60). Lower quarter, semi-solid 0.1% is a small cell (wide interval in the note's chart). 5-year version (household + neighbours) in the same YAML: same order, weaker gaps.

Source: Baseline Note (Google Doc "Malaria No More IE: Baseline Note") → data/thesis/scoping_dwelling.yaml.
-->

---

<!-- _class: figure -->

## How we stratified

![](figs/s21-how-we-stratified.svg)

<!--
Every district gets its own ad set and its own budget. The chatbot's dwelling question puts each respondent in a stratum: solid or semi-solid, or non-solid. Where non-solid respondents fell short, we added a lookalike ad set built from the non-solid respondents we already had; a stratum that is full stops recruiting. Every round, the cost of a respondent in each stratum moves the budget toward what is still short: the Chapter 2 loop, with one new lever (the lookalike audience) to make the expensive stratum cheaper. The ad only shifts the odds; the answer sets the stratum.

FLAG: the mechanism (one ad set and budget per district, lookalike audiences where a group is under-represented, over-represented groups excluded) is from the project's Baseline Note, "Dynamic Recruitment Optimization"; the thesis says only that recruitment was stratified by district and dwelling type, with more budget toward more vulnerable dwellings and composition monitored in real time (body.tex l. 152, 206). The 70/30 split is from the cross-section configuration notebook. If asked: the thesis text says budget went toward "non- and semi-solid" dwellings; the quota itself was 30% non-solid.

Source: Baseline Note; vlab-research/campaigns mnm-one-shot-make-strata.ipynb, mnm-ind-effect-make-strata.ipynb.
-->

---

<!-- _class: figure -->

## Price and dwelling mix per district

![](figs/s22-price-and-dwelling-mix-per-district.svg)

<!--
Districts sorted by price, one column each. Beneath, each district's scoping dwelling mix against the 30% quota line; dark slate = lookalike added. The closest echo of Ch2's grid without faking per-cell prices.

Source: malaria-no-more analysis data/raw/ma.csv (80 districts as run) → data/derived/mnm_district_price_mix.csv.
-->

---

<!-- _class: figure -->

## Did the boost work?

![](figs/s23-did-the-boost-work.svg)

<!--
July (no dwelling quotas) vs August (quotas on): the per-district non-solid share moves up and tightens. "The Ch2 method moved the sample where we wanted it."

FLAG: not in the thesis (commented out of the malaria chapter). Medians come from the raw baseline responses, before the thesis cleaning.

Source: malaria-no-more.csv baseline wave → data/derived/mnm_kutcha_by_district_month.csv.
-->

---

<!-- _class: figure -->

## The waves, against the ads

![](figs/s24-the-waves-against-the-ads.svg)

<!--
Terracotta = ads on (the campaign, then the feed experiment's own flight). Ink = a survey in the field.

OPEN QUESTIONS: the feed experiment's two-week flight position inside Mar–Apr is not in the thesis or the data (drawn mid-March, labelled approximate). The baseline form opened 23 Jul 2020; the thesis says panel recruitment began in August.

Source: body.tex §Study Timeline, §Survey Samples, §Feed Experiment; wave dates = first response per form, data/derived/mnm_wave_dates.csv.
-->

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
| $\theta_z$ | state fixed effects (3 states) |
| $\varepsilon_{idz}$ | clustered by district (79 clusters) |
| <span class="mut">Estimator</span> | OLS; linear probability for 0/1 outcomes |
| <span class="mut">SES split</span> | <span class="hi">High</span> / <span class="lo">Low</span>: median split of a PCA index (post hoc) |
| <span class="mut">Testing</span> | FDR (Benjamini–Hochberg) across outcomes |

</div>

<!--
Either a 20-second slide before the results, or a backup.

Source: body.tex §Empirical Specifications.
-->

---

<!-- _class: figure -->

## What we asked

![](figs/s25a-what-we-asked.svg)

<!--
The outcomes, in the chatbot's own words. During the campaign the panel asked every ~17 days; we average bednet use across a respondent's waves and take the maximum for fever and for timely care. After the campaign the cross-section asked once, with recall back to August 2020, when the campaign began. Clinic records, the objective check, get their own slide before the clinic results.

Also asked, not on the slide: did you sleep under a net (respondent only); long sleeves and sprays; malaria in the last two weeks; tested for malaria; worry about malaria and COVID-19 next year; would you buy a net (non-owners).

Source: body.tex Appendix B (question text verbatim), §Outcome Measures, §Survey Samples and Administrative Data.
-->

---

<!-- _class: figure -->

## Survey outcomes

![](figs/s26-survey-outcomes.svg)

<!--
All four outcomes from the SES table, not just the two that move, with the pooled All row, the interaction test (High − Low, FDR p) and the control mean. Each outcome has its own x-scale (malaria is a 1.6% base; nets 41–66%).

Showing fever and retreatment too (one null, one weak) answers "did you pick the outcomes that moved?" before it is asked. The interaction column is the real evidence for heterogeneity, not the subgroup stars.

Ch3 length: each result has a chart and a table; pick one per pair.

Source: survey_outcomes_bySES, bednets_ols (col 3), fever_malaria_panel (col 1), malaria_xsection (cols 3, 4) → data/thesis/survey_outcomes.yaml.
-->

---

<!-- _class: table -->

## Survey outcomes: the table

<!-- table: survey_outcomes -->

<!--
The paper's Table B.10, rebuilt for a slide. Use as the main slide if the committee is table-first, or as the click after the chart. Bold: p < 0.05 for estimates; FDR p < 0.05 for the interactions.

Source: data/thesis/survey_outcomes.yaml (same file as the chart).
-->

---

<!-- _class: figure -->

## Clinic records

![](figs/s27a-clinic-records.svg)

<!--
The second data source, and the only one that does not depend on anyone answering a survey. India's Health Management Information System (HMIS) collects monthly reports from health facilities: how many malaria tests they ran and how many came back positive, with urban and rural facilities reported separately. We use it at the subdistrict level, from April 2020 to May 2021: five months before the campaign, nine after it started (post = September 2020 on).

The benchmark sample is the 119 subdistricts (of 395 in our 79 districts) with at least half their population inside the study circles; 62 in treated districts, 57 in control; 65 have urban facilities, 116 rural (the thesis does not split those by arm). In a typical month there: about 21 recorded cases per million people (urban 9.5, rural 18.9), about 2,700 tests per million, 1.2% positive. Subdistricts rather than districts, so the records line up with the circles and control-district numbers don't pick up people who saw the campaign.

Source: body.tex l. 217–260; tables/dd_sample.tex → data/thesis/clinic_sample.yaml.
-->

---

<!-- _class: figure -->

## Clinic records: event study

![](figs/s28-clinic-records-event-study.svg)

<!--
Monthly cases per million, T × period, omitted period Jul–Aug 2020. Urban falls after the campaign starts; rural and overall are wide and never significant.

Note: the event study's urban Sep–May estimate is −9.1, while the DiD gives −6.1 to −7.0 (next slide). Different specifications: one coefficient per period vs one post coefficient.

Source: thesis Figure B.5 (incidence_dd_trends.pdf), digitized → data/thesis/clinic_event_study.yaml.
-->

---

<!-- _class: table -->

## Clinic records: the DiD table

<!-- table: clinic_did -->

<div class="stats small" style="margin-top: 22px; padding-right: 96px;">
<div><b>≈30% in every version</b><span>the urban drop holds in all 8 sample definitions, and in log and Poisson models</span></div>
<div><b>Testing unchanged</b><span>fewer positive cases found, not fewer people tested</span></div>
</div>

<!--
All facilities, urban and rural, under the three specifications of Table B.11, so robustness reads down a column. Urban: −6.1 to −7.0 cases per million per month in every spec; rural and overall: negative, wide, never significant. In the fully controlled spec the urban drop is 6.2 on a baseline of 18.8: about a third (the thesis's own "approximately 33%"). The % row is just that last row divided by the baseline mean: all facilities −14%, rural −8%, neither significant.

Context, if asked: in cases, 54.9 recorded cases averted per million urban residents over Sep–May (28.1 overall). Robustness (Annex): about 30% of baseline urban incidence in all eight population thresholds (10–80%); log cases ≈ 30%, Poisson larger, both p < 0.05; pre-trend and placebo DiD on pre-campaign data small and not significant. Tests per million: no significant change (overall, urban or rural). Test positivity falls 1.7 pp overall, 2.2 pp urban.

FLAG (check before the defense): the urban positivity effect (−0.022, reported as −2.2 pp) is larger than the benchmark sample's mean urban positivity (1.71%, dd_sample.tex). Either different samples/weights or a units slip between tests_dd.tex and dd_sample.tex. Positivity is kept off the slide until resolved.

Source: tables/incidence_dd.tex; body.tex eq. 3 → data/thesis/clinic_did.yaml.
-->

---

<!-- _class: figure -->

## Ad recall

![](figs/s30-ad-recall.svg)

<!--
The recall effect overall and by SES. A proxy for exposure that leads into the feed experiment.

Careful: the high − low difference in recall is not significant (p = 0.253). Say "recall rose mainly among high-SES respondents" and show the p, rather than "low-SES didn't see the ads".

Source: tables/mnmadrecall.tex → data/thesis/ad_recall.yaml.
-->

---

<!-- _class: table -->

## Ad recall: the table

<!-- table: ad_recall -->

<!--
+4.7 pp high-SES, +1.0 pp low-SES, +3.0 pp overall; the difference is not significant (p = 0.253).

Source: data/thesis/ad_recall.yaml (same file as the chart).
-->

---

<!-- _class: model compact -->

<style scoped>
.claim { margin-bottom: 72px !important; }
</style>

## Why only the better-off?

<p class="claim">The campaign moved <em>higher-SES</em>, urban households.<br>Why not the poorer, rural ones?</p>

$$
\underbrace{\mathbb{E}[\Delta y \mid \text{targeted}]}_{\text{what we measured}}
\;=\;
\underbrace{\mathbb{E}[\Delta y \mid \text{saw the ad}]}_{\substack{\text{the content}\\[2pt] \textit{did it persuade?}}}
\;\times\;
\underbrace{P(\text{saw the ad} \mid \text{targeted})}_{\substack{\text{exposure}\\[2pt] \textit{did it reach them?}}}
$$

<!--
Open the question before the feed experiment. What we know: the effect differs by SES (bednet use +6.7 pp for higher-SES households during the campaign, lower-SES small and not significant; urban clinics −33% of pre-campaign incidence, rural nothing detectable). What we measured is the effect of being targeted (living in a treated district), and that is a product of two things: how much the ad moves someone who sees it, and how likely a targeted person was to see it. Either can be smaller for poorer households, and the campaign cannot tell them apart.

Exposure: engagement-optimised delivery can favour users who click more; poorer, rural users may be harder or costlier to reach (recruitment CPM was lower in richer, more connected districts). Content: the personas and messages may have fit poorer, higher-risk households less well.

Ad recall (previous slides) is a first, suggestive look at exposure: +4.7 pp recall for higher-SES, +1 pp (n.s.) for lower-SES. The feed experiment is the cleaner test: we choose who is treated and the ads reach about 90% of them, so P(saw the ad | targeted) is high and about the same for everyone.

Targeted = lives in a treated district. Assumption behind the product: the campaign works only through seeing an ad (no effect through neighbours who saw it).

Source: body.tex l. 30–45 ("do these patterns reflect lower effectiveness of the ad content, or lower exposure to the campaign?"); l. 572 (CPM).
-->

---

<!-- _class: figure -->

## Feed experiment: what it is for

![](figs/s32-feed-experiment-what-it-is-for.svg)

<!--
One person's path, left to right. Our ad brings them to our chatbot (baseline survey). We randomize, and hand Malaria No More only a list-based Custom Audience of the treated half (Meta matches the list to accounts; MNM never sees who is on it). MNM runs its own ads from its own page in their feed for two weeks. Two weeks later our chatbot asks the follow-up. The respondent only ever sees our page asking questions and MNM's page showing ads: nothing on either page mentions the other. So: we choose who is treated, the ad is a real ad in a real feed, and nobody knows they are in an experiment.

The chat screenshots illustrate the bot (recruitment and the mobile-credit payment), not the follow-up questionnaire itself.

Source: body.tex §Individual-level Feed Experiment.
-->

---

<!-- _class: figure -->

## Feed experiment: timeline

![build](figs/s33-feed-experiment-timeline-{a,b,c}.svg)

<!--
Lane by lane: baseline (survey respondents who agreed to be contacted again), randomize, a treatment lane with the two-week MNM ad flight, a dashed empty control lane, and the follow-up survey two weeks later. The ads stop, two quiet weeks pass, then we ask. The national campaign was already over, so control means no ads at all.

Source: body.tex §Individual-level Feed Experiment (l. 527–536).
-->

---

<!-- _class: figure -->

## Feed experiment: results

![](figs/s34-feed-experiment-results.svg)

<!--
Same grammar as the survey-outcomes chart, with the campaign evaluation's bednet row greyed above as a reference. The High − Low column carries the point: +8.4 pp (FDR p = 0.006) in the campaign, −0.6 pp (p = 0.911) in the feed. Care-seeking is in backup: the feed measured an intention, the campaign actual care-seeking after a fever.

Source: tables/survey_outcomes_bySES.tex, bednets_careseeking_individual.tex → data/thesis/feed_experiment.yaml.
-->

---

<!-- _class: table -->

## Feed experiment: the table

<!-- table: feed_experiment -->

<!--
The footnote states which p-values are FDR (campaign) and which are conventional (feed), so nobody compares them as like for like.

Source: data/thesis/feed_experiment.yaml (same file as the chart).
-->

---

<!-- _class: figure -->

## Cost-effectiveness vs malaria interventions

![](figs/s36-cost-effectiveness-vs-malaria-interventi.svg)

<!--
Cost per case or episode averted, log scale: the campaign (recorded and true) above the rule; published bednet, larviciding, IPTi and SMC estimates below it. The fairest comparison is the true-case figure, since trials count episodes by active surveillance. Even the recorded-case cost sits in the range of bednets.

FLAGS: "true cases $0.15–0.30" is $3.40–6.50 ÷ 22; the thesis says only "well below one dollar". Benchmarks were copied from the brainstorm script and not yet re-checked against Conteh et al. 2021.

Source: body.tex §Cost-effectiveness; Conteh et al. 2021 (Value in Health) → data/thesis/cost_effectiveness.yaml.
-->

---

<!-- _class: figure -->

## Cost-effectiveness vs other campaigns

![](figs/s37-cost-effectiveness-vs-other-campaigns.svg)

<!--
Cost per extra outcome for digital and incentive campaigns: YouTube $1 and Meta $5.68 per COVID vaccination, lotteries $49–68, flu outreach $88–380, cash $400. Ours is shown both ways, as on the previous slide: per recorded case ($3.40–6.50, conservative) and per true case ($0.15–0.30, recorded × 22). Vaccinations are counted in full, so the true-case row is the matching basis; but the 22× is a national average and probably overstates under-reporting among the urban, connected households where the effect shows, so the truth lies between the two rows. Either way ours sits with the ad campaigns. Different outcomes, so orders of magnitude only; the thesis makes the same comparison in prose (recorded cases only).

FLAG: "true cases $0.15–0.30" is $3.40–6.50 ÷ 22; the thesis says only "well below one dollar".

FLAG: comparators not yet re-checked against Athey et al. 2023.

Source: Athey et al. 2023 (PNAS), p. 2 → data/thesis/cost_effectiveness.yaml.
-->

---

<!-- _class: section -->

# Bebbo: a parenting app

Chapter 4 · ecological validity: would it be used

---

<!-- _class: figure -->

## A Framed Field Experiment

![](figs/s37b-zoom-into-framed.svg)

<!--
The same ladder as the opening, now zoomed into "Framed". Say: "Ch3 was natural because we could place real ads in people's own feeds. For an app, that was too expensive. So this is framed: people know they're in a study, but the app is real and nobody reminds them to use it. That makes usage the thing we can measure credibly."

Walk the box top to bottom: real parents, the real public app (not a research build), used on their own phone and time, usage from the app's own logs. The one thing that isn't natural: they consented and were handed the app, so how parents find Bebbo in the wild is not part of this study.

If asked "no reminders?": treatment was asked once, at the end of the baseline survey, to download Bebbo and use it regularly; nothing from us after that. The app's own push notifications are part of the real product.

Source: 03-bebbo/body.tex l. 25, 66, 140, 162, 166, 180–198, 293; Attrition: Pooled table (5,077 → 1,894); 00-introduction.tex l. 84.
-->

---

<!-- _class: figure -->

## The encouragement design

![](figs/s38-the-encouragement-design.svg)

<!--
Meta-ads recruitment, randomization at baseline, the app and website lanes, and completed-survey counts (5,077 → 1,894). It answers who, compared with what, and how many stayed. Ns are pooled table counts (before the 9-week exclusion). A follow-up wave was attempted; not analysed here.

Source: 03-bebbo/body.tex l. 140, 180–186, 198; Attrition: Pooled table.
-->

---

<!-- _class: figure -->

## Who used the app

![](figs/s39-who-used-the-app.svg)

<!--
1,020 asked → 561 downloaded → 305 used → 131 more than one day → 29 more than three days.

FLAG: "76% of downloaders gone after day 1" is not in the thesis; 1 − 131/561 = 76.6%, which rounds to 77%. "55%" (561/1,020) is computed too.

Source: descriptives Treatment Takeup table → data/thesis/bebbo_funnel.yaml.
-->

---

<!-- _class: figure -->

## What we asked

![](figs/s40a-what-we-asked.svg)

<!--
The eight outcomes, in three domains, each with one of its questions as the parent saw it (the survey used the child's name). Same questions at baseline and endline; the outcome is the change. Multi-item outcomes are the mean of their items; activities is the count of six yes/no items. Vaccine knowledge and breastfed were asked only of parents of 0–2-year-olds, so they have about a third of the N.

Also asked, not analysed: quiz-type true/false knowledge items (KIDI), dropped for low reliability.

FLAG: the thesis (body.tex l.118) words the child-development items "I know how to monitor the … development of my child"; the instrument asks "I would be able to recognize if [child] lags behind in … development". The slide follows the instrument.

Source: survey instrument English key (vlab-research/projects/bebbo/data/raw, Baseline sheet), construct mapping in code/data.R; body.tex §Measurement and key outcomes (l. 114–130).
-->

---

<!-- _class: model -->

## The model

$$
y_i - y^{b}_i \;=\; \gamma_1 + \beta\,T_i + \gamma_2 X_i + \varepsilon_i
$$

<div class="terms">

| | |
|--:|:--|
| $\beta$ | ITT: the effect of being *encouraged* (assignment, not use) |
| $T_i$ | encouraged: invited to download Bebbo; control got a link to a parenting website |
| $y_i - y^b_i$ | endline (4–9 weeks later) minus baseline, same person; 8 outcomes |
| $X_i$ | 8 baseline demographics* + country |
| <span class="mut">Inference</span> | classical SEs; FDR across the 8 outcomes (Benjamini–Hochberg) |
| <span class="mut">Sample</span> | Serbia + Bulgaria pooled; N ≈ 1,900–2,000 (≈ 700 for 0–2-only outcomes) |
| <span class="mut">TOT</span> | 2SLS: “used the app” instrumented by $T_i$; first stage 0.29 |

</div>

<p class="note">* Child-age control dropped for vaccine knowledge and breastfed (asked only of parents of 0–2-year-olds).</p>

<!--
A change-score regression: the outcome is the endline − baseline difference; baseline is not a regressor. If asked: ANCOVA is usually more efficient, and with randomization both are unbiased. The SEs are classical, not robust. Both are fair questions; the slide states them rather than hiding them.

Source: body.tex l. 338–358; vlab-research/projects/bebbo/code/regressions.R.
-->

---

<!-- _class: figure -->

## Results: no detectable effect

![](figs/s41-results-no-detectable-effect.svg)

<!--
One row per outcome, grouped by domain. The axis is in SD of the endline − baseline change, so outcomes on different scales share one axis; this is also the unit of the thesis power analysis.

Two outcomes have raw p < 0.05 (attitude 0.039, activities 0.025); both rise to 0.157 after FDR. The slide shows this openly. The two 0–2-only outcomes (vaccine knowledge, breastfed) have about a third of the N and the widest CIs.

Source: thesis Pooled OLS Endline tables, re-estimated at full precision by derive/bebbo/itt_tot.py (matches every coef, SE, N and FDR p) → data/bebbo/itt_tot.csv.
-->

---

<!-- _class: figure -->

## Sanity check: the raw data

![build](figs/s42-sanity-check-the-raw-data-{a,b}.svg)

<!--
Card B3-A4. One panel per outcome, all on one axis: each group mean as % of the outcome's possible range, so every panel shares the dashed ceiling at 100%. First click: control only. Its knowledge rises by 4–5 points with no app at all, which is priming or time. Second click: the encouraged groups. Those who used the app on 3 days or fewer move like control. The faint dashed group used it on more than 3 days, n = 29 (20–22 on the 0–2 items), so no CIs are drawn. Attitude and hostility are reverse-coded so that up is better everywhere. "% of range" needs one spoken sentence.

Source: data/bebbo/pre_post_means.csv (Python port of bebbo/code/pre_post.R; matches the paper's Figs E5–E7).
-->

---

<!-- _class: figure -->

## The ceiling problem

![](figs/s43-the-ceiling-problem.svg)

<!--
Score distribution at baseline and endline for four outcomes. The dark segment is the share at the maximum possible score. It needs no stats vocabulary. Confidence is less of a ceiling; it is included so the slide does not overclaim.

OPEN QUESTION: ceiling share at baseline is 72%/73% in the thesis text, 74%/75% in the descriptives table, and 73%/75% in this data (endline respondents).

Source: data/bebbo/pre_post_means_dist.csv.
-->

---

<!-- _class: figure -->

## Retention: our users vs the wild

![](figs/s44-retention-our-users-vs-the-wild.svg)

<!--
In the first 30 days, the parents we encouraged were about twice as likely as ordinary downloaders to use the app at all (54% vs 27%) or on more than one day (23% vs 14%), but by "more than 3 days" both are at 5.2%. Right: the share who logged any learning event at least 1/30/60/90 days after first opening the app.

External-validity check: the study population engaged more at first, not less, then converged on the same small core. So the null is not because our sample was unusually disengaged; if anything, effects in the wild would be smaller.

Source: thesis tables App Engagement (30 days), App Retention Funnel (Non Study); body.tex l. 290–296 → data/thesis/bebbo_retention.yaml.
-->

---

<!-- _class: section -->

# Synthesis

What the three studies add

---

<!-- _class: figure -->

## What the three studies add

![](figs/s45-what-the-three-studies-add.svg)

<!--
The opening tree, simplified to three branches, each with its chapter, the one-sentence claim and the evidence. Returns to the vocabulary the committee saw first.

FLAG: "70 of 72 cells" is not in the thesis text.

Source: slide 1; chapter results.
-->

---

<!-- _class: figure -->

## Future: the feed experiment, replicated

![](figs/s46-future-the-feed-experiment-replicated.svg)

<!--
India (in the thesis) plus the four applications since: vaccine hesitancy in Nigeria, sexual and reproductive health in Kenya, early-childhood nutrition in Indonesia, teen vaping and smoking in the US. No results for the four, because the thesis reports none.

Source: Conclusion §Future Research.
-->

---

<!-- _class: text -->

## Lessons for practice

- <span class="todo">line 1</span>
- <span class="todo">line 2</span>
- <span class="todo">line 3</span>

<!--
Placeholder: README §6. The user's call.
-->

---

<!-- _class: standout -->

# Thank you

---

<!-- _class: section -->

# Backup

---

<!-- _class: model compact -->

## Ch2: the sample cap

$$
\min_{n}\ \sum_h \frac{W_h^2\sigma_h^2}{n_h}
\quad\text{s.t.}\quad \sum_h \class{hi}{p_h}\, n_h \le B,\qquad \sum_h n_h \le N_d
$$

<p class="lead">when the sample cap binds instead of the budget, price drops out:</p>

$$
n_h \propto W_h\,\sigma_h \qquad \text{(Neyman again)}
$$

<!--
The chapter's full program has both constraints. The program is convex, so the KKT conditions are sufficient. When the budget binds, the cost-aware allocation; when only the sample cap binds, Neyman.

Source: 01-survey-sampling/body.tex 230–250.
-->
