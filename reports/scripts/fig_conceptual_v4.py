import sys; sys.path.insert(0, __import__("os").path.expandvars('${gia_root}/p2fig'))
from _fig_style import *
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle, Wedge
from matplotlib.colors import ListedColormap, BoundaryNorm
D = __import__("os").path.expandvars('${gia_root}/dz/dasc/'); O = __import__("os").path.expandvars('${gia_root}/p2fig/out/')
C_SW, C_LW, C_TURB, C_MASS, C_ICE, C_ICE2, C_SNOW, C_ROCK = '#E69F00', '#C0392B', '#009E73', '#1F5FAD', '#9CC9E8', '#6FA8D6', '#FFFFFF', '#D9C7A7'
FS = 7.2

def arrow(ax, p0, p1, col, lw=1.4, ls='-', hw=4.5, rad=0.0, z=6):
    a = FancyArrowPatch(p0, p1, arrowstyle=f'-|>,head_width={hw/10},head_length={hw/6}', color=col, lw=lw, ls=ls,
                        connectionstyle=f'arc3,rad={rad}', zorder=z, shrinkA=0, shrinkB=0, mutation_scale=10)
    ax.add_patch(a)

def lab(ax, x, y, s, col='0.15', fs=FS, ha='center', va='center', **kw):
    ax.text(x, y, s, color=col, fontsize=fs, ha=ha, va=va, zorder=9, **kw)

fig = plt.figure(figsize=(W2, 150 * MM))
# ------------------------------------------------------------------ (a) one response unit, processes
ax = fig.add_axes([0.0, 0.33, 0.63, 0.64]); ax.set_xlim(0, 100); ax.set_ylim(0, 70); ax.axis('off')
x = np.linspace(6, 76, 300)
surf = 52 - 0.52 * (x - 6) + 3 * np.sin(np.pi * (x - 6) / 70)
thick = 11 * np.sin(np.pi * (x - 6) / 70) ** 0.6
bed = surf - thick
def ys(xx): return float(np.interp(xx, x, surf))
def yb(xx): return float(np.interp(xx, x, bed))
rock = [(0, 0), (0, 56), (3, 58), (6, surf[0])] + list(zip(x, bed)) + [(76, surf[-1]), (82, 12), (100, 6), (100, 0)]
ax.add_patch(Polygon(rock, closed=True, fc=C_ROCK, ec='0.45', lw=0.6, zorder=1))
ax.add_patch(Polygon(list(zip(x, surf)) + list(zip(x[::-1], bed[::-1])), closed=True, fc=C_ICE, ec=C_ICE2, lw=0.8, zorder=2))
m = x < 36
ax.add_patch(Polygon(list(zip(x[m], surf[m])) + list(zip(x[m][::-1], surf[m][::-1] - 1.6)), closed=True, fc=C_SNOW, ec='0.55', lw=0.5, zorder=3))
for x0, w in [(38, 2.6), (42.5, 1.9), (46.5, 1.3)]:
    mm = (x >= x0) & (x <= x0 + w)
    ax.add_patch(Polygon(list(zip(x[mm], surf[mm] + 0.05)) + list(zip(x[mm][::-1], surf[mm][::-1] - 1.0)), closed=True, fc=C_SNOW, ec='0.55', lw=0.5, zorder=3))
lab(ax, 20, ys(20) + 2.6, 'snow', fs=6.8, col='0.3', style='italic', rotation=-26)
lab(ax, 43, ys(43) + 2.9, 'thin, patchy snow', fs=6.8, col='0.3', style='italic', rotation=-29)
lab(ax, 63, ys(63) + 2.6, 'bare ice', fs=6.8, col='0.3', style='italic', rotation=-30)
# sun and shortwave
sx, sy = 22, 64
ax.add_patch(Circle((sx, sy), 3.0, fc='#F6C445', ec=C_SW, lw=1, zorder=5))
for a in np.linspace(0, 2 * np.pi, 9)[:-1]:
    ax.plot([sx + 3.8 * np.cos(a), sx + 5.0 * np.cos(a)], [sy + 3.8 * np.sin(a), sy + 5.0 * np.sin(a)], color=C_SW, lw=0.9, zorder=5)
