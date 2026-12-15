---
name: edit-touchgfx-file
description: Edit a TouchGFX .touchgfx project file (screens, widgets, interactions, custom containers, application settings) directly as JSON, using schemas/touchgfx.schema.json as the reference. Use before adding, changing or removing widgets, screens, interactions or settings in a .touchgfx file instead of writing the UI in C++, and when placing text labels on buttons, rows or next to icons (vertical centering).
---

# Edit a .touchgfx file

A `.touchgfx` file is JSON. Use `schemas/touchgfx.schema.json` in the project root folder as the reference when editing it. The schema describes the file-format version given in `$defs.Model.properties.Version`, not every TouchGFX 4.x format. It is self-contained and uses JSON Schema draft 2020-12; all `$ref` targets are inside the file.

## Screen size

Read the screen size before placing widgets. `Application.Resolution` is the display's native size, not always the screen size. When `Application.DisplayOrientation` is not the native orientation (`Landscape` for `Width >= Height`, otherwise `Portrait`), width and height are swapped: a 480×800 display with `"DisplayOrientation": "Landscape"` has 800×480 screens. Without `DisplayOrientation` the native orientation is used. `tgfx check` reports the swapped size as `rotated-display`.

Do not change `Resolution` or `DisplayOrientation` to fit a layout. They come from the board; ask the user first.

## Finding things in the schema

- Start at `$defs.Model` for the file envelope and `$defs.Application` for project settings. Follow `$defs.Component`, `$defs.Action` and `$defs.Trigger` for the supported variants. Individual definitions are named after their JSON `Type` values, such as `Box`, `TextArea` and `ActionGotoScreen`.
- Use the exact property spelling and case. A widget, action, trigger, button style or trigger, clock hand or graph drawer needs its matching `Type`. Screens and custom container definitions do not have a `Type`.
- `enum` and `const` list supported choices. Numeric enum choices have titles explaining their meanings. For example, `TextRotation` is a string (`"90"`), whereas `WideTextAction` and `ErrorCorrectionCode` are numeric enums.
- `default` is the serialization default for an omitted scalar property, not a recommended initial value for a new widget. Descriptions and examples explain common fields. Examples use illustrative names and assets: substitute resources and targets that exist in the project.
- The schema is large. Do not read it whole; list the properties of one type instead. In PowerShell, from the project root (replace `TextArea` with the `Type`):

  ```powershell
  $d = (Get-Content schemas/touchgfx.schema.json -Raw | ConvertFrom-Json).'$defs'
  $d.TextArea.properties.PSObject.Properties | ForEach-Object {
    $p = $_.Value; if ($p.'$ref') { $p = $d.($p.'$ref'.Split('/')[-1]) }
    $options = @($p.enum) + @(if ($p.oneOf) { $p.oneOf | ForEach-Object { "$($_.const)=$($_.title)" } }) | Where-Object { $_ }
    '{0} ({1}) {2} {3}' -f $_.Name, $p.type, ($options -join ', '), $p.description
  }
  ```

  Each line shows a property, its JSON type, its allowed values and its description. Properties that refer to another definition (`$ref`), such as an enum, are resolved one level. For what a widget's properties do, also read its page in `docs/` (see `docs/INDEX.md`).

## Rules for edits

- Copy the structure of existing widgets and interactions in the same file rather than inventing properties.
- Give screens descriptive names such as `Settings`. When a placeholder screen such as `Screen1` gets a real purpose, rename it, update `StartupScreenName` and `ActionGotoScreen` targets, and move any user code from the old screen's View and Presenter classes in `gui/` to the new ones.
- Preserve generated project metadata, framework paths, target settings and build commands. Do not change an older file's `Version` just to match the schema; ask the user to upgrade the project with Designer instead.
- The main `.touchgfx` file may be supplemented by `.touchgfx.part` data, so the schema does not require every setting a complete application needs. When creating widgets, give meaningful names, geometry, resources and type-specific settings rather than relying on omission defaults.
- Z-order follows array order. In a screen's or container's `Components`, the first entry is drawn at the back and later entries on top, so put backgrounds first. A widget also receives touches before the widgets it covers.
- `ButtonStyles` in a `FlexButton` is the opposite: the first style is drawn on top, so list text and icon styles before box and image styles.
- `Image`, `Button`, `ButtonWithLabel`, `ButtonWithIcon`, `ToggleButton`, `RadioButton`, `RepeatButton` and `AnimatedImage` take their size from their bitmaps. `Width` and `Height` do not scale the image, so set them to the bitmap's size. To change the size, resize the PNG in `assets/images`, or use a `ScalableImage` or a `FlexButton`. A button's `Pressed` and `Released` images should have the same size.
- Image paths such as `RelativeFilename`, `Pressed` and `Released` are relative to `assets/images`, and the files must exist.
- Text content and typographies live in `assets/texts/texts.xml`, not in the `.touchgfx` file. A widget's `TextId` must match a `<Text Id>` there. See the `editing-texts` skill.
- Set `"TextRotation": "0"` on every `TextArea`, `ButtonWithLabel`, `TextButtonStyle` and `GraphLabel` unless the text is rotated. The schema does not require it, but the generated code does not compile without it.

