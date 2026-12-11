import sys; sys.path.insert(0, __import__("os").path.expandvars('${gia_root}/p2fig'))
from _fig_style import *
import matplotlib.pyplot as plt, textwrap
from matplotlib.patches import FancyBboxPatch
O = __import__("os").path.expandvars('${gia_root}/p2fig/out/')
rows = [
 ('Rain–snow phase', 'air temperature', 'wet-bulb temperature, T$_{50}$ = 1.65 °C fitted to 500 observed events', 'lower error at Zongo and Artesonraju, not robust when one year is left out'),
 ('Small snowfall', 'no buffer', 'kept in a buffer until it forms a layer', 'buffer closes to 0 mm (numerical check)'),
 ('Snow and albedo', 'albedo of the surface layer from snow age and depth', 'fraction of the unit covered by snow, observed ice albedo', 'better albedo distance at Zongo and Artesonraju, not better mass balance'),
 ('Layers', 'merged and split as they change', 'fixed grid in mass', 'implementation only, not more realistic'),
 ('Gauge undercatch', 'not part of the model', 'WMO-SPICE factor at Zongo and Antisana, 1.23 and 1.36', 'better at Artesonraju and Antisana, worse at Zongo (0.48 to 0.67)'),
 ('Compensation at Zongo', 'albedo near 0.47 most of the year, accepted annual balance', 'starts near the observed 0.26', 'COSIPY gets the balance with the wrong surface'),
]
gap = ('Albedo after snowfall', 'median rise 0.00–0.21', 'median rise 0.05–0.11', 'observed 0.24–0.46. Open gap. Needs snow mass or surface height on the same days')
fig = plt.figure(figsize=(W2, 125 * MM)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis('off')
X = [1, 20, 46, 72]; W = [18, 25, 25, 27]
heads = ['Process', 'COSIPY (teacher)', 'TropSEB', 'Evaluation against observations']
hc = ['0.92', '#E3ECF6', '#FBE9DA', '#EAF4EA']
for x, w, h, c in zip(X, W, heads, hc):
    ax.add_patch(FancyBboxPatch((x, 91), w, 7, boxstyle='round,pad=0.3,rounding_size=1.2', fc=c, ec='0.5', lw=0.6))
    ax.text(x + w / 2, 94.5, h, ha='center', va='center', fontsize=8, fontweight='bold')
y = 89.5; dy = 12.5
for r in rows + [gap]:
    isgap = r is gap
    if isgap:
        ax.add_patch(FancyBboxPatch((0.6, y - dy + 1.5), 98.8, dy - 1.5, boxstyle='round,pad=0.2,rounding_size=1.2', fc='#FDECEC', ec='#C0392B', lw=1.0))
    for k, (x, w, txt) in enumerate(zip(X, W, r)):
        ax.text(x + (0.6 if k == 0 else w / 2), y - (dy - 1.5) / 2, textwrap.fill(txt, 22 if k == 0 else 34), ha='left' if k == 0 else 'center', va='center', fontsize=7.2 if k else 7.6,
                fontweight='bold' if k == 0 else None, color='#8B1A1A' if isgap and k == 3 else '0.1')
    if not isgap: ax.plot([0.6, 99.4], [y - dy + 1.0, y - dy + 1.0], color='0.85', lw=0.5)
    y -= dy
for x in (X[1] - 0.6, X[2] - 0.6, X[3] - 0.6):
    ax.annotate('', xy=(x + 0.9, 50), xytext=(x - 0.4, 50), arrowprops=dict(arrowstyle='-', color='w'))
fig.savefig(O + 'fig_tropseb_changes.png', dpi=600); plt.close(fig); print('ok')
