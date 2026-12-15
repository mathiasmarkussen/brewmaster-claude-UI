# Design assets: colors, images, fonts and effects

This recipe explains how a design (a mockup, design tokens or a web-style handoff) maps to TouchGFX assets, and what the asset tools do with colors, images and fonts. Read it before you add images or fonts, or when the result on the display differs from the design. Section 6 is a short example that extends [basic-app.md](basic-app.md).

**Contents:** 1. Mapping a design to TouchGFX · 2. Colors on the display · 3. Images · 4. Fonts · 5. Effects that have no widget · 6. Example: a card with a shadow.

**Gotchas** (details below):

- Dithering turns a flat color in an image into a pattern that differs from a Box of the same color. Snap the colors (section 2) or turn dithering off for that image (section 3).
- A large, mostly flat ARGB8888 image costs width × height × 4 bytes of flash. Draw flat areas with a Box, use a 9-slice (section 5), or convert the image to L8 or RGB565 (section 3).

## 1. Mapping a design to TouchGFX

| Design | TouchGFX |
| --- | --- |
| Color `#0C202C` | `"Color": { "Red": 12, "Green": 32, "Blue": 44 }`. The display may show fewer colors; see section 2. |
| Opacity | `Alpha`, 0–255, on Box, Image, TextArea and most other widgets. Anything below 255 is blended in every frame. |
| Font family, weight and size | One static font file per weight in `assets/fonts`, and one typography for each font and size; see section 4. |
| Line height | TextArea `LineSpacing`: extra pixels between lines. |
| Letter spacing, ligatures, OpenType features | Not supported; see section 4. |
| Spacing, padding, size | `X`, `Y`, `Width`, `Height` in pixels. There is no general layout engine such as CSS flexbox. A `ListLayout` places its children one after another, horizontally or vertically, and a `ScrollList` or `ScrollWheel` places its items. |
| Repeated element (card, list row) | A custom container; see [components.md](components.md). |
| Corner radius, shadow, gradient, blur | No widget property. See section 5. |
| Icons and illustrations | PNG images in `assets/images`, or SVG; see section 3 and [vector-graphics.md](vector-graphics.md). |

## 2. Colors on the display

Designs use 24-bit color. Many displays use a 16-bit RGB565 framebuffer, which keeps 5 bits of red, 6 of green and 5 of blue. TouchGFX reduces colors in two different ways:

- **Widgets** (Box, BoxWithBorder, TextArea, FlexButton styles) drop the low bits: 3 bits of red and blue, and 2 bits of green. `(12, 32, 44)` is shown as `(8, 32, 40)`.
- **Images** are converted by the image converter. It rounds to the nearest level and, with dithering on, spreads the rounding error over neighboring pixels. A flat `(22, 52, 70)` in a PNG is shown as a pattern of `(24, 52, 74)` and `(16, 52, 66)`, while a Box of the same color is `(16, 52, 66)` everywhere.

So an image area and a Box with the same design color can look different, and the edge between them can be visible. Fixes, in order of preference:

1. Draw flat surfaces with Box, BoxWithBorder or FlexButton styles, not with images.
2. Snap colors that you draw into images to values the display shows exactly: `(r & 0xF8, g & 0xFC, b & 0xF8)` for RGB565. They need no rounding and are not dithered, and gradients are still dithered. Use the snapped values in the `.touchgfx` file too.
3. Turn dithering off for an image whose flat colors you cannot change (section 3). Its gradients then show steps.

Dark gradients show the fewest levels: on RGB565, red and blue have only 32 steps, so a soft shadow on a dark background can get visible bands or an outline.

Colors that are close in the design can become the same color on the display, for example a pressed state that is only slightly darker than the released state. `tgfx check` reports such colors as `rgb565-colors-merge`. Make them differ by at least 8 in red or blue, or 4 in green.

## 3. Images

Put PNG files in `assets/images`. The image converter turns them into C++ arrays when you run `tgfx generate`. Image settings are in `TouchGFX/application.config`, under `image_configuration`. Designer writes this file from its Config view (Default Image Configuration) and its Images view; you can also edit it by hand. A new project has:

```json
"dither_algorithm": "2",
"alpha_dither": "yes",
"opaque_image_format": "RGB565",
"nonopaque_image_format": "ARGB8888",
"images": {}
```

