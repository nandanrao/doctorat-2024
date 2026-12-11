"""Reproduce the numbers behind the Bebbo paper's pooled pre/post charts (Figures E5-E7).

Python port of the pipeline in vlab-research/projects/bebbo/code/{data.R, functions.R,
app_data.R, pre_post.R} (R packages are not installed here; renv does not restore).
Reads the project data READ-ONLY and writes aggregates only (no user IDs).

Run:  uv run --no-project --with pandas python pre_post_means.py
"""
import os, re, sys
import numpy as np
import pandas as pd

PROJ = '/home/nandan/Documents/vlab-research/projects/bebbo'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'bebbo', 'pre_post_means.csv')  # data/ = Dropbox symlink, see DATA.md

key = pd.read_csv(f'{PROJ}/data/raw/Bebbo Evaluation Survey - Serbia - English Analysis notes.xlsx - Baseline.csv')
key.loc[key.variable == 'past_24h_play', 'Correct'] = 'Yes'
BASELINE_CONTROLS = key.loc[key['Baseline Control'] == True, 'variable'].tolist()

LET = ['A', 'B', 'C', 'D', 'E']
def parse_mult(x):
    return [p for p in str(x).split(', ') if p in LET]

likert_rows = key[key.Correct.notna() & key.Correct.map(lambda c: len(parse_mult(c)) > 1)]
bin_rows = key[key.Correct.notna() & ~key.variable.isin(likert_rows.variable)]

CONSTRUCTS = ['health_knw', 'dev_knw_recog', 'confidence', 'attitude',
              'was_breastfed', 'practices_24', 'practices_agree', 'practices_hostility']
MAPPING = {c: key.loc[key.construct_variable == c, 'variable'].tolist() for c in CONSTRUCTS}
PRETTY = {'health_knw': 'Vaccine Knowledge', 'dev_knw_recog': 'Child Dev. Knowledge',
          'confidence': 'Parenting Confidence', 'attitude': 'Attitude to Phys. Punishment',
          'was_breastfed': 'Breastfed', 'practices_24': 'Activities Past 24h',
          'practices_agree': 'Positive Practices', 'practices_hostility': 'Hostile Practices'}
# natural-scale range of each construct as coded (min, max)
RANGE = {'health_knw': (0, 1), 'dev_knw_recog': (0, 1), 'confidence': (1, 4), 'attitude': (1, 4),
         'was_breastfed': (0, 1), 'practices_24': (0, 6), 'practices_agree': (1, 4),
         'practices_hostility': (1, 4)}
FLIPPED_BG = ['laugh_together', 'joke_with_child', 'smile_around_child', 'play_on_floor',
              'snap_at_child', 'lose_patience_punish', 'threaten', 'make_fun_of']
LEARNING = ['advise_details_opened', 'game_details_opened', 'child_milestone_tracked',
            'child_measurement_entered', 'child_vaccine_entered', 'child_health_checkup_entered']


def likert(df):
    for _, r in likert_rows.iterrows():
        col = r.variable
        if col not in df: continue
        ans = r.answers
        labs = {}
        for L, pat in zip('ABCD', [r'-A\. ([A-Za-z ]+)\n', r'-B\. ([A-Za-z ]+)\n', r'-C\. ([A-Za-z ]+)\n', r'-D\. ([A-Za-z ]+)']):
            m = re.search(pat, ans)
            labs[L] = m.group(1) if m else None
        targ = parse_mult(r.Correct)[0]
        asc = {labs['A']: 1, labs['B']: 2, labs['C']: 3, labs['D']: 4}
        desc = {labs['A']: 4, labs['B']: 3, labs['C']: 2, labs['D']: 1}
        mp = asc if targ in ('C', 'D', 'E') else desc
        df[col] = df[col].map(mp)  # unmatched (free text) -> NaN, as dplyr::recode
    return df


def binarize(df):
    for _, r in bin_rows.iterrows():
        col = r.variable
        if col not in df: continue
        v = df[col]
        df[col] = np.where(v.isna(), np.nan, (v == r.Correct).astype(float))  # free text -> 0
    return df


def r_difftime(a, b):
    """R `a - b` on POSIXct: units chosen from the smallest |difference| in the whole vector."""
    d = (a - b).dt.total_seconds()
    zz = d.abs().min()
    if not np.isfinite(zz) or zz < 60: return d
    if zz < 3600: return d / 60
    if zz < 86400: return d / 3600
    return d / 86400


