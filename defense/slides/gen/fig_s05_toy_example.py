"""Slide 5 · Toy example (card f1 · E · Toy example: 50/50, $1 vs $9). Two overlay steps:
  -a  the three familiar plans (people 50/50, dollars 50/50, quota 500/500)
  -b  adds the cost-aware plan (n_h proportional to 1/sqrt(p_h)), the lowest variance.
Data: none (closed form, illustrative). Two equal groups (W = 1/2), sigma = 6 in both, prices $1 and $9,
budget $1,200; variance of the stratified mean = 9 (1/n1 + 1/n2). Same numbers as viz-brainstorm/gen/f1e3.py.
People bars are drawn to scale (bar length = respondents); dollar bars always total $1,200."""

from house import Fig, T, fmt

W, p, B, sig = (0.5, 0.5), (1, 9), 1200, 6


def plan(a):
    k = [W[i] / p[i] ** a for i in range(2)]
    s = B / sum(k[i] * p[i] for i in range(2))
    return [k[i] * s for i in range(2)]


def var(n):
    return sum(W[i] ** 2 * sig**2 / n[i] for i in range(2))


ROWS = [
    ("People 50/50", "ignores price", plan(0)),
    ("Dollars 50/50", "over-weights price", plan(1)),
    ("Quota 500/500", "$9 group 422 short", [500, 700 / 9]),
    ("Cost-aware", "n proportional to 1/√price", plan(0.5)),
]
C1, C9 = (
    T.chp_ramp[1],
    T.chp,
)  # $1 group light, $9 group dark: price is terracotta (s04 math)

# columns
LX = 0  # row labels
PX0, PW, NMAX = 300, 170, 667  # people bars: x start, width at NMAX respondents
DX0, DW = 610, 160  # dollar bars: x start, full width = $1,200
VX = 960  # variance, right-aligned
TOP, STEP, BH = 118, 84, 32


def draw(step):
    f = Fig(grid=1.2)
    # the problem, one line
    f.text(
        0,
        30,
        "Assume equal variance and weights. Minimize 1/n₁ + 1/n₂   subject to   $1·n₁ + $9·n₂ = $1,200",
        size="label",
    )
    # key + column heads
    hy = 82
    f.rect(0, hy - 16, 18, 18, fill=C1)
    f.text(26, hy, "$1 group", size="tick")
    f.rect(130, hy - 16, 18, 18, fill=C9)
    f.text(156, hy, "$9 group", size="tick")
    f.text(PX0 + PW / 2, hy, "people", size="tick", color=T.mut, anchor="mid")
    f.text(DX0 + DW / 2, hy, "dollars", size="tick", color=T.mut, anchor="mid")
    f.text(VX, hy, "variance", size="tick", color=T.mut, anchor="end")
    f.line(0, hy + 12, 960, hy + 12, color=T.rule, sw=1.5)
    for i, (name, sub, n) in enumerate(ROWS):
        if i == 3 and step == "a":
            break
        best = i == 3
        y = TOP + i * STEP
        f.text(LX, y + 22, name, size="label", weight="emph" if best else "normal")
        f.text(LX, y + 50, sub, size="tick", color=T.mut)
        # people, to scale
        w1, w9 = PW * n[0] / NMAX, PW * n[1] / NMAX
        f.rect(PX0, y, w1, BH, fill=C1).rect(PX0 + w1, y, w9, BH, fill=C9)
        f.text(PX0 - 10, y + 24, fmt(n[0]), size="tick", anchor="end")
        f.text(PX0 + w1 + w9 + 10, y + 24, fmt(n[1]), size="tick")
        # dollars, always $1,200
        d = [n[0] * p[0], n[1] * p[1]]
        v1 = DW * d[0] / B
        f.rect(DX0, y, v1, BH, fill=C1).rect(DX0 + v1, y, DW - v1, BH, fill=C9)
        f.text(DX0 - 10, y + 24, "$" + fmt(d[0]), size="tick", anchor="end")
        f.text(DX0 + DW + 10, y + 24, "$" + fmt(d[1]), size="tick")
        f.text(
            VX,
            y + 26,
            f"{var(n):.3f}",
            size="big" if best else "label",
            weight="bold" if best else "normal",
            color=T.ink if best else T.mut,
            anchor="end",
        )
    f.save(f"s05-toy-example-{step}")


for s in "ab":
    draw(s)
