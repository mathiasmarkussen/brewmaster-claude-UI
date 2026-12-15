# Animation: transitions, toasts and pulses

This recipe adds animation to the pool app from the `basic-app` recipe. Apply that recipe first. Changing screens slides the new screen in. A "Target saved" toast fades in when the target changes, stays for a moment, and fades out again. While the water is colder than the target, a "Heating" label pulses.

**Contents:** 1. Texts · 2. Screen transitions · 3. Toast animated by interactions · 4. Heating pulse animated from code · 5. Timing in C++: ticks and timer widgets · 6. Check it.

The recipe covers:

- slide screen transitions on `ActionGotoScreen`;
- widget animations defined as interactions in the `.touchgfx` file, with easing, a delay, and a second interaction that runs when the first one ends;
- starting such an interaction from user code with a custom action;
- animations started from user code with `startFadeAnimation`, and reacting when an animation ends;
- checking animations in the simulator by ticking a known number of frames;
- animating from C++ with `handleTickEvent`, `registerTimerWidget` and `unregisterTimerWidget`, and the limit on timer widgets.

The coordinates are for 800 × 480. Scale them for other resolutions.

## 1. Texts

Add these to `assets/texts/texts.xml` (see the `editing-texts` skill). They use the `Default` typography from `basic-app`.

```xml
<Text Id="TargetSaved" Alignment="Center" TypographyId="Default"><Translation Language="GB">Target saved</Translation></Text>
<Text Id="Heating" Alignment="Left" TypographyId="Default"><Translation Language="GB">Heating</Translation></Text>
```

## 2. Screen transitions

In the `.touchgfx` file, replace the transition of the two `ActionGotoScreen` actions. `OpenSettings` on Main:

```json
"Action": { "Type": "ActionGotoScreen", "ScreenTransitionType": "ScreenTransitionSlide", "ScreenTransitionDirection": "East", "ActionComponent": "Settings" }
```

`BackToMain` on Settings:

```json
"Action": { "Type": "ActionGotoScreen", "ScreenTransitionType": "ScreenTransitionSlide", "ScreenTransitionDirection": "West", "ActionComponent": "Main" }
```

Notes:

- **Direction.** With `East`, the new screen enters from the right edge and the old screen leaves to the left. `West` is the reverse, so the way back looks like the way out.
- **Length.** A slide takes 20 ticks (1/3 s at 60 fps) with cubic ease-out. The `.touchgfx` file has no setting for it.
- **Animation storage.** Slide needs an animation storage, an extra frame buffer. Without one, the screen changes at once, without a slide. The simulator has one. On the target, look at the third argument of `setFrameBufferStartAddresses` in `target/generated/TouchGFXGeneratedHAL.cpp`: `(void*)0` means no animation storage. Enable it in the TouchGFX Generator settings in STM32CubeMX, or use `ScreenTransitionCover` or `ScreenTransitionWipe`, which do not need it. See [`docs/development/ui-development/touchgfx-engine-features/animation-storage.md`](../../../../docs/development/ui-development/touchgfx-engine-features/animation-storage.md).

## 3. Toast animated by interactions

Append the toast to the `Components` of Main. It starts fully transparent.

```json
{ "Type": "TextArea", "Name": "savedToast", "X": 200, "Y": 440, "Width": 400, "Height": 25, "TextId": "TargetSaved", "TextRotation": "0", "Color": { "Red": 107, "Green": 244, "Blue": 220 }, "Alpha": 0, "Fadeable": true }
```

Add a custom action to the Main screen object, next to `Components` and `Interactions`. The View calls it to start the toast.

```json
"CustomActions": [ { "Name": "showSavedToast" } ]
```

Append two interactions to the `Interactions` of Main. The first fades the toast in when `showSavedToast` is called. The second runs when the first has ended: it waits 1.5 s and fades the toast out.

```json
{ "InteractionName": "ShowSavedToast", "HasCompletedTrigger": true, "Trigger": { "Type": "TriggerWhen", "ActionCustomTypeName": "Call Main showSavedToast" }, "Action": { "Type": "ActionFade", "ActionComponent": "savedToast", "Alpha": 255, "Duration": 250, "Easing": "Cubic", "EasingOption": "Out" } },
{ "InteractionName": "HideSavedToast", "Trigger": { "Type": "TriggerInteractionCompleted", "InteractionToTriggerOn": "ShowSavedToast" }, "Action": { "Type": "ActionFade", "ActionComponent": "savedToast", "Alpha": 0, "AnimationDelay": 1500, "Duration": 500, "Easing": "Cubic", "EasingOption": "In" } }
```

Notes:

- **Custom action name.** `CustomActions` declares the plain name. `TriggerWhen.ActionCustomTypeName` must be `"Call <Screen> <name>"`. A plain `"showSavedToast"` fails `tgfx check` with an unresolved reference. The generated `MainViewBase` gets a `virtual void showSavedToast()` that starts the interaction; call it from the View.
- **`HasCompletedTrigger`.** Set `"HasCompletedTrigger": true` on every interaction that another interaction triggers on. Without it, the second interaction is left out of the generated code, and the toast never fades out. `tgfx check` reports this as `chained-interaction`.
- **Mixins.** An `ActionFade` makes the widget a `FadeAnimator<TextArea>`, and an `ActionMove` makes it a `MoveAnimator<...>`. `"Fadeable": true` and `"Moveable": true` do the same for widgets that only user code animates. FadeAnimator does not work on a Container; fade its children instead.
- **Times.** `Duration` and `AnimationDelay` are in milliseconds. The generated code converts them to ticks at 60 fps: 250 ms is 15 ticks, 1500 ms is 90 ticks and 500 ms is 30 ticks. The generated comments show the values.
- **Easing.** `Easing` is one of `Linear`, `Quad`, `Cubic`, `Quart`, `Quint`, `Sine`, `Expo`, `Circ`, `Back`, `Elastic` or `Bounce`. `EasingOption` is `In`, `Out` or `InOut`. In C++ they are functions such as `touchgfx::EasingEquations::cubicEaseOut`.
- **Delay is not reset.** The generated fade-out calls `savedToast.setFadeAnimationDelay(90)`, and nothing resets it. The next `showSavedToast()` would wait 90 ticks before fading in. Call `setFadeAnimationDelay(0)` before `showSavedToast()`, as in the code below.

## 4. Heating pulse animated from code

Append the label to the `Components` of Main. It is hidden until the code shows it. `Fadeable` gives it the FadeAnimator mixin, because no interaction animates it.

```json
{ "Type": "TextArea", "Name": "heatingText", "X": 32, "Y": 184, "Width": 300, "Height": 25, "TextId": "Heating", "TextRotation": "0", "Color": { "Red": 255, "Green": 170, "Blue": 60 }, "Visible": false, "Fadeable": true }
```

`gui/include/gui/main_screen/MainView.hpp`: change the constructor and extend the private section of the class from `basic-app`.

```cpp
class MainView : public MainViewBase
{
public:
    MainView() : heatingFadeEndedCallback(this, &MainView::heatingFadeEnded) {}
    // ... as before

private:
    void updateTarget();
    void targetSaved();
    void updateHeating();
    void heatingFadeEnded(const touchgfx::FadeAnimator<touchgfx::TextArea>& text);

    touchgfx::Callback<MainView, const touchgfx::FadeAnimator<touchgfx::TextArea>&> heatingFadeEndedCallback;
};
```

`gui/src/main_screen/MainView.cpp`: the changes to the `basic-app` code are the constants, the extra lines in `setupScreen`, `updateMeasured`, `lowerTarget`, `raiseTarget` and `updateTarget`, and the three new functions.

```cpp
#include <gui/main_screen/MainView.hpp>
#include <gui/common/Temperature.hpp>

namespace
{
const uint8_t PULSE_LOW_ALPHA = 60;
const uint16_t PULSE_TICKS = 40;
}

void MainView::setupScreen()
{
    MainViewBase::setupScreen();
    heatingText.setFadeAnimationEndedAction(heatingFadeEndedCallback);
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
    updateHeating();
}

void MainView::lowerTarget()
{
    presenter->adjustTarget(-1);
    updateTarget();
    targetSaved();
}

void MainView::raiseTarget()
{
    presenter->adjustTarget(1);
    updateTarget();
    targetSaved();
}

void MainView::updateTarget()
{
    const Model& model = presenter->getModel();
    formatTemperature(targetValueBuffer, TARGETVALUE_SIZE, model.getTarget(), model.getUnit());
    targetValue.invalidate();
    updateHeating();
}

void MainView::targetSaved()
{
    // The generated fade-out leaves its delay set on the widget. Clear it, or the next fade-in waits for it.
    savedToast.setFadeAnimationDelay(0);
    showSavedToast();
}

void MainView::updateHeating()
{
    const Model& model = presenter->getModel();
    const bool heating = model.getMeasured() < model.getTarget();
    if (heating == heatingText.isVisible())
    {
        return;
    }
    if (heating)
    {
        heatingText.setAlpha(255);
        heatingText.setVisible(true);
        heatingText.invalidate();
        heatingText.startFadeAnimation(PULSE_LOW_ALPHA, PULSE_TICKS, touchgfx::EasingEquations::sineEaseInOut);
    }
    else
    {
        heatingText.cancelFadeAnimation();
        heatingText.setVisible(false);
        heatingText.invalidate();
    }
}

void MainView::heatingFadeEnded(const touchgfx::FadeAnimator<touchgfx::TextArea>& text)
{
    // Called when each half of the pulse ends: fade back the other way, so the text pulses until it is hidden.
    const uint8_t nextAlpha = text.getAlpha() == 255 ? PULSE_LOW_ALPHA : 255;
    heatingText.startFadeAnimation(nextAlpha, PULSE_TICKS, touchgfx::EasingEquations::sineEaseInOut);
}
```

