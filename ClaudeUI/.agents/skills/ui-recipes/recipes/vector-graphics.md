# Vector graphics: SVG images, canvas widgets and the canvas buffer

This recipe adds a Dashboard screen to the pool app from the `basic-app` recipe. Apply that recipe first. The Dashboard has a water drop drawn from an SVG file and a pump fan, also an SVG, that spins while the water is colder than the target. It also has a round gauge made of Circle canvas widgets that shows the water temperature against the target.

**Contents:** 1. Prerequisites · 2. SVG files · 3. Texts · 4. Screens · 5. The canvas buffer · 6. Dashboard code · 7. Check it.

The recipe covers:

- adding SVG files to the project and showing them with `SvgImage`, scaled and rotated around a center;
- `Circle` canvas widgets used as a gauge track, a value arc and a target marker, updated from user code;
- the canvas buffer that the Canvas Widget Renderer (CWR) needs to draw them: the default size, the generated code, measuring the real need in the simulator, and overriding the size per screen;
- checking it in the simulator, including the CWR memory report.

In the simulator and on most targets, SVG images and canvas widgets are both drawn by CWR in software, one scan line at a time, with the canvas buffer as working memory. On targets with vector graphics acceleration, SVG images are drawn by the accelerator instead (fully with NeoChromVG, partly with NeoChrom); find out with the `target-platform` skill. Canvas widgets such as `Circle` use CWR everywhere. The coordinates are for 800 × 480. Scale them for other resolutions.

## 1. Prerequisites

- **Color depth.** SVG needs a 16, 24 or 32 bpp framebuffer. With a lower color depth, `tgfx generate` succeeds, but the image converter fails during compile with `SVG Rendering is not supported for used framebuffer format`. Circle and other canvas widgets work at all color depths.
- **Color depth in a hand-edited project.** The color depth is `SelectedColorDepth` in the `.touchgfx` file, but the tools do not update the files that depend on it. If you change it by hand, also set `framebuffer_bpp` (for example `"16"`), `opaque_image_format` (`"RGB565"` for 16 bpp, `"RGB888"` for 24 bpp) and `nonopaque_image_format` (`"ARGB8888"`) in `application.config`, `-DUSE_BPP=16` in `config/gcc/app.mk` and `<UseBPP>16</UseBPP>` in `config/msvs/Application.props`. Projects from STM32CubeMX get these from the TouchGFX Generator settings.
- **Target builds.** Enable Vector Rendering in the TouchGFX Generator settings in STM32CubeMX. Without it, the target link fails with an undefined `VectorRenderer::getInstance()`. The simulator does not need it.

## 2. SVG files

Put the files in `assets/images/`. `tgfx generate` converts every `.svg` file there into `generated/images/src/SVGDatabase.cpp`. In the `.touchgfx` file an `SvgImage` refers to the file name, such as `pool_drop.svg`. In code the ID is `SVG_POOL_DROP_ID`.

`assets/images/pool_drop.svg` (64 × 64), a drop with a vertical gradient and a highlight:

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">
  <defs>
    <linearGradient id="water" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#6BF4DC" />
      <stop offset="100%" stop-color="#1E6E86" />
    </linearGradient>
  </defs>
  <path d="M32 4C32 4 10 30 10 42A22 22 0 0 0 54 42C54 30 32 4 32 4Z" fill="url(#water)" />
  <path d="M20 42A12 12 0 0 0 32 54" fill="none" stroke="#F5FBFF" stroke-width="4" stroke-linecap="round" />
</svg>
```

`assets/images/pump_fan.svg` (96 × 96), three blades around the center (48, 48):

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96">
  <circle cx="48" cy="48" r="45" fill="#19425A" stroke="#6BF4DC" stroke-width="3" />
  <g fill="#F5FBFF">
    <path d="M48 48C38 36 38 16 48 10C58 16 58 36 48 48Z" />
    <path d="M48 48C38 36 38 16 48 10C58 16 58 36 48 48Z" transform="rotate(120 48 48)" />
    <path d="M48 48C38 36 38 16 48 10C58 16 58 36 48 48Z" transform="rotate(240 48 48)" />
  </g>
  <circle cx="48" cy="48" r="8" fill="#FFAA3C" />
</svg>
```

