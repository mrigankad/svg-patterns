---
name: svg-patterns
description: |
  Makes seamless geometric SVG patterns: one square tile that repeats edge to edge with no visible join, built from a grid choice, one motif, a two or three colour palette and a tile size.
  Runs a checker that tests every shape crossing an edge for a partner on the opposite edge, counts colours, checks the square viewBox and file size.
  Use when someone says "seamless pattern", "SVG pattern", "repeating tile", "geometric pattern", "pattern tile" or "background pattern".
metadata:
  version: "1.0.0"
---

# SVG patterns

## Why it exists
Most background patterns look fine in the first screenshot and break when they repeat. A shape cut by the tile edge leaves a notch, a corner loses a quarter, or a hairline shows at the join. The fix is mechanical (copy every crossing shape to the opposite edge), but it is easy to skip, and nobody notices until the pattern is tiled across a full page.

This skill fixes the tile first and the look second. The grid and the tile size are chosen before any motif is drawn, the palette is kept to two or three colours so the pattern stays a background, and the checker proves the join before the swatch sheet is made.

## Working rules
- One square tile per pattern: viewBox `0 0 S S` with S a whole number. The checker FAILs a non-square viewBox.
- Every shape that crosses an edge has a partner on the opposite edge with the same span. Corners need four copies.
- Two colours, three at most. Four is a WARN, five is a FAIL. The background counts as one colour.
- Motifs are geometry only: no text, no raster images, no gradients, no filters.
- The checker is the test. Eyeballing one tile is not enough; a 3 by 3 preview is the second test.
- Paper is used only for the swatch sheet, not for the tile maths.

## How to work
1. **Write the use.** Say where the pattern goes (page background, card fill, divider, header band), the screen size it will tile across, and one mood word. A pattern behind text needs lower contrast than one on an empty hero.
2. **Choose the grid.** Pick square, half-drop, brick or triangle from `references/grids-and-seams.md`. Write the grid name and its repeat step. Hex lattices do not close in a square tile; see rule 14.
3. **Choose the motif.** One family, one to three primitive shapes (circle, rect, polygon, a simple path). Put it in the middle of the tile first.
4. **Choose the palette.** Take a recipe from `references/palettes.md`. Set two or three hex values with a role each. Measure motif against ground (1.5:1 to 3:1 band) and text against ground (4.5:1).
5. **Set the tile size.** Use the size table in `references/grids-and-seams.md`. Two or more motifs per tile, and the motif at least 2 px from any edge it does not cross.
6. **Make the seams.** List every shape whose box crosses an edge. Add its partner copies, four for a corner. Keep coordinates whole numbers.
7. **Build the swatch sheet in Paper.** Four to six swatches: each a tile at scale, a 3 by 3 tiled preview, and the palette hex labelled beside it. Screenshot it, fix alignment and label problems, then export if the tool allows.
8. **Check and fix.** Run `python -I scripts/check_svg_tile.py <tile.svg>`. Fix every FAIL first. For each WARN, decide to fix it or keep it and write one sentence on why. Run again until there are no FAILs and the score is at least 90. If the tile is a 3 by 3 preview with a visible seam, fix the seam even when the score is 100.
9. **Return the tile** with the checker output, the palette, the grid and the tile size.

## Output spec
- `tile.svg`: one square viewBox, two or three colours, geometry only, under 10 KB.
- The checker output: the OK, WARN and FAIL lines and the final score, with any kept WARN explained.
- A one-line summary: grid, tile size S, palette roles with hex values.
- The Paper swatch sheet: its file id, and a PNG in the skill's `assets/` folder only if the export tool allows it. Never overwrite files already there.
- The `<pattern>` snippet for the page, so the tile can be dropped in without the skill.

## 1. One square tile
Before: `viewBox="0 0 100 80"` (a banner pattern cut to the page width).
After: `viewBox="0 0 100 100"`. For a banner, repeat the square tile and crop in the page layout, not in the tile.
The checker reports a non-square tile as a FAIL because its repeat is not the same in both directions.

## 2. Pick the grid before the motif
Before: a flower drawn first, then squeezed into whatever spacing looks nice.
After: "Half-drop, step 100, motifs at (0,0) and (50,50)." The motif is then drawn to fit that cell.
The grid decides where the copies go, so it has to be fixed before the drawing starts.

## 3. Every crossing shape has a partner
Before: `<circle cx="94" cy="40" r="10"/>` in a 100 by 100 tile. The circle crosses the right edge with nothing on the left.
After: add `<circle cx="-6" cy="40" r="10"/>`, which touches the left edge with the same y-span. The checker names the circle and the missing edge when a partner is absent.

## 4. Corners need four copies
Before: one circle at `(0,0)` drawn in the tile. When tiled, the corner shows a quarter circle at each of four corners and nothing joins.
After: four circles at `(0,0)`, `(100,0)`, `(0,100)` and `(100,100)`, so every corner reads as a whole circle.
A corner shape crosses two edges, so it needs two partners plus the diagonal one.

## 5. Whole numbers on the edges
Before: `cx="0.333"` on the edge, which leaves a faint line at the join in some renderers.
After: `cx="0"` with the edge copy at `cx="100"`. Keep edge shapes on whole or half pixels.
A fractional edge can show as a hairline between tiles even when the geometry is correct.

## 6. Two colours, three at most
Before: a background, two blues, an ochre, a grey and a red for "variety".
After: ground `#F4EFE6`, ink `#1F5C7A`, accent `#E07A5F`. Three colours, each with a job.
The checker counts fills, strokes and stop colours. Four is a WARN and five is a FAIL.

