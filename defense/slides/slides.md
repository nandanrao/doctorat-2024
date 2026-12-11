---
marp: true
theme: defense
paginate: true
math: mathjax
title: Representativity and Ecological Validity in Online Studies
---

<!-- _class: title -->

# Representativity and Ecological Validity in Online Studies

PhD defense

<hr>

<p class="who">Nandan Rao</p>
<p class="where">Universitat Autònoma de Barcelona · Advisor: Caterina Calsamiglia</p>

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

# Opening

What external validity means here

---

<!-- _class: text -->

## <span class="todo">Opening hook</span>

<p class="todo">Opening hook: undecided (README §2; options O0-A/B/C in the brainstorm)</p>

<!--
Placeholder. The opening hook is the user's call (defense/README.md §2).
-->

---

<!-- _class: figure -->

## What external validity means here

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
Harrison & List define each rung as the previous one plus one thing (2004, p. 1014). Rows in our wording: an intentional subject pool (artefactual); natural context, partial at framed (real commodity, task or information set) and full at natural (the real setting); and subjects unaware (natural). Their term "nonstandard subject pool" is deliberately not used. An intentional pool is not necessarily representative: representativity sits underneath as a separate question, which is Ch1.

The labels stay within Harrison–List and do not mix in Schmuckler. The feed experiment's partial awareness comes up on the next slide.

Source: 00-introduction.tex, Harrison–List paragraph.
-->

---

<!-- _class: figure -->

## Zoom into “natural”

![build](figs/s03-zoom-into-natural-{a,b,c}.svg)

<!--
Build: the ladder, then both malaria designs pinned on Natural, then Natural opens into a box. Who: a handpicked list we serve directly vs whoever the engine delivers to at scale. What: saturated (90% reached, 4.9 ads in two weeks) vs the campaign as run (3.6 impressions per reached user over months, engagement-optimized). The WHO row uses the theme's colours: slate = we choose, terracotta = the platform chooses.

Source: 02-malaria/body.tex lines 18, 42, 104, 110, 532, 593.
-->

---

<!-- _class: section -->

# Survey sampling with ads

Chapter 1 · representativity

---

<!-- _class: model -->

## Two textbook problems

<p class="lead">variance of the stratified mean</p>

$$
\mathbb{V}[\bar y] \;=\; \sum_h \frac{W_h^2\,\sigma_h^2}{n_h}
$$

<div class="pair">
<div>

<p class="head">Neyman (1934)</p>
<p class="sub">every respondent costs the same</p>

$$
\min_n \sum_h \frac{W_h^2\sigma_h^2}{n_h} \;\;\text{s.t.}\;\; \sum_h n_h = n
\quad\Longrightarrow\quad n_h \propto W_h\,\sigma_h
$$

</div>
<div>

<p class="head">With a budget (Cochran 1977)</p>
<p class="sub">respondents cost different amounts</p>

$$
\min_n \sum_h \frac{W_h^2\sigma_h^2}{n_h} \;\;\text{s.t.}\;\; \sum_h \class{hi}{p_h}\, n_h \le B
\quad\Longrightarrow\quad n_h \propto \frac{W_h\,\sigma_h}{\sqrt{\class{hi}{p_h}}}
$$

</div>
</div>

<p class="note">W<sub>h</sub> population share · σ<sub>h</sub> outcome spread in stratum h · <span class="hi">p<sub>h</sub></span> price per respondent, set by the platform</p>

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

## Price as a posterior

<div class="cols">
<div class="narrow">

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
Four steps, read clockwise: read spend and completes, re-estimate prices, re-solve the allocation, push budgets to Meta. Step 3 is the textbook formula, applied to the remaining budget with the respondents already recruited counted in (strata already above their share get nothing new). Terracotta is the platform.

Suggested speech: "Every two hours the system reads what was spent and who answered, updates its price estimate for each stratum, re-solves the allocation for the money that is left, and pushes new budgets to Meta. Nobody touches it."

OPEN QUESTION: production runs every 2 hours; the thesis text says every four hours (body.tex 364).

Source: adopt/budget.py get_budget_lookup.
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
For each cell, the optimum is the cost-aware closed form n_h* ∝ W_h/√p_h (equal σ), using that cell's realized price (ad cost + $5 incentive, as the optimizer priced it) and the same total budget. 70 of 72 cells land within ±25% of the optimum; the realized allocation's variance is 1.1% above the optimum's, and an allocation that ignores price is 2.6% above.

Caveat for the committee: realized prices are partly a result of the allocation (cost rises as a cell is pushed), so this is a consistency check, not an independent benchmark.

