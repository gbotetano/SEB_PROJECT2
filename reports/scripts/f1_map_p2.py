import sys; sys.path.insert(0, sys.argv[1])
from _fig_style import *
import json, glob, numpy as np, pandas as pd, matplotlib.pyplot as plt, rasterio
from rasterio.enums import Resampling
from pyproj import Transformer
from matplotlib.patches import Polygon, Rectangle
from matplotlib.colors import LightSource, LinearSegmentedColormap, Normalize
import matplotlib.patheffects as pe
from matplotlib.lines import Line2D
P = Path(sys.argv[1]); X = R / 'export_v1'; RS = X / 'map_rasters'
G = pd.read_csv(X / 'map_glaciers.csv').set_index('code')
H = pd.read_csv(X / 'map_hypsometry_50m.csv'); C = pd.read_csv(X / 'map_forcing_climatology_monthly.csv')
OUTL = {f['properties']['code']: f['geometry'] for f in json.load(open(X / 'map_recent_outlines.geojson'))['features']}
CTRY = json.load(open(P / 'basemap' / 'ne_50m_admin_0_countries.geojson'))['features']
ORDER = ['ANT', 'AG', 'SG', 'YAN', 'QQG', 'QIC', 'ZON']; NUM = {c: i + 1 for i, c in enumerate(ORDER)}
INK, OCEAN, OUTC = '0.1', '#E4E9ED', '#FFD23F'
GC = {'ANT': '#0000FF', 'AG': '#228833', 'SG': '#EE7733', 'YAN': '#000000', 'QQG': '#CCBB44', 'QIC': '#CC3311', 'ZON': '#7F5539'}
def rc(c): return GC[c]
AWSC = '#E41A1C'
HALO = [pe.withStroke(linewidth=2.2, foreground='k')]
def polys(geom):
    cs = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    for p in cs: yield np.array(p[0])[:, :2]
