# %%
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path.cwd()
R = ROOT / 'results'
OUT = ROOT / 'report_figures'
OUT.mkdir(exist_ok=True)
classes = ['Apple', 'Blackcurrant', 'Cranberry', 'Orange', 'Pineapple']
palette = dict(zip(classes, ['#9B722B', '#68428D', '#B34061', '#D56A20', '#25877B']))
levels = [2.5, 5, 7.5, 10]
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False,
                     'axes.spines.right': False, 'savefig.dpi': 300,
                     'figure.dpi': 120, 'svg.fonttype': 'none'})
def load(name):
    return pd.read_csv(R / (name + '.csv'))

def save(fig, name):
    fig.tight_layout()
    for ext in ('png', 'svg'):
        fig.savefig(OUT / f'{name}.{ext}', bbox_inches='tight')
    plt.show()
    plt.close(fig)


# %%
cal = load('calibration_A450')
fits = load('calibration_fit')
ref = load('reference_long')
ref = (ref.loc[(ref.wavelength == 450) & ref['sample'].isin(classes) &
               ref.concentration_label_pct.isin(levels)]
       .groupby(['sample', 'concentration_label_pct']).absorbance
       .agg(['mean','std','count']).reset_index())
fig, axes = plt.subplots(2, 3, figsize=(10.5, 6.3), sharex=True)
xx = np.linspace(2.5, 10, 100)
for ax, juice in zip(axes.flat, classes):
    for instrument, df, color, marker in [
        ('DIY', cal, '#176D8C', 'o'), ('Reference', ref, '#C16022', 's')]:
        g = df[df['sample'] == juice].sort_values('concentration_label_pct')
        f = fits[(fits.juice == juice) & (fits.instrument == instrument)].iloc[0]
        ax.errorbar(g.concentration_label_pct, g['mean'],
                    yerr=g['std'].fillna(0), fmt=marker, color=color,
                    capsize=3, markersize=4, label=instrument)
        ax.plot(xx, f.intercept_AU + f.slope_AU_per_pp * xx,
                color=color, lw=1.5, label='_nolegend_')
    ax.set(title=juice, xlabel='Nominal dilution label (%)', ylabel='Absorbance at 450 nm (AU)')
    ax.set_xticks(levels)
axes.flat[-1].axis('off')
handles, labels = axes.flat[0].get_legend_handles_labels()
axes.flat[-1].legend(handles, labels, loc='center', frameon=False)
save(fig, 'Figure_3_calibration')
print(fits.round(4).to_string(index=False))


# %%
dyes = load('dye_matched_channels')
reference = load('dye_reference_spectra')
summary = load('dye_comparison_summary')
fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.6), sharex=True)
for ax, dye in zip(axes, ['Red','Green','Blue']):
    ax.plot(reference.wavelength_nm, reference[dye], color='#B65B25',
            lw=1.5, label='Reference')
    g = dyes.query('sample == @dye').dropna(subset=['DIY_mean_AU'])
    for screened, sub in g.groupby('screened'):
        ax.errorbar(sub.wavelength_nm, sub.DIY_mean_AU,
                    yerr=sub.DIY_SD_between_repeats_AU, fmt='o',
                    mfc='#176D8C' if screened else 'white', mec='#176D8C',
                    color='#176D8C', capsize=2,
                    label='DIY (screen passed)' if screened else 'DIY (flagged)')
    rmse = summary.loc[summary['sample'] == dye, 'RMSE_AU'].iloc[0]
    ax.set(title=f'{dye} | RMSE {rmse:.3f} AU', xlabel='Wavelength (nm)', ylabel='Absorbance (AU)', xlim=(400, 800))
handles, labels = axes[0].get_legend_handles_labels()
axes[0].legend(handles, labels, frameon=False, fontsize=8)
save(fig, 'Figure_4_dye_spectra')


# %%
test = load('independent_and_diagnostic_predictions')
test = test[test.model == 'Frozen v1'].copy()
test['group'] = np.where(test['sample'] <= 5, 'Higher', 'Lower')
labels = classes + ['Rejected']
interval = load('sample_level_intervals')
fig, axes = plt.subplots(1, 3, figsize=(13, 4.6),
                         gridspec_kw={'width_ratios': [1,1,.82]})
for ax, group in zip(axes[:2], ['Higher','Lower']):
    g = test[test.group == group]
    cm = pd.crosstab(g.actual, g.predicted).reindex(index=classes, columns=labels, fill_value=0)
    mat = np.ma.masked_array(cm.to_numpy(), mask=np.broadcast_to(
        (~np.isin(classes, g.actual))[:, None], cm.shape))
    ax.imshow(mat, cmap='Blues', vmin=0, vmax=6, aspect='auto')
    for i in range(len(classes)):
        for j in range(len(labels)):
            if not mat.mask[i,j]:
                ax.text(j, i, str(mat[i,j]), ha='center', va='center',
                        color='white' if mat[i,j] >= 4 else 'black')
    ax.set_xticks(range(len(labels)), labels, rotation=55, ha='right')
    ax.set_yticks(range(len(classes)), classes)
    ax.set(title=f'{group} labels (15 blocks)', xlabel='Predicted', ylabel='Actual')
ax = axes[2]
p = interval.success.to_numpy() * 100
err = 100 * np.array([interval.success - interval.wilson95_lower,
                       interval.wilson95_upper - interval.success])
ax.errorbar(p, [1,0], xerr=err, fmt='o', capsize=4, color='#176D8C')
ax.set(yticks=[1,0], yticklabels=['Higher (4/5)','Lower (2/5)'],
       xlim=(0,100), ylim=(-.6,1.6), xlabel='Correct preparations (%)',
       title='95% Wilson intervals')