arrow(ax, (sx + 1.5, sy - 5.2), (28.5, ys(28.5) + 0.6), C_SW, lw=1.6)
arrow(ax, (30.5, ys(30.5) + 0.6), (37, 57.5), C_SW, lw=1.2, ls=(0, (3, 2)))
lab(ax, 22.6, 52.0, 'SW↓', C_SW, fs=7.5, fontweight='bold', ha='right')
lab(ax, 38.5, 59.3, 'α SW↓', C_SW, fs=7.5, fontweight='bold')
# turbulent fluxes, sublimation
ax.annotate('', xy=(11, ys(11) + 0.6), xytext=(11, ys(11) + 7.5), arrowprops=dict(arrowstyle='<|-|>', color=C_TURB, lw=1.3, mutation_scale=9), zorder=6)
lab(ax, 12.6, ys(11) + 6.5, 'H, LE', C_TURB, fs=7.5, fontweight='bold', ha='left')
arrow(ax, (33.5, ys(33.5) - 0.2), (33.5, ys(33.5) + 7.5), '#7B4FA0', lw=1.1, ls=(0, (2, 1.5)))
lab(ax, 34.5, ys(33.5) + 7.2, 'sublimation', '#7B4FA0', fs=6.6, ha='left')
# cloud and precipitation
for cx, cy, w, h in [(64, 63.5, 16, 7), (70, 65, 12, 7), (58, 63, 10, 5.5), (68, 61.5, 16, 5)]:
    ax.add_patch(Ellipse((cx, cy), w, h, fc='#E6E9EE', ec='0.6', lw=0.5, zorder=5))
ax.scatter([55, 58, 61, 57], [56.5, 53.5, 57, 50.5], marker='*', s=26, color='#5B7FA6', zorder=6, linewidths=0)
for px, py in [(65, 55.5), (68, 52.5), (71, 56), (67, 49.5)]:
    ax.add_patch(Ellipse((px, py), 0.8, 1.8, fc=C_MASS, ec='none', zorder=6))
lab(ax, 62.5, 45.2, 'snow or rain', C_MASS, fs=6.8)
# longwave
arrow(ax, (75, 59), (72, ys(72) + 0.6), C_LW, lw=1.4)
lab(ax, 77.5, 50, 'LW↓', C_LW, fs=7.5, fontweight='bold', ha='left')
arrow(ax, (56, ys(56) + 0.6), (54, 40.0), C_LW, lw=1.2)
lab(ax, 51.5, 41.5, 'εσT$_s^4$', C_LW, fs=7.2, fontweight='bold', ha='right')
# meltwater and runoff
xs = np.linspace(52, 75, 40)
ax.plot(xs, np.interp(xs, x, bed) + 0.9, color=C_MASS, lw=1.6, zorder=6)
arrow(ax, (75.5, yb(75.5) + 0.9), (90, 8.7), C_MASS, lw=1.8)
lab(ax, 91, 12.5, 'runoff', C_MASS, fs=7.2, fontweight='bold', ha='left')
# labels on the rock
lab(ax, 63, 6.5, 'surface energy balance\nalbedo from snow age and depth', '0.15', fs=7.0, fontweight='bold')
ax.plot([63, 61], [9.6, ys(61) - 0.4], color='0.35', lw=0.5, zorder=8)
lab(ax, 38, 14.5, 'less snow → lower α → more melt', C_LW, fs=6.6, style='italic')
arrow(ax, (40, 16.5), (43.5, ys(43.5) - 1.2), C_LW, lw=1.0, ls=(0, (3, 2)), rad=0.25)
# column inset on the rock
cx0, cx1, cy0, cy1 = 4, 13, 4, 36
ax.add_patch(Rectangle((14.6, ys(15.1) - 3.2), 1.0, 3.2, fc='none', ec='0.3', lw=0.6, zorder=7))
ax.plot([14.6, cx1], [ys(15.1) - 3.2, cy1], color='0.5', lw=0.5, ls=(0, (2, 2)), zorder=4)
layers = [(1.8, C_SNOW), (1.8, C_SNOW), (1.8, C_SNOW), (4, '#DCE9F3'), (5, '#BBD7EC'), (17.6, C_ICE)]
yy = cy1
for h, c_ in layers:
    ax.add_patch(Rectangle((cx0, yy - h), cx1 - cx0, h, fc=c_, ec='0.55', lw=0.4, zorder=6)); yy -= h
