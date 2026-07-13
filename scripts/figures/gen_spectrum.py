#!/usr/bin/env python3
"""Generate the LipidCreator in-silico MS/MS spectrum SVG.

Positive-mode HCD fragmentation of PC 16:0/18:1 [M+H]+ (m/z 760.585). The three
fragments LipidCreator would export as SRM transitions are marked in gold; the
rest of the computed spectrum is teal; the precursor is ink.
"""
import pathlib

INK, TEAL, GOLD = "#143845", "#2d7d92", "#c08327"
MUTED, FAINT, LINE = "#52666d", "#869a9f", "#e2ebec"
MONO = "'IBM Plex Mono', ui-monospace, monospace"

IMG = pathlib.Path(__file__).resolve().parents[2] / "static" / "img"

W, H = 660, 330
X0, X1 = 62, 632          # m/z axis extent in px
BASE, TOP = 268, 78       # y of 0 % and of 100 %
MZ0, MZ1 = 100, 820

# m/z, rel. intensity %, kind, label, annotation
PEAKS = [
    (184.073, 100, "sel",  "184.07", "phosphocholine — class-diagnostic"),
    (478.329,   9, "frag", None,     None),
    (496.340,  24, "sel",  "496.34", "LPC 16:0"),
    (504.345,   7, "frag", None,     None),
    (522.355,  19, "sel",  "522.36", "LPC 18:1"),
    (577.519,   6, "frag", None,     None),
    (760.585,  38, "prec", "760.59", "[M+H]⁺ precursor"),
]
COLOUR = {"sel": GOLD, "frag": TEAL, "prec": INK}


def xs(mz):
    return X0 + (mz - MZ0) / (MZ1 - MZ0) * (X1 - X0)


def ys(inten):
    return BASE - inten / 100 * (BASE - TOP)


o = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
    f'role="img" aria-labelledby="spT spD" font-family="{MONO}">',
    '<title id="spT">In-silico MS/MS spectrum of PC 16:0/18:1, computed by LipidCreator</title>',
    '<desc id="spD">A predicted positive-mode fragmentation spectrum of the precursor '
    'PC 16:0/18:1 at m/z 760.59. The base peak at m/z 184.07 is the phosphocholine head group, '
    'which identifies the lipid class. The fragments at m/z 496.34 and 522.36 correspond to the '
    '16:0 and 18:1 acyl chains and identify the chains. These three fragments are exported as the '
    'SRM transitions of the assay.</desc>',
    f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
]

# --- recessive y grid -------------------------------------------------------
o.append(f'<g stroke="{LINE}" stroke-width="1">')
for lvl in (50, 100):
    o.append(f'  <line x1="{X0}" y1="{ys(lvl):.1f}" x2="{X1}" y2="{ys(lvl):.1f}"/>')
o.append("</g>")
o.append(f'<g font-size="9.5" fill="{FAINT}" text-anchor="end">')
for lvl in (0, 50, 100):
    o.append(f'  <text x="{X0-8}" y="{ys(lvl)+3:.1f}">{lvl}</text>')
o.append("</g>")
o.append(f'<text transform="translate(20,{(BASE+TOP)/2:.0f}) rotate(-90)" text-anchor="middle" '
         f'font-size="9.5" fill="{FAINT}">rel. intensity %</text>')

# --- m/z axis ---------------------------------------------------------------
o.append(f'<line x1="{X0}" y1="{BASE}" x2="{X1}" y2="{BASE}" stroke="#cfdde0" stroke-width="1"/>')
o.append(f'<g font-size="9.5" fill="{FAINT}" text-anchor="middle">')
for mz in (200, 400, 600, 800):
    o.append(f'  <line x1="{xs(mz):.1f}" y1="{BASE}" x2="{xs(mz):.1f}" y2="{BASE+4}" '
             f'stroke="#cfdde0" stroke-width="1"/>')
    o.append(f'  <text x="{xs(mz):.1f}" y="{BASE+16}">{mz}</text>')
o.append("</g>")
o.append(f'<text x="{X1}" y="{BASE+32}" font-size="10" fill="{MUTED}" text-anchor="end">m/z</text>')

# --- sticks -----------------------------------------------------------------
o.append('<g stroke-linecap="round">')
for mz, inten, kind, *_ in PEAKS:
    w = 3.5 if kind == "sel" else 2.5
    o.append(f'  <line x1="{xs(mz):.1f}" y1="{BASE}" x2="{xs(mz):.1f}" y2="{ys(inten):.1f}" '
             f'stroke="{COLOUR[kind]}" stroke-width="{w}"/>')
o.append("</g>")

# --- peak labels ------------------------------------------------------------
# 184: m/z over the tip, annotation to the right (the 200-350 band is empty).
x184, y184 = xs(184.073), ys(100)
o.append(f'<text x="{x184:.1f}" y="{y184-9:.1f}" font-size="11" font-weight="600" fill="{INK}" '
         f'text-anchor="middle">184.07</text>')
o.append(f'<text x="{x184+13:.1f}" y="{y184+13:.1f}" font-size="10.5" fill="{MUTED}">'
         f'phosphocholine — class-diagnostic</text>')