### Opaque and transparent images

An image is opaque only if every pixel has alpha 255. One pixel with lower alpha makes the whole image non-opaque, so it gets `nonopaque_image_format`. Opaque images are smaller and faster: they are copied, not blended, and TouchGFX does not draw what is behind them. Remove alpha from images that do not need it, and crop transparent borders.

### Formats

The format sets the size in flash and the drawing speed. Use formats that the framebuffer format of the project supports.

| Format | Transparency | Bytes per pixel | Use |
| --- | --- | --- | --- |
| RGB565 | no | 2 | Opaque images on a 16-bit display. |
| RGB888 | no | 3 | Opaque images on a 24-bit display. |
| ARGB8888 | yes | 4 | Images with soft edges or shadows. Blended in every frame. |
| L8_RGB565, L8_RGB888, L8_ARGB8888 | only L8_ARGB8888 | 1 + palette | Images with at most 256 colors, such as icons and flat graphics. |
| ARGB2222 and the other 2222 formats | yes | 1 | 8-bit displays. |
| GRAY4, GRAY2, BW, BW_RLE | no | 1/2 to 1/8 | Displays with few bits per pixel. |
| COMPRESSED_RGB565, COMPRESSED_RGB888, COMPRESSED_ARGB8888 | as the base format | varies | Large images when flash is short. |

Size in flash = width × height × bytes per pixel. A full-screen RGB565 image on 800 x 480 takes 750 KB, so do not put large flat areas into images; use a Box behind a small image instead.

### Compression

- `l8_compression` compresses L8 images: `"no"`, `"yes"` (chooses the method), `"L4"`, `"RLE"` or `"LZW9"`.
- `rgb_compression` (`"yes"` or `"no"`) compresses RGB and ARGB images. Conversion fails if the image does not get below 90 % of its size.
- Compressed images are slower to draw. They cannot be used with TextureMapper, ScalableImage, the needle and arc of a Gauge, graph area fills, AnalogClock hands, Circle, Line, Shape, CircleProgress or LineProgress.
- **Enable the decompression code.** On some targets, image decompression is an optional framework feature, listed under `Application.FrameworkFeatures` in the `.touchgfx` file (Designer: Config, Framework Features). If the feature for the compression you use is not enabled, nothing reports an error, but the image is not drawn on the target. Check it before compressing images, and look at the images on the target.

### Dithering

`dither_algorithm` controls how a color that the display cannot show is spread over neighboring pixels:

| Value | Algorithm | Result |
| --- | --- | --- |
| `"0"` | None | Each pixel is rounded on its own. Gradients show steps. Flat areas match widgets. |
| `"1"` | Floyd-Steinberg | Fine pattern, a little less sharp. |
| `"2"` | Jarvis-Judice-Ninke | Coarser pattern, sharper. The default. |
| `"3"` | Stucki | Similar to Jarvis-Judice-Ninke. |

`alpha_dither` (`"yes"` or `"no"`) also dithers the alpha channel, which smooths soft edges in formats with few alpha bits.

### Per-image settings

Settings for one image go in `images`, keyed by the file name relative to `assets/images`. An image can set `format`, `dither_algorithm`, `alpha_dither`, `layout_rotation`, `section`, `extra_section`, `l8_compression` and `rgb_compression`:

```json
"images": {
  "logo.png": { "format": "L8_ARGB8888", "l8_compression": "yes" },
  "panel.png": { "dither_algorithm": "0" }
}
```

`section` and `extra_section` choose the linker sections for the pixel data and the palette. The default is `ExtFlashSection`. Run `tgfx generate` after you change `application.config` or an image.

**Designer caveat:** When `format` is omitted, Designer may disable the compression selector and hide an explicit `"rgb_compression": "yes"` even though the converter can honor it. Set `format` alongside the override to the image's effective format, preserving alpha. After generation, verify the format and compression in the generated image declaration.

## 4. Fonts

### Font files

- Put `.ttf` or `.otf` files in `assets/fonts`, and keep the font license next to them.
- Use one static file per weight, such as `Name-Regular.ttf` and `Name-SemiBold.ttf`. Do not use variable fonts: fontconvert reads them without an error, but always renders the default instance (often Regular). A typography has no weight attribute.
- A font file name may contain only letters, digits, `_`, `-` and `.`. Designer does not list other files, and a typography that uses one fails `tgfx check` with "Font may not be unset".

