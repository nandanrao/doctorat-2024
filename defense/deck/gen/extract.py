"""STOPGAP: pull each decided visual out of viz-brainstorm/index.html, recolour it
to the brand tokens (palette D on warm), and write figs/sNN-<slug>.{svg,pdf}.

Slides with a gen/fig_sNN_*.py are skipped: that generator
that draws them at slide size (960x457) with the house minimum font sizes.
Run from anywhere:  python3 deck/gen/extract.py
"""
import re, os, sys, subprocess, shutil, html as H
HERE = os.path.dirname(os.path.abspath(__file__))
DECKDIR = os.path.dirname(HERE)
BRAIN = os.path.join(DECKDIR, '..', 'viz-brainstorm')
sys.path.insert(0, os.path.join(DECKDIR, '..', 'brand'))
import tokens as T
FIGS = os.path.join(DECKDIR, 'figs')
FONTCONF = os.path.join(DECKDIR, '..', 'brand', 'fonts.conf')

src = open(os.path.join(BRAIN, 'gen', 'deck.py'), encoding='utf-8').read()
s = open(os.path.join(BRAIN, 'index.html'), encoding='utf-8').read()
ns = {'s': s, 're': re, 'html': H}
exec(src[src.find('def need'):src.find('DECK=[')], ns)
DECK = eval('[' + src.split('DECK=[')[1].split('\n]\n')[0] + ']')

# ---- CSS: every rule from the page, with the brainstorm vars mapped to tokens
VARS = {'card': T.bg, 'bg': T.bg, 'tgt': T.tgt, 'tgt-s': T.tgt_tint, 'chp': T.chp,
        'chp-s': T.chp_tint, 'ink': T.ink, 'mut': T.mut, 'neu': T.neu,
        'neu-s': T.neu_tint, 'rule': T.rule,
        'serif': f"'{T.font_sans}'", 'sans': f"'{T.font_sans}'"}
# Off-palette literals (campaign maps, f4 heat ramp) -> nearest meaning in the house palette.
LIT = {
    '#3d5fa6': T.chp_tint,                      # national campaign wash = what the platform did
    '#1b7837': T.ink, '#1f8a4c': T.ink, '#4cc27e': T.ink, '#4cc26a': T.ink, '#1e9a48': T.ink,  # treated
    '#c8322b': T.neu, '#f0675f': T.neu, '#d6604d': T.neu, '#ef6255': T.neu, '#c42f24': T.neu,  # control
    '#f4a582': T.neu, '#1f4a6e': T.ink,
}
def vars_sub(t):
    t = re.sub(r'light-dark\(([^,()]+),[^()]+\)', r'\1', t)
    t = re.sub(r'var\(--([a-z0-9-]+)(?:,[^)]*)?\)', lambda m: VARS.get(m.group(1), m.group(0)), t)
    t = re.sub(r'font-family:\s*serif', f"font-family:'{T.font_sans}'", t)
    for k, v in LIT.items():
        t = re.sub(re.escape(k), v, t, flags=re.I)
    return t

css = []
for st in re.findall(r'<style[^>]*>(.*?)</style>', s, re.S):
    for rule in re.findall(r'[^{}]+\{[^{}]*\}', st):
        sel = rule.split('{')[0]
        if '@' in sel or ':root' in sel or 'body' in sel or 'html' in sel: continue
        css.append(rule.strip())
CSS = vars_sub('\n'.join(css)).replace(f'font-size:14px', 'font-size:14px', 1)
CSS += f'\ntext{{font-family:"{T.font_sans}";font-weight:{T.weight_label}}}'
DEFS = re.search(r'<svg width="0" height="0"[^>]*>(<defs>.*?</defs>)</svg>', s, re.S).group(1)

def slug(t):
    return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')[:40]

def to_pdf(svg_path):
    pdf = svg_path[:-4] + '.pdf'
    env = dict(os.environ, FONTCONFIG_FILE=FONTCONF)
    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', pdf, svg_path], check=True, env=env)
    return pdf

