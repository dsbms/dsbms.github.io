#!/usr/bin/env python3
"""Generate the two LipidSpace SVGs in the DSBMS palette.

  lipidspace-structural-space.svg  the shared space: one point per lipid, placed by
                                   structural similarity, coloured by category.
  lipidspace-three-lipidomes.svg   the same space three times, one per lipidome —
                                   each lipidome's lipids in colour, every other
                                   lipid ghosted. Coverage gaps read as holes.

Replaces a 116 KB raw Plotly export whose palette and fonts belonged to no part of
the design system.
"""
import pathlib
import itertools
import numpy as np

rng = np.random.default_rng(20240617)

# Validated categorical palette — OKLCH-derived, passes all six checks of the
# dataviz colour formula (lightness band, chroma floor, CVD separation, contrast).
CATS = [
    # key, label, colour, centre, spread(sx,sy), rotation, n
    ("GP", "Glycerophospholipids", "#0090a9", (248, 168), (58, 34), -0.35, 38),
    ("GL", "Glycerolipids",        "#d4a73e", (468, 232), (46, 30),  0.30, 26),
    ("SP", "Sphingolipids",        "#075a8e", (172, 288), (38, 26),  0.15, 22),
    ("ST", "Sterols",              "#59b47d", (536, 108), (26, 20), -0.10, 11),
    ("FA", "Fatty acyls",          "#af5331", (330, 330), (40, 22),  0.55, 16),
]
GHOST = "#dde5e7"
INK, MUTED, FAINT, LINE = "#143845", "#52666d", "#869a9f", "#e2ebec"
MONO = "'IBM Plex Mono', ui-monospace, monospace"

IMG = pathlib.Path(__file__).resolve().parents[2] / "static" / "img"

# Three lipidomes with genuinely different coverage of the space.
STUDIES = [
    ("A", "plasma",    {"GP": 0.92, "GL": 0.88, "SP": 0.72, "ST": 1.00, "FA": 0.30}),
    ("B", "liver",     {"GP": 0.88, "GL": 0.92, "SP": 0.86, "ST": 0.55, "FA": 0.45}),
    ("C", "microbial", {"GP": 0.85, "GL": 0.12, "SP": 0.10, "ST": 0.00, "FA": 0.95}),
]

SW, SH = 660, 470                    # main space canvas
X0, X1, Y0, Y1 = 26, 634, 22, 372    # scatter area

# ---------------------------------------------------------------- points
points = []   # (x, y, cat, colour)
for key, _label, colour, (cx, cy), (sx, sy), rot, n in CATS:
    raw = rng.normal(0, 1, size=(n, 2)) * np.array([sx, sy])
    c, s = np.cos(rot), np.sin(rot)
    xy = raw @ np.array([[c, -s], [s, c]]).T + np.array([cx, cy])
    for x, y in xy:
        points.append((
            float(np.clip(x, X0 + 12, X1 - 12)),
            float(np.clip(y, Y0 + 12, Y1 - 12)),
            key, colour,
        ))

# membership[i][study] -> bool
membership = []
for (_x, _y, key, _c) in points:
    membership.append({s: rng.random() < probs[key] for s, _st, probs in STUDIES})

LABEL_POS = {  # direct cluster labels — required relief for the sub-3:1 slots
    "GP": (248, 96,  "middle"),
    "GL": (468, 166, "middle"),
    "SP": (150, 348, "middle"),
    "ST": (536, 62,  "middle"),
    "FA": (330, 382, "middle"),
}


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ================================================================ 1. shared space
o = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SW} {SH}" width="{SW}" height="{SH}" '
    f'role="img" aria-labelledby="lsT lsD" font-family="{MONO}">',
    '<title id="lsT">The shared structural space</title>',
    '<desc id="lsD">One point per lipid, positioned by structural similarity so that '
    'structurally related lipids fall close together, and coloured by lipid category: '
    'glycerophospholipids, glycerolipids, sphingolipids, sterols and fatty acyls. The five '
    'categories form distinct regions of the space.</desc>',
    f'<rect width="{SW}" height="{SH}" fill="#ffffff"/>',
]
# points — 1.5px surface ring keeps overlapping marks separable
o.append("<g>")
for (x, y, _k, colour) in points:
    o.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{colour}" stroke="#fff" stroke-width="1.5"/>')
