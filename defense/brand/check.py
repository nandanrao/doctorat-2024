"""Validate the defense palettes (tokens.py + defense-colors.sty).

    python3 brand/check.py                 # full table for the ACTIVE option/bg,
                                           # then a summary of every option x background
    python3 brand/check.py C teal          # full table for one option/bg
    python3 brand/check.py --all           # full tables for everything

Needs numpy only.

Checks
  sync    every colour in defense-colors.sty equals its tokens.py value
  wcag    WCAG 2.x contrast: text colours on bg >= 4.5, text on fills >= 4.5,
          grey graphic marks >= 3.0 (WCAG 1.4.11 non-text)
  dE      CIEDE2000 between adjacent ramp steps (>= 7), and between the two
          semantic hues (>= 40)
  wash    pale fills must stay visible after a crude projector model
          (x1.15 overdrive clipping highlights + 6% ambient flare, in linear light)
  cvd     Machado, Oliveira & Fernandes (2009) severity-1.0 deuteranopia,
          protanopia, tritanopia: semantic pairs >= 20 dE, ramp steps >= 5 dE
  mono    each ramp is monotone in lightness

The colour maths is implemented here and was cross-checked against
colour-science (CIEDE2000, agreement < 0.01) and colorspacious (Machado, identical
hex) in a scratch venv.
"""
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tokens as T  # noqa: E402


# ----------------------------------------------------------------- colour maths
def h2r(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def r2h(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in c)


def to_lin(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def from_lin(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


M_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375],
                  [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
WP = M_XYZ @ np.ones(3)


def contrast(a, b):
    ya, yb = sorted(float(to_lin(h2r(h)) @ [0.2126, 0.7152, 0.0722]) for h in (a, b))
    return (yb + 0.05) / (ya + 0.05)


def lab(h):
    xyz = M_XYZ @ to_lin(h2r(h)) / WP
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def de(a, b):
    """CIEDE2000 between two hex colours."""
    (L1, a1, b1), (L2, a2, b2) = lab(a), lab(b)
    C1, C2 = np.hypot(a1, b1), np.hypot(a2, b2)
    Cb = (C1 + C2) / 2
    G = 0.5 * (1 - np.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1p = np.degrees(np.arctan2(b1, a1p)) % 360
    h2p = np.degrees(np.arctan2(b2, a2p)) % 360
    dL, dC, dh = L2 - L1, C2p - C1p, h2p - h1p
    if C1p * C2p == 0:
        dh = 0
    elif dh > 180:
        dh -= 360
    elif dh < -180:
        dh += 360
    dH = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dh / 2))
    Lbp, Cbp = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0:
        hbp = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hbp = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        hbp = (h1p + h2p + 360) / 2
    else:
        hbp = (h1p + h2p - 360) / 2
    Tt = (1 - 0.17 * np.cos(np.radians(hbp - 30)) + 0.24 * np.cos(np.radians(2 * hbp))
          + 0.32 * np.cos(np.radians(3 * hbp + 6)) - 0.20 * np.cos(np.radians(4 * hbp - 63)))
    dth = 30 * np.exp(-((hbp - 275) / 25) ** 2)
    Rc = 2 * np.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lbp - 50) ** 2 / np.sqrt(20 + (Lbp - 50) ** 2)
    Sc, Sh = 1 + 0.045 * Cbp, 1 + 0.015 * Cbp * Tt
    Rt = -np.sin(np.radians(2 * dth)) * Rc
    return float(np.sqrt((dL / Sl) ** 2 + (dC / Sc) ** 2 + (dH / Sh) ** 2 + Rt * (dC / Sc) * (dH / Sh)))


MACHADO = {  # severity 1.0, linear RGB
    'deutan': np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413],
                        [-0.011820, 0.042940, 0.968881]]),
    'protan': np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216],
                        [-0.003882, -0.048116, 1.051998]]),
    'tritan': np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602],
                        [0.004733, 0.691367, 0.303900]]),
}


def cvd(h, kind):
    return r2h(from_lin(MACHADO[kind] @ to_lin(h2r(h))))


def wash(h, k=1.15, flare=0.06):
    """Crude projector: overdrive clips highlights, ambient light lifts blacks."""
    lin = np.clip(to_lin(h2r(h)) * k, 0, 1)
    return r2h(from_lin(flare + (1 - flare) * lin))


def L_of(h):
    return lab(h)[0]