Authoring rules:

- **Size.** The image size comes from `width` and `height`. `viewBox` is ignored, so draw in pixel coordinates from (0, 0).
- **Supported.** Paths, basic shapes, groups, `transform` (including `rotate(a cx cy)`), fills and strokes, and `linearGradient` defined in `<defs>` with the default `gradientUnits="objectBoundingBox"`.
- **Not supported.** `<text>`, `radialGradient`, `<use>`, `<image>`, `clipPath`, `gradientTransform` and `stroke-dasharray`. The image converter warns about them. Convert text to paths in the drawing tool before export. See [`docs/development/ui-development/touchgfx-engine-features/svg.md`](../../../../docs/development/ui-development/touchgfx-engine-features/svg.md).
- **Cost.** Every path is filled by CWR on every redraw. Keep the number of paths low for images that animate.

## 3. Texts

Add these to `assets/texts/texts.xml` (see the `editing-texts` skill). They use the typographies from `basic-app`.

```xml
<Text Id="DashboardButton" Alignment="Center" TypographyId="Default"><Translation Language="GB">Dashboard</Translation></Text>
<Text Id="DashboardTitle" Alignment="Left" TypographyId="Heading"><Translation Language="GB">Dashboard</Translation></Text>
<Text Id="PumpLabel" Alignment="Center" TypographyId="Default"><Translation Language="GB">Pump</Translation></Text>
```

## 4. Screens

Append a button to the `Components` of Main, below the water text and left of `-`:

```json
{ "Type": "FlexButton", "Name": "dashboardButton", "X": 32, "Y": 360, "Width": 144, "Height": 64, "ButtonTrigger": { "Type": "ClickButtonTrigger" }, "ButtonStyles": [ { "Type": "TextButtonStyle", "Y": 19, "TextId": "DashboardButton", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } }, { "Type": "BoxWithBorderButtonStyle", "Width": 144, "Height": 64, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } } ] }
```

Append to the `Interactions` of Main:

```json
{ "InteractionName": "OpenDashboard", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "dashboardButton" }, "Action": { "Type": "ActionGotoScreen", "ScreenTransitionType": "ScreenTransitionNone", "ActionComponent": "Dashboard" } }
```

Append the Dashboard screen to `Screens`:

