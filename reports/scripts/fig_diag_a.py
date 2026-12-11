import sys; sys.path.insert(0,'.')
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
P=__import__("os").path.expandvars('${gia_root}/pm/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
e5=pd.read_csv(P+'e5/e5_oos_summary.csv'); e5=e5[e5.part=='val']
NAMES={'DD':('Degree-day','#0072B2'),'PDD':('PDD','#882255'),'Oerlemans annual (main)':('Simplified energy balance','#D55E00'),
 'annual_main_phaseT':('+ teacher rain–snow parameters','#D55E00'),'annual_main_phaseT_c1phys':('+ physical temperature term','#D55E00'),
 'LUPI L1':('+ daily teacher signals','#E69F00'),'LUPI L2':('+ daily signals, free albedo','#E69F00'),
 'LUPI L2_annual':('Nine parameters, annual only','#D55E00'),'L2_phaseT':('Daily, free albedo, teacher split','#E69F00'),'L2_phaseT_c1phys':('  + physical temperature term','#E69F00')}
order=['Oerlemans annual (main)','annual_main_phaseT','annual_main_phaseT_c1phys','LUPI L2_annual','LUPI L1','LUPI L2','L2_phaseT','L2_phaseT_c1phys']
fig,ax=plt.subplots(figsize=(W1*1.3,72*MM))
for i,k in enumerate(order):
    r=e5[e5.student==k].iloc[0]; lab,c=NAMES[k]
    ax.plot([r.err_warm_oos_median,r.err_dSMB2_median],[i,i],color='0.7',lw=1.2,zorder=1)
    ax.plot(r.err_warm_oos_median,i,'o',ms=5,mfc='w',mec=c,mew=1.1,zorder=3); ax.plot(r.err_dSMB2_median,i,'o',ms=5,color=c,mec='k',mew=0.4,zorder=3)
ax.set_yticks(range(len(order))); ax.set_yticklabels([NAMES[k][0] for k in order]); ax.set_ylim(len(order)-0.5,-0.5)
for t,k in zip(ax.get_yticklabels(),order): t.set_color(NAMES[k][1])
ax.tick_params(axis='y',length=0); ax.set_xlim(0,2.4); ax.set_xlabel('Error (m w.e. a$^{-1}$)'); ax.set_title('')
h=[Line2D([],[],marker='o',ls='none',ms=5,mfc='w',mec='0.3',label='Warm validation years'),Line2D([],[],marker='o',ls='none',ms=5,color='0.3',label='+2 °C')]
ax.legend(handles=h,loc='lower right',ncol=1,fontsize=7,handletextpad=0.2)

fig.tight_layout(); fig.savefig(O+'fig_diag_a.png',dpi=600); print('ok')
