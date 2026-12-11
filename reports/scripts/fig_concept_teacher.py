import sys; sys.path.insert(0,'.')
from _fig_style import *
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, FancyBboxPatch
O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
ST={'ok':('#009E73','Learned and constrained by observations'),'comp':('#E69F00','Fixed, weakly constrained or compensating'),'gap':('#CC3311','Missing or not developed for the tropics'),'num':('#777777','Numerical design')}
fig=plt.figure(figsize=(W2,118*MM)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,183); ax.set_ylim(0,118); ax.axis('off')
# ---- (a) column
ax.text(2,115,'a',fontsize=10,fontweight='bold',va='top'); ax.text(7,115,'Processes in the differentiable teacher (one cell, one hour)',fontsize=8.5,va='top')
x0,x1=6,82; ys=62
ax.add_patch(Rectangle((x0,ys-6),x1-x0,6,fc='#F4F8FB',ec='0.4',lw=0.6)); ax.text(x1-1,ys-3,'thin snow',fontsize=6.5,ha='right',va='center')
ax.add_patch(Rectangle((x0,ys-18),x1-x0,12,fc='#E7EEF4',ec='0.4',lw=0.6)); ax.text(x0+1,ys-7.5,'snow and firn layers',fontsize=6.5,ha='left',va='top')
ax.add_patch(Rectangle((x0,ys-40),x1-x0,22,fc='#CFDCE6',ec='0.4',lw=0.6)); ax.text(x1-1,ys-37,'ice',fontsize=6.5,ha='right',va='center')
ax.text(x0,ys+1.2,'surface temperature T$_s$ and albedo α',fontsize=6.4,va='bottom',color='0.25')
def flux(x,down,lab,st):
    c=ST[st][0]; top=95
    p0,p1=((x,top),(x,ys+5)) if down else ((x,ys+5),(x,top))
    ax.add_patch(FancyArrowPatch(p0,p1,arrowstyle='-|>',mutation_scale=9,color=c,lw=1.6))
    ax.text(x,top+1.2,lab,fontsize=6.6,ha='center',va='bottom',color=c,rotation=0)
for x,d,l,s_ in [(11,1,'SW$_\\downarrow$','ok'),(20,0,'αSW$_\\downarrow$','gap'),(29,1,'LW$_\\downarrow$','ok'),(38,0,'LW$_\\uparrow$','ok'),
                 (47,0,'H','comp'),(56,0,'LE','comp'),(66,1,'snow','ok'),(76,1,'rain','ok')]:
    flux(x,d,l,s_)
for x,lab,st in [(22,'refreezing','comp'),(46,'densification','comp'),(70,'mass remap','num')]:
    ax.add_patch(FancyBboxPatch((x-9,ys-16.5),18,5,boxstyle='round,pad=0.3',fc='w',ec=ST[st][0],lw=1)); ax.text(x,ys-14,lab,fontsize=6.2,ha='center',va='center',color=ST[st][0])
ax.add_patch(FancyArrowPatch((30,ys-20),(30,ys-38),arrowstyle='<|-|>',mutation_scale=7,color=ST['ok'][0],lw=1)); ax.text(31.5,ys-29,'heat conduction',fontsize=6.2,va='center',color=ST['ok'][0])
eq=['$Q_M = (1-\\alpha)\\,SW_\\downarrow + LW_\\downarrow - \\varepsilon\\sigma T_s^4 + H + LE + Q_R + Q_G$',
    '$SMB = \\sum\\, (P_{snow} - M - S + R_f)$',
    '$\\alpha_{snow} = \\alpha_{firn} + (\\alpha_{fresh}-\\alpha_{firn})\\,e^{-t/t^*}$',
    '$\\alpha = \\alpha_{snow}(1-e^{-d/d^*}) + \\alpha_{ice}\\,g(k_d,\\cos\\theta_z,T_s,t_{snow})\\,e^{-d/d^*}$']
ax.add_patch(FancyBboxPatch((4,1.5),78,16,boxstyle='round,pad=0.4',fc='#FAFAFA',ec='0.6',lw=0.5))
for i,e in enumerate(eq): ax.text(6,16.3-i*3.9,e,fontsize=7.2,va='top')
# ---- (b) table
ax.text(88,115,'b',fontsize=10,fontweight='bold',va='top'); ax.text(93,115,'Status of each process in this study',fontsize=8.5,va='top')
rows=[('Station-to-cell forcing','ok','Lapse rate, precipitation factor and gradient, wet-bulb phase learned'),
 ('Shading and sky view','gap','Local slope only, regional horizon missing'),
 ('Surface energy balance, finite layer','ok','Ts error −47 % at Artesonraju and −43 % at Quisoquipina'),
 ('Snow albedo ageing and depth','gap','Alpine and Greenland forms, wet-season error 1.4–2.1×'),
 ('Ice albedo closure g','gap','r 0.08 → 0.40, but no darkening by impurities'),
 ('Roughness closure z$_0$','ok','Learned factor 0.2–5 of the snow and ice values'),
 ('Turbulent fluxes, katabatic wind','comp','Mid-latitude katabatic scheme worsened balance ×5'),
 ('Percolation and penetrating shortwave','comp','COSIPY values kept, not tuned'),
 ('Glacier-wide balance','comp','Not better than COSIPY at Yanaucsha, Shallap, Qori Kalis'),
 ('Snow and ice column','num','10 + 15 layers, mass closes to 10$^{-5}$ kg m$^{-2}$')]
y=108
for name,st,note in rows:
    c=ST[st][0]; ax.plot(91,y-1.6,'o',ms=6,color=c,mec='none')
    ax.text(94,y,name,fontsize=7.2,va='top',fontweight='bold',color='0.15'); ax.text(94,y-3.6,note,fontsize=6.6,va='top',color='0.3')
    y-=8.9
# legend
lx=88
for i,(k,(c,lab)) in enumerate(ST.items()):
    ax.plot(lx,13-i*3.6,'o',ms=5,color=c,mec='none'); ax.text(lx+2.5,13-i*3.6,lab,fontsize=6.8,va='center')
fig.savefig(O+'fig_concept_teacher.png',dpi=600); print('ok')
