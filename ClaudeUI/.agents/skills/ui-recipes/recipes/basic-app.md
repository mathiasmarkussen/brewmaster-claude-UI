# Basic app: main screen with settings

A main screen shows a measured value and an adjustable target with `-` and `+` buttons. A **Settings** button opens a settings screen, where the user picks a display unit. The selected option is marked, and a **Back** button returns to the main screen. No backend is assumed, so the measured value is simulated and labeled as such.

**Contents:** 1. Texts and typographies · 2. Screens · 3. Model · 4. Shared formatting · 5. Main screen code · 6. Settings screen code · 7. Check it.

The recipe covers:

- screens and navigation, with a FlexButton that has a centered label;
- buttons that call user code;
- wildcard texts that the user code formats;
- selection state shown by showing and hiding widgets;
- Model, Presenter and ModelListener responsibilities.

The coordinates are for 800 × 480. Scale them for other resolutions.

## 1. Texts and typographies

Add these to `assets/texts/texts.xml` (see the `editing-texts` skill). Reuse existing typographies where they fit. Wildcard typographies must list every character that the code writes into a wildcard.

```xml
<Typography Id="Default" Font="verdana.ttf" Size="21" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" WildcardCharacterRanges="0-9" WildcardCharacters=" .-CF" />
<Typography Id="Large" Font="verdana.ttf" Size="57" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" WildcardCharacterRanges="0-9" WildcardCharacters=" .-CF" />
<Typography Id="Small" Font="verdana.ttf" Size="16" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" />
<Typography Id="Heading" Font="verdanab.ttf" Size="34" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" />

<Text Id="MainTitle" Alignment="Left" TypographyId="Heading"><Translation Language="GB">Pool</Translation></Text>
<Text Id="SettingsTitle" Alignment="Left" TypographyId="Heading"><Translation Language="GB">Settings</Translation></Text>
<Text Id="SettingsButton" Alignment="Center" TypographyId="Default"><Translation Language="GB">Settings</Translation></Text>
<Text Id="Back" Alignment="Center" TypographyId="Default"><Translation Language="GB">Back</Translation></Text>
<Text Id="Measured" Alignment="Left" TypographyId="Default"><Translation Language="GB">Water: &lt;value&gt;</Translation></Text>
<Text Id="Simulated" Alignment="Left" TypographyId="Small"><Translation Language="GB">Simulated data, no sensor connected</Translation></Text>
<Text Id="TargetLabel" Alignment="Center" TypographyId="Default"><Translation Language="GB">Target</Translation></Text>
<Text Id="BigValue" Alignment="Center" TypographyId="Large"><Translation Language="GB">&lt;value&gt;</Translation></Text>
<Text Id="Minus" Alignment="Center" TypographyId="Default"><Translation Language="GB">-</Translation></Text>
<Text Id="Plus" Alignment="Center" TypographyId="Default"><Translation Language="GB">+</Translation></Text>
<Text Id="UnitLabel" Alignment="Left" TypographyId="Default"><Translation Language="GB">Unit</Translation></Text>
<Text Id="Celsius" Alignment="Center" TypographyId="Default"><Translation Language="GB">Celsius</Translation></Text>
<Text Id="Fahrenheit" Alignment="Center" TypographyId="Default"><Translation Language="GB">Fahrenheit</Translation></Text>
```

## 2. Screens

Add or replace screens in `Application.Screens`, and set `"StartupScreenName": "Main"`. In a new project, rename the placeholder `Screen1` to `Main` instead of adding a screen. See the `edit-touchgfx-file` skill.

