"""Shared helpers for the derive scripts: paths, and the <name>.meta.json sidecar every output carries.

Derive scripts read external sources (outside the repo, read-only) and write AGGREGATES ONLY into
defense/data/derived/ (a Dropbox folder linked into the repo; never committed). See defense/DATA.md.
"""
import datetime
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFENSE = os.path.dirname(HERE)
DATA = os.path.join(DEFENSE, 'data')
DERIVED = os.path.join(DATA, 'derived')


def out(name):
    if not os.path.isdir(DATA):
        sys.exit('defense/data is missing: it is a symlink into Dropbox, see defense/DATA.md')
    os.makedirs(DERIVED, exist_ok=True)
    return os.path.join(DERIVED, name)


def git_commit(path):
    d = path if os.path.isdir(path) else os.path.dirname(path)
    r = subprocess.run(['git', '-C', d, 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True)
    return r.stdout.strip() or None


def need(path):
    if not os.path.exists(path):
        sys.exit(f'source not found: {path}')
    return path


def meta(name, script, sources, rows, note=''):
    """Write derived/<name>.meta.json: sources (path + git commit), row count, date, script."""
    m = dict(file=name, script=os.path.relpath(script, DEFENSE), date=datetime.date.today().isoformat(),
             rows=rows, sources=[dict(path=s.replace(os.path.expanduser('~'), '~'), git=git_commit(s)) for s in sources],
             note=note)
    json.dump(m, open(out(name + '.meta.json'), 'w'), indent=1)
    print(f'wrote data/derived/{name} ({rows} rows)')
