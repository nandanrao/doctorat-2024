"""Write defense/slides/theme/tokens.css from tokens.py. The deck's only source of colours, fonts and sizes.

    python3 brand/build_tokens_css.py        (slides/build.py runs it on every build)

tokens.css holds CSS custom properties only (plus the generated progress classes p0..p100 for section
slides). defense.css uses var(--...) for every colour and font size; the build's colour/size check
rejects any hex literal or px font-size outside tokens.css.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tokens as T  # noqa: E402

OUT = os.path.join(HERE, '..', 'slides', 'theme', 'tokens.css')


def num(v):
    return f'{v:g}'


def css():
    L = ['/* GENERATED from defense/brand/tokens.py by brand/build_tokens_css.py. Never edit. */', ':root {']
    L.append(f'  /* palette {T.ACTIVE} ({T.OPTIONS[T.ACTIVE]["label"]}) on {T.ACTIVE_BG} */')
    for k, v in T.NAMED.items():
        L.append(f'  --{k.replace("_", "-")}: {v};')
    for name in ('chp_ramp', 'tgt_ramp', 'seq_ink', 'div'):
        for i, c in enumerate(getattr(T, name)):
            L.append(f'  --{name.replace("_", "-")}-{i}: {c};')
    L.append('  /* fonts */')
    L.append(f"  --sans: '{T.font_sans}', sans-serif;")
    L.append(f"  --serif: '{T.font_serif}', serif;")
    for k in ('body', 'emph', 'strong', 'light'):
        L.append(f'  --w-{k}: {getattr(T, "weight_" + k)};')
    L.append(f'  /* slide type scale, px at {T.slide_px[0]}x{T.slide_px[1]} */')
    for k, v in T.slide_sizes.items():
        L.append(f'  --fs-{k}: {num(v)}px;')
    L.append(f'  /* figure type scale, px at 1:1 on {T.fig_canvas[0]}x{T.fig_canvas[1]} */')
    for k, v in T.fig_sizes.items():
        L.append(f'  --fig-fs-{k}: {num(v)}px;')
    L.append('  /* regression tables */')
    for k, v in T.tbl.items():
        L.append(f'  --tbl-{k.replace("_", "-")}: {num(v)}px;')
    L.append('}')
    L.append('/* section-divider progress fill: <!-- _class: section p40 --> */')
    L += [f'section.p{p} {{ --p: {p}%; }}' for p in range(0, 101)]
    return '\n'.join(L) + '\n'


def main():
    s = css()
    old = open(OUT).read() if os.path.exists(OUT) else None
    if s != old:
        open(OUT, 'w').write(s)
        print('wrote', os.path.relpath(OUT))


if __name__ == '__main__':
    main()