```json
{
  "Name": "Dashboard",
  "Components": [
    { "Type": "Box", "Name": "background", "Width": 800, "Height": 480, "Color": { "Red": 12, "Green": 32, "Blue": 44 } },
    { "Type": "TextArea", "Name": "title", "X": 32, "Y": 24, "Width": 400, "Height": 41, "TextId": "DashboardTitle", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } },
    { "Type": "FlexButton", "Name": "backButton", "X": 592, "Y": 20, "Width": 176, "Height": 54, "ButtonTrigger": { "Type": "ClickButtonTrigger" }, "ButtonStyles": [ { "Type": "TextButtonStyle", "Y": 14, "TextId": "Back", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } }, { "Type": "BoxWithBorderButtonStyle", "Width": 176, "Height": 54, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } } ] },
    { "Type": "SvgImage", "Name": "poolIcon", "X": 48, "Y": 128, "Width": 128, "Height": 128, "Image": "pool_drop.svg", "ImageHorizontalScale": 2.0, "ImageVerticalScale": 2.0 },
    { "Type": "Circle", "Name": "gaugeTrack", "X": 250, "Y": 110, "Width": 300, "Height": 300, "CenterX": 150.0, "CenterY": 150.0, "Radius": 130.0, "LineWidth": 24.0, "StartAngle": -135.0, "EndAngle": 135.0, "CapPrecision": "Round", "Color": { "Red": 25, "Green": 66, "Blue": 88 } },
    { "Type": "Circle", "Name": "gaugeValue", "X": 250, "Y": 110, "Width": 300, "Height": 300, "CenterX": 150.0, "CenterY": 150.0, "Radius": 130.0, "LineWidth": 24.0, "StartAngle": -135.0, "EndAngle": -135.0, "CapPrecision": "Round", "Color": { "Red": 107, "Green": 244, "Blue": 220 } },
    { "Type": "Circle", "Name": "targetMarker", "X": 250, "Y": 110, "Width": 300, "Height": 300, "CenterX": 150.0, "CenterY": 150.0, "Radius": 130.0, "LineWidth": 40.0, "StartAngle": -136.0, "EndAngle": -134.0, "CapPrecision": "Butt", "Color": { "Red": 255, "Green": 170, "Blue": 60 } },
    { "Type": "TextArea", "Name": "gaugeText", "X": 250, "Y": 227, "Width": 300, "Height": 67, "TextId": "BigValue", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 }, "Wildcard1": { "UseBuffer": true, "BufferSize": 12 } },
    { "Type": "SvgImage", "Name": "pumpFan", "X": 624, "Y": 192, "Width": 96, "Height": 96, "Image": "pump_fan.svg", "ImageHorizontalScale": 1.0, "ImageVerticalScale": 1.0, "RotationCenterX": 48.0, "RotationCenterY": 48.0 },
    { "Type": "TextArea", "Name": "pumpLabel", "X": 600, "Y": 304, "Width": 144, "Height": 25, "TextId": "PumpLabel", "TextRotation": "0", "Color": { "Red": 166, "Green": 198, "Blue": 214 } }
  ],
  "Interactions": [
    { "InteractionName": "BackToMain", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "backButton" }, "Action": { "Type": "ActionGotoScreen", "ScreenTransitionType": "ScreenTransitionNone", "ActionComponent": "Main" } }
  ],
  "OverrideDefaultBufferSize": true,
  "CanvasBufferSize": 16000
}
```

Notes:

- **SVG scale.** Always set `ImageHorizontalScale` and `ImageVerticalScale`. Their schema default is 0.0, not 1.0. The widget size does not scale the image: the 64 × 64 drop needs scale 2.0 to fill its 128 × 128 widget, and anything outside the widget is clipped.
- **SVG rotation.** `RotationCenterX` and `RotationCenterY` are widget coordinates of the image after scaling and `ImagePosition`. Here the image is 96 × 96 at scale 1.0 and position 0, 0, so 48, 48 is the center of the fan; scaled to 2.0 it would be 96, 96. The generated code calls `setRotationCenter(48, 48)`. The interactions `ActionRotateSVGImage` and `ActionScaleSVGImage` can also rotate and scale an SVG without code.
- **Circle geometry.** `CenterX`, `CenterY` and `Radius` are relative to the widget. The radius is the middle of the line, so the arc reaches `Radius + LineWidth / 2` = 142 from the center, which fits inside the 300 × 300 widget. Make the widget no larger than needed; CWR works on the whole invalidated area.
- **Angles.** 0 is straight up and angles grow clockwise. -135 to 135 is a 270° arc open at the bottom. `gaugeValue` starts as an empty arc and the code moves its end.
- **CapPrecision.** `"Round"` gives round line ends. `"Butt"` gives square ends, used for the 2° wide target marker, which is wider than the track so it sticks out on both sides.
- **Stacking.** Later components are drawn on top. The track is first, then the value arc, then the marker and the text.

## 5. The canvas buffer

CWR needs a buffer in RAM while it draws. Designer generates one for each screen that has canvas widgets or SVG images, as a member of the ViewBase, so it is part of the screen's memory in the FrontendHeap. `generated/gui_generated/include/gui_generated/dashboard_screen/DashboardViewBase.hpp`:

```cpp
static const uint32_t CANVAS_BUFFER_SIZE = 16000;
uint8_t canvasBuffer[CANVAS_BUFFER_SIZE];
```

