# PhD defense: handoff for building the slides

This folder holds everything decided so far for Nandan Rao's PhD defense on **external validity**. The visual brainstorm is finished. The next step is building the actual slide deck. Start here.

## 1. What exists

| What | Where |
|---|---|
| **Slide-by-slide spec** (title, the decided visual, what it shows, speaker notes, source) | [`SLIDES.md`](SLIDES.md) |
| The brainstorm page: every option, decided or not, with the paper's own figures alongside | `viz-brainstorm/index.html`, published as the Claude artifact https://claude.ai/artifact/LTNN1sC7jBiCVANv8d78D2 |
| The decided visuals only, in slide order, each in a 960×540 (16:9) frame | same page, **Current deck** tab (`index.html#deck`) |
| Generators that drew every visual (Python writing inline SVG) | `viz-brainstorm/gen/*.py`, see `viz-brainstorm/gen/README.md` |
| Paper figures and tables cropped from the thesis PDF | `viz-brainstorm/paper/` (`f_*` figures, `t_*` tables) |
| Photos and screenshots (ads, chatbot, phone, maps) | `viz-brainstorm/assets/` |
| Derived data behind the new charts | `data/` (see §5) |
| The thesis | `../thesis/` (`main.tex`, `chapters/`), PDF `../thesis/rao-thesis-2026.pdf` |

