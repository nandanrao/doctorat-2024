"""Re-estimate the Bebbo endline ITT (OLS) and TOT (2SLS) regressions of thesis ch. 3 at full precision.

Why: the thesis tables (stargazer, 2 decimals) round coefficients and SEs and report only the
BH-adjusted p-value. For the defense slides we want the unrounded estimate, SE, 95% CI, raw p,
the control-group endline level, and an effect in SD units. This script reproduces the R code in
vlab-research/projects/bebbo/code/regressions.R (lm / ivreg, classical SEs) and checks every
estimate against the thesis tables (coef and SE to 2 dp, N exactly, BH p to 3 sig. digits).

Data pipeline: the first half of pre_post_means.py (a Python port of data.R) is exec'd read-only
(everything before its '# pre_post.R' marker), then the regression controls are added as in data.R.

Model (thesis body.tex l.341-343, regressions.R):  y_i,endline - y_i,baseline = g1 + b T_i + g2 X_i (+ country) + e_i
  X = woman, university, dominant_language, is_parent, age_flag (dropped for 0-2-only outcomes),
      children_count, parent_age_flag, urban;  country dummy in the pooled sample.
  TOT: same, has_learning_event (app learning event between baseline and endline) instrumented by T.
  BH adjustment across the 8 outcomes within each (sample, model).

Run:  uv run --no-project --with pandas --with scipy python itt_tot.py
Writes itt_tot.csv (aggregates only). Columns: sample (Pooled / Serbia [excl. 'impacted', as in the thesis] / Bulgaria),
outcome, model (ITT = OLS, TOT = 2SLS), est, se, 95% CI (t), p_raw, p_bh (BH across the 8 outcomes), n, control-group
means (endline level, baseline level, change), sd_baseline / sd_change (pooled arms, regression sample), *_sdchg = in SD of
the change score (the unit of the thesis power analysis), *_sdbase = in SD of the baseline level, mde80 = ex-post minimum
detectable effect (80% power, 5% two-sided), first stage (T on used-app) and take-up by arm.
"""
import os, re, sys
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'pre_post_means.py')).read()
src = src[:src.index('# pre_post.R')]
src = src.replace("pooled = pd.concat([build('serbia'), build('bulgaria')])\npooled = pooled[pooled.finished_baseline]\n", '')
G = {'__file__': os.path.join(HERE, 'pre_post_means.py'), '__name__': 'pp'}
exec(compile(src, 'pre_post_means.py[prefix]', 'exec'), G)
build = G['build']

def add_controls(df):
    def b(col, targ):
        v = df[col]
        return np.where(v.isna(), np.nan, v.isin(targ).astype(float))
    df = df.copy()
    df['woman'] = b('parent_gender', ['Woman'])
    df['university'] = b('education', ['University'])
    df['dominant_language'] = b('language', ['Serbian', 'Bulgarian'])
    df['is_parent'] = b('relationship_to_child', ['Mother', 'Father'])
    df['urban'] = b('location', ['Capital', 'Large regional centers'])
    df['age_flag'] = df.child_age.map({'0 to 6 months': '0-2', '6 to 12 months': '0-2', '12 to 24 months': '0-2',
                                       '2 to 4 years': '2-6', '4 to 6 years': '2-6'})
    nc = pd.to_numeric(df.number_children, errors='coerce')
    df['children_count'] = np.where(nc.isna(), None, np.where(nc < 4, '1-3', '4+'))
    df['has_learning_event'] = (df.learning_events.fillna(0) > 0).astype(float)
    return df

ser = add_controls(build('serbia')); bul = add_controls(build('bulgaria'))
def impacted(df, code, versions):
    u = set(df.loc[(df.shortcode == code) & df.version.isin(versions), 'userid'])
    return df.userid.isin(u)
ser['impacted'] = impacted(ser, 'bebborsendeng', [1, 3])
bul['impacted'] = impacted(bul, 'bebbobgendeng', [6, 12, 13])
pooled = pd.concat([ser, bul]); pooled = pooled[pooled.finished_baseline]

