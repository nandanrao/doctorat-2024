"""Regression tables for the deck: data/thesis/*.yaml -> build/tables/<name>.html (+ its .note line).

slides.md includes one with `<!-- table: survey_outcomes -->`. The chart on the slide before reads the same YAML,
so chart and table cannot disagree. Markup is the `table.reg` proven in the Marp trial; spacing and type come only
from theme/defense.css (tokens --tbl-*).

Significance (as on the brainstorm original): an estimate is bold (span.s) if p < 0.05 (** or ***); an interaction
is bold if its FDR p < 0.05. Conventional (non-FDR) interaction p-values are never bold. Minus signs are U+2212.
"""
import html
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import house  # noqa: E402

OUT = os.path.join(house.SLIDES, 'build', 'tables')


def num(v, d=3, sign=False):
    s = f'{abs(v):,.{d}f}'
    if v < 0:
        return '−' + s
    return ('+' if sign and v > 0 else '') + s


def esc(s):
    return html.escape(str(s), quote=False)


def est(e, d=3, sign=False):
    """estimate<sup>stars</sup><small>(se)</small>; bold when p < 0.05."""
    v = num(e['b'], d, sign)
    stars = e.get('stars', '')
    sup = f'<sup>{stars}</sup>' if stars else ''
    body = f'<span class="s">{v}{sup}</span>' if stars.count('*') >= 2 else f'{v}{sup}'
    return f'<td>{body}<small>({num(e["se"], d)})</small></td>'


def inter(i, kind='FDR'):
    p = i['p_fdr'] if kind == 'FDR' and 'p_fdr' in i else i['p']
    lab = 'p<sub>FDR</sub>' if kind == 'FDR' else 'p'
    v = num(i['b'], 3, True)
    body = f'<span class="s">{v}</span>' if kind == 'FDR' and p < 0.05 else v
    return f'<td>{body}<small>{lab} = {p:.3f}</small></td>'


def ctl(mean, n):
    return f'<td class="ctl">{num(mean)}<small>N = {house.fmt(n)}</small></td>'


def out(name, rows, note, caption=None):
    os.makedirs(OUT, exist_ok=True)
    cap = f'<caption>{esc(caption)}</caption>' if caption else ''
    s = f'<table class="reg">{cap}' + ''.join(rows) + '</table>\n<p class="note">' + esc(note) + '</p>\n'
    open(os.path.join(OUT, name + '.html'), 'w', encoding='utf-8').write(s)
    return name


HEAD_SES = '<th class="hi">High SES</th><th class="lo">Low SES</th>'


def survey_outcomes():
    d = house.load_yaml('thesis/survey_outcomes.yaml')
    rows = [f'<tr><th>Outcome</th><th>All</th>{HEAD_SES}<th>T × High SES</th><th>Control mean</th></tr>']
    prev = None
    for o in d['outcomes']:
        if o['period'] != prev:
            cls = ' class="rule"' if prev else ''
            rows.append(f'<tr{cls}><td colspan="6" class="sec">{esc(d["periods"][o["period"]]["label"])}</td></tr>')
            prev = o['period']
        rows.append(f'<tr><td class="out"><b>{esc(o["name"])}</b><small>{esc(o["sub"])}</small></td>'
                    + est(o['all']) + est(o['high']) + est(o['low']) + inter(o['inter'])
                    + ctl(o['all']['control_mean'], o['all']['n']) + '</tr>')
    return out('survey_outcomes', rows, d['note'])


def clinic_did():
    d = house.load_yaml('thesis/clinic_did.yaml')
    rows = ['<tr><th>Specification</th>' + ''.join(f'<th>{esc(c)}</th>' for c in d['columns']) + '</tr>']
    for sp in d['specs']:
        rows.append(f'<tr><td class="out">{esc(sp["label"])}</td>' + ''.join(est(e, 2) for e in sp['est']) + '</tr>')
    rows.append('<tr class="rule"><td class="lab">Baseline mean</td>'
                + ''.join(f'<td class="ctl">{v:.1f}</td>' for v in d['baseline_mean']['value']) + '</tr>')
    last, base = d['specs'][-1]['est'], d['baseline_mean']['value']
    pct = [e['b'] / b * 100 for e, b in zip(last, base)]
    rows.append('<tr><td class="lab">Full controls, % of baseline</td>'
                + ''.join(f'<td>{"<span class=\"s\">" if e["stars"].count("*") >= 2 else ""}{num(v, 0)}%'
                          f'{"</span>" if e["stars"].count("*") >= 2 else ""}</td>' for v, e in zip(pct, last)) + '</tr>')
    note = d['note'] + ' · subdistrict-months: ' + ' / '.join(house.fmt(v) for v in d['n']['value']) + '.'
    return out('clinic_did', rows, note, d['caption'])


def ad_recall():
    d = house.load_yaml('thesis/ad_recall.yaml')
    ks = ('all', 'high', 'low')
    rows = [f'<tr><th></th><th>All</th>{HEAD_SES}<th>T × High SES</th></tr>',
            '<tr><td class="out"><b>Treated</b><small>district shown the campaign</small></td>'
            + ''.join(est(d[k], 3, True) for k in ks) + inter(d['inter'], 'p') + '</tr>',
            '<tr class="rule"><td class="lab">Control mean</td>'
            + ''.join(f'<td class="ctl">{num(d[k]["control_mean"])}</td>' for k in ks) + '<td></td></tr>',
            '<tr><td class="lab">N</td>' + ''.join(f'<td class="ctl">{house.fmt(d[k]["n"])}</td>' for k in ks)
            + '<td></td></tr>']
    return out('ad_recall', rows, d['note'], d['caption'])


def feed_experiment():
    d = house.load_yaml('thesis/feed_experiment.yaml')
    rows = [f'<tr><th>Bednet use</th><th>All</th>{HEAD_SES}<th>T × High SES</th><th>Control mean</th></tr>']
    for g in d['designs']:
        ref = g['reference']
        name = esc(g['name']) + (' <span class="mut">(reference)</span>' if ref else '')
        rows.append(f'<tr{" class=\"ref\"" if ref else ""}><td class="out"><b>{name}</b><small>{esc(g["sub"])}</small></td>'
                    + est(g['all']) + est(g['high']) + est(g['low']) + inter(g['inter'], g['inter']['p_kind'])
                    + ctl(g['all']['control_mean'], g['all']['n']) + '</tr>')
    return out('feed_experiment', rows, d['note'])


if __name__ == '__main__':
    made = [f() for f in (survey_outcomes, clinic_did, ad_recall, feed_experiment)]
    print('tables:', ', '.join(made))
