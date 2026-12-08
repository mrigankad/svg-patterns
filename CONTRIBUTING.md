# Contributing

## Adding a grid type
1. Describe the repeat step, the motif placement and the copies each crossing shape needs, in `references/grids-and-seams.md`.
2. Add a row to the tile size table if the grid needs a size outside 20 to 240.
3. If the grid cannot close in a square tile, say so in rule 14 of `SKILL.md` and in the "When not to act" list.

## Adding a palette recipe
Give the roles, a worked hex example and the two pattern contrast values (motif to ground and text to ground) measured with the WCAG formula. Add the recipe to `references/palettes.md`.

## Changing a checker rule
Edit `scripts/check_svg_tile.py` and keep it dependency-free (stdlib only) and exit 0 always. Then run both samples:

```sh
python -I scripts/check_svg_tile.py scripts/examples/tile.good.svg
python -I scripts/check_svg_tile.py scripts/examples/tile.bad.svg
```

The good sample must score 100 and the bad sample must keep its FAIL lines (non-square viewBox, a cut circle with no partner, five colours). Update the expected values in `references/worked-example.md` if they change.

## Style
Plain words, no em or en dashes, ASCII only in code. No monospace display faces in any swatch sheet. Examples are written fresh, not copied from client work, and carry no company or personal names.