**How the visuals are stored.** Each visual is an inline `<svg viewBox="0 0 W H">` inside an `<article class="card">` in `index.html`, grouped under `<div class="need" id="...">`. Cards marked with a "Locked" pill are decided. To extract one for a slide, copy its `<svg>` (styles come from the page's `<style>` block; see §3), or rerun its generator. `gen/deck.py` holds the `DECK` list, which defines slide order; `gen/slides_md.py` regenerates `SLIDES.md` from it. If you reorder slides, edit `DECK`, then run both scripts from `viz-brainstorm/`.

## 2. Talk structure and time budget (45 minutes)

| Part | Minutes | Slides in the deck now | Notes |
|---|---|---|---|
| Opening | ~5 | 3 (tree, Harrison–List ladder, zoom into "natural") | **Opening hook still undecided.** Options O0-A/B/C are on the page; the user wasn't convinced by any of them yet. Leave a placeholder. |
| Ch1 · Survey sampling with ads | ~11 | 11 | Fits, tightly. |
| Ch2 · Malaria Facebook campaign | ~15 | 23 | **Too long.** Every result has both a chart and a table for now; the user will pick one per pair later. The "(optional) both side by side" map can go. |
| Ch3 · Bebbo parenting app | ~7 | 7 | Fits. |
| Synthesis and future | ~3–4 | 2 (S1-D tree filled in, S2-B replications) + a text "lessons" slide to write | Lessons for practice is a text slide, three lines (see §6). |
| | | **46** | Trimming happens once the deck is assembled. |

## 3. Visual conventions (keep these on every slide)

- **Colour has two meanings only.** Orange (`--chp`) = the platform / connected / high-SES. Blue (`--tgt`) = the target / low-SES. Everything else is ink or grey. Don't introduce new colours.
- **No dual axes.** Schematic elements (anything not drawn from data) are labelled "schematic".
- **Regression house style:** a model slide first (equation and sample), then a forest plot (rows All / High SES / Low SES or the outcomes; columns for effect, p, FDR p, control mean, N), then the matching table on the next click.
- **Multiple testing:** say "FDR" everywhere. Benjamini–Hochberg is named once, in the model line. Never write "BH".
- **Only numbers from the thesis, or from papers the thesis cites.** No invented comparisons.
- **Builds/clicks** are described in each card's notes (for example, the campaign map is a three-click build).
- Fonts: **Source Serif 4** for slide titles, **IBM Plex Sans** for everything else. Smallest text on a slide: 12 px at 1280×720.
- Colours, fonts and sizes come only from [`brand/tokens.py`](brand/tokens.py) (palette D, slate + terracotta, on warm paper). No hex values in slides or figures.
- The deck is Marp: source, build and how-tos in [`slides/README.md`](slides/README.md). (Beamer is retired; its last state is git `410252c`.)
- (Brainstorm-era note, now handled in the Marp deck) Slides that rendered **too small at 16:9**: Ch1 "What a respondent costs, 44 studies"; Ch1 "Future work" (just one line of text); Ch2 "The model" (M4-D); the Ch2 regression tables (survey, recall).

## 4. Terminology (decided; use exactly)

- Ch2 has two designs: the **feed experiment** and the **campaign evaluation**. Never "cluster RCT" on slides (both are RCTs). The thesis text says "cluster-randomized trial"; link the two once aloud.
- Harrison–List ladder rows: **intentional subject pool / natural context (partial at framed, full at natural) / subjects unaware**. Not "non-standard subject pool".
- External validity splits into **representativity** (Neyman; Ch1) and **ecological validity** (Schmuckler; Ch2, Ch3).
- Ch1: the optimizer step is the **cost-aware optimal allocation** (cite Cochran 1977, Thm 5.6; don't call it "the Cochran allocation" on the loop slide). Re-optimization runs **every 2 hours** now.
- Ch3: the follow-up wave isn't in the talk; everything stops at endline.

## 5. Data and reproducibility

**`data/` is a symlink into Dropbox and is not in git** (the repo is public). Setup and rules: [`DATA.md`](DATA.md). Scripts that write into it live in `derive/`.

| Data | Location | Notes |
|---|---|---|
| US study per-cell prices, optimizer history, spend | `~/Documents/survey-sampling-with-ads/us-production/` (code), data via symlink to Dropbox `Sampling Optimization (2)/US Survey/analysis/data/production/` | Pulled read-only from the production DB. Never commit data. |
| US survey microdata, benchmarks (GSS, CPS), Prolific, LLM samples | Dropbox `Sampling Optimization (2)/US Survey/analysis/data/` | `survey_clean.dta` has recruitment order (`order`, `order_cat`). |
| MAD by n (Ch1, F5-E) | `data/mad/` | Read off thesis Figures B.10 / 2.4. Recomputing from microdata is paper work (`survey-sampling-with-ads/analysis-r/DYNAMIC_MAD_NOTES.md`), not defense work. |
| Benchmark sample sizes | `data/sample_sizes.md` | GSS 2024 total and CPS person count still unconfirmed. |
| Malaria district prices and dwelling shares (M9 D1) | `~/Documents/malaria-no-more/analysis/analysis/data/raw/ma.csv` | 2020 scoping run, per district (not per dwelling stratum). |
| Malaria targeting circles (maps) | `~/Documents/vlab-research/campaigns/output/cities.csv` | |
| Bebbo pre/post means, ITT/TOT re-estimates | `data/bebbo/` (README there) | Aggregates only, no IDs. Regressions match every thesis coefficient. |
| Bebbo original 2022 power assumptions | `data/bebbo/power-2022/` (README there) | Do not commit. |
| Bebbo app retention in the wild | `~/Documents/vlab-research/projects/bebbo/data/raw/bq-results-retention-funnel-2024-04.csv`, query in `code/app_data.R` lines 112–160 | "Retained N days" = any learning event ≥ N days after first open (one return counts). |
| Platform totals (175 studies, 41 countries, 841,660 respondents; cost per respondent across 44 studies) | `~/Documents/vlab-research/vlab.digital/scripts/data/` | As of August 2026. Ad spend only; never present as a price. |

## 6. Content still to write (no visual)

- **Lessons for practice** (synthesis, text):
  1. Define the target before the platform defines it for you.
  2. Persuasive content and reaching the right people are separate problems; measure behaviour, not clicks.
  3. Before scaling an app, ask for evidence that many people keep using it, not just a few heavy users.
- **Ch1 future work** (text): learn the stratification variables live; learn the price as a function of budget.
- **Limitations:** no slide in the talk; one backup slide, one line per chapter.
- **Opening hook:** undecided (see §2).

## 7. Things to be ready for (speaker notes / backup slides)

**Ch1**
- The US study ran in two waves, April–September (the thesis says "May–June"). There was an income screen and zip-code targeting from 27 May to 14 June, and wave 2 used Spanish-only ads.
- At the time, the optimizer was L-BFGS on the same objective (the closed form came in May 2026). The thesis says re-optimization ran every four hours; now it's every two.
- The thesis calls the price estimator "MAP", but the code computes the posterior mean. body.tex line 270 writes n/B ~ Poisson(λ); it should be n ~ Poisson(λB).
- The $0.32 per question (F6-A) was withdrawn in the vlab.digital notes; the fallback is cost per respondent: $11.60 for Meta vs $2.66 for Prolific.
- Meta vs Prolific isn't significant once weighted.
- MAD = bias + variance. It keeps falling as you recruit, and online recruitment can keep going to any sample size (decomposition is paper work, not defense).
- "No comparison against naive recruitment" (a conclusion limitation) is partly answered by Ch2's R4 (naive vs optimized).

**Ch2**
- The recall High − Low difference is **not significant (p = 0.253)**. Say "recall rose mainly among high-SES respondents".
- The SES split is post hoc (median of a PCA index). It is labelled on the slides.
- The two bednet outcomes differ slightly (household share during the campaign vs the respondent's own use in households owning a net). Campaign p-values are FDR; feed p-values are conventional.
- −56% malaria is large in relative terms but small in absolute terms (−0.9 pp on a 1.6% base). Lead with the absolute.
- Retreatment for the full sample is +5.1 pp (p < 0.10), so don't say "no average effect" for every outcome.
- Cost-effectiveness: $3.40–6.50 per recorded case is, if anything, conservative (the campaign promoted testing). The ÷22 to true cases is a national ratio; treat $0.15–0.30 as an order of magnitude. The $202k is ad spend only.
- Study districts were chosen partly because ads there were cheap (M9-C is parked in the appendix).
- The feed-experiment dots and the R5 wave dots are schematic.
- The 130M reach figure and the 3.6 impressions per reached user are national.
- The thesis analyses 79 districts; 80 were run.
- The recruitment ad shows the page "Virtual Lab"; the thesis says "Global Insights".

**Ch3**
- The model is a change score (not ANCOVA) with classical SEs.
- Two outcomes have raw p < 0.05 (activities 0.025, attitude 0.039); both become 0.157 after FDR.
- Serbia vaccine knowledge: +11.9 pp, raw p = 0.010, FDR p = 0.084.
- Activities: control +0.10, light users +0.23, heavy users (4+ days, n = 27) −0.15. So there's no dose-response.
- 23% of the control group reported using Bebbo.
- Power: the 2022 plan assumed **25% take-up** (talking point: 25% planned, 29.9% realized, but only 2.8% used it on more than 3 days). Heavy users imply about 0.014 SD ITT, which would need about 80,000 per arm. Nothing about power goes on the slides.
- Attrition: 9,715 started → 5,077 finished baseline → 1,894 finished endline. The follow-up wave is not analysed.

**Conclusion text (thesis), if asked**
- "Holds across the full at-risk population" overstates it; the feed experiment covers the recruited sample.
- "Eighty study districts" should be 79. "Over a dozen studies in equally many countries" conflicts with the deck's 44 studies / 41 countries.

## 8. Thesis text fixes found along the way (not done)

These belong in the **source paper repos**, not in `../thesis/` (which vendors the chapters): Ch1 in `~/Documents/survey-sampling-with-ads`, Ch3 in the Bebbo repo.

- **Ch1:**
  - the cost footnote at `body.tex:431` names the wrong cells;
  - the appendix table is titled "24 Countries" but has 23;
  - MAP vs posterior mean, and the Poisson line (see §7);
  - "every four hours".
- **Ch2:** figure and table numbering in the compiled PDF looks like an appendix (B.x), which collides with Ch1's appendix.
- **Ch3:**
  - take-up is given as 30%, 28% and 29.9% in different places;
  - the ceiling shares are 72/73% in the text vs 73–75% in the data;
  - the ceiling paragraph is duplicated (body.tex lines 366 and 372);
  - the attrition percentages in the text don't match the table;
  - the "a priori" power sentence was written after the fact (30%, d = 0.5);
  - the retention table labels "After N days" should be "returned at least once after N days";
  - the install window is Jan–Sep 2023, not the first eight months.
- **Conclusion:** "researchers as George Washington" should be "at"; "It's easy to image" should be "imagine".

## 9. Ground rules

- Production DB, vlab API, Gmail and Drive access is **read-only**. Never print API keys.
- Never commit data files (`.csv`, `.dta`, `.zip`). `Survey Sample Optimization.csv` contains a live API token: never commit, publish or paste it.
- Microdata with user IDs: aggregates only, never copy IDs.
- Don't edit the vendored thesis tree; fix text in the source repos. Commit or push only when the user asks.
- No new citation without a verified DOI or a fetched abstract.
- India maps on the slides use illustrative Esri state outlines; keep the "boundaries illustrative" note, or redraw on the World Bank base map used in the thesis.
