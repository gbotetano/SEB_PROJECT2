import sys; sys.path.insert(0,'.')
from _fig_style import *
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
fig=plt.figure(figsize=(W2,135*MM)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,183); ax.set_ylim(0,135); ax.axis('off')
CI='#E8EEF4'; CM='#FBE9DD'; CS='#E2F0E9'; CX='#FDECEC'
def box(x,y,w,h,title,body,fc,ec='0.35',ls='-',tfs=7.2,bfs=6.3,bold=True):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.3,rounding_size=1.2',fc=fc,ec=ec,lw=0.8,ls=ls))
    ax.text(x+w/2,y+h-1.3,title,fontsize=tfs,ha='center',va='top',fontweight='bold' if bold else 'normal',color='0.1')
    if body: ax.text(x+w/2,y+h-5.2,body,fontsize=bfs,ha='center',va='top',color='0.25',linespacing=1.25)
def arr(p0,p1,col='0.3',ls='-',lw=0.9,rad=0.0,ms=8):
    ax.add_patch(FancyArrowPatch(p0,p1,arrowstyle='-|>',mutation_scale=ms,color=col,lw=lw,ls=ls,connectionstyle=f'arc3,rad={rad}',shrinkA=1,shrinkB=1))
ax.text(2,133,'a',fontsize=10,fontweight='bold',va='top'); ax.text(7,133,'TropSEB, one response unit, one hour',fontsize=8.5,va='top')
# inputs
box(4,113,58,13,'Hourly forcing at the station','T, RH, wind, SW↓, LW↓, pressure, P',CI)
box(66,113,44,13,'Response unit','elevation band of 50 m × 4 aspects,\nslope, area',CI)
# forcing module
box(4,93,50,15,'Forcing to the unit','lapse rate · P × c_P\nwet-bulb phase f_s(T_w; T50, s)',CM)
arr((33,113),(29,108.3)); arr((72,113),(50,108.4))
# snowfall buffer
box(60,93,50,15,'Snowfall to the surface','fresh density ρ(T, U) · buffer below\nthe minimum snowfall · new layer',CM)
arr((54.3,100),(59.7,100))
# albedo state
box(4,68,50,20,'Albedo state','snow: ageing (Brock), depth (O&K)\nice: observed where recorded, else sampled\ncover f = tanh(w / w_scf)\nα = f α_snow + (1 − f) α_ice',CM)
# SEB
box(60,68,50,20,'Surface energy balance','(1 − α) SW↓ + LW↓ − εσT$_s^4$\n+ H + LE + Q_G + Q_R\nH, LE bulk, stable Beljaars–Holtslag\nsurface layer d_surf, implicit T_s',CM)
arr((54.3,78),(59.7,78)); arr((29,92.7),(29,88.3))
# stores
box(4,36,106,26,'','',CS,ec='0.45')
ax.text(57,60.6,'Column (stores)',fontsize=7.2,ha='center',va='top',fontweight='bold')
for i,(lab,yy) in enumerate([('snow layers on a mass-based mesh (first layer 1 cm w.e.)',54),('liquid water: percolation, refreezing',48),('firn and ice column with heat conduction (implicit Euler)',42)]):
    ax.add_patch(FancyBboxPatch((8,yy-2.2),98,4.6,boxstyle='round,pad=0.2',fc='w',ec='0.6',lw=0.5)); ax.text(57,yy+0.1,lab,fontsize=6.4,ha='center',va='center')
ax.plot([110.4,113.5,113.5],[100,100,54],color='0.3',lw=0.9); arr((113.5,54),(106.3,54)); ax.text(115.2,78,'new layer',fontsize=6,ha='center',va='center',rotation=90,color='0.3'); arr((85,67.7),(85,62.5))
ax.text(87,65,'melt, sublimation,\npenetrating SW',fontsize=6,va='center',color='0.3')
# outputs
box(4,18,106,13,'Outputs per unit and hour','SMB = snowfall + deposition + refreezing − melt − sublimation − evaporation\nalbedo, T_s, every flux, snow cover',CI)
arr((57,35.7),(57,31.3))
# feedback loop
arr((52,62.5),(44,67.7),col='#CC3311',ls='--',lw=1.1,rad=-0.3)
ax.text(6,64.3,'feedback: less snow → lower α → more melt',fontsize=6.2,color='#CC3311')
box(4,3,106,11,'COSIPY differs from TropSEB in','a skin surface of zero thickness solved by iteration · layers merged and split\nconstant ice albedo · hourly snowfall below the minimum deleted',CI,tfs=6.8,bfs=6)
# ---- b students
ax.text(116,133,'b',fontsize=10,fontweight='bold',va='top'); ax.text(121,133,'Students (inputs T and P only)',fontsize=8.5,va='top')
xs=118; w=62
box(xs,108,w,18,'Degree-day, PDD','melt = DDF · T$^+$, snow = P if T < T_t\n2–3 parameters, no albedo, no radiation\nPDD keeps a snow store, DD has none',CS)
box(xs,80,w,24,'Simplified energy balance','melt = max(0, (1 − α) τ S_pot + c₀ + c₁T)\nS_pot from slope and aspect\nα from snow age and depth\nphase from T, 4–9 parameters\n+ daily teacher signals in training',CS)
box(xs,52,w,24,'LSTM and dense network','365-day sequence or 1–90-day sums\nof glacier-wide T and P\n→ daily mass balance\n1,377–6,561 weights',CS)
box(xs,30,w,18,'Forcing network','hourly T, P, T range, clock\n→ RH, wind, SW↓, LW↓\nin physical formulas',CS)
box(xs,3,w,23,'Supervision (training only)','annual teacher SMB: all students\ndaily SMB, albedo, snow cover:\nstudents with daily signals\ndaily SMB: networks',CI,ec='#E69F00',ls='--',tfs=7,bfs=6.3)
fig.savefig(O+'fig_conceptual_model.png',dpi=600); print('ok')