FH = 130 * MM
fig = plt.figure(figsize=(W2, FH))
# ---------- a: regional map ----------
LON, LAT = (-81.2, -66.6), (-17.6, 1.2)
ax = fig.add_axes([0.0, 0.30, 0.34, 0.65])
with rasterio.open(RS / 'etopo2022_15s_andes_elevation.tif') as r:
    f = 4; z = r.read(1, out_shape=(r.height // f, r.width // f), resampling=Resampling.average).astype(float); b = r.bounds
ls = LightSource(azdeg=315, altdeg=40)
TOPO = LinearSegmentedColormap.from_list('topo', [(0, '#9DBE8C'), (0.2, '#D9D3A0'), (0.45, '#C9A77A'), (0.7, '#9C7B5B'), (0.85, '#C8C0B8'), (1, '#FFFFFF')])
zl = np.clip(np.where(z > 0, z, 0), 0, 6000)
img = ls.shade(zl, cmap=TOPO, norm=Normalize(0, 6000), blend_mode='soft', vert_exag=4, dx=463 * f, dy=463 * f)[..., :3]
land = z > 0
oc = np.array([int(OCEAN[i:i + 2], 16) / 255 for i in (1, 3, 5)])
img[~land] = oc
ax.imshow(img, extent=[b.left, b.right, b.bottom, b.top], origin='upper', interpolation='bilinear', zorder=0)
for fe in CTRY:
    for xy in polys(fe['geometry']): ax.add_patch(Polygon(xy, closed=True, fill=False, ec='w', lw=0.5, zorder=2))
for nm, x, y in [('ECUADOR', -78.9, -2.6), ('PERU', -75.2, -6.9), ('BOLIVIA', -66.9, -14.4), ('COLOMBIA', -76.0, 0.75), ('BRAZIL', -69.2, -7.6), ('CHILE', -69.4, -17.3)]:
    ax.text(x, y, nm, fontsize=7, color='0.15', ha='center', zorder=3, style='italic')
lab = {'ANT': (1.3, 0.4), 'AG': (-1.5, 0.8), 'SG': (-1.5, -0.8), 'YAN': (-1.5, 0.0), 'QQG': (-1.3, 0.9), 'QIC': (1.2, -0.8), 'ZON': (1.3, 0.0)}
for c in ORDER:
    g = G.loc[c]; ax.plot(g.rgi7_cenlon, g.rgi7_cenlat, 'o', ms=9, color=rc(c), mec='k', mew=0.8, zorder=5)
    dx, dy = lab[c]; x1, y1 = g.rgi7_cenlon + dx, g.rgi7_cenlat + dy
    ax.plot([g.rgi7_cenlon, x1], [g.rgi7_cenlat, y1], color=INK, lw=0.4, zorder=4)
    ax.text(x1, y1, str(NUM[c]), fontsize=10, fontweight='bold', color='k', ha='center', va='center', zorder=6,
            bbox=dict(boxstyle='square,pad=0.2', fc='w', ec='k', lw=0.5))
ax.plot([LON[0], LON[1]], [-4.5, -4.5], ls=(0, (4, 2.5)), color='k', lw=1.0, zorder=4)
ax.text(-80.9, -4.1, 'Inner tropics', fontsize=8, fontweight='bold', va='bottom', zorder=6, path_effects=[pe.withStroke(linewidth=2, foreground='w')])
ax.text(-80.9, -4.9, 'Outer tropics', fontsize=8, fontweight='bold', va='top', zorder=6, path_effects=[pe.withStroke(linewidth=2, foreground='w')])
ax.set_xlim(*LON); ax.set_ylim(*LAT); ax.set_aspect(1 / np.cos(np.deg2rad(-8)))
for s in ax.spines.values(): s.set_visible(True); s.set_linewidth(0.5)
ax.set_xticks([-80, -75, -70]); ax.set_xticklabels(['80°W', '75°W', '70°W']); ax.tick_params(labelsize=8)
ax.set_yticks([0, -5, -10, -15]); ax.set_yticklabels(['0°', '5°S', '10°S', '15°S'], fontsize=8)
ax.tick_params(top=True, right=False, labeltop=True, labelbottom=False, length=2)
ax.grid(True, ls=(0, (2, 2)), lw=0.25, color='0.4', alpha=0.6, zorder=1)
lat0 = -16.7; d = 200 / (111.32 * np.cos(np.deg2rad(lat0)))
ax.add_patch(Rectangle((-80.9, lat0 - 0.35), d, 0.22, fc='k', ec='k', lw=0.3, zorder=6))
ax.text(-80.9 + d / 2, lat0 + 0.05, '200 km', fontsize=8, ha='center', va='bottom', zorder=6)
panel(ax, 'a', x=-0.03, y=1.07)
loc = ax.inset_axes([0.64, 0.70, 0.35, 0.29]); loc.set_facecolor(OCEAN)
for fe in CTRY:
    for xy in polys(fe['geometry']): loc.add_patch(Polygon(xy, closed=True, fc='0.75', ec='w', lw=0.15))
loc.add_patch(Rectangle((LON[0], LAT[0]), LON[1] - LON[0], LAT[1] - LAT[0], fill=False, ec='#C0392B', lw=0.7))
loc.set_xlim(-83, -33); loc.set_ylim(-57, 14); loc.set_aspect('equal'); loc.set_xticks([]); loc.set_yticks([])
for s in loc.spines.values(): s.set_visible(True); s.set_linewidth(0.4)
# ---------- b: glacier tiles on Sentinel-2 ----------
x0, w, gap = 0.375, 0.148, 0.008
hgt = w * W2 / FH; ytop = 0.955 - hgt - 0.025
for k, c in enumerate(ORDER):
    g = G.loc[c]; col, row = k % 4, k // 4
    a = fig.add_axes([x0 + col * (w + gap), ytop - row * (hgt + 0.05), w, hgt])
    f = glob.glob(str(RS / f's2_l2a_truecolor_{c}_*.tif'))[0]
    with rasterio.open(f) as r:
        rgb = np.moveaxis(r.read([1, 2, 3]), 0, -1).astype(float) / 255; bb = r.bounds; crs = r.crs
    gray = rgb.mean(-1, keepdims=True); rgb = np.clip(0.75 * rgb + 0.25 * gray, 0, 1)   # desaturate 25 %
    cx, cy = (bb.left + bb.right) / 2, (bb.bottom + bb.top) / 2; hw = min(bb.right - bb.left, bb.top - bb.bottom) / 2
    a.imshow(rgb, extent=[(bb.left - cx) / 1e3, (bb.right - cx) / 1e3, (bb.bottom - cy) / 1e3, (bb.top - cy) / 1e3], origin='upper', interpolation='bilinear')
    T = Transformer.from_crs('EPSG:4326', crs, always_xy=True)
    for xy in polys(OUTL[c]):
        ex, ey = T.transform(xy[:, 0], xy[:, 1]); a.add_patch(Polygon(np.c_[(np.array(ex) - cx) / 1e3, (np.array(ey) - cy) / 1e3], closed=True, fill=False, ec=OUTC, lw=1.1, path_effects=HALO, zorder=4))
    axw, ayw = T.transform(g.aws_lon, g.aws_lat); px, py = (axw - cx) / 1e3, (ayw - cy) / 1e3
    L = hw / 1e3
    if abs(px) < L * 0.97 and abs(py) < L * 0.97:
        a.plot(px, py, '^', ms=9, color=AWSC, mec='w', mew=1.0, zorder=5)
    else:                                  # AWS outside the tile: arrow on the edge pointing to it
        s = 0.88 * L / max(abs(px), abs(py)); a.annotate('', xy=(px * s, py * s), xytext=(px * s * 0.78, py * s * 0.78),
            arrowprops=dict(arrowstyle='-|>', color=AWSC, lw=1.2, mutation_scale=9), zorder=5)
        a.plot(px * s, py * s, '^', ms=9, color=AWSC, mec='w', mew=1.0, zorder=6)
    a.set_xlim(-L, L); a.set_ylim(-L, L); a.set_aspect('equal'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_visible(True); sp.set_linewidth(0.4)
    a.add_patch(Rectangle((-L * 0.95, -L * 0.95), 1.25, L * 0.27, fc='w', ec='none', alpha=0.85, zorder=6))
    a.add_patch(Rectangle((-L * 0.95 + 0.125, -L * 0.88), 1, L * 0.035, fc='k', ec='none', zorder=7))
    a.text(-L * 0.95 + 0.625, -L * 0.82, '1 km', color='k', fontsize=8, ha='center', va='bottom', zorder=7)
    a.text(L * 0.93, L * 0.93, f.split('_')[-1][:-4], fontsize=6.2, ha='right', va='top', zorder=8, bbox=dict(fc='w', ec='none', pad=0.6, alpha=0.85))
    a.set_title(f'    {NUM[c]}  {GLACIER[c]}', fontsize=8.5, loc='left', pad=2, fontweight='bold'); a.plot(0.035, 1.055, 'o', ms=7, color=rc(c), mec='k', mew=0.6, transform=a.transAxes, clip_on=False)
    if k == 0: panel(a, 'b', x=-0.05, y=1.07)
# legend (8th slot)
lg = fig.add_axes([x0 + 3 * (w + gap), ytop - (hgt + 0.05), w, hgt]); lg.axis('off'); lg.set_xlim(0, 1); lg.set_ylim(0, 1)
from matplotlib.lines import Line2D
hh = [Line2D([], [], ls='none', marker='^', ms=9, color=AWSC, mec='w', label='Weather station'),
      Line2D([], [], color=OUTC, lw=1.4, path_effects=HALO, label='Glacier outline'),
      Line2D([], [], color='k', lw=1.0, ls=(0, (4, 2.5)), label='Inner / outer tropics')]
lg.legend(handles=hh, loc='center left', fontsize=8, handletextpad=0.5, labelspacing=1.0, borderaxespad=0)
cax = lg.inset_axes([0.05, 0.08, 0.8, 0.07])
cb = plt.colorbar(plt.cm.ScalarMappable(norm=Normalize(0, 6000), cmap=TOPO), cax=cax, orientation='horizontal', ticks=[0, 2000, 4000, 6000])
cb.ax.tick_params(labelsize=7, length=2); cb.outline.set_linewidth(0.4); cb.set_label('Elevation (m a.s.l.)', fontsize=7.5)
# ---------- d: climographs ----------
mon = np.arange(1, 13); pmax = (C.P_total_mm + C.P_sd_interannual_mm).max() * 1.05
tmin, tmax = C.T_mean_C.min() - 1.5, C.T_mean_C.max() + 1.5
for k, c in enumerate(ORDER):
    col, row = k % 4, k // 4
    bx = fig.add_axes([0.05 + k * 0.136, 0.055, 0.1, 0.17]); cc = C[C.code == c].sort_values('month')
    bx.bar(mon, cc.P_total_mm, width=0.75, color='#9FB3C8', lw=0, zorder=2)
    bx.errorbar(mon, cc.P_total_mm, yerr=cc.P_sd_interannual_mm, fmt='none', ecolor='0.4', elinewidth=0.4, capsize=0, zorder=3)
    bx.set_ylim(0, pmax); bx.set_xlim(0.4, 12.6); bx.tick_params(labelsize=7.5); bx.set_xticks([1, 4, 7, 10]); bx.set_xticklabels(['Jan', 'Apr', 'Jul', 'Oct'], fontsize=5.8)
    tx = bx.twinx(); tx.plot(mon, cc.T_mean_C, color='#3A3A3A', lw=1.0, marker='o', ms=1.8, zorder=4); tx.set_ylim(tmin, tmax)
    tx.spines['top'].set_visible(False); tx.spines['left'].set_visible(False)
    lastc = k == 6
    tx.spines['right'].set_visible(lastc); tx.tick_params(colors='#3A3A3A', length=2 if lastc else 0, labelsize=7.5)
    if lastc: tx.spines['right'].set_color('#3A3A3A')
    bx.text(0.5, -0.30, f'{int(cc.first_year.iloc[0])}–{int(cc.last_year.iloc[0])}', transform=bx.transAxes, ha='center', va='top', fontsize=6.6, color='0.3')
    bx.set_title(f'    {NUM[c]} {GLACIER[c]}', fontsize=7.3, loc='left', pad=2, fontweight='bold'); bx.plot(0.04, 1.075, 'o', ms=6, color=rc(c), mec='k', mew=0.6, transform=bx.transAxes, clip_on=False)
    last = k == 6
    if k: bx.set_yticklabels([])
    else: bx.set_ylabel('P (mm month$^{-1}$)', labelpad=1, fontsize=8)
    if k == 0: panel(bx, 'c', x=-0.38, y=1.06)
    if not last: tx.set_yticklabels([])
    else: tx.set_ylabel('T (°C)', color='#3A3A3A', labelpad=1, fontsize=8)
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color='#9FB3C8', label='Monthly precipitation'), Line2D([], [], color='0.4', lw=0.6, label='± interannual standard deviation'),
                    Line2D([], [], color='#3A3A3A', lw=1.0, marker='o', ms=2, label='Monthly air temperature')],
           loc='lower center', bbox_to_anchor=(0.5, -0.045), ncol=3, fontsize=7.3, handlelength=1.4)
fig.savefig(__import__("os").path.expandvars('${gia_root}/p2fig/out/p1_fig1_map_p2colors.png')); print('saved')
