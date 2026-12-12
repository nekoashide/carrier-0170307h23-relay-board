import json, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Patch
from design import *
from drc import pad_geom, seg_geom
rf = sys.argv[1] if len(sys.argv) > 1 else 'routes.json'
out = sys.argv[2] if len(sys.argv) > 2 else 'out/layout_xray.png'
routes = json.load(open(rf))
fig, ax = plt.subplots(figsize=(10.6, 15.4), dpi=150)
ax.add_patch(Rectangle((0, 0), W, H, fc='#f4f1ea', ec='#333', lw=1.2))
def poly(g, **kw):
    xs, ys = g.exterior.xy; ax.fill(xs, ys, **kw)
CB_HV, CB_LV, CF_LV = '#c62828', '#2f6fb5', '#2e9a63'; CF_HV = '#e07a1f'
for net, r in routes.items():
    for s in r['segs']:
        if s['layer'] == 'B': poly(seg_geom(s), fc=CB_HV if net in HV else CB_LV, alpha=0.85, lw=0, zorder=2)
for net, r in routes.items():
    for s in r['segs']:
        if s['layer'] == 'F': poly(seg_geom(s), fc=CF_HV if net in HV else CF_LV, alpha=0.85, lw=0, zorder=3)
    for v in r['vias']: ax.add_patch(Circle((v['x'], v['y']), VIA_D / 2, fc='#555', ec='w', lw=0.4, zorder=5))
G_ = '#8a8a8a'
for c in COMPS:
    if 'rect' in c:
        x0, y0, x1, y1 = c['rect']; ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='none', ec=G_, lw=0.6, zorder=4))
    elif 'circle' in c:
        x, y, r = c['circle']; ax.add_patch(Circle((x, y), r, fc='none', ec=G_, lw=0.6, zorder=4))
    elif 'line' in c:
        x0, y0, x1, y1 = c['line']; ax.add_patch(Circle((x0, y0), 1.3, fc='none', ec=G_, lw=0.6, zorder=4)); ax.plot([x0, x1], [y0, y1], c=G_, lw=0.6, zorder=4)
    elif 'ends' in c:
        xa, ya, xb, yb = c['ends']; ax.plot([xa, xb], [ya, yb], c=G_, lw=2.2, zorder=4, alpha=0.5)
    lx, ly = c['label']; ax.text(lx, ly, c['ref'], color='#444', fontsize=3.8, ha='center', va='center', zorder=9)
for (sx0, sy0, sx1, sy1, sw) in SLOTS:
    ax.plot([sx0, sx1], [sy0, sy1], c='white', lw=sw * 4.1, solid_capstyle='round', zorder=6)
    ax.plot([sx0, sx1], [sy0, sy1], c='#333', lw=0.4, zorder=7)
for p in PADS:
    poly(pad_geom(p), fc='#ffb74d' if p['hv'] else '#d9c36a', ec='#333', lw=0.35, zorder=6)
    ax.add_patch(Circle((p['x'], p['y']), p['drill'] / 2, fc='white', ec='#333', lw=0.3, zorder=7))
    if p['net'] and p['ref'] not in ('TB2',):
        ax.text(p['x'], p['y'] + p['sy'] / 2 + 0.2, p['net'], color='#111', fontsize=2.9, ha='center', va='top', zorder=8)
for hx, hy in HOLES: ax.add_patch(Circle((hx, hy), HOLE_D / 2, fc='white', ec='#333', lw=0.8, zorder=6))
for hx, hy, hd in PINHOLES: ax.add_patch(Circle((hx, hy), hd / 2, fc='white', ec='#333', lw=0.6, zorder=6))
ax.legend(handles=[Patch(fc=CB_HV, label='line voltage, solder side'), Patch(fc=CF_HV, label='line voltage, component side'), Patch(fc=CB_LV, label='24 V, solder side'),
                   Patch(fc=CF_LV, label='24 V, component side'), Patch(fc='#ffb74d', ec='#333', label='line-voltage pad'),
                   Patch(fc='#d9c36a', ec='#333', label='24 V pad')],
          loc='upper center', bbox_to_anchor=(0.5, -0.005), ncol=3, fontsize=8, frameon=False)
ax.set_title('Rev D relay board, both copper layers seen from the component side  (94.5 x 146.0 mm, 2 oz copper)', fontsize=10.5, pad=8)
ax.set_xlim(-1.5, W + 1.5); ax.set_ylim(H + 1.5, -1.5); ax.set_aspect('equal'); ax.axis('off')
fig.savefig(out, bbox_inches='tight', pad_inches=0.12)
