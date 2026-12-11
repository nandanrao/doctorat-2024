#!/usr/bin/env python3
"""Build the defense deck.

    python3 defense/slides/build.py            tokens -> figures -> tables -> assemble -> Marp -> checks -> contact sheet
    python3 defense/slides/build.py --watch    assemble once, then Marp --server on build/ and re-run on any change
    python3 defense/slides/build.py --all      rebuild every figure, not only stale ones
    python3 defense/slides/build.py --no-checks

Sources (the only files edited by hand):
    slides.md            the deck: one heading + one figure / table include / maths per slide, plus notes
    theme/defense.css    the only stylesheet (var(--...) only)
    gen/*.py             figure and table generators (read only ../data/)
    ../brand/tokens.py   colours, fonts, sizes

Generated: theme/tokens.css, figs/*.svg, build/ (assembled markdown, theme, tables), dist/ (PDF, HTML, contact sheets).
See README.md.
"""
import argparse
import glob
import html
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DEFENSE = os.path.dirname(HERE)
VENV_PY = os.path.join(HERE, '.venv', 'bin', 'python')

# Run under the pinned venv (fontTools etc.) when it exists; see README "Setup".
if os.path.exists(VENV_PY) and os.path.realpath(sys.prefix) != os.path.realpath(os.path.join(HERE, '.venv')):
    os.execv(VENV_PY, [VENV_PY] + sys.argv)

BRAND = os.path.join(DEFENSE, 'brand')
DATA = os.path.join(DEFENSE, 'data')
GEN = os.path.join(HERE, 'gen')
FIGS = os.path.join(HERE, 'figs')
THEME = os.path.join(HERE, 'theme')
BUILD = os.path.join(HERE, 'build')
DIST = os.path.join(HERE, 'dist')
SRC = os.path.join(HERE, 'slides.md')

NODE_BIN = os.path.expanduser('~/.nvm/versions/node/v24.21.0/bin')
CHROME = os.environ.get('CHROME_PATH', '/usr/bin/google-chrome-stable')
MARP_TIMEOUT = 90

sys.path.insert(0, GEN)
sys.path.insert(0, BRAND)


def log(*a):
    print('[build]', *a, flush=True)


def fail(msg):
    print(f'\n[build] FAILED: {msg}', file=sys.stderr, flush=True)
    sys.exit(1)


def env():
    e = dict(os.environ)
    e['PATH'] = NODE_BIN + os.pathsep + e.get('PATH', '')
    e['CHROME_PATH'] = CHROME
    return e


# ------------------------------------------------------------------ 0. preconditions
def check_data_link():
    if not os.path.isdir(DATA):
        fail(f'{os.path.relpath(DATA)} is missing. It is a symlink into Dropbox: see defense/DATA.md '
             '("Set up on a new machine").')


def check_toolchain():
    if not os.path.exists(os.path.join(HERE, 'node_modules', '.bin', 'marp')):
        fail('node_modules missing: run `npm ci` in defense/slides (see README.md "Setup").')
    if not os.path.exists(CHROME):
        fail(f'Chrome not found at {CHROME}; set CHROME_PATH.')
    v = subprocess.run([CHROME, '--version'], capture_output=True, text=True).stdout.strip()
    log('chrome:', v)


def check_thesis_yaml():
    sys.path.insert(0, os.path.join(HERE, 'checks'))
    import thesis_yaml
    errs = thesis_yaml.check(DATA)
    if errs:
        print('\n'.join(errs), file=sys.stderr)
        fail('data/thesis/*.yaml: numbers without source/status (see checks/thesis_yaml.py)')
    log('thesis YAML: ok')


# ------------------------------------------------------------------ 1. tokens
def build_tokens():
    subprocess.run([sys.executable, os.path.join(BRAND, 'build_tokens_css.py')], check=True, cwd=DEFENSE)


# ------------------------------------------------------------------ 2. figures (only stale ones)
def _local_imports(script, seen=None):
    """gen/*.py modules a script imports (house, ch2map, fig_s03 ...), recursively."""
    seen = seen if seen is not None else set()
    for m in re.finditer(r'^\s*(?:from|import)\s+(\w+)', open(script, encoding='utf-8').read(), re.M):
        p = os.path.join(GEN, m.group(1) + '.py')
        if os.path.exists(p) and p not in seen:
            seen.add(p)
            _local_imports(p, seen)
    return seen


