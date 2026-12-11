"""Validate defense/data/thesis/*.yaml: every number has a recorded source and status.

Rules (the schema, in short):
  - each file is a mapping; `status` and `source` may sit at the top or on any mapping above a number;
  - every number (int/float, also inside lists) must have a `source` on its own mapping or an ancestor;
  - every number must have a `status` on its own mapping or an ancestor, one of STATUSES.
A chart and the table that shows the same numbers read the same file, so they cannot disagree.
"""
import glob
import os
import sys

import yaml

STATUSES = {'thesis', 'cited-paper', 'derived-raw', 'digitized', 'not-in-thesis', 'simulated'}


def _walk(node, path, src, st, errs):
    if isinstance(node, dict):
        src = node.get('source', src)
        if 'status' in node:
            st = node['status']
            if str(st).split(' ')[0] not in STATUSES:
                errs.append(f'{path}: unknown status {st!r}')
        for k, v in node.items():
            if k in ('source', 'status'):
                continue
            _walk(v, f'{path}.{k}', src, st, errs)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk(v, f'{path}[{i}]', src, st, errs)
    elif isinstance(node, (int, float)) and not isinstance(node, bool):
        if not src:
            errs.append(f'{path}: number {node} without a source')
        if not st:
            errs.append(f'{path}: number {node} without a status')


def check(data_dir):
    errs = []
    files = sorted(glob.glob(os.path.join(data_dir, 'thesis', '*.yaml')))
    if not files:
        errs.append(f'no YAML files in {data_dir}/thesis')
    for f in files:
        try:
            d = yaml.safe_load(open(f, encoding='utf-8'))
        except yaml.YAMLError as e:
            errs.append(f'{os.path.basename(f)}: does not parse: {e}')
            continue
        _walk(d, os.path.basename(f), None, None, errs)
    return errs


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    e = check(os.path.join(here, '..', '..', 'data'))
    print('\n'.join(e) or 'thesis YAML: ok')
    sys.exit(1 if e else 0)
