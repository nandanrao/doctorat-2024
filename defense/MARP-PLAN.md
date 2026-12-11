# Plan: move the defense deck to Marp, with locked styles and a single data layer

Written 2026-12-11 for the agent that will carry it out. Read all of it before starting.
Repo: `/home/nandan/Documents/doctorat`. Everything here lives under `defense/`.
Commit straight to `main` (no branches), one commit per phase, with the user's attribution
rules. Stage only `defense/` paths: the thesis tree has unrelated uncommitted work.

---

## 0. Context and decisions already made

**Where things stand (commit `410252c`):**
- `defense/brand/`: palette D (slate + terracotta) on warm paper.
  - `tokens.py` is the single source of truth for colour.
  - `check.py` validates it: contrast, CVD, projector washout.
- `defense/deck/`: Beamer/Metropolis deck with all 46 slides.
  - Figures are drawn by `deck/gen/fig_sNN_*.py` on `deck/gen/house.py`.
  - **This is being retired** (Phase 9). It stays in git history.
- `defense/marp/`: a 10-slide Marp trial (`trial.md`, `theme.css`, `build.sh`, `fonts/`).
  - The user prefers it over Beamer, so it is the starting point for the theme.
- `defense/SLIDES.md`: the slide-by-slide spec (what each slide shows, speaker notes, sources). §N = slide N.
- `defense/README.md`: the original handoff. §3 holds the visual conventions; parts are now outdated (see Phase 10).
- `defense/viz-brainstorm/index.html`: the brainstorm page.
  - Its HTML tables and its table-like forest plot are the **look the user wants back**: small type, generous space.

**Decisions by the user (do not revisit):**
1. **Marp, not Beamer.** It does not need to imitate Metropolis exactly.
   - Keep palette D on warm paper.
   - Title, section and closing slides should be *inspired by* Metropolis.
2. **Typography from the brainstorm page:** IBM Plex Sans for text, Source Serif 4 for titles.
3. **Font floor: 12 px on the 1280×720 slide, as a starting point.** Raise it where something reads too small.
4. **Breathing room over big type,** especially for tables and the table-like charts.
5. **Every style decision lives in one place,** and the build refuses output that breaks the rules.
6. **Figures read data only from `defense/data/`, which is a symlink into Dropbox** (decided 2026-12-11;
   see `defense/DATA.md`).
   - The repo is **public** (github.com/nandanrao/doctorat-2024). `defense/data` is gitignored, and git never
     follows the link, so no data can be committed by accident. A clone without the link has no data.
   - External sources get derive scripts. The **scripts live in git** (`defense/derive/`) and write small
     aggregates **into `defense/data/` (Dropbox)**.
   - Numbers quoted from the thesis become YAML files in `defense/data/thesis/` (Dropbox too), each with its
     source, not literals in scripts.
7. **Colour carries two meanings only:**
   - `chp` (terracotta) = platform / connected / high SES / price.
   - `tgt` (slate) = target / low SES.
   - Everything else is ink or grey.
   - Malaria maps and timelines: treated = filled ink, control = hollow grey (`neu`).
   - Ch3 (Bebbo) uses neither hue.
8. **Only numbers from the thesis or papers it cites.** Anything else is flagged; never invented.
   - Say "FDR", never "BH".
   - "Benjamini–Hochberg" is named once, in a model line.
   - No dual axes. Anything not drawn from data is tagged "schematic".

**Data commit policy: decided.** Nothing under `defense/data/` is ever committed. It is a Dropbox
folder (`~/Dropbox/Research/doctorat-defense/data`) linked into the repo. Git holds only code (derive
scripts, generators) and rendered output (figure SVGs, the PDF). Before committing rendered output, make
sure it shows nothing beyond what the slide shows: aggregates, no identifiers. **Never commit
individual-level data**, and never copy a file from `data/` into the tracked tree.

---

## 1. Target layout