Notes:

- **Ticks, not milliseconds.** In C++, `startFadeAnimation(endAlpha, duration, easing)` takes the duration in ticks. The animation starts from the current alpha.
- **Animation ended.** `setFadeAnimationEndedAction` takes a callback that is called once each time a fade ends. Starting a new fade inside the callback is safe; the generated code for chained interactions does the same. Do not set an ended action on a widget that an interaction also animates, because the generated code replaces it.
- **Moving widgets.** `MoveAnimator` works the same way: `startMoveAnimation(endX, endY, duration, easingX, easingY)`, `setMoveAnimationEndedAction`, `cancelMoveAnimation` and `setMoveAnimationDelay`.
- **Stopping.** `cancelFadeAnimation()` stops the fade where it is, without calling the ended callback. After `setVisible(false)`, call `invalidate()`: it redraws the area also for a hidden widget. (`invalidateContent()` does nothing on a hidden widget.)

## 5. Timing in C++: ticks and timer widgets

Designer interactions cover fades, moves and a few timed actions: the `TriggerOnEveryTick` trigger runs an action every `TickCount` ticks, and `ActionDelay` waits before the next chained interaction. Progress indicators (`BoxProgress`, `CircleProgress`, `LineProgress`, `ImageProgress`, `TextProgress`) animate to a new value by themselves with `updateValue(value, duration)`, or the `ActionUpdateValue` interaction. Anything else that changes over time is written in C++, in a `handleTickEvent()` function.

**Ticks.** A tick is one frame of the display, about 16.7 ms at 60 frames per second, not a millisecond. 30 ticks is 0.5 s. If the target loses frames, time measured in ticks runs slow; `HAL::getInstance()->getLCDRefreshCount()` gives the number of display refreshes since the previous tick.

**Who gets ticks.**

| Object | Gets `handleTickEvent()` |
| --- | --- |
| The View (the screen) | Always, every tick. Override `handleTickEvent()` in the View; no registration. |
| Model | `Model::tick()`, every tick. Use it for data and hardware, not for drawing. |
| A widget or custom container | Only while it is registered with `touchgfx::Application::getInstance()->registerTimerWidget(this)`. |

Rules for timer widgets, from `touchgfx/Application.hpp`:

- **Register only while needed.** Call `registerTimerWidget(this)` when the animation starts and `unregisterTimerWidget(this)` when it ends, as below. A widget that stays registered costs a call every tick.
- **Registrations are counted.** Registering the same widget twice needs two `unregisterTimerWidget` calls. Keep a `ticking` flag, as below, so the widget registers once.
- **At most 32 timer widgets** (`Application::MAX_TIMER_WIDGETS`) for the whole application, including the framework's own: every `FadeAnimator`, `MoveAnimator` and other animator mixin registers while it animates, a custom container with an `ActionDelay` interaction registers while it waits, and every instance of a custom container with a `TriggerOnEveryTick` interaction stays registered as long as it exists. More registrations assert in the simulator and are silently ignored on the target, so the widget never animates. With many repeated animated widgets, such as list rows, let the View tick and update the rows from there instead.
- **Screen changes unregister everything.** All timer widgets are removed before the new screen is created, so a registration never carries over. Widgets of the new screen may register in their constructor, `initialize()` or `setupScreen()`.
- **No ticks during a screen transition.** While a slide or cover transition runs, neither the View nor timer widgets get ticks.

Example: the metric tiles of a dashboard count up to a new reading over 0.5 s instead of jumping. `MetricTile` is a custom container with a `TextAreaWithOneWildcard` named `reading`.

`gui/include/gui/containers/MetricTile.hpp`:

```cpp
class MetricTile : public MetricTileBase
{
public:
    MetricTile();
    virtual ~MetricTile();

    virtual void initialize();
    void setReading(uint16_t value);
    virtual void handleTickEvent();

private:
    static const uint8_t COUNT_TICKS = 30; // 0.5 s at 60 frames per second

    void showReading(uint16_t value);
    void stopTicking();

    bool hasReading;
    bool ticking;
    uint16_t startValue;
    uint16_t targetValue;
    uint8_t tick;
};
```

`gui/src/containers/MetricTile.cpp`:

```cpp
#include <gui/containers/MetricTile.hpp>
#include <touchgfx/Application.hpp>

MetricTile::MetricTile()
    : hasReading(false), ticking(false), startValue(0), targetValue(0), tick(0)
{
}

MetricTile::~MetricTile()
{
    stopTicking();
}

void MetricTile::initialize()
{
    MetricTileBase::initialize();
}

void MetricTile::setReading(uint16_t value)
{
    if (!hasReading)
    {
        // The first reading is shown at once
        hasReading = true;
        targetValue = value;
        showReading(value);
        return;
    }
    // Count from the value shown now, also when a count is already running
    startValue = touchgfx::Unicode::atoi(readingBuffer);
    targetValue = value;
    tick = 0;
    if (!ticking)
    {
        touchgfx::Application::getInstance()->registerTimerWidget(this);
        ticking = true;
    }
}

void MetricTile::handleTickEvent()
{
    tick++;
    const int32_t value = startValue + (static_cast<int32_t>(targetValue) - startValue) * tick / COUNT_TICKS;
    showReading(static_cast<uint16_t>(value));
    if (tick >= COUNT_TICKS)
    {
        stopTicking();
    }
}

void MetricTile::stopTicking()
{
    if (ticking)
    {
        touchgfx::Application::getInstance()->unregisterTimerWidget(this);
        ticking = false;
    }
}

void MetricTile::showReading(uint16_t value)
{
    touchgfx::Unicode::snprintf(readingBuffer, READING_SIZE, "%u", static_cast<unsigned>(value));
    reading.invalidate();
}
```

- **Invalidate only what changes.** `reading.invalidate()` redraws the number, not the whole tile.
- **Easing.** For a curve instead of a straight line, use the easing functions of `touchgfx/EasingEquations.hpp`, for example `EasingEquations::cubicEaseOut(tick, startValue, targetValue - startValue, COUNT_TICKS)`.
- **Destructor.** Unregistering in the destructor is safe also after a screen change, where the widget is no longer registered.
- **Checking it.** `Application::getInstance()->getTimerWidgetCountForDrawable(this)` returns how many times a widget is registered; print it with `touchgfx_printf` in the simulator while developing. In a headless session, `tick 30` after the value changes and a `crc` of the number's region shows when the count has ended.

## 6. Check it

Run `tgfx check`, `tgfx generate` and `tgfx compile --simulator`, then run this session with the `simulator-cli` skill. `click` runs 2 ticks, 1 for the press and 1 for the release, and the interaction runs on the release. Heating pulses, so the frame never stops changing; this session uses `tick` instead of `settle`.

```
frame heating_a.png
tick 20
frame heating_b.png
click targetPlus
tick 3
frame toast_in.png
tick 15
frame toast_full.png
tick 100
frame toast_out.png
tick 20
frame toast_gone.png
click targetPlus
tick 3
frame toast_again.png
click targetMinus
click targetMinus
click targetMinus
click targetMinus
click targetMinus
click targetMinus
tick 150
frame idle.png
tick 5
frame idle2.png
click settingsButton
tick 8
frame slide_mid.png
tick 15
frame settings.png
tick 5
frame settings2.png
click backButton
tick 8
frame slide_back_mid.png
tick 15
frame main_back.png
quit
```

The frames are taken at these ticks: `heating_a` 1, `heating_b` 21, `toast_in` 26, `toast_full` 41, `toast_out` 141, `toast_gone` 161, `toast_again` 166, `idle` 328, `slide_mid` 343 and `settings` 358.

- `heating_a` and `heating_b` have different `crc32` values, because Heating pulses (water 26.4 C, target 28.0 C). While something animates, no two frames are equal, so do not wait for a stable `crc32` then.
- The `+` click starts the toast. `toast_in` shows a faint "Target saved", `toast_full` shows it fully, `toast_out` shows it fading out after the 90-tick hold, and `toast_gone` has no toast.
- `toast_again` shows the toast fading in 3 ticks after the second click. Without the `setFadeAnimationDelay(0)` call, it stays invisible for 90 ticks.
- Six `-` clicks set the target to 26.0 C, below the water temperature, so Heating disappears. `idle` and `idle2` have the same `crc32`, because nothing animates any more.
- `slide_mid` shows Main moving out to the left and Settings coming in from the right. `settings` and `settings2` have the same `crc32`, so the slide has ended.
- `slide_back_mid` shows Settings moving out to the right and Main coming in from the left. `main_back` has the same `crc32` as `idle`.
- Running the same session again gives the same `crc32` values, so mid-animation frames can be compared between runs.

## Further reading

- [Screen transitions](../../../../docs/development/ui-development/touchgfx-engine-features/screen-transitions.md)
- [Animation storage](../../../../docs/development/ui-development/touchgfx-engine-features/animation-storage.md)
- [Mixins (FadeAnimator, MoveAnimator and others)](../../../../docs/development/ui-development/touchgfx-engine-features/mixins.md)
- [The main loop and ticks](../../../../docs/basic-concepts/rendering.md)
