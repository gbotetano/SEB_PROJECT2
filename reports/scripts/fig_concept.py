import sys; sys.path.insert(0,'.')
from _fig_style import *
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, FancyBboxPatch
O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
ST={'ok':('#009E73','Constrained by data'),'comp':('#E69F00','Compensates or weakly constrained'),'gap':('#CC3311','Missing or not tropical'),'num':('#777777','Numerical or accounting')}
fig=plt.figure(figsize=(W2,118*MM)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,183); ax.set_ylim(0,118); ax.axis('off')
# ---- (a) column
ax.text(2,115,'a',fontsize=10,fontweight='bold',va='top'); ax.text(7,115,'Processes in the energy-balance teacher',fontsize=8.5,va='top')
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
                 (47,0,'H','comp'),(56,0,'LE','comp'),(66,1,'snow','comp'),(76,1,'rain','comp')]:
    flux(x,d,l,s_)
for x,lab,st in [(22,'refreezing','comp'),(46,'subsurface melt','comp'),(70,'remeshing','num')]:
    ax.add_patch(FancyBboxPatch((x-9,ys-16.5),18,5,boxstyle='round,pad=0.3',fc='w',ec=ST[st][0],lw=1)); ax.text(x,ys-14,lab,fontsize=6.2,ha='center',va='center',color=ST[st][0])
ax.add_patch(FancyArrowPatch((30,ys-20),(30,ys-38),arrowstyle='<|-|>',mutation_scale=7,color=ST['ok'][0],lw=1)); ax.text(31.5,ys-29,'heat conduction',fontsize=6.2,va='center',color=ST['ok'][0])
eq=['$Q_M = (1-\\alpha)\\,SW_\\downarrow + LW_\\downarrow - \\varepsilon\\sigma T_s^4 + H + LE + Q_R + Q_G$',
    '$SMB = \\sum\\, (P_{snow} - M - S + R_f)$',
    '$\\alpha_{snow} = \\alpha_{firn} + (\\alpha_{fresh}-\\alpha_{firn})\\,e^{-t/t^*}$',
    '$\\alpha = \\alpha_{snow} + (\\alpha_{ice}-\\alpha_{snow})\\,e^{-d/d^*}$']
ax.add_patch(FancyBboxPatch((4,1.5),78,16,boxstyle='round,pad=0.4',fc='#FAFAFA',ec='0.6',lw=0.5))
for i,e in enumerate(eq): ax.text(6,16.3-i*3.9,e,fontsize=7.2,va='top')
# ---- (b) table
ax.text(88,115,'b',fontsize=10,fontweight='bold',va='top'); ax.text(93,115,'Status of each process in this study',fontsize=8.5,va='top')
rows=[('Shortwave and longwave forcing','ok','Measured at the stations, longwave missing at two'),
 ('Precipitation amount','comp','Free factor 0.81–1.56 is not the gauge undercatch (1.23–1.36)'),
 ('Rain–snow partition','comp','Threshold fitted with validation days'),
 ('Minimum snowfall per hour','num','COSIPY deletes ~10 % of precipitation'),
 ('Snow albedo after snowfall','gap','Brightening 0.00–0.21 simulated vs 0.24–0.48 observed'),
 ('Thin-snow persistence','gap','COSIPY snow lasts 2–12 h between observed noons'),
 ('Bare-ice albedo','comp','COSIPY 0.47–0.50 vs 0.26 observed'),
 ('Turbulent fluxes and roughness','comp','Parameters equifinal in the companion study'),
 ('Refreezing and subsurface melt','comp','17–21 % of the teacher response, absent in students'),
 ('Layer remeshing','num','Perturbation growth 8.8×10$^8$ in COSIPY, 1.14 in TropSEB')]
y=106
for name,st,note in rows:
    c=ST[st][0]; ax.plot(91,y-1.6,'o',ms=6,color=c,mec='none')
    ax.text(94,y,name,fontsize=7.2,va='top',fontweight='bold',color='0.15'); ax.text(94,y-3.6,note,fontsize=6.6,va='top',color='0.3')
    y-=9.2
# legend
lx=88
for i,(k,(c,lab)) in enumerate(ST.items()):
    ax.plot(lx+ (i%2)*48,11-(i//2)*4.5,'o',ms=5,color=c,mec='none'); ax.text(lx+2.5+(i%2)*48,11-(i//2)*4.5,lab,fontsize=6.8,va='center')
fig.savefig(O+'fig_concept.png',dpi=600); print('ok')