```
defense/
  brand/                      unchanged role: tokens.py (+ fonts, sizes), check.py, build_palettes.py
  data/
  data/ -> ~/Dropbox/Research/doctorat-defense/data      SYMLINK, gitignored (DATA.md: setup)
    README.md                 inventory: every file, its source, status, which slides use it
    thesis/*.yaml             numbers quoted from the thesis / cited papers
    derived/*.csv|json        aggregates written by derive scripts
    mad/, bebbo/, malaria/    existing; fold into derived/ in Phase 3
  derive/                     IN GIT: one script per external source; reads outside the repo, writes data/
    bebbo/                    pre_post_means.py, itt_tot.py (already moved here)
  DATA.md                     IN GIT: what data/ is, how to set up the link on a new machine
  slides/
    slides.md                 SOURCE of the deck (Marp markdown) — the only file edited for content
    theme/defense.css         the only stylesheet (hand-written, uses only var(--…) tokens)
    theme/tokens.css          GENERATED from brand/tokens.py — never edit
    theme/fonts/              IBM Plex Sans 300/400/400i/500/600, Source Serif 4 400/600 + OFL.txt for each
    gen/house.py              drawing kit (moved from deck/gen, recalibrated, see Phase 2)
    gen/fig_sNN_<slug>.py     one generator per data/explainer figure
    gen/tables.py             data/thesis/*.yaml -> build/tables/<name>.html
    figs/                     GENERATED svg (gitignored? no: commit them, they are small and make review easy)
    assets/                   screenshots/photos (from deck/assets, viz-brainstorm/assets)
    build.py                  the build: tokens -> figures -> tables -> assemble -> marp -> checks
    checks/                   check scripts (overflow, fonts, colours, sizes, lint)
    package.json + lock       pins @marp-team/marp-cli (4.5.1, the version tested) and puppeteer-core
    dist/                     GENERATED: defense.pdf, defense.html, contact sheets (gitignore except defense.pdf)
    README.md                 how to edit and build
  MARP-PLAN.md                this file
```

`slides.md` should stay readable. Each slide is a heading, a figure, a table include or
maths, plus notes. Styling never appears in it.

---

## 2. Phase 1: scaffold `defense/slides/` and lock the theme

1.1 **Create the folders** above. Copy the trial files across:
   - `marp/theme.css` becomes `slides/theme/defense.css`;
   - `marp/fonts/*` goes to `slides/theme/fonts/`.

   Delete `defense/marp/` in the same commit; its trial content is superseded.

1.2 **Font licences.** Add `OFL.txt` for IBM Plex Sans and for Source Serif 4. Both are SIL OFL 1.1; take the
   texts from the fonts' upstream repos or Google Fonts. The TTFs in `marp/fonts/` are static instances
   downloaded from the Google Fonts CSS API on 2026-12-11. Plex 300/400/400i/500/600 and Serif 400/600 are
   enough. Add Serif 400 italic only if a slide needs it.

1.3 **Tokens → CSS.**
   - Extend `brand/tokens.py`:
     - `font_sans = 'IBM Plex Sans'`, `font_serif = 'Source Serif 4'` (Fira is gone);
     - weights: body 400, emphasis 500, strong 600;
     - the **slide type scale in px at 1280×720:** floor 12, note 14, small 16, body 24, h2 (frame title) 40,
       h1 (section) 48, title 54, big number 56;
     - the **figure scale** (Phase 2).
   - Write `brand/build_tokens_css.py`, or extend `build_palettes.py`, to emit
     `slides/theme/tokens.css`:
     - every named colour and ramp as `--name` (`T.css_vars()` already does most of this);
     - the type scale as `--fs-floor` … `--fs-title`;
     - the fonts as `--sans`/`--serif`.
   - `defense.css` must use only `var(--…)`. **No hex literal, no raw px font-size outside tokens.css**;
     the colour/size check enforces this.

1.4 **Theme components.** Keep the trial's look; it was approved. Every component is a `class:`
directive or a fixed HTML wrapper; nothing else.

   | Component | Use |
   |---|---|
   | default | frame title (h2, Source Serif 600, a short terracotta hairline under it) + content area |
   | `title` | title slide: serif title, grey subtitle, a full-width terracotta rule, author block |
   | `section` | section divider: serif h1, grey subtitle, a progress rule (terracotta fill `--p`, grey track) |
   | `standout` | ink background, paper text (Thank you, maybe questions) |
   | `figure` (default for an image-only slide) | the figure fills the content area 1152×560 |
   | `table` | regression table (`table.reg`) + `.note` line |
   | `model` | display maths + a term glossary (borderless two-column table) |
   | `cols` | two columns (maths left, figure right: slide 6), `<div class="cols">` with two children |
   | `text` | bullet slides (Future work, Lessons for practice) |

   - **Known bug:** the section progress fill did not render in the trial. `<!-- _style: "--p: 20%" -->`
     seems not to reach the pseudo-element. Fix it, e.g. `_class: section p20` with classes p0…p100
     generated in tokens.css, or set the variable on `section.section` via a scoped `<style scoped>`.
     Verify visually.
   - Page numbers: bottom right, `--mut`, 18 px. Hidden on title, section and standout slides.
   - Figure slides: the figure sits in the content area. The page number must not overlap the figure:
     reserve the bottom 40 px.

1.5 **Pin the toolchain.**
   - `slides/package.json` with exact versions: `@marp-team/marp-cli` 4.5.1 (installed globally under
     `~/.nvm/versions/node/v24.21.0`) and `puppeteer-core`, plus a committed `package-lock.json`.
   - Build with `npx marp`, never the global binary.
   - Chrome: `CHROME_PATH=/usr/bin/google-chrome-stable` (version 154 at writing). Record the version in the
     build log.
   - Always pass `--no-stdin`. Without it Marp waited on stdin and hung or skipped conversion twice in
     background shells. Wrap every Marp call in a timeout (90 s).