DOM = {'Knowledge and Awareness': ['health_knw', 'dev_knw_recog'],
       'Confidence and Attitudes': ['confidence', 'attitude'],
       'Practices': ['was_breastfed', 'practices_24', 'practices_agree', 'practices_hostility']}
OUTS = [o for v in DOM.values() for o in v]
DOMAIN_OF = {o: d for d, v in DOM.items() for o in v}
CTRL = ['woman', 'university', 'dominant_language', 'is_parent', 'age_flag', 'children_count', 'parent_age_flag', 'urban']

def difs(dat):
    base = dat[dat.wave == 0][['userid'] + OUTS].rename(columns={o: o + '_b' for o in OUTS})
    w = dat[dat.wave != 0].merge(base, on='userid')
    for o in OUTS:
        w[o + '_lvl'] = w[o]
        w[o] = w[o] - w[o + '_b']
    return w

def design(d, o, extra):
    ctr = [c for c in CTRL if not (o in ('was_breastfed', 'health_knw') and c == 'age_flag')] + extra
    cols = [o, 'treatment', 'has_learning_event'] + ctr
    d = d[cols + [o + '_lvl', o + '_b']].dropna(subset=cols)
    X = pd.get_dummies(d[ctr].astype(str), drop_first=True).astype(float)
    X.insert(0, 'const', 1.0)
    T = (d.treatment == 'treated').astype(float).values
    return d, X.values, T

def ols(y, X):
    XtX = np.linalg.inv(X.T @ X); b = XtX @ X.T @ y; e = y - X @ b
    dfr = len(y) - X.shape[1]; s2 = e @ e / dfr
    return b, np.sqrt(np.diag(s2 * XtX)), dfr

def fit(dat, extra, wave=1):
    rows = []
    w = difs(dat); w = w[w.wave == wave]
    for o in OUTS:
        d, Xc, T = design(w, o, extra)
        y = d[o].values.astype(float)
        # ITT
        X = np.column_stack([T, Xc]); b, se, dfr = ols(y, X)
        # TOT (2SLS, classical SE as ivreg): D instrumented by T
        D = d.has_learning_event.values
        Z = np.column_stack([T, Xc]); Xe = np.column_stack([D, Xc])
        Pz = Z @ np.linalg.solve(Z.T @ Z, Z.T @ Xe)
        bt = np.linalg.solve(Pz.T @ Xe, Pz.T @ y); e = y - Xe @ bt
        s2 = e @ e / dfr; Vt = s2 * np.linalg.inv(Pz.T @ Pz)
        # first stage
        fs, fse, _ = ols(D, Z)
        sd_b = d[o + '_b'].std()  # SD of the baseline level, same sample
        ctl = d[d.treatment == 'control']
        for model, est, s in (('ITT', b[0], se[0]), ('TOT', bt[0], np.sqrt(Vt[0, 0]))):
            t = est / s; p = 2 * stats.t.sf(abs(t), dfr); q = stats.t.ppf(.975, dfr)
            rows.append(dict(outcome=o, domain=DOMAIN_OF[o], model=model, est=est, se=s, lo95=est - q * s, hi95=est + q * s,
                             p_raw=p, n=len(y), df=dfr,
                             control_mean_endline=ctl[o + '_lvl'].mean(), control_mean_baseline=ctl[o + '_b'].mean(),
                             control_mean_change=ctl[o].mean(), sd_baseline=sd_b, sd_change=d[o].std(),
                             first_stage=fs[0], first_stage_se=fse[0], takeup_treated=d.loc[d.treatment == 'treated', 'has_learning_event'].mean(),
                             takeup_control=ctl.has_learning_event.mean()))
    r = pd.DataFrame(rows)
    for m in ('ITT', 'TOT'):
        k = r.model == m
        p = r.loc[k, 'p_raw'].values; n = len(p); o_ = np.argsort(p)
        adj = np.minimum.accumulate((p[o_] * n / np.arange(1, n + 1))[::-1])[::-1]
        out = np.empty(n); out[o_] = np.minimum(adj, 1)
        r.loc[k, 'p_bh'] = out
    return r