lab(ax, cx0, cy1 + 2.3, 'column', '0.15', fs=7.0, fontweight='bold', ha='left')
lab(ax, cx1 + 1.0, cy1 - 2.7, 'snow, firn and ice layers', '0.25', fs=6.2, ha='left')
lab(ax, cx1 + 1.0, cy1 - 7.4, 'firn', '0.25', fs=6.2, ha='left')
lab(ax, cx1 + 1.0, 12, 'ice', '0.25', fs=6.2, ha='left')
arrow(ax, (cx0 + 2.3, cy1 - 0.8), (cx0 + 2.3, cy1 - 11), C_MASS, lw=1.0)
arrow(ax, (cx1 - 2.3, cy1 - 12), (cx1 - 2.3, cy0 + 3), '0.25', lw=1.0)
lab(ax, cx1 + 1.0, cy1 - 13.5, 'percolation, refreezing', C_MASS, fs=6.0, ha='left')
lab(ax, cx1 + 1.0, 7.0, 'conduction', '0.25', fs=6.0, ha='left')
panel(ax, 'a', x=0.0, y=0.98); lab(ax, 3.5, 70.5, 'Energy and mass balance of one response unit, every hour', '0.1', fs=8.3, ha='left', fontweight='bold')

# ------------------------------------------------------------------ (b) response units on a real glacier
code = 'AG'
c = pd.read_csv(D + f'M1_cells_{code}.csv'); o = pd.read_csv(D + f'M1_outline_mask_{code}.csv')
g = pd.read_csv(__import__("os").path.expandvars('${gia_root}/p1map/study 1_csv/benchmark_v8/results/export_v1/map_glaciers.csv')).set_index('code').loc[code]
c['band'] = (c.z // 50) * 50
sec = ((c.aspect + 45) % 360 // 90).astype(int)  # 0 N, 1 E, 2 S, 3 W
asp = 1 / np.cos(np.deg2rad(c.lat.mean()))
bx = fig.add_axes([0.655, 0.62, 0.17, 0.33]); cxa = fig.add_axes([0.825, 0.62, 0.17, 0.33])
bands = np.sort(c.band.unique())
cm = plt.get_cmap('Blues_r', len(bands) + 4); cm = ListedColormap(cm(np.arange(2, len(bands) + 2)))
nb = BoundaryNorm(np.append(bands, bands[-1] + 50), cm.N)
bx.scatter(c.lon, c.lat, c=c.band, cmap=cm, norm=nb, s=2.4, marker='s', linewidths=0)
SC = ['#4C72B0', '#DD8452', '#C44E52', '#55A868']
cxa.scatter(c.lon, c.lat, c=[SC[k] for k in sec], s=2.4, marker='s', linewidths=0)
for a_ in (bx, cxa):
    for _, r in o.iterrows(): a_.plot([r.lon1, r.lon2], [r.lat1, r.lat2], color='0.15', lw=0.4)
    a_.plot(g.aws_lon, g.aws_lat, '^', ms=5, color='#E41A1C', mec='k', mew=0.4, zorder=5)
    a_.set_aspect(asp); a_.set_xticks([]); a_.set_yticks([]); [s.set_visible(False) for s in a_.spines.values()]
bx.set_title(f'{len(bands)} bands of 50 m\n{int(bands[0])}–{int(bands[-1]) + 50} m', fontsize=6.8)
cxa.set_title('four aspects', fontsize=6.8)
for k, (nm, col) in enumerate(zip(['N', 'E', 'S', 'W'], SC)):
    cxa.text(0.45 + 0.14 * k, -0.04, nm, transform=cxa.transAxes, fontsize=6.8, color=col, fontweight='bold', ha='center', va='top')
ax_b = fig.add_axes([0.64, 0.33, 0.36, 0.64]); ax_b.set_xlim(0, 100); ax_b.set_ylim(0, 100); ax_b.axis('off'); ax_b.patch.set_alpha(0)
panel(ax_b, 'b', x=0.03, y=0.98)
lab(ax_b, 9, 101.3, f'Response units at {GLACIER[code]}', '0.1', fs=8.3, ha='left', fontweight='bold')
# unit columns
xs0 = 12; n = 7
for k in range(n):
    xx0 = xs0 + k * 11
    yy = 30
    for h, cc in [(2.5, C_SNOW), (4, '#DCE9F3'), (12, C_ICE)][::-1]:
        ax_b.add_patch(Rectangle((xx0, yy), 7, h, fc=cc, ec='0.55', lw=0.4)); yy += h
lab(ax_b, 12 + 3.5 + 3 * 11, 25.5, f'{c.hru_id.nunique()} units = {c.hru_id.nunique()} columns of panel a', '0.15', fs=6.8)
lab(ax_b, 50, 15.0, 'hourly station forcing, lapse rates to each unit\nunit SMB × unit area → glacier-wide SMB', '0.3', fs=6.6)
ax_b.plot([47], [6.5], '^', ms=5, color='#E41A1C', mec='k', mew=0.4); lab(ax_b, 50, 6.5, 'weather station', '0.3', fs=6.6, ha='left')
arrow(ax_b, (50, 58.5), (50, 51.5), '0.4', lw=1.1)

# ------------------------------------------------------------------ (c) teacher and students
axc = fig.add_axes([0.0, 0.0, 1.0, 0.31]); axc.set_xlim(0, 200); axc.set_ylim(0, 60); axc.axis('off')
panel(axc, 'c', x=0.0, y=0.97); lab(axc, 7, 58.5, 'Learning experiments', '0.1', fs=8.3, ha='left', fontweight='bold')
def box(x0, y0, w, h, title, body, fc, ec):
    axc.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle='round,pad=0.6,rounding_size=2.5', fc=fc, ec=ec, lw=0.9))
    lab(axc, x0 + w / 2, y0 + h - 5.5, title, '0.1', fs=7.6, fontweight='bold')
    lab(axc, x0 + w / 2, y0 + (h - 9) / 2, body, '0.25', fs=6.6)
