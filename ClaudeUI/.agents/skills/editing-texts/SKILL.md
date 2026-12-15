---
name: editing-texts
description: Add or change texts, translations, languages, typographies and fonts in a TouchGFX project's assets/texts/texts.xml, including wildcards and right-to-left or complex scripts such as Arabic and Hebrew. Use before editing texts.xml directly, or when a widget needs a new TextId.
---

# Editing texts.xml

Texts, translations, languages and typographies live in `assets/texts/texts.xml`, not in the `.touchgfx` file. A widget's `TextId` must match a `<Text Id>` in this file. Designer reads the file leniently: a misspelled attribute is dropped, and an unknown typography or font loads as nothing. Textconvert then fails during `tgfx generate`, or the text renders wrong. Run `tgfx check` after every edit (see the `check-touchgfx-file` skill).

## Layout

```xml
<?xml version="1.0" encoding="utf-8"?>
<TextDatabase xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="texts.xsd" Version="4.27.0">
  <Languages>
    <Language Id="GB" />
    <Language Id="AR" />
  </Languages>
  <Texts>
    <TextGroup Id="Group1">
      <Text Id="Temperature" Alignment="Left" TypographyId="Default">
        <Translation Language="GB">Temperature &lt;value&gt; °C</Translation>
        <Translation Language="AR" Alignment="Right">درجة الحرارة &lt;value&gt; °C</Translation>
      </Text>
    </TextGroup>
  </Texts>
  <Typographies>
    <Typography Id="Default" Font="verdana.ttf" Size="20" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" WildcardCharacterRanges="0-9" WildcardCharacters=".-">
      <LanguageSetting Language="AR" Font="NotoSansArabic-Regular.ttf" Size="20" Bpp="4" IsVector="no" Direction="RTL" FallbackCharacter="?" WildcardCharacterRanges="0-9" WildcardCharacters=".-" />
    </Typography>
  </Typographies>
</TextDatabase>
```

The file must match `assets/texts/texts.xsd`, which textconvert validates during generate. Keep the existing `Version` attribute.

- `<Languages>`, `<Texts>` and `<Typographies>` appear once each, in that order.
- `<Text>` elements must be inside a `<TextGroup>`. Texts placed directly under `<Texts>` are ignored.
- `<Text>` has only the attributes `Id`, `Alignment` and `TypographyId`. There is no `Direction` attribute on `<Text>`.
  - `Id` must be unique and use only letters, digits and `_`. Generated code refers to it as `T_<Id>`.
  - `Alignment` is `Left`, `Center` or `Right`.
  - `TypographyId` must match a `<Typography Id>`.
- Every `<Text>` needs a `<Translation>` for each declared language, even if it is empty; a missing translation makes generate fail. A `<Translation>` can override `Alignment`.
- Escape `<`, `>` and `&` in XML as `&lt;`, `&gt;` and `&amp;`.

## Typographies and fonts

- A typography requires `Id`, `Font`, `Size`, `Bpp`, `IsVector` and `Direction`.
  - `Bpp` is `1`, `2`, `4` or `8`.
  - `IsVector` is `yes` or `no`. Use `no` unless the project already uses vector fonts.
  - `Direction` is `LTR` or `RTL`.
- `Font` is the file name of a font in `assets/fonts` or of an installed Windows font, and it is case-sensitive. To use a new font, copy its `.ttf` or `.otf` file into `assets/fonts`.
- The font must contain glyphs for the script; missing characters render as `FallbackCharacter`. A label that is shown in every language, such as a language selector showing "العربية", needs a font with those glyphs in every language's typography setting.
- Only characters used in a typography's texts are generated into its font. List characters that appear only at runtime in `WildcardCharacters` (for example `".-:"`) or in `WildcardCharacterRanges` (for example `"0-9,A-Z"` or `"0x20-0x7E"`).
- Do not edit `WidgetWildcardCharacters`; Designer maintains it.
- `<LanguageSetting Language="X">` replaces the whole typography for language `X`. It must repeat `Font`, `Size`, `Bpp`, `IsVector` and `Direction`, and its own wildcard characters.

## Wildcards

- In a translation, `<hint>` marks a runtime value; the hint text itself is not displayed. In XML, write it as `&lt;hint&gt;`.
- A text can have at most two wildcards, and every translation must have the same number. An empty translation counts as zero.
- To show a literal `<`, escape it as `\&lt;`.
- In the `.touchgfx` file, a `TextArea` or `TextButtonStyle` fills the wildcards from `Wildcard1` and `Wildcard2`.
  - A buffered wildcard looks like `"Wildcard1": { "UseBuffer": true, "BufferSize": 10 }`. `BufferSize` includes the terminating zero.
  - The typography must list as wildcard characters everything the buffer can contain.
- Write `%s` or `%d` only in the C++ code that fills the buffer with `Unicode::snprintf`, never in texts.xml.

A matching pair, a text with one wildcard and the `TextArea` that shows it:

```xml
<Text Id="Temperature" Alignment="Left" TypographyId="Default">
  <Translation Language="GB">Temperature &lt;value&gt; °C</Translation>
</Text>
```

```json
{
  "Type": "TextArea", "Name": "temperatureText", "X": 20, "Y": 100, "Width": 200, "Height": 30,
  "TextId": "Temperature", "TextRotation": "0", "Color": { "Red": 255, "Green": 255, "Blue": 255 },
  "Wildcard1": { "UseBuffer": true, "BufferSize": 10 }
}
```

If the counts do not match, Designer's validator reports "requires a Text with N Wildcards".

## Right-to-left and complex scripts

- Write translations in logical order, as typed, using normal Unicode letters (Arabic U+0600–U+06FF, Hebrew U+0590–U+05FF). Do not reverse the text, and do not use Arabic presentation forms (U+FB50–U+FEFF). TouchGFX shapes Arabic, Thai and Devanagari itself.
- Direction is set per typography, not per text. For an RTL language, add `<LanguageSetting Language="AR" ... Direction="RTL">` to each typography its texts use, with a font that covers the script. Usually also set `Alignment="Right"` on that language's `<Translation>`.
- Numbers, times such as `10:45` and Latin words stay left-to-right inside RTL text. Latin digits are not converted to Arabic-Indic digits automatically.
- To render a language in the simulator, set `SelectedStartupLanguage` in the `.touchgfx` file to the language's `Id`. Then look at the frames, because shaping, glyph coverage and clipping are visible only on screen.

For details, see [`docs/development/ui-development/touchgfx-engine-features/texts-and-fonts.md`](../../../docs/development/ui-development/touchgfx-engine-features/texts-and-fonts.md) and `languages-and-characters.md`.

## Check

`tgfx check` reports `texts.xml` problems with a `line`: `texts-schema`, `unresolved-reference` (`refKind` `typography`, `font` or `language`), `missing-translation`, `empty-translation`, `invalid-wildcards`, `text-direction`, `wildcard-characters`, `missing-glyphs` and `text-clipped`. See [diagnostic-codes.md](../check-touchgfx-file/diagnostic-codes.md).

## Further reading

- [Texts and fonts](../../../docs/development/ui-development/touchgfx-engine-features/texts-and-fonts.md)
- [Languages and characters](../../../docs/development/ui-development/touchgfx-engine-features/languages-and-characters.md)
- [Vector fonts](../../../docs/development/ui-development/touchgfx-engine-features/vector-fonts.md)