FLAG: "70 of 72 cells within ±25%" is not in the thesis text.

Source: survey-sampling-with-ads/us-production/optimum_vs_actual.py → data/derived/ch1_optimum_vs_actual.csv.
-->

---

<!-- _class: figure -->

## MAD falls as we recruit

![](figs/s10-mad-falls-as-we-recruit.svg)

<!--
Combines the paper's Figure 2.4 (stratification and other demographic variables) and Figure B.10 (outcome MAD, weighted and unweighted) on one axis, in percentage points. The outcome line is the result, so it is the heaviest; the stratification line is labelled as what it is, a check that targeting worked.

Talking line: MAD includes both bias and sampling variance, and we are working on decomposing the two; as an overall rule it keeps falling as we recruit. Unlike a fixed panel, online recruitment can keep going to whatever sample size is needed.

OPEN QUESTION: the stratification line is slate (reads as "targeting worked"); proposed grey.

Source: thesis Fig. B.10 (vector paths) and Fig. 2.4 (digitized, ±0.05 pp) → data/derived/ch1_mad_*.csv.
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

## By domain

![](figs/s12-by-domain.svg)

<!--
MAD by domain for Meta, Prolific and LLM digital twins (thesis Figure 2.7, redrawn as a dot plot in percentage points). Meta is lowest or near-lowest in most domains; twins do well only on socioeconomic status, where employment status was built into the personas.

Source: 01-survey-sampling/body.tex 529, Figure 2.7 → data/thesis/ch1_by_domain.yaml.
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

- Learn the stratification variables live, instead of fixing them up front
- <span class="todo">two more lines</span>

<!--
Placeholder lines: the user's call.
-->

---

<!-- _class: section -->

# Malaria: a Facebook campaign

Chapter 2 · ecological validity: who is treated, with what

---

<!-- _class: figure -->

## Two designs, back to the ladder

![](figs/s15-two-designs-back-to-the-ladder.svg)

<!--
Reuse the opening zoom exactly as the committee saw it, now as the map of this chapter. Say: "Two natural field experiments. In one the platform decides who is treated; in the other we do."

Coming straight from Ch1, the committee is primed for "who is in the sample"; this slide turns that into "who is treated".

Source: slide 3 (fig_s03 build c).
-->

---

<!-- _class: figure -->

## Campaign evaluation: three clicks

![build](figs/s16-campaign-evaluation-three-clicks-{a,b,c}.svg)

<!--
Click 1: India, the 22 campaign states, 130M reached. Click 2: zoom to the three study states; control circles are holes cut out of the campaign. Click 3: the campaign outside the circles fades; treated circles keep it (solid), control circles are hollow. Say "this is not the study" at click 3: we compare only inside the circles.

Source: circles cities.csv (399 circles, real lat/lng/radius); arm per district from individual-for-balance.csv (Balrampur dropped → 39/40); Esri India outline (illustrative); 130M, 22 states, 3.6: thesis ch2 → data/derived/mnm_*.
-->

---

<!-- _class: figure -->

## Feed experiment: same circles, 1,542 people

![](figs/s17-feed-experiment-same-circles-1-542-peopl.svg)

<!--
Same zoom and circles as the campaign map, but no wash: the campaign is over. Each dot is one person in the final feed sample; filled = shown ads, hollow = no ads, mixed inside every circle.

Schematic: per-district counts are a proxy (baseline respondents rescaled to the real arm totals: 804 in control districts, 738 in treated districts, thesis Table B.13 extra), and positions and arms inside a district are random.

Source: data/derived/mnm_circles.csv, mnm_district_n.csv; data/thesis/feed_sample.yaml.
-->

---

<!-- _class: figure -->

## (optional) Both side by side

![](figs/s18-optional-both-side-by-side.svg)

<!--
Optional: the user may cut it. Strongest "same place, different design" read; the maps are small at slide size, so the numbers carry the scale. 130M is national while the map shows three states: the caption says "nationally", but a sharp examiner may still ask.

Source: as slides 16 and 17.
-->

---

<!-- _class: figure -->

## The survey and where we ran it

![](figs/s19-the-survey-and-where-we-ran-it.svg)

<!--
What people saw, where they answered, where we looked. 79 districts, 8,253 respondents, about $0.85 of ads per completed survey. The recruitment ad comes from a neutral survey page, not from Malaria No More.

OPEN QUESTIONS: the screenshot shows the page "Virtual Lab"; the thesis says "Global Insights". The ad offers ₹300 of credit (≈ $4); the thesis text says $2.60–3.60.

