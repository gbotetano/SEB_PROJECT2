import sys; sys.path.insert(0,'.')
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt, glob
from scipy.stats import spearmanr
D=__import__("os").path.expandvars('${gia_root}/dz/'); P=__import__("os").path.expandvars('${gia_root}/pm/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
H=pd.read_csv(D+'corrected_csv/teacher_dSMB_harmonized.csv').set_index(['code','member']).dSMB_teacher_harmonized
ml=pd.concat([pd.read_csv(f) for f in glob.glob(D+'ml_stop15n/rows/*.csv')])
mlm=ml.groupby(['model','code','member']).dSMB_ml.agg(['median','std']).reset_index()
mlm['dT']=[H.loc[(c,m)] for c,m in zip(mlm.code,mlm.member)]
mlm.to_csv(O+'ml_p0b_members_harmonized.csv',index=False)
# ---- scatter
t0=pd.read_csv(P+'p0/ti_teacher_dSMB.csv'); t0=t0[t0.teacher=='COSIPY'].copy(); t0['dT']=[H.loc[(c,m)] for c,m in zip(t0.code,t0.member)]
ms=pd.read_csv(P+'multistart/multistart_members_best.csv'); ms=ms[(ms.teacher=='COSIPY')&(ms.best=='of 10')].copy(); ms['dTh']=[H.loc[(c,m)] for c,m in zip(ms.code,ms.member)]
a=ms[ms.family=='Oerlemans annual (main)']; a2=ms[ms.family=='LUPI L2_annual']; b=ms[ms.family=='LUPI L2']; l=mlm[mlm.model=='ML1']
panels=[('a','Simplified energy balance',a.code,a.dTh,a.dS,None),('b','Nine parameters, without KD',a2.code,a2.dTh,a2.dS,None),
        ('c','Nine parameters, with KD',b.code,b.dTh,b.dS,None),('d','LSTM (median of 10 seeds)',l.code,l.dT,l['median'],l['std'])]
fig,axs=plt.subplots(2,2,figsize=(W2,140*MM)); fig.subplots_adjust(hspace=0.42,wspace=0.3,left=0.09,right=0.98,top=0.94,bottom=0.12)
lo=-14
for ax,(L,title,code,x,y,e) in zip(axs.flat,panels):
    xx=np.array([lo,0.5]); ax.fill_between(xx,0.7*xx,1.3*xx,color='0.9',lw=0,zorder=0); ax.plot(xx,xx,color='0.5',lw=0.7,ls='--',zorder=1)
    x=np.asarray(x,float); y=np.asarray(y,float); code=np.asarray(code)
    if e is not None: ax.errorbar(x,y,yerr=np.asarray(e,float),fmt='none',ecolor='0.6',elinewidth=0.5,zorder=2)
    ax.scatter(x,y,s=17,c=[GCOL[c] for c in code],edgecolors='w',linewidths=0.35,zorder=4,clip_on=True)
    ax.set_xlim(lo,0.5); ax.set_ylim(lo,0.5); ax.set_aspect('equal'); ax.set_title(title,fontsize=8.5); panel(ax,L,x=-0.16)
    _r=pd.Series(y/x).groupby(pd.Series(code)).median().median()
    ax.text(0.97,0.18,f'median ratio {_r:.2f}',transform=ax.transAxes,ha='right',va='bottom',fontsize=7.5,color='0.2')
    ax.set_xlabel('Teacher ΔSMB at +2 °C (m w.e. a$^{-1}$)'); ax.set_ylabel('Student ΔSMB at +2 °C (m w.e. a$^{-1}$)')
ckey(fig,y=0.005,ms=5,fs=7.5)
fig.savefig(O+'fig_members_h.png',dpi=600); plt.close(fig)
# ---- scorecard
s=pd.read_csv(D+'corrected_csv/students_scorecard_v2_harmonized.csv'); s=s[(s.teacher=='COSIPY')&(s.code.isin(GORDER))]
rows=[]
for mod,name in [('ML1','ML1 P0b'),('ML2','ML2 P0b')]:
    for c in GORDER:
        d=mlm[(mlm.model==mod)&(mlm.code==c)]
        r=(d['median']/d.dT).median(); sp=spearmanr(d['median'],d.dT).correlation if len(d)>=11 else np.nan
        sd=d['median'].std()/d.dT.std() if len(d)>1 else np.nan
        rows.append(dict(student=name,code=c,ratio_dSMB2_median=r,spearman=sp,sd_ratio=sd,relerr_dSMB2_median=(abs(d['median']-d.dT)/abs(d.dT)).median()))
s=pd.concat([s,pd.DataFrame(rows)]); s.to_csv(O+'scorecard_harmonized_p0b.csv',index=False)
ROWS=[('Oerlemans annual (main)','Simplified energy balance','#D55E00'),
 ('annual_main_phaseT','+ teacher rain–snow parameters','#D55E00'),('annual_main_phaseT_c1phys','+ physical temperature term','#D55E00'),
 ('LUPI L1','+ KD (daily teacher signals)','#E69F00'),('LUPI L2_annual','Nine parameters, without KD','#D55E00'),('LUPI L2','Nine parameters, with KD','#E69F00'),
 ('ML1 P0b','LSTM','#4B0082'),('ML2 P0b','Dense network','#4B0082'),('ML1 multi-glacier (leave glacier out)','LSTM, six glaciers','#4B0082')]
DEC=['SG','AG','ANT','QIC']
fig,axs=plt.subplots(1,3,figsize=(W2,96*MM),sharey=True); fig.subplots_adjust(left=0.215,right=0.985,top=0.9,bottom=0.2,wspace=0.1)
ROWS=[(a,b,'0.2') for a,b,c in ROWS]
for i,(k,lab,col) in enumerate(ROWS):
    d=s[s.student==k]
    for ax,var,codes in [(axs[0],'ratio_dSMB2_median',None),(axs[1],'spearman',DEC),(axs[2],'sd_ratio',None)]:
        dd=d if codes is None else d[d.code.isin(codes)]
        for _,r in dd.iterrows():
            v=r[var]
            if np.isfinite(v) and v>0 or (var=='spearman' and np.isfinite(v)): ax.plot(v,i+(GNUM[r.code]-4)*0.06,'o',ms=3.2,color=GCOL[r.code],mec='none',alpha=0.85,zorder=2)
        v=dd[var].astype(float); v=v[np.isfinite(v)]
        if len(v): ax.plot(np.median(v),i,marker='D',ms=5.5,mfc=col,mec='k',mew=0.6,zorder=3)
for ax in axs:
    for y in [2.5,5.5]: ax.axhline(y,color='0.85',lw=0.5,zorder=0)
axs[0].set_xscale('log'); axs[0].axvspan(0.8,1.25,color='0.92',zorder=0); axs[0].axvline(1,color='0.4',lw=0.6)
axs[0].set_xticks([0.05,0.1,0.2,0.5,1,2]); axs[0].set_xticklabels(['0.05','0.1','0.2','0.5','1','2']); axs[0].set_xlim(0.03,3.5)
axs[1].axvline(0.6,color='0.4',lw=0.6,ls='--'); axs[1].axvline(0,color='0.7',lw=0.5); axs[1].set_xlim(-1,1)
axs[2].set_xscale('log'); axs[2].axvline(1,color='0.4',lw=0.6); axs[2].set_xticks([0.1,0.3,1,3]); axs[2].set_xticklabels(['0.1','0.3','1','3']); axs[2].set_xlim(0.05,5)
axs[0].set_yticks(range(len(ROWS))); axs[0].set_yticklabels([r[1] for r in ROWS]); axs[0].set_ylim(len(ROWS)-0.5,-0.5)
for t,r in zip(axs[0].get_yticklabels(),ROWS): t.set_color(r[2])
for ax in axs: ax.tick_params(axis='y',length=0)
for ax,L,t,xl in [(axs[0],'a','Level','Student / teacher response'),(axs[1],'b','Ranking','Spearman correlation across members'),(axs[2],'c','Spread','Student / teacher spread')]:
    ax.set_title(t); ax.set_xlabel(xl); panel(ax,L,x=-0.02)
ckey(fig,y=0.0)
fig.savefig(O+'fig_scorecard_h.png',dpi=600)
g=s.groupby('student')[['ratio_dSMB2_median','relerr_dSMB2_median','sd_ratio']].median(); g['sp4']=s[s.code.isin(DEC)].groupby('student').spearman.median()
print(g.loc[[r[0] for r in ROWS]].round(2).to_string())
