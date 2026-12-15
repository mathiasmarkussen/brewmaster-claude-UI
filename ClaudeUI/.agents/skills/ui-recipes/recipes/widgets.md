# Standard widgets: set text, toggles, icon buttons and a slider

A **Controls** screen for a lamp. Two buttons change a status text without any code. A power button with an icon toggles between on and off, an image switch turns night mode on, and a slider sets the brightness, shown as a percentage. No backend is assumed, so the View only shows the values; pass them on to the Presenter and Model as in [basic-app.md](basic-app.md).

**Contents:** 1. Texts and typographies · 2. Screen · 3. View code · 4. Check it.

The recipe covers:

- `ActionSetText`: a FlexButton click that sets the text of a TextArea, with no code;
- a FlexButton with `ToggleButtonTrigger` and an `IconButtonStyle`, read with `getPressed()`;
- a `ToggleButton` widget, read with `getState()`;
- a `Slider` with `TriggerSliderValueChanged`, and a value written into a wildcard with a `%` sign;
- images from Designer's built-in themes, so no image files have to be made.

The coordinates are for 800 × 480. Scale them for other resolutions.

**Gotchas** (details below):

- FlexButton setters that change content also reset its position. `setIconBitmaps()` centers the icon in the button again; call `setIconXY()` after it. `setText()`, `setWildcardText()` and `setTwoWildcardText()` make the text box as large as the button; call `setTextPosition()` (or `setWildcardTextPosition()`) after them. `setBitmaps()` of an `ImageButtonStyle` resizes the whole button to the bitmap. Use the values from the generated ViewBase, then `invalidate()`. See "FlexButton from code" in [components.md](components.md).

## 1. Texts and typographies

Add these to `assets/texts/texts.xml` (see the `editing-texts` skill). The wildcard typography must list every character that the code writes into a wildcard.

```xml
<Typography Id="Default" Font="verdana.ttf" Size="21" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" WildcardCharacterRanges="0-9" />
<Typography Id="Heading" Font="verdanab.ttf" Size="34" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" />

<Text Id="ControlsTitle" Alignment="Left" TypographyId="Heading"><Translation Language="GB">Lamp</Translation></Text>
<Text Id="TurnOn" Alignment="Center" TypographyId="Default"><Translation Language="GB">Turn on</Translation></Text>
<Text Id="TurnOff" Alignment="Center" TypographyId="Default"><Translation Language="GB">Turn off</Translation></Text>
<Text Id="StatusOn" Alignment="Left" TypographyId="Default"><Translation Language="GB">The lamp is on</Translation></Text>
<Text Id="StatusOff" Alignment="Left" TypographyId="Default"><Translation Language="GB">The lamp is off</Translation></Text>
<Text Id="Power" Alignment="Left" TypographyId="Default"><Translation Language="GB">Power</Translation></Text>
<Text Id="NightMode" Alignment="Left" TypographyId="Default"><Translation Language="GB">Night mode</Translation></Text>
<Text Id="Brightness" Alignment="Left" TypographyId="Default"><Translation Language="GB">Brightness: &lt;value&gt;%</Translation></Text>
<Text Id="BrightnessStart" Alignment="Left" TypographyId="Default"><Translation Language="GB">50</Translation></Text>
```

- The `%` of the brightness is in the translation, not in the code, so a translation can place it differently.
- `BrightnessStart` is the initial content of the brightness wildcard buffer.

## 2. Screen

Add this screen to `Application.Screens` (in a new project, rename the placeholder `Screen1` instead), and set `"StartupScreenName": "Controls"`.

