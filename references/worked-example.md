# Worked example: a corner-dot and diamond tile

This example builds the sample at `scripts/examples/tile.good.svg` from scratch. It follows the loop in SKILL.md: grid, motif, palette, size, seams, check.

## 1. Grid and size
- Grid: square grid, one motif at the centre and four partial motifs at the corners.
- Tile: viewBox `0 0 100 100`. The repeat is 100 px, which suits a 20 to 40 px motif.
- Palette: three colours.
  - Ground `#F4EFE6` (paper, the largest area)
  - Ink `#1F5C7A` (dots at the corners)
  - Sage `#8FB8A0` (a diamond at the centre)

Contrast check for the background pattern: the ink dots on the ground measure 6.4:1, above the 1.5:1 to 3:1 band for a pattern, so a little heavier than a texture. Reduce the dot colour to a lighter blue if the pattern competes with text. The sage diamond on the ground measures 1.9:1, just inside the band.

## 2. Motif
- Four corner dots, radius 12, centred on the corners (0,0), (100,0), (0,100), (100,100).
- One sage diamond, points (50,30) (70,50) (50,70) (30,50), inside the tile, so no copies needed.

## 3. Seams
The dots sit on the corners, so each one crosses two edges. The corner dot at (0,0) crosses the left and top edges. Its partners are the dot at (100,0) on the right edge and the dot at (0,100) on the bottom edge. The dot at (100,100) closes the corner. Four dots, each with partners, is the complete set.

The diamond does not cross any edge, so it needs no copies.

## 4. The file
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
  <rect width="100" height="100" fill="#F4EFE6"/>
  <g fill="#1F5C7A">
    <circle cx="0" cy="0" r="12"/>
    <circle cx="100" cy="0" r="12"/>
    <circle cx="0" cy="100" r="12"/>
    <circle cx="100" cy="100" r="12"/>
  </g>
  <polygon points="50,30 70,50 50,70 30,50" fill="#8FB8A0"/>
</svg>
```

## 5. Check
```
python -I scripts/check_svg_tile.py scripts/examples/tile.good.svg
```
Result: 5 OK lines, no WARN, no FAIL, 3 colours, score 100/100.

## 6. What the failing version looks like
`scripts/examples/tile.bad.svg` breaks three rules at once:
- The viewBox is `0 0 100 80`, not square. The checker FAILs the shape rule and the seam rule runs on a non-square box.
- A circle at `cx="94" r="10"` crosses the right edge and has no partner on the left edge. The checker names the circle and the edge.
- Five colours (ground, ink, terracotta, sage, dark grey). The checker FAILs the palette rule.

Fixes, in order: make the viewBox square, add a copy of the circle at `cx="-6"` (its left-edge partner), and remove one colour (drop the dark grey and use the ink).

## 7. Preview as a tiled field
The checker is the test. The preview is for the eye. Wrap the tile in a pattern and fill a larger rectangle:

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400">
  <defs>
    <pattern id="tile" width="100" height="100" patternUnits="userSpaceOnUse">
      <!-- paste the tile's children here: the rect, the group and the polygon -->
    </pattern>
  </defs>
  <rect width="400" height="400" fill="url(#tile)"/>
</svg>
```

Look for a chipped corner or a straight run of identical motifs. The corner dots should read as one dot each, joined across the seam, not as a half dot on each side.

## 8. Variations to try next
- Move the corner dots to edge midpoints (50,0), (100,50), (50,100), (0,50). Each then crosses one edge, and the partner rule still applies.
- Replace the diamond with a half-drop: motifs at (0,0) and (50,50), each with its copies.
- Use recipe 2 from `palettes.md` (one hue at two steps and a ground) for a calmer result.