# app events -----------------------------------------------------------------
app = pd.read_csv(f'{PROJ}/data/raw/bq-results-20240312.csv', usecols=['event_timestamp', 'event_name', 'facebook_id'], dtype={'facebook_id': str})
app['userid'] = pd.to_numeric(app.facebook_id, errors='coerce')  # R: as.numeric -> double, NA if not numeric
app = app[app.userid.notna()].copy()
app['ts'] = pd.to_datetime(app.event_timestamp // 1000, unit='ms', utc=True)
app['event_day'] = app.ts.dt.tz_convert(os.environ.get('BEBBO_TZ', 'UTC')).dt.date


def add_app_usage(df):
    st = df.groupby('userid')[['baseline_start', 'endline_start', 'followup_start']].first().reset_index()
    f = app.merge(st, on='userid')
    w = np.where((f.ts >= f.baseline_start) & (f.ts <= f.endline_start), 1,
                 np.where((f.ts >= f.endline_start) & (f.ts <= f.followup_start), 2, np.nan))
    f = f.assign(wave=w)
    f = f[f.wave.notna() & f.event_name.isin(LEARNING)]
    g = f.groupby(['userid', 'wave']).agg(learning_events=('event_name', 'size'),
                                          days_learned=('event_day', 'nunique')).reset_index()
    w2 = g.groupby('userid')[['learning_events', 'days_learned']].sum().reset_index().assign(wave=2.0)
    g = pd.concat([g[g.wave == 1], w2])
    return df.merge(g, on=['userid', 'wave'], how='left')


def build(country):
    df = pd.read_csv(f'{PROJ}/data/processed/{country}/responses.csv', low_memory=False)
    if country == 'serbia':
        df = df[df.shortcode != 'bebborsintermediatebail'].copy()
        treated, waves = 1, {'bebborsendeng': 1, 'bebborsbaseserb': 0, 'bebborsfueng': 2}
    else:
        treated, waves = 2, {'bebbobgendeng': 1, 'bebbobg2basebul': 0, 'bebbobgfueng': 2}
    df['userid'] = df.userid.astype('float64')
    df['treatment'] = np.where(df.seed % 2 + 1 == treated, 'treated', 'control')
    df['wave'] = df.shortcode.map(waves)
    df['survey_start_time'] = pd.to_datetime(df.survey_start_time, utc=True, format='mixed')
    # add_controls (inner join on baseline rows)
    ctr = df.loc[df.wave == 0, ['userid'] + BASELINE_CONTROLS]
    df = df.drop(columns=BASELINE_CONTROLS).merge(ctr, on='userid')
    # add_start_times
    s = lambda w, n: df.loc[df.wave == w, ['userid', 'survey_start_time']].rename(columns={'survey_start_time': n})
    starts = s(0, 'baseline_start').merge(s(1, 'endline_start'), on='userid', how='left').merge(s(2, 'followup_start'), on='userid', how='left')
    df = df.merge(starts, on='userid', how='left')
    df['delta_be'] = r_difftime(df.endline_start, df.baseline_start)
    df['delta_ef'] = r_difftime(df.followup_start, df.endline_start)
    fin = set(df.loc[df.thankyou_you_qualify == 'OK', 'userid'])
    df['finished_baseline'] = df.userid.isin(fin)

    # dplyr::filter(!(cond & wave == k)): rows where the condition is NA (and not FALSE) are dropped
    w = df.wave.astype('float')
    def cond(x, op, v):
        r = pd.Series(np.where(x.isna(), np.nan, op(x, v)), index=x.index, dtype='object')
        return r.map(lambda z: None if pd.isna(z) else bool(z))
    def wav(k):
        return w.map(lambda z: None if pd.isna(z) else z == k)
    def keep(a, b):
        # R three-valued logic: NA & FALSE = FALSE (keep); NA & TRUE = NA (drop); TRUE & TRUE (drop)
        return np.array([x is False or y is False for x, y in zip(a, b)])
    df = df[keep(cond(df.delta_be, np.less, 26), wav(1))]; w = df.wave.astype('float')
    df = df[keep(cond(df.delta_ef, np.less, 26), wav(2))]; w = df.wave.astype('float')
    df = df[keep(cond(df.delta_be, np.greater, 63), wav(1))]; w = df.wave.astype('float')
    df = df[keep(cond(df.delta_ef, np.greater, 63), wav(2))].copy()
    df = likert(df)
    df = binarize(df)
    df['parent_age'] = pd.to_numeric(df.parent_age, errors='coerce')
    df.loc[df.parent_age > 100, 'parent_age'] = np.nan
    df['parent_age_flag'] = np.where(df.parent_age.isna(), None, np.where(df.parent_age <= 35, 'u35', 'o35'))
    df = add_app_usage(df)
    ratio = df.answer_time_90 / df.answer_time_min
    df = df[df.parent_age_flag.notna() & (ratio >= 1.5)].copy()
    if country == 'bulgaria':
        for c in FLIPPED_BG:
            df[c] = df[c].map({4: 1, 3: 2, 2: 3, 1: 4})
    for c in CONSTRUCTS:
        if c == 'practices_24':
            df[c] = df[MAPPING[c]].sum(axis=1, min_count=len(MAPPING[c]))
            df.loc[df[MAPPING[c]].isna().any(axis=1), c] = np.nan
        else:
            df[c] = df[MAPPING[c]].mean(axis=1)
    df['country'] = country
    return df


pooled = pd.concat([build('serbia'), build('bulgaria')])
pooled = pooled[pooled.finished_baseline]

# pre_post.R ------------------------------------------------------------------
end = pooled[pooled.wave == 1].copy()
end['takeup'] = np.where(end.treatment == 'control', 'control',
                         np.where(end.days_learned > 3, 'treated-high-takeup', 'treated-low-takeup'))
dat = pooled[pooled.userid.isin(set(end.userid))].merge(end[['userid', 'takeup']], on='userid')
dat = dat[dat.wave.isin([0, 1])]

rows = []
for o in CONSTRUCTS:
    base = dat[(dat.wave == 0) & (dat.treatment == 'control')][o]
    m0, sd0 = base.mean(), base.std()
    lo, hi = RANGE[o]
    for (tk, wv), g in dat[dat[o].notna()].groupby(['takeup', 'wave']):
        x = g[o]; n = len(x); m = x.mean(); se = x.std() / np.sqrt(n)
        z = (x - m0) / sd0
        rows.append(dict(outcome=o, outcome_label=PRETTY[o], group=tk, wave=int(wv), n=n,
                         mean_norm=z.mean(), lower_norm=z.mean() - 1.96 * z.std() / np.sqrt(n),
                         upper_norm=z.mean() + 1.96 * z.std() / np.sqrt(n),
                         mean_raw=m, lower_raw=m - 1.96 * se, upper_raw=m + 1.96 * se,
                         scale_min=lo, scale_max=hi,
                         share_at_max=(np.isclose(x, hi)).mean(),
                         share_at_min=(np.isclose(x, lo)).mean(),
                         norm_center=m0, norm_sd=sd0))
out = pd.DataFrame(rows)
# pooled (all groups) rows, for "everyone" summaries
for o in CONSTRUCTS:
    lo, hi = RANGE[o]
    for wv, g in dat[dat[o].notna()].groupby('wave'):
        x = g[o]; n = len(x); m = x.mean(); se = x.std() / np.sqrt(n)
        r0 = out[(out.outcome == o)].iloc[0]
        z = (x - r0.norm_center) / r0.norm_sd
        rows.append(dict(outcome=o, outcome_label=PRETTY[o], group='all', wave=int(wv), n=n,
                         mean_norm=z.mean(), lower_norm=z.mean() - 1.96 * z.std() / np.sqrt(n),
                         upper_norm=z.mean() + 1.96 * z.std() / np.sqrt(n),
                         mean_raw=m, lower_raw=m - 1.96 * se, upper_raw=m + 1.96 * se,
                         scale_min=lo, scale_max=hi, share_at_max=np.isclose(x, hi).mean(),
                         share_at_min=np.isclose(x, lo).mean(), norm_center=r0.norm_center, norm_sd=r0.norm_sd))
out = pd.DataFrame(rows)

# within-person change (endline - baseline), same people, per group
ch = []
for o in CONSTRUCTS:
    b = dat[dat.wave == 0][['userid', 'takeup', o]].dropna()
    e = dat[dat.wave == 1][['userid', o]].dropna()
    b = b.groupby(['userid', 'takeup'])[o].first().reset_index()
    e = e.groupby('userid')[o].first().reset_index()
    p = b.merge(e, on='userid', suffixes=('_b', '_e'))
    p['d'] = p[o + '_e'] - p[o + '_b']
    for tk, g in list(p.groupby('takeup')) + [('all', p)]:
        n = len(g); m = g.d.mean(); se = g.d.std() / np.sqrt(n)
        ch.append(dict(outcome=o, group=tk, n_pairs=n, change_raw=m, change_lower=m - 1.96 * se, change_upper=m + 1.96 * se))
pd.DataFrame(ch).to_csv(OUT.replace('.csv', '_change.csv'), index=False, float_format='%.4f')
out.to_csv(OUT, index=False, float_format='%.4f')
pd.set_option('display.width', 250)
print(out[['outcome', 'group', 'wave', 'n', 'mean_norm', 'lower_norm', 'upper_norm', 'mean_raw', 'share_at_max']].to_string())
print(pd.DataFrame(ch).to_string())
# diagnostics
print('users at endline by group:', end.drop_duplicates('userid').takeup.value_counts().to_dict(), file=sys.stderr)
print('dup (userid,wave) rows in dat:', dat.duplicated(['userid', 'wave']).sum(), file=sys.stderr)

# distribution of each outcome's values (for ceiling views) ------------------------
dist = []
for o in CONSTRUCTS:
    d = dat[dat[o].notna()]
    for tk, g0 in list(d.groupby('takeup')) + [('all', d)]:
        for wv, g in g0.groupby('wave'):
            vc = g[o].round(3).value_counts(normalize=True).sort_index()
            for v, sh in vc.items():
                dist.append(dict(outcome=o, group=tk, wave=int(wv), value=v, share=sh, n=len(g)))
pd.DataFrame(dist).to_csv(OUT.replace('.csv', '_dist.csv'), index=False, float_format='%.4f')

# sidecars: source + date (defense/derive/_common.py)
import sys  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from _common import meta  # noqa: E402
for _n in ('pre_post_means.csv', 'pre_post_means_change.csv', 'pre_post_means_dist.csv'):
    meta('../bebbo/' + _n, __file__, [PROJ], sum(1 for _ in open(OUT.replace('pre_post_means.csv', _n))) - 1,
         'group x wave aggregates; no user IDs')