o.append("</g>")
# direct cluster labels
o.append('<g font-size="12.5" font-weight="600" fill="#3d5560">')
for key, _l, _c, *_ in CATS:
    lx, ly, anchor = LABEL_POS[key]
    o.append(f'  <text x="{lx}" y="{ly}" text-anchor="{anchor}" stroke="#fff" stroke-width="3.5" '
             f'paint-order="stroke">{key}</text>')
o.append("</g>")
# legend — entries pitched on measured label width so long names cannot collide
ly = 424
CH = 6.05           # IBM Plex Mono advance at 10px
GAPX = 24
widths = [16 + len(label) * CH for _k, label, *_ in CATS]
slack = (X1 - X0) - (sum(widths) + GAPX * (len(CATS) - 1))
o.append(f'<line x1="{X0}" y1="{ly-24}" x2="{X1}" y2="{ly-24}" stroke="{LINE}" stroke-width="1"/>')
o.append('<g font-size="11.5">')
x = X0
for (key, label, colour, *_), w in zip(CATS, widths):
    o.append(f'  <circle cx="{x+5}" cy="{ly-4}" r="4.5" fill="{colour}"/>')
    o.append(f'  <text x="{x+16}" y="{ly}" fill="{MUTED}">{key}</text>')
    o.append(f'  <text x="{x+16}" y="{ly+17}" font-size="10" fill="{FAINT}">{esc(label)}</text>')
    x += w + GAPX
o.append("</g></svg>")
assert slack >= 0, f"legend overflows by {-slack:.0f}px"
space_svg = "\n".join(o) + "\n"

# ========================================================== 2. three lipidomes
# Sized to the width it is actually displayed at (the diagram foot, ~1044px), so
# the SVG renders 1:1 and its labels are not scaled up against the page text.
PW, PH = 337, 216          # panel box
GAP = 16
MW = PW * 3 + GAP * 2
MH = 278
sx_ = (PW - 20) / (X1 - X0)
sy_ = (PH - 34) / (Y1 - Y0)


def px(x, ox):
    return ox + 10 + (x - X0) * sx_


def py(y):
    return 26 + (y - Y0) * sy_


o = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {MW} {MH}" width="{MW}" height="{MH}" '
    f'role="img" aria-labelledby="lmT lmD" font-family="{MONO}">',
    '<title id="lmT">Three lipidomes in the same structural space</title>',
    '<desc id="lmD">The same structural space repeated three times. In each panel the lipids '
    'measured in that lipidome are drawn in their category colour and every other lipid is ghosted '
    'in grey, so coverage gaps appear as holes. Plasma covers the sterol region and is sparse in '
    'fatty acyls; liver covers the space broadly; the microbial lipidome has no sterols, almost no '
    'sphingolipids and few glycerolipids, but dense fatty acyls.</desc>',
    f'<rect width="{MW}" height="{MH}" fill="#ffffff"/>',
]
for i, (name, sample, _probs) in enumerate(STUDIES):
    ox = i * (PW + GAP)
    o.append(f'<g>')
    o.append(f'  <rect x="{ox}" y="14" width="{PW}" height="{PH}" rx="4" fill="#fbfcfc" '
             f'stroke="{LINE}" stroke-width="1"/>')
    # ghosts first, then the lipidome's own lipids on top
    for (pt, mem) in zip(points, membership):
        if not mem[name]:
            o.append(f'  <circle cx="{px(pt[0], ox):.1f}" cy="{py(pt[1]):.1f}" r="2.9" fill="{GHOST}"/>')
    for (pt, mem) in zip(points, membership):
        if mem[name]:
            o.append(f'  <circle cx="{px(pt[0], ox):.1f}" cy="{py(pt[1]):.1f}" r="3.6" fill="{pt[3]}"/>')
    n = sum(1 for m in membership if m[name])
    o.append(f'  <text x="{ox}" y="7" font-size="11.5" font-weight="600" fill="{INK}">Lipidome {name}</text>')
    o.append(f'  <text x="{ox + PW}" y="7" font-size="10" text-anchor="end" fill="{FAINT}">'
             f'{esc(sample)} · n={n}</text>')
    o.append("</g>")

