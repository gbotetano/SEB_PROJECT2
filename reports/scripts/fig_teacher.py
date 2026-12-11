import sys; sys.path.insert(0,'.')
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
P=__import__("os").path.expandvars('${gia_root}/pm/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
g=pd.read_csv(P+'eval/eval_gate_ii_rules.csv'); p=pd.read_csv(P+'eval/eval_pfisica_rules.csv')
e=pd.concat([g,p[p.model=='pfisica']]); e=e[e.rule=='MB'].set_index(['code','model'])
CB,CG,CP='0.35','#0072B2','#009E73'
fig=plt.figure(figsize=(W2,128*MM)); gs=fig.add_gridspec(2,2,hspace=0.6,wspace=0.42,left=0.12,right=0.985,top=0.94,bottom=0.17)
def rows(ax,var,codes,title,xl,L):
    for i,c in enumerate(codes):
        b=e.loc[(c,'base'),var]
        for m,col,off in [('gate_ii',CG,-0.13),('pfisica',CP,0.13)]:
            v=e.loc[(c,m),var]
            ax.annotate('',xy=(v,i+off),xytext=(b,i+off),arrowprops=dict(arrowstyle='-|>',color=col,lw=1.0,shrinkA=3,shrinkB=2,mutation_scale=7))
            ax.plot(v,i+off,'o',ms=5,color=col,mec='k',mew=0.3,zorder=3)
        ax.plot(b,i,'o',ms=5.5,mfc='w',mec=CB,mew=1,zorder=4)
    ax.set_yticks(range(len(codes))); ax.set_yticklabels([GLACIER[c] for c in codes]); ax.set_ylim(len(codes)-0.5,-0.6)
    ax.tick_params(axis='y',length=0); ax.set_title(title); ax.set_xlabel(xl); panel(ax,L,x=-0.02)
rows(fig.add_subplot(gs[0,0]),'MB_RMSE_val',['ANT','AG','YAN','ZON'],'Mass balance in validation','RMSE (m w.e. a$^{-1}$)','a')
ax=fig.add_subplot(gs[0,1]); rows(ax,'alb_W1_val',['ANT','AG','SG','QQG','ZON'],'Albedo in validation','Wasserstein distance','b')
# c warming response
t=pd.read_csv(P+'pfisica_T2/pfisica_T2_dSMB.csv'); ax=fig.add_subplot(gs[1,0])
for i,c in enumerate(['ANT','AG']):
    d=t[t.code==c]; r=d.iloc[0]
    ax.add_patch(plt.Rectangle((r.cosipy_dSMB_min,i-0.35),r.cosipy_dSMB_max-r.cosipy_dSMB_min,0.7,color='0.88',lw=0,zorder=0))
    ax.plot([r.cosipy_dSMB_median]*2,[i-0.35,i+0.35],color='k',lw=1.2,zorder=1)
    for v,col,off in [('base',CB,-0.13),('pfisica',CP,0.13)]:
        dv=d[d.variant==v]
        own=dv[dv.in_sets.str.startswith(v+' MB')]
        ax.plot(own.dSMB_T2,np.full(len(own),i+off),'o',ms=3.2,color=col,alpha=0.6,mec='none',zorder=2)
        mm=own[own.in_sets.str.contains('MB main')]
        ax.plot(mm.dSMB_T2,np.full(len(mm),i+off),'o',ms=6,mfc='w' if v=='base' else col,mec=col if v=='base' else 'k',mew=1 if v=='base' else 0.3,zorder=3)
ax.set_yticks([0,1]); ax.set_yticklabels(['Antisana','Artesonraju']); ax.set_ylim(1.6,-0.6)
pass
ax.tick_params(axis='y',length=0); ax.set_xlim(-8.5,-3); ax.set_xlabel('ΔSMB at +2 °C (m w.e. a$^{-1}$)'); ax.set_title('Response to +2 °C'); panel(ax,'c',x=-0.02)
# d albedo bias by phase
a=pd.read_csv(P+'albedo_phase/albedo_by_phase.csv'); a=a[a.split=='train+val']; a['m']=a.model.str.split(' m').str[0]
ax=fig.add_subplot(gs[1,1]); PH=[('deposit','Fresh\nsnow'),('persistence','Snow\npersists'),('disappearance','Snow\ndisappears'),('bare_ice','Bare\nice')]
for j,(ph,lab) in enumerate(PH):
    for m,col,off in [('COSIPY','k',-0.17),('TropSEB base','0.6',0.17)]:
        d=a[(a.phase==ph)&(a.m==m)].dropna(subset=['bias'])
        for _,r in d.iterrows(): ax.plot(j+off+(GNUM[r.code]-4)*0.025,r.bias,'o',ms=3.4,color=GCOL[r.code],mec='none',zorder=2)
        ax.plot([j+off-0.12,j+off+0.12],[d.bias.median()]*2,color=col,lw=2.2,zorder=3)
ax.axhline(0,color='0.5',lw=0.6); ax.set_xticks(range(4)); ax.set_xticklabels([l for _,l in PH]); ax.set_ylabel('Albedo bias (model − observed)')
ax.set_title('Albedo bias by observed surface phase'); panel(ax,'d',x=-0.02); ax.set_xlim(-0.5,3.5)
h=[Line2D([],[],marker='o',ls='none',ms=5.5,mfc='w',mec=CB,mew=1,label='TropSEB base'),Line2D([],[],marker='o',ls='none',ms=5,color=CG,mec='k',mew=0.3,label='Wet-bulb rain–snow threshold'),
   Line2D([],[],marker='o',ls='none',ms=5,color=CP,mec='k',mew=0.3,label='Physical-precipitation variant'),plt.Rectangle((0,0),1,1,color='0.88',label='COSIPY members'),
   Line2D([],[],color='k',lw=2.2,label='COSIPY median'),Line2D([],[],color='0.6',lw=2.2,label='TropSEB median')]
fig.legend(handles=h,loc='lower center',ncol=3,bbox_to_anchor=(0.5,-0.005),fontsize=7,columnspacing=1.0)
fig.savefig(O+'fig6_teacher.png',dpi=600); print('ok')
