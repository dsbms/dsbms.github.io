#!/usr/bin/env python3
"""Generate the Goslin figure: one lipid, drawn at four levels of resolved ambiguity.

Research area 01 is "harmonized naming and representation of ambiguity", so the
figure draws the actual molecule and shows what each shorthand level does and does
not pin down:

  Species            PC 34:1            only the sum is known — the chains are not
  Molecular species  PC 16:0_18:1       chains identified, but not which sits where
  sn-position        PC 16:0/18:1       chains assigned to sn-1 / sn-2
  Structure-defined  PC 16:0/18:1(9Z)   double bond pinned to C9, Z configuration

Ink = known. Grey dashed = not resolved at this level. Gold = the one new fact the
level adds — the same grammar the rest of the page uses.
"""
import math
import pathlib

INK, TEAL, GOLD_D = "#143845", "#2d7d92", "#c08327"
GOLD_BG, GOLD_BD = "#fbf2dd", "#ecd5a3"
MUTED, FAINT, LINE = "#52666d", "#869a9f", "#e2ebec"
UNK = "#aebfc4"                     # the colour of "not resolved"
MONO = "'IBM Plex Mono', ui-monospace, monospace"

IMG = pathlib.Path(__file__).resolve().parents[2] / "static" / "img"

# ---------------------------------------------------------------- molecule geometry
# Drawn once in its own 660 x 215 space and reused at every level.
DX, DY = 22.0, 12.5                 # skeletal bond, ~30 deg off horizontal
SN1_Y, SN2_Y = 55.0, 116.0          # the two acyl-chain baselines
SN1_C = (265.0, SN1_Y)              # sn-1 carbonyl carbon
SN2_C = (248.0, SN2_Y)              # sn-2 carbonyl carbon
GC1, GC2, GC3 = (214.0, 56.0), (196.0, 88.0), (214.0, 120.0)     # glycerol sn-1/2/3 (zigzag)
P = (190.0, 167.0)
MW, MH = 660, 215
TS = 1.0            # text pre-scale, set per layout


def chain(start, nbonds, up_first=True, cis_at=None):
    """A skeletal acyl chain. cis_at draws that bond flat and drops the tail, which
    is how a Z double bond reads in a lipid figure."""
    pts = [start]
    up, drop = up_first, 0.0
    for i in range(nbonds):
        x, y = pts[-1]
        if i == cis_at:
            pts.append((x + DX, y))       # the C=C itself: flat
            drop, up = 15.0, True
        else:
            ny = (y - DY if up else y + DY) + drop
            drop = 0.0
            pts.append((x + DX, ny))
            up = not up
    return pts


def poly(pts, stroke, w=1.5, dash=None):
    d = " ".join(f"{'M' if i == 0 else 'L'} {x:.1f} {y:.1f}" for i, (x, y) in enumerate(pts))
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"{da} '
            f'vector-effect="non-scaling-stroke"/>')


def seg(a, b, stroke, w=1.5, dash=None):
    return poly([a, b], stroke, w, dash)