# annotate the hole that matters: no sterols in the microbial lipidome.
# Label sits directly under the ring with a white halo, so it survives the ghosts
# beneath it without a leader line crossing the cloud.
ox_c = 2 * (PW + GAP)
hx, hy = px(536, ox_c), py(108)
o.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="21" fill="none" stroke="{MUTED}" '
         f'stroke-width="1" stroke-dasharray="3 2.5"/>')
o.append(f'<text x="{hx:.1f}" y="{hy+38:.1f}" font-size="11" text-anchor="middle" fill="{MUTED}" '
         f'stroke="#fff" stroke-width="3" paint-order="stroke">no sterols</text>')

o.append(f'<line x1="0" y1="{MH-32}" x2="{MW}" y2="{MH-32}" stroke="{LINE}" stroke-width="1"/>')
o.append(f'<text x="0" y="{MH-14}" font-size="10.5" fill="{FAINT}">'
         f'grey = lipid present in the space but not measured in this lipidome</text>')
o.append("</svg>")
multi_svg = "\n".join(o) + "\n"

# ---------------------------------------------------------------- distances
# Coverage distance between lipidomes = 1 - Jaccard over the lipids each contains.
dist = {}
for (a, _sa, _pa), (b, _sb, _pb) in itertools.combinations(STUDIES, 2):
    sa = {i for i, m in enumerate(membership) if m[a]}
    sb = {i for i, m in enumerate(membership) if m[b]}
    dist[f"{a}-{b}"] = 1 - len(sa & sb) / len(sa | sb)

# ==================================================== 3. narrow (mobile) variants
# A 660- or 1044-wide SVG squeezed into a ~330px phone column renders its labels at
# 5px. These variants are authored at phone width instead, so text stays at its
# intended size and the three panels stack rather than shrink.
NW = 330
nsx = (NW - 24) / (X1 - X0)

# --- narrow shared space ---
NSH = 300
o = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {NW} {NSH}" width="{NW}" height="{NSH}" '
    f'role="img" aria-labelledby="lsTn lsDn" font-family="{MONO}">',
    '<title id="lsTn">The shared structural space</title>',
    '<desc id="lsDn">One point per lipid, positioned by structural similarity and coloured by '
    'category: glycerophospholipids, glycerolipids, sphingolipids, sterols and fatty acyls. The '
    'five categories form distinct regions of the space.</desc>',
    f'<rect width="{NW}" height="{NSH}" fill="#ffffff"/>',
]


def nx(x):
    return 12 + (x - X0) * nsx


def ny(y):
    return 10 + (y - Y0) * nsx


for (x, y, _k, colour) in points:
    o.append(f'<circle cx="{nx(x):.1f}" cy="{ny(y):.1f}" r="3.1" fill="{colour}" stroke="#fff" '
             f'stroke-width="1"/>')
o.append('<g font-size="10.5" font-weight="600" fill="#3d5560">')
for key, _l, _c, *_ in CATS:
    lx, ly, anchor = LABEL_POS[key]
    o.append(f'  <text x="{nx(lx):.1f}" y="{ny(ly):.1f}" text-anchor="{anchor}" stroke="#fff" '
             f'stroke-width="3" paint-order="stroke">{key}</text>')