**Done when:** `python3 slides/build.py` turns a 5-slide `slides.md` (title, section, figure, table,
model) into `dist/defense.pdf`, and the PDF matches the trial's look with the section fill working.

---

## 3. Phase 2: recalibrate the drawing kit for Marp

2.1 **Move the kit.** `deck/gen/house.py` and all `fig_*.py` plus `ch2map.py` go to `slides/gen/`
(use `git mv` to keep history).

2.2 **One scale, 1:1 with the slide.**
   - Default canvas **1152×560**: the content area of a 1280×720 slide below the title. 1 SVG px = 1 slide px.
   - Full-bleed figures (maps) may use 1280×620 or similar via a `figure-wide` class; keep this rare.
   - Figure type scale in px, at 1:1:

     | Name | px |
     |---|---|
     | `floor` | 12 (sources, "schematic", footnotes) |
     | `note` | 14 |
     | `tick` | 15 (ticks, axis titles, column sub-heads) |
     | `label` | 17 (row labels, direct labels, values) |
     | `head` | 21 (block names / outcome names) |
     | `big` | 34 (one headline number) |

   - These are the proportions of the approved table-like forest (`deck/gen/fig_s26_survey_outcomes.py`,
     which already uses 15/16/17/21 on 1152×560). Make that script the **new reference figure**.
   - Put the scale in `tokens.py` (`fig_sizes`). `house.py` reads it, and the `assert px >= FLOOR` stays.
   - Strokes: data ≥ 2 px, hairlines ≥ 1 px.

2.3 **Fonts in figures: inline the SVGs.**
   - Problem: an SVG shown as `<img>` cannot use the page's `@font-face`, so Chrome falls back to
     fontconfig. That is why the trial needed `FONTCONFIG_FILE`, and it breaks silently on another machine.
   - Fix: `build.py` replaces each `![](figs/x.svg)` with the SVG's markup inline, so the theme's
     `@font-face` applies.
     - Prefix every `id="…"` and `url(#…)`/`href="#…"` with the figure name; maps use clipPaths and
       markers, so ids would collide.
     - Strip the XML prolog.
   - `rsvg-convert` is then only for optional per-figure PNG previews.
     - Keep `brand/fonts.conf`, but point it at `slides/theme/fonts`.
     - Remove the Fira line once nothing needs it.
   - `house.py`: `FONT` = `T.font_sans`. Drop the `DECK_FONT`/`DECK_FIGS`/`DECK_FONTCONF` overrides; they were
     only for the trial. Output: `slides/figs/<name>.svg`; no PDF.
   - `fig_s45` measures text width with PIL to wrap lines. Point it at
     `slides/theme/fonts/IBMPlexSans-{400,500}.ttf` through a helper in `house.py` (`house.measure(text, px,
     weight)`), so any script can wrap text correctly.

2.4 **Glyph coverage.**
   - Plex has no `∝`; check `√`, `≈`, `₹`, `−`, `×`, `·` and `≥` too.
   - In Beamer, `∝` and `√` fell back to FreeSans on slides 5 and 7.
   - Add `house.check_glyphs(text)`: it uses fontTools on the TTF's cmap and fails the build on any missing
     codepoint. Rephrase labels ("n proportional to …"), or draw the symbol as a path.

**Done when:** every `fig_*.py` writes an SVG into `slides/figs/` at the new scale, with no font or glyph
errors, and a contact sheet of all figures exists in `dist/contact-figs.png`.

---

## 4. Phase 3: the data layer

3.1 **`defense/data/README.md`: the inventory.** One row per file:

| Column | Content |
|---|---|
| path | the file |
| what | what it holds |
| produced by | derive script / hand-entered from thesis / digitized |
| source | exact path, table name and column, or paper and page |
| status | `thesis` (appears in the thesis), `cited-paper`, `derived-raw` (computed from raw data, not in the thesis), `digitized`, `not-in-thesis` |
| used by | slide numbers |

3.2 **Thesis numbers → `data/thesis/*.yaml`.** Move every literal now typed into a figure script or
table. Each entry carries `source:`, e.g. `tables/survey_outcomes_bySES.tex, col 2`.

