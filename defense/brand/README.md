# Defense deck palette and brand tokens

The deck is Marp (`../slides/`, see its README). **Everything visual comes from `tokens.py`**: colours,
fonts (IBM Plex Sans for text, Source Serif 4 for titles), the type scale on the 1280×720 slide (floor
12 px), the figure canvas (1152×560) and the table spacing. `build_tokens_css.py` writes them into
`../slides/theme/tokens.css`; figures read them through `../slides/gen/house.py`.

**Decided (2026-12-10):** palette option D, slate + terracotta, on the warm paper background `#F7F5F0`.

| File | What it is |
|---|---|
| `tokens.py` | Single source of truth: options A–D, backgrounds, neutrals, fonts, type scale, figure and table sizes, helpers (`ramp_at`, `seq_at`, `div_at`) |
| `build_tokens_css.py` | Writes `../slides/theme/tokens.css` (CSS variables). The slides build runs it |
| `build_palettes.py` | Builds the option ramps in OKLCH and rewrites the `OPTIONS` block in `tokens.py` |
| `check.py` | Validator (numpy only): `tokens.css` matches `tokens.py`, WCAG contrast, CIEDE2000, projector wash-out, colour blindness, for any option × background. The slides' checks run it |
| `fonts.conf` | Makes the theme fonts (and, for the old palette tests, TeX's Fira) visible to rsvg-convert. Use with an absolute `FONTCONFIG_FILE` |
| `palette-test.*`, `compare-palettes.*`, `palette_test_figs.py`, `make_compare.py`, `png/`, `*-figs/` | **Beamer-era, historical.** How the palette was chosen. They need `defense-colors.sty`, which is retired; it is in git at `410252c` |

## Switching (one place)

In `tokens.py`:

```python
ACTIVE = 'D'          # palette option A-D
ACTIVE_BG = 'warm'    # stock | warm | teal
```
Then `python3 check.py`, and rebuild the slides (`make` in `../slides/`).

## Rule

Colour has two meanings only: **orange `chp` = platform / connected /
high-SES**, **blue `tgt` = target / low-SES**. Everything else is ink or grey.
Use the full-strength colour for labels and key marks, and tints for large
areas. In the price-ladder strip, the 70% "solid / semi" band uses `band`
(= `chp_ramp[0]`), not `chp_tint`.

## The options

| | tgt | tgt_dark | tgt_tint | chp | chp_dark | chp_tint | band |
|---|---|---|---|---|---|---|---|
| A. Current: link blue + orange | `#2370CD` | `#1E539E` | `#B8D8F7` | `#C15109` | `#943B12` | `#FCCDA8` | `#FDE5CF` |
| B. Teal-blue + orange | `#06789D` | `#0A5B7D` | `#A9DCEE` | `#C15109` | `#943B12` | `#FCCDA8` | `#FDE5CF` |
| C. Teal-blue + burnt orange | `#06789D` | `#0A5B7D` | `#A9DCEE` | `#AC552F` | `#853D23` | `#F5CDB0` | `#FBE5D3` |
| D. Muted: slate + terracotta | `#4E7096` | `#3D5576` | `#BDD6EC` | `#9E5741` | `#7D4234` | `#F0CEB9` | `#F8E5D9` |

Each option has 7-step `tgt_ramp`/`chp_ramp`, light to dark: `[0]` is the
band, `[1]` the tint, `[4]` the base and `[5]` the dark. Each also has a
9-step `div` whose arms match in lightness (OKLCH L .40/.51/.635/.765) around a
neutral `#D6DCDD`. `seq` is the orange ramp. Full lists are in `tokens.py`.

How the new hues were chosen:
- **Teal-blue** is OKLCH(0.535, 0.104, 229). That is mDarkTeal's hue family,
  0.21 lighter than ink. It is lightness-matched to the orange and passes
  4.5:1 on all three backgrounds.
- **Burnt orange (C)** is OKLCH(0.55, 0.125, 43). It is about 25% less chroma
  than `#C15109`.
- **Slate / terracotta (D)** is OKLCH 0.535 for both, with chroma 0.072 and
  0.100.

Shared by all options:

| Token | Hex | Use |
|---|---|---|
| `ink` | `#23373B` | text, "All" rows |
| `mut` | `#586669` | axis titles, notes, sources, "schematic" |
| `neu` | `#838F91` | grey marks. Darkened from `#879395` so it stays at 3:1 or more on all backgrounds |
| `neu_tint` | `#CFD6D7` | grey fills |
| `rule` | `#C4CCCE` | gridlines |
| `seq_ink` | `#D9DDDE` … `#243033` | 7-step teal-grey sequential scale, for quantities that mean neither side |

## Backgrounds

| Name | Hex | |
|---|---|---|
| `stock` | `#FAFAFA` | |
| `warm` (bg1) | `#F7F5F0` | faint warm paper, OKLCH .970 / .0065 / 85 (ΔE00 2.7 from stock) |
| `teal` (bg2) | `#F2F5F5` | faint teal-grey, OKLCH .967 / .0035 / 200 (ΔE00 about 2.5) |

Chart SVGs have no background rectangle. Only label halos and the outlines around markers use
`bg`, so draw the charts for the background you choose
(`palette_test_figs.py` does this for every combination).

A softer background costs a little contrast:
- `#C15109` (options A and B) drops to 4.33:1 on warm and 4.31:1 on teal, so it
  fails as text on both. On a soft background, use `chp_dark` for orange text
  or pick C or D. A's blue `#2370CD` is also 4.49:1 on teal.
- C and D pass 4.5:1 on every background.
- The warm background reduces the orange tints' separation from the
  background: the band drops from 12 to 10 ΔE00 in A, and from 9.3 to 7.8 in D.
  D's terracotta band on warm paper looks dusty. The teal background does the
  same to the blue tints (C: 17 to 16; D: 14 to 13).
- No tint falls below about 8 raw ΔE00, so none needs strengthening for either
  background. The projector model overdrives every background to white, so it
  can't tell the three apart; the raw numbers are what show the cost.

## How the slides consume `tokens.py`

- **CSS:** `build_tokens_css.py` → `--chp`, `--tgt`, … (every named colour), `--chp-ramp-0`…, `--sans`,
  `--serif`, `--fs-*` (slide type scale), `--fig-fs-*`, `--tbl-*`, and the section-progress classes.
  `../slides/theme/defense.css` uses only these variables.
- **Figures:** `house.T` is this module. Colours are written into the SVG as literal hex; sizes come from
  `T.fig_sizes` and are asserted against the 12 px floor; continuous scales use `T.ramp_at` (OKLab).
- **Checks:** every hex in the theme, tables, `slides.md` and figures must be a token value or lie on a
  token ramp.

The Beamer-era settings (Metropolis colours, the 398×190 pt content area, Fira Sans, the 20 px floor on a
960 px canvas) are retired with the Beamer deck; see `410252c`.

## Known limits

- In A and B, `chp` text is 4.52:1 on stock, only just passing, and it fails
  on soft backgrounds.
- D's muted blue ramp has its smallest step at ΔE00 6.48, under the 6.5
  limit. Muted hues give smaller steps.
- D's slate sits visually closer to `ink` than the number says (ΔE 24 is about
  the same as B and C, but both are grey-blue).
- The teal light tints (`#A9DCEE`) lean aqua.
- The wash-out model is crude: 1.15× overdrive plus 6% flare.
