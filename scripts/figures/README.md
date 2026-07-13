# Landing-page figures

The SVGs in `static/img/` used by the landing-page diagrams are **generated**, not
hand-edited. Change the script, re-run it, commit both the script and the SVG.

```sh
python3 scripts/figures/gen_goslin.py       # Goslin: one lipid at four levels of certainty
python3 scripts/figures/gen_lipidspace.py   # LipidSpace: structural space + three lipidomes
python3 scripts/figures/gen_spectrum.py     # LipidCreator: in-silico MS/MS spectrum
python3 scripts/figures/gen_isometric.py    # LIFS tool suite: isometric blueprint
```

`gen_lipidspace.py` needs `numpy`. The others need only the standard library.
Output is deterministic (the RNG is seeded), so re-running without edits leaves the
SVGs byte-identical.

## Why each figure exists in two widths

Every generator emits a wide variant and a `-narrow` variant, and the page selects
between them with `<picture><source media="(max-width: 760px)">`. A 660- or
1044-px-wide SVG scaled down into a ~330px phone column renders its labels at about
5px, which is unreadable — so the narrow variants are *authored* at phone width
(text stays at its intended size, the three lipidome panels stack, the isometric
pipeline runs vertically) rather than merely scaled.

## The visual grammar

Held across all four landing-page diagrams:

| | meaning |
|---|---|
| **gold** | the canonical artefact a stage produces and hands to the next — and, in the Goslin figure, the one new fact a level pins down |
| **teal** | computation — what the tool itself does |
| **dashed** | input, in whatever shape it happened to arrive — and, in the Goslin figure, structure that the level does *not* resolve |

## The categorical palette

The five lipid-category colours in the LipidSpace figures are OKLCH-derived and
pass a colour-blindness/contrast validation (lightness band, chroma floor, adjacent
CVD separation ≥ 12 ΔE):

| | | |
|---|---|---|
| GP | `#0090a9` | glycerophospholipids |
| GL | `#d4a73e` | glycerolipids |
| SP | `#075a8e` | sphingolipids |
| ST | `#59b47d` | sterols |
| FA | `#af5331` | fatty acyls |

They are deliberately more saturated than the house petrol/teal (`--teal`, `--gold`),
which are too desaturated to carry categorical identity in a scatter plot. Keep the
house colours for UI chrome and these for data. Two of the five sit below 3:1
contrast on white, which is why every cluster in the figures is **directly labelled**
— do not remove those labels in favour of a legend alone.

## The Goslin molecule

`gen_goslin.py` draws a real skeletal formula of PC 16:0/18:1(9Z) — phosphocholine head
group, glycerol backbone, both ester carbonyls, a 16-carbon saturated chain at sn-1 and an
18-carbon chain at sn-2 whose C9=C10 double bond is drawn flat with the tail dropped, which
is how a Z (cis) bond reads in a lipid figure.

The same molecule is redrawn at each of the four shorthand levels, with whatever that level
cannot resolve replaced by grey dashed geometry. If you change a chain length or the
double-bond position, change it in `LEVELS` / the `acyl()` bond counts — the carbonyl carbon
is C1, so an *n*-carbon chain is `n - 1` bonds, and a C9=C10 bond is `cis_at=8`.

At phone width the head group collapses to a labelled "PC" badge: the full phosphocholine
becomes an illegible tangle below ~400px, and the chains are what the levels are actually
about. Text inside the molecule is pre-multiplied by `TS = 1/SCALE` so it lands at its
intended pixel size after the group is scaled — the row chrome outside the group must stay
at `TS = 1`.
