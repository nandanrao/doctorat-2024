# Bebbo pre/post means (defense slide B3)

Numbers behind the paper's pooled pre/post charts (thesis Figures E5–E7, `thesis/chapters/03-bebbo/plots/pre_post/Pooled: *.png`).

Run: `uv run --no-project --with pandas python pre_post_means.py` (about 20 s).

`pre_post_means.py` ports the R pipeline in `vlab-research/projects/bebbo/code/` (`data.R`, `functions.R`, `app_data.R`, `pre_post.R`) to Python, because the R packages are not installed and renv does not restore. It reads that repo's `data/` read-only and writes aggregates only (no user IDs). The steps:

- Serbia and Bulgaria responses (`data/processed/*/responses.csv`): treatment from `seed`, wave from `shortcode`, baseline controls joined in, the same 26-day and 63-day time-gap filters, Likert and binary coding from the analysis key (Bulgaria's 8 flipped practice items flipped), `parent_age_flag` not missing, and `answer_time_90 / answer_time_min >= 1.5`. The pooled sample keeps people who finished baseline.
- Construct = mean of its items. Exception: Activities Past 24h is the sum of 6 yes/no items, 0–6.
- Groups are restricted to endline respondents and use waves 0 and 1. **control**; **treated-high-takeup** = treated and app learning events on more than 3 distinct days between baseline and endline (from `bq-results-20240312.csv`); **treated-low-takeup** = all other treated people.
- `mean_norm`: (x − control-baseline mean) / control-baseline SD, as in the paper. CI = mean ± 1.96·SD/√n.
- `mean_raw` and its CI are on the natural scale. Knowledge, breastfed: share 0–1. Confidence, attitude, positive and hostile practices: 1–4, higher = better (attitude 4 = "do not agree at all" with physical punishment; hostile 4 = least hostile). Activities: 0–6.
- `share_at_max`: share of people at the scale maximum (the ceiling). For the binary items it equals the mean.
- `group = all` rows: the three groups pooled.

Files:

- `pre_post_means.csv`: outcome × group × wave, with n, normalized mean and CI, raw mean and CI, and share at max/min.
- `pre_post_means_change.csv`: within-person endline − baseline change (people with both waves), per group, with a 95% CI.
- `pre_post_means_dist.csv`: share of people at each value, per outcome × group × wave (used for the ceiling views).

**Check:** all 48 normalized means and CIs match the paper PNGs by eye. For example, Child Dev. Knowledge control 0.00 → 0.16 and high-takeup −0.14 → 0.36; Vaccine Knowledge high-takeup −0.59 → −0.27; n(high-takeup) = 29.

**Ceiling:** in this endline-respondent sample, 73% are at the maximum on Vaccine Knowledge at baseline and 75% on Child Dev. Knowledge. The thesis descriptives table for all baseline respondents gives 74% and 75%. The thesis text says "72% and 73%", which matches neither table exactly.

**Caveat:** `days_learned` counts calendar days in UTC (the R code used the machine's local time zone). The group sizes still match the paper.
