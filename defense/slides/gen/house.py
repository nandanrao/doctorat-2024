"""House drawing kit for the defense deck's figures (Marp, 1280 x 720 slides).

Every figure is an SVG on the 1152 x 560 content area below a frame title, drawn 1:1: one SVG px is one slide
px, so the sizes below are what the audience reads. They come from brand/tokens.py (fig_sizes):

    floor  12   sources, "schematic", footnotes (never smaller: asserted)
    note   14
    tick   15   ticks, axis titles, column sub-heads
    label  17   row labels, direct labels, values
    head   21   block names / outcome names
    big    34   one headline number per slide, at most

Strokes: data >= T.fig_stroke (2 px), hairlines >= T.fig_hair (1 px).

Grid. Figures ported from the Beamer deck were laid out on a 960-unit grid. Fig(grid=1.2) keeps their
coordinates and scales the whole drawing to 1152 x 560 with one transform; house divides every font size and
stroke width by the grid, so text and lines still render at the sizes above. New figures use grid=1 (the
default) and 1152 x 560 coordinates directly (the reference: fig_s26_survey_outcomes.py).

Colours come only from brand/tokens.py (palette D on warm paper). Two meanings: T.chp = platform / connected /
high SES; T.tgt = target / low SES. Everything else T.ink, T.mut, T.neu, T.neu_tint, T.rule (+ ramps).
Background is transparent; T.bg only for knock-outs.

Data: figures read only defense/data/ through house.data('thesis/x.yaml') (or house.load_yaml / read_csv),
which records the file as a dependency of the figure and fails with a pointer to the derive script when a file
is missing.

Fonts: the SVG is inlined into the slide (build.py), so the theme's @font-face applies. The root <svg> carries
font-family; no <style> block (it would leak into the page). house.check_glyphs() fails on any character the
font lacks; house.measure() gives text widths for wrapping.

Usage:
    import house
    from house import Fig, T
    f = Fig()                                   # 1152 x 560, 1:1
    f.text(40, 60, 'Downloaded', size='label', weight='emph', color=T.chp)
    f.save('s39-who-used-the-app')              # -> slides/figs/s39-who-used-the-app.svg
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
from xml.sax.saxutils import escape, unescape

HERE = os.path.dirname(os.path.abspath(__file__))
SLIDES = os.path.dirname(HERE)
DEFENSE = os.path.dirname(SLIDES)
BRAND = os.path.join(DEFENSE, 'brand')
DATA = os.environ.get('DEFENSE_DATA', os.path.join(DEFENSE, 'data'))   # override: tests only
FIGS_DIR = os.path.join(SLIDES, 'figs')
FONT_DIR = os.path.join(SLIDES, 'theme', 'fonts')
MANIFEST = os.path.join(FIGS_DIR, 'manifest.json')
sys.path.insert(0, BRAND)
import tokens as T  # noqa: E402

FONT = T.font_sans
W, H = T.fig_canvas
SIZES = dict(T.fig_sizes)
FLOOR = SIZES['floor']
NOTE, TICK, LABEL, HEAD, BIG = (SIZES[k] for k in ('note', 'tick', 'label', 'head', 'big'))
WEIGHTS = {'light': T.weight_light, 'normal': T.weight_label, 'emph': T.weight_emph, 'bold': T.weight_strong}
STROKE = T.fig_stroke     # thinnest data stroke (rendered px)
HAIR = T.fig_hair         # thinnest hairline (rendered px)

# Font files by (weight, italic); the TTFs the theme loads.
FONT_FILES = {(300, False): 'IBMPlexSans-300.ttf', (400, False): 'IBMPlexSans-400.ttf',
              (400, True): 'IBMPlexSans-400i.ttf', (500, False): 'IBMPlexSans-500.ttf',
              (600, False): 'IBMPlexSans-600.ttf'}

_deps = set()             # data files read by the running script (recorded in the manifest)


# ------------------------------------------------------------------ data access
def data(rel, derive=None):
    """Absolute path of defense/data/<rel>; records it as a dependency. Fails if missing."""
    p = os.path.join(DATA, rel)
    if not os.path.isdir(DATA):
        sys.exit(f'defense/data is missing: it is a symlink into Dropbox, see defense/DATA.md')
    if not os.path.exists(p):
        hint = f' Run defense/derive/{derive} to write it.' if derive else ' See defense/data/README.md.'
        sys.exit(f'missing data file defense/data/{rel}.{hint}')
    _deps.add(os.path.relpath(p, DEFENSE))
    return p


def load_yaml(rel):
    import yaml
    return yaml.safe_load(open(data(rel), encoding='utf-8'))


def read_csv(rel, derive=None):
    return list(csv.DictReader(open(data(rel, derive), encoding='utf-8')))


def load_json(rel, derive=None):
    return json.load(open(data(rel, derive), encoding='utf-8'))


def val(entry):
    """A YAML number entry is either a bare number or {value: x, source: ...}."""
    return entry['value'] if isinstance(entry, dict) and 'value' in entry else entry


# ------------------------------------------------------------------ fonts
_cmaps = {}
_pil = {}


def _font_path(weight=400, italic=False):
    w = WEIGHTS.get(weight, weight)
    return os.path.join(FONT_DIR, FONT_FILES.get((w, italic), FONT_FILES[(400, italic)]))


def check_glyphs(text, weight=400, italic=False):
    """Raise if any character of `text` is missing from the font file that renders it."""
    p = _font_path(weight, italic)
    if p not in _cmaps:
        from fontTools.ttLib import TTFont
        _cmaps[p] = set(TTFont(p)['cmap'].getBestCmap())
    missing = sorted({ch for ch in text if ord(ch) not in _cmaps[p] and not ch.isspace()})
    if missing:
        raise AssertionError(f'glyphs missing from {os.path.basename(p)}: '
                             + ' '.join(f'{c!r} U+{ord(c):04X}' for c in missing) + f' in {text!r}')


def measure(text, px, weight=400, italic=False):
    """Rendered width in px of `text` at font size `px`."""
    from PIL import ImageFont
    key = (_font_path(weight, italic), px)
    if key not in _pil:
        _pil[key] = ImageFont.truetype(key[0], px)
    return _pil[key].getlength(text)


def wrap(text, px, width, weight=400):
    """Greedy word wrap to `width` px; returns a list of lines."""
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if measure(t, px, weight) <= width or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out + [cur]


# ------------------------------------------------------------------ the figure
class Fig:
    def __init__(self, w=None, h=None, grid=1.0):
        """w, h: rendered size in slide px (default 1152 x 560). grid: drawing units per... see module doc:
        coordinates passed to the primitives are multiplied by `grid` on output."""
        self.w, self.h = w or W, h or H
        self.k = float(grid)
        self.parts = []
        self.texts = []          # (text, weight, italic) for the glyph check

    # ---------------------------------------------------------------- helpers
    def _fs(self, size):
        px = SIZES.get(size, size)
        assert px >= FLOOR, f'font size {px}px is below the {FLOOR}px floor'
        return px

    def _sw(self, sw):
        return max(sw, HAIR) / self.k

    @property
    def gw(self):
        """Canvas width in drawing units."""
        return self.w / self.k

    @property
    def gh(self):
        return self.h / self.k

    # ---------------------------------------------------------------- primitives
    def raw(self, s):
        """Raw SVG in drawing units (scaled by the grid with everything else). No <text> here: use text()."""
        assert '<text' not in s, 'use Fig.text() for text (sizes and glyphs are checked there)'
        self.parts.append(s)
        return self

    def text(self, x, y, s, size='tick', weight='normal', color=None, anchor='start',
             italic=False, extra=''):
        """size: 'floor' | 'note' | 'tick' | 'label' | 'head' | 'big' | px (>= floor). Sizes are rendered px."""
        px = self._fs(size)
        w = WEIGHTS.get(weight, weight)
        st = f'font-size:{px / self.k:.3f}px;font-weight:{w};fill:{color or T.ink}'
        if italic:
            st += ';font-style:italic'
        a = {'start': 'start', 'mid': 'middle', 'middle': 'middle', 'end': 'end'}[anchor]
        if s.startswith('<tspan'):
            plain = unescape(re.sub(r'<[^>]+>', '', s))
            body = s
        else:
            plain, body = s, escape(s)
        self.texts.append((plain, w, italic))
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" style="{st}" {extra}>{body}</text>')
        return self

    def math(self, x, y, tex, size='math', color=None, anchor='mid', valign='baseline'):
        """TeX typeset by MathJax (the same as the slides' maths), embedded as paths. (x, y) is the baseline.
        valign='middle' puts the box's vertical middle at y instead.
        size: a slide_sizes key ('math' = 30 px, as display maths on a slide) or px. Colour a part with
        {\\color{#RRGGBB} ...} using a token hex (\\color is a switch: keep it inside braces). Returns the rendered width in drawing units."""
        px = T.slide_sizes.get(size, size) if isinstance(size, str) else size
        assert px >= FLOOR, f'maths size {px}px is below the {FLOOR}px floor'
        node = shutil.which('node') or os.path.expanduser('~/.nvm/versions/node/v24.21.0/bin/node')
        out = subprocess.run([node, os.path.join(HERE, 'tex2svg.cjs'), tex], capture_output=True, text=True,
                             check=True).stdout
        assert 'merror' not in out, f'MathJax could not typeset {tex!r}: {re.findall(r"data-mjx-error=.([^\"]+)", out)}'
        vx, vy, vw, vh = (float(v) for v in re.search(r'viewBox="([^"]+)"', out).group(1).split())
        inner = re.search(r'<svg[^>]*>(.*)</svg>', out, re.S).group(1)
        k = px / self.k / 1000                       # MathJax units are 1/1000 em
        w = vw * k
        x0 = {'start': x, 'mid': x - w / 2, 'middle': x - w / 2, 'end': x - w}[anchor]
        if valign == 'middle':
            y = y - (vy + vh / 2) * k
        self.parts.append(f'<g style="color:{color or T.ink}" transform="translate({x0:.2f},{y:.2f}) '
                          f'scale({k:.5f}) translate({-vx:.1f},0)">{inner}</g>')
        return w

    def rect(self, x, y, w, h, fill=None, stroke=None, sw=HAIR, rx=0, extra=''):
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{max(h, 0):.1f}" rx="{rx}" '
                          f'fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{self._sw(sw):.2f}" {extra}/>')
        return self

    def line(self, x1, y1, x2, y2, color=None, sw=STROKE, dash=None, cap='butt', extra=''):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color or T.ink}" '
                          f'stroke-width="{self._sw(sw):.2f}" stroke-linecap="{cap}"{d} {extra}/>')
        return self

    def path(self, d, fill=None, stroke=None, sw=STROKE, extra=''):
        self.parts.append(f'<path d="{d}" fill="{fill or "none"}" stroke="{stroke or "none"}" '
                          f'stroke-width="{self._sw(sw):.2f}" stroke-linejoin="round" stroke-linecap="round" {extra}/>')
        return self

    def polyline(self, pts, color=None, sw=STROKE, dash=None):
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        return self.path(d, stroke=color or T.ink, sw=sw, extra=f'stroke-dasharray="{dash}"' if dash else '')

    def circle(self, cx, cy, r, fill=None, stroke=None, sw=STROKE):
        self.parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill or "none"}" '
                          f'stroke="{stroke or "none"}" stroke-width="{self._sw(sw):.2f}"/>')
        return self

    def arrow(self, x1, y1, x2, y2, color=None, sw=STROKE, head=10):
        """Straight arrow with a filled triangular head at (x2, y2)."""
        import math
        c = color or T.ink
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
        self.line(x1, y1, bx, by, color=c, sw=sw)
        l = (bx + head * .5 * math.sin(a), by - head * .5 * math.cos(a))
        r = (bx - head * .5 * math.sin(a), by + head * .5 * math.cos(a))
        return self.path(f'M{x2:.1f},{y2:.1f} L{l[0]:.1f},{l[1]:.1f} L{r[0]:.1f},{r[1]:.1f} Z', fill=c, sw=HAIR)

    def tag_schematic(self, x=None, y=None, s='schematic'):
        """The required 'schematic' tag for anything not drawn from data."""
        return self.text(self.gw - 4 if x is None else x, self.gh - 6 if y is None else y,
                         s, size='floor', color=T.mut, anchor='end', italic=True)

    # ---------------------------------------------------------------- scales
    @staticmethod
    def scale(d0, d1, r0, r1):
        return lambda v: r0 + (v - d0) / (d1 - d0) * (r1 - r0)

    # ---------------------------------------------------------------- output
    def svg(self):
        body = ''.join(self.parts)
        if self.k != 1:
            body = f'<g transform="scale({self.k:g})">{body}</g>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w:g} {self.h:g}" '
                f'width="{self.w:g}" height="{self.h:g}" font-family="{FONT}" fill="{T.ink}">' + body + '</svg>')

    def save(self, name):
        """Write slides/figs/<name>.svg. name = the slide's base, e.g. 's39-who-used-the-app'
        (suffix -a/-b/... for build steps of one slide). Checks glyphs and records the manifest."""
        for s, w, it in self.texts:
            check_glyphs(s, w, it)
        os.makedirs(FIGS_DIR, exist_ok=True)
        svg = os.path.join(FIGS_DIR, name + '.svg')
        open(svg, 'w', encoding='utf-8').write(self.svg())
        _record(name)
        print('wrote', os.path.relpath(svg, SLIDES))
        return svg


def _record(name):
    """figs/manifest.json: figure -> generator script and the data files it read (build.py uses it for staleness)."""
    script = os.path.relpath(os.path.abspath(sys.argv[0]), SLIDES)
    m = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
    m[name] = {'script': script, 'data': sorted(_deps)}
    json.dump(dict(sorted(m.items())), open(MANIFEST, 'w'), indent=1)
    open(MANIFEST, 'a').write('\n')


def fmt(v, d=0):
    """Thousands separator, true minus sign."""
    s = f'{abs(v):,.{d}f}'
    return ('−' if v < 0 else '') + s


def sgn(v, d=1):
    """Signed number with a true minus: +1.2 / −1.2 / ±0.0."""
    return ('+' if v > 0 else '−' if v < 0 else '±') + f'{abs(v):.{d}f}'
