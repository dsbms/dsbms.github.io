#!/usr/bin/env python3
"""Generate the LIFS tool-suite isometric blueprint illustration (two layouts).

Thin-line technical-drawing isometric in the house petrol/teal, with gold reserved
for the data moving between stations. Each plate carries a miniature of that tool's
own diagram from the landing page, so the illustration recaps the pipeline:

    Goslin (names) -> LipidCreator (assays) -> LipidSpace (comparison) -> FAIR data

Isometric convention: +x runs down-right, +y runs down-left, +z is up. The near
corner of a slab is therefore (x+s, y+s), and the two faces meeting there are the
only ones the viewer sees.

Two layouts of the same machine:
  wide    stations march down-right — the desktop banner.
  narrow  x and y advance together, which in isometric is straight *down* the
          screen, giving a portrait pipeline that stays legible on a phone.
"""
import pathlib
import math

INK, TEAL, GOLD = "#143845", "#2d7d92", "#dca23a"
GOLD_D, MUTED, FAINT = "#c08327", "#52666d", "#869a9f"
TOP_F, LFT_F, RGT_F = "#f5fafb", "#e3eef0", "#d3e3e7"    # top, left, right faces
GRID = "#e6eef0"
MONO = "'IBM Plex Mono', ui-monospace, monospace"

IMG = pathlib.Path(__file__).resolve().parents[2] / "static" / "img"

COS30 = math.cos(math.radians(30))
SIZE = 3.4
HANDOFF = ("canonical names", "spectra &amp; assays", "comparisons")

TITLE = "The LIFS tool suite as one connected pipeline"
DESC = ("An isometric technical drawing of the four tools as four connected stations. "
        "Goslin normalizes lipid names; LipidCreator builds targeted assays and in-silico "
        "spectra; LipidSpace compares whole lipidomes in a shared structural space; mzTab-M and "
        "mzQC report the results as FAIR, reusable data. Each station carries a miniature of its "
        "own diagram, and gold markers show the data passing from one station to the next.")

LAYOUTS = {
    "wide": dict(W=900, H=430, U=30.0, TOP_PAD=30, BOT_PAD=62, grid=(-4, 21, -4, 13),
                 fs=(12.5, 10.5, 10), stations=[
                     ("goslin",  "Goslin",         "names",      0.0, 6.9, 0.95),
                     ("creator", "LipidCreator",   "assays",     4.9, 4.45, 1.30),
                     ("space",   "LipidSpace",     "comparison", 9.8, 2.0, 1.05),
                     ("std",     "mzTab-M · mzQC", "FAIR data", 14.7, -0.45, 1.55),
                 ]),
    "narrow": dict(W=330, H=506, U=21.0, TOP_PAD=14, BOT_PAD=48, grid=(-4, 25, -4, 25),
                   xshift=18.0,
                   fs=(11.5, 10, 9.5), stations=[
                       ("goslin",  "Goslin",         "names",       0.0, 0.0, 0.95),
                       ("creator", "LipidCreator",   "assays",      5.6, 5.6, 1.30),
                       ("space",   "LipidSpace",     "comparison", 11.2, 11.2, 1.05),
                       ("std",     "mzTab-M · mzQC", "FAIR data",  16.8, 16.8, 1.55),
                   ]),
}


