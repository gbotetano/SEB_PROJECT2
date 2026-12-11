"""Shared style for report-1 figures (Okabe-Ito, 8 pt sans, no top/right spines, PNG 300 dpi)."""
import matplotlib as mpl
from pathlib import Path

R = Path(__file__).resolve().parent / 'study 1_csv' / 'benchmark_v8' / 'results'
OUT = Path(__file__).resolve().parent / 'figs'
OUT.mkdir(exist_ok=True)

MM = 1 / 25.4
W2, W1 = 183 * MM, 89 * MM          # Nature double / single column (Copernicus ~170 / 83 mm)
mpl.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica', 'Liberation Sans', 'DejaVu Sans'],
    'font.size': 8, 'axes.titlesize': 8.5, 'axes.labelsize': 8.5,
    'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'legend.fontsize': 7.5,
    'axes.titleweight': 'normal', 'axes.titlelocation': 'left',
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.linewidth': 0.5, 'xtick.major.width': 0.5, 'ytick.major.width': 0.5,
    'xtick.major.size': 2.5, 'ytick.major.size': 2.5,
    'xtick.direction': 'out', 'ytick.direction': 'out',
    'lines.linewidth': 1.0, 'lines.markersize': 3.5, 'lines.markeredgewidth': 0.4,
    'patch.linewidth': 0.4, 'hatch.linewidth': 0.4,
    'legend.frameon': False, 'legend.handletextpad': 0.4, 'legend.columnspacing': 1.0,
    'savefig.dpi': 600, 'savefig.bbox': 'tight', 'savefig.pad_inches': 0.01,
    'pdf.fonttype': 42, 'svg.fonttype': 'none',
})

def panel(ax, letter, x=-0.02, y=1.02, inside=False):
    """Bold lowercase panel label, 8 pt (outside top-left by default)."""
    if inside:
        x, y = 0.02, 0.98
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=10, fontweight='bold',
            ha='left' if inside else 'right', va='top' if inside else 'bottom')

# Model families: colour (Okabe-Ito, order validated for CVD) + marker (secondary encoding)
FAM = {
    'SEB':  dict(label='Energy balance (COSIPY)',          color='#D55E00', marker='o'),
    'ETI':  dict(label='Temperature index + shortwave',    color='#009E73', marker='^'),
    'TI':   dict(label='Temperature index',                color='#0072B2', marker='s'),
    'ML':   dict(label='Machine learning',                 color='#E69F00', marker='D'),
    'ITGG': dict(label='Tropical profile model (ITGG-2.0)', color='#CC79A7', marker='P'),
}
GLACIER = {'AG': 'Artesonraju', 'ZON': 'Zongo', 'SG': 'Shallap', 'ANT': 'Antisana',
           'QQG': 'Quisoquipina', 'QIC': 'Qori Kalis', 'YAN': 'Yanaucsha'}

# ---- Model identities (official names; colour = family, marker/fill = model) ----
# key: internal id -> (label, colour, marker, filled). Labels = authors' own terms (agent check 7-dic); citations go in captions/Table 2:
# ETI Pellicciotti 2005; ETI + sublimation Fuchs 2016; Degree-day Hock 2003 (ODINN TImodel1); PDD Vincent & Thibert 2023; ITGG-2.0 Juen 2007;
# OGGM v1.6 MonthlyTIModel (Maussion 2019); MBM Sjursen 2025; Deep ANN and Lasso Bolibar 2020/2022; COSIPY Sauter 2020
# 7-dic: one distinct hue per model (Gianella: family tones were too similar). Normal-vision OKLab dE >= 15.6 for all pairs;
# CVD separation is not achievable for 10 hues, so marker + direct label are always the secondary encoding.
MODELS = {
    'COSIPY':  ('COSIPY',         '#D55E00', 'o', True),
    'ETI':     ('ETI',            '#009E73', '^', True),
    'ETI_F16': ('ETI-sub',        '#56B4E9', 'v', True),
    'ITGG':    ('ITGG-2.0',       '#CC79A7', 'P', True),
    'TI_H03':  ('Degree-day',     '#0072B2', 's', True),
    'TI_VT23': ('PDD (snow/ice)', '#882255', 'D', True),
    'OGGM':    ('OGGM',           '#1A1A1A', 'X', True),
    'MBM':     ('MBM',            '#E69F00', 'h', True),
    'LASSO':   ('Lasso',          '#2F4F4F', '<', True),
    'ANN':     ('ANN',            '#4B0082', '>', True),
}
PROC = ['COSIPY', 'ETI', 'ETI_F16', 'ITGG', 'TI_H03', 'TI_VT23', 'OGGM']; ML = ['MBM', 'LASSO', 'ANN']
GCOL = {'ANT': '#0000FF', 'AG': '#228833', 'SG': '#EE7733', 'YAN': '#000000', 'QQG': '#CCBB44', 'QIC': '#CC3311', 'ZON': '#7F5539'}
OUT2 = OUT / 'v2'; OUT2.mkdir(exist_ok=True)
def mstyle(key, ms=4):
    lab, c, m, filled = MODELS[key]
    return dict(marker=m, ms=ms, color=c, mfc=c if filled else 'w', mec=c if not filled else 'k', mew=0.8 if not filled else 0.3, label=lab)

# CSV model names (study 1_csv) -> MODELS key
CSVKEY = {'COSIPY': 'COSIPY', 'ETI': 'ETI', 'ETI-F16': 'ETI_F16', 'ITGG-2.0': 'ITGG',
          'TI-ODINN': 'TI_H03', 'TI-V&T23': 'TI_VT23', 'OGGM': 'OGGM', 'MBM': 'MBM',
          'Lasso': 'LASSO', 'ANN': 'ANN'}
SSP = {'ssp126': ('SSP1-2.6', '#173C66'), 'ssp245': ('SSP2-4.5', '#F79420'), 'ssp585': ('SSP5-8.5', '#951B1E')}

# ---- v3 (7-dic): glaciers as grey numbered markers 1-7, north to south as in Fig. 1 ----
GORDER = ['ANT', 'AG', 'SG', 'YAN', 'QQG', 'QIC', 'ZON']; GNUM = {c: i + 1 for i, c in enumerate(GORDER)}
OUT3 = OUT / 'v3'; OUT3.mkdir(exist_ok=True)
def gmark(ax, x, y, code, size=9, fc='0.82', ec='0.25', fs=6, z=4, **kw):
    """Grey circle with the glacier number (1-7)."""
    ax.scatter([x], [y], s=size ** 2, c=fc, edgecolors=ec, linewidths=0.4, zorder=z, **kw)
    ax.text(x, y, str(GNUM[code]), ha='center', va='center', fontsize=fs, color='k', zorder=z + 0.1, **kw)
def gkey(ax, x=0.0, y=-0.2, fs=6.8, step=None, transform=None):
    """One-line key: 1 Antisana  2 Artesonraju ..."""
    t = transform or ax.transAxes
    s = '   '.join(f'{GNUM[c]} {GLACIER[c]}' for c in GORDER)
    ax.text(x, y, s, transform=t, fontsize=fs, color='0.2', ha='left', va='top')

def ckey(fig, y=0.01, ms=4, fs=7):
    """Colour key for glaciers as a figure legend (dots, no numbers)."""
    from matplotlib.lines import Line2D
    h=[Line2D([],[],marker='o',ls='none',ms=ms,color=GCOL[c],mec='none',label=GLACIER[c]) for c in GORDER]
    fig.legend(handles=h,loc='lower center',bbox_to_anchor=(0.5,y),ncol=7,fontsize=fs,handletextpad=0.2,columnspacing=0.9)