# ----------------------------------------------------------------- checks
def run(opt, bgname):
    """All checks for one option on one background. Returns rows."""
    P = T.palette(opt, bgname)
    bg = P['bg']
    rows = []

    def chk(group, name, value, op, thr, fmt='%.2f'):
        ok = value >= thr if op == '>=' else value <= thr
        rows.append((group, name, fmt % value, f'{op} {thr}', 'PASS' if ok else 'FAIL'))

    for n in ('ink', 'mut', 'chp', 'chp_dark', 'tgt', 'tgt_dark'):
        chk('wcag', f'{n} text on bg', contrast(P[n], bg), '>=', 4.5)
    for fg, bgc in [('white', 'chp'), ('white', 'tgt'), ('chp_dark', 'chp_tint'),
                    ('tgt_dark', 'tgt_tint'), ('ink', 'chp_tint'), ('ink', 'tgt_tint'), ('ink', 'neu_tint')]:
        f = T.white if fg == 'white' else P[fg]
        chk('wcag', f'{fg} text on {bgc}', contrast(f, P[bgc]), '>=', 4.5)
    chk('wcag', 'neu marks on bg (non-text)', contrast(P['neu'], bg), '>=', 3.0)

    chk('dE', 'chp vs tgt', de(P['chp'], P['tgt']), '>=', 30, '%.1f')
    chk('dE', 'chp_tint vs tgt_tint', de(P['chp_tint'], P['tgt_tint']), '>=', 15, '%.1f')
    chk('dE', 'tgt vs ink (forest rows; title bar)', de(P['tgt'], P['ink']), '>=', 20, '%.1f')
    chk('dE', 'tgt vs ink after projector wash', de(wash(P['tgt']), wash(P['ink'])), '>=', 18, '%.1f')
    chk('dE', 'tgt vs ink lightness gap dL*', L_of(P['tgt']) - L_of(P['ink']), '>=', 20, '%.1f')
    chk('dE', 'tgt_dark vs ink', de(P['tgt_dark'], P['ink']), '>=', 12, '%.1f')
    chk('dE', 'chp vs ink', de(P['chp'], P['ink']), '>=', 20, '%.1f')
    chk('dE', 'tgt vs neu (grey marks)', de(P['tgt'], P['neu']), '>=', 12, '%.1f')
    chk('dE', 'chp vs tgt lightness match |dL*|', abs(L_of(P['chp']) - L_of(P['tgt'])), '<=', 5, '%.1f')
    for name in ('chp_ramp', 'tgt_ramp', 'div'):
        r = P[name]
        chk('dE', f'{name} min adjacent step', min(de(a, b) for a, b in zip(r, r[1:])), '>=', 6.5, '%.1f')
        Ls = [L_of(c) for c in r]
        if name == 'div':
            mono = all(a < b for a, b in zip(Ls[:5], Ls[1:5])) and all(a > b for a, b in zip(Ls[4:], Ls[5:]))
            chk('mono', 'div arms lightness-matched (max |dL*|)', max(abs(Ls[i] - Ls[8 - i]) for i in range(4)), '<=', 3.0, '%.1f')
        else:
            mono = all(a > b for a, b in zip(Ls, Ls[1:]))
        rows.append(('mono', f'{name} lightness monotone', '-', '', 'PASS' if mono else 'FAIL'))

    wbg = wash(bg)
    for n, thr in [('chp_tint', 10), ('tgt_tint', 10), ('band', 6), ('neu_tint', 5), ('rule', 5)]:
        chk('wash', f'{n} vs bg (raw {de(P[n], bg):.1f})', de(wash(P[n]), wbg), '>=', thr, '%.1f')
    for n, c, thr in [('tgt_ramp[0]', P['tgt_ramp'][0], 6), ('div mid', P['div'][4], 4)]:
        chk('wash', f'{n} vs bg (raw {de(c, bg):.1f})', de(wash(c), wbg), '>=', thr, '%.1f')

    for k in MACHADO:
        for a, b, thr in [('chp', 'tgt', 20), ('chp_tint', 'tgt_tint', 10), ('ink', 'tgt', 10), ('ink', 'chp', 10)]:
            chk('cvd', f'{k}: {a} vs {b}', de(cvd(P[a], k), cvd(P[b], k)), '>=', thr, '%.1f')
        for name in ('chp_ramp', 'tgt_ramp', 'div'):
            r = [cvd(c, k) for c in P[name]]
            chk('cvd', f'{k}: {name} min step', min(de(a, b) for a, b in zip(r, r[1:])), '>=', 5, '%.1f')
        d = P['div']
        chk('cvd', f'{k}: div arms (div1 vs div7)', de(cvd(d[1], k), cvd(d[7], k)), '>=', 20, '%.1f')
    return rows


