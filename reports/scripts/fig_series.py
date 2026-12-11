import sys; sys.path.insert(0,'.')
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt, matplotlib.dates as mdates
P=__import__("os").path.expandvars('${gia_root}/pm/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
a=pd.read_csv(P+'albedo_phase/albedo_phase_days.csv',parse_dates=['day'])
cases=[('ZON','2019-09-01','2020-08-31','COSIPY m793','TropSEB base m487'),
       ('AG','2010-08-01','2011-07-31','COSIPY m113','TropSEB base m495'),
       ('ANT','2007-05-01','2007-11-15','COSIPY m959','TropSEB base m536')]
fig,axs=plt.subplots(3,1,figsize=(W2,150*MM)); fig.subplots_adjust(hspace=0.45,left=0.08,right=0.92,top=0.95,bottom=0.1)
for ax,(c,t0,t1,cm,tm),L in zip(axs,cases,'abc'):
    d=a[(a.code==c)&(a.day>=t0)&(a.day<=t1)].set_index('day').reindex(pd.date_range(t0,t1,freq='D'))
    ax2=ax.twinx(); _pp=d.P.dropna(); ax2.bar(_pp.index,_pp.values,width=1,color='#9DB4CC',alpha=0.7,zorder=0); ax2.set_ylim(0,max(30,float(_pp.max())*2.5)); ax2.invert_yaxis()
    ax2.set_ylabel('P (mm d$^{-1}$)',color='#5A7896'); ax2.tick_params(axis='y',colors='#5A7896'); ax2.spines['right'].set_visible(True)
    ax.set_zorder(ax2.get_zorder()+1); ax.patch.set_visible(False)
    ax.plot(d.index,d.obs,'.',ms=2.6,color='k',label='Observed',zorder=4)
    ax.plot(d.index,d[cm],color='#D55E00',lw=0.9,label='COSIPY',zorder=3)
    ax.plot(d.index,d[tm],color='#0072B2',lw=0.9,label='TropSEB',zorder=3)
    ax.axhline(0.45,color='0.6',lw=0.5,ls=':')
    ax.set_ylim(0.05,0.95); ax.set_ylabel('Noon albedo'); yr=f'{pd.Timestamp(t0).year}' if pd.Timestamp(t0).year==pd.Timestamp(t1).year else f'{pd.Timestamp(t0).year}–{pd.Timestamp(t1).year}'; ax.set_title(f'{GLACIER[c]} ({yr}, validation period)'); panel(ax,L,x=-0.04)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1,3,5,7,9,11])); ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
axs[0].legend(loc='lower right',bbox_to_anchor=(1.0,1.02),ncol=3,fontsize=7.5)
fig.savefig(O+'fig_series_albedo.png',dpi=600); print('ok')