# 496 / 522 sit 26 u apart: fan the labels out sideways so they cannot collide.
x496, y496 = xs(496.340), ys(24)
x522, y522 = xs(522.355), ys(19)
o.append(f'<g stroke="#b9c9cd" stroke-width="1" fill="none">')
o.append(f'  <path d="M {x496:.1f} {y496-4:.1f} L {x496-22:.1f} {y496-30:.1f} L {x496-30:.1f} {y496-30:.1f}"/>')
o.append(f'  <path d="M {x522:.1f} {y522-4:.1f} L {x522+22:.1f} {y522-52:.1f} L {x522+30:.1f} {y522-52:.1f}"/>')
o.append("</g>")
o.append(f'<text x="{x496-34:.1f}" y="{y496-33:.1f}" font-size="11" font-weight="600" fill="{INK}" '
         f'text-anchor="end">496.34</text>')
o.append(f'<text x="{x496-34:.1f}" y="{y496-20:.1f}" font-size="10.5" fill="{MUTED}" '
         f'text-anchor="end">LPC 16:0 — sn-1 chain</text>')
o.append(f'<text x="{x522+34:.1f}" y="{y522-55:.1f}" font-size="11" font-weight="600" fill="{INK}">'
         f'522.36</text>')
o.append(f'<text x="{x522+34:.1f}" y="{y522-42:.1f}" font-size="10.5" fill="{MUTED}">'
         f'LPC 18:1 — sn-2 chain</text>')

# Precursor. Lifted well above the 522 annotation, which shares its y band, and
# tied back to the stick with a short leader.
xp, yp = xs(760.585), ys(38)
o.append(f'<line x1="{xp:.1f}" y1="{yp-40:.1f}" x2="{xp:.1f}" y2="{yp-6:.1f}" stroke="#b9c9cd" '
         f'stroke-width="1"/>')
o.append(f'<text x="{xp:.1f}" y="{yp-66:.1f}" font-size="10.5" fill="{MUTED}" text-anchor="middle">'
         f'[M+H]⁺ precursor</text>')
o.append(f'<text x="{xp:.1f}" y="{yp-52:.1f}" font-size="11" font-weight="600" fill="{INK}" '
         f'text-anchor="middle">760.59</text>')

# --- selected-transition markers under the baseline -------------------------
o.append(f'<g fill="{GOLD}">')
for mz, _i, kind, *_ in PEAKS:
    if kind == "sel":
        x = xs(mz)
        o.append(f'  <path d="M {x-4:.1f} {BASE+7} L {x+4:.1f} {BASE+7} L {x:.1f} {BASE+1} Z"/>')
o.append("</g>")

# --- legend -----------------------------------------------------------------
ly = H - 14
o.append(f'<line x1="{X0-30}" y1="{ly-24}" x2="{X1}" y2="{ly-24}" stroke="{LINE}" stroke-width="1"/>')
o.append(f'<g font-size="10.5" fill="{MUTED}">')
lx = X0 - 30
for colour, label, w in ((INK, "precursor", 2.5), (TEAL, "computed fragment", 2.5),
                         (GOLD, "exported as SRM transition", 3.5)):
    o.append(f'  <line x1="{lx}" y1="{ly-10}" x2="{lx}" y2="{ly+2}" stroke="{colour}" '
             f'stroke-width="{w}" stroke-linecap="round"/>')
    o.append(f'  <text x="{lx+10}" y="{ly}">{label}</text>')
    lx += 22 + len(label) * 6.05 + 26
o.append("</g></svg>")

svg = "\n".join(o) + "\n"
path = str(IMG / "lipidcreator-msms-spectrum.svg")
with open(path, "w") as fh:
    fh.write(svg)
print(f"wrote {path} ({len(svg.encode())/1024:.1f} KB)")
print(f"legend ends at x={lx:.0f} (canvas {W})")

# ==================================================== narrow (mobile) variant
# At phone width the two chain-fragment callouts cannot both be placed without
# colliding, so they are bracketed as a group instead of labelled individually.
NW, NH = 330, 250
NX0, NX1 = 40, 318
NBASE, NTOP = 176, 40


def nxs(mz):
    return NX0 + (mz - MZ0) / (MZ1 - MZ0) * (NX1 - NX0)


def nys(i):
    return NBASE - i / 100 * (NBASE - NTOP)


o = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {NW} {NH}" width="{NW}" height="{NH}" '
    f'role="img" aria-labelledby="spTn spDn" font-family="{MONO}">',
    '<title id="spTn">In-silico MS/MS spectrum of PC 16:0/18:1, computed by LipidCreator</title>',
    '<desc id="spDn">A predicted positive-mode fragmentation spectrum of PC 16:0/18:1, precursor '
    'm/z 760.59. The base peak at m/z 184.07 is the phosphocholine head group, which identifies the '
    'class. The fragments at m/z 496.34 and 522.36 correspond to the 16:0 and 18:1 acyl chains and '
    'identify the chains. These three fragments are exported as the SRM transitions of the assay.</desc>',
    f'<rect width="{NW}" height="{NH}" fill="#ffffff"/>',
]
o.append(f'<g stroke="{LINE}" stroke-width="1">')
for lvl in (50, 100):
    o.append(f'  <line x1="{NX0}" y1="{nys(lvl):.1f}" x2="{NX1}" y2="{nys(lvl):.1f}"/>')
