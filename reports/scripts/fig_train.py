import sys; sys.path.insert(0,'.')
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt
P=__import__("os").path.expandvars('${gia_root}/pm/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
s=pd.read_csv(P+'ml_student_stop15/ml_student_seeds.csv')
fig,axs=plt.subplots(1,3,figsize=(W2,70*MM)); fig.subplots_adjust(left=0.08,right=0.99,top=0.86,bottom=0.33,wspace=0.38)
# a best epoch per glacier, ML1
ax=axs[0]; x=s[s.model=='ML1']
for i,c in enumerate(GORDER):
    v=x[x.code==c].best_epoch.values; rng=np.random.default_rng(i)
    ax.scatter(i+rng.uniform(-0.28,0.28,len(v)),v,s=3,color=GCOL[c],alpha=0.5,edgecolors='none')
    ax.plot([i-0.3,i+0.3],[np.median(v)]*2,color='k',lw=1.2)
ax.axhline(60,color='#CC3311',lw=0.8,ls='--'); ax.text(6.4,61,'epoch cap',color='#CC3311',fontsize=6.8,ha='right',va='bottom')
ax.set_xticks(range(7)); ax.set_xticklabels([GLACIER[c] for c in GORDER],rotation=40,ha='right',fontsize=6.8); ax.set_ylabel('Best epoch'); ax.set_ylim(0,68)
ax.set_title('LSTM, early stopping'); panel(ax,'a',x=-0.02)
# b ratio vs best epoch
ax=axs[1]
for c in GORDER:
    d=x[x.code==c]; ax.scatter(d.best_epoch,d.ratio,s=3,color=GCOL[c],alpha=0.5,edgecolors='none')
ax.axvline(58,color='#CC3311',lw=0.8,ls='--'); ax.axhline(1,color='0.5',lw=0.6)
ax.set_xlabel('Best epoch'); ax.set_ylabel('Student / teacher response'); ax.set_ylim(-0.3,1.3); ax.set_title('Response and training length'); panel(ax,'b',x=-0.02)
# c seed spread
ax=axs[2]
for m,col,mk in [('ML1','#4B0082','o'),('ML2','#B07AA1','s')]:
    g=s[s.model==m].groupby(['code','member']).ratio.agg(['median','min','max']).reset_index().sort_values('median')
    ax.vlines(np.arange(len(g)),g['min'],g['max'],color=col,lw=0.5,alpha=0.5)
    ax.plot(np.arange(len(g)),g['median'],mk,ms=1.8,color=col,label='LSTM' if m=='ML1' else 'Dense network')
ax.axhline(1,color='0.5',lw=0.6); ax.set_xlabel('Members, sorted'); ax.set_ylabel('Student / teacher response'); ax.set_ylim(-0.3,1.3)
ax.set_title('Spread across ten seeds'); panel(ax,'c',x=-0.02); ax.legend(loc='upper left',fontsize=7,markerscale=2.5)
ckey(fig,y=0.0)
fig.savefig(O+'fig_train.png',dpi=600); print('ok')
