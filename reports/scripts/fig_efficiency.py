import sys; sys.path.insert(0, __import__("os").path.expandvars('${gia_root}/p2fig'))
from _fig_style import *
import matplotlib.pyplot as plt
O = __import__("os").path.expandvars('${gia_root}/p2fig/out/')
# values from Table 3 (relative error of the +2 °C response, %) and Table 4 (inference per glacier-year, s; trainable values)
P = [  # name, inference s, rel err %, trainable values, colour, label offset
 ('COSIPY (teacher)', 116.0, 0, '9 calibrated', '0.15', (-6, 10), 'right'),
 ('Simplified EB', 0.008, 19, '4–5', '#1f5fa8', (-8, -4), 'right'),
 ('Nine parameters, no KD', 0.008, 25, '9', '#1f5fa8', (9, -6), 'left'),
 ('Nine parameters, KD', 0.008, 28, '9', '#d17a00', (9, 13), 'left'),
 ('LSTM', 0.024, 70, '4641', '#7a3f9d', (8, 0), 'left'),
 ('Dense network (< 0.001 s)', 0.001, 67, '1377', '#7a3f9d', (0, -17), 'left'),
 ('LSTM, six glaciers', 0.024, 87, '4641', '#7a3f9d', (8, 0), 'left'),
]
fig, ax = plt.subplots(figsize=(W1 * 1.25, 78 * MM))
for n, x, y, p, c, off, ha in P:
    ax.scatter(x, y, s=46, c=c, edgecolors='k', linewidths=0.5, zorder=3, marker='D' if 'COSIPY' in n else 'o')
    ax.annotate(f'{n}\n({p} values)', (x, y), xytext=off, textcoords='offset points', fontsize=6.4, ha=ha, va='center')
import pandas as pd
tv=pd.read_csv(__import__("os").path.expandvars('${gia_root}/fcsv/report2_final_csv_20261211_0438/supp_tropseb_vs_cosipy_by_glacier.csv'))
re_=100*(tv.ratio_TropSEB_over_COSIPY_median-1).abs()
ym,y0,y1=re_.median(),re_.min(),re_.max()
ax.errorbar(53,ym,xerr=[[53-30],[106-53]],yerr=[[ym-y0],[y1-ym]],fmt='s',ms=6,color='#B5651D',mec='k',mew=0.5,ecolor='#B5651D',elinewidth=0.8,capsize=2.5,zorder=3)
ax.annotate('TropSEB against COSIPY\n(calibrated on observations,\nnot on COSIPY)',(53,ym),xytext=(-14,26),textcoords='offset points',fontsize=6.4,ha='right',va='center',color='#B5651D')
print(round(ym,1),round(y0,1),round(y1,1))
ax.errorbar(116, 0, xerr=[[116 - 63], [189 - 116]], fmt='none', ecolor='0.15', elinewidth=0.8, capsize=2.5, zorder=2)
ax.annotate('', xy=(0.008, -6), xytext=(116, -6), arrowprops=dict(arrowstyle='<->', color='0.4', lw=0.7))
ax.text(0.98, -9.5, '≈ 15 000 times faster', fontsize=6.6, ha='center', va='top', color='0.3')
ax.set_xscale('log'); ax.set_xlim(4e-4, 700); ax.set_ylim(-14, 140)
ax.set_xlabel('Inference per glacier-year (s, one CPU core)')
ax.set_ylabel('Relative error of the +2 °C response (%)')
ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout(); fig.savefig(O + 'fig_efficiency.png', dpi=600); print('ok')
