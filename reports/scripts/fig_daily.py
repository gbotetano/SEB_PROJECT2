import sys; sys.path.insert(0,'.')
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
P=__import__("os").path.expandvars('${gia_root}/pm/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
l=pd.read_csv(P+'lupi/lupi_members.csv'); l=l[l.teacher=='COSIPY']
alb=l.groupby(['code','fit']).RMSE_albedo_daily_val.median().unstack()
s=pd.read_csv(P+'scorecard/students_scorecard.csv'); s=s[(s.teacher=='COSIPY')&(s.code!='ALL')]
rel=s[s.student.isin(['LUPI L2','LUPI L2_annual'])].pivot(index='code',columns='student',values='relerr_dSMB2_median')
sp=s[s.student.isin(['LUPI L2','LUPI L2_annual'])].pivot(index='code',columns='student',values='spearman')
A,D='#999999','#E69F00'
fig,axs=plt.subplots(1,3,figsize=(W2,72*MM),sharey=True); fig.subplots_adjust(left=0.12,right=0.985,top=0.88,bottom=0.27,wspace=0.12)
codes=GORDER; y=np.arange(len(codes))
def dumb(ax,a,d,cs):
    for i,c in enumerate(codes):
        if c not in cs: continue
        va,vd=a.get(c,np.nan),d.get(c,np.nan)
        if not (np.isfinite(va) and np.isfinite(vd)): continue
        ax.annotate('',xy=(vd,i),xytext=(va,i),arrowprops=dict(arrowstyle='-|>',color='0.55',lw=0.8,shrinkA=3,shrinkB=3,mutation_scale=7))
        ax.plot(va,i,'o',ms=5,mfc='w',mec='0.35',mew=0.9,zorder=3); ax.plot(vd,i,'o',ms=5,color=D,mec='k',mew=0.4,zorder=3)
    va=np.nanmedian([a.get(c,np.nan) for c in cs]); vd=np.nanmedian([d.get(c,np.nan) for c in cs])
    ax.plot(va,len(codes)+0.6,'D',ms=5.5,mfc='w',mec='k',mew=0.9); ax.plot(vd,len(codes)+0.6,'D',ms=5.5,color=D,mec='k',mew=0.6)
    ax.annotate('',xy=(vd,len(codes)+0.6),xytext=(va,len(codes)+0.6),arrowprops=dict(arrowstyle='-|>',color='0.3',lw=0.9,shrinkA=4,shrinkB=4,mutation_scale=7))
    ax.axhline(len(codes)-0.1,color='0.85',lw=0.5)
dumb(axs[0],alb['L2_annual'],alb['L2'],codes)
dumb(axs[1],rel['LUPI L2_annual'],rel['LUPI L2'],codes)
dumb(axs[2],sp['LUPI L2_annual'],sp['LUPI L2'],['ANT','AG','SG','QIC'])
axs[0].set_yticks(list(y)+[len(codes)+0.6]); axs[0].set_yticklabels([GLACIER[c] for c in codes]+['Median']); axs[0].set_ylim(len(codes)+1.2,-0.6)
for t,c in zip(axs[0].get_yticklabels(),codes): t.set_color(GCOL[c])
for ax in axs: ax.tick_params(axis='y',length=0)
axs[1].set_xscale('log'); axs[1].set_xticks([0.1,0.2,0.5,1,2]); axs[1].set_xticklabels(['0.1','0.2','0.5','1','2'])
axs[2].axvline(0,color='0.7',lw=0.5); axs[2].axvline(0.6,color='0.4',lw=0.6,ls='--'); axs[2].set_xlim(-1,1)
for ax,L,t,xl in [(axs[0],'a','Albedo in validation','RMSE of daily albedo'),(axs[1],'b','Response to +2 °C','Relative error'),(axs[2],'c','Ranking of members','Spearman correlation')]:
    ax.set_title(t); ax.set_xlabel(xl); panel(ax,L,x=-0.02)
h=[Line2D([],[],marker='o',ls='none',ms=5,mfc='w',mec='0.35',label='Annual mass balance only'),Line2D([],[],marker='o',ls='none',ms=5,color=D,mec='k',mew=0.4,label='Annual + daily mass balance, albedo and snow cover')]
fig.legend(handles=h,loc='lower center',ncol=2,bbox_to_anchor=(0.55,0.0))
fig.savefig(O+'fig4_daily.png',dpi=600); print('ok')
