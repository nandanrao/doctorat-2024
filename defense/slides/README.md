# Defense deck (Marp)

`slides.md` is the deck. `make` turns it into `dist/defense.pdf`.

```sh
cd defense/slides
make            # build everything once: dist/defense.pdf, dist/defense.html, dist/contact.png
make watch      # rebuild the PDF whenever something changes (reload the PDF viewer to see it)
make serve      # live HTML preview in the browser (Marp server; reloads by itself)
make figs       # regenerate every figure, stale or not
```

A build runs: tokens → stale figures → tables → assemble `build/slides.md` → Marp HTML + PDF → checks →
contact sheets. It stops at the first failure and says why. `python3 build.py --no-checks` skips the checks.

## Setup (once per machine)

```sh
cd defense/slides
npm ci                                            # marp-cli + puppeteer-core, pinned in package-lock.json
python3 -m venv --system-site-packages .venv && .venv/bin/pip install -r requirements.txt
```

Also needed: Node ≥ 20 (`~/.nvm`), Google Chrome (`CHROME_PATH`, default `/usr/bin/google-chrome-stable`),
`pdftoppm`/`pdffonts` (poppler), `rsvg-convert`, ImageMagick `montage`, and the data link
`defense/data` (see `../DATA.md`; without it the build stops and says so).

## Layout

| path | what |
|---|---|
| `slides.md` | the deck: one `---` per slide, speaker notes in `<!-- -->` |
| `theme/defense.css` | the theme: layout only, every colour/size is a `var(--…)` |
| `theme/tokens.css` | generated from `../brand/tokens.py`; do not edit |
| `gen/fig_sNN_*.py` | one script per figure → `figs/*.svg` |
| `gen/house.py` | the drawing kit (tokens, `Fig`, data loading, glyph check) |
| `gen/tables.py` | regression tables → `build/tables/*.html` |
| `checks/` | run after every build; `run_all.py` lists them |
| `assets/` | screenshots used by figures |
| `dist/defense.pdf` | the only build output in git |

## Writing slides

```markdown
---

<!-- _class: figure -->

## Slide title

![](figs/s26-survey-outcomes.svg)

<!--
Speaker notes. End with a Source: line.
-->
```

- Classes: `title`, `section` (chapter divider; its progress bar is filled automatically from its position),
  `figure`, `table`, `model` (maths; add `compact` for long equations), `text` (bullets), `standout`.
- A build (one slide per step): `![build](figs/s03-zoom-into-natural-{a,b,c}.svg)`.
- A table: `<!-- table: survey_outcomes -->` on its own line.
- Maths: `$...$` and `$$...$$` (MathJax). Colour a term with `\class{hi}{p_h}` (terracotta) or `\class{lo}{…}`.
- Text classes: `<span class="hi">` / `lo` (the two semantic colours), `mut`, `small`, `<p class="note">`,
  `<span class="todo">` (bracketed placeholder).
- Never write a colour or a font size in `slides.md`; the lint check rejects it.

## How to…

**Change a colour.** Edit `../brand/tokens.py`, run `python3 ../brand/check.py`, then `make`. The CSS
(`tokens.css`) and every figure (through `house.T`) pick it up; figures rebuild because they depend on
tokens.py.

**Change a number.** Thesis numbers live in `../data/thesis/*.yaml` (with `source:` and `status:`);
derived ones are written by `../derive/*.py` (see `../DATA.md`). Edit or re-derive, then `make`: every
figure and table that read the file is rebuilt (`figs/manifest.json` records who reads what). Never type a
number into a figure script or into `slides.md` when it can come from the data.

**Add a slide.** Add a `---` block to `slides.md` (above). Use a class from the list.

**Add a figure.** Copy a small script such as `gen/fig_s39_who_used_the_app.py`:

```python
import house
from house import Fig, T

d = house.load_yaml('thesis/bebbo_funnel.yaml')      # records the dependency
f = Fig()                                             # 1152 x 560 px, 1:1 with the slide
f.text(40, 40, 'label', size='label')                # note/tick/label/head/big; under 12 px raises
f.math(300, 40, r'\hat p_h = \frac{B_h}{n_h}', size='body')  # MathJax, as on the slides; baseline at y
f.save('s99-my-figure')                               # → figs/s99-my-figure.svg
```

Then `![](figs/s99-my-figure.svg)` in `slides.md`. Use `T.<colour>` and the named sizes only.
Older scripts use `Fig(grid=1.2)` (laid out on the Beamer 960 grid, scaled to 1152); new ones should not.

## Checks

`checks/run_all.py` (also standalone: `.venv/bin/python checks/run_all.py` after a build):
rendered overflow and page-number collisions, rendered text ≥ 12 px, PDF fonts, colours are tokens,
SVG sizes, `slides.md` lint, data paths and `.meta.json` sidecars, glyph coverage, the palette check.
`checks/test_single_source.py` confirms a chart and its table move together when one YAML number changes.