def build_figures(force=False):
    """Run each gen/fig_*.py whose outputs (figs/manifest.json) are missing or older than the script, the
    modules it imports, brand/tokens.py, or the data files it read last time."""
    import json
    man_p = os.path.join(FIGS, 'manifest.json')
    man = json.load(open(man_p)) if os.path.exists(man_p) else {}
    scripts = sorted(glob.glob(os.path.join(GEN, 'fig_*.py')))
    ran = 0
    for s in scripts:
        rel = os.path.relpath(s, HERE)
        outs = {n: e for n, e in man.items() if e['script'] == rel}
        stale = force or not outs
        if not stale:
            deps = {s, os.path.join(BRAND, 'tokens.py')} | _local_imports(s)
            deps |= {os.path.join(DEFENSE, d) for e in outs.values() for d in e['data']}
            missing = [d for d in deps if not os.path.exists(d)]
            if missing:
                fail(f'{rel} depends on missing file(s): {", ".join(map(os.path.relpath, missing))}. '
                     'See defense/data/README.md / DATA.md.')
            svgs = [os.path.join(FIGS, n + '.svg') for n in outs]
            stale = any(not os.path.exists(o) for o in svgs) or \
                max(os.path.getmtime(d) for d in deps) > min(os.path.getmtime(o) for o in svgs)
        if stale:
            r = subprocess.run([sys.executable, s], cwd=GEN, capture_output=True, text=True)
            if r.returncode:
                print(r.stdout, r.stderr, file=sys.stderr)
                fail(f'figure script {os.path.basename(s)} failed')
            ran += 1
    log(f'figures: {ran} rebuilt, {len(scripts) - ran} up to date')


# ------------------------------------------------------------------ 3. tables
def build_tables():
    t = os.path.join(GEN, 'tables.py')
    if os.path.exists(t):
        r = subprocess.run([sys.executable, t], cwd=GEN, capture_output=True, text=True)
        if r.returncode:
            print(r.stdout, r.stderr, file=sys.stderr)
            fail('tables.py failed')
        log('tables:', r.stdout.strip().splitlines()[-1] if r.stdout.strip() else 'done')


# ------------------------------------------------------------------ 4. assemble
SVG_PROLOG = re.compile(r'<\?xml[^>]*\?>\s*|<!DOCTYPE[^>]*>\s*')
FIG_LINE = re.compile(r'^!\[(?P<alt>[^\]]*)\]\((?P<path>figs/[^)]+\.svg)\)\s*$')
TABLE_LINE = re.compile(r'^<!--\s*table:\s*(?P<name>[\w-]+)\s*-->\s*$')
BRACES = re.compile(r'\{([^{}]+)\}')
SECTION_CLASS = re.compile(r'<!--\s*_class:\s*(section\b[^-]*?)\s*-->')


def inline_svg(path, prefix):
    full = os.path.join(HERE, path)
    if not os.path.exists(full):
        fail(f'figure {path} does not exist (referenced from slides.md)')
    s = open(full, encoding='utf-8').read()
    s = SVG_PROLOG.sub('', s).strip()
    if '<style' in s:
        fail(f'{path}: inlined figures may not carry a <style> block (it would leak into the page); '
             'house.py sets fonts as attributes')
    if '\n\n' in s:
        s = re.sub(r'\n\s*\n', '\n', s)          # a blank line would end the markdown HTML block
    # Namespace ids so figures inlined in one document cannot collide (clipPaths, markers, gradients).
    ids = set(re.findall(r'\bid="([^"]+)"', s))
    for i in sorted(ids, key=len, reverse=True):
        s = re.sub(rf'\bid="{re.escape(i)}"', f'id="{prefix}-{i}"', s)
        s = s.replace(f'url(#{i})', f'url(#{prefix}-{i})')
        s = re.sub(rf'(xlink:)?href="#{re.escape(i)}"', lambda m: f'{m.group(1) or ""}href="#{prefix}-{i}"', s)
    return f'<div class="fig" data-fig="{prefix}">{s}</div>'


def split_front(md):
    m = re.match(r'^---\n(.*?)\n---\n', md, re.S)
    if not m:
        fail('slides.md must start with a Marp front-matter block')
    return md[:m.end()], md[m.end():]


def split_slides(body):
    return re.split(r'^---\s*$', body, flags=re.M)


