<p align="center"><img src="assets/logo.png" width="88" alt="svg-patterns logo"></p>
<h1 align="center">svg-patterns</h1>
<p align="center">Makes seamless geometric SVG patterns and checks that every edge wraps cleanly.</p>
<p align="center"><a href="https://github.com/mrigankad/svg-patterns/releases"><img src="https://img.shields.io/github/v/release/mrigankad/svg-patterns?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="svg-patterns"></p>
## What it does
Makes seamless geometric SVG patterns: one square tile that repeats edge to edge with no visible join, built from a grid choice, one motif, a two or three colour palette and a tile size. Runs a checker that tests every shape crossing an edge for a partner on the opposite edge, counts colours, checks the square viewBox and file size. Use when someone says "seamless pattern", "SVG pattern", "repeating tile", "geometric pattern", "pattern tile" or "background pattern".

## How it works
1. **Write the use.** Say where the pattern goes (page background, card fill, divider, header band), the screen size it will tile across, and one mood word. A pattern behind text needs lower contrast than one on an empty hero.
2. **Choose the grid.** Pick square, half-drop, brick or triangle from `references/grids-and-seams.md`. Write the grid name and its repeat step. Hex lattices do not close in a square tile; see rule 14.
3. **Choose the motif.** One family, one to three primitive shapes (circle, rect, polygon, a simple path). Put it in the middle of the tile first.
4. **Choose the palette.** Take a recipe from `references/palettes.md`. Set two or three hex values with a role each. Measure motif against ground (1.5:1 to 3:1 band) and text against ground (4.5:1).
5. **Set the tile size.** Use the size table in `references/grids-and-seams.md`. Two or more motifs per tile, and the motif at least 2 px from any edge it does not cross.
6. **Make the seams.** List every shape whose box crosses an edge. Add its partner copies, four for a corner. Keep coordinates whole numbers.
7. **Build the swatch sheet in Paper.** Four to six swatches: each a tile at scale, a 3 by 3 tiled preview, and the palette hex labelled beside it. Screenshot it, fix alignment and label problems, then export if the tool allows.
8. **Check and fix.** Run `python -I scripts/check_svg_tile.py <tile.svg>`. Fix every FAIL first. For each WARN, decide to fix it or keep it and write one sentence on why. Run again until there are no FAILs and the score is at least 90. If the tile is a 3 by 3 preview with a visible seam, fix the seam even when the score is 100.
9. **Return the tile** with the checker output, the palette, the grid and the tile size.

## Install
```sh
git clone https://github.com/mrigankad/svg-patterns ~/.claude/skills/svg-patterns
```
Restart Claude Code, then ask for it by name or run `/svg-patterns`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_svg_tile.py scripts/examples/tile.bad.svg
```

## The rules (18)
| # | Rule |
|---|---|
| 1 | One square tile |
| 2 | Pick the grid before the motif |
| 3 | Every crossing shape has a partner |
| 4 | Corners need four copies |
| 5 | Whole numbers on the edges |
| 6 | Two colours, three at most |
| 7 | Contrast for the pattern, not only for text |
| 8 | Tile size fits the motif |
| 9 | Strokes count in the edge test |
| 10 | Paths are approximations |
| 11 | Colours in attributes or style |
| 12 | Keep the file small |
| 13 | Test the tile tiled |
| 14 | Name the trade-off for triangles and hex |
| 15 | No gradients, filters or raster |
| 16 | The palette has one job each |
| 17 | Name the swatch |
| 18 | Keep the tile repeatable |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/grids-and-seams.md` | grids and seams |
| `references/palettes.md` | palettes |
| `references/worked-example.md` | worked example |
| `scripts/check_svg_tile.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