Source: 02-malaria/figures (ad-mobile-credit-screenshot, payment-trimmed.gif); map redrawn from data/derived/mnm_circles.csv; numbers data/thesis/ch2_design.yaml.
-->

---

<!-- _class: figure -->

## Dwelling type as a risk proxy

![](figs/s20-dwelling-type-as-a-risk-proxy.svg)

<!--
The actual chatbot question, then its correlation with past malaria (solid −0.056, semi-solid +0.031), then the resulting sample: about 55% in non- or semi-solid homes. It shows how cheap and simple the targeting lever is, which is the point.

Source: tables/malaria_correlates.tex; body.tex sample description → data/thesis/malaria_correlates.yaml.
-->

---

<!-- _class: figure -->

## How we stratified

![](figs/s21-how-we-stratified.svg)

<!--
The ad set only shifts the odds; the respondent's own answer sets the stratum. That is exactly the Ch1 setup: strata defined by survey answers, prices learned per stratum, budget re-allocated. New here: a lookalike audience as a lever to make the expensive stratum cheaper.

FLAG: the 70/30 quota comes from the cross-section configuration notebooks, not from the thesis.

Source: vlab-research/campaigns mnm-one-shot-make-strata.ipynb, mnm-ind-effect-make-strata.ipynb.
-->

---

<!-- _class: figure -->

## Price and dwelling mix per district

![](figs/s22-price-and-dwelling-mix-per-district.svg)

<!--
Districts sorted by price, one column each. Beneath, each district's scoping dwelling mix against the 30% quota line; dark slate = lookalike added. The closest echo of Ch1's grid without faking per-cell prices.

Source: malaria-no-more analysis data/raw/ma.csv (80 districts as run) → data/derived/mnm_district_price_mix.csv.
-->

---

<!-- _class: figure -->

## Did the boost work?

![](figs/s23-did-the-boost-work.svg)

<!--
July (no dwelling quotas) vs August (quotas on): the per-district non-solid share moves up and tightens. "The Ch1 method moved the sample where we wanted it."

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

## Survey outcomes

![](figs/s26-survey-outcomes.svg)

<!--
All four outcomes from the SES table, not just the two that move, with the pooled All row, the interaction test (High − Low, FDR p) and the control mean. Each outcome has its own x-scale (malaria is a 1.6% base; nets 41–66%).

Showing fever and retreatment too (one null, one weak) answers "did you pick the outcomes that moved?" before it is asked. The interaction column is the real evidence for heterogeneity, not the subgroup stars.

Ch2 length: each result has a chart and a table; pick one per pair.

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

<!--
All facilities, urban and rural, under the three specifications of Table B.11, so robustness reads down a column. Urban: −6.1 to −7.0 cases per million per month in every spec; rural and overall: negative, wide, never significant. Urban baseline is 18.8, so the urban effect is about a third.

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

<!-- _class: figure -->

## Feed experiment: what it is for

![](figs/s32-feed-experiment-what-it-is-for.svg)

<!--
The phone (what a treated person sees), the firewall (how they got it without knowing why), and the three goals. The goals map onto the opening zoom: goal 1 is "who is treated", goal 2 is the stimulus, goal 3 is awareness.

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
Cost per extra outcome for digital and incentive campaigns: YouTube $1 and Meta $5.68 per COVID vaccination, lotteries $49–68, flu outreach $88–380, cash $400. Ours sits with the ad campaigns. Different outcomes, so orders of magnitude only; the thesis makes the same comparison in prose.

FLAG: comparators not yet re-checked against Athey et al. 2023.

Source: Athey et al. 2023 (PNAS), p. 2 → data/thesis/cost_effectiveness.yaml.
-->

---

<!-- _class: section -->

# Bebbo: a parenting app

Chapter 3 · ecological validity: would it be used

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

<!-- _class: model -->

## The model

$$
y_i - y^{b}_i \;=\; \gamma_1 + \beta\,T_i + \gamma_2 X_i + \varepsilon_i
$$

<div class="terms">

| | |
|--:|:--|
| $\beta$ | ITT: the effect of the *invitation* (assignment, not use) |
| $T_i$ | invited to Bebbo; control got a link to a parenting website |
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
Every outcome rescaled to 0–100% of its possible range, so all eight share one axis and one ceiling line. Everything sits between about 40% and 92% of the range. "% of range" needs one spoken sentence.

FLAG: the pooled "encouraged" means are not printed in the thesis.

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

## Ch1: the sample cap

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
