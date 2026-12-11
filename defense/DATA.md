# Defense data: lives in Dropbox, not in git

`defense/data/` is a **symlink into Dropbox**. Git never sees what is inside it, and the link itself is
gitignored. So nothing under `data/` can be committed by accident, and a fresh clone has no data at all:
figures and tables fail until the link exists. That is deliberate (the repo is public).

| | |
|---|---|
| Link | `defense/data` → `~/Dropbox/Research/doctorat-defense/data` |
| Holds | everything the slides read: `thesis/*.yaml` (numbers quoted from the thesis / cited papers), `derived/` (aggregates written by `defense/derive/`, each with a `.meta.json`), `bebbo/`, `mad/` (digitized series), notes, raw project documents (`bebbo/power-2022/`). Inventory: `data/README.md` |
| In git instead | code that writes into it: `defense/derive/` (e.g. `derive/bebbo/pre_post_means.py`, `itt_tot.py`), and the figure generators |
| Record of changes | Dropbox version history |

## Set up on a new machine

1. Install Dropbox and let `Research/doctorat-defense/` sync.
2. From the repo root:

```sh
ln -s "$HOME/Dropbox/Research/doctorat-defense/data" defense/data
ls defense/data/      # README.md  bebbo  derived  mad  thesis ...
```

If Dropbox lives elsewhere, point the link there; only the link target changes.

## Rules

- Write data only through scripts in `defense/derive/` (in git), never by hand, except
  `thesis/*.yaml`, which are hand-entered from the thesis with a `source:` on every entry.
- Aggregates only. Individual-level data (survey responses, `individual-for-balance.csv`) stays where it is
  in its own project folder; derive scripts read it there and write summaries here.
- Never copy a file out of `data/` into the tracked tree (e.g. into `figs/` or a slide) unless it is a
  rendered figure. Raw CSVs, JSON pulls and notes stay behind the link.

## Re-deriving

The derive scripts read other project folders on this machine (`~/Documents/survey-sampling-with-ads`,
`~/Documents/vlab-research`, `~/Documents/malaria-no-more`) read-only and write into `data/derived/` (or `data/bebbo/`):

```sh
python3 defense/derive/ch1_cells.py           # slides 8, 9
python3 defense/derive/ch1_mad.py             # slide 10
python3 defense/derive/vlab_ad_cost.py        # slide 13
python3 defense/derive/mnm_geography.py       # slides 16-19 (needs ogr2ogr)
uv run --no-project --with pandas python defense/derive/mnm_districts.py                    # slides 22-24
uv run --no-project --with pandas python defense/derive/bebbo/pre_post_means.py             # slides 42, 43
uv run --no-project --with pandas --with scipy python defense/derive/bebbo/itt_tot.py       # slide 41
```

`thesis/*.yaml` is hand-entered: every number needs a `source:` and a `status:` on its own entry or a parent
(the build runs `slides/checks/thesis_yaml.py` and fails otherwise).