| File | Contents | Today in | Thesis source |
|---|---|---|---|
| `survey_outcomes.yaml` | 4 outcomes × (All, High, Low) b/se/stars, T×High + FDR p, control mean, N, period | fig_s26 + main.tex slide 27 | survey_outcomes_bySES, bednets_ols col 3, fever_malaria_panel col 1, malaria_xsection cols 3–4 |
| `clinic_did.yaml` | 3 specs × (All, Urban, Rural) b/se/stars, baseline means, N | main.tex slide 29 | tables/incidence_dd.tex |
| `clinic_event_study.yaml` | 3 panels × periods, b + CI | fig_s28 | status `digitized` from figures/incidence_dd_trends.pdf |
| `ad_recall.yaml` | All/High/Low b/se/stars, T×High p, control means, N | fig_s30 + slide 31 | mnmadrecall_ols(_heterogeneous).tex |
| `feed_experiment.yaml` | campaign reference row + feed rows, All/High/Low, control means, N | fig_s34 + slide 35 | survey_outcomes_bySES, bednets_careseeking_individual, bednets_ols |
| `malaria_correlates.yaml` | solid −0.056, semi +0.031, N 7,548, ≈55% | fig_s20 | tables/malaria_correlates.tex |
| `cost_effectiveness.yaml` | ours (recorded $3.40–6.50; "true" ÷22, status `not-in-thesis`), Conteh benchmarks, Athey comparators | fig_s36, fig_s37 | Conteh et al. 2021; Athey et al. 2023 p. 2; **re-check against the PDFs** |
| `ch1_comparison.yaml` | Meta/Prolific/LLM MAD and cost, GSS range | fig_s11 | ch1 body.tex 55/57/525/567/590 |
| `ch1_by_domain.yaml` | 7 domains × 3 samples MAD | fig_s12 | body.tex 529 / Figure 2.7 |
| `bebbo_funnel.yaml` | 1,020 / 561 / 305 / 131 / 29, 76% gone | fig_s39 | descriptives "Treatment Takeup" |
| `bebbo_retention.yaml` | our study vs wild, 30-day and 1/30/60/90-day | fig_s44 | thesis App Engagement / Retention Funnel tables |
| `bebbo_itt.yaml` | (if not already in data/bebbo/itt_tot.csv: keep the CSV, document it) | fig_s41 | ch3 Findings tables |
| `price_posterior_sim.yaml` | the simulated paths for slide 6 (status `simulated`, seed + generator noted) | fig_s06 | viz-brainstorm/gen/f2.py, adopt venv |

   **The rule:** a chart and the table on the next slide read the same YAML, so they cannot disagree.
   Write `data/thesis/schema.md`, or a small validator in `build.py`, so a missing field fails the build.

3.3 **Derive scripts → `data/derived/`.** Each one reads the external source, writes **aggregates only**,
prints a summary, and records the source path and date in a sidecar `<name>.meta.json` (source path, git
commit of the source repo if any, row count, date).

| Script | Reads (outside repo) | Writes | Slides |
|---|---|---|---|
| `derive/ch1_cells.py` | `~/Documents/survey-sampling-with-ads/us-production/data/derived/{cell_costs,optimum_vs_actual}.csv` (Dropbox) | `ch1_cell_costs.csv`, `ch1_optimum_vs_actual.csv` | 8, 9 |
| `derive/ch1_mad.py` | (already in repo: `data/mad/*.csv`; just move + meta) | `ch1_mad_*.csv` | 10 |
| `derive/vlab_ad_cost.py` | `~/Documents/vlab-research/vlab.digital/scripts/data/ad-cost.json` (percentiles only, 44 studies; "never present as a price") | `vlab_ad_cost.json` | 13 |
| `derive/mnm_geography.py` | `~/Documents/vlab-research/campaigns/output/cities.csv`, `individual-for-balance.csv` (**individual-level: aggregate to district arm only**), the Esri `Demographics_of_India.shp` via ogr2ogr | `mnm_circles.csv` (lat, lng, radius, district, arm, lookalike flag), `mnm_states.geojson` (simplified, 3 states + India outline) | 16–19, 22 |
| `derive/mnm_districts.py` | `~/Documents/malaria-no-more/analysis/analysis/data/raw/ma.csv`, `final/responses/malaria-no-more.csv`, `raw/final-clusters.csv` (**individual-level: write per-district/per-month aggregates only**) | `mnm_district_price_mix.csv`, `mnm_kutcha_by_district_month.csv` (replaces `data/malaria/s23_kutcha_by_district.csv`), `mnm_wave_dates.csv` | 22, 23, 24 |
| `derive/bebbo/` | already there: `pre_post_means.py`, `itt_tot.py` (read the Bebbo project data, write `data/bebbo/`) | keep; optionally move outputs under `data/derived/` | 41–43 |

   The feed-experiment dot map (17, 18) draws 1,542 dots. Their per-district counts are a proxy and their
   arms are random. Keep that as a seeded step inside the figure script, tagged "positions schematic".
   Keep the counts in YAML (804/738, thesis Table A).