box(3, 10, 52, 40, 'Teacher, COSIPY', 'hourly, full station forcing\n84 GLUE parameter sets\nresponse units as in b\ncontrol and +2 °C', '#EEF3F8', '0.45')
box(118, 10, 52, 40, 'Students', 'inputs: daily T and P only\nsimplified energy balance\nwith and without KD\nLSTM, dense network', '#EEF6EE', '0.45')
box(180, 16, 17, 28, '+2 °C', 'ΔSMB\nagainst\nteacher', '#FBF3E6', '0.45')
arrow(axc, (58.5, 38), (114.5, 38), '0.2', lw=1.6)
lab(axc, 86.5, 42, 'annual SMB (structured students)', '0.2', fs=6.8)
arrow(axc, (58.5, 28), (114.5, 28), '#E69F00', lw=1.6, ls=(0, (4, 2)))
lab(axc, 86.5, 32.5, 'daily SMB (networks and KD)', '#B07A00', fs=6.8)
lab(axc, 86.5, 24.2, '+ albedo, snow cover (KD)', '#B07A00', fs=6.8)
lab(axc, 86.5, 15, 'degree-day and PDD: calibrated on observations', '0.35', fs=6.4, style='italic')
arrow(axc, (173.5, 30), (179.0, 30), '0.2', lw=1.4)
# simple icons: thermometer and drop on the student box
tx, ty = 124, 45
axc.add_patch(FancyBboxPatch((tx - 0.8, ty - 3.5), 1.6, 7, boxstyle='round,pad=0.2,rounding_size=0.8', fc='w', ec='0.3', lw=0.6))
axc.add_patch(Circle((tx, ty - 4.2), 1.5, fc=C_LW, ec='0.3', lw=0.6))
axc.add_patch(Ellipse((165, 44.5), 2.6, 3.8, fc=C_MASS, ec='none'))
fig.savefig(O + 'fig_conceptual_model.png', dpi=600); plt.close(fig); print('ok')
