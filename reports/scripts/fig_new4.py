import sys; sys.path.insert(0,__import__("os").path.expandvars('${gia_root}/p2fig'))
from _fig_style import *
import matplotlib.pyplot as plt, pandas as pd, numpy as np
D=__import__("os").path.expandvars('${gia_root}/fcsv/report2_final_csv_20261211_0317/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
GN={'ZON':'Zongo','AG':'Artesonraju','SG':'Shallap','YAN':'Yanaucsha','QQG':'Quisoquipina','QIC':'Qori Kalis','ANT':'Antisana'}
ORD=['ANT','AG','SG','YAN','QQG','QIC','ZON']
CS,CT='#D55E00','#B5651D'; CC='0.25'

# ---------- A: robustness ----------
r=pd.read_csv(D+'rob_robustness_summary_complete2.csv')
cases=['T+2','T+3','T+4','T+2_P-20','T+2_P+20']; lab=['+2 °C','+3 °C','+4 °C','+2 °C\nP −20 %','+2 °C\nP +20 %']
M=[('Oerlemans annual (main)','Simplified EB','#1f5fa8','o','-'),('LUPI L1','Simplified EB + KD','#56B4E9','s','-'),
   ('LUPI L2_annual','Nine parameters, no KD','#0b3c6e','D','-'),('LUPI L2','Nine parameters, KD','#E69F00','^','-'),('ML1','LSTM','#7a3f9d','p','--'),('ML2','Dense network','#CC79A7','v','--'),
   ('ML1 six-glacier','LSTM, six glaciers','#4B0082','P','--'),('DD (obs-calibrated)','Degree-day (obs.)','#009E73','<',':'),('PDD (obs-calibrated)','PDD (obs.)','#117733','>',':')]
fig,ax=plt.subplots(figsize=(W1*1.35,70*MM)); x=np.arange(len(cases))
ax.axhline(1,color='0.3',lw=0.8); ax.text(2.45,1.02,'COSIPY',fontsize=6.5,color='0.3',va='bottom',ha='right')
for i,(m,l,c,mk,ls) in enumerate(M):
    s=r[r.model==m].set_index('case').reindex(cases); dx=(i-4)*0.032
    for sl in (slice(0,3),slice(3,5)):
        ax.errorbar((x+dx)[sl],s.ratio.values[sl],yerr=s.ratio_sd_seeds.fillna(0).values[sl],color=c,marker=mk,ls=ls,lw=0.9,ms=3.8,mec='k',mew=0.3,capsize=1.5,elinewidth=0.6,label=l if sl.start==0 else None)
ax.axvline(2.5,color='0.75',lw=0.6); ax.text(1,1.66,'Warming',ha='center',fontsize=7,color='0.35'); ax.text(3.5,1.66,'Warming and precipitation',ha='center',fontsize=7,color='0.35')
ax.set_xticks(x,lab); ax.set_ylabel('Response relative to COSIPY'); ax.set_ylim(0,1.75)
ax.legend(ncol=3,fontsize=6.3,loc='upper center',bbox_to_anchor=(0.5,-0.2))
fig.tight_layout(); fig.savefig(O+'fig_robustness.png'); plt.close()

# ---------- B: black box ----------
a=pd.read_csv(D+'bb_nb_summary_a_importance.csv'); a=a[a.season=='all']
b=pd.read_csv(D+'bb_benchmark_study1_ratio_windowA_summary.csv').set_index('model')
fig,(a1,a2)=plt.subplots(1,2,figsize=(W2,62*MM),gridspec_kw=dict(width_ratios=[1.15,1]))
mods=[('ML1','LSTM','#7a3f9d','D'),('ML2','Dense network','#CC79A7','v'),('MBM','MassBalanceMachine','#E69F00','h')]
for j,(m,l,c,mk) in enumerate(mods):
    s=a[a.model==m].set_index('code').reindex(ORD)
    a1.bar(np.arange(7)+(j-1)*0.26,100*s.perm_share_T,width=0.26,color=c,edgecolor='k',lw=0.3,label=l)
a1.set_xticks(range(7),[GN[c] for c in ORD],rotation=30,ha='right'); a1.set_ylabel('Share of temperature in\npermutation importance (%)')
a1.axhline(50,color='0.5',ls=':',lw=0.7); a1.text(6.4,51,'equal to precipitation',fontsize=6,color='0.4',ha='right',va='bottom')
a1.set_ylim(0,60); a1.legend(fontsize=6.3,loc='upper left'); panel(a1,'a')
L=[('ETI','ETI','#009E73'),('ETI-F16','ETI-sub','#56B4E9'),('TI-ODINN','Degree-day','#0072B2'),('TI-V&T23','PDD (snow/ice)','#882255'),('OGGM','OGGM','#1A1A1A'),
   ('ITGG-2.0','ITGG-2.0','#CC79A7'),('Lasso','Lasso','#2F4F4F'),('ANN','ANN','#4B0082'),('MBM','MBM','#E69F00')]
y=np.arange(len(L))[::-1]
for yy,(k,l,c) in zip(y,L): a2.barh(yy,b.loc[k,'ratio_median_by_glacier'],color=c,edgecolor='k',lw=0.3)
a2.set_yticks(y,[l for _,l,_ in L]); a2.axvline(1,color='0.3',lw=0.8); a2.text(1.02,len(L)-0.45,'COSIPY',fontsize=6.5,color='0.3')
a2.axhline(3.5,color='0.6',lw=0.5,ls='--'); a2.text(2.28,3.6,'process-based',fontsize=6,ha='right',va='bottom',color='0.4'); a2.text(2.28,3.4,'statistical',fontsize=6,ha='right',va='top',color='0.4')
a2.set_xlim(0,2.3); a2.set_xlabel('Response to +2 °C relative to COSIPY\n(models of the first study, its own period)'); panel(a2,'b')
fig.tight_layout(); fig.savefig(O+'fig_blackbox.png'); plt.close()

# ---------- C: climate student ----------
f=pd.read_csv(D+'hcs_forcing_change_T2.csv'); f=f[f.period=='all'].set_index(['code','var'])
c=pd.read_csv(D+'cfn_dSMB_T2_summary.csv'); c=c[c.period=='harmonized'].set_index('code')
untr={'QIC','ANT','AG'}
fig,(b1,b2)=plt.subplots(1,2,figsize=(W2,64*MM))
xs=np.arange(7)
b1.bar(xs-0.2,[f.loc[(g,'LWin'),'teacher_D1_change_HRU_mean'] for g in ORD],0.4,color='0.7',edgecolor='k',lw=0.3,label='Teacher scenario')
v=[f.loc[(g,'LWin'),'FN_change_HRU_mean'] for g in ORD]
b1.bar(xs+0.2,v,0.4,color=[('w' if g in ('QIC','ANT') else '#7a3f9d') for g in ORD],edgecolor='#7a3f9d',hatch=None,lw=0.8,label='Forcing network')
for g,xx,vv in zip(ORD,xs,v):
    if g in ('QIC','ANT'): b1.text(xx+0.2,vv+0.5,'not\ntrained',fontsize=5.5,ha='center',va='bottom',color='#7a3f9d')
b1.axhline(0,color='k',lw=0.5); b1.set_xticks(xs,[GN[g] for g in ORD],rotation=30,ha='right'); b1.set_ylabel('Change in LW↓ at +2 °C (W m$^{-2}$)')
from matplotlib.patches import Patch
b1.legend(handles=[Patch(fc='0.7',ec='k',lw=0.3,label='Teacher scenario'),Patch(fc='#7a3f9d',ec='#7a3f9d',label='Forcing network'),Patch(fc='w',ec='#7a3f9d',lw=0.8,label='Forcing network, LW↓ not trained')],fontsize=6.3,loc='upper right'); b1.set_ylim(-8,19); panel(b1,'a')
G=[g for g in ORD if g!='AG']; xs=np.arange(len(G))
b2.bar(xs-0.2,[c.loc[g,'station_dSMB_T2'] for g in G],0.4,color='0.7',edgecolor='k',lw=0.3,label='Station forcing')
b2.bar(xs+0.2,[c.loc[g,'dSMB_T2_mean'] for g in G],0.4,yerr=[c.loc[g,'dSMB_T2_sd'] for g in G],color=[('w' if g in untr else '#7a3f9d') for g in G],edgecolor='#7a3f9d',lw=0.8,error_kw=dict(lw=0.6,capsize=1.5),label='Learned climate (10 seeds)')
for xx,g in zip(xs,G): b2.text(xx+0.2,c.loc[g,'dSMB_T2_mean']-c.loc[g,'dSMB_T2_sd']-0.25,f"{c.loc[g,'ratio_vs_station_mean']:.2f}",fontsize=6,ha='center',va='top',color='#7a3f9d')
b2.axhline(0,color='k',lw=0.5); b2.set_xticks(xs,[GN[g] for g in G],rotation=30,ha='right'); b2.set_ylabel('COSIPY response to +2 °C (m w.e. a$^{-1}$)')
b2.set_ylim(-8.5,0.5); b2.legend(handles=[Patch(fc='0.7',ec='k',lw=0.3,label='Station forcing'),Patch(fc='#7a3f9d',ec='#7a3f9d',label='Learned climate (10 seeds)'),Patch(fc='w',ec='#7a3f9d',lw=0.8,label='Learned climate, LW↓ not trained')],fontsize=6.3,loc='lower left'); panel(b2,'b')
fig.tight_layout(); fig.savefig(O+'fig_climate_student.png'); plt.close()

# ---------- D: processes at the AWS ----------
p=pd.read_csv(D+'p8_point_metrics_summary.csv'); p=p[p.split=='val']
wt=pd.read_csv(D+'p8_wrong_state_summary.csv'); wt=wt[(wt.is_main)&(wt.period=='val')&(wt.days=='snow class')].set_index('code')
wc=pd.read_csv(D+'p8_wrong_state_summary_cosipy.csv'); wc=wc[(wc.is_main)&(wc.period=='val')&(wc.days=='snow class')].set_index('code')
fig,ax=plt.subplots(1,3,figsize=(W2,60*MM))
def bars(axx,var,lab,cods):
    xs=np.arange(len(cods))
    for k,(mm,col) in enumerate([('COSIPY',CC),('TropSEB',CT)]):
        s=p[(p.variable==var)&(p.model==mm)].set_index('code').reindex(cods).rmse_selected
        axx.bar(xs+(k-0.5)*0.38,s,0.38,color=col,edgecolor='k',lw=0.3,label=mm)
    axx.set_xticks(xs,[GN[g] for g in cods],rotation=30,ha='right'); axx.set_ylabel(lab)
bars(ax[0],'Ts_mean','Daily surface temperature,\nRMSE (K)',['AG','SG','QQG','ZON']); ax[0].legend(fontsize=6.3); panel(ax[0],'a')
bars(ax[1],'albedo_noon','Noon albedo, RMSE',['ANT','AG','SG','QQG','ZON']); panel(ax[1],'b')
cods=['ANT','AG','SG','ZON']; xs=np.arange(4)
ax[2].bar(xs-0.19,100*wc.reindex(cods).frac_wrong_of_days,0.38,color=CC,edgecolor='k',lw=0.3)
ax[2].bar(xs+0.19,100*wt.reindex(cods).frac_wrong_of_days,0.38,color=CT,edgecolor='k',lw=0.3)
ax[2].text(3-0.19,1,'0',ha='center',va='bottom',fontsize=6.5); ax[2].set_xticks(xs,[GN[g] for g in cods],rotation=30,ha='right'); ax[2].set_ylabel('Snowfall days simulated\nas ice (%)'); panel(ax[2],'c')
fig.tight_layout(); fig.savefig(O+'fig_processes_aws.png'); plt.close()
print('ok')