```json
{
  "Name": "Main",
  "Components": [
    { "Type": "Box", "Name": "background", "Width": 800, "Height": 480, "Color": { "Red": 12, "Green": 32, "Blue": 44 } },
    { "Type": "TextArea", "Name": "title", "X": 32, "Y": 24, "Width": 400, "Height": 41, "TextId": "MainTitle", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } },
    {
      "Type": "FlexButton", "Name": "settingsButton", "X": 592, "Y": 20, "Width": 176, "Height": 54,
      "ButtonTrigger": { "Type": "ClickButtonTrigger" },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 14, "TextId": "SettingsButton", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 176, "Height": 54, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
      ]
    },
    { "Type": "TextArea", "Name": "measuredValue", "X": 32, "Y": 120, "Width": 736, "Height": 25, "TextId": "Measured", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 }, "Wildcard1": { "UseBuffer": true, "BufferSize": 12 } },
    { "Type": "TextArea", "Name": "simulatedNote", "X": 32, "Y": 152, "Width": 736, "Height": 19, "TextId": "Simulated", "TextRotation": "0", "Color": { "Red": 166, "Green": 198, "Blue": 214 } },
    { "Type": "TextArea", "Name": "targetLabel", "X": 200, "Y": 220, "Width": 400, "Height": 25, "TextId": "TargetLabel", "TextRotation": "0", "Color": { "Red": 166, "Green": 198, "Blue": 214 } },
    { "Type": "TextArea", "Name": "targetValue", "X": 200, "Y": 256, "Width": 400, "Height": 67, "TextId": "BigValue", "TextRotation": "0", "Color": { "Red": 107, "Green": 244, "Blue": 220 }, "Wildcard1": { "UseBuffer": true, "BufferSize": 12 } },
    {
      "Type": "FlexButton", "Name": "targetMinus", "X": 200, "Y": 360, "Width": 140, "Height": 64,
      "ButtonTrigger": { "Type": "ClickButtonTrigger" },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 19, "TextId": "Minus", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 140, "Height": 64, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 29, "Green": 90, "Blue": 106 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
      ]
    },
    {
      "Type": "FlexButton", "Name": "targetPlus", "X": 460, "Y": 360, "Width": 140, "Height": 64,
      "ButtonTrigger": { "Type": "ClickButtonTrigger" },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 19, "TextId": "Plus", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 140, "Height": 64, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 29, "Green": 90, "Blue": 106 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
      ]
    }
  ],
  "Interactions": [
    { "InteractionName": "OpenSettings", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "settingsButton" }, "Action": { "Type": "ActionGotoScreen", "ScreenTransitionType": "ScreenTransitionNone", "ActionComponent": "Settings" } },
    { "InteractionName": "LowerTarget", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "targetMinus" }, "Action": { "Type": "ActionCustom", "FunctionName": "lowerTarget" } },
    { "InteractionName": "RaiseTarget", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "targetPlus" }, "Action": { "Type": "ActionCustom", "FunctionName": "raiseTarget" } }
  ]
}
```

```json
{
  "Name": "Settings",
  "Components": [
    { "Type": "Box", "Name": "background", "Width": 800, "Height": 480, "Color": { "Red": 12, "Green": 32, "Blue": 44 } },
    { "Type": "TextArea", "Name": "title", "X": 32, "Y": 24, "Width": 400, "Height": 41, "TextId": "SettingsTitle", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } },
    {
      "Type": "FlexButton", "Name": "backButton", "X": 592, "Y": 20, "Width": 176, "Height": 54,
      "ButtonTrigger": { "Type": "ClickButtonTrigger" },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 14, "TextId": "Back", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 176, "Height": 54, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
      ]
    },
    { "Type": "TextArea", "Name": "unitLabel", "X": 32, "Y": 140, "Width": 300, "Height": 25, "TextId": "UnitLabel", "TextRotation": "0", "Color": { "Red": 166, "Green": 198, "Blue": 214 } },
    {
      "Type": "FlexButton", "Name": "celsiusButton", "X": 32, "Y": 180, "Width": 200, "Height": 56,
      "ButtonTrigger": { "Type": "ClickButtonTrigger" },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 15, "TextId": "Celsius", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 200, "Height": 56, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
      ]
    },
    {
      "Type": "FlexButton", "Name": "fahrenheitButton", "X": 252, "Y": 180, "Width": 200, "Height": 56,
      "ButtonTrigger": { "Type": "ClickButtonTrigger" },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 15, "TextId": "Fahrenheit", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 200, "Height": 56, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
      ]
    },
    { "Type": "Box", "Name": "celsiusSelected", "X": 32, "Y": 240, "Width": 200, "Height": 4, "Color": { "Red": 66, "Green": 226, "Blue": 200 } },
    { "Type": "Box", "Name": "fahrenheitSelected", "X": 252, "Y": 240, "Width": 200, "Height": 4, "Visible": false, "Color": { "Red": 66, "Green": 226, "Blue": 200 } }
  ],
  "Interactions": [
    { "InteractionName": "BackToMain", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "backButton" }, "Action": { "Type": "ActionGotoScreen", "ScreenTransitionType": "ScreenTransitionNone", "ActionComponent": "Main" } },
    { "InteractionName": "ChooseCelsius", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "celsiusButton" }, "Action": { "Type": "ActionCustom", "FunctionName": "chooseCelsius" } },
    { "InteractionName": "ChooseFahrenheit", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "fahrenheitButton" }, "Action": { "Type": "ActionCustom", "FunctionName": "chooseFahrenheit" } }
  ]
}
```

