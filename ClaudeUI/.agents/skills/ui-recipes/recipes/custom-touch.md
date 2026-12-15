# Carousels and custom touch: ScrollWheel, a drag pad and a clipped reveal

A **Camera** screen controls a pan/tilt camera. A carousel of preset positions runs across the top: the user swipes or taps, and the chosen card snaps to the center. Below it, a square pad steers the camera: the user drags a knob in two directions, the pan and tilt are shown as percentages, and the knob springs back to the center when released. When the screen opens, a hint slides into view from behind an invisible edge. No camera is connected, so the View only shows the values.

**Contents:** 1. Texts and typographies · 2. Custom containers · 3. Screen · 4. Card code · 5. Pad code · 6. View · 7. Check it.

The recipe covers:

- a carousel with the built-in `ScrollWheel`, horizontal, with a custom container as item template: snapping, swiping and tapping need no code;
- a custom container that handles touch itself, for a gesture that no built-in widget offers: `setTouchable`, `handleClickEvent` and `handleDragEvent` with coordinates relative to the container, and a spring-back animation with `registerTimerWidget`;
- a custom trigger emitted from user code;
- a clipped reveal: a Container clips a child that an `ActionMove` moves into view, with no code.

Use the built-in scrolling widgets before writing touch code. A `ScrollWheel` is a carousel or a picker where one item snaps to a fixed place; a `ScrollList` is a list that scrolls freely; a `SwipeContainer` swipes between whole pages. Write a touchable custom container only for gestures they do not cover, such as a drag in two directions, a rotary knob, or a drag that does something other than scroll.

The coordinates are for 800 × 480. Scale them for other resolutions.

## 1. Texts and typographies

Add these to `assets/texts/texts.xml` (see the `editing-texts` skill). The wildcard typography must contain every character the code writes: letters for the preset names, and digits and `-` for the percentages.

```xml
<Typography Id="Default" Font="verdana.ttf" Size="21" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" WildcardCharacterRanges="A-Z,a-z,0-9" WildcardCharacters="-" />
<Typography Id="Heading" Font="verdanab.ttf" Size="34" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" />

<Text Id="CameraTitle" Alignment="Left" TypographyId="Heading"><Translation Language="GB">Camera</Translation></Text>
<Text Id="PresetDoor" Alignment="Center" TypographyId="Default"><Translation Language="GB">Door</Translation></Text>
<Text Id="PresetGarden" Alignment="Center" TypographyId="Default"><Translation Language="GB">Garden</Translation></Text>
<Text Id="PresetGarage" Alignment="Center" TypographyId="Default"><Translation Language="GB">Garage</Translation></Text>
<Text Id="PresetDriveway" Alignment="Center" TypographyId="Default"><Translation Language="GB">Driveway</Translation></Text>
<Text Id="PresetStreet" Alignment="Center" TypographyId="Default"><Translation Language="GB">Street</Translation></Text>
<Text Id="PresetChosen" Alignment="Left" TypographyId="Default"><Translation Language="GB">Preset: &lt;value&gt;</Translation></Text>
<Text Id="PanTilt" Alignment="Left" TypographyId="Default"><Translation Language="GB">Pan &lt;value&gt;%, tilt &lt;value&gt;%</Translation></Text>
<Text Id="Zero" Alignment="Left" TypographyId="Default"><Translation Language="GB">0</Translation></Text>
<Text Id="PadHint" Alignment="Left" TypographyId="Default"><Translation Language="GB">Drag the knob to point the camera</Translation></Text>
```

## 2. Custom containers

Add both to `Application.CustomContainerDefinitions`. `PresetCard` is one carousel card, the item template of the ScrollWheel. `PanTiltPad` is the drag pad.

```json
{
  "Name": "PresetCard",
  "Width": 160,
  "Height": 120,
  "Components": [
    { "Type": "Box", "Name": "face", "Width": 160, "Height": 120, "Color": { "Red": 25, "Green": 66, "Blue": 88 } },
    { "Type": "TextArea", "Name": "nameText", "X": 8, "Y": 48, "Width": 144, "Height": 25, "TextId": "PresetDoor", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } }
  ]
}
```