3.4 **Commit policy.** Settled (§0): `data/` is never committed. The derive scripts and `DATA.md` are.
Keep `DATA.md`'s setup section current when the Dropbox layout changes.

3.5 **Figure scripts read only `defense/data/`.**
   - Any `expanduser('~/Documents/…')` or absolute path in `slides/gen/` fails the lint (Phase 7).
   - A missing derived file fails with a message naming the derive script to run.

**Done when:** `grep -rn "Documents/" slides/gen` is empty, every figure builds from `defense/data/`,
and `data/README.md` lists every file with a status.

---

## 5. Phase 4: port the slides

Slide numbers follow `SLIDES.md`. Current generators are in `deck/gen/` (moving to `slides/gen/`).
"Data" names the Phase 3 file the script must read.

| # | Title | Type | Generator / content | Data | Notes |
|---|---|---|---|---|---|
| — | Title | `title` | — | — | thesis title "Representativity and Ecological Validity in Online Studies", "PhD defense", Nandan Rao, UAB · Advisor: Caterina Calsamiglia |
| — | Opening hook | text | placeholder | — | **undecided** (README §2): leave a visible `[Opening hook]` placeholder |
| — | Outline | text | 5 sections | — | optional; Metropolis had one |
| 1 | What external validity means here | figure | fig_s01 | explainer | the card asked for four full references at floor size at the bottom: add them as a `.note` line under the figure |
| 2 | The Harrison–List ladder | figure | fig_s02 | explainer | |
| 3 | Zoom into "natural" | figure ×3 (build) | fig_s03 `build(step)` → -a, -b, -c | explainer | three consecutive slides, identical title |
| 4 | Two textbook problems | model/cols | MathJax | — | LaTeX in deck/main.tex slide 4; ∝ appears in math (fine in MathJax) |
| 5 | Toy example | figure ×2 | fig_s05 -a, -b | computed in script | fix the `∝`/`√` labels (glyphs) |
| 6 | Price as a posterior | cols | maths left (MathJax, see main.tex), fig_s06 right | `price_posterior_sim.yaml` | figure canvas for a 0.58-width column (≈660×560) |
| 7 | The loop, every 2 hours | figure | fig_s07 | explainer | cadence: production every 2 h, thesis says 4 h: **open question** |
| 8 | US design: 72 cells, real prices | figure | fig_s08 | `ch1_cell_costs.csv` | range disagrees with thesis: **open question** |
| 9 | How close did we get? | figure | fig_s09 | `ch1_optimum_vs_actual.csv` | 70/72, 1.1%, 2.6% (SLIDES.md §9 says 8.6%: that is the ad-cost-only number) |
| 10 | MAD falls as we recruit | figure | fig_s10 | `ch1_mad_*.csv` | stratification line is slate: **user to confirm**, proposed grey |
| 11 | Meta vs Prolific vs LLM twins | figure | fig_s11 | `ch1_comparison.yaml` | |
| 12 | By domain | figure | fig_s12 | `ch1_by_domain.yaml` | |
| 13 | What a respondent costs, 44 studies | figure | fig_s13 | `vlab_ad_cost.json` | "Advertising only" footer stays |
| 14 | Future work | text | — | — | "Learn the stratification variables live…" + `[two more lines]` placeholder |
| 15 | Two designs, back to the ladder | figure | fig_s15 (= s03 step c) | explainer | |
| 16 | Campaign evaluation: three clicks | figure ×3 | fig_s16 -a/-b/-c | `mnm_circles.csv`, `mnm_states.geojson` | campaign = terracotta wash; treated = solid chp circles; control = hollow neu |
| 17 | Feed experiment: same circles, 1,542 people | figure | fig_s17 | same + YAML counts | "positions schematic" |
| 18 | (optional) Both side by side | figure | fig_s18 | same | user may cut |
| 19 | The survey and where we ran it | figure | fig_s19 (embeds `assets/s19-ad.jpg`, `s19-chatbot.png`) | `mnm_circles.csv` | **the chatbot screenshot shows a full phone number: blur it** (user decision pending; default: blur). "Virtual Lab" vs "Global Insights" page name and ₹300 vs $2.60–3.60: open questions |
| 20 | Dwelling type as a risk proxy | figure | fig_s20 | `malaria_correlates.yaml` | |
| 21 | How we stratified | figure | fig_s21 | explainer + config numbers | 70/30 from the cross-section config, not the thesis: **flag** |
| 22 | Price and dwelling mix per district | figure | fig_s22 | `mnm_district_price_mix.csv` | |
| 23 | Did the boost work? | figure | fig_s23 | `mnm_kutcha_by_district_month.csv` | raw pre-cleaning data: **flag** |
| 24 | The waves, against the ads | figure | fig_s24 | `mnm_wave_dates.csv` + YAML | feed flight position approximate (labelled) |
| 25 | The model | model | MathJax + glossary (main.tex slide 25) | — | |
| 26 | Survey outcomes | figure | fig_s26 (**reference figure**) | `survey_outcomes.yaml` | |
| 27 | Survey outcomes: the table | table | tables.py | `survey_outcomes.yaml` | full footnote restored (the Beamer cut is no longer needed) |
| 28 | Clinic records: event study | figure | fig_s28 | `clinic_event_study.yaml` | Urban −9.1 vs −6.1…−7.0 in the DiD: note in speaker notes |
| 29 | Clinic records: the DiD table | table | tables.py | `clinic_did.yaml` | |
| 30 | Ad recall | figure | fig_s30 | `ad_recall.yaml` | |
| 31 | Ad recall: the table | table | tables.py | `ad_recall.yaml` | |
| 32 | Feed experiment: what it is for | figure | fig_s32 | explainer | |
| 33 | Feed experiment: timeline | figure ×3 | fig_s33 -a/-b/-c | explainer (dates from thesis) | |
| 34 | Feed experiment: results | figure | fig_s34 | `feed_experiment.yaml` | redo in the s26 table-like style (same family) |
| 35 | Feed experiment: the table | table | tables.py | `feed_experiment.yaml` | |
| 36 | Cost-effectiveness vs malaria interventions | figure | fig_s36 | `cost_effectiveness.yaml` | re-check benchmarks against Conteh 2021 |
| 37 | Cost-effectiveness vs other campaigns | figure | fig_s37 | `cost_effectiveness.yaml` | re-check against Athey 2023 |
| 38 | The encouragement design | figure | fig_s38 | explainer | |
| 39 | Who used the app | figure | fig_s39 | `bebbo_funnel.yaml` | |
| 40 | The model | model | MathJax + glossary (main.tex slide 40) | — | |
| 41 | Results: no detectable effect | figure | fig_s41 | `data/bebbo/itt_tot.csv` | redo in the s26 table-like style |
| 42 | Sanity check: the raw data | figure ×2 | fig_s42 -a/-b | `data/bebbo/pre_post_means.csv` | pooled "encouraged" mean not printed in thesis: **flag** |
| 43 | The ceiling problem | figure | fig_s43 | `pre_post_means_dist.csv` | 73/75 vs thesis 72/73 vs table 74/75: **open question** |
| 44 | Retention: our users vs the wild | figure | fig_s44 | `bebbo_retention.yaml` | |
| 45 | What the three studies add | figure | fig_s45 | explainer | "70 of 72 cells" not in thesis: **flag** |
| 46 | Future: the feed experiment, replicated | figure | fig_s46 | explainer | |
| — | Lessons for practice | text | `[line 1–3]` placeholders | — | README §6 |
| — | Thank you | `standout` | — | — | |
| — | Backup | section + slides | Ch1 sample cap (Σnₕ ≤ N_d → Neyman again) | — | |