o.append("</g>")
o.append(f'<g font-size="9" fill="{FAINT}" text-anchor="end">')
for lvl in (0, 50, 100):
    o.append(f'  <text x="{NX0-6}" y="{nys(lvl)+3:.1f}">{lvl}</text>')
o.append("</g>")
o.append(f'<line x1="{NX0}" y1="{NBASE}" x2="{NX1}" y2="{NBASE}" stroke="#cfdde0" stroke-width="1"/>')
o.append(f'<g font-size="9" fill="{FAINT}" text-anchor="middle">')
for mz in (200, 400, 600, 800):
    o.append(f'  <line x1="{nxs(mz):.1f}" y1="{NBASE}" x2="{nxs(mz):.1f}" y2="{NBASE+4}" '
             f'stroke="#cfdde0" stroke-width="1"/>')
    o.append(f'  <text x="{nxs(mz):.1f}" y="{NBASE+15}">{mz}</text>')
o.append("</g>")
o.append(f'<text x="{NX1}" y="{NBASE+29}" font-size="9.5" fill="{MUTED}" text-anchor="end">m/z</text>')

o.append('<g stroke-linecap="round">')
for mz, inten, kind, *_ in PEAKS:
    w = 3 if kind == "sel" else 2
    o.append(f'  <line x1="{nxs(mz):.1f}" y1="{NBASE}" x2="{nxs(mz):.1f}" y2="{nys(inten):.1f}" '
             f'stroke="{COLOUR[kind]}" stroke-width="{w}"/>')
o.append("</g>")

# head group
o.append(f'<text x="{nxs(184.073):.1f}" y="{nys(100)-8:.1f}" font-size="10" font-weight="600" '
         f'fill="{INK}" text-anchor="middle">184.07</text>')
o.append(f'<text x="{nxs(184.073)+10:.1f}" y="{nys(100)+11:.1f}" font-size="9.5" fill="{MUTED}">'
         f'head group</text>')
# chain fragments, bracketed as a group
bl, br_ = nxs(478.329) - 5, nxs(522.355) + 5
by = nys(24) - 12
o.append(f'<path d="M {bl:.1f} {by+6:.1f} L {bl:.1f} {by:.1f} L {br_:.1f} {by:.1f} '
         f'L {br_:.1f} {by+6:.1f}" fill="none" stroke="#b9c9cd" stroke-width="1"/>')
o.append(f'<text x="{(bl+br_)/2:.1f}" y="{by-5:.1f}" font-size="9.5" fill="{MUTED}" '
         f'text-anchor="middle">chains 16:0 · 18:1</text>')
# precursor
o.append(f'<text x="{nxs(760.585):.1f}" y="{nys(38)-20:.1f}" font-size="9.5" fill="{MUTED}" '
         f'text-anchor="end">[M+H]⁺</text>')
o.append(f'<text x="{nxs(760.585):.1f}" y="{nys(38)-8:.1f}" font-size="10" font-weight="600" '
         f'fill="{INK}" text-anchor="end">760.59</text>')
# transition markers
o.append(f'<g fill="{GOLD}">')
for mz, _i, kind, *_ in PEAKS:
    if kind == "sel":
        x = nxs(mz)
        o.append(f'  <path d="M {x-3.5:.1f} {NBASE+6} L {x+3.5:.1f} {NBASE+6} L {x:.1f} {NBASE+1} Z"/>')
o.append("</g>")
# legend, stacked two rows
o.append(f'<line x1="0" y1="{NH-46}" x2="{NW}" y2="{NH-46}" stroke="{LINE}" stroke-width="1"/>')
o.append(f'<g font-size="9.5" fill="{MUTED}">')
for i, (colour, label, w) in enumerate(((GOLD, "exported as SRM transition", 3),
                                        (TEAL, "computed fragment", 2),
                                        (INK, "precursor", 2))):
    ly_ = NH - 32 + (i // 1) * 0
    row, col = (0, 0) if i == 0 else (1, i - 1)
    lx_ = 2 + col * 168
    yy = NH - 32 + row * 15
    o.append(f'  <line x1="{lx_}" y1="{yy-8}" x2="{lx_}" y2="{yy+2}" stroke="{colour}" '
             f'stroke-width="{w}" stroke-linecap="round"/>')
    o.append(f'  <text x="{lx_+8}" y="{yy}">{label}</text>')
o.append("</g></svg>")

narrow = "\n".join(o) + "\n"
np_ = str(IMG / "lipidcreator-msms-spectrum-narrow.svg")
with open(np_, "w") as fh:
    fh.write(narrow)
print(f"wrote {np_} ({len(narrow.encode())/1024:.1f} KB)")
