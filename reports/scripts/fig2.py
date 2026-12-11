import sys; sys.path.insert(0,'.')
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt
P=__import__("os").path.expandvars('${gia_root}/pm/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
s=pd.read_csv(P+'scorecard/students_scorecard.csv'); s=s[s.teacher=='COSIPY']
ROWS=[('DD','Degree-day','#0072B2'),('PDD','PDD','#882255'),
 ('Oerlemans annual (main)','Simplified energy balance','#D55E00'),
 ('annual_main_phaseT','  + teacher rain/snow split','#D55E00'),
 ('annual_main_phaseT_c1phys','  + physical temperature term','#D55E00'),
 ('LUPI L1','  + daily teacher signals','#E69F00'),
 ('LUPI L2','  + daily signals, free albedo','#E69F00'),
 ('ML1 (stop on last 15 % of train)','LSTM','#4B0082'),
 ('ML2 (stop on last 15 % of train)','Dense network','#4B0082'),
 ('ML1 multi-glacier (leave glacier out)','LSTM, six glaciers','#4B0082')]
DEC=['SG','AG','ANT','QIC']
fig,axs=plt.subplots(1,3,figsize=(W2,95*MM),sharey=True,gridspec_kw=dict(width_ratios=[1.3,1,1]))
fig.subplots_adjust(left=0.25,right=0.985,top=0.9,bottom=0.2,wspace=0.12)
for i,(k,lab,col) in enumerate(ROWS):
    d=s[s.student==k]
    for ax,var,codes in [(axs[0],'ratio_dSMB2_median',None),(axs[1],'spearman',DEC),(axs[2],'sd_ratio',None)]:
        dd=d if codes is None else d[d.code.isin(codes)]
        v=dd[var].values.astype(float); ok=np.isfinite(v)
        rng=np.random.default_rng(i)
        ax.scatter(v[ok], i+rng.uniform(-0.18,0.18,ok.sum()), s=9, color='0.65', edgecolors='none', zorder=2)
        if ok.any(): ax.plot(np.median(v[ok]), i, marker='D', ms=5, color=col, mec='k', mew=0.4, zorder=3)
axs[0].axvspan(0.8,1.25,color='0.92',zorder=0); axs[0].axvline(1,color='0.4',lw=0.6)
axs[1].axvline(0.6,color='0.4',lw=0.6,ls='--'); axs[1].axvline(0,color='0.7',lw=0.5)
axs[2].axvline(1,color='0.4',lw=0.6)
axs[0].set_yticks(range(len(ROWS))); axs[0].set_yticklabels([r[1] for r in ROWS]); axs[0].set_ylim(len(ROWS)-0.5,-0.5)
for t,r in zip(axs[0].get_yticklabels(),ROWS): t.set_color(r[2])
for ax in axs: ax.tick_params(axis='y',length=0)
axs[0].set_xlabel('Student / teacher response at +2 °C'); axs[0].set_title('Level of the response'); panel(axs[0],'a',x=-0.02)
axs[1].set_xlabel('Spearman correlation among members'); axs[1].set_title('Ranking of members'); panel(axs[1],'b',x=-0.02); axs[1].set_xlim(-0.8,1)
axs[2].set_xlabel('Student / teacher spread among members'); axs[2].set_title('Spread of members'); panel(axs[2],'c',x=-0.02); axs[2].set_xscale('log'); axs[2].set_xticks([0.1,0.3,1,3]); axs[2].set_xticklabels(['0.1','0.3','1','3'])
fig.savefig(O+'fig2_scorecard.png',dpi=600); print('ok')
