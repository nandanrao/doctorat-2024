# Defense data: lives in Dropbox, not in git

`defense/data/` is a **symlink into Dropbox**. Git never sees what is inside it, and the link itself is
gitignored. So nothing under `data/` can be committed by accident, and a fresh clone has no data at all:
figures and tables fail until the link exists. That is deliberate (the repo is public).

| | |
|---|---|
| Link | `defense/data` → `~/Dropbox/Research/doctorat-defense/data` |
| Holds | everything the slides read: derived aggregates (`bebbo/`, `mad/`, `malaria/`, later `derived/`), thesis numbers (`thesis/*.yaml`, planned), notes (`sample_sizes.md`), raw project documents (`bebbo/power-2022/`) |
| In git instead | code that writes into it: `defense/derive/` (e.g. `derive/bebbo/pre_post_means.py`, `itt_tot.py`), and the figure generators |
| Record of changes | Dropbox version history |

## Set up on a new machine

1. Install Dropbox and let `Research/doctorat-defense/` sync.
2. From the repo root:

```sh
ln -s "$HOME/Dropbox/Research/doctorat-defense/data" defense/data
ls defense/data/      # bebbo  mad  malaria  sample_sizes.md ...
```

If Dropbox lives elsewhere, point the link there; only the link target changes.

## Rules

- Write data only through scripts in `defense/derive/` (in git), never by hand, except
  `thesis/*.yaml`, which are hand-entered from the thesis with a `source:` on every entry.
- Aggregates only. Individual-level data (survey responses, `individual-for-balance.csv`) stays where it is
  in its own project folder; derive scripts read it there and write summaries here.
- Never copy a file out of `data/` into the tracked tree (e.g. into `figs/` or a slide) unless it is a
  rendered figure. Raw CSVs, JSON pulls and notes stay behind the link.
