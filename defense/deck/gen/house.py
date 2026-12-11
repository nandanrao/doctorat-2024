"""House drawing kit for the defense deck's figures.

Every figure is an SVG on a 960 x 457 canvas: the aspect of the content area
under a Metropolis frame title at 16:9. \fig{} in main.tex scales it to fill that
area at 0.415 pt per px, so the sizes below are what the audience reads:

    FLOOR = 20 px  ->  8 pt   footnotes, sources, "schematic" tags (never smaller)
    TICK  = 22 px  ->  9 pt   tick labels, axis titles, legends
    LABEL = 27 px  -> 11 pt   direct labels, key numbers (= slide body text)
    BIG   = 34 px  -> 14 pt   one headline number per slide, at most

Colours come only from brand/tokens.py (palette D on warm paper). Two meanings:
T.chp = platform / connected / high SES; T.tgt = target / low SES. Everything
else is T.ink, T.mut, T.neu, T.neu_tint, T.rule. Background is transparent (the
slide's warm paper shows through); use T.bg for knock-out fills.

Usage:
    from house import Fig, T
    f = Fig()                      # 960 x 457; Fig(h=540) for a full-height plain frame
    f.text(40, 60, 'Downloaded', size='label', weight='emph', color=T.chp)
    f.rect(40, 70, 300, 30, fill=T.ink)
    f.save('s39-who-used-the-app')  # -> figs/s39-who-used-the-app.svg and .pdf
"""
import os, sys, subprocess
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
BRAND = os.path.join(DECK, '..', 'brand')
sys.path.insert(0, BRAND)
import tokens as T  # noqa: E402

# Overrides for the Marp trial: DECK_FONT (family name), DECK_FIGS (output dir), DECK_FONTCONF.
FONT = os.environ.get('DECK_FONT', T.font_sans)
FIGS_DIR = os.environ.get('DECK_FIGS', os.path.join(DECK, 'figs'))
FONTCONF = os.environ.get('DECK_FONTCONF', os.path.join(BRAND, 'fonts.conf'))

W, H = 960, 457
FLOOR, TICK, LABEL, BIG = 20, 22, 27, 34
SIZES = {'floor': FLOOR, 'tick': TICK, 'label': LABEL, 'big': BIG}
WEIGHTS = {'light': T.weight_body, 'normal': T.weight_label, 'emph': T.weight_emph, 'bold': 600}
STROKE = 2.5      # thinnest data stroke
HAIR = 1.5        # gridlines, rules


class Fig:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.parts = []

    # ---------------------------------------------------------------- primitives
    def raw(self, s):
        self.parts.append(s)
        return self

    def text(self, x, y, s, size='tick', weight='normal', color=None, anchor='start',
             italic=False, extra=''):
        """size: 'floor' | 'tick' | 'label' | 'big' | number (px, must be >= FLOOR)."""
        px = SIZES.get(size, size)
        assert px >= FLOOR, f'font size {px}px is below the {FLOOR}px floor: {s!r}'
        st = f'font-size:{px}px;font-weight:{WEIGHTS.get(weight, weight)};fill:{color or T.ink}'
        if italic:
            st += ';font-style:italic'
        a = {'start': 'start', 'mid': 'middle', 'middle': 'middle', 'end': 'end'}[anchor]
        body = s if s.startswith('<tspan') else escape(s)
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" style="{st}" {extra}>{body}</text>')
        return self

    def rect(self, x, y, w, h, fill=None, stroke=None, sw=HAIR, rx=0, extra=''):
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{max(h, 0):.1f}" rx="{rx}" '
                          f'fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{sw}" {extra}/>')
        return self

    def line(self, x1, y1, x2, y2, color=None, sw=STROKE, dash=None, cap='butt', extra=''):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color or T.ink}" '
                          f'stroke-width="{sw}" stroke-linecap="{cap}"{d} {extra}/>')
        return self

    def path(self, d, fill=None, stroke=None, sw=STROKE, extra=''):
        self.parts.append(f'<path d="{d}" fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{sw}" '
                          f'stroke-linejoin="round" stroke-linecap="round" {extra}/>')
        return self

    def polyline(self, pts, color=None, sw=STROKE, dash=None):
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        return self.path(d, stroke=color or T.ink, sw=sw, extra=f'stroke-dasharray="{dash}"' if dash else '')

    def circle(self, cx, cy, r, fill=None, stroke=None, sw=STROKE):
        self.parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill or "none"}" '
                          f'stroke="{stroke or "none"}" stroke-width="{sw}"/>')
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
        return self.path(f'M{x2:.1f},{y2:.1f} L{l[0]:.1f},{l[1]:.1f} L{r[0]:.1f},{r[1]:.1f} Z', fill=c)

    def tag_schematic(self, x=None, y=None):
        """The required 'schematic' tag for anything not drawn from data."""
        return self.text(self.w - 4 if x is None else x, self.h - 6 if y is None else y,
                         'schematic', size='floor', color=T.mut, anchor='end', italic=True)

    # ---------------------------------------------------------------- scales
    @staticmethod
    def scale(d0, d1, r0, r1):
        return lambda v: r0 + (v - d0) / (d1 - d0) * (r1 - r0)

    # ---------------------------------------------------------------- output
    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}">'
                f'<style>text{{font-family:"{FONT}";font-weight:{T.weight_label};fill:{T.ink}}}</style>'
                + ''.join(self.parts) + '</svg>')

    def save(self, name):
        """Write figs/<name>.svg and figs/<name>.pdf. name = the slide's base, e.g. 's39-who-used-the-app'
        (suffix -a/-b/... for overlay steps of one slide)."""
        figs = FIGS_DIR
        svg = os.path.join(figs, name + '.svg')
        open(svg, 'w', encoding='utf-8').write(self.svg())
        env = dict(os.environ, FONTCONFIG_FILE=FONTCONF)
        subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', svg[:-4] + '.pdf', svg], check=True, env=env)
        print('wrote', os.path.relpath(svg[:-4] + '.pdf', DECK))
        return svg


def fmt(v, d=0):
    """Thousands separator, true minus sign."""
    s = f'{abs(v):,.{d}f}'
    return ('−' if v < 0 else '') + s