Section dividers come before slides 1 (Opening), 4 (Survey sampling with ads), 15 (Malaria: a Facebook
campaign), 38 (Bebbo: a parenting app) and 45 (Synthesis). Set the progress fills by position.

**Builds:**
- A build is consecutive slides with the same title. Add a tiny `slides.md` convention that `build.py` expands:
  `![build](figs/s03-zoom-into-natural-{a,b,c}.svg)` becomes three slides with the same heading and notes.
- The PDF then has one page per step. That is correct for presenting from PDF.

**Speaker notes:**
- Port each slide's notes from SLIDES.md: the "Notes", "Suggested speech" and caveats.
- Use Marp presenter-note comments (`<!-- … -->` after the slide content).
- Keep sources as a last note line ("Source: …"). Do not put them on the slide unless the slide already carries a source line.

**Re-layout while porting.** Every figure must be looked at as a PNG at slide size. Plex is wider than
Fira, so labels that fit before may now collide or overflow. Fix in the script, not by shrinking below the scale.
Apply the user's stated preference: smaller type, more space. When in doubt, compare against the brainstorm's
rendering of the same card (`viz-brainstorm/index.html`, card id in SLIDES.md).

---

## 6. Phase 5: tables

5.1 **`gen/tables.py`** renders `data/thesis/*.yaml` into `build/tables/<name>.html` in the `table.reg`
markup proven in `marp/trial.md`:
- a header row; High SES / Low SES headers coloured `.hi`/`.lo`;
- grey section rows; a faint rule between sections;
- outcome cell `<b>name</b><small>description</small>`;
- estimate cells `estimate<sup>stars</sup><small>(se)</small>`, with `<span class="s">` (weight 600) when
  significant;
- control cell grey, with N below.