```json
{
  "Name": "Controls",
  "Components": [
    { "Type": "Box", "Name": "background", "Width": 800, "Height": 480, "Color": { "Red": 12, "Green": 32, "Blue": 44 } },
    { "Type": "TextArea", "Name": "title", "X": 32, "Y": 24, "Width": 400, "Height": 41, "TextId": "ControlsTitle", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } },
    {
      "Type": "FlexButton", "Name": "onButton", "X": 32, "Y": 100, "Width": 180, "Height": 54,
      "ButtonTrigger": { "Type": "ClickButtonTrigger" },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 14, "TextId": "TurnOn", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 180, "Height": 54, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
      ]
    },
    {
      "Type": "FlexButton", "Name": "offButton", "X": 232, "Y": 100, "Width": 180, "Height": 54,
      "ButtonTrigger": { "Type": "ClickButtonTrigger" },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 14, "TextId": "TurnOff", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 180, "Height": 54, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
      ]
    },
    { "Type": "TextArea", "Name": "statusText", "X": 32, "Y": 172, "Width": 380, "Height": 25, "TextId": "StatusOff", "TextRotation": "0", "Color": { "Red": 166, "Green": 198, "Blue": 214 } },
    {
      "Type": "FlexButton", "Name": "powerToggle", "X": 32, "Y": 240, "Width": 72, "Height": 72,
      "ButtonTrigger": { "Type": "ToggleButtonTrigger", "InitalStatePressed": false },
      "ButtonStyles": [
        { "Type": "IconButtonStyle", "X": 12, "Y": 12, "IconReleased": "__generated\\icon_theme_images_action_power_settings_new_48_48_A6C6D6.svg.png", "IconPressed": "__generated\\icon_theme_images_action_power_settings_new_48_48_6BF4DC.svg.png" },
        { "Type": "BoxWithBorderButtonStyle", "Width": 72, "Height": 72, "LockToFlexButtonSize": true, "BorderSize": 2, "ColorReleased": { "Red": 20, "Green": 50, "Blue": 66 }, "ColorPressed": { "Red": 20, "Green": 50, "Blue": 66 }, "ColorBorderReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorBorderPressed": { "Red": 107, "Green": 244, "Blue": 220 } }
      ]
    },
    { "Type": "TextArea", "Name": "powerLabel", "X": 124, "Y": 264, "Width": 200, "Height": 25, "TextId": "Power", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } },
    {
      "Type": "ToggleButton", "Name": "nightSwitch", "X": 32, "Y": 360, "Width": 144, "Height": 60,
      "Released": "__generated\\dark_theme_images_widgets_togglebutton_large_rounded_off_normal.png",
      "Pressed": "__generated\\dark_theme_images_widgets_togglebutton_large_rounded_on_normal.png"
    },
    { "Type": "TextArea", "Name": "nightLabel", "X": 196, "Y": 378, "Width": 200, "Height": 25, "TextId": "NightMode", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } },
    { "Type": "TextArea", "Name": "brightnessText", "X": 400, "Y": 220, "Width": 332, "Height": 25, "TextId": "Brightness", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 }, "Wildcard1": { "TextId": "BrightnessStart", "UseBuffer": true, "BufferSize": 4 } },
    {
      "Type": "Slider", "Name": "brightnessSlider", "X": 400, "Y": 260, "Width": 332, "Height": 32,
      "IsHorizontalSlider": true,
      "BackgroundUnselected": "__generated\\dark_theme_images_widgets_slider_horizontal_thick_track_medium.png",
      "BackgroundSelected": "__generated\\dark_theme_images_widgets_slider_horizontal_thick_filler_medium.png",
      "Indicator": "__generated\\dark_theme_images_widgets_slider_horizontal_thick_round_light.png",
      "BackgroundX": 16, "BackgroundY": 11, "IndicatorPos": 0, "IndicatorMin": 0, "IndicatorMax": 300,
      "ValueMin": 0, "ValueMax": 100, "InitValue": 50
    }
  ],
  "Interactions": [
    { "InteractionName": "ShowOn", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "onButton" }, "Action": { "Type": "ActionSetText", "ActionComponent": "statusText", "TextId": "StatusOn" } },
    { "InteractionName": "ShowOff", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "offButton" }, "Action": { "Type": "ActionSetText", "ActionComponent": "statusText", "TextId": "StatusOff" } },
    { "InteractionName": "PowerToggled", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "powerToggle" }, "Action": { "Type": "ActionCustom", "FunctionName": "powerToggled" } },
    { "InteractionName": "NightModeToggled", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "nightSwitch" }, "Action": { "Type": "ActionCustom", "FunctionName": "nightModeToggled" } },
    { "InteractionName": "BrightnessChanged", "Trigger": { "Type": "TriggerSliderValueChanged", "TriggerComponent": "brightnessSlider" }, "Action": { "Type": "ActionCustom", "FunctionName": "brightnessChanged" } }
  ]
}
```

Notes:

- **Set text without code.** `ActionSetText` sets the `TextId` of a TextArea without a wildcard and redraws it. The text must exist in `texts.xml`. For texts with values, write the wildcard buffer in code instead.
- **Style order.** In `ButtonStyles` the first style is drawn on top, so text and icon styles come before the box style. `tgfx check` warns otherwise (`button-style-order`).
- **TextRotation.** Every `TextArea` and `TextButtonStyle` has `"TextRotation": "0"`. The schema does not require it, but the generated code does not compile without it.
- **Toggle FlexButton.** `ToggleButtonTrigger` keeps the button pressed until the next click, so the pressed icon and border show the on state. Note the spelling `InitalStatePressed`. The click interaction runs after the state has changed, so `getPressed()` returns the new state.
- **Built-in images.** Paths that start with `__generated\` refer to images in Designer's themes. `tgfx generate` writes them to `assets/images/__generated`, so there are no files to make. Theme images are `__generated\<theme>_images_<folder>_<file>.png`, from the `Themes` folder of the TouchGFX installation (`designer/Themes`), with the folders joined by `_`. Icons are SVG files rendered to PNG at a size and color: `__generated\icon_theme_images_<folder>_<icon>_<width>_<height>_<RRGGBB>.svg.png`, for example `action/power_settings_new.svg` at 48 × 48 in `A6C6D6`. A `ToggleButton` and a `Slider` take their size from these images.
- **ToggleButton.** The image widget switches between `Released` and `Pressed` on each click. Its `Width` and `Height` must be the image size (here 144 × 60). Read the state with `getState()`.
- **Slider geometry.** Coordinates are inside the slider. The track is 300 × 10 at `BackgroundX` 16 and `BackgroundY` 11. The 32 × 32 indicator moves its left edge from `IndicatorMin` 0 to `IndicatorMax` 300, so its center follows the track from 16 to 316. The slider is then `IndicatorMax` + indicator width = 332 wide and 32 high. `IndicatorMax` must be greater than `IndicatorMin`; the schema default 0 for both asserts at run time. For a vertical slider, `IndicatorMin` is the top position, which is the maximum value.
- **Slider value.** `TriggerSliderValueChanged` runs on every change while dragging; `TriggerSliderValueConfirmed` runs once on release. With `ActionCustom`, the generated function gets the value: `virtual void brightnessChanged(int value)`.
- **Wildcard start value.** A buffered wildcard gets its initial content from the `TextId` inside `Wildcard1`. There is no `InitialValue` property. Without a `TextId`, the buffer starts empty.

## 3. View code

`ControlsViewBase` declares the members above, the buffer `brightnessTextBuffer` with `BRIGHTNESSTEXT_SIZE`, and the empty virtual functions `powerToggled()`, `nightModeToggled()` and `brightnessChanged(int value)`. Read the generated `ControlsViewBase.hpp` after `tgfx generate` to confirm.

`gui/include/gui/controls_screen/ControlsView.hpp`:

```cpp
#ifndef CONTROLSVIEW_HPP
#define CONTROLSVIEW_HPP

#include <gui_generated/controls_screen/ControlsViewBase.hpp>
#include <gui/controls_screen/ControlsPresenter.hpp>

class ControlsView : public ControlsViewBase
{
public:
    ControlsView();
    virtual ~ControlsView() {}
    virtual void setupScreen();
    virtual void tearDownScreen();

    virtual void powerToggled();
    virtual void nightModeToggled();
    virtual void brightnessChanged(int value);

protected:
};

#endif // CONTROLSVIEW_HPP
```

`gui/src/controls_screen/ControlsView.cpp`:

```cpp
#include <gui/controls_screen/ControlsView.hpp>
#include <texts/TextKeysAndLanguages.hpp>
#include <touchgfx/Color.hpp>

ControlsView::ControlsView()
{
}

void ControlsView::setupScreen()
{
    ControlsViewBase::setupScreen();
}

void ControlsView::tearDownScreen()
{
    ControlsViewBase::tearDownScreen();
}

void ControlsView::powerToggled()
{
    statusText.setTypedText(touchgfx::TypedText(powerToggle.getPressed() ? T_STATUSON : T_STATUSOFF));
    statusText.invalidate();
}

void ControlsView::nightModeToggled()
{
    background.setColor(nightSwitch.getState() ? touchgfx::Color::getColorFromRGB(0, 0, 0) : touchgfx::Color::getColorFromRGB(12, 32, 44));
    background.invalidate();
}

void ControlsView::brightnessChanged(int value)
{
    touchgfx::Unicode::snprintf(brightnessTextBuffer, BRIGHTNESSTEXT_SIZE, "%d", value);
    brightnessText.invalidate();
}
```

- **Invalidate after changes.** Setting a text, color or buffer does not redraw the widget; call `invalidate()` on it. Changing the background color redraws the whole screen, which is expected for a theme change.
- **Text IDs.** `T_STATUSON` is the text `StatusOn` in upper case. See "Generated names" in `AGENTS.md`.

## 4. Check it

Run `tgfx check`, `tgfx generate` and `tgfx compile --simulator`, then run this session with the `simulator-cli` skill:

```
frame start.png
click onButton
frame on.png
click powerToggle
frame power_on.png
frame power_region.png 32 240 72 72
click nightSwitch
frame night.png
press 566 276
press 650 276
press 700 276
release
frame brightness.png 400 220 332 72
quit
```

- `start` shows "The lamp is off", the power icon in grey, the switch off and "Brightness: 50%".
- `on` shows "The lamp is on". No code ran for it.
- `power_on` and `power_region` show the power icon and border in turquoise. Pressing it again turns them grey and the status back to off.
- `night` has a black background, and the switch is on.
- The slider is pressed on its indicator (center 566, 276) and dragged to the right. `brightness` shows the indicator near the right end and a brightness of about 95%.

## Further reading

- [Flex Button](../../../../docs/development/ui-development/ui-components/buttons/flex-button.md)
- [Toggle Button](../../../../docs/development/ui-development/ui-components/buttons/toggle-button.md)
- [Slider](../../../../docs/development/ui-development/ui-components/miscellaneous/slider.md)
- [Interactions](../../../../docs/development/ui-development/designer-user-guide/interactions-view.md)
