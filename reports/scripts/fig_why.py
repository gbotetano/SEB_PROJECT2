import sys; sys.path.insert(0,'.')
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
P=__import__("os").path.expandvars('${gia_root}/pm/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
e5=pd.read_csv(P+'e5/e5_oos_summary.csv'); e5=e5[e5.part=='val']
NAMES={'DD':('Degree-day','#0072B2'),'PDD':('PDD','#882255'),'Oerlemans annual (main)':('Simplified energy balance','#D55E00'),
 'annual_main_phaseT':('+ teacher rain/snow split','#D55E00'),'annual_main_phaseT_c1phys':('+ physical temperature term','#D55E00'),
 'LUPI L1':('+ daily teacher signals','#E69F00'),'LUPI L2':('+ daily signals, free albedo','#E69F00'),
 'LUPI L2_annual':('Nine parameters, annual only','#D55E00'),'L2_phaseT':('Daily, free albedo, teacher split','#E69F00'),'L2_phaseT_c1phys':('  + physical temperature term','#E69F00')}
order=['DD','PDD','Oerlemans annual (main)','annual_main_phaseT','annual_main_phaseT_c1phys','LUPI L2_annual','LUPI L1','LUPI L2','L2_phaseT','L2_phaseT_c1phys']
fig=plt.figure(figsize=(W2,78*MM)); gs=fig.add_gridspec(1,3,width_ratios=[1.25,1,1],wspace=0.42,left=0.2,right=0.99,top=0.88,bottom=0.3)
ax=fig.add_subplot(gs[0])
for i,k in enumerate(order):
    r=e5[e5.student==k].iloc[0]; lab,c=NAMES[k]
    ax.plot([r.err_warm_oos_median,r.err_dSMB2_median],[i,i],color='0.7',lw=1.2,zorder=1)
    ax.plot(r.err_warm_oos_median,i,'o',ms=5,mfc='w',mec=c,mew=1.1,zorder=3); ax.plot(r.err_dSMB2_median,i,'o',ms=5,color=c,mec='k',mew=0.4,zorder=3)
ax.set_yticks(range(len(order))); ax.set_yticklabels([NAMES[k][0] for k in order]); ax.set_ylim(len(order)-0.5,-0.5)
for t,k in zip(ax.get_yticklabels(),order): t.set_color(NAMES[k][1])
ax.tick_params(axis='y',length=0); ax.set_xlim(0,2.4); ax.set_xlabel('Error (m w.e. a$^{-1}$)'); ax.set_title('Warm year versus +2 °C'); panel(ax,'a',x=-0.02)
h=[Line2D([],[],marker='o',ls='none',ms=5,mfc='w',mec='0.3',label='Warm validation years'),Line2D([],[],marker='o',ls='none',ms=5,color='0.3',label='+2 °C')]
fig.legend(handles=h,loc='lower left',bbox_to_anchor=(0.02,0.0),ncol=2,fontsize=7,handletextpad=0.2,columnspacing=0.8)
# b implied sensitivity
d=pd.read_csv(P+'diag_terms/diag_terms_by_glacier.csv'); c1=pd.read_csv(P+'c1_phys/c1_phys_with_LE.csv').set_index('code')
ax=fig.add_subplot(gs[1]); codes=[c for c in GORDER]
for i,c in enumerate(codes):
    if c in c1.index:
        ax.add_patch(plt.Rectangle((c1.loc[c,'c1_phys'],i-0.32),c1.loc[c,'c1_phys_with_LE']-c1.loc[c,'c1_phys'],0.64,color='0.88',lw=0,zorder=0))
        ax.plot([c1.loc[c,'c1_phys']]*2,[i-0.32,i+0.32],color='0.55',lw=0.8,zorder=1)
    dd=d[d.code==c].set_index('model')
    ax.plot(dd.loc['COSIPY teacher','melt_energy_per_K'],i,'s',ms=5,color='k',zorder=4)
    for m,col,off in [('student annual principal','#D55E00',-0.18),('student L1','#E69F00',0),('student L2','#A0522D',0.18)]:
        ax.plot(dd.loc[m,'dQdT_implicit'],i+off,'o',ms=4,color=col,mec='k',mew=0.3,zorder=3)
ax.set_yticks(range(len(codes))); ax.set_yticklabels([GLACIER[c] for c in codes]); ax.set_ylim(len(codes)-0.5,-0.5)
for t,c in zip(ax.get_yticklabels(),codes): t.set_color(GCOL[c])
ax.tick_params(axis='y',length=0); ax.set_xscale('log'); ax.set_xticks([10,20,50,100]); ax.set_xticklabels(['10','20','50','100']); ax.set_xlim(8,110)
ax.set_xlabel('Sensitivity (W m$^{-2}$ K$^{-1}$)'); ax.set_title('Implied temperature sensitivity'); panel(ax,'b',x=-0.02)
h=[Line2D([],[],marker='s',ls='none',ms=5,color='k',label='Teacher'),Line2D([],[],marker='o',ls='none',ms=4,color='#D55E00',mec='k',mew=0.3,label='Annual student'),
   Line2D([],[],marker='o',ls='none',ms=4,color='#E69F00',mec='k',mew=0.3,label='Daily signals'),Line2D([],[],marker='o',ls='none',ms=4,color='#A0522D',mec='k',mew=0.3,label='Daily, free albedo'),
   plt.Rectangle((0,0),1,1,color='0.88',label='Physical range'),Line2D([],[],marker='o',ms=4,color='#4B0082',mec='k',mew=0.3,lw=1.4,label='Forcing network')]
fig.legend(handles=h,loc='lower right',ncol=3,bbox_to_anchor=(0.995,-0.02),fontsize=7,handletextpad=0.3,columnspacing=0.8)
# c forcing network LW
f=pd.read_csv(P+'forcingnet/forcingnet_rule.csv'); f=f[f.month==0].set_index('code')
ax=fig.add_subplot(gs[2])
for i,c in enumerate(codes):
    if c not in f.index: continue
    r=f.loc[c]
    ax.plot([r.dLW_p10,r.dLW_p90],[i,i],color='#4B0082',lw=1.4,solid_capstyle='round')
    ax.plot(r.dLW_median,i,'o',ms=5,color='#4B0082',mec='k',mew=0.3,zorder=3)
    ax.plot(r.dLW_D1_median,i,'s',ms=5,color='k',zorder=3)
    if c in ['ANT','QIC']: ax.plot(r.dLW_median,i,'o',ms=5,mfc='w',mec='#4B0082',mew=1,zorder=4)
ax.set_yticks(range(len(codes))); ax.set_yticklabels([GLACIER[c] for c in codes]); ax.set_ylim(len(codes)-0.5,-0.5)
for t,c in zip(ax.get_yticklabels(),codes): t.set_color(GCOL[c])
ax.tick_params(axis='y',length=0); ax.set_xlim(0,13); ax.set_xlabel('ΔLW$_\\downarrow$ at +2 °C (W m$^{-2}$)'); ax.set_title('Forcing network'); panel(ax,'c',x=-0.02)
ax.text(r.dLW_D1_median,len(codes)-0.3,'imposed',fontsize=6.5,ha='center',va='bottom',color='k') if False else None
fig.savefig(O+'fig5_why.png',dpi=600); print('ok')
