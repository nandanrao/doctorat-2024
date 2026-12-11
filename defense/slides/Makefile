# Defense deck. See README.md.
#   make          build dist/defense.pdf (tokens, stale figures, tables, Marp, checks, contact sheets)
#   make watch    rebuild the PDF whenever slides.md, the theme, a generator, tokens or data change
#   make serve    live HTML preview (Marp --server) with figure rebuilds
#   make figs     rebuild every figure
PY := python3

all:
	$(PY) build.py

watch:
	$(PY) build.py --watch-pdf

serve:
	$(PY) build.py --watch

figs:
	$(PY) build.py --all

.PHONY: all watch serve figs
