# Build the defense deck.  make  |  make figs  |  make clean
BRAND := $(abspath ../brand)
export TEXINPUTS := .:$(BRAND)//:
export FONTCONFIG_FILE := $(BRAND)/fonts.conf
export DECK_FONTCONF := $(BRAND)/fonts.conf
export DECK_FONT := IBM Plex Sans

main.pdf: main.tex regtables.sty $(wildcard figs/*.pdf figs/*.png figs/*.jpg) $(BRAND)/defense-colors.sty
	latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex

figs:
	python3 gen/extract.py
	cd gen && for g in fig_*.py; do python3 "$$g" || echo "FAILED $$g"; done

clean:
	latexmk -C main.tex

.PHONY: figs clean
