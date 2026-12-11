import sys; sys.path.insert(0, __import__("os").path.expandvars('${gia_root}/p2fig'))
from _fig_style import *
import pandas as pd, matplotlib.pyplot as plt, numpy as np
O = __import__("os").path.expandvars('${gia_root}/p2fig/out/')
d = pd.read_csv(__import__("os").path.expandvars('${gia_root}/dz/corrected_csv/teacher_dSMB_harmonized.csv'))
order = ['ZON', 'AG', 'SG', 'YAN', 'QQG', 'QIC', 'ANT']
names = {'ZON': 'Zongo', 'AG': 'Artesonraju', 'SG': 'Shallap', 'YAN': 'Yanaucsha', 'QQG': 'Quisoquipina', 'QIC': 'Qori Kalis', 'ANT': 'Antisana'}
fig, axs = plt.subplots(1, 2, figsize=(W2, 72 * MM), sharey=True)
rng = np.random.default_rng(0)
for k, c in enumerate(order):
    g = d[d.code == c]; y = len(order) - 1 - k
    for ax, col in zip(axs, ['SMB_control', 'dSMB_teacher_harmonized']):
        jit = rng.uniform(-0.18, 0.18, len(g))
        ax.scatter(g[col], y + jit, s=16, c=GCOL[c], edgecolors='w', linewidths=0.35, zorder=3)
        ax.plot([g[col].min(), g[col].max()], [y, y], color='0.75', lw=3, zorder=1, solid_capstyle='round')
        ax.text(g[col].max() + 0.12, y, f'n = {len(g)}' if col == 'SMB_control' else f'{g[col].max() - g[col].min():.1f}', va='center', fontsize=6.3, color='0.35')
axs[0].set_yticks(range(len(order))); axs[0].set_yticklabels([names[c] for c in order[::-1]])
axs[0].set_xlabel('Control mass balance (m w.e. a$^{-1}$)'); axs[1].set_xlabel('Response to +2 °C, ΔSMB (m w.e. a$^{-1}$)')
axs[0].set_title('a  Accepted members, control climate', loc='left', fontsize=8.5, fontweight='bold')
axs[1].set_title('b  Same members, response to +2 °C (range)', loc='left', fontsize=8.5, fontweight='bold')
axs[0].set_xlim(-1.4, 1.6); axs[1].set_xlim(-8.6, -1.4)
for ax in axs: ax.spines[['top', 'right']].set_visible(False); ax.grid(axis='x', color='0.92', lw=0.5)
fig.tight_layout(); fig.savefig(O + 'fig_glue_members.png', dpi=600); print('ok')