o.append("</g>")
# legend: two columns, three rows — a single row cannot fit five names at 330px
o.append(f'<line x1="12" y1="216" x2="{NW-12}" y2="216" stroke="{LINE}" stroke-width="1"/>')
o.append('<g font-size="10">')
for i, (key, label, colour, *_) in enumerate(CATS):
    cx_ = 16 + (i % 2) * 160
    cy_ = 234 + (i // 2) * 21
    o.append(f'  <circle cx="{cx_}" cy="{cy_-3.5}" r="4" fill="{colour}"/>')
    o.append(f'  <text x="{cx_+11}" y="{cy_}" fill="{MUTED}">{key}</text>')
    o.append(f'  <text x="{cx_+30}" y="{cy_}" fill="{FAINT}" font-size="9">{esc(label)}</text>')
o.append("</g></svg>")
space_narrow = "\n".join(o) + "\n"

# --- narrow three lipidomes: stacked, one panel per row ---
NPH = 176
NGAP = 12
NMH = 3 * (NPH + 20) + NGAP * 2 + 30
o = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {NW} {NMH}" width="{NW}" height="{NMH}" '
    f'role="img" aria-labelledby="lmTn lmDn" font-family="{MONO}">',
    '<title id="lmTn">Three lipidomes in the same structural space</title>',
    '<desc id="lmDn">The same structural space repeated three times, stacked. In each panel the '
    'lipids measured in that lipidome are drawn in their category colour and every other lipid is '
    'ghosted in grey, so coverage gaps appear as holes. Plasma covers the sterol region; liver '
    'covers the space broadly; the microbial lipidome has no sterols, almost no sphingolipids and '
    'few glycerolipids, but dense fatty acyls.</desc>',
    f'<rect width="{NW}" height="{NMH}" fill="#ffffff"/>',
]
psx = (NW - 24) / (X1 - X0)
psy = (NPH - 16) / (Y1 - Y0)
for i, (name, sample, _probs) in enumerate(STUDIES):
    oy = i * (NPH + 20 + NGAP)

    def qx(x):
        return 12 + (x - X0) * psx

    def qy(y, oy=oy):
        return oy + 26 + (y - Y0) * psy

    n = sum(1 for m in membership if m[name])
    o.append(f'<text x="0" y="{oy+9}" font-size="11" font-weight="600" fill="{INK}">'
             f'Lipidome {name}</text>')
    o.append(f'<text x="{NW}" y="{oy+9}" font-size="9.5" text-anchor="end" fill="{FAINT}">'
             f'{esc(sample)} · n={n}</text>')
    o.append(f'<rect x="0" y="{oy+16}" width="{NW}" height="{NPH}" rx="4" fill="#fbfcfc" '
             f'stroke="{LINE}" stroke-width="1"/>')
    for (pt, mem) in zip(points, membership):
        if not mem[name]:
            o.append(f'  <circle cx="{qx(pt[0]):.1f}" cy="{qy(pt[1]):.1f}" r="2.2" fill="{GHOST}"/>')
    for (pt, mem) in zip(points, membership):
        if mem[name]:
            o.append(f'  <circle cx="{qx(pt[0]):.1f}" cy="{qy(pt[1]):.1f}" r="2.8" fill="{pt[3]}"/>')
    if name == "C":
        hx2, hy2 = qx(536), qy(108)
        o.append(f'<circle cx="{hx2:.1f}" cy="{hy2:.1f}" r="15" fill="none" stroke="{MUTED}" '
                 f'stroke-width="1" stroke-dasharray="3 2.5"/>')
        o.append(f'<text x="{hx2:.1f}" y="{hy2+27:.1f}" font-size="9.5" text-anchor="middle" '
                 f'fill="{MUTED}" stroke="#fff" stroke-width="3" paint-order="stroke">no sterols</text>')
o.append(f'<text x="0" y="{NMH-6}" font-size="9.5" fill="{FAINT}">'
         f'grey = present in the space, not measured here</text>')
o.append("</svg>")
multi_narrow = "\n".join(o) + "\n"

BASE = str(IMG) + "/"
for fn, svg in (("lipidspace-structural-space.svg", space_svg),
                ("lipidspace-three-lipidomes.svg", multi_svg),
                ("lipidspace-structural-space-narrow.svg", space_narrow),
                ("lipidspace-three-lipidomes-narrow.svg", multi_narrow)):
    with open(BASE + fn, "w") as fh:
        fh.write(svg)
    print(f"wrote {fn:38s} {len(svg.encode())/1024:5.1f} KB")

print(f"\n{len(points)} lipids in the space")
for name, sample, _p in STUDIES:
    print(f"  lipidome {name} ({sample}): {sum(1 for m in membership if m[name])} lipids")
print("\npairwise coverage distance (1 - Jaccard):")
for k, v in dist.items():
    print(f"  {k}: {v:.2f}")