```json
{
  "Name": "PanTiltPad",
  "Width": 220,
  "Height": 220,
  "Components": [
    { "Type": "Box", "Name": "padFace", "Width": 220, "Height": 220, "Color": { "Red": 20, "Green": 50, "Blue": 66 } },
    { "Type": "Box", "Name": "horizontalLine", "Y": 109, "Width": 220, "Height": 2, "Color": { "Red": 37, "Green": 70, "Blue": 88 } },
    { "Type": "Box", "Name": "verticalLine", "X": 109, "Width": 2, "Height": 220, "Color": { "Red": 37, "Green": 70, "Blue": 88 } },
    { "Type": "Box", "Name": "knob", "X": 92, "Y": 92, "Width": 36, "Height": 36, "Color": { "Red": 107, "Green": 244, "Blue": 220 } }
  ],
  "CustomTriggers": [
    { "Name": "Moved" }
  ]
}
```

- **Item template.** A ScrollWheel creates only enough `PresetCard` objects to fill its width, and reuses them while scrolling. Set everything about a card in the update function, every time.
- **Touch goes to the pad.** A touch goes to the frontmost touchable widget under the finger. Boxes are not touchable, so the pad gets every press, drag and release once the user code makes it touchable.
- **Custom trigger without a value.** `Moved` has no value; the View reads the pan and tilt from the pad. `PanTiltPadBase` gets a protected `emitMovedCallback()`.

## 3. Screen

Add this screen to `Application.Screens` (in a new project, rename the placeholder `Screen1` instead), and set `"StartupScreenName": "Camera"`.

```json
{
  "Name": "Camera",
  "Components": [
    { "Type": "Box", "Name": "background", "Width": 800, "Height": 480, "Color": { "Red": 12, "Green": 32, "Blue": 44 } },
    { "Type": "TextArea", "Name": "title", "X": 32, "Y": 20, "Width": 400, "Height": 41, "TextId": "CameraTitle", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } },
    {
      "Type": "ScrollWheel", "Name": "presetWheel", "Y": 76, "Width": 800, "Height": 120,
      "IsHorizontal": true, "ItemTemplateName": "PresetCard", "NumberofItems": 5, "InitialElement": 0,
      "ItemMargin": 10, "SelectedItemOffset": 310,
      "Easing": "Cubic", "EasingOption": "Out", "SwipeAcceleration": 1.0, "DragAcceleration": 1.0
    },
    { "Type": "TextArea", "Name": "presetText", "X": 32, "Y": 212, "Width": 400, "Height": 25, "TextId": "PresetChosen", "TextRotation": "0", "Color": { "Red": 107, "Green": 244, "Blue": 220 }, "Wildcard1": { "TextId": "PresetDoor", "UseBuffer": true, "BufferSize": 16 } },
    { "Type": "CustomContainerInstance", "Name": "pad", "X": 32, "Y": 250, "Width": 220, "Height": 220, "CustomContainerDefinitionName": "PanTiltPad" },
    { "Type": "TextArea", "Name": "panTiltText", "X": 280, "Y": 300, "Width": 480, "Height": 25, "TextId": "PanTilt", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 }, "Wildcard1": { "TextId": "Zero", "UseBuffer": true, "BufferSize": 5 }, "Wildcard2": { "TextId": "Zero", "UseBuffer": true, "BufferSize": 5 } },
    {
      "Type": "Container", "Name": "hintClip", "X": 280, "Y": 420, "Width": 480, "Height": 25,
      "Components": [
        { "Type": "TextArea", "Name": "hint", "Y": 25, "Width": 480, "Height": 25, "TextId": "PadHint", "TextRotation": "0", "Color": { "Red": 166, "Green": 198, "Blue": 214 } }
      ]
    }
  ],
  "Interactions": [
    { "InteractionName": "PadMoved", "Trigger": { "Type": "TriggerCustom", "TriggerComponent": "pad", "TriggerCustomTypeName": "PanTiltPad Moved happens" }, "Action": { "Type": "ActionCustom", "FunctionName": "padMoved" } },
    { "InteractionName": "RevealHint", "Trigger": { "Type": "TriggerScreenEntered" }, "Action": { "Type": "ActionMove", "ActionComponent": "hint", "X": 0, "Y": 0, "Duration": 400, "Easing": "Cubic", "EasingOption": "Out" } }
  ]
}
```

