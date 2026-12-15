# Graphics accelerators

Find the target first, as described in [SKILL.md](SKILL.md). This page needs the LCD class, what the DMA class's `getBlitCaps()` returns, and the MCU.

## Which accelerator

| LCD class | `getBlitCaps()` of the DMA class | Accelerator |
| --- | --- | --- |
| `LCDGPU2D`, or `LCDGPU2D_AXI` on STM32H7R/S and STM32N6. The HAL derives from `HALGPU2D`. | Any | NeoChrom (GPU2D). On STM32U5F7, U5G7, U5F9 and U5G9 it is NeoChromVG, which also draws vector graphics. Most of these MCUs also have Chrom-ART, used for L8 images. |
| `LCDDMA2D3_CMDList_16bpp`, `_24bpp` or `_32bpp` | Any | Chrom-ART2 (DMA2D version 3, command list based) |
| `LCD16bpp`, `LCD24bpp`, `LCD32bpp`, `LCD32bpp_XRGB8888` | `BLIT_OP_*` flags | Chrom-ART (DMA2D). The flags list what it does; `BLIT_OP_COPY_L8` means L8 images are accelerated. |
| Any other, or the classes above | `0` | None. The CPU draws everything. |

`TouchGFXDMA` is a DMA class that the board integrator wrote. Read its `getBlitCaps()` and its `setupDataCopy` and `setupDataFill` functions to see what it does.

Capability tables for each accelerator, and which widgets each accelerates, are in [`docs/basic-concepts/performance.md`](../../../docs/basic-concepts/performance.md) under "Graphics Accelerators". Which MCUs have which accelerator is in [`docs/development/hardware-selection/hardware-components/hardware-selection-mcu.md`](../../../docs/development/hardware-selection/hardware-components/hardware-selection-mcu.md).

## On every target

- Every frame, TouchGFX draws only the invalidated areas, and draws every widget that overlaps them. Invalidate only what changed: call `invalidate()` on the widget that changed, not on the screen or a large container.
- A widget behind an opaque widget is not drawn. Images without transparent pixels, Boxes with alpha 255 and widgets that report a solid area through `getSolidRect()` hide what is behind them.
- Alpha below 255 on a widget, and transparent pixels in an image, are blended in every frame. Blending reads the framebuffer as well as writing it.
- A Box is cheaper than an image of a flat color, in both flash and render time.
- Pre-render effects that do not change, such as shadows and gradients, into images instead of computing them in every frame.
- The simulator has no accelerator. Measure render time on the target, as described in [`docs/development/touchgfx-hal-development/scenarios/scenarios-measure-performance.md`](../../../docs/development/touchgfx-hal-development/scenarios/scenarios-measure-performance.md).

## No accelerator

The CPU draws every pixel. Render time grows with the number of pixels drawn and the work per pixel.

- Keep invalidated areas small, and avoid alpha and transparent images over large areas.
- Use the framebuffer's own format for opaque images, such as RGB565 on a 16 bpp framebuffer. Conversion costs CPU time.
- Avoid TextureMapper, ScalableImage and large canvas widgets in animations. Use images at their final size and rotation.
- Compressed images and L8 images cost CPU time to decode. Use them to save flash, not for content that is redrawn often.

## Chrom-ART (DMA2D)

Chrom-ART fills rectangles, copies and blends images, and converts pixel formats, while the CPU continues with the next widget.

| Accelerated | Not accelerated, done by the CPU |
| --- | --- |
| Box, Image, Button and other widgets built from images and boxes | TextureMapper, ScalableImage |
| Images in RGB565, RGB888 and ARGB8888 | Compressed images (RLE, LZW9, QOI), which are decoded by the CPU |
| L8_RGB888 and L8_ARGB8888 images | L8_RGB565 images |
| Alpha blending | Shape calculation of Circle, Line, Shape, Graph and SVG. The pixels are blended by Chrom-ART. |
| Text, partly | |

- Use L8_RGB888 for opaque palette images and L8_ARGB8888 for transparent ones, not L8_RGB565. The exception is images read from serial (not memory mapped) flash on a 16 bpp framebuffer, where L8_RGB565 is faster to copy.
- Pre-render rotated and scaled images instead of using TextureMapper or ScalableImage in animations.