save(fig, 'Figure_5_classification')


# %%
g = test.query("group == 'Lower'").dropna(subset=['estimate']).copy()
fig, ax = plt.subplots(figsize=(6.5, 4.7))
ax.axhspan(0, 2.5, color='#888888', alpha=.13)
ax.axhspan(10, 12, color='#888888', alpha=.13)
for juice, h in g.groupby('actual'):
    for correct, sub in h.groupby(h.actual == h.predicted):
        ax.scatter(sub.target, sub.estimate, color=palette[juice],
                   marker='o' if correct else 'x', s=47,
                   label=juice if correct else f'{juice} (wrong identity)')
ax.plot([0,12],[0,12], color='gray', linestyle='--', lw=1, label='Ideal')
ax.set(xlim=(0,12), ylim=(0,12), xlabel='Nominal dilution label (%)',
       ylabel='Estimated dilution label (%)')
ax.legend(frameon=False, fontsize=8, ncol=2)
save(fig, 'Figure_6_concentration_predictions')
e = g.estimate - g.target
print(f'Numeric accepted blocks: {len(g)}; MAE {e.abs().mean():.3f} pp; RMSE {np.sqrt((e**2).mean()):.3f} pp')


# %%
water = load('all_water_block_means')
sweep = load('guard_threshold_sweep')
fig, axes = plt.subplots(1, 2, figsize=(10, 4.1))
ax = axes[0]
for phase, sub in water.groupby('phase', sort=False):
    ax.plot(sub.repeat, sub.max_abs, 'o-', label=phase)
for t, style in [(0.02,'--'), (0.05,':')]:
    ax.axhline(t, linestyle=style, color='gray', label=f'{t:.2f} AU guard')
ax.set(xlabel='Technical block within phase', ylabel='Maximum absolute mean (AU)',
       xticks=[1,2,3], title='A. Water control')
ax.legend(frameon=False, fontsize=8)
ax = axes[1]
for col,n,label,mark in [
    ('water_rejected_of_9',9,'Water (9)','o'),
    ('training_juice_rejected_of_60',60,'Calibration juice (60)','s'),
    ('lower_juice_rejected_of_15',15,'Lower test juice (15)','^')]:
    ax.plot(sweep.threshold_AU, 100*sweep[col]/n, marker=mark, ms=3, label=label)
for t, style in [(0.02,'--'),(0.05,':')]:
    ax.axvline(t, linestyle=style, color='gray')
ax.set(xlabel='Guard threshold (AU)', ylabel='Guard rejections (%)',
       ylim=(-3,103), title='B. Retrospective threshold sweep')
ax.legend(frameon=False, fontsize=8)
save(fig, 'Figure_7_blank_guard')


# %%
age = load('ageing_sample_summary')
age['sort'] = age.juice.map({j:i for i,j in enumerate(classes)})
age = age.sort_values(['sort','nominal_pct']).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(10, 4.6))
x = np.arange(len(age))
ax.bar(x-.18, age.rms_shift_AU, .36, label='Original to stored RMS shift', color='#176D8C')
ax.bar(x+.18, age.fresh_between_block_rms_sd_AU, .36,
       label='Original between-block RMS SD', color='#A6A6A6')
ax.axhline(age.ending_blank_drift_scale_AU.max(), linestyle='--',
           color='#B65B25', label='Start to end water drift scale')
ax.set_xticks(x, [f'{j}\n{c:g}%' for j,c in zip(age.juice,age.nominal_pct)],
              rotation=45, ha='right')
ax.set(ylabel='RMS difference or SD (AU)')
ax.legend(frameon=False, fontsize=9)
save(fig, 'Figure_8_storage')
print('Unique complete stored vectors:', age.n_unique.sum())
print('Above both descriptive scales:', (age.shift_exceeds_blank_drift & age.shift_exceeds_fresh_repeat_sd).sum())


# %%
frozen = json.loads((ROOT/'data'/'frozen_model.json').read_text())
rows = []
for juice in classes:
    g = cal[cal['sample'].eq(juice)].sort_values('concentration_label_pct')
    if g.empty:
        continue
    a = g['mean'].to_numpy()
    c = g.concentration_label_pct.to_numpy()
    beta, alpha = np.polyfit(a, c, 1)
    fwd = fits.query("juice == @juice and instrument == 'DIY'").iloc[0].slope_AU_per_pp
    sd = g.loc[g.concentration_label_pct.eq(10), 'std'].iloc[0]
    b = frozen['regression'][juice]['slope']
    # unweighted direct calibration, fitted to four condition averages
    X = np.column_stack([np.ones(len(a)), a])
    coef = np.linalg.lstsq(X, c, rcond=None)[0]
    s2 = np.sum((c-X@coef)**2)/(len(a)-2)
    cov = s2 * np.linalg.inv(X.T@X)
    v = np.array([1,a[-1]])
    u_fit = np.sqrt(v@cov@v)
    rows.append([juice, sd, sd/abs(fwd), abs(b)*sd, .03/abs(fwd),
                 abs(b)*.03, u_fit, np.sqrt((b*sd)**2+u_fit**2)])
uncertainty = pd.DataFrame(rows, columns=['juice','SD_A450_AU','u_forward_pp',
    'u_direct_pp','forward_0.03_AU_shift_pp','direct_0.03_AU_shift_pp',
    'OLS_coefficient_u_pp','illustrative_combined_u_pp'])
print(uncertainty.round(3).to_string(index=False))
print('First-order one-count error at I=10, fixed I0:', 1/(10*np.log(10)), 'AU')
uncertainty.to_csv(OUT/'uncertainty_examples.csv', index=False)
