import sys; sys.path.insert(0,'.')
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt, glob
from matplotlib.lines import Line2D
D=__import__("os").path.expandvars('${gia_root}/dz/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
c=pd.read_csv(D+'dasc/P1_curves_long.csv')
fn=pd.concat([pd.read_csv(f) for f in glob.glob(D+'forcingnet_hist_s15/*_hist.csv')]); c=pd.concat([c,fn])
models=[('ML1','LSTM'),('ML2','Dense network'),('ForcingNet','Forcing network')]
fig,axs=plt.subplots(3,7,figsize=(W2,112*MM),sharex=False); fig.subplots_adjust(left=0.07,right=0.99,top=0.93,bottom=0.17,wspace=0.35,hspace=0.55)
for i,(m,lab) in enumerate(models):
    for j,code in enumerate(GORDER):
        ax=axs[i,j]; d=c[(c.model==m)&(c.code==code)]
        if d.empty:
            ax.axis('off'); ax.text(0.5,0.5,'no station',ha='center',va='center',fontsize=6.5,color='0.5',transform=ax.transAxes); continue
        for s,ds in d.groupby('seed'):
            ds=ds.sort_values('epoch')
            ax.plot(ds.epoch,ds.loss_train,color='#0072B2',lw=0.5,alpha=0.7)
            ax.plot(ds.epoch,ds.loss_stop,color='#D55E00',lw=0.5,alpha=0.7)
            if ds.loss_val.notna().any() and m!='ForcingNet': ax.plot(ds.epoch,ds.loss_val,color='0.55',lw=0.5,alpha=0.7)
            be=ds.best_epoch.iloc[0]; ax.axvline(be,color='k',lw=0.4,ls=':',alpha=0.6)
        ax.set_yscale('log'); ax.tick_params(labelsize=6)
        from matplotlib.ticker import NullFormatter, LogLocator, FormatStrFormatter
        ax.yaxis.set_minor_formatter(NullFormatter()); ax.yaxis.set_major_locator(LogLocator(base=10,subs=(1,2,5))); ax.yaxis.set_major_formatter(FormatStrFormatter('%g'))
        if i==0: ax.set_title(GLACIER[code],fontsize=7,loc='center',color=GCOL[code])
        if j==0: ax.set_ylabel(lab+'\nloss',fontsize=7)
        if i==2: ax.set_xlabel('Epoch',fontsize=7)
        n=d.seed.nunique(); ax.text(0.97,0.95,f'{n} seeds',transform=ax.transAxes,ha='right',va='top',fontsize=5.5,color='0.4')
for ax,L in zip(axs[:,0],'abc'): panel(ax,L,x=-0.55)
h=[Line2D([],[],color='#0072B2',lw=1,label='Training loss'),Line2D([],[],color='#D55E00',lw=1,label='Early-stopping loss (last 15 % of training days; validation forcing for the forcing network)'),
   Line2D([],[],color='0.55',lw=1,label='Validation loss (monitored only)'),Line2D([],[],color='k',lw=0.6,ls=':',label='Selected epoch')]
fig.legend(handles=h,loc='lower center',ncol=2,fontsize=6.8,bbox_to_anchor=(0.5,-0.005))
fig.savefig(O+'fig_curves.png',dpi=600); print('ok')
