"""The 72-cell grid of the US design (slides 8 and 9), shared so both slides put every cell in the same place
and the two can be flipped back and forth. Gender blocks side by side; in each, education groups; in each,
urban / suburban / rural columns; age rows. Drawing units on Fig(grid=1.2)."""
from house import T

AGES = ['18-29', '30-44', '45-64', '65+']
EDUS = [('low', 'low edu'), ('medium', 'mid edu'), ('high', 'high edu')]
LOCS = ['urban', 'suburban', 'rural']
GENDERS = (('men', 'Men'), ('women', 'Women'))

CW, CH, G, EG, GG = 41, 54, 3, 14, 34
X0, Y0 = 84, 92
EW = 3 * CW + 2 * G                       # one education group
BW = 3 * EW + 2 * EG                      # one gender block


def grid(f, cell):
    """Draw the frame (headers, axis labels) and call cell(x, y, key) for each of the 72 cells,
    key = (gender, age, education, location); the cell is CW x CH at (x, y)."""
    for gi, (g, glab) in enumerate(GENDERS):
        bx = X0 + gi * (BW + GG)
        f.text(bx + BW / 2, 26, glab, size='label', weight='emph', anchor='mid')
        for e, (ed, elab) in enumerate(EDUS):
            ex = bx + e * (EW + EG)
            f.text(ex + EW / 2, 62, elab, size='tick', color=T.mut, anchor='mid')
            for k, l in enumerate(LOCS):
                x = ex + k * (CW + G)
                f.text(x + CW / 2, Y0 + 4 * (CH + G) + 18, l[0].upper(), size='floor', color=T.mut, anchor='mid')
                for a, ag in enumerate(AGES):
                    cell(x, Y0 + a * (CH + G), (g, ag, ed, l))
    for a, ag in enumerate(AGES):
        f.text(X0 - 12, Y0 + a * (CH + G) + CH / 2 + 8, ag.replace('-', '–'), size='tick', anchor='end')
