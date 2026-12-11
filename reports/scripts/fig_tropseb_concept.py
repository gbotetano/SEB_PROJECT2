import sys; sys.path.insert(0, __import__("os").path.expandvars('${gia_root}/p2fig'))
from _fig_style import *
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import Rectangle, Ellipse, Polygon, Circle, FancyBboxPatch
O = __import__("os").path.expandvars('${gia_root}/p2fig/out/')
SN, IC, FI, WB, RA, RK = '#FFFFFF', '#A9C8E0', '#D5E3EE', '#B5651D', '#4477AA', '#B9AFA3'
fig = plt.figure(figsize=(W2, 86 * MM))
ax = fig.add_axes([0.0, 0.0, 0.64, 1.0]); ax.set_xlim(0, 100); ax.set_ylim(0, 80); ax.axis('off')
X = 100 / (0.64 * W2 / MM); Y = 80 / 86      # data units per mm, to draw round markers
def num(x, y, k):
    ax.add_patch(Ellipse((x, y), 4.4 * X / Y * 0.62 * 1.6, 4.4 * 0.62 * 1.6 * Y / Y, fc=WB, ec='w', lw=0.6, zorder=9))
    ax.text(x, y, str(k), ha='center', va='center', color='w', fontsize=7, fontweight='bold', zorder=10)
def lab(x, y, s, **kw):
    kw.setdefault('color', '0.15'); ax.text(x, y, s, fontsize=6.8, zorder=10, **kw)
def flake(x, y, r=1.3, c='#6C8EBF', lw=0.7):
    for a in (0, 60, 120):
        t = np.deg2rad(a); ax.plot([x - r * np.cos(t), x + r * np.cos(t)], [y - r * np.sin(t), y + r * np.sin(t)], color=c, lw=lw, zorder=6)
def drop(x, y, s=0.8):
    ax.add_patch(Polygon([[x, y + 2.2 * s], [x - 0.9 * s, y], [x + 0.9 * s, y]], fc=RA, ec='none', zorder=6)); ax.add_patch(Ellipse((x, y), 1.8 * s, 1.7 * s, fc=RA, ec='none', zorder=6))
# terrain: rock and glacier
ax.add_patch(Polygon([[0, 0], [0, 60], [2, 54], [2, 43], [12, 39], [28, 31], [44, 24], [60, 20], [72, 21], [86, 15], [100, 12], [100, 0]], fc=RK, ec='none', zorder=1))
surf = np.array([[2, 54], [14, 50], [30, 42], [46, 34], [60, 27], [72, 21]])
bed = np.array([[72, 21], [60, 20], [44, 24], [28, 31], [12, 39], [2, 43]])
ax.add_patch(Polygon(np.vstack([surf, bed]), fc=IC, ec='0.45', lw=0.6, zorder=2))
# continuous snow at top, patchy snow lower down
top = np.array([[2, 54], [14, 50], [26, 44], [26, 42.2], [14, 48.2], [2, 52.2]])
ax.add_patch(Polygon(top, fc=SN, ec='0.55', lw=0.5, zorder=3))
for xc, w in [(31, 5), (39, 3.5), (45, 4.5), (53, 2.5)]:
    yc = np.interp(xc, surf[:, 0], surf[:, 1]); ang = -np.degrees(np.arctan(0.5))
    ax.add_patch(Ellipse((xc, yc - 0.1), w, 1.6, angle=ang, fc=SN, ec='0.55', lw=0.4, zorder=3))
