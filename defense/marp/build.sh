#!/bin/sh
# Build the Marp trial: re-render its figures in IBM Plex Sans into ./figs, then the PDF.
set -e
M=$(cd "$(dirname "$0")" && pwd)
export FONTCONFIG_FILE=$M/fonts.conf DECK_FONTCONF=$M/fonts.conf DECK_FONT='IBM Plex Sans' DECK_FIGS=$M/figs
export PATH=$HOME/.nvm/versions/node/v24.21.0/bin:$PATH CHROME_PATH=/usr/bin/google-chrome-stable
cd "$M/../deck/gen"
for g in fig_s03_zoom_into_natural.py fig_s39_who_used_the_app.py fig_s26_survey_outcomes.py; do python3 "$g"; done
cd "$M" && marp --no-stdin --theme theme.css --html --allow-local-files --pdf trial.md -o trial.pdf
