# Palette recipes for two and three colours

## The rule
A pattern uses two colours, or three at most. Four is a WARN, five is a FAIL in the checker. The background counts as one colour when it is set. A pattern is decoration under other content, so it needs contrast to be seen, but not so much that it competes with text.

## Contrast targets for a background pattern
Pattern is not text, so the text rules do not apply to the pattern itself. They apply to the text placed on top of it.
- Motif against background: 1.5:1 to 3:1. Lower reads as texture only on a large screen, higher competes with copy.
- Text on the pattern's background colour: 4.5:1 minimum, measured on the background colour, not on the motif colour.
- If the text sits on the motif colour anywhere, measure that pair too.

Measure with the WCAG formula, or with the same method used in `design-brief/scripts/check_brief.py`. Do not judge by eye.

## Recipe 1: ground, ink and one accent (three colours)
- Ground: the page colour, the largest area.
- Ink: the main motif, a dark tone of one hue.
- Accent: a second hue used on about a tenth of the motifs.
- Example: ground `#F4EFE6`, ink `#1F5C7A`, accent `#E07A5F`.
- Use when: the pattern must sit behind a brand or a product screen.

## Recipe 2: one hue at two steps and a ground (three colours)
- Ground: a light tint of the hue.
- Motif A: the hue at mid lightness.
- Motif B: the hue at dark lightness.
- Example: ground `#E8F1EE`, mid `#8FB8A0`, dark `#2F5D4A`.
- Use when: a calm, single-family look is wanted. Easy to keep harmonious.

## Recipe 3: two colours, ink on paper
- Ground: off-white or a pale neutral.
- Ink: one dark colour.
- Example: ground `#FAF8F3`, ink `#2B2B2B`.
- Use when: the pattern is a print texture or a document header. Two colours is the cheapest and most legible option.

## Recipe 4: two hues, one neutral (three colours)
- Two hues that are far apart on the wheel (for example, a blue and an ochre), plus a neutral to separate them.
- Example: ground `#F2EEE6`, blue `#1F5C7A`, ochre `#C98B2B`.
- Use when: a pattern needs two visible families. Keep the neutral as the largest area, so the two hues do not fight.

## Recipe 5: dark ground, light motif (two colours)
- Ground: a dark, slightly tinted neutral, not pure black.
- Motif: a light tint of one hue, not pure white.
- Example: ground `#1B2327`, motif `#4A6268`.
- Measure the motif against the ground (about 2.5:1 here, inside the pattern band) and the light text against the ground colour itself (needs 4.5:1).

## Colours to avoid in a background pattern
- Two saturated hues at the same lightness. They vibrate and tire the eye.
- A motif colour that is the same lightness as the ground. The pattern disappears on a bright screen and looks muddy on a dim one.
- More than one accent. The second accent is almost always a fourth colour in disguise.

## Writing the palette in the file
- Use six-digit lowercase or uppercase hex. The checker normalises both, and expands three-digit hex.
- Name each colour in a comment near the defs, for example `<!-- ground #F4EFE6, ink #1F5C7A -->`. Comments are ignored by the checker.
- Keep colours in the shapes, not in a `<style>` block, so the checker counts them directly. A `<style>` block is not read.

## The check
Count distinct colours in the output: fills, strokes and stop colours. The checker's colour line lists them. If it shows four, remove one or merge two close tones. If it shows five, the palette is not a palette yet.