Notes:

- **FlexButton label.** The text style is drawn from its `Y` downward and is never centered vertically. Compute `Y` as in "Placing text" in the `edit-touchgfx-file` skill: verdana 21 has baseline 21 and cap height 16, so a 54 px button gives 14. Horizontal centering comes from the text's `Alignment`.
- **Text next to an icon.** A TextArea has no vertical alignment either; its first line is drawn from its `Y`, whatever its `Height`. Make it one line high and compute `Y` from the icon's `Y` and `Height` with the same rule.
- **FlexButton styles.** List the text style before the box style, so that the text is drawn on top. `ClickButtonTrigger` makes it a normal push button. `LockToFlexButtonSize` makes the box follow the button size.
- **ActionCustom** generates an empty virtual function, such as `raiseTarget()`, in the screen's `ViewBase`. Override it in the View.
- **Wildcard buffers.** A TextArea `x` with one buffered wildcard gets `xBuffer` and `X_SIZE` in its `ViewBase`. With two wildcards, they are `xBuffer1`, `XBUFFER1_SIZE`, `xBuffer2` and `XBUFFER2_SIZE`.

## 3. Model

The Model holds data that outlives a screen. Merge these members into the existing `Model` class.

`gui/include/gui/model/Model.hpp`:

```cpp
class Model
{
public:
    enum Unit { Celsius, Fahrenheit };

    Model();
    void bind(ModelListener* listener) { modelListener = listener; }
    void tick();

    int16_t getMeasured() const { return measured; } // tenths of a degree Celsius
    int16_t getTarget() const { return target; }     // tenths of a degree Celsius
    Unit getUnit() const { return unit; }

    void adjustTarget(int direction);
    void setUnit(Unit value) { unit = value; }
    // Call from the TouchGFX task when a new reading arrives.
    void setMeasured(int16_t tenthsCelsius);

protected:
    ModelListener* modelListener;

private:
    int16_t measured;
    int16_t target;
    Unit unit;
};
```

`gui/src/model/Model.cpp`:

```cpp
#include <gui/model/Model.hpp>
#include <gui/model/ModelListener.hpp>

Model::Model()
    : modelListener(0), measured(264), target(280), unit(Celsius)
{
}

void Model::tick()
{
    // No sensor yet: the measured value is a fixed simulated reading, labeled in the UI.
    // Read new samples from the sensor task here and pass them to setMeasured().
}

void Model::adjustTarget(int direction)
{
    const int16_t step = 5;
    const int16_t value = target + direction * step;
    target = value < 100 ? 100 : (value > 400 ? 400 : value);
}

void Model::setMeasured(int16_t tenthsCelsius)
{
    if (tenthsCelsius != measured)
    {
        measured = tenthsCelsius;
        if (modelListener)
        {
            modelListener->measuredChanged();
        }
    }
}
```

`gui/include/gui/model/ModelListener.hpp`: add a notification that the active Presenter can override.

```cpp
virtual void measuredChanged() {}
```

The settings persist while the application runs and are lost on reset. Say so when you report the result.

## 4. Shared formatting

`gui/include/gui/common/Temperature.hpp`. Both screens use it, so it is a free function rather than View code.

```cpp
#ifndef TEMPERATURE_HPP
#define TEMPERATURE_HPP

#include <gui/model/Model.hpp>
#include <touchgfx/Unicode.hpp>

inline void formatTemperature(touchgfx::Unicode::UnicodeChar* buffer, uint16_t size, int16_t tenthsCelsius, Model::Unit unit)
{
    int32_t tenths = unit == Model::Fahrenheit ? tenthsCelsius * 9 / 5 + 320 : tenthsCelsius;
    const bool negative = tenths < 0;
    if (negative)
    {
        tenths = -tenths;
    }
    touchgfx::Unicode::snprintf(buffer, size, negative ? "-%d.%d %c" : "%d.%d %c",
                                static_cast<int>(tenths / 10), static_cast<int>(tenths % 10),
                                unit == Model::Fahrenheit ? 'F' : 'C');
}

#endif // TEMPERATURE_HPP
```

`Unicode::snprintf` takes a `char` format string. `%s` expects a `UnicodeChar` string, not a `char` string.

## 5. Main screen code

`gui/include/gui/main_screen/MainPresenter.hpp`: add to the public section.

```cpp
const Model& getModel() const { return *model; }
void adjustTarget(int direction) { model->adjustTarget(direction); }
void measuredChanged() override;
```