SAMPLES = {'Pooled': (pooled, ['country']), 'Serbia': (ser[~ser.impacted], []), 'Bulgaria': (bul, [])}
res = []
for nm, (dat, ex) in SAMPLES.items():
    r = fit(dat, ex); r.insert(0, 'sample', nm); res.append(r)
res = pd.concat(res, ignore_index=True)
# standardized: thesis power analysis (body.tex l.228) states effects in SD of the endline-baseline difference
for c in ('est', 'se', 'lo95', 'hi95'):
    res[c + '_sdchg'] = res[c] / res.sd_change
    res[c + '_sdbase'] = res[c] / res.sd_baseline
# ex-post MDE, 80% power, two-sided 5%: (t_.975 + t_.80) * SE
res['mde80'] = (stats.t.ppf(.975, res.df) + stats.t.ppf(.80, res.df)) * res.se
res['mde80_sdchg'] = res.mde80 / res.sd_change

# ---- check against the thesis tables
TEX = '/home/nandan/Documents/doctorat/thesis/chapters/03-bebbo/regressions'
PRETTY = {'health_knw': 'Vaccine Knowledge', 'dev_knw_recog': 'Child Dev. Knowledge', 'confidence': 'Parenting Confidence',
          'attitude': 'Attitude to Phys. Punishment', 'was_breastfed': 'Breastfed', 'practices_24': 'Activities Past 24h',
          'practices_agree': 'Positive Practices', 'practices_hostility': 'Hostile Practices'}
def num(s): return float(s.replace('$-$', '-').replace(',', '').strip())
bad = 0
for nm in SAMPLES:
    for m, mm in (('ITT', 'OLS'), ('TOT', '2SLS')):
        for dom, outs in DOM.items():
            t = open(f'{TEX}/{nm}: {mm} - Endline - {dom}.tex').read()
            def row(lab):
                return [x.strip() for x in re.search(rf'\n\s*{re.escape(lab)}\s*&(.*?)\\\\', t).group(1).split('&')]
            coef = row('Used App' if m == 'TOT' else 'Treatment'); ses = re.search(r'Treatment|Used App', t) and \
                [x.strip() for x in re.search(rf'(?:Treatment|Used App)\s*&.*?\\\\\s*\n\s*&(.*?)\\\\', t).group(1).split('&')]
            ps = row('Adjusted Treatment p-value'); ns = row('Observations')
            for i, o in enumerate(outs):
                g = res[(res['sample'] == nm) & (res.model == m) & (res.outcome == o)].iloc[0]
                tc = num(re.sub(r'\^\{.*?\}|\$', '', coef[i])); ts = num(ses[i].strip('()'))
                ok = (abs(round(g.est, 2) - tc) < .006 and abs(round(g.se, 2) - ts) < .006 and int(num(ns[i])) == g.n
                      and abs(float(f'{g.p_bh:.3g}') - num(ps[i])) < 0.0015)
                g_ = f'{nm:8s} {m} {o:20s} est {g.est:+.4f}/{tc:+.2f} se {g.se:.4f}/{ts:.2f} n {g.n}/{ns[i]} pBH {g.p_bh:.3f}/{ps[i]}'
                if not ok: bad += 1; print('MISMATCH', g_, file=sys.stderr)
                elif nm == 'Pooled': print('ok', g_, file=sys.stderr)
print(f'{bad} mismatches vs thesis tables', file=sys.stderr)
res.to_csv(os.path.join(HERE, '..', '..', 'data', 'bebbo', 'itt_tot.csv'), index=False, float_format='%.5f')
pd.set_option('display.width', 250)
print(res[res['sample'] == 'Pooled'][['outcome', 'model', 'est', 'se', 'lo95', 'hi95', 'p_raw', 'p_bh', 'n', 'control_mean_endline', 'sd_change', 'est_sdchg', 'lo95_sdchg', 'hi95_sdchg', 'mde80_sdchg', 'first_stage']].to_string())

# sidecar: source + date (defense/derive/_common.py)
sys.path.insert(0, os.path.join(HERE, '..'))
from _common import meta  # noqa: E402
meta('../bebbo/itt_tot.csv', __file__, [G['PROJ']], len(res), 'ITT / TOT re-estimated per outcome; aggregates only')