def expand_builds(slide):
    """A line ![build](figs/x-{a,b,c}.svg) turns the slide into one slide per step (same heading and notes)."""
    lines = slide.split('\n')
    for k, line in enumerate(lines):
        m = FIG_LINE.match(line.strip())
        if m and m.group('alt') == 'build':
            b = BRACES.search(m.group('path'))
            if not b:
                fail(f'build figure without {{a,b,...}}: {line}')
            steps = [x.strip() for x in b.group(1).split(',')]
            out = []
            for st in steps:
                p = m.group('path')[:b.start()] + st + m.group('path')[b.end():]
                l2 = list(lines)
                l2[k] = f'![]({p})'
                out.append('\n'.join(l2))
            return out
    return [slide]


def assemble():
    os.makedirs(BUILD, exist_ok=True)
    # theme: tokens.css + defense.css, font urls pointed back at theme/fonts
    css = open(os.path.join(THEME, 'defense.css'), encoding='utf-8').read()
    tok = open(os.path.join(THEME, 'tokens.css'), encoding='utf-8').read()
    head, rest = css.split('*/', 1)
    css = head + '*/\n' + tok + rest
    css = css.replace("url('fonts/", "url('../theme/fonts/")
    open(os.path.join(BUILD, 'theme.css'), 'w', encoding='utf-8').write(css)

    md = open(SRC, encoding='utf-8').read()
    front, body = split_front(md)
    slides = []
    for s in split_slides(body):
        slides += expand_builds(s)
    out = []
    for s in slides:
        L = []
        for line in s.split('\n'):
            m = FIG_LINE.match(line.strip())
            t = TABLE_LINE.match(line.strip())
            if m:
                name = os.path.splitext(os.path.basename(m.group('path')))[0]
                L += ['', inline_svg(m.group('path'), name), '']
            elif t:
                p = os.path.join(BUILD, 'tables', t.group('name') + '.html')
                if not os.path.exists(p):
                    fail(f'table {t.group("name")} not built ({p}); is it in data/thesis/?')
                L += ['', open(p, encoding='utf-8').read().strip(), '']
            elif SECTION_CLASS.match(line.strip()):
                L.append(line)            # progress class added below, once positions are known
            else:
                L.append(line)
        out.append('\n'.join(L))
    # section dividers: progress fill = position in the deck (unless the slide sets pNN itself)
    n = len(out)
    for i, sl in enumerate(out):
        m = SECTION_CLASS.search(sl)
        if m and not re.search(r'\bp\d+\b', m.group(1)):
            out[i] = sl.replace(m.group(0), m.group(0).replace(m.group(1), f'{m.group(1)} p{round(100 * i / (n - 1))}'), 1)
    text = front + '\n---\n'.join(out)
    open(os.path.join(BUILD, 'slides.md'), 'w', encoding='utf-8').write(text)
    log(f'assembled {len(out)} slides -> build/slides.md')
    return len(out)


# ------------------------------------------------------------------ 5. Marp
def marp(fmt):
    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, 'defense.' + fmt)
    cmd = [os.path.join(HERE, 'node_modules', '.bin', 'marp'), '--no-stdin', '--html', '--allow-local-files',
           '--theme', os.path.join(BUILD, 'theme.css'), os.path.join(BUILD, 'slides.md'), '-o', out]
    if fmt == 'pdf':
        cmd.insert(1, '--pdf')
    t0 = time.time()
    try:
        r = subprocess.run(cmd, cwd=HERE, env=env(), capture_output=True, text=True, timeout=MARP_TIMEOUT)
    except subprocess.TimeoutExpired:
        fail(f'marp ({fmt}) timed out after {MARP_TIMEOUT}s')
    if r.returncode or not os.path.exists(out) or os.path.getmtime(out) < t0:
        print(r.stdout, r.stderr, file=sys.stderr)
        fail(f'marp ({fmt}) did not write {out}')
    log(f'marp {fmt}: {os.path.relpath(out, HERE)} ({time.time() - t0:.1f}s)')
    return out


# ------------------------------------------------------------------ 6. checks
def run_checks():
    sys.path.insert(0, os.path.join(HERE, 'checks'))
    import run_all  # noqa: E402
    problems = run_all.main(HERE)
    if problems:
        fail(f'{problems} check failure(s); see above')


# ------------------------------------------------------------------ 7. contact sheets
def contact_sheet():
    tmp = os.path.join(BUILD, 'pages')
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    subprocess.run(['pdftoppm', '-r', '24', '-png', os.path.join(DIST, 'defense.pdf'), os.path.join(tmp, 'p')],
                   check=True)
    pages = sorted(glob.glob(os.path.join(tmp, 'p-*.png')))
    subprocess.run(['montage', *pages, '-tile', '6x', '-geometry', '+6+6', '-background', '#DDDDDD',
                    os.path.join(DIST, 'contact.png')], check=True)
    log(f'contact sheet: dist/contact.png ({len(pages)} pages)')


