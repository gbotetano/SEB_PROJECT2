import sys, glob, os; sys.path.insert(0, __import__("os").path.expandvars('${gia_root}/p2fig'))
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
O = __import__("os").path.expandvars('${gia_root}/p2fig/out/')
e = pd.read_csv(__import__("os").path.expandvars('${gia_root}/ctxz/model_v8_dev/m2/tropseb/out/benchmark500/equifinality_dSMB_members_main.csv'))
p = pd.read_csv(__import__("os").path.expandvars('${gia_root}/dz/dasc/P4_baseline_obs.csv'))
ML = sorted(glob.glob(__import__("os").path.expandvars('${gia_root}/dz/ml_tropseb_teacher/rows/*.csv')))
ml = pd.concat([pd.read_csv(f) for f in ML]) if ML else None
fig, ax = plt.subplots(figsize=(W1 * 1.25, 100 * MM)); fig.subplots_adjust(left=0.25, right=0.97, top=0.97, bottom=0.36)
for i, c in enumerate(GORDER):
    t = e[e.code == c]
    ax.plot([t.dSMB_T2_glacierwide.min(), t.dSMB_T2_glacierwide.max()], [i, i], color='0.75', lw=5, solid_capstyle='round', zorder=1)
    ax.plot(t.dSMB_T2_glacierwide, [i] * len(t), 'o', ms=3.2, color='k', zorder=3)
    for mdl, mk, col, off in [('DD (obs-calibrated)', 's', '#0072B2', -0.22), ('PDD (obs-calibrated)', 'D', '#CC79A7', -0.22)]:
        v = p[(p.code == c) & (p.model == mdl)].dSMB_T2
        if len(v): ax.plot(v.values[0], i + off, mk, ms=4.5, color=col, mec='k', mew=0.3, zorder=4)
    if ml is not None:
        g = ml[ml.code == c]
        if len(g):
            s = g.groupby('seed').dSMB_ml.median()
            ax.errorbar(s.mean(), i + 0.22, xerr=s.std(ddof=1), fmt='o', ms=4.5, color='#D55E00', mec='k', mew=0.3, ecolor='#D55E00', elinewidth=1, capsize=2, zorder=4)
ax.set_yticks(range(len(GORDER))); ax.set_yticklabels([GLACIER[c] for c in GORDER]); ax.set_ylim(len(GORDER) - 0.5, -0.5)
for tl, c in zip(ax.get_yticklabels(), GORDER): tl.set_color(GCOL[c])
ax.axvline(0, color='0.7', lw=0.5); ax.set_xlabel('ΔSMB at +2 °C (m w.e. a$^{-1}$)'); ax.tick_params(axis='y', length=0)
h = [Line2D([], [], marker='o', ls='none', ms=3.2, color='k', label='TropSEB members (teacher)'),
     Line2D([], [], marker='o', ls='-', ms=4.5, color='#D55E00', mec='k', mew=0.3, label='LSTM student, mean ± sd of 10 seeds'),
     Line2D([], [], marker='s', ls='none', ms=4.5, color='#0072B2', mec='k', mew=0.3, label='Degree-day, calibrated on observations'),
     Line2D([], [], marker='D', ls='none', ms=4.5, color='#CC79A7', mec='k', mew=0.3, label='PDD, calibrated on observations')]
fig.legend(handles=h, loc='lower center', bbox_to_anchor=(0.55, 0.0), ncol=1, fontsize=6.8, frameon=False)
fig.savefig(O + 'fig_transfer_tropseb.png', dpi=600); plt.close(fig); print('ok', 'LSTM' if ml is not None else 'no LSTM yet')