## Chrom-ART2 (DMA2D version 3)

As Chrom-ART, and also L8_RGB565 images, A1 and A2 formats and down-scaling with nearest neighbor, so ScalableImage is partly accelerated. Operations are queued in a command list in RAM (`TouchGFX_Ringbuffer` and `TouchGFX_Linearbuffers` sections).

## NeoChrom (GPU2D)

NeoChrom fills, copies, blends, scales and rotates images, and draws text and vector fonts. It runs from a command list, while the CPU continues with the next widget.

| Accelerated | Not accelerated |
| --- | --- |
| Box, Image, text, vector fonts | L8 images: drawn by Chrom-ART if the MCU has it, otherwise by the CPU. With TextureMapper and ScalableImage, the CPU draws them. |
| TextureMapper, ScalableImage, rotation and scaling | L8_RGB565 images are not supported. Use L8_RGB888 or L8_ARGB8888. |
| Images in RGB565, RGB888 and ARGB8888 | Compressed RGB images (QOI), which are decoded by the CPU |
| SVG images, partly; fully on NeoChromVG | Shape calculation of Circle, Line, Shape and Graph |

- TextureMapper and ScalableImage are cheap. Use them for rotating and scaling instead of many pre-rendered images.
- Do not use L8 or compressed images for content that is redrawn often. Use them only to save flash on static content.
- On STM32U5, keep the framebuffers in internal SRAM. NeoChrom writing to a framebuffer in external RAM competes with the display controller for the bus. If a framebuffer must be in external RAM, do not use NeoChrom.
- The framebuffer must be RGB565, RGB888 or ARGB8888. STM32H7R/S supports RGB888 only through the GFXMMU, and STM32N6 not at all. See [`docs/development/scenarios/touchgfx-on-gpu2d.md`](../../../docs/development/scenarios/touchgfx-on-gpu2d.md).
- NeoChrom can draw more than TouchGFX uses, such as rounded rectangles, circles and triangles. A custom widget can call these functions directly; see [recipes/neochrom-direct-drawing.md](recipes/neochrom-direct-drawing.md).

## NeoChromVG

As NeoChrom, and it also draws vector graphics in hardware: SVG images, vector fonts and paths drawn through `VectorRenderer`. Prefer an SVG image over a large bitmap when the image can be scaled, rotated or recolored. Vector rendering needs a stencil buffer of 1 byte per framebuffer pixel, set up by `nema_vg_init_stencil_pool` in the target code.

## Custom drawing code

When a widget's look cannot be built from standard widgets, choose the first option that works:

1. **Compose standard widgets** in a custom container, such as Boxes, Images, TextAreas and Circles. They use the accelerator where it helps, and Designer can show them.
2. **Canvas widgets** for shapes: Circle, Line, Shape, or your own `CanvasWidget` subclass that builds a path with `Canvas` (`moveTo`, `lineTo`, `cubicBezierTo`). The shape is computed in software, and the pixels are blended by the accelerator where possible. On NeoChromVG, an SVG image is drawn completely in hardware.
3. **LCD functions from `draw()`**: call `HAL::lcd().fillRect(rect, color, alpha)` and `HAL::lcd().drawPartialBitmap(bitmap, x, y, rect, alpha)` with absolute coordinates. These use the accelerator. Draw a QR code, for example, with one `fillRect` per dark module, or per run of dark modules in a row.
4. **Accelerator functions**, such as `nema_fill_rounded_rect`, only when the target has that accelerator. Follow the rules in [recipes/neochrom-direct-drawing.md](recipes/neochrom-direct-drawing.md), and keep a software path for the simulator.

Do not write pixels into the framebuffer in a loop for areas that the accelerator can fill or copy. `HAL::lockFrameBuffer()` waits until the accelerator has finished all queued work, so the CPU and the accelerator stop working in parallel. The QR code example in [`docs/development/ui-development/touchgfx-engine-features/custom-widgets.md`](../../../docs/development/ui-development/touchgfx-engine-features/custom-widgets.md) writes pixels directly. That is acceptable only for small widgets on targets without an accelerator.

Clip all drawing to the invalidated area that `draw()` receives, and report a solid area with `getSolidRect()` when the widget is opaque, so the widgets behind it are not drawn.