def contact_figs():
    svgs = sorted(glob.glob(os.path.join(FIGS, '*.svg')))
    if not svgs:
        return
    tmp = os.path.join(BUILD, 'figpng')
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    e = dict(os.environ, FONTCONFIG_FILE=os.path.join(BRAND, 'fonts.conf'))
    pngs = []
    for s in svgs:
        p = os.path.join(tmp, os.path.basename(s)[:-4] + '.png')
        subprocess.run(['rsvg-convert', '-w', '576', '-b', '#F7F5F0', '-o', p, s], check=True, env=e)
        pngs.append(p)
    subprocess.run(['montage', *pngs, '-tile', '4x', '-geometry', '+8+8', '-title', '', '-label', '%t',
                    '-pointsize', '12', '-background', '#DDDDDD', os.path.join(DIST, 'contact-figs.png')],
                   check=True)
    log(f'figure contact sheet: dist/contact-figs.png ({len(pngs)} figures)')


# ------------------------------------------------------------------ watch
def _sources():
    paths = [SRC, os.path.join(THEME, 'defense.css'), os.path.join(BRAND, 'tokens.py')]
    paths += glob.glob(os.path.join(GEN, '*.py'))
    paths += glob.glob(os.path.join(DATA, 'thesis', '*.yaml')) + glob.glob(os.path.join(DATA, 'derived', '*'))
    paths += glob.glob(os.path.join(DATA, 'bebbo', '*.csv'))
    return {p: os.path.getmtime(p) for p in paths if os.path.exists(p)}


def watch_pdf(checks=True):
    """Full build (PDF) now and again whenever a source changes. A failed build is reported, not fatal."""
    import threading
    last = None
    log('watching slides.md, theme, gen/, tokens, data/ (Ctrl-C to stop)')
    try:
        while True:
            now = _sources()
            if now != last:
                last = now
                r = subprocess.run([sys.executable, os.path.abspath(__file__)] + ([] if checks else ['--no-checks']))
                log('rebuilt dist/defense.pdf' if r.returncode == 0 else 'build FAILED; waiting for the next change')
                last = _sources()
            threading.Event().wait(1.0)
    except KeyboardInterrupt:
        pass


def watch():
    import threading

    def snapshot():
        paths = [SRC, os.path.join(THEME, 'defense.css'), os.path.join(BRAND, 'tokens.py')]
        paths += glob.glob(os.path.join(GEN, '*.py'))
        return {p: os.path.getmtime(p) for p in paths if os.path.exists(p)}

    def rebuild():
        build_tokens()
        build_figures()
        build_tables()
        assemble()

    rebuild()
    srv = subprocess.Popen([os.path.join(HERE, 'node_modules', '.bin', 'marp'), '--no-stdin', '--html',
                            '--allow-local-files', '--theme', os.path.join(BUILD, 'theme.css'),
                            '--server', BUILD], cwd=HERE, env=env())
    log('serving build/ (Marp --server); open http://localhost:8080/slides.md . Ctrl-C to stop.')
    last = snapshot()
    try:
        while True:
            threading.Event().wait(1.0)
            now = snapshot()
            if now != last:
                last = now
                try:
                    rebuild()
                except SystemExit:
                    log('rebuild failed; waiting for the next change')
    except KeyboardInterrupt:
        pass
    finally:
        srv.terminate()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--watch', action='store_true', help='live HTML preview (Marp --server)')
    ap.add_argument('--watch-pdf', action='store_true', help='rebuild the PDF on every change')
    ap.add_argument('--all', action='store_true', help='rebuild every figure')
    ap.add_argument('--no-checks', action='store_true')
    a = ap.parse_args()
    check_data_link()
    check_toolchain()
    if a.watch_pdf:
        return watch_pdf(not a.no_checks)
    if a.watch:
        return watch()
    check_thesis_yaml()
    build_tokens()
    build_figures(force=a.all)
    build_tables()
    assemble()
    marp('html')
    marp('pdf')
    if not a.no_checks and os.path.exists(os.path.join(HERE, 'checks', 'run_all.py')):
        run_checks()
    contact_sheet()
    contact_figs()
    log('done: dist/defense.pdf')


if __name__ == '__main__':
    main()