`gui/src/main_screen/MainPresenter.cpp`: the View is only forward-declared in the Presenter header, so calls into it belong in the `.cpp` file.

```cpp
void MainPresenter::measuredChanged()
{
    view.updateMeasured();
}
```

`gui/include/gui/main_screen/MainView.hpp`:

```cpp
#include <gui_generated/main_screen/MainViewBase.hpp>
#include <gui/main_screen/MainPresenter.hpp>

class MainView : public MainViewBase
{
public:
    MainView() {}
    virtual ~MainView() {}
    virtual void setupScreen();
    virtual void tearDownScreen();
    void updateMeasured();

protected:
    void lowerTarget() override;
    void raiseTarget() override;

private:
    void updateTarget();
};
```

`gui/src/main_screen/MainView.cpp`:

```cpp
#include <gui/main_screen/MainView.hpp>
#include <gui/common/Temperature.hpp>

void MainView::setupScreen()
{
    MainViewBase::setupScreen();
    updateMeasured();
    updateTarget();
}

void MainView::tearDownScreen()
{
    MainViewBase::tearDownScreen();
}

void MainView::updateMeasured()
{
    const Model& model = presenter->getModel();
    formatTemperature(measuredValueBuffer, MEASUREDVALUE_SIZE, model.getMeasured(), model.getUnit());
    measuredValue.invalidate();
}

void MainView::lowerTarget()
{
    presenter->adjustTarget(-1);
    updateTarget();
}

void MainView::raiseTarget()
{
    presenter->adjustTarget(1);
    updateTarget();
}

void MainView::updateTarget()
{
    const Model& model = presenter->getModel();
    formatTemperature(targetValueBuffer, TARGETVALUE_SIZE, model.getTarget(), model.getUnit());
    targetValue.invalidate();
}
```

## 6. Settings screen code

`gui/include/gui/settings_screen/SettingsPresenter.hpp`: add to the public section.

```cpp
Model::Unit getUnit() const { return model->getUnit(); }
void setUnit(Model::Unit unit) { model->setUnit(unit); }
```

`gui/include/gui/settings_screen/SettingsView.hpp`: declare `chooseCelsius()` and `chooseFahrenheit()` as `override` in the protected section, and `void showUnit();` in the private section.

`gui/src/settings_screen/SettingsView.cpp`:

```cpp
void SettingsView::setupScreen()
{
    SettingsViewBase::setupScreen();
    showUnit();
}

void SettingsView::chooseCelsius()
{
    presenter->setUnit(Model::Celsius);
    showUnit();
}

void SettingsView::chooseFahrenheit()
{
    presenter->setUnit(Model::Fahrenheit);
    showUnit();
}

void SettingsView::showUnit()
{
    const bool celsius = presenter->getUnit() == Model::Celsius;
    // invalidate() redraws the area also after a widget is hidden
    celsiusSelected.setVisible(celsius);
    fahrenheitSelected.setVisible(!celsius);
    celsiusSelected.invalidate();
    fahrenheitSelected.invalidate();
}
```

## 7. Check it

Run `tgfx check`, `tgfx generate` and `tgfx compile --simulator`, then run this session with the `simulator-cli` skill. It presses and releases the real buttons, so it also tests the interactions.

```
frame main.png
click targetPlus
frame main_plus.png
click targetMinus
frame main_restored.png
click settingsButton
settle
frame settings.png
click fahrenheitButton
frame settings_f.png
click backButton
settle
frame main_f.png
quit
```

- The ready line lists `"screens":["Main","Settings"]`.
- `main_plus` differs from `main`, and `main_restored` has the same `crc32` as `main`.
- `settings` shows Settings with Celsius marked, and `settings_f` has Fahrenheit marked.
- `main_f` shows both values in Fahrenheit: Water 79.5 F and Target 82.4 F.
- Look at `main.png` and `settings.png` to check that the button labels are centered.

## Further reading

- [Model-View-Presenter](../../../../docs/development/ui-development/software-architecture/model-view-presenter-design-pattern.md)
- [Screens and MVP](../../../../docs/development/ui-development/software-architecture/screen-definition-and-mvp.md)
- [Backend communication](../../../../docs/development/ui-development/touchgfx-engine-features/backend-communication.md)
- [FlexButton](../../../../docs/development/ui-development/ui-components/buttons/flex-button.md)
- [TextArea](../../../../docs/development/ui-development/ui-components/miscellaneous/text-area.md)
- [Texts and fonts](../../../../docs/development/ui-development/touchgfx-engine-features/texts-and-fonts.md)