def dbl(a, b, stroke, w=1.5, off=3.6):
    """Two parallel strokes: a double bond."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln * off, dx / ln * off
    return seg(a, b, stroke, w) + seg((a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), stroke, w)


def txt(x, y, s, size=10, fill=MUTED, anchor="middle", weight="400", halo=False):
    size = size * TS
    h = f' stroke="#fff" stroke-width="{3 * TS:.1f}" paint-order="stroke"' if halo else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:.1f}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}"{h}>{s}</text>')


def head_group(labels, schematic=False):
    """Phosphocholine + glycerol backbone. Identical at every level — 'PC' is the one
    thing every dialect already agreed on."""
    Og, Oc = (215.0, 152.0), (165.0, 152.0)         # bridging oxygens
    c1, c2, N = (140.0, 166.0), (115.0, 152.0), (90.0, 166.0)
    if schematic:
        return [
            poly([GC1, GC2, GC3], INK),
            seg(GC3, (196.0, 152.0), INK),
            f'<circle cx="172" cy="163" r="23" fill="{GOLD_BG}" stroke="{GOLD_BD}" '
            f'stroke-width="1.2" vector-effect="non-scaling-stroke"/>',
            txt(172, 167, "PC", 12, GOLD_D, "middle", "700"),
        ]
    o = [
        poly([GC1, GC2, GC3], INK),                  # glycerol backbone
        seg(GC3, Og, INK), seg(Og, P, INK),          # glycerol-O-P
        seg(P, Oc, INK), seg(Oc, c1, INK),           # P-O-choline
        poly([c1, c2, N], INK),
        dbl(P, (205.0, 190.0), INK),                 # P=O
        seg(P, (175.0, 190.0), INK),                 # P-O(-)
    ]
    for d in ((-14, -10), (-16, 8), (1, -17)):       # the three N-methyls
        o.append(seg(N, (N[0] + d[0], N[1] + d[1]), INK))
    if labels:
        for (x, y) in (Og, Oc, (205.0, 190.0), (175.0, 190.0)):
            o.append(txt(x, y + 3.6, "O", 10.5, INK, "middle", "600", halo=True))
        o.append(txt(P[0], P[1] + 4, "P", 12, INK, "middle", "700", halo=True))
        o.append(txt(166, 186, "–", 9, INK, "middle"))          # the phosphate anion
        o.append(txt(N[0], N[1] + 4, "N", 12, INK, "middle", "700", halo=True))
        o.append(txt(N[0] + 9, N[1] - 5, "+", 9, INK, "middle"))
    return o


def ester(gly, carb, up):
    """glycerol-O-C(=O)- ."""
    Oe = ((gly[0] + carb[0]) / 2 + 1, gly[1] + (-13 if up else 13))
    return [seg(gly, Oe, INK), seg(Oe, carb, INK),
            dbl(carb, (carb[0], carb[1] - 26 if up else carb[1] + 26), INK)]


def acyl(state, which):
    """One acyl chain. which is 1 (sn-1, 16:0) or 2 (sn-2, 18:1(9Z))."""
    start = SN1_C if which == 1 else SN2_C
    up = which == 1
    o = []

    if state == "species":
        # Neither chain is determined: three real bonds, then an open dashed tail.
        stub = chain(start, 3, up_first=up)
        o.append(poly(stub, INK))
        ex, ey = stub[-1]
        tail = [(ex, ey), (ex + 24, ey + (-12 if up else 12)), (ex + 48, ey),
                (ex + 72, ey + (-12 if up else 12))]
        o.append(poly(tail, UNK, 1.5, "5 4"))
        o.append(txt(ex + 92, ey + (-8 if up else 14), "n = ?", 11, UNK, "start", "600"))
        return o

    nb = 15 if which == 1 else 17
    if which == 1:
        o.append(poly(chain(start, nb, up_first=up), INK))
        return o

    # sn-2 is the 18:1 chain — the double bond is what the later levels resolve.
    if state == "structure":
        pts = chain(start, nb, up_first=up, cis_at=8)
        o.append(poly(pts, INK))
        o.append(dbl(pts[8], pts[9], GOLD_D, 2.0))
        o.append(txt((pts[8][0] + pts[9][0]) / 2, pts[8][1] - 13, "9Z", 11, GOLD_D,
                     "middle", "700", halo=True))
    else:
        pts = chain(start, nb, up_first=up)
        o.append(poly(pts, INK))
        x0, x1 = pts[1][0], pts[-1][0]
        o.append(f'<rect x="{x0:.1f}" y="{SN2_Y - 20:.1f}" width="{x1 - x0:.1f}" height="40" '
                 f'rx="5" fill="none" stroke="{UNK}" stroke-width="1.2" stroke-dasharray="4 3"/>')
        o.append(txt((x0 + x1) / 2, SN2_Y + 36, "one C=C — position not resolved", 10, UNK))
    return o


def molecule(state, labels=False, schematic=False):
    o = head_group(labels, schematic)
    o += ester(GC1, SN1_C, up=True)
    o += ester(GC2, SN2_C, up=False)
    o += acyl(state, 1)
    o += acyl(state, 2)

    if state == "species":
        o.append(txt(652, 200, "Σ 34 carbons · 1 C=C", 12, GOLD_D, "end", "700"))
    elif state == "molecular":
        # the chains are known; which ester they hang from is not
        o.append(f'<path d="M 243 40 C 214 62, 214 108, 243 130" fill="none" stroke="{UNK}" '
                 f'stroke-width="1.4" stroke-dasharray="4 3" vector-effect="non-scaling-stroke"/>')
        o.append(txt(206, 90, "?", 15, UNK, "middle", "700", halo=True))
        o.append(txt(652, 26, "16:0", 11.5, GOLD_D, "end", "700", halo=True))
        o.append(txt(652, 92, "18:1", 11.5, GOLD_D, "end", "700", halo=True))
        if not schematic:
            o.append(txt(120, 24, "either chain may sit at either position", 10, UNK, "start"))
    elif state in ("sn", "structure"):
        c = GOLD_D if state == "sn" else MUTED
        o.append(txt(652, 26, "sn-1 · 16:0", 11.5, c, "end", "700", halo=True))
        o.append(txt(652, 92, "sn-2 · 18:1", 11.5, c, "end", "700", halo=True))
    return "\n".join(o)


# ---------------------------------------------------------------- the levels figure
LEVELS = [
    ("species", "Species", "PC 34:1", None, 1,
     ["only the sum is known: 34 carbons and one", "C=C, shared between two unknown chains"]),
    ("molecular", "Molecular species", "PC 16:0_18:1", "16:0_18:1", 2,
     ["both chains are now identified — but not", "which one is attached where"]),
    ("sn", "sn-position", "PC 16:0/18:1", "/", 3,
     ["16:0 sits at sn-1 and 18:1 at sn-2;", "the slash is what says so"]),
    ("structure", "Structure-defined", "PC 16:0/18:1(9Z)", "(9Z)", 4,
     ["the double bond is pinned to carbon 9,", "in the Z (cis) configuration"]),
]


def name_svg(x, y, nm, tok, size):
    """The shorthand name, with the newly resolved token boxed in gold."""
    ch = size * 0.6                                  # IBM Plex Mono advance
    if tok is None:
        return [txt(x, y, nm, size, INK, "start", "700")]
    i = nm.index(tok)
    pre, post = nm[:i], nm[i + len(tok):]
    bx, bw = x + len(pre) * ch, len(tok) * ch
    return [
        txt(x, y, pre, size, INK, "start", "700"),
        f'<rect x="{bx - 3:.1f}" y="{y - size + 2:.1f}" width="{bw + 6:.1f}" '
        f'height="{size + 5:.1f}" rx="3" fill="{GOLD_BG}" stroke="{GOLD_BD}" stroke-width="1"/>',
        txt(bx, y, tok, size, GOLD_D, "start", "700"),
        txt(bx + bw + 7, y, post, size, INK, "start", "700"),
    ]


def build(wide=True):
    global TS
    if wide:
        W, ROW, PAD = 1044, 232, 30
        SCALE, MOL_X = 0.92, 292                     # molecule left edge lands at ~356
        H = PAD + ROW * 4
    else:
        W, ROW, PAD = 330, 246, 22
        SCALE, MOL_X = 0.60, -85                     # head is a badge, so the chains fit
        H = PAD + ROW * 4

    TS = 1.0
    sfx = "" if wide else "n"
    o = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-labelledby="glT{sfx} glD{sfx}" font-family="{MONO}">',
        f'<title id="glT{sfx}">One lipid, drawn at four levels of structural detail</title>',
        f'<desc id="glD{sfx}">The molecule PC 16:0/18:1(9Z) drawn four times, once per level of '
        f'shorthand. At species level, PC 34:1, only the total — 34 carbons and one double bond — is '
        f'known, and both acyl chains are drawn as undetermined dashed tails. At molecular-species '
        f'level, PC 16:0_18:1, the two chains are identified as 16:0 and 18:1, but either may be '
        f'attached at either position. At sn-position level, PC 16:0/18:1, the 16:0 chain is placed '
        f'at sn-1 and the 18:1 chain at sn-2. At structure-defined level, PC 16:0/18:1(9Z), the '
        f'double bond is pinned to carbon 9 in the Z configuration and the chain shows the '
        f'characteristic cis kink. Each level nests inside the one above it; grey dashed parts are '
        f'what that level leaves unresolved, and gold marks the one new fact it adds.</desc>',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
    ]

    for i, (key, label, nm, tok, gauge, desc) in enumerate(LEVELS):
        y0 = PAD + i * ROW
        if i:
            o.append(f'<line x1="0" y1="{y0 - 22}" x2="{W}" y2="{y0 - 22}" stroke="{LINE}" '
                     f'stroke-width="1"/>')

        o.append(txt(0, y0, label.upper(), 11 if wide else 10.5, TEAL, "start", "700"))
        for s in range(4):                            # how much detail is pinned down
            o.append(f'<rect x="{s * 18}" y="{y0 + 12}" width="15" height="4" rx="2" '
                     f'fill="{TEAL if s < gauge else LINE}"/>')
        o.extend(name_svg(0, y0 + 44, nm, tok, 16 if wide else 14))
        for j, ln in enumerate(desc):
            o.append(txt(0, y0 + 66 + j * 14, ln, 10.5 if wide else 9.8, FAINT, "start"))

        my = y0 + (2 if wide else 84)
        o.append(f'<g transform="translate({MOL_X},{my}) scale({SCALE})">')
        TS = 1.0 / SCALE                     # inside the group only
        o.append(molecule(key, labels=wide, schematic=not wide))
        TS = 1.0
        o.append("</g>")

    o.append("</svg>")
    return "\n".join(o) + "\n"


for wide, fn in ((True, "goslin-levels.svg"), (False, "goslin-levels-narrow.svg")):
    svg = build(wide)
    (IMG / fn).write_text(svg)
    print(f"wrote {fn:32s} {len(svg.encode())/1024:5.1f} KB")