**Significance rule** (from the brainstorm original):
- bold an estimate if p < 0.05 (`**` or `***`);
- bold an interaction if FDR p < 0.05;
- otherwise leave it regular.

5.2 **`slides.md` includes a table** with `<!-- table: survey_outcomes -->`, which `build.py` replaces with the
HTML plus its `.note`. The `.note` text lives in the YAML (`note:`).

5.3 **Spacing** comes only from `defense.css` (`table.reg`). The approved values from the trial:
- font 21 px, sub-lines 17.5 px, section rows 17 px;
- cell padding 11/14/12 px;
- top/bottom rules 2.5 px ink, header rule 1.2 px ink, section rule 1 px `--rule`.

Move these into tokens (`--tbl-*`) so they are named.

5.4 **Numbers** use `font-variant-numeric: tabular-nums` (already in the theme). Use real minus signs (U+2212)
in tables.py output.

**Done when:** slides 27, 29, 31 and 35 render from YAML, and each matching chart (26, 28, 30, 34) reads the
same YAML. A test changes one number in a YAML and confirms both the chart and the table change.

---

## 7. Phase 6: maths

- Marp `math: mathjax`. MathJax renders TeX-style (Computer Modern) maths as SVG.
  - That is acceptable; the trial was approved with it.
  - Optional upgrade: a MathJax font closer to Source Serif. Only if the user asks.
- Port the three model/maths slides (4, 25, 40) and slide 6's left column from `deck/main.tex`.
  - Keep the glossary as a borderless two-column markdown table inside `<div class="terms">`; the trial's markup works.
- Display maths at 40 px (theme). Inline maths inherits the text size.

---

## 8. Phase 7: checks (the build fails on any of these)

`build.py` runs them after producing `dist/defense.html` and `dist/defense.pdf`. Each prints the
slide number and element at fault.

1. **Overflow.**
   - Load `dist/defense.html` in headless Chrome (puppeteer-core, `CHROME_PATH`).
   - For each `section`, fail if `scrollHeight > 720` or `scrollWidth > 1280`.
   - Fail if any descendant's bounding box leaves the section.
   - Fail if any text element's box intersects the page-number box.
   - Marp clips silently, so this is the main guard.
2. **Fonts.**
   - `pdffonts dist/defense.pdf` may list only IBMPlexSans-*, SourceSerif4-*, and whatever MathJax emits.
     MathJax emits SVG paths, so normally no font at all.
   - Any other family (FreeSans, DejaVu, Fira, LMRoman) fails.
3. **Colours.**
   - Collect every hex/rgb in `defense.css`, the generated tables, `slides.md` and `figs/*.svg`.
   - Each must equal a token value in `tokens.py`, case-insensitive. Images (`assets/`) are exempt.
4. **Sizes.**
   - In the rendered HTML, compute every text node's font-size. Fail below `--fs-floor` (12 px).
   - The figure kit already asserts at draw time. The HTML check also catches figures because they are inlined.
5. **Lint `slides.md`.** No `style=`, no hex colours, no `<font>`, no raw `<img>` outside the include syntax.
   Every slide has a title, except title/section/standout.
6. **Data paths.** No absolute or home paths in `slides/gen/*.py`; derived files have a `.meta.json`.
7. **Glyphs.** Every character in slide text and figure SVGs exists in the font that renders it (fontTools cmap).
8. **Palette.** Run `brand/check.py` (the existing validator) as part of the build.

Also write `dist/contact.png`, a contact sheet of all pages at about 50 dpi, for a quick review after each build.

---

## 9. Phase 8: build and preview

- `python3 slides/build.py`: everything (tokens → figures (only stale ones: compare the mtime of each script
  and its data files against the svg) → tables → assemble `build/slides.md` → Marp HTML + PDF → checks →
  contact sheet).
- `python3 slides/build.py --watch`: Marp `--watch`/`--server` on the assembled file for live editing.
  Rebuild a figure when its script changes.
- Document both in `slides/README.md`, along with "how to change a colour", "how to change a number",
  "how to add a slide" and "how to add a figure".

---

## 10. Phase 9: retire Beamer, update docs

1. **Delete `defense/deck/`** once the Marp deck reaches parity, meaning every slide in the Phase 4 table is
   present and the checks pass. Its generators have already moved (`git mv` in Phase 2), and `assets/` too.
   The commit message should say Beamer is retired and point to `410252c` for the last Beamer state.
2. **`brand/`:**
   - Stop generating `defense-colors.sty` (remove it and its generation from `build_palettes.py`).
   - Keep `palette-test.*` and `compare-palettes.*` as historical artefacts, or delete them. Ask; default:
     keep, with a README note that they are Beamer-era.
   - Update `brand/README.md`: fonts are now Plex/Source Serif, and slides are Marp.
