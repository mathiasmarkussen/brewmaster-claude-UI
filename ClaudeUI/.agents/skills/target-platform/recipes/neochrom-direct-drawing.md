# Drawing with NeoChrom (GPU2D) calls

NeoChrom can draw more shapes than TouchGFX uses, such as rounded rectangles, circles, triangles and quadrilaterals. A custom widget can call these NemaGFX functions directly. The GPU draws the shape with anti-aliased edges, and the CPU is free for other work.

**Contents:** Rules for direct NemaGFX calls · 1. The widget · 2. Use it in a view · 3. Check it · Older TouchGFX versions · Pitfalls.

This recipe builds a `RoundedBox` widget: a filled rectangle with rounded corners, drawn with `nema_fill_rounded_rect_aa` on the target and in software in the simulator. The same pattern works for the other `nema_*` drawing functions.

Use it only when `target.md` says that the LCD class is `LCDGPU2D` or `LCDGPU2D_AXI`. On other targets, use a Canvas widget or compose standard widgets; see [../accelerators.md](../accelerators.md). For a rounded rectangle that never changes, an image or a 9-slice is also an option; see the "rounded corners" section of the `ui-recipes` skill's `design-assets.md`.

## Rules for direct NemaGFX calls

TouchGFX's LCD class (`LCDGPU2D`) issues its own NemaGFX commands to the same command list. A widget that calls NemaGFX must fit in:

1. **Framebuffer coordinates.** Convert the widget's absolute rectangle and the invalidated area with `DisplayTransformation::transformDisplayToFrameBuffer`. They differ from display coordinates when the display is rotated.
2. **Command list.** Call `HALGPU2D::getInstance()->bindExecBuffer()` first.
3. **Destination.** Call `bindFrameBufferTexture()` on the LCD object. It binds the framebuffer that TouchGFX is drawing into, which can also be a dynamic bitmap.
4. **State through `NemaState`.** Set the clipping rectangle, blend mode and constant alpha with `NemaState::getInstance()`, not with `nema_set_clip`, `nema_set_blend_fill` and `nema_set_const_color`. `LCDGPU2D` caches this state in `NemaState`. A direct `nema_set_*` call makes the cache wrong, and later widgets are drawn with the wrong clipping or blending. If you must call a `nema_set_*` function that `NemaState` does not cover, call `NemaState::getInstance().reset()` afterwards. Restore any other setting you change, such as the anti-aliasing flags from `nema_enable_aa`.
5. **Clip to the invalidated area.** Pass the invalidated area as the clipping rectangle, so the GPU draws only what TouchGFX asked for.
6. **Submit** the command list as `LCDGPU2D` does: at once when the GPU is idle, otherwise at the end of the frame. Do not wait for the GPU, and do not call `HAL::lockFrameBuffer()`.
7. **Simulator.** The simulator has no GPU. Guard the NemaGFX code with `#ifndef SIMULATOR` and draw the same shape in software for the simulator, so that rendered frames still show it.

