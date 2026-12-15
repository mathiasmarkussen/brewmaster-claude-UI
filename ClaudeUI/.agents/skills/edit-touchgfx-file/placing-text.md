# Placing text

A `TextArea`, and the text style of a `FlexButton`, draw their text from the top: the first line starts at `Y`, whatever the `Height`. There is no vertical alignment, and `Alignment` is horizontal only. A text box with the same `Y` and `Height` as a button therefore shows its text too high. Compute `Y` instead:

1. Get three numbers for the typography's font, in pixels:
   - **baseline**: from the top of the line to the baseline;
   - **cap height**: from the baseline to the top of the capitals;
   - **line height**: the height of one line.

   After `tgfx generate`, they are in `generated/fonts/src/Table_<font>_<size>_<bpp>bpp.cpp`, for example `Table_verdana_21_4bpp.cpp` for `verdana.ttf`, `Size` 21, `Bpp` 4. In PowerShell:

   ```powershell
   $t = [IO.File]::ReadAllText("generated/fonts/src/Table_verdana_21_4bpp.cpp")
   $m = [regex]::Match($t, 'touchgfx::\w+ \w+\(glyphs_\w+, (?:unicodelist_\w+, )?\d+, (\d+), (\d+),')
   "line height $($m.Groups[1].Value), baseline $($m.Groups[2].Value)"
   $caps = [regex]::Matches($t, '\{\s*\d+,\s*0x00(?:3[0-9]|4[1-9A-F]|5[0-9A]),\s*\d+,\s*\d+,\s*(\d+),') | ForEach-Object { [int]$_.Groups[1].Value }
   "cap height " + ($caps | Measure-Object -Maximum).Maximum
   ```

   The line height and baseline are the two numbers after the glyph count in the font's constructor call. The cap height is the largest `top` (fifth number) among the glyph rows of capitals `A`–`Z` and digits `0`–`9`. The file contains only the glyphs your texts use. Before the first generate, estimate: baseline ≈ `Size`, cap height ≈ 0.75 × `Size`; correct the values after generating.

2. Center the capitals in the box, ignoring descenders such as `g` and `y`:

   `Y = boxY + (boxHeight − capHeight) / 2 − (baseline − capHeight)`

   Each glyph is drawn from `Y + baseline − top`, so the capitals fill the rows from `Y + baseline − capHeight` to `Y + baseline − 1`. Round to the nearest pixel; a .5 can go either way. For a `TextButtonStyle`, the box is the button and `boxY` is 0. For a `TextArea` on a button, a row or next to an icon, use the box's `Y` and `Height` in the same parent.

3. Make a `TextArea` one line high (`Height` = line height) and, to center horizontally, as wide as the box (`X` = box `X`, `Width` = box `Width`) with the text's `Alignment="Center"`. `tgfx check` reports `text-clipped` if descenders reach below the `Height`. A `TextButtonStyle` spans the button's width from its `X`, so `X` 0 and a centered text center it.

Example: verdana 21 has baseline 21 and cap height 16, so the capitals start 5 px below `Y`. In a 54 px high button, `Y = (54 − 16) / 2 − 5 = 14`. Next to a 48 px icon at `Y` 100, `Y = 100 + (48 − 16) / 2 − 5 = 111`.

Use the same rule for every label, so that texts in a row of buttons line up. Different fonts per language have different metrics; see the `localization` recipe. A `ButtonWithLabel` centers its label by itself, using the line height. Check the result in a rendered frame: crop the button with `frame <path> <x> <y> <w> <h>` (see the `simulator-cli` skill) and compare the empty rows above the capitals and below the baseline. They should differ by at most 1 px.
