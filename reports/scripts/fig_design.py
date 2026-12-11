import sys; sys.path.insert(0,'.')
from _fig_style import *
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
O=__import__("os").path.expandvars('${gia_root}/p2fig/out/')
fig=plt.figure(figsize=(W2,95*MM)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,183); ax.set_ylim(0,95); ax.axis('off')
def box(x,y,w,h,title,lines,ec,fc,fs=7,tfs=8):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.5',ec=ec,fc=fc,lw=0.9))
    ax.text(x+1.5,y+h-1.5,title,fontsize=tfs,fontweight='bold',va='top',color=ec)
    ax.text(x+1.5,y+h-6.2,'\n'.join(lines),fontsize=fs,va='top',linespacing=1.35,color='0.15')
def arr(x0,y0,x1,y1,ls='-',col='0.3',lw=1.0):
    ax.add_patch(FancyArrowPatch((x0,y0),(x1,y1),arrowstyle='-|>',mutation_scale=9,color=col,lw=lw,ls=ls,shrinkA=0,shrinkB=0))
# teacher
box(2,50,46,42,'Teacher',['COSIPY energy balance','Hourly T, P, RH, wind, SW$_\\downarrow$, LW$_\\downarrow$','Response units, 50 m × 4 aspects','84 accepted members, 7 glaciers','Runs for control and +2 °C','(RH constant, LW$_\\downarrow$ consistent,','SW$_\\downarrow$ unchanged)'],'#D55E00','#FBE9DD')
box(58,74,40,18,'Taught to all students',['Annual mass balance of','each member, training years'],'0.25','#F2F2F2')
box(58,50,40,18,'Privileged, training only',['Daily mass balance,','daily albedo, daily snow cover'],'#E69F00','#FDF1DA')
arr(48.8,84,57.2,84); arr(48.8,58,57.2,58,ls='--',col='#E69F00')
box(108,79,73,13,'Index students',['Degree-day and PDD, grid search within bounds'],'#0072B2','#E2EEF7')
box(108,51,73,23,'Structured students',['Melt = max(0, (1−α) τ S$_{pot}$ + c$_0$ + c$_1$T)','Variants with teacher rain/snow split, physical c$_1$,','daily signals, free albedo (9 parameters)','Latin hypercube search, best of 10 starts'],'#D55E00','#FBE9DD')
box(108,17,73,29,'Neural students (PyTorch)',['Glacier-wide daily T and P only','LSTM, 1 layer × 32 units, 365-day sequence','Dense, 2 × 32 units, T and P over 1, 7, 30, 90 d','Six-glacier LSTM adds attributes and parameters','Adam, MSE on daily mass balance','Early stopping in training period, 10 seeds'],'#4B0082','#ECE6F3')
arr(98.8,86,107.2,86); arr(98.8,82,107.2,64); arr(98.8,79,107.2,40); arr(98.8,58,107.2,58,ls='--',col='#E69F00')
box(58,17,40,27,'Forcing network',['LSTM 1 × 32, hourly T, P,','T range and clock to RH,','wind, SW$_\\downarrow$ and LW$_\\downarrow$','Trained on station data','Compared at +2 °C with the','teacher forcing'],'#4B0082','#ECE6F3')
y0=30; ax.text(2,y0+11,'Chronological split of each record',fontsize=7.5,fontweight='bold',color='0.25')
for x,w,lab,c in [(2,32,'Training 70 %','#CFE3F1'),(34,7,'15 %','#FCE3C7'),(41,7,'15 %','#E0E0E0')]:
    ax.add_patch(plt.Rectangle((x,y0),w,6,fc=c,ec='0.5',lw=0.5)); ax.text(x+w/2,y0+3,lab,fontsize=6.3,ha='center',va='center',linespacing=1.0)
ax.text(37.5,y0+6.6,'Validation',fontsize=6,ha='center',va='bottom'); ax.text(44.5,y0+6.6,'Test',fontsize=6,ha='center',va='bottom')
ax.add_patch(plt.Rectangle((2+32*0.79,y0),32*0.21,6,fc='none',ec='#4B0082',lw=1,hatch='////'))
ax.text(2,y0-1.5,'Hatched part stops network training.\nValidation takes every decision.\nTest is never used.',fontsize=6.5,va='top',color='0.3',linespacing=1.3)
box(58,2,123,10,'Evaluation at +2 °C',['ΔSMB of student against teacher: level, ranking and spread across members'],'0.15','#FFFFFF',tfs=7.5)
arr(144.5,16.6,144.5,12.6); arr(78,16.6,78,12.6)
fig.savefig(O+'fig1_design.png',dpi=600); print('ok')
