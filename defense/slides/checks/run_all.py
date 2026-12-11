"""Every check on the built deck. build.py calls main(SLIDES) after the PDF; standalone:

    .venv/bin/python checks/run_all.py          (after a build)

Returns (and exits with) the number of problems. Each check prints one line, then its problems.

  render    in headless Chrome (checks/render.cjs): nothing leaves its slide or its figure, nothing sits in the
            page-number corner, no rendered text below the floor (SVG transforms and MathJax scripts included)
  fonts     pdffonts: only the theme's Plex / Source Serif faces, all embedded (MathJax draws paths)
  colours   every hex colour in the theme, tables, slides.md and figures is a token value
  sizes     every SVG font-size, times its group's scale, is at or above the floor
  lint      slides.md: figures, assets and tables exist; no inline colours or font sizes; titles present
  data      every data file a figure read exists; derived files have a .meta.json; thesis YAML has source/status
  glyphs    every character on a slide is in the font that renders it
  brand     brand/check.py (palette D's one known limit, the tgt ramp step at the threshold, is accepted)
"""
import glob
import json
import os
import re
import subprocess
import sys

SLIDES = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFENSE = os.path.dirname(SLIDES)
sys.path.insert(0, os.path.join(SLIDES, 'gen'))
sys.path.insert(0, os.path.join(DEFENSE, 'brand'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import tokens as T  # noqa: E402

FLOOR = T.slide_sizes['floor']
FONTS_OK = re.compile(r'^(IBMPlexSans-(Regular|Italic|Medium|SemiBold|Light)|SourceSerif4-(SemiBold|Regular))$')
KNOWN_BRAND_LIMIT = 'tgt_ramp min adjacent step'
NODE = os.path.expanduser('~/.nvm/versions/node/v24.21.0/bin')


def token_hexes():
    out = set()
    for v in vars(T).values():
        vals = v if isinstance(v, (list, tuple)) else v.values() if isinstance(v, dict) else [v]
        for x in vals:
            if isinstance(x, str) and re.fullmatch(r'#[0-9A-Fa-f]{6}', x):
                out.add(x.upper())
    return out


# ------------------------------------------------------------------ the checks
def check_render(S):
    env = dict(os.environ, PATH=NODE + os.pathsep + os.environ.get('PATH', ''), FLOOR=str(FLOOR))
    r = subprocess.run(['node', os.path.join(S, 'checks', 'render.cjs'), os.path.join(S, 'dist', 'defense.html')],
                       capture_output=True, text=True, env=env, timeout=120)
    if r.returncode:
        return [f'render.cjs failed: {r.stderr.strip()[:300]}']
    return [f'slide {p["slide"]}: {p["kind"]}: {p["what"]}' + (f' ({p["px"]} px)' if 'px' in p else '')
            for p in json.loads(r.stdout)]


def check_fonts(S):
    r = subprocess.run(['pdffonts', os.path.join(S, 'dist', 'defense.pdf')], capture_output=True, text=True)
    bad = []
    for line in r.stdout.splitlines()[2:]:
        f = line.split()
        name = f[0].split('+')[-1]
        if not FONTS_OK.match(name):
            bad.append(f'unexpected font {name}')
        if f[-5] != 'yes':                                   # emb column
            bad.append(f'font not embedded: {name}')
    return sorted(set(bad))


def ramp_hexes(n=400):
    """Colours T.ramp_at can produce: every point between two adjacent stops of a token ramp."""
    out = []
    for v in vars(T).values():
        if isinstance(v, (list, tuple)) and len(v) > 1 and all(isinstance(x, str) and x.startswith('#') for x in v):
            for a, b in zip(v, v[1:]):
                out += [T.ramp_at([a, b], i / n) for i in range(n + 1)]
    return [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in out]


def on_ramp(h, pts):
    c = tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    return any(max(abs(x - y) for x, y in zip(c, p)) <= 2 for p in pts)


def check_colours(S):
    ok = token_hexes()
    pts = ramp_hexes()
    files = ([os.path.join(S, 'theme', 'defense.css'), os.path.join(S, 'slides.md')]
             + glob.glob(os.path.join(S, 'build', 'tables', '*.html')) + glob.glob(os.path.join(S, 'figs', '*.svg')))
    bad = []
    for p in files:
        s = open(p, encoding='utf-8').read()
        for h in sorted(set(re.findall(r'#[0-9A-Fa-f]{6}\b', s))):
            if h.upper() not in ok and not (p.endswith('.svg') and on_ramp(h, pts)):
                bad.append(f'{os.path.relpath(p, S)}: {h} is not a token colour')
        if p.endswith('defense.css') and re.search(r'#[0-9A-Fa-f]{3}\b(?![0-9A-Fa-f])', s):
            bad.append('defense.css: 3-digit hex colour')
        if p.endswith('defense.css') and re.search(r'\brgba?\(', s):
            bad.append('defense.css: rgb() colour; use a token')
    return bad


def check_sizes(S):
    bad = []
    for p in sorted(glob.glob(os.path.join(S, 'figs', '*.svg'))):
        s = open(p, encoding='utf-8').read()
        m = re.search(r'<g transform="scale\(([\d.]+)\)">', s)
        k = float(m.group(1)) if m else 1.0
        for fs in set(re.findall(r'font-size:([\d.]+)px', s)):
            if float(fs) * k < FLOOR - 0.01:
                bad.append(f'{os.path.basename(p)}: {float(fs) * k:.1f} px text')
    css = open(os.path.join(S, 'theme', 'tokens.css')).read()
    for name, v in re.findall(r'--((?:fig-)?fs-[\w-]+|tbl-fs[\w-]*):\s*([\d.]+)px', css):
        if float(v) < FLOOR:
            bad.append(f'tokens.css: --{name} {v}px below the floor')
    if re.search(r'font-size:\s*[\d.]+px', open(os.path.join(S, 'theme', 'defense.css')).read()):
        bad.append('defense.css: literal font-size; use a --fs token')
    return bad


def check_lint(S):
    src = open(os.path.join(S, 'slides.md'), encoding='utf-8').read()
    body = src.split('\n---\n', 1)[1] if src.startswith('---') else src
    bad = []
    for i, sl in enumerate(re.split(r'^---$', body, flags=re.M)[1:], 1):
        sl_nc = re.sub(r'<!--(?!\s*(_class|table)).*?-->', '', sl, flags=re.S)
        cls = re.search(r'<!--\s*_class:\s*([\w -]+?)\s*-->', sl)
        cls = cls.group(1).split() if cls else []
        if not ({'title', 'section', 'standout'} & set(cls)) and not re.search(r'^## ', sl_nc, re.M):
            bad.append(f'source slide {i}: no ## title')
        for ref in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', sl_nc):
            steps = [ref.replace(m.group(0), x) for m in [re.search(r'\{([^{}]+)\}', ref)] if m
                     for x in m.group(1).split(',')] or [ref]
            for r_ in steps:
                if not os.path.exists(os.path.join(S, r_)):
                    bad.append(f'source slide {i}: missing {r_}')
        for t in re.findall(r'<!--\s*table:\s*(\w+)\s*-->', sl):
            if not os.path.exists(os.path.join(S, 'build', 'tables', t + '.html')):
                bad.append(f'source slide {i}: table {t} not built')
        if re.search(r'style="[^"]*(color|font-size)', sl_nc):
            bad.append(f'source slide {i}: inline colour or font size')
    return bad


def check_data(S):
    import thesis_yaml
    data = os.path.join(DEFENSE, 'data')
    bad = []
    man = json.load(open(os.path.join(S, 'figs', 'manifest.json')))
    for fig, m in sorted(man.items()):
        for d in m.get('data', []):
            p = os.path.join(DEFENSE, d)
            if not os.path.exists(p):
                bad.append(f'{fig}: reads {d}, which is missing')
            elif d.startswith('derived/') and not os.path.exists(os.path.splitext(p)[0] + '.meta.json'):
                bad.append(f'{fig}: {d} has no .meta.json')
    return bad + thesis_yaml.check(data)


def check_glyphs(S):
    import html as H
    import house
    text = open(os.path.join(S, 'build', 'slides.md'), encoding='utf-8').read()
    text = re.sub(r'<svg.*?</svg>', '', text, flags=re.S)          # figures were checked when generated
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)             # speaker notes are not rendered on slides
    text = re.sub(r'\$\$.*?\$\$|\$[^$\n]+\$', '', text, flags=re.S)  # MathJax draws its own glyphs
    text = H.unescape(re.sub(r'<[^>]+>', ' ', text))
    try:
        house.check_glyphs(text)
    except Exception as e:  # noqa: BLE001
        return [str(e)]
    return []


def check_brand(S):
    r = subprocess.run([sys.executable, os.path.join(DEFENSE, 'brand', 'check.py')], capture_output=True, text=True)
    fails = [l.strip() for l in r.stdout.splitlines() if l.rstrip().endswith('FAIL')]
    return [f'brand: {f}' for f in fails if KNOWN_BRAND_LIMIT not in f]


CHECKS = [('render', check_render), ('fonts', check_fonts), ('colours', check_colours), ('sizes', check_sizes),
          ('lint', check_lint), ('data', check_data), ('glyphs', check_glyphs), ('brand', check_brand)]


def main(S=SLIDES):
    total = 0
    for name, f in CHECKS:
        try:
            probs = f(S)
        except Exception as e:  # noqa: BLE001  a check that crashes is a problem, not a pass
            probs = [f'check crashed: {e!r}']
        total += len(probs)
        print(f'[check] {name:8s} {"ok" if not probs else f"{len(probs)} problem(s)"}')
        for p in probs[:25]:
            print(f'          {p}')
        if len(probs) > 25:
            print(f'          ... and {len(probs) - 25} more')
    return total


if __name__ == '__main__':
    sys.exit(min(main(), 255))