### Typographies

Typographies are in `assets/texts/texts.xml`. Each one is a font file at one size:

```xml
<Typography Id="Body" Font="Name-Regular.ttf" Size="21" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" WildcardCharacterRanges="0-9" WildcardCharacters=" .-" EllipsisCharacter="…" />
```

- `Size` is the font size in pixels, as in CSS. The rendered line height is larger and depends on the font; it is in `generated/fonts/src/Table_*.cpp` after `tgfx generate`. Make TextAreas at least that high.
- `Bpp` is the anti-aliasing depth: `1` (no anti-aliasing), `2`, `4` (the usual choice) or `8`. Each glyph pixel takes `Bpp` bits of flash.
- Only characters used in texts are generated. Characters that are only set at run time, in wildcards, must be listed in `WildcardCharacters` or `WildcardCharacterRanges`. A missing character is drawn as `FallbackCharacter`.
- `EllipsisCharacter` is drawn when a text is cut off by a TextArea with wide text action.
- A typography can be overridden for one language, for example to use a font with other scripts.
- `IsVector="yes"` makes a vector font: all sizes share one set of outlines, which saves flash but costs CPU time when drawing. It needs the Vector Rendering and Vector Fonts features in STM32CubeMX and a 16, 24 or 32 bpp framebuffer. Avoid it for animated text.

### OpenType features

fontconvert applies kerning and the shaping features of Indic scripts only. It ignores all other OpenType features, including ligatures (`liga`, `calt`), stylistic sets and tabular digits (`tnum`). Letter spacing is not supported.

Tabular digits matter for values that change, because proportional digits make a centered number move when it changes. Options:

- Use a font whose default digits are tabular, such as Verdana, Arial or Segoe UI. Check the font: many UI fonts have proportional default digits.
- Use left or right alignment, so one edge of the value stays in place.
- Use a modified copy of the font that maps the digits to its tabular glyphs, if the font license allows modified copies. Give the copy a new file name.

## 5. Effects that have no widget

TouchGFX has no rounded box, shadow, blur, 9-slice image or gradient property. Options, from cheapest to most flexible:

| Technique | Cost | Limits |
| --- | --- | --- |
| Bake the effect into an opaque image drawn on the known background | 2 or 3 bytes per pixel, copied, not blended | The background behind it must be flat and must not change. |
| Bake it into a transparent ARGB8888 image | 4 bytes per pixel, blended in every frame | Works on any background. Faint edges can band on dark RGB565 backgrounds. |
| Build it from small corner images and Boxes (a manual 9-slice) | Small | More widgets; put them in a custom container. |
| TiledImage | Small | Repeats one image; good for textures. |
| SVG image (`rect` with `rx`, `linearGradient`) | Small in flash, CPU time to draw | See [vector-graphics.md](vector-graphics.md) for the supported SVG subset. |
| Canvas widgets (Circle, Line, Shape) with a gradient painter | Small in flash, CPU time to draw | Gradient painters are set in user code. |

For baked images, render at the final pixel size, snap flat colors (section 2) and keep margins small. Generate them with a script kept in the project, for example in `TouchGFX/design/`, so they can be rebuilt when the design changes.

## 6. Example: a card with a shadow

This adds a card with a soft shadow behind the Target value on the Main screen of [basic-app.md](basic-app.md). The shadow is baked into an opaque image on the background color, and a Box draws the card face. The script needs Python 3 and Pillow (`pip install pillow`). Run it from the `TouchGFX` folder. If Python is not installed, ask the user to install it rather than rewriting the script in another language. For standard widget images such as sliders, toggle switches, buttons and icons, the built-in theme images need no script at all; see "Built-in images" in [widgets.md](widgets.md).

`design/make_card.py`:

