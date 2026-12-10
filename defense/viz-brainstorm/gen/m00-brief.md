# M00 brief: the two designs of the malaria chapter (shared by all M00 builders)

## Context
PhD defense on external validity (45 min). Chapter 2 is a malaria-prevention ad campaign by Malaria No More (MNM) on
Facebook/Instagram in India, evaluated two ways. The committee has just heard Ch1 (stratified survey recruitment with ads).
Ch2 opens with two slides:
1. **Ladder slide** (already exists, "O3z"): both designs are natural field experiments on the Harrison–List ladder; they differ
   in who is treated (the platform vs us) and in the stimulus. Not your job.
2. **The scale slide (your job):** make concrete, visually, what each design is and how big it is.

## The two designs (use exactly these names on slides)
- **Campaign evaluation.** MNM's digital team ran the real national campaign ("Bite Ko Mat Lo Lite") across 22 states,
  optimized by Meta for engagement. We changed almost nothing: in three states (Uttar Pradesh, Jharkhand, Chhattisgarh)
  we drew geofenced circles around towns in 79 districts; 39 districts' circles kept the campaign (treated), 40 districts'
  circles were cut out of it (control). The comparison happens ONLY inside the circles; the rest of India is just the campaign
  running and is not part of the study. Campaign live in study states Aug 19 2020 – Jan 6 2021. ~130M users reached
  (national; from the chapter's conclusion), 3.6 impressions per reached user, >45M actions, US$202k ad spend (national).
  Measured with surveys of people recruited in those circles (panel N=5,201; cross-section N=3,052) and clinic records (HMIS).
- **Feed experiment.** Mar–Apr 2021, after the campaign ended. We took respondents recruited with our survey ads in the same
  circles (cross-section respondents who agreed to be recontacted + new March recruits), randomized INDIVIDUALS to
  treatment/control, and showed the treated group MNM's best-performing ads via a Meta Custom Audience (remarketing) for
  two weeks: ~90% of the treated reached, 4.9 ads per person on average. Follow-up survey two weeks later. Final N = 1,542.

## The key visual problem (from the author)
The existing map `/home/nandan/Documents/doctorat/thesis/chapters/02-malaria/figures/india-targeting-ad-campaign-with-holes.png`
(national campaign in dark blue, control circles cut out) is loved: it shows "this is just what the digital team runs, at
scale". BUT it implies the treatment group is all of blue India, whereas the actual comparison is treated circles vs control
circles (see `Clusters.png` / `clusters_wb.pdf` in the same folder: green = treated, red = control). The fix we agreed:
zoom into the three states; blue stays as faint background; treated circles = the campaign showing through (e.g. green
outline over blue), control circles = punched-out holes (e.g. white with red outline). Key caption: "we only compare inside
the circles; blue elsewhere is the campaign, not the study."
For the feed experiment, same India outline and same circles, NO blue (campaign over), and people as dots mixed
treated/control inside each circle (individual randomization) vs whole circles coloured (cluster randomization).
Scale: ~130,000,000 reached vs 1,542 people: about five orders of magnitude; big type beats charts.
Intended build: click 1 blue India + 130M; click 2 zoom, circles go green/red; click 3 feed-experiment map + 1,542.

## Data you can use (read-only; do not modify these files)
- Circles: `/home/nandan/Documents/vlab-research/campaigns/output/cities.csv` (≈400 circles: distname, state, rad [km], lng, lat,
  disthash, creative_group). `creative_group` is 'hindi' (60 districts) or 'exclusions' (20 districts): that is NOT obviously
  the 39/40 treatment split, so do not assume it. Other circle files in the same folder: base-cities.csv, malaria-cities.csv.
- `/home/nandan/Documents/vlab-research/campaigns/individual-for-balance.csv` has per-respondent rows with `clusterid`
  (= disthash) and `treatment`. It contains user IDs: use ONLY aggregates (counts per cluster × treatment), never copy IDs
  anywhere. Verify what `treatment` means (district assignment? individual?) and whether 39 vs 40 districts reproduce.
- If you cannot find a reliable district→treatment assignment, colour circles by tracing nothing: say so, and draw the
  treated/control colouring as "schematic", or read colours off Clusters.png by sampling pixel colours at circle centres
  (document the method). Never invent assignments silently.
- District shapes: `/home/nandan/Documents/vlab-research/campaigns/India_MNM/Geography/Districts+Demographics_India/Demographics_of_India.shp`
  (unknown provenance; see `sources.rtf`). India's borders are politically sensitive (the thesis maps were made by the World
  Bank cartography unit and carry its disclaimer). Draw the India outline from this shapefile if usable, keep it light, and
  add a small note "boundaries are illustrative" on any map. Flag the provenance issue in your report.
- Python: try `/home/nandan/Documents/vlab-research/vlab/adopt/.venv/bin/python` or system python3; check for
  geopandas/shapely/pyshp/matplotlib. If none can read shapefiles, use `ogr2ogr` if installed, else draw without the outline
  (circles only on a lat/lng projection) and say so. Use `-I` when running Python on data files.

## Visual conventions (match the brainstorm page)
- Page: `/home/nandan/Documents/doctorat/defense/viz-brainstorm/index.html`. Read its `<style>` block. SVG classes: text
  `tm` (muted), `tb` (blue), `to` (orange), `b` (bold), `xl` (28px bold), `mid`, `end`, `s12`, `s13`; fills `fk` (ink),
  `fo` (orange), `fb` (blue); strokes `sk`, `sm`, `sb`, `so`; widths `w1` `w2` `w3`; `grid`. CSS vars: --ink, --mut, --tgt
  (blue), --chp (orange), --rule, --bg.
- Deck colour meaning: orange = the platform / delivery side, blue = the target population / "we decide". The map's dark
  blue for "the national campaign" is a legacy colour from the thesis figure; you may keep it (author likes it) or argue for
  another; say which and why. Treated/control green/red is the thesis map's convention; acceptable, but check colour-blind
  safety (consider adding shape/outline differences).
- Slides are Beamer 16:9: design at ~960×540, large type, few words. Inline SVG preferred; if you render raster maps,
  save PNG at 2× and embed via <img>.
- Real data only; anything schematic gets a visible "schematic" tag.

## Deliverables (do NOT edit index.html; the coordinator integrates)
- Your generator script(s) in `/home/nandan/Documents/doctorat/defense/viz-brainstorm/gen/` named as told in your task.
- Any image assets in `/home/nandan/Documents/doctorat/defense/viz-brainstorm/assets/` with your prefix.
- `gen/preview/<prefix>-cards.html`: ONLY `<article class="card wide">…</article>` elements, one per option, each with
  `<div class="fig">…</div><h4>LETTER · title</h4><p>what it shows, 2–3 sentences</p><p class="why">tradeoff</p>`
  and `<dl><dt>Source</dt><dd>…</dd><dt>Effort</dt><dd>…</dd></dl>`. Image paths relative to index.html (e.g. `assets/x.png`).
- A standalone preview page per option (index.html head + the card) rendered with
  `google-chrome-stable --headless --screenshot=<png> --window-size=1000,900 file://<html>`; LOOK at every PNG (Read tool) and
  fix overlaps/clipping before reporting. Put previews under `gen/preview/` and symlink `gen/preview/assets` → `../../assets`
  if needed (it may already exist).
- Final report: per option, 2 sentences + PNG path; plus every fact you could not verify and how you coloured treatment.
- Shell has `noclobber`: overwrite with `>|`. Touch nothing outside `defense/viz-brainstorm/gen/` and `assets/`.