## Plan the structure first

Before adding widgets for a screen, decide its structure:

- A widget group that appears more than once (cards, rows, value controls, headers) is a custom container definition with instances, not copies. Give it setters in user code and custom triggers for clicks.
- Many data-driven rows use a `ScrollList`; content taller than the screen uses a `ScrollableContainer`. Do not move containers from C++ to scroll.
- Pressed looks come from a `FlexButton` or `Button`, not stacked images toggled visible. Click handling goes in interactions, not in `handleClickEvent`.
- An overlay or page with its own purpose is usually a separate screen.

See the `components` recipe in the `ui-recipes` skill for a worked example.

## Placing text

A `TextArea`, and the text style of a `FlexButton`, draw their first line at `Y` whatever the `Height`; `Alignment` is horizontal only. A text box with the same `Y` and `Height` as a button shows its text too high. Center the capitals instead:

`Y = boxY + (boxHeight − capHeight) / 2 − (baseline − capHeight)`

- `baseline` and `capHeight` come from the typography's font. Before the first generate, estimate baseline ≈ `Size` and cap height ≈ 0.75 × `Size`; after it, read them from `generated/fonts/src/Table_<font>_<size>_<bpp>bpp.cpp` as described in [placing-text.md](placing-text.md).
- For a `TextButtonStyle` the box is the button and `boxY` is 0. For a `TextArea` on a button, a row or next to an icon, use the box's `Y` and `Height` in the same parent.
- Make a `TextArea` one line high and, to center horizontally, as wide as the box with `Alignment="Center"`.
- Example: verdana 21 has baseline 21 and cap height 16. In a 54 px button, `Y = (54 − 16) / 2 − 5 = 14`.

Use the same rule for every label so rows of buttons line up. A `ButtonWithLabel` centers its label by itself. Verify in a cropped frame; see [placing-text.md](placing-text.md).

## Example

A screen with a background, an image, and a button that opens the `Settings` screen. Entering the screen calls `updateReadings`.

```json
{
  "Name": "Main",
  "Components": [
    { "Type": "Box", "Name": "background", "Width": 480, "Height": 272, "Color": { "Red": 16, "Green": 32, "Blue": 48 } },
    { "Type": "Image", "Name": "logo", "X": 20, "Y": 20, "Width": 120, "Height": 40, "RelativeFilename": "logo.png" },
    {
      "Type": "Button", "Name": "settingsButton", "X": 290, "Y": 200, "Width": 170, "Height": 60,
      "Released": "settings_released.png", "Pressed": "settings_pressed.png"
    }
  ],
  "Interactions": [
    {
      "InteractionName": "GoToSettings",
      "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "settingsButton" },
      "Action": { "Type": "ActionGotoScreen", "ScreenTransitionType": "ScreenTransitionNone", "ActionComponent": "Settings" }
    },
    {
      "InteractionName": "RefreshOnEnter",
      "Trigger": { "Type": "TriggerScreenEntered" },
      "Action": { "Type": "ActionCustom", "FunctionName": "updateReadings" }
    }
  ]
}
```

- The images are 120×40 and 170×60 pixels, and the `Width` and `Height` match them.
- `ActionCustom` generates an empty virtual function `updateReadings()` in `MainViewBase`. Override it in `gui/include/gui/main_screen/MainView.hpp` and `MainView.cpp`. `ActionCustom2` is different: it runs a custom action declared in the project, so do not use it for this.

## What the schema does not cover

The schema rejects unknown properties and wrong JSON types, even where Designer's reader might ignore or coerce them. It is an authoring reference, not proof that the application can load, generate or run. Resource existence, name references, supported action/trigger combinations and target capabilities need separate checking. It does not describe `texts.xml`, image or text configuration files, or `.touchgfx.part` files.

## After editing

1. Run `tgfx check -p <file.touchgfx>` and fix every error. Read the `check-touchgfx-file` skill only if a fix is unclear.
2. Run `tgfx generate -p <file.touchgfx>`. Generation may reformat the file, for example when it upgrades the project version, so re-read it before patching it again.

## Further reading

- [Widgets and containers](../../../docs/development/ui-development/working-with-touchgfx/widgets-and-containers.md)
- [Interactions view](../../../docs/development/ui-development/designer-user-guide/interactions-view.md)
- [Custom containers](../../../docs/development/ui-development/touchgfx-engine-features/custom-containers.md)