`NemaState` exists from TouchGFX 4.27.1. Check that `touchgfx_nema/NemaState.hpp` exists in the project. In older versions, `LCDGPU2D` sets the clipping, blending and alpha before each draw itself, so use the `nema_set_*` calls shown in [Older TouchGFX versions](#older-touchgfx-versions).

## 1. The widget

`RoundedBox` derives from `CanvasWidget`. On the target it overrides `draw()` and uses the GPU. In the simulator, `CanvasWidget::draw()` calls `drawCanvasWidget()`, which draws the outline with Bezier curves.

`gui/include/gui/common/RoundedBox.hpp`:

```cpp
#ifndef ROUNDEDBOX_HPP
#define ROUNDEDBOX_HPP

#include <touchgfx/widgets/canvas/CanvasWidget.hpp>
#include <touchgfx/widgets/canvas/PainterRGB565.hpp>

/**
 * A filled rectangle with rounded corners. On NeoChrom targets it is drawn by the GPU with
 * nema_fill_rounded_rect_aa. In the simulator it is drawn in software as a canvas path.
 */
class RoundedBox : public touchgfx::CanvasWidget
{
public:
    RoundedBox();

    void setColor(touchgfx::colortype newColor);

    touchgfx::colortype getColor() const
    {
        return color;
    }

    void setRadius(int16_t newRadius);

    int16_t getRadius() const
    {
        return radius;
    }

#ifndef SIMULATOR
    virtual void draw(const touchgfx::Rect& invalidatedArea) const;
#endif

    virtual bool drawCanvasWidget(const touchgfx::Rect& invalidatedArea) const;

    virtual touchgfx::Rect getSolidRect() const;

private:
    int16_t clampedRadius() const;

    touchgfx::PainterRGB565 painter;
    touchgfx::colortype color;
    int16_t radius;
};

#endif // ROUNDEDBOX_HPP
```

`gui/src/common/RoundedBox.cpp`:

```cpp
#include <gui/common/RoundedBox.hpp>
#include <touchgfx/Color.hpp>
#include <touchgfx/widgets/canvas/Canvas.hpp>

#ifndef SIMULATOR
#include <touchgfx/hal/HAL.hpp>
#include <touchgfx/transforms/DisplayTransformation.hpp>
#include <touchgfx_nema/HALGPU2D.hpp>
#include <touchgfx_nema/LCDGPU2D.hpp> // LCDGPU2D_AXI.hpp on STM32H7R/S and STM32N6
#include <touchgfx_nema/NemaState.hpp>
extern "C"
{
#include <nema_core.h>
#include <nema_provisional.h>
}
#endif

using namespace touchgfx;

RoundedBox::RoundedBox()
    : CanvasWidget(), color(0), radius(0)
{
    setPainter(painter);
}

void RoundedBox::setColor(colortype newColor)
{
    color = newColor;
    painter.setColor(newColor);
}

void RoundedBox::setRadius(int16_t newRadius)
{
    radius = newRadius;
}

int16_t RoundedBox::clampedRadius() const
{
    const int16_t maxRadius = MIN(getWidth(), getHeight()) / 2;
    return MAX(0, MIN(radius, maxRadius));
}

Rect RoundedBox::getSolidRect() const
{
    if (alpha < 255)
    {
        return Rect();
    }
    const int16_t r = clampedRadius();
    return Rect(0, r, getWidth(), getHeight() - 2 * r);
}

#ifndef SIMULATOR
void RoundedBox::draw(const Rect& invalidatedArea) const
{
    if (alpha == 0)
    {
        return;
    }

    // Nema works in framebuffer coordinates. These differ from display coordinates when the
    // display is rotated.
    Rect area = getAbsoluteRect();
    Rect clip = invalidatedArea;
    translateRectToAbsolute(clip);
    DisplayTransformation::transformDisplayToFrameBuffer(area);
    DisplayTransformation::transformDisplayToFrameBuffer(clip);

    HALGPU2D::getInstance()->bindExecBuffer();
    static_cast<LCDGPU2D&>(HAL::lcd()).bindFrameBufferTexture();

    // Change the GPU state only through NemaState. LCDGPU2D caches the state there and would
    // otherwise draw the next widget with this widget's clipping, blending or alpha.
    NemaState& state = NemaState::getInstance();
    state.setClippingRect(clip);
    state.setBlendModeFill(NEMA_BL_SIMPLE | NEMA_BLOP_MODULATE_A);
    state.setConstColorAlpha(alpha);

    nema_fill_rounded_rect_aa(area.x, area.y, area.width, area.height, clampedRadius(),
                              nema_rgba(Color::getRed(color), Color::getGreen(color), Color::getBlue(color), 0xFF));

    // Same as LCDGPU2D: start the GPU now if it is idle, otherwise submit at the end of the frame.
    const uint32_t NEMA_STATUS_REGISTER = 0xFC;
    if (nema_reg_read(NEMA_STATUS_REGISTER) == 0)
    {
        HALGPU2D::getInstance()->submitExecBuffer();
    }
    else
    {
        HALGPU2D::getInstance()->submitExecBufferOnEndframe();
    }
}
#endif

bool RoundedBox::drawCanvasWidget(const Rect& invalidatedArea) const
{
    // Software path, used by the simulator: the outline with Bezier curves for the corners.
    const float w = getWidth();
    const float h = getHeight();
    const float r = clampedRadius();
    const float k = r * 0.4477f; // Distance from a corner to its Bezier control points: r * (1 - 0.5523)

    Canvas canvas(getPainter(), getAbsoluteRect(), invalidatedArea, alpha);
    canvas.moveTo(r, 0.0f);
    canvas.lineTo(w - r, 0.0f);
    canvas.cubicBezierTo(w - r, 0.0f, w - k, 0.0f, w, k, w, r);
    canvas.lineTo(w, h - r);
    canvas.cubicBezierTo(w, h - r, w, h - k, w - k, h, w - r, h);
    canvas.lineTo(r, h);
    canvas.cubicBezierTo(r, h, k, h, 0.0f, h - k, 0.0f, h - r);
    canvas.lineTo(0.0f, r);
    canvas.cubicBezierTo(0.0f, r, 0.0f, k, k, 0.0f, r, 0.0f);
    return canvas.render();
}
```

- **Blend mode.** `NEMA_BL_SIMPLE` blends the anti-aliased edges with what is behind. `NEMA_BLOP_MODULATE_A` applies the widget's alpha through the constant color, the same way `LCDGPU2D::fillRect` does for a Box with alpha.
- **Solid area.** `getSolidRect()` reports the band between the corners as opaque, so the widgets behind it are not drawn there. With alpha below 255 nothing is opaque.
- **Painter.** `PainterRGB565` is for a 16 bpp framebuffer, and is used only in the simulator. Use `PainterRGB888` for 24 bpp and `PainterARGB8888` for 32 bpp.
- **`LCDGPU2D_AXI`.** On STM32H7R/S and STM32N6 the LCD class is `LCDGPU2D_AXI`, which does not derive from `LCDGPU2D`. Include `touchgfx_nema/LCDGPU2D_AXI.hpp` and cast to `LCDGPU2D_AXI&`.
- **Other shapes.** `nema_graphics.h` and `nema_provisional.h` declare more functions, such as `nema_draw_rounded_rect_aa` for an outline, `nema_fill_circle_aa` and `nema_fill_triangle`. Use the same steps, and draw the same shape with `Canvas` for the simulator.

## 2. Use it in a view

The widget is created in user code, so Designer does not show it. In a screen whose ViewBase has no canvas buffer, give the simulator one. Look for `CANVAS_BUFFER_SIZE` in the generated ViewBase header; if it is there, the screen already has a buffer and you must not set up another one. The target needs no buffer, because the GPU path does not use the canvas renderer.

`gui/include/gui/settings_screen/SettingsView.hpp`: include the widget and add members.

```cpp
#include <gui/common/RoundedBox.hpp>
```

```cpp
private:
    RoundedBox pill;
    RoundedBox overlay;
```

`gui/src/settings_screen/SettingsView.cpp`:

```cpp
#include <touchgfx/Color.hpp>

#ifdef SIMULATOR
#include <touchgfx/canvas_widget_renderer/CanvasWidgetRenderer.hpp>
// RoundedBox draws in software in the simulator, which needs a canvas buffer. SettingsViewBase has
// none, because the screen has no canvas widgets in the .touchgfx file.
static uint8_t simulatorCanvasBuffer[12000];
#endif

void SettingsView::setupScreen()
{
#ifdef SIMULATOR
    touchgfx::CanvasWidgetRenderer::setupBuffer(simulatorCanvasBuffer, sizeof(simulatorCanvasBuffer));
#endif
    SettingsViewBase::setupScreen();

    pill.setPosition(512, 162, 218, 56);
    pill.setRadius(28);
    pill.setColor(touchgfx::Color::getColorFromRGB(0x2E, 0x7D, 0x32));
    add(pill);

    overlay.setPosition(600, 200, 150, 70);
    overlay.setRadius(16);
    overlay.setColor(touchgfx::Color::getColorFromRGB(0xD3, 0x2F, 0x2F));
    overlay.setAlpha(128);
    add(overlay);
}

void SettingsView::tearDownScreen()
{
    SettingsViewBase::tearDownScreen();
#ifdef SIMULATOR
    touchgfx::CanvasWidgetRenderer::resetBuffer();
#endif
}
```

- `add()` puts the widget on top of everything added before it. To put it behind existing widgets, use `insert(&background, pill)`, which adds it right after `background`.
- `setColor`, `setRadius` and `setAlpha` do not redraw the widget. Call `invalidate()` after changing them on a visible widget.
- A radius of half the height gives a pill shape. A larger radius is reduced to that.

## 3. Check it

1. Compile for the simulator and render the screen with the `simulator-cli` skill:

   ```
   screen Settings
   frame settings.png
   quit
   ```

   The pill has smooth corners, and the overlay shows the pill and the panel through it.

2. Compile for the target, for example with `tgfx compile --target`. If the link fails with an undefined `nema_fill_rounded_rect_aa`, the project's NemaGFX library is too old for that function; use `nema_fill_rounded_rect`, which takes integer coordinates.

3. Run it on the board and compare it with the simulator frame. Capture the board's framebuffer with `tgfx_probe.py screenshot` from the `measure-on-target` skill. The edges are drawn by different code: on an STM32U5G9J-DK2, all opaque pixels were identical to the simulator, while anti-aliased edge pixels and the blended overlay differed by a few color levels. Look for wrong clipping or blending on widgets drawn after the rounded box: they point to state changes that did not go through `NemaState`.

## Older TouchGFX versions

Without `touchgfx_nema/NemaState.hpp`, replace the three `state.` lines with:

```cpp
    nema_set_clip(clip.x, clip.y, clip.width, clip.height);
    nema_set_blend_fill(NEMA_BL_SIMPLE | NEMA_BLOP_MODULATE_A);
    nema_set_const_color(nema_rgba(0, 0, 0, alpha));
```

and remove the `NemaState.hpp` include. When the project is upgraded to a version with `NemaState`, change them back; otherwise widgets drawn after the rounded box can be drawn with its clipping and blending.

## Pitfalls

- **No canvas buffer in the simulator.** The software path asserts. A windowed simulator shows the assert; a headless `--dump-framebuffer` or `--cli` run shows a "Microsoft Visual C++ Runtime Library" dialog that you cannot see, and hangs. Stop the `simulator.exe` process and add the buffer as in step 2.
- **Target-only code in the simulator.** Without `#ifndef SIMULATOR`, the simulator build fails, because it has no NemaGFX headers.
- **Wrong target.** On a target without NeoChrom, `HALGPU2D::getInstance()` and the `LCDGPU2D` cast are invalid. Use this widget only when `target.md` says `LCDGPU2D` or `LCDGPU2D_AXI`.

## Further reading

- [Custom widgets](../../../../docs/development/ui-development/touchgfx-engine-features/custom-widgets.md)
- [TouchGFX on NeoChrom](../../../../docs/development/scenarios/touchgfx-on-gpu2d.md)