```python
from PIL import Image, ImageDraw, ImageFilter


def snap565(color):
    r, g, b = color
    return (r & 0xF8, g & 0xFC, b & 0xF8)


BACKGROUND = snap565((12, 32, 44))    # screen background color
CARD_W, CARD_H = 400, 128             # card size on the screen
OFFSET_Y, BLUR, OPACITY = 6, 20, 0.6  # CSS box-shadow: 0 6px 20px rgba(0, 0, 0, 0.6)
MARGIN = 32                           # at least BLUR + OFFSET_Y

size = (CARD_W + 2 * MARGIN, CARD_H + 2 * MARGIN)
mask = Image.new("L", size, 0)
ImageDraw.Draw(mask).rectangle((MARGIN, MARGIN + OFFSET_Y, MARGIN + CARD_W - 1, MARGIN + CARD_H - 1 + OFFSET_Y),
                               fill=round(255 * OPACITY))
mask = mask.filter(ImageFilter.GaussianBlur(BLUR / 2))
card = Image.composite(Image.new("RGB", size, (0, 0, 0)), Image.new("RGB", size, BACKGROUND), mask)
card.save("assets/images/card.png")
```

The script writes the opaque 464 x 192 image `assets/images/card.png`. Insert these components into the Main screen directly after `background`, so the texts are drawn on top:

```json
{ "Type": "Image", "Name": "card", "X": 168, "Y": 164, "Width": 464, "Height": 192, "RelativeFilename": "card.png" },
{ "Type": "Box", "Name": "cardFace", "X": 200, "Y": 196, "Width": 400, "Height": 128, "Color": { "Red": 16, "Green": 52, "Blue": 64 } }
```

The image is at the card position minus `MARGIN`. `cardFace` uses the snapped value of the design color `(22, 52, 70)`.

Notes:

- **Z-order.** An opaque image covers its whole rectangle, including the margin. Components before it in the list are hidden, so put it directly after the background.
- **Rounded corners.** Draw the face into the image too, with `rounded_rectangle` in a snapped color, and delete `cardFace`. Use the same radius for the shadow mask.
- **Moving cards.** If the card moves over other content, generate a black image with only alpha instead, and accept the ARGB8888 cost from section 5.
- **Many cards.** Put the image and the Box in a custom container; the image is stored once.

Run `tgfx check`, `tgfx generate` and `tgfx compile --simulator`, then run this session with the `simulator-cli` skill:

```
frame main_card.png
crc 626 230 6 40
crc 700 230 6 40
crc 210 200 40 16
crc 550 200 40 16
quit
```

- `main_card` shows the Target card with a soft shadow below it, and no text is hidden.
- The first two `crc` replies are equal: the margin of `card.png` matches the background Box. If they differ, a color in the image is not snapped.
- The last two `crc` replies are equal: the card face is flat.
- Look at `main_card.png`. The shadow has no outline or bands.

### Transparent shadows on RGB565

Even with an ARGB8888 sprite, the blended result is quantized to RGB565. If a transparent shadow bands and conversion dithering textures the flat face, turn off color dithering for that image (`"dither_algorithm": "0"`) and dither only the shadow's opacity in the asset script. This is separate from `alpha_dither`, which targets formats with few alpha bits.

1. Blur the shadow mask on a padded canvas, then crop it to the sprite bounds. Fade the outer tail to zero inside the margin so the crop does not leave a visible edge.
2. Apply a small ordered pattern (for example, a centered 4 x 4 Bayer matrix) to the intermediate alpha values in the blurred mask. Leave fully transparent and fully opaque pixels alone. Start with enough variation to span about one RGB565 step after blending on the intended background. Apply the mask to the shadow color before drawing the unchanged face over it.
3. Compare the same simulator crop before and after at 1:1, with the same framebuffer format, theme, widget state and animation position. Repeat for light and dark themes and released and pressed states where applicable. Look for bands, hard edges and visible dither texture. Use a regional `crc` to confirm unchanged flat fills, not to judge shadow quality.

## Further reading

- [Color formats](../../../../docs/basic-concepts/color-formats.md)
- [Image formats](../../../../docs/development/ui-development/touchgfx-engine-features/image-formats.md)
- [Image compression](../../../../docs/development/ui-development/touchgfx-engine-features/image-compression.md)
- [L8 images](../../../../docs/development/ui-development/scenarios/using-the-l8-image-format-to-reduce-memory-consumption.md)
- [Texts and fonts](../../../../docs/development/ui-development/touchgfx-engine-features/texts-and-fonts.md)
- [Vector fonts](../../../../docs/development/ui-development/touchgfx-engine-features/vector-fonts.md)
- [Font compression](../../../../docs/development/ui-development/touchgfx-engine-features/font-compression.md)