The ViewBase constructor calls `touchgfx::CanvasWidgetRenderer::setupBuffer(canvasBuffer, CANVAS_BUFFER_SIZE);` and the destructor calls `touchgfx::CanvasWidgetRenderer::resetBuffer();`.

- **Default size.** Without the override, the size is display width × 3 × 5 bytes, 12000 for 800 px wide. That is enough for simple canvas widgets but often not for SVG; the documentation suggests 20–30 KB for SVG on a large display.
- **Override.** `"OverrideDefaultBufferSize": true` and `"CanvasBufferSize"` on the screen object set the size in bytes. The setting is per screen, and only one screen exists at a time, so the largest screen decides the RAM cost.
- **Canvas widgets created in user code.** Designer only generates a buffer when the screen has canvas widgets or SVG images in the `.touchgfx` file. If they are only created in user code, set the override to get a buffer generated.
- **Too small.** The draw is split into smaller parts and drawn in several passes. The result is the same, but it costs CPU time. If even a single scan line does not fit, parts of the shape are not drawn.

Measure the real need in the simulator. `setWriteMemoryUsageReport` exists only in simulator builds, so guard it with `#ifdef SIMULATOR`. The report goes to stderr each time a draw needs more memory than before:

```
CWR requires 12984 bytes
CWR requires 13952 bytes (976 bytes missing)
CWR will split draw into multiple draws due to limited memory.
```

The first line is fine. The second and third lines mean the buffer is too small; the third line comes from SVG drawing. With the default 12000 bytes, this Dashboard needs 13952 bytes at most, so `CanvasBufferSize` is set to 16000 to leave some margin. Measure again after adding or enlarging canvas widgets or SVG images, and check the screen in its worst state, such as a full gauge.

## 6. Dashboard code

`gui/include/gui/dashboard_screen/DashboardPresenter.hpp`: add to the public section.

```cpp
const Model& getModel() const { return *model; }
void measuredChanged() override;
```

`gui/src/dashboard_screen/DashboardPresenter.cpp`:

```cpp
void DashboardPresenter::measuredChanged()
{
    view.updateGauge();
}
```

`gui/include/gui/dashboard_screen/DashboardView.hpp`:

```cpp
#include <gui_generated/dashboard_screen/DashboardViewBase.hpp>
#include <gui/dashboard_screen/DashboardPresenter.hpp>

class DashboardView : public DashboardViewBase
{
public:
    DashboardView() {}
    virtual ~DashboardView() {}
    virtual void setupScreen();
    virtual void tearDownScreen();
    virtual void handleTickEvent();
    void updateGauge();
};
```

`gui/src/dashboard_screen/DashboardView.cpp`:

```cpp
#include <gui/dashboard_screen/DashboardView.hpp>
#include <gui/common/Temperature.hpp>
#include <touchgfx/canvas_widget_renderer/CanvasWidgetRenderer.hpp>

namespace
{
// The gauge shows 10.0 C to 40.0 C, the range of the target, on a 270 degree arc.
const int16_t GAUGE_MIN = 100;
const int16_t GAUGE_MAX = 400;
const int16_t ARC_START = -135;
const int16_t ARC_SWEEP = 270;
const int16_t FAN_DEGREES_PER_TICK = 6;

int16_t gaugeAngle(int16_t tenthsCelsius)
{
    const int16_t value = tenthsCelsius < GAUGE_MIN ? GAUGE_MIN : (tenthsCelsius > GAUGE_MAX ? GAUGE_MAX : tenthsCelsius);
    return ARC_START + (value - GAUGE_MIN) * ARC_SWEEP / (GAUGE_MAX - GAUGE_MIN);
}
} // namespace

void DashboardView::setupScreen()
{
    DashboardViewBase::setupScreen();
#ifdef SIMULATOR
    touchgfx::CanvasWidgetRenderer::setWriteMemoryUsageReport(true);
#endif
    updateGauge();
}

void DashboardView::tearDownScreen()
{
    DashboardViewBase::tearDownScreen();
}

void DashboardView::updateGauge()
{
    const Model& model = presenter->getModel();
    // updateArcEnd and updateArc invalidate the part of the arc that changed. setArc does not.
    gaugeValue.updateArcEnd(gaugeAngle(model.getMeasured()));
    const int16_t target = gaugeAngle(model.getTarget());
    targetMarker.updateArc(target - 1, target + 1);
    formatTemperature(gaugeTextBuffer, GAUGETEXT_SIZE, model.getMeasured(), model.getUnit());
    gaugeText.invalidate();
}

void DashboardView::handleTickEvent()
{
    const Model& model = presenter->getModel();
    if (model.getMeasured() >= model.getTarget())
    {
        return; // The pump only runs while the water is colder than the target.
    }
    int16_t rotation = static_cast<int16_t>(pumpFan.getRotation()) + FAN_DEGREES_PER_TICK;
    if (rotation >= 360)
    {
        rotation -= 360;
    }
    pumpFan.invalidateContent();
    pumpFan.setRotation(rotation);
    pumpFan.invalidateContent();
}
```