# sun, cloud and precipitation
ax.add_patch(Circle((90, 72), 4, fc='#F2C14E', ec='none'))
ax.annotate('', xy=(48, 36), xytext=(86, 68), arrowprops=dict(arrowstyle='->', color='#E8A33D', lw=1.2))
ax.annotate('', xy=(58, 52), xytext=(50, 37), arrowprops=dict(arrowstyle='->', color='#E8A33D', lw=1.0, ls='--'))
for cx, cy, r in [(20, 72, 6), (27, 74, 7), (34, 72, 6), (26, 69, 6)]: ax.add_patch(Circle((cx, cy), r, fc='#E6E9EE', ec='none', zorder=4))
for x, y in [(15, 63), (19, 59), (23, 63)]: flake(x, y)
for x, y in [(31, 61), (36, 63), (34, 58)]: drop(x, y)
# 1 wet-bulb thermometer
ax.add_patch(Rectangle((42.2, 62), 1.4, 9, fc='w', ec='0.3', lw=0.7, zorder=6)); ax.add_patch(Circle((42.9, 61.3), 1.6, fc='#C0392B', ec='0.3', lw=0.7, zorder=6))
ax.add_patch(Rectangle((42.6, 62), 0.6, 4.5, fc='#C0392B', ec='none', zorder=7)); drop(42.9, 72.6, 0.6)
num(48, 69, 1); lab(51, 69, 'wet-bulb\nphase', va='center')
lab(51, 63.5, 'T$_{50}$ fixed\nin a variant', va='center', color='0.45', fontsize=5.8) if False else None
# 2 snowfall buffer above the surface
ax.add_patch(Rectangle((8, 56.5), 8, 3.2, fc='w', ec=WB, lw=0.9, ls='--', zorder=6))
for x in (10, 12, 14): flake(x, 58.1, 0.7, lw=0.6)
ax.annotate('', xy=(12, 53.6), xytext=(12, 56.3), arrowprops=dict(arrowstyle='->', color=WB, lw=0.9), zorder=6)
num(4, 64, 2); lab(1, 68.5, 'snowfall\nbuffer', va='center')
# 3 snow-cover fraction
num(36, 45, 3); lab(36, 51, 'snow-cover\nfraction', va='center', ha='center')
# 4 fixed mass grid, column cut from the glacier
cx0, cw = 80, 9
for k in range(8):
    y = 30 + k * 3.2; ax.add_patch(Rectangle((cx0, y), cw, 3.2, fc=IC if k < 3 else (FI if k < 6 else SN), ec='0.35', lw=0.6, zorder=6))
ax.add_patch(Rectangle((cx0 + 5, 30 + 8 * 3.2), 4, 1.0, fc=IC, ec='0.35', lw=0.5, zorder=6)); ax.add_patch(Rectangle((cx0, 30 + 8 * 3.2), 5, 1.0, fc='w', ec='0.35', lw=0.5, zorder=6))
ax.plot([47, cx0], [33.5, 56.6], color='0.55', lw=0.5, ls=':'); ax.plot([47, cx0], [25, 30], color='0.55', lw=0.5, ls=':')
num(94, 52, 4); lab(91, 45.5, 'fixed\nmass grid', va='center', ha='left')
# 5 gauge with wind and undercatch
ax.add_patch(Rectangle((84, 9.5), 2.4, 6.5, fc='0.65', ec='0.3', lw=0.6, zorder=6)); ax.add_patch(Rectangle((83.6, 15.8), 3.2, 0.8, fc='0.45', ec='0.3', lw=0.5, zorder=6))
for y in (19, 21.8): ax.annotate('', xy=(97, y), xytext=(76, y), arrowprops=dict(arrowstyle='->', color='0.5', lw=0.8))
flake(92, 23.5, 0.8)
num(80, 22.5, 5); lab(89, 12, 'undercatch (variant)\n×1.23, ×1.36', va='center', ha='left', color=WB)
# right: COSIPY compensation and open gap
a = fig.add_axes([0.73, 0.60, 0.25, 0.30])
a.barh([1, 0], [0.26, 0.485], xerr=[[0, 0.015], [0, 0.015]], color=['0.3', '#1f4e79'], height=0.55, error_kw=dict(lw=0.7, capsize=2))
a.set_yticks([1, 0]); a.set_yticklabels(['Observed', 'COSIPY']); a.set_xlim(0, 0.6); a.set_xlabel('Albedo before snowfall, Zongo')
a.spines[['top', 'right']].set_visible(False); a.set_title('a  COSIPY compensation', loc='left', fontsize=8, fontweight='bold')
b = fig.add_axes([0.73, 0.13, 0.25, 0.30])
for y, lo, hi, c in [(2, 0.24, 0.46, '0.3'), (1, 0.00, 0.21, '#1f4e79'), (0, 0.05, 0.11, WB)]:
    b.plot([lo, hi], [y, y], color=c, lw=6, solid_capstyle='butt')
b.set_yticks([2, 1, 0]); b.set_yticklabels(['Observed', 'COSIPY', 'TropSEB']); b.set_xlim(0, 0.5); b.set_ylim(-0.6, 2.6)
b.set_xlabel('Albedo rise after snowfall')
b.spines[['top', 'right']].set_visible(False); b.set_title('b  Open gap', loc='left', fontsize=8, fontweight='bold', color='#8B1A1A')
fig.savefig(O + 'fig_tropseb_concept.png', dpi=600); print('ok')
