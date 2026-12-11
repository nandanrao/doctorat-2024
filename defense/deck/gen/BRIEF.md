# Brief: redraw defense-deck figures at slide size (shared by all redraw agents)

Repo: /home/nandan/Documents/doctorat. Deck: defense/deck/ (Beamer Metropolis 16:9, main.tex).
The deck currently shows "stopgap" figures: brainstorm SVGs recoloured by gen/extract.py. They were drawn
for a web page and their text is ~3x too small when projected. Your job: redraw your assigned slides properly.

## Read first
- defense/deck/gen/house.py: the drawing kit. USE IT. 960x457 canvas, font-size floor 20 px (asserted),
  ticks 22, labels 27, headline 34. Fig.save('sNN-slug') writes figs/sNN-slug.svg + .pdf.
- defense/deck/gen/fig_s39_who_used_the_app.py: the reference figure (the standard to match).
- defense/brand/README.md + tokens.py: palette D on warm paper. ALL colours come from tokens (T.*).
- defense/SLIDES.md: per-slide spec (what it shows, notes, data source). §N = slide N.
- defense/README.md §3: conventions (two colour meanings, no dual axes, "schematic" tag, regression house style,
  say "FDR" never "BH", only numbers from the thesis or papers it cites).
- The brainstorm original: defense/deck/figs/sNN-*.svg (recoloured copy, see what it says) and the generator
  in defense/viz-brainstorm/gen/ that built it (see gen/README.md there; the data/numbers live in those scripts
  or in defense/data/). Reuse their numbers and data loading; do not re-run them (they rewrite index.html).

## Rules
- Colour: T.chp (terracotta) = platform / connected / high SES; T.tgt (slate) = target / low SES.
  Everything else T.ink / T.mut / T.neu / T.neu_tint / T.rule; ramps T.chp_ramp, T.tgt_ramp, T.seq_ink, T.div.
  No other hues (no green/red; the campaign maps' treated = filled ink, control = hollow grey T.neu).
- Transparent background; T.bg only for knock-outs. Font is Fira Sans via the kit.
- REDESIGN for 960x457 at those sizes, don't just scale up: cut words, move explanation into speaker notes,
  drop secondary annotations, direct-label instead of legends. A slide figure says one thing. A 400-word card
  becomes ~25 words on the canvas. If the content can't fit, split into overlay steps (-a, -b, ...) or say so.
- Equations/model slides: you may instead propose LaTeX for the frame (Beamer math is better than SVG text);
  put it in your report rather than a figure.
- Never invent numbers. If a raster paper figure needs redrawing and you can't find the underlying data
  (look in defense/data/, the thesis tree thesis/, ~/Documents/survey-sampling-with-ads, ~/Documents/vlab-research,
  and the brainstorm scripts), leave it as is and report what's missing. Digitizing from the paper PNG is OK only
  if you say so in the generator docstring and the report.
- One script per slide: defense/deck/gen/fig_sNN_<slug>.py (NN two digits; the existence of this file makes
  extract.py skip the stopgap). Output name = the stopgap's base name (ls defense/deck/figs/sNN-*), plus -a/-b
  for overlay steps. Docstring: slide, card, data source.
- Verify visually: render your PDF to PNG (pdftoppm -r 80 -png figs/X.pdf /tmp/claude-1000/s/915088809258/scratchpad/<you>/x)
  and look at it with the Read tool, at least once per figure, fix what's ugly. Do NOT run make / latexmk
  (other agents share main.tex); do NOT edit main.tex, extract.py, house.py, brand/, viz-brainstorm/, thesis/.
  If house.py lacks something, write a local helper in your own script. No git commits.

## Report back (concise)
Per slide: file(s) written; the exact frame body to put in main.tex if it isn't just \fig{figs/NAME}
(overlays: \only<1>{\fig{..-a}}\only<2>{\fig{..-b}}; LaTeX math; two figures side by side); what you cut and
moved to notes (one line); anything unresolved (missing data, a number that disagrees with the thesis).