def build(name, W, H, U, TOP_PAD, BOT_PAD, grid, fs, stations, xshift=0.0):
    # ---- auto-fit: centre the whole assembly in the canvas -------------------
    corners = [((cx - cy) * COS30 * U, (cx + cy) * 0.5 * U - cz * U)
               for _k, _l, _s, gx, gy, h in stations
               for cx in (gx, gx + SIZE) for cy in (gy, gy + SIZE) for cz in (0, h)]
    minx, maxx = min(c[0] for c in corners), max(c[0] for c in corners)
    miny, maxy = min(c[1] for c in corners), max(c[1] for c in corners)
    # xshift buys room on the left flank, where the narrow layout hangs its labels.
    OX = (W - (maxx - minx)) / 2 - minx + xshift
    OY = TOP_PAD + (H - TOP_PAD - BOT_PAD - (maxy - miny)) / 2 - miny
    f_lbl, f_sub, f_hand = fs

    def iso(x, y, z=0.0):
        return (OX + (x - y) * COS30 * U, OY + (x + y) * 0.5 * U - z * U)

    def pth(pts):
        return " ".join(f"{'M' if i == 0 else 'L'} {p[0]:.1f} {p[1]:.1f}"
                        for i, p in enumerate(pts)) + " Z"

    def facep(pts, fill, w=1.0):
        return (f'<path d="{pth(pts)}" fill="{fill}" stroke="{TEAL}" stroke-width="{w}" '
                f'stroke-linejoin="round" vector-effect="non-scaling-stroke"/>')

    def slab(x, y, s, h):
        A, B, C, D = iso(x, y, h), iso(x + s, y, h), iso(x + s, y + s, h), iso(x, y + s, h)
        Cb, Bb, Db = iso(x + s, y + s, 0), iso(x + s, y, 0), iso(x, y + s, 0)
        return "\n".join([
            facep([B, C, Cb, Bb], RGT_F),        # right face (constant x+s)
            facep([D, C, Cb, Db], LFT_F),        # left  face (constant y+s)
            facep([A, B, C, D], TOP_F, 1.1),     # top face, drawn last
            f'<line x1="{C[0]:.1f}" y1="{C[1]:.1f}" x2="{Cb[0]:.1f}" y2="{Cb[1]:.1f}" '
            f'stroke="{INK}" stroke-width="1.2" vector-effect="non-scaling-stroke"/>',
        ])

    def top(x, y, h, u, v):
        return iso(x + u, y + v, h)

    sfx = "" if name == "wide" else "n"
    o = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-labelledby="isoT{sfx} isoD{sfx}" font-family="{MONO}">',
        f'<title id="isoT{sfx}">{TITLE}</title>',
        f'<desc id="isoD{sfx}">{DESC}</desc>',
        # The grid fades via a mask rather than a white overlay, so the illustration
        # keeps a transparent background and sits on any surface.
        f'<defs><radialGradient id="isoFade{sfx}" cx="50%" cy="52%" r="58%">'
        f'<stop offset="55%" stop-color="#fff"/><stop offset="100%" stop-color="#000"/>'
        f'</radialGradient><mask id="isoMask{sfx}">'
        f'<rect width="{W}" height="{H}" fill="url(#isoFade{sfx})"/></mask></defs>',
    ]

    # ---- blueprint ground grid ---------------------------------------------
    gi0, gi1, gj0, gj1 = grid
    o.append(f'<g stroke="{GRID}" stroke-width="1" vector-effect="non-scaling-stroke" '
             f'mask="url(#isoMask{sfx})">')
    for i in range(gi0, gi1):
        a, b = iso(i, gj0), iso(i, gj1)
        o.append(f'  <line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>')
    for j in range(gj0, gj1):
        a, b = iso(gi0, j), iso(gi1, j)
        o.append(f'  <line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>')
    o.append("</g>")

    # ---- conduits (drawn under the slabs) ----------------------------------
    o.append(f'<g stroke="{TEAL}" stroke-width="1" fill="none" opacity="0.7" '
             f'vector-effect="non-scaling-stroke">')
    mids = []
    for (_k1, _l1, _s1, x1, y1, h1), (_k2, _l2, _s2, x2, y2, h2) in zip(stations, stations[1:]):
        if name == "wide":     # leave the right face, enter the next left face
            a, b = iso(x1 + SIZE, y1 + SIZE * 0.5, h1 * 0.5), iso(x2, y2 + SIZE * 0.5, h2 * 0.5)
            offs = [(0, -4.0), (0, 4.0)]
        else:                  # portrait: run straight down between the plates
            a, b = iso(x1 + SIZE * 0.5, y1 + SIZE, h1 * 0.5), iso(x2 + SIZE * 0.5, y2, h2 * 0.5)
            offs = [(-4.0, 0), (4.0, 0)]
        for dx, dy in offs:
            o.append(f'  <path d="M {a[0]+dx:.1f} {a[1]+dy:.1f} L {b[0]+dx:.1f} {b[1]+dy:.1f}"/>')
        mids.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
    o.append("</g>")

    # ---- stations -----------------------------------------------------------
    for key, label, sub, gx, gy, h in stations:
        o.append(slab(gx, gy, SIZE, h))
        o.append('<g stroke-linecap="round" vector-effect="non-scaling-stroke">')

        if key == "goslin":                     # dialects converging on one name
            tgt = top(gx, gy, h, 2.15, 1.7)
            for v in (0.7, 1.35, 2.0, 2.65):
                a, e = top(gx, gy, h, 0.5, v), top(gx, gy, h, 1.05, v)
                o.append(f'  <line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{e[0]:.1f}" y2="{e[1]:.1f}" '
                         f'stroke="{TEAL}" stroke-width="2.2"/>')
                o.append(f'  <path d="M {e[0]+3:.1f} {e[1]:.1f} L {tgt[0]-3:.1f} {tgt[1]:.1f}" '
                         f'stroke="{FAINT}" stroke-width="0.9" fill="none"/>')
            c2 = top(gx, gy, h, 2.9, 1.7)
            o.append(f'  <line x1="{tgt[0]:.1f}" y1="{tgt[1]:.1f}" x2="{c2[0]:.1f}" '
                     f'y2="{c2[1]:.1f}" stroke="{GOLD_D}" stroke-width="3.4"/>')

        elif key == "creator":                  # a stick spectrum on the plate
            for i, (u, ht) in enumerate(((0.5, 0.66), (0.95, 0.20), (1.4, 0.36),
                                         (1.85, 0.15), (2.3, 0.30), (2.8, 0.48))):
                b0 = top(gx, gy, h, u, 2.6 - u * 0.5)
                col = GOLD_D if i in (0, 2, 4) else TEAL
                o.append(f'  <line x1="{b0[0]:.1f}" y1="{b0[1]:.1f}" x2="{b0[0]:.1f}" '
                         f'y2="{b0[1] - ht * U:.1f}" stroke="{col}" stroke-width="2.4"/>')
            a, b = top(gx, gy, h, 0.3, 2.75), top(gx, gy, h, 3.05, 1.36)
            o.append(f'  <line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
                     f'stroke="{FAINT}" stroke-width="0.9"/>')

        elif key == "space":                    # the structural space
            pts = [(0.75, 0.85), (1.05, 1.15), (0.8, 1.4), (1.3, 0.8),
                   (2.25, 1.05), (2.55, 1.4), (2.2, 1.6),
                   (1.55, 2.25), (1.9, 2.55), (1.35, 2.65), (2.8, 2.35)]
            cols = [TEAL] * 4 + [GOLD_D] * 3 + [INK] * 3 + ["#59b47d"]
            r = 3.1 if name == "wide" else 2.6
            for (u, v), col in zip(pts, cols):
                p = top(gx, gy, h, u, v)
                o.append(f'  <circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{col}" '
                         f'stroke="none"/>')

        else:                                   # the FAIR record: aligned rows
            for i in range(4):
                v = 0.75 + i * 0.62
                a, b = top(gx, gy, h, 0.55, v), top(gx, gy, h, 1.15, v)
                c, d = top(gx, gy, h, 1.45, v), top(gx, gy, h, (2.95, 3.05, 3.05, 2.65)[i], v)
                col = GOLD_D if i == 0 else TEAL
                o.append(f'  <line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
                         f'stroke="{col}" stroke-width="2.6"/>')
                o.append(f'  <line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{d[0]:.1f}" y2="{d[1]:.1f}" '
                         f'stroke="{FAINT}" stroke-width="1.7"/>')
        o.append("</g>")

        # Label placement. Wide: hung below the near corner. Narrow: set on the left
        # flank instead — below the near corner is exactly where the conduit and its
        # gold marker run, and the two would collide.
        if name == "wide":
            near = iso(gx + SIZE, gy + SIZE, 0)
            lx, ly, anchor = near[0], near[1] + 30, "middle"
            o.append(f'<line x1="{near[0]:.1f}" y1="{near[1]+3:.1f}" x2="{lx:.1f}" '
                     f'y2="{ly-13:.1f}" stroke="#c9d7da" stroke-width="1" '
                     f'vector-effect="non-scaling-stroke"/>')
        else:
            west = iso(gx, gy + SIZE, h * 0.5)
            lx, ly, anchor = west[0] - 12, west[1] - 2, "end"
            o.append(f'<line x1="{west[0]:.1f}" y1="{west[1]:.1f}" x2="{lx+4:.1f}" '
                     f'y2="{ly-4:.1f}" stroke="#c9d7da" stroke-width="1" '
                     f'vector-effect="non-scaling-stroke"/>')
        o.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="{f_lbl}" font-weight="600" '
                 f'fill="{INK}" text-anchor="{anchor}">{label}</text>')
        o.append(f'<text x="{lx:.1f}" y="{ly+14:.1f}" font-size="{f_sub}" fill="{FAINT}" '
                 f'text-anchor="{anchor}">{sub}</text>')

    # ---- the artefact handed from one station to the next -------------------
    for (cx, cy), what in zip(mids, HANDOFF):
        s = 5.5 if name == "wide" else 4.5
        if name == "wide":
            tx, ty, anchor = cx, cy - 15, "middle"
        else:                    # portrait: set the caption beside the conduit
            tx, ty, anchor = cx + 13, cy + 4, "start"
        o.append(f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="{f_hand}" fill="{MUTED}" '
                 f'text-anchor="{anchor}" stroke="#fff" stroke-width="3.5" '
                 f'paint-order="stroke">{what}</text>')
        o.append(f'<path d="M {cx:.1f} {cy-s:.1f} L {cx+s:.1f} {cy:.1f} L {cx:.1f} {cy+s:.1f} '
                 f'L {cx-s:.1f} {cy:.1f} Z" fill="{GOLD}" stroke="#fff" stroke-width="1.4"/>')

    o.append("</svg>")
    return "\n".join(o) + "\n"


BASE = str(IMG) + "/"
for nm, cfg in LAYOUTS.items():
    svg = build(nm, **cfg)
    fn = "lifs-tool-suite-isometric.svg" if nm == "wide" else "lifs-tool-suite-isometric-narrow.svg"
    with open(BASE + fn, "w") as fh:
        fh.write(svg)
    print(f"wrote {fn:42s} {len(svg.encode())/1024:5.1f} KB  ({cfg['W']}x{cfg['H']})")
