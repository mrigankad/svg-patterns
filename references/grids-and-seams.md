# Grids, tile construction and seams

## The tile is one cell of the repeat
A seamless pattern is a single square tile that repeats edge to edge in both directions. Every visible line of the pattern lives inside the tile or crosses one of its edges. A shape that crosses an edge must be drawn again on the opposite edge, shifted by the tile size, so the two halves join when the tiles sit side by side. The checker in `scripts/check_svg_tile.py` tests this with bounding boxes.

Work in a fixed coordinate system: viewBox `0 0 S S`, with S a whole number (100, 120, 200). Whole numbers keep shape edges on pixel boundaries and stop hairline gaps at the join.

## Grid types

### 1. Square grid
- One motif per cell, placed at the centre, or at the four corners so each corner is shared by four tiles.
- Repeat step: S in x and S in y.
- Corner motifs need four copies in the tile (one per corner), each crossing both edges. Forgetting one corner is the most common seam bug.
- Best for: plaid-like dots, crosses, squares, grids, checker-style marks.

### 2. Half-drop (centred square lattice)
- Each row is offset by half a cell from the row above, so motifs sit in a diamond lattice.
- A square tile holds it exactly: motifs at (0, 0) and (S/2, S/2) with their edge copies. Rows then alternate between x = 0 and x = S/2, and the repeat is S in both directions.
- Each motif at a corner needs four copies. The motif at (S/2, S/2) is inside the tile and needs none unless it is large.
- Best for: scales, fish-scale rows, diamond field, wallpaper-like repeats.

### 3. Brick (offset rows of rectangles)
- Rows of rectangular cells, each row shifted by half a cell width.
- In a square tile with two rows: cell width S/2, row height S/2, and the second row shifted by S/4. Motifs at (0, 0), (S/2, 0), (S/4, S/2), (3S/4, S/2).
- A motif at the left edge (x = 0) that is wider than a cell needs a copy at x = S.
- Best for: tiles, stonework, woven or ribbed fills.

### 4. Triangle grid (square split by a diagonal)
- A square split by one diagonal gives two right isosceles triangles. Four such squares make a triangle lattice that fits a square tile exactly.
- Triangles on the tile edges are cut, so each edge triangle needs its partner on the opposite edge.
- Best for: sawtooth, zig-zag, folded paper, faceted fills.

### 5. Hexagonal grid (not an exact square tile)
- A hex lattice has a 60 degree or 120 degree geometry. Its primitive cell is a rhombus or a rectangle with a sqrt(3) ratio, and no finite square contains a whole number of hex cells.
- Option A: use a half-drop with a hex-like motif (six points drawn inside a diamond cell). Visually close, exact in a square tile.
- Option B: use a rectangular tile with the sqrt(3) ratio. The checker then fails the square rule on purpose. Say so in the output and keep the file for a non-square use.

## Choosing the tile size
| Motif size | Tile size | Notes |
|---|---|---|
| dots, 2 to 4 px | 20 to 40 | reads as texture; keep the count per tile at 1 or 2 |
| small icons, 8 to 16 px | 40 to 60 | one motif per tile |
| geometric marks, 20 to 40 px | 80 to 120 | the most common range for backgrounds |
| large drawn forms | 160 to 240 | fewer repeats; check the seam on a 3 by 3 preview |

Rules of thumb:
- The tile should show two or more motifs, so the eye does not read it as a single stamped shape.
- Keep the motif at least 2 px from the tile edge when it is not crossing the edge.
- Pick S so the screen repeat is not an obvious multiple of the page grid. A 100 px repeat on a 1200 px page is fine; a 96 px repeat on a 96 px grid looks like a stamp.

## How seams are made, step by step
1. Draw the motif in the middle of the tile first. Keep it inside the box.
2. Find every shape whose box crosses an edge. Write down its box (x0, y0, x1, y1).
3. For each crossing shape, add a copy translated by S on the opposite side. A shape crossing the left edge gets a copy at +S on x. A shape crossing the top edge gets a copy at +S on y.
4. For a shape that crosses two edges (a corner), add the copies for both axes and the diagonal copy. Four in total.
5. Check that every copy that crosses an edge has a partner with the same span on the other edge. For a left-right pair, the y-span must match. For a top-bottom pair, the x-span must match.
6. Run the checker. Any FAIL line names the shape and the edge that lacks its partner.

Before (a circle at the corner, no copies, a visible notch when tiled):
```svg
<circle cx="0" cy="0" r="12"/>
```

After (four copies, each crossing two edges, so the corner joins on all sides):
```svg
<circle cx="0" cy="0" r="12"/>
<circle cx="100" cy="0" r="12"/>
<circle cx="0" cy="100" r="12"/>
<circle cx="100" cy="100" r="12"/>
```

## Strokes, paths and clipping
- A stroke extends past the geometry by half its width. Add half the stroke width to any edge test. The checker does this for shapes with a stroke.
- Paths need copies just like circles. Repeat the element with `transform="translate(100 0)"`, or repeat the `d` data with shifted coordinates. The checker reads `transform` on the element and on its parent groups, so the first form is easier to audit.
- Do not rely on `clip-path` to hide overhang. The clip hides the part outside the tile, but the part inside still needs a partner. Clipping and copying are both needed for shapes that are cut.
- Keep coordinates integer or half-integer where possible. Fractional edges can leave a visible hairline between tiles in some renderers.

## Testing the seam by eye
Tile the sample in a 3 by 3 preview. Look for three things: a shape cut at the join, a corner that looks chipped, and a repeat that shows a straight line of identical shapes. The checker catches the first two. The third is a design choice, but it is the one that makes a pattern look like a stamp.