Notes:

- **Updating a Circle.** `updateArcEnd`, `updateArcStart` and `updateArc` change the arc and invalidate only the changed part. `setArc`, `setRadius`, `setLineWidth` and `setCenter` do not invalidate; call `invalidateContent()` before and after them. The angles are stored as fixed point, so `int` and `float` both work.
- **Updating an SVGImage.** `setRotation`, `setScale` and `setImagePosition` do not invalidate. Call `invalidateContent()` before and after the change: it invalidates only the area the image covers with the current transformation, so the call before clears the old position and the call after draws the new one.
- **CPU time.** In the simulator and on targets without vector graphics acceleration, every invalidated SVG or canvas widget is drawn again by CWR in software. Here the fan redraws its 96 × 96 area on every tick, 6° per tick, one turn a second at 60 fps. Keep animated vector graphics small, and stop the animation when nothing changes, as the fan does when the water is warm enough.

## 7. Check it

Run `tgfx check`, `tgfx generate` and `tgfx compile --simulator`, then run this session with the `simulator-cli` skill. Keep the application's stderr to read the CWR report.

```
frame main.png
click dashboardButton
tick 3
frame dash_a.png
tick 5
frame dash_b.png
click backButton
tick 3
click targetPlus
click targetPlus
click targetPlus
click targetPlus
click dashboardButton
tick 3
frame dash_target.png
quit
```

- The ready line lists `"Dashboard"` in `screens`, and `main` shows the Dashboard button left of `-`.
- `dash_a` shows the drop with its gradient, the fan, `26.4 C` in the gauge, the teal arc from the lower left to just short of the top (12°), and the orange marker at 27° for the 28.0 C target.
- `dash_b` has a different `crc32` from `dash_a`, because the fan turns (water 26.4 C, target 28.0 C).
- Four `+` clicks on Main raise the target to 30.0 C. In `dash_target`, the marker is at 45°; the value arc has not changed.
- stderr has `CWR requires` lines and no `bytes missing` or `split draw` lines. With `"OverrideDefaultBufferSize": false` (12000 bytes), it has `CWR requires 13952 bytes (976 bytes missing)` and `CWR will split draw into multiple draws due to limited memory.`, and the frames still have the same `crc32` values.

## Further reading

- [SVG](../../../../docs/development/ui-development/touchgfx-engine-features/svg.md)
- [SvgImage](../../../../docs/development/ui-development/ui-components/images/svg-image.md)
- [Canvas widgets and the canvas buffer](../../../../docs/development/ui-development/touchgfx-engine-features/canvas-widgets.md)
- [Circle](../../../../docs/development/ui-development/ui-components/shapes/circle.md)
- [Gauge](../../../../docs/development/ui-development/ui-components/miscellaneous/gauge.md)
