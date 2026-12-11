import sys; sys.path.insert(0,'.')
from _fig_style import *
import pandas as pd, numpy as np, matplotlib.pyplot as plt, matplotlib.dates as mdates
from matplotlib.patches import Patch
S=pd.read_csv(__import__("os").path.expandvars('${gia_root}/ctxz/cosipy_hpc_v8/data/forzante_v8/splits_v8.csv'),parse_dates=['start','end'])
A=pd.read_csv(__import__("os").path.expandvars('${gia_root}/pm/albedo_phase/albedo_phase_days.csv'),parse_dates=['day'])
COL={'train':'#CFE3F1','val':'#FCE3C7','test':'#D9D9D9','gap':'#FFFFFF'}
fig,ax=plt.subplots(figsize=(W2,80*MM)); fig.subplots_adjust(left=0.13,right=0.72,top=0.97,bottom=0.17)
for i,c in enumerate(GORDER):
    d=S[S.code==c]
    for _,r in d[d.split!='gap'].iterrows():
        ax.barh(i,(r.end-r.start).days,left=r.start,height=0.55,color=COL[r.split],edgecolor='0.5',lw=0.4)
        if r.split in ('val','test'):
            ax.barh(i,14,left=r.start-pd.Timedelta(days=14),height=0.55,color='w',edgecolor='0.6',lw=0.3,hatch='////')
    a=A[(A.code==c)&A.obs.notna()]
    if len(a): ax.scatter(a.day,np.full(len(a),i-0.38),s=0.6,color='k',marker='|',linewidths=0.4)
    tr=d[d.split=='train'].iloc[0]; va=d[d.split=='val'].iloc[0]; te=d[d.split=='test'].iloc[0]
    txt=f"{int(tr.n_days)} / {int(va.n_days)} / {int(te.n_days)} d   albedo {int(d[d.split!='gap'].n_albedo.sum())} d   forcing measured {tr.pct_forcing_measured:.0f} %"
    ax.text(1.01,i,txt,transform=ax.get_yaxis_transform(),va='center',fontsize=6.4)
ax.set_yticks(range(7)); ax.set_yticklabels([GLACIER[c] for c in GORDER]); ax.set_ylim(6.6,-0.7)
for t,c in zip(ax.get_yticklabels(),GORDER): t.set_color(GCOL[c])
ax.tick_params(axis='y',length=0); ax.xaxis.set_major_locator(mdates.YearLocator(4)); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax.text(1.01,-0.75,'train / val / test days, observed albedo, measured forcing in training',transform=ax.get_yaxis_transform(),fontsize=6.4,color='0.3',va='bottom')
h=[Patch(fc=COL['train'],ec='0.5',label='Training'),Patch(fc=COL['val'],ec='0.5',label='Validation'),Patch(fc=COL['test'],ec='0.5',label='Test'),Patch(fc='w',ec='0.75',hatch='////',label='14-day gap'),
   plt.Line2D([],[],color='k',marker='|',ls='none',ms=5,label='Day with observed noon albedo')]
fig.legend(handles=h,loc='lower center',ncol=5,fontsize=6.8,bbox_to_anchor=(0.43,0.0))
fig.savefig('out/fig_coverage.png',dpi=600); print('ok')