Notes:

- **ScrollWheel geometry.** Each item takes its template width plus `ItemMargin` on both sides: 160 + 2 × 10 = 180 px. `SelectedItemOffset` is where the selected item's 180 px slot starts, so 310 puts the selected card at 320 to 480, the center of the 800 px wheel. The wheel's height is the template height. Neighbor cards show on both sides and are cut off at the wheel's edges.
- **ScrollWheel behavior.** A drag scrolls, a swipe scrolls further depending on `SwipeAcceleration`, and the wheel always stops with an item at the selected offset. A tap on a card scrolls it to the center. `"IsCircular": true` makes it wrap around. `SwipeAcceleration` and `DragAcceleration` have a schema default of 0, so set them; 1.0 is the framework default.
- **No trigger for the ScrollWheel.** Designer offers no interaction for a ScrollWheel selection. The View sets a callback in code (section 6).
- **Clipped reveal.** `hint` starts just below `hintClip` (its `Y` is the clip's height), so the clip hides it. The `ActionMove` slides it up to 0, 0 when the screen opens, and it appears from the clip's edge. `X` and `Y` of the move are relative to the parent, like the widget's own. `tgfx check` does not report a widget outside its parent when an `ActionMove` moves it or it is `Moveable`.
- **Wipe instead of slide.** To uncover a widget that stays in place, change the clip's width from code instead, in a timer widget or the View's `handleTickEvent()` (see [animation.md](animation.md)). When the clip grows, call `invalidate()` after `setWidth()`; when it shrinks, call it before, so the uncovered or covered area is redrawn.
- **Two wildcards.** `panTiltText` has two buffered wildcards, so its buffers are `panTiltTextBuffer1` and `panTiltTextBuffer2` with `PANTILTTEXTBUFFER1_SIZE` and `PANTILTTEXTBUFFER2_SIZE`.

## 4. Card code

`gui/include/gui/containers/PresetCard.hpp`: add to the public section.

```cpp
void setPreset(touchgfx::TypedTextId name);
```

`gui/src/containers/PresetCard.cpp`: add.

```cpp
void PresetCard::setPreset(touchgfx::TypedTextId name)
{
    nameText.setTypedText(touchgfx::TypedText(name));
    nameText.invalidate();
}
```

## 5. Pad code

`PanTiltPadBase` has the Boxes and the emitter `emitMovedCallback()`.

`gui/include/gui/containers/PanTiltPad.hpp`:

```cpp
#ifndef PANTILTPAD_HPP
#define PANTILTPAD_HPP

#include <gui_generated/containers/PanTiltPadBase.hpp>

class PanTiltPad : public PanTiltPadBase
{
public:
    PanTiltPad();
    virtual ~PanTiltPad();

    virtual void initialize();
    virtual void handleClickEvent(const touchgfx::ClickEvent& event);
    virtual void handleDragEvent(const touchgfx::DragEvent& event);
    virtual void handleTickEvent();

    int getPan() const;  // -100 (left) to 100 (right)
    int getTilt() const; // -100 (down) to 100 (up)

protected:
    int16_t maxKnobX() const { return getWidth() - knob.getWidth(); }
    int16_t maxKnobY() const { return getHeight() - knob.getHeight(); }
    void moveKnobTo(int16_t x, int16_t y);
    void stopTicking();

    bool ticking;
};

#endif // PANTILTPAD_HPP
```

`gui/src/containers/PanTiltPad.cpp`:

```cpp
#include <gui/containers/PanTiltPad.hpp>
#include <touchgfx/Application.hpp>

PanTiltPad::PanTiltPad()
    : ticking(false)
{
    setTouchable(true);
}

PanTiltPad::~PanTiltPad()
{
    stopTicking();
}

void PanTiltPad::initialize()
{
    PanTiltPadBase::initialize();
}

void PanTiltPad::handleClickEvent(const touchgfx::ClickEvent& event)
{
    // Coordinates are relative to the pad, not the screen
    if (event.getType() == touchgfx::ClickEvent::PRESSED)
    {
        stopTicking();
        moveKnobTo(event.getX() - knob.getWidth() / 2, event.getY() - knob.getHeight() / 2);
    }
    else if (event.getType() == touchgfx::ClickEvent::RELEASED && !ticking)
    {
        // Spring back to the center
        touchgfx::Application::getInstance()->registerTimerWidget(this);
        ticking = true;
    }
    // CANCEL comes when the finger leaves the pad while dragging; drags and the release still follow
}

void PanTiltPad::handleDragEvent(const touchgfx::DragEvent& event)
{
    moveKnobTo(event.getNewX() - knob.getWidth() / 2, event.getNewY() - knob.getHeight() / 2);
}

void PanTiltPad::handleTickEvent()
{
    const int16_t dx = maxKnobX() / 2 - knob.getX();
    const int16_t dy = maxKnobY() / 2 - knob.getY();
    if (dx == 0 && dy == 0)
    {
        stopTicking();
        return;
    }
    // Move a quarter of the remaining distance each tick, at least one pixel
    const int16_t stepX = dx / 4 != 0 ? dx / 4 : (dx > 0) - (dx < 0);
    const int16_t stepY = dy / 4 != 0 ? dy / 4 : (dy > 0) - (dy < 0);
    moveKnobTo(knob.getX() + stepX, knob.getY() + stepY);
}

void PanTiltPad::moveKnobTo(int16_t x, int16_t y)
{
    x = MAX(0, MIN(maxKnobX(), x));
    y = MAX(0, MIN(maxKnobY(), y));
    if (x == knob.getX() && y == knob.getY())
    {
        return;
    }
    knob.moveTo(x, y);
    emitMovedCallback();
}

int PanTiltPad::getPan() const
{
    const int16_t center = maxKnobX() / 2;
    return (knob.getX() - center) * 100 / center;
}

int PanTiltPad::getTilt() const
{
    const int16_t center = maxKnobY() / 2;
    return (center - knob.getY()) * 100 / center;
}

void PanTiltPad::stopTicking()
{
    if (ticking)
    {
        touchgfx::Application::getInstance()->unregisterTimerWidget(this);
        ticking = false;
    }
}
```

- **Local coordinates.** `ClickEvent` and `DragEvent` coordinates are relative to the widget that receives them, so the code uses them as knob positions directly. A drag keeps going to the widget that got the press, also when the finger leaves it.
- **Redraw.** `knob.moveTo()` invalidates the old and the new area of the knob. Only that part of the pad is redrawn, not the whole pad or screen.
- **Ticks.** The pad is a timer widget only while it springs back, and a new press stops the spring. See [animation.md](animation.md) for the rules for timer widgets.
- **Swipes.** A release right after a fast drag also sends a `GestureEvent` before the release. The pad does not override `handleGestureEvent`, so it ignores it.

## 6. View

`CameraViewBase` declares `presetWheel` with the reused cards, the update function `virtual void presetWheelUpdateItem(PresetCard& item, int16_t itemIndex)`, the pad `pad` of type `PanTiltPad`, and `virtual void padMoved()`.

`gui/include/gui/camera_screen/CameraView.hpp`:

```cpp
#ifndef CAMERAVIEW_HPP
#define CAMERAVIEW_HPP

#include <gui_generated/camera_screen/CameraViewBase.hpp>
#include <gui/camera_screen/CameraPresenter.hpp>

class CameraView : public CameraViewBase
{
public:
    CameraView();
    virtual ~CameraView() {}
    virtual void setupScreen();
    virtual void tearDownScreen();

    virtual void presetWheelUpdateItem(PresetCard& item, int16_t itemIndex);
    virtual void padMoved();

protected:
    void presetChosen(int16_t itemIndex);

    touchgfx::Callback<CameraView, int16_t> presetChosenCallback;
};

#endif // CAMERAVIEW_HPP
```

`gui/src/camera_screen/CameraView.cpp`:

```cpp
#include <gui/camera_screen/CameraView.hpp>
#include <texts/TextKeysAndLanguages.hpp>

namespace
{
const touchgfx::TypedTextId PRESET_NAMES[] = { T_PRESETDOOR, T_PRESETGARDEN, T_PRESETGARAGE, T_PRESETDRIVEWAY, T_PRESETSTREET };
}

CameraView::CameraView()
    : presetChosenCallback(this, &CameraView::presetChosen)
{
}

void CameraView::setupScreen()
{
    CameraViewBase::setupScreen();
    presetWheel.setAnimateToCallback(presetChosenCallback);
}

void CameraView::tearDownScreen()
{
    CameraViewBase::tearDownScreen();
}

void CameraView::presetWheelUpdateItem(PresetCard& item, int16_t itemIndex)
{
    item.setPreset(PRESET_NAMES[itemIndex]);
}

void CameraView::presetChosen(int16_t itemIndex)
{
    // With "IsCircular": true the index can be outside 0..count-1, for example -1
    const int16_t count = sizeof(PRESET_NAMES) / sizeof(PRESET_NAMES[0]);
    itemIndex = ((itemIndex % count) + count) % count;
    touchgfx::Unicode::snprintf(presetTextBuffer, PRESETTEXT_SIZE, "%s", touchgfx::TypedText(PRESET_NAMES[itemIndex]).getText());
    presetText.invalidate();
}

void CameraView::padMoved()
{
    touchgfx::Unicode::snprintf(panTiltTextBuffer1, PANTILTTEXTBUFFER1_SIZE, "%d", pad.getPan());
    touchgfx::Unicode::snprintf(panTiltTextBuffer2, PANTILTTEXTBUFFER2_SIZE, "%d", pad.getTilt());
    panTiltText.invalidate();
}
```

- **Selection callback.** `setAnimateToCallback` reports the item the wheel scrolls to, after a drag, a swipe, a tap or `animateToItem()`. In a circular wheel the index can be negative or larger than the item count, so normalize it as `presetChosen()` does. `setItemSelectedCallback` is called on every release, also after a drag or swipe, so it is not a confirmation; to confirm a choice, use a separate button. `setItemPressedCallback` reports a press. `getSelectedItem()` returns the item being scrolled to, also during the animation.
- **Initial text.** The wildcard `TextId`s give the start values ("Door", 0 and 0), so the View does not have to write them in `setupScreen()`.
- In an application, pass the preset and the pan and tilt to the Presenter and Model, and from there to the camera.

## 7. Check it

Run `tgfx check`, `tgfx generate` and `tgfx compile --simulator`, then run this session with the `simulator-cli` skill:

```
frame start.png
tick 5
frame hint_mid.png 280 420 480 25
settle
frame hint_done.png 280 420 480 25
press 580 136
release
settle
frame tapped.png
press 400 136
press 340 136
press 280 136
press 220 136
release
settle
frame swiped.png
press 142 360
press 190 320
press 260 252
frame pad_dragged.png
release
settle
frame pad_back.png
quit
```

- `hint_mid` shows the hint partly risen and cut off at the bottom; `hint_done` shows it in place.
- The tap on the card right of the center scrolls it to the center: `tapped` shows Garden in the middle and "Preset: Garden".
- The fast drag to the left is a swipe. `swiped` shows a card further to the right in the middle, and its name in the preset text.
- `pad_dragged` shows the knob at the top right corner and "Pan 100%, tilt 100%": the finger left the pad, and the knob stays at its edge.
- `pad_back` shows the knob back in the center and "Pan 0%, tilt 0%".

## Further reading

- [Scroll Wheel](../../../../docs/development/ui-development/ui-components/containers/scroll-wheel.md)
- [Swipe Container](../../../../docs/development/ui-development/ui-components/containers/swipe-container.md)
- [Custom containers](../../../../docs/development/ui-development/touchgfx-engine-features/custom-containers.md)
- [Custom triggers and actions](../../../../docs/development/ui-development/touchgfx-engine-features/custom-triggers-and-actions.md)
- [Mixins](../../../../docs/development/ui-development/touchgfx-engine-features/mixins.md)
