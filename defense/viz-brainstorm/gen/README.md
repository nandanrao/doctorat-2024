# Card generators for index.html

Each script rewrites its own card(s) in `../index.html` (regex replace). Run from `defense/viz-brainstorm/`.
Data comes from `~/Documents/survey-sampling-with-ads/us-production/data/` (Dropbox) and `../../data/mad/`.
Previews go to `gen/preview/`.

- `f4h.py`: one-shot. It built F4-A2 (the heat map) and demoted the old grid; it will not re-run on the current page.
- `f3.py`: re-running re-inserts slide 5 (now parked in Extras) and resets headings. Re-apply the renames after running it.
- `f2.py`: needs scipy (use `~/Documents/vlab-research/vlab/adopt/.venv/bin/python`).
- `crop.py`: crops the paper's tables and figures from `thesis/rao-thesis-2026.pdf` into `../paper/`. `paper.py` inserts the "In the paper" cards.
- `ch2flow.py`: one-shot. Its reorder step moved Ch2 past the end of the file once (fixed by hand); do not re-run it.
- `ch2v2.py`: re-runnable, but it resets the R3–R5 "Locked" pills to "Recommended"; re-lock after running.
- `m4v2.py` and `m56.py`: re-running resets the M4/M5/M6 "Locked" pills; re-lock after running.
- `m7v2.py`: re-runnable (removes its own A2/A3 cards first).
- `m8v2.py`: re-runnable.
- `m910.py`: one-shot now: re-running moves M9 back after R1 (M9 now sits before R4).
- `m10b.py`: re-runnable (benchmarks quoted from the two cited papers).
- `m9e.py`: re-runnable.
- `m9brain.py` (subagent) + `m9insert.py`: run brain then insert; both re-runnable.
- `deck.py`: re-runnable; builds the "Current deck" tab from the DECK list (edit it to reorder/add).
- `b3new.py`: re-runnable. Writes B3 options A–G to `gen/b3new.fragment.html` (it does not touch index.html) and previews to `gen/preview/b3new*.html`. Data: `../../data/bebbo/pre_post_means*.csv`.
- `bookend.py`: re-runnable (O0 opening hook options, S1-D/E/F, S2-B; S1-D and S2-B locked).
- `slides_md.py`: re-runnable; writes `../SLIDES.md` from the DECK list. Run after `deck.py`.
