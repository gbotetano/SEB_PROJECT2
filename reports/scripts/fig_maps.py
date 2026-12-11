import sys; sys.path.insert(0,'.')
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm, Normalize
D=__import__("os").path.expandvars('${gia_root}/dz/dasc/'); O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
MODELS=[('Oerlemans main (best of 10)','Simplified EB'),('LUPI L2 (best of 10)','EB with KD')]
def draw(codes,fname):
    fig=plt.figure(figsize=(W2,(48*len(codes)+22)*MM))
    gs=fig.add_gridspec(len(codes),5,width_ratios=[1,1,1,1,1.25],wspace=0.12,hspace=0.25,left=0.05,right=0.95,top=0.95,bottom=0.16)
    nc=Normalize(-10,2); nd=TwoSlopeNorm(0,-10,0.01); ne=TwoSlopeNorm(0,-4,4)
    for i,code in enumerate(codes):
        h=pd.read_csv(D+f'M1_hru_smb_{code}.csv'); c=pd.read_csv(D+f'M1_cells_{code}.csv'); o=pd.read_csv(D+f'M1_outline_mask_{code}.csv')
        t=h[h.model=='COSIPY teacher'].set_index('hru_id')
        panels=[('Teacher\ncontrol SMB',t.smb_control,nc,'RdBu'),('Teacher\nΔSMB at +2 °C',t.dsmb_T2,nd,'RdBu')]
        for m,lab in MODELS:
            s=h[h.model==m].set_index('hru_id'); panels.append((lab+'\nminus teacher',s.dsmb_T2-t.dsmb_T2,ne,'PuOr'))
        lat0=c.lat.mean(); asp=1/np.cos(np.deg2rad(lat0))
        for j,(title,vals,norm,cmap) in enumerate(panels):
            ax=fig.add_subplot(gs[i,j]); v=c.hru_id.map(vals)
            sc=ax.scatter(c.lon,c.lat,c=v,s=2.4,marker='s',cmap=cmap,norm=norm,linewidths=0)
            for _,r in o.iterrows(): ax.plot([r.lon1,r.lon2],[r.lat1,r.lat2],color='0.15',lw=0.4)
            ax.set_aspect(asp); ax.set_xticks([]); ax.set_yticks([]); [sp.set_visible(False) for sp in ax.spines.values()]
            if i==0: ax.set_title(title,fontsize=6.8,loc='center')
            if j==0: ax.text(-0.08,0.5,GLACIER[code],transform=ax.transAxes,rotation=90,ha='right',va='center',fontsize=7.5,color=GCOL[code])
            if i==len(codes)-1 and j in (0,1,2):
                cax=fig.add_axes([ax.get_position().x0+0.005,0.09,ax.get_position().width-0.01,0.012])
                cb=fig.colorbar(sc,cax=cax,orientation='horizontal',extend='both'); cb.ax.tick_params(labelsize=6)
                cb.set_label(['SMB (m w.e. a$^{-1}$)','ΔSMB (m w.e. a$^{-1}$)','Difference (m w.e. a$^{-1}$)'][j],fontsize=6.5)
        # profile
        ax=fig.add_subplot(gs[i,4])
        for m,lab,col,ls in [('COSIPY teacher','Teacher','k','-'),('Oerlemans main (best of 10)','Simplified EB','#D55E00','-'),('LUPI L2 (best of 10)','EB with KD','#E69F00','-')]:
            s=h[h.model==m]; p=s.groupby('band_m').apply(lambda d:np.average(d.dsmb_T2,weights=d.area_km2))
            ax.plot(p.values,p.index,color=col,ls=ls,lw=1,label=lab)
        ax.axvline(0,color='0.7',lw=0.5); ax.tick_params(labelsize=6); ax.yaxis.tick_right(); ax.yaxis.set_label_position('right'); ax.set_ylabel('Elevation (m)',fontsize=6.5); ax.spines['right'].set_visible(True); ax.spines['left'].set_visible(False)
        if i==len(codes)-1: ax.set_xlabel('ΔSMB at +2 °C\n(m w.e. a$^{-1}$)',fontsize=6.5)
        if i==0: ax.set_title('Profile',fontsize=6.8,loc='center'); ax.legend(fontsize=5.5,loc='lower left',handlelength=1.5)
    fig.savefig(O+fname,dpi=600); plt.close(fig)
draw(['AG','SG','ZON'],'fig_maps_main.png'); draw(['ANT','YAN','QQG','QIC'],'fig_maps_supp.png'); print('ok')