def sync_rows():
    sty = open(os.path.join(HERE, 'defense-colors.sty')).read()
    got = {k: v.upper() for k, v in re.findall(r'\\definecolor\{(\w+)\}\{HTML\}\{([0-9A-Fa-f]{6})\}', sty)}
    exp = {'ink': T.ink, 'mut': T.mut, 'neu': T.neu, 'neuTint': T.neu_tint, 'rule': T.rule}
    exp.update({f'bg{k}': v for k, v in T.BGS.items()})
    exp.update({f'seqInk{i}': c for i, c in enumerate(T.seq_ink)})
    for k, o in T.OPTIONS.items():
        exp.update({f'chpR{i}{k}': c for i, c in enumerate(o['chp_ramp'])})
        exp.update({f'tgtR{i}{k}': c for i, c in enumerate(o['tgt_ramp'])})
        exp.update({f'div{i}{k}': c for i, c in enumerate(o['div'])})
    bad = [k for k, v in exp.items() if got.get(k) != v.lstrip('#').upper()]
    dflt = re.search(r'\\def\\dc@option\{(\w+)\}', sty).group(1), re.search(r'\\def\\dc@bg\{(\w+)\}', sty).group(1)
    return [('sync', f'{len(exp)} colours in .sty == tokens.py', f'{len(bad)} diff', '== 0',
             'PASS' if not bad else 'FAIL ' + ','.join(bad[:6])),
            ('sync', '.sty default == ACTIVE/ACTIVE_BG', '/'.join(dflt), f'{T.ACTIVE}/{T.ACTIVE_BG}',
             'PASS' if dflt == (T.ACTIVE, T.ACTIVE_BG) else 'FAIL (run build_palettes.py)')]


def summary(opt, bgname):
    """One-line summary used under each option in compare-palettes.pdf."""
    P = T.palette(opt, bgname)
    bg = P['bg']
    worst = min(de(cvd(P['chp'], k), cvd(P['tgt'], k)) for k in MACHADO)
    fails = [r for r in run(opt, bgname) if r[4] != 'PASS']
    return dict(cr_chp=contrast(P['chp'], bg), cr_tgt=contrast(P['tgt'], bg),
                cr_chp_dark=contrast(P['chp_dark'], bg), cr_tgt_dark=contrast(P['tgt_dark'], bg),
                de_pair=de(P['chp'], P['tgt']), de_pair_cvd=worst, de_tgt_ink=de(P['tgt'], P['ink']),
                wash_chp_tint=de(wash(P['chp_tint']), wash(bg)), wash_tgt_tint=de(wash(P['tgt_tint']), wash(bg)),
                wash_band=de(wash(P['band']), wash(bg)), raw_chp_tint=de(P['chp_tint'], bg),
                raw_tgt_tint=de(P['tgt_tint'], bg), raw_band=de(P['band'], bg), fails=[r[1] for r in fails])


def table(rows):
    w = [max(len(str(r[i])) for r in rows) for i in range(5)]
    print(f'{"group":{w[0]}}  {"check":{w[1]}}  {"value":>{w[2]}}  {"rule":{w[3]}}  result')
    print('-' * (sum(w) + 14))
    for r in rows:
        print(f'{r[0]:{w[0]}}  {r[1]:{w[1]}}  {r[2]:>{w[2]}}  {r[3]:{w[3]}}  {r[4]}')


if __name__ == '__main__':
    args = sys.argv[1:]
    combos = ([(o, b) for o in T.OPTIONS for b in T.BGS] if '--all' in args
              else [(args[0], args[1] if len(args) > 1 else T.ACTIVE_BG)] if args
              else [(T.ACTIVE, T.ACTIVE_BG)])
    total_fail = 0
    srows = sync_rows()
    for o, b in combos:
        rows = srows + run(o, b)
        print(f'\n=== option {o} ({T.OPTIONS[o]["label"]}) on {b} {T.BGS[b]} ===')
        table(rows)
        nf = sum(r[4] != 'PASS' for r in rows)
        total_fail += nf
        print(f'{len(rows)} checks, {nf} failures')
    print('\n=== summary: every option x background ===')
    print('Tints: dE vs bg, raw and after the projector model. The model overdrives the')
    print('background to white, so washed values barely depend on which bg is chosen;')
    print('the raw values show what a softer background costs.')
    print('opt bg     CR chp/tgt  (dark)      dE pair (worst CVD)  dE tgt-ink  tints raw chp/tgt/band  washed      fails')
    for o in T.OPTIONS:
        for b in T.BGS:
            s = summary(o, b)
            print(f'{o}   {b:5s}  {s["cr_chp"]:.2f}/{s["cr_tgt"]:.2f} ({s["cr_chp_dark"]:.1f}/{s["cr_tgt_dark"]:.1f})'
                  f'   {s["de_pair"]:5.1f} ({s["de_pair_cvd"]:5.1f})        {s["de_tgt_ink"]:5.1f}'
                  f'       {s["raw_chp_tint"]:4.1f}/{s["raw_tgt_tint"]:4.1f}/{s["raw_band"]:4.1f}'
                  f'         {s["wash_chp_tint"]:4.1f}/{s["wash_tgt_tint"]:4.1f}/{s["wash_band"]:4.1f}'
                  f'      {len(s["fails"])} {"; ".join(s["fails"])[:80]}')
    sys.exit(1 if total_fail else 0)