# Slides with their own generator gen/fig_sNN_*.py are redrawn at slide size: skip them here.
import glob
# Slides now set natively in main.tex (math, tables): no stopgap either.
NATIVE = {4, 25, 40}
REDRAWN = {f's{n:02d}' for n in NATIVE} | {os.path.basename(g)[4:7] for g in glob.glob(os.path.join(HERE, 'fig_s[0-9][0-9]_*.py'))}

manifest = []
n = 0
for t, k, h in DECK:
    if k is None: continue
    n += 1
    base = f's{n:02d}-{slug(t)}'
    if isinstance(h, tuple) and h[0] == 'text':
        manifest.append((n, t, 'text', [])); continue
    if f's{n:02d}' in REDRAWN:
        manifest.append((n, t, 'redrawn', [base])); continue
    body = ns['fig'](k, h[1]) if isinstance(h, tuple) else ns['card'](k, h)
    vis, _ = ns['visual'](body)
    out = []
    svgs = re.findall(r'<svg\b.*?</svg>', vis, re.S)
    for i, sv in enumerate(svgs):
        name = base + (f'-{chr(97+i)}' if len(svgs) > 1 else '')
        vb = re.search(r'viewBox="([^"]+)"', sv).group(1).split()
        w, hgt = float(vb[2]), float(vb[3])
        head = re.match(r'<svg\b[^>]*>', sv).group(0)
        sv = re.sub(r'\s(width|height|style)="[^"]*"', '', head) + sv[len(head):]
        sv = re.sub(r'<svg\b', f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w*2:g}" height="{hgt*2:g}"', sv, count=1)
        sv = sv.replace('xmlns="http://www.w3.org/2000/svg" xmlns="http://www.w3.org/2000/svg"', 'xmlns="http://www.w3.org/2000/svg"')
        first = sv.find('>') + 1
        sv = sv[:first] + f'<style>{CSS}</style>' + DEFS + vars_sub(sv[first:])
        sv = sv.replace('&nbsp;', '&#160;').replace('&thinsp;', '&#8201;').replace('&minus;', '&#8722;').replace('&ndash;', '&#8211;').replace('&mdash;', '&#8212;').replace('&times;', '&#215;').replace('&middot;', '&#183;').replace('&hellip;', '&#8230;').replace('&le;', '&#8804;').replace('&ge;', '&#8805;').replace('&asymp;', '&#8776;').replace('&sigma;', '&#963;').replace('&rarr;', '&#8594;').replace('&darr;', '&#8595;')
        sv = re.sub(r'&(?!#|amp;|lt;|gt;|quot;|apos;)([a-zA-Z]+);', lambda m: H.unescape(m.group(0)), sv)
        # repair HTML-isms that browsers forgive and XML does not
        sv = re.sub(r'&(?![a-zA-Z#][a-zA-Z0-9]*;)', '&amp;', sv)  # bare '&'
        sv = re.sub(r'(<text[^>]*?)\sstyle="[^"]*"(\s[^>]*?style=")', r'\1\2', sv)   # duplicate style attr: keep the last
        sv = re.sub(r'>([^<]*)<(?=[\s\d=])', lambda m: '>' + m.group(1) + '&lt;', sv)  # bare '<' in text
        fp = os.path.join(FIGS, name + '.svg')
        open(fp, 'w', encoding='utf-8').write(sv)
        try:
            to_pdf(fp); out.append(name)
        except subprocess.CalledProcessError as e:
            print('FAIL', name, e)
    for i, im in enumerate(re.findall(r'<img[^>]*src="([^"]+)"', vis)):
        ext = os.path.splitext(im)[1].lower()
        name = base + (f'-img{i+1}' if True else '')
        dst = os.path.join(FIGS, name + ('.png' if ext == '.gif' else ext))
        srcp = os.path.join(BRAIN, im)
        if ext == '.gif':
            subprocess.run(['magick', srcp + '[0]', dst], check=True)
        else:
            shutil.copy(srcp, dst)
        out.append(os.path.basename(dst))
    kind = 'table' if '<table' in vis else ('raster' if not svgs else 'svg')
    manifest.append((n, t, kind, out))

with open(os.path.join(FIGS, 'MANIFEST.tsv'), 'w') as f:
    for n, t, kind, out in manifest:
        f.write(f'{n}\t{t}\t{kind}\t{" ".join(out)}\n')
for row in manifest: print(*row)