## 7. Contrast for the pattern, not only for text
Before: a dark motif on a dark ground, which disappears on a bright screen, or a light motif that competes with the body copy placed on top.
After: motif against ground at 1.5:1 to 3:1, and the body text measured against the ground colour at 4.5:1 or above.
Measure with the WCAG formula. Do not judge a pattern by eye on one monitor.

## 8. Tile size fits the motif
Before: a 20 px motif in a 400 px tile, so the pattern shows one dot per 400 px and reads as a stamp.
After: a 20 px motif in a 60 px tile, with several motifs per tile, so the repeat is quiet.
Use the size table in `references/grids-and-seams.md`, then check the 3 by 3 preview.

## 9. Strokes count in the edge test
Before: a 12 px stroke on a circle centred on the edge, tested by its fill geometry only. The stroke clips at the join.
After: the stroke's half width is added to the box, so the partner copy is placed for the stroke too.
The checker adds half the stroke width to each side when a stroke is set.

## 10. Paths are approximations
Before: a curve path tested by eye and assumed to fit.
After: the checker reads the path's endpoints and control points, adds arc radii as padding, and reports "path box(es) approximate" in the seam line. Treat a seam result near an edge as a reason to check the 3 by 3 preview.
Control points can make the box slightly larger than the drawn curve, so a result that says FAIL on a path should be looked at, not just fixed blindly.

## 11. Colours in attributes or style
Before: colours set in a `<style>` block with class names, which the checker does not read.
After: `fill="#1F5C7A"` on the shape or a `style="fill:#1F5C7A"` attribute.
The checker reads attributes, inline style and parent group attributes. A `<style>` block is ignored, so colours there go uncounted.

## 12. Keep the file small
Before: a pattern exported from a drawing app with 400 nested groups and embedded fonts, 180 KB.
After: a flat file of shapes with a few groups, 2 to 6 KB.
The checker WARNs above 10 KB and FAILs above 50 KB. A pattern that size is a sign the motif is too detailed for a tile.

## 13. Test the tile tiled
Before: one tile looks right on its own, so it ships.
After: a 3 by 3 preview in the Paper swatch sheet, checked for chipped corners, joins that look like half shapes, and a straight run of identical motifs.
The checker catches cut shapes. The preview catches the look of the repeat, which the checker cannot judge.

## 14. Name the trade-off for triangles and hex
Before: a hex pattern forced into a square tile, with the lattice drawn at the wrong ratio so the rows drift.
After: "Hex lattice, not exact in a square tile: half-drop with hex-like motifs, step 100." Or, for an exact hex lattice, a rectangular tile with a sqrt(3) ratio, labelled as non-square, with the checker's square FAIL explained.
A square tile cannot hold a whole number of hex cells. Say which compromise is made.

## 15. No gradients, filters or raster
Before: a radial gradient on each motif for depth, which adds two stop colours and a hairline at the join on some screens.
After: a flat motif with one fill, or a second flat tone from the palette.
Gradients count stop colours in the palette check, and filters and images are not analysed by the checker.

## 16. The palette has one job each
Before: a palette of ground, ink, accent, a "highlight" and a "shadow", where the highlight and the shadow are both near the ground.
After: ground, ink and accent, with each value placed on a shape. A colour that is not on a shape is removed from the palette.
Five roles with three colours is a sign the palette is padded, not rich.

## 17. Name the swatch
Before: swatches labelled "Pattern A" and "Pattern B".
After: "Half-drop, step 100, ink and ground, 2 colours" and the hex values next to the tile. A designer should be able to rebuild the swatch from its label.
Hex values are written in full and uppercase in the labels.

## 18. Keep the tile repeatable
Before: the viewBox starts at `-50 -50`, so the drawing sits off-centre and the edge copies are hard to place by eye.
After: the viewBox starts at `0 0`, the drawing is centred on the tile, and every shape is inside the box or copied across the edge.
The checker supports an offset viewBox, but a zero origin makes the copies easy to place: the right-edge copy of a shape is always its left-edge position plus S. Keep the origin at zero.

## When not to act
- The user wants a photographic texture, noise or a raster grain. This skill makes vector geometry only.
- The user has a brand palette with exact hex values. Keep those colours and run the checker for count, seams and size only.
- A format needs a non-square tile (a ticker band, a 1:3 banner). Explain rule 1 and offer a square tile repeated in the layout, or a rectangular variant the checker will FAIL on purpose.
- The user asks for an exact hex lattice in a square tile. Explain rule 14 and offer the nearest option.
- The pattern must animate or respond to scroll. That is a front-end job; give the static tile and its `<pattern>` snippet only.

## What to return
- The tile file path and the grid, tile size S, and the palette with roles and hex values.
- The checker score, for example "Score: 100/100", and each kept WARN with one sentence on why.
- The Paper swatch sheet file id (and the PNG path if exported).
- One sentence naming any problem that could not be solved, such as a path box the checker could only approximate.

## References
- `references/grids-and-seams.md`: the five grid types, tile size table, the seam steps with before and after SVG, and how to test the join by eye.
- `references/palettes.md`: five palette recipes for two and three colours, pattern contrast targets, and colours to avoid.
- `references/worked-example.md`: a full corner-dot and diamond tile built step by step, its checker result, a failing version and a `<pattern>` preview.
- `scripts/check_svg_tile.py`: dependency-free checker. Run `python -I scripts/check_svg_tile.py tile.svg`. Samples are in `scripts/examples/`.
