# Defense deck

Beamer, Metropolis 16:9, palette D on warm paper (`../brand/`). Slide order and
content follow `../SLIDES.md` (§N = slide N; each frame in `main.tex` is headed
`% --- slide N`).

```sh
make          # build main.pdf (xelatex via latexmk; finds ../brand/defense-colors.sty)
make figs     # rebuild figures: stopgaps via gen/extract.py, then every gen/fig_*.py
```

## Figures

- `gen/house.py`: drawing kit. 960×457 canvas (the content area under a frame
  title), minimum font sizes enforced (20 / 22 / 27 / 34 px = 8 / 9 / 11 / 14 pt
  on the slide), colours only from `brand/tokens.py`. `Fig.save('sNN-slug')`
  writes `figs/sNN-slug.svg` and `.pdf`.
- `gen/fig_sNN_<slug>.py`: one generator per redrawn slide. The reference is
  `fig_s39_who_used_the_app.py`.
- `gen/ch2map.py`: shared map helper for slides 16–19 (circles, arms, Esri India outline via ogr2ogr).
- `assets/`: screenshots embedded by slide 19.
- `gen/extract.py`: **stopgap**, now unused (every slide has a generator or is set natively in
  `main.tex`: tables 27, 29, 31, 35 and math 4, 25, 40; see `NATIVE`). Kept for new slides. It copies a decided visual out of
  `../viz-brainstorm/index.html` and recolours it to the tokens. It skips any
  slide that has a `fig_sNN_*.py`. Stopgap frames carry a `\status{stopgap}`
  corner tag while `\drafttrue`.
- `gen/BRIEF.md`: the rules given to the agents that redraw figures.
- `figs/MANIFEST.tsv`: slide → kind (svg, raster, table, text, redrawn) → files.

## Draft markers

`\todo{...}` (terracotta, in brackets) and `\status{...}` (grey, bottom right)
show only while `\drafttrue`. Set `\draftfalse` in the preamble for the real thing.

## Open

- Opening hook: undecided (`../README.md` §2). An empty placeholder frame sits before slide 1.
- Ch2 is too long (23 slides for ~15 min): each result has a chart and a table; pick one per pair.
- "Future work" (14) and "Lessons for practice" need their text.