3. **`defense/README.md` §3:**
   - fonts: Source Serif titles, Plex text;
   - colour tokens: point to `brand/tokens.py`, remove the old hexes;
   - add a pointer to `slides/README.md`.
4. **`SLIDES.md`:** after the notes move into `slides.md`, mark SLIDES.md as the historical spec, or
   regenerate it from `slides.md`. Default: add a header line saying `slides/slides.md` is now the source.
5. **Memory:** update `defense-beamer-style.md` in the auto-memory, or replace it with `defense-marp-style.md`.
   Record Marp, Plex/Source Serif, the 12 px floor, the data-layer rule, and that Beamer is retired at `410252c`.

---

## 11. Open questions for the user (do not resolve silently; collect and ask)

Data and wording discrepancies found while redrawing. The figures currently show the value in **bold**.

1. **Slide 8.** Thesis: $0.70–$20, average $6.30. Data: **$0.90–$19.42, average $5.95** (raw 1,534 vs cleaned 1,447?). Which does the slide quote?
2. **Slide 43.** Ceiling share: thesis text 72%/73%, descriptives table 74%/75%, data **73%/75%**.
3. **Slide 19.**
   - The ad screenshot shows the page "Virtual Lab"; the thesis says "Global Insights".
   - The ad offers ₹300 of credit (≈$4); the thesis text says $2.60–3.60.
   - The chatbot screenshot shows a full phone number: blur it?
4. **Numbers not in the thesis text:**
   - "70 of 72 cells within ±25%" (slides 9, 45)
   - "true cases $0.15–0.30" (slide 36)
   - July/August kutcha medians 17%/23% from raw responses (slide 23)
   - the 70/30 quota (slide 21)
   - pooled "encouraged" means (slide 42)
5. **Slide 7.** Loop cadence: production every 2 h, thesis every 4 h.
6. **Slide 24.** The feed experiment's ad flight dates are unknown; drawn approximately and labelled.
7. **Slide 24.** Baseline form opened 23 Jul 2020; the thesis says panel recruitment began in August.
8. **Slide 10.** The stratification line is slate (read as "targeting worked"); proposed grey.
9. **Slides 36 and 37.** Benchmarks were copied from the brainstorm script and not re-checked against Conteh 2021 / Athey 2023.
11. **Opening hook, Future work lines, Lessons for practice:** text not yet written (user's call).
12. **Ch2 length:** 23 slides for ~15 minutes; each result has both a chart and a table. The user will pick one per pair.

---

## 12. Gotchas learned so far

- **Marp:**
  - Always `--no-stdin` and a timeout. Use `--html --allow-local-files`.
  - It lives at `~/.nvm/versions/node/v24.21.0/bin/marp`, not on the default PATH of non-interactive shells.
    `/usr/bin/node` is v22 without npm; nvm has v22.23.3 and v24.21.0.
- **Chrome:** `/usr/bin/google-chrome-stable`. There is no `chromium`.
- **Markdown:** a line of `---` or more dashes inside a slide is a slide separator. Use `<hr>` for a rule.
- **Maths:** `$…$` inside raw HTML blocks is not rendered. Put maths in markdown (e.g. a markdown table inside a `<div>` with blank lines around it).
- **SVG as `<img>`:** it ignores the page's fonts. Inline it (Phase 2.3).
- **Fonts:**
  - Downloaded fonts are static instances, so weights are separate files. Plex has no `∝`.
  - Fira was in `~/texmf/fonts/opentype/public/fira/`, invisible to fontconfig; hence `brand/fonts.conf`.
- **Figure scripts:**
  - `fig_s23` caches its aggregate when pandas is present and otherwise reads the cache. Replace this with
    the derive script.
  - `fig_s19` embeds the screenshots as base64. Blur the phone number in `assets/` itself, not in the figure.
  - `fig_s15` imports `build('c')` from `fig_s03`. Keep them identical.
  - `ch2map.py` caches an ogr2ogr dissolve in the system temp dir. Replace this with `mnm_states.geojson` from the derive script.
- **The brainstorm page (`viz-brainstorm/index.html`):** do not re-run its generators. They rewrite the page.
  Read numbers from them only.

---

## 13. Definition of done

- `python3 defense/slides/build.py` on a clean checkout with the Dropbox link set up (DATA.md) produces
  `dist/defense.pdf` with no check failures. Without the link it fails with a message pointing to DATA.md.
- Every slide in the Phase 4 table is present, in order, with its builds and speaker notes.
- Colours, fonts and sizes come only from `brand/tokens.py` via `tokens.css` and `house.py`. No figure script
  reads outside `defense/data/`. Every number has a recorded source and status.
- `defense/deck/` and `defense/marp/` are gone; the docs and memory are updated.
- The user has the §11 list, with what each slide currently shows.
- One commit per phase on `main`, each building cleanly.
