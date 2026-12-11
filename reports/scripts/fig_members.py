import sys; sys.path.insert(0,'.')
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import spearmanr
P=__import__("os").path.expandvars('${gia_root}/pm/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/'); import os; os.makedirs(O,exist_ok=True)
t0=pd.read_csv(P+'p0/ti_teacher_dSMB.csv'); t0=t0[t0.teacher=='COSIPY']
ms=pd.read_csv(P+'multistart/multistart_members_best.csv'); ms=ms[(ms.teacher=='COSIPY')&(ms.best=='of 10')]
ml=pd.read_csv(P+'ml_student_stop15/ml_members_seeds.csv')
panels=[('a','Degree-day',t0.code,t0.dSMB_teacher,t0.dSMB_DD,None),
 ('b','Simplified energy balance',*(lambda d:(d.code,d.dT,d.dS,None))(ms[ms.family=='Oerlemans annual (main)'])),
 ('c','Simplified energy balance, daily signals',*(lambda d:(d.code,d.dT,d.dS,None))(ms[ms.family=='LUPI L2'])),
 ('d','LSTM',*(lambda d:(d.code,d.dSMB_teacher,d.dSMB_ml_median,d.dSMB_ml_sd))(ml[ml.model=='ML1']))]
import itertools
LO=np.floor(min(np.nanmin(np.r_[np.asarray(p[3],float),np.asarray(p[4],float)]) for p in panels))-0.5
fig,axs=plt.subplots(2,2,figsize=(W2,140*MM)); fig.subplots_adjust(hspace=0.42,wspace=0.3,left=0.09,right=0.98,top=0.94,bottom=0.12)
for ax,(L,title,code,x,y,e) in zip(axs.flat,panels):
    lo,hi=LO,0.5
    xx=np.array([lo,hi]); ax.fill_between(xx,0.7*xx,1.3*xx,color='0.9',lw=0,zorder=0)
    ax.plot([lo,hi],[lo,hi],color='0.5',lw=0.7,ls='--',zorder=1)
    ax.text(-0.3,-0.9,'1:1',color='0.45',fontsize=7,ha='right',va='top')
    x=np.asarray(x,float); y=np.asarray(y,float); code=np.asarray(code)
    if e is not None: ax.errorbar(x,y,yerr=np.asarray(e,float),fmt='none',ecolor='0.6',elinewidth=0.5,zorder=2)
    for xi,yi,c in zip(x,y,code): gmark(ax,xi,yi,c,size=6.5,fc=GCOL[c],ec='0.2',fs=4.8,clip_on=True)
    r=np.nanmedian(y/x)
    ax.set_xlim(-9,0.3); ax.set_ylim(lo,0.5)
    ax.set_title(title,fontsize=8.5); ax.text(0.97,0.04,f'median ratio {r:.2f}',transform=ax.transAxes,ha='right',va='bottom',fontsize=7.5,color='0.2'); panel(ax,L,x=-0.16)
    ax.set_xlabel('Teacher ΔSMB at +2 °C (m w.e. a$^{-1}$)'); ax.set_ylabel('Student ΔSMB at +2 °C (m w.e. a$^{-1}$)')
gkey(axs[1,0],x=0.0,y=-0.25,fs=7)
fig.savefig(O+'fig2_members.png',dpi=600); print('ok')
