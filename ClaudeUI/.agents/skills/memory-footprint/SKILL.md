---
name: memory-footprint
description: Measure and reduce the flash and RAM a TouchGFX application uses on the target - images, fonts, texts, framebuffers, accelerator buffers, the FrontendHeap and code - from the linker map file. Use when the build does not fit in flash or RAM, when the user asks how much memory the UI uses or how to save memory, before choosing image formats or font settings to save flash, or before changing framebuffer settings to save RAM.
---

# Memory footprint

The linker map file of a target build tells exactly what uses flash and RAM. Measure first, then change what is largest, then measure again.

Find the target first with the `target-platform` skill: the accelerator decides which image formats are cheap to draw, and the framebuffer setup decides most of the RAM.

## 1. Measure

Build for the target, for example with `tgfx compile --target`. The map file is next to the executable:

| Build | Map file |
| --- | --- |
| TouchGFX Designer, makefile (`gcc/Makefile`) | `TouchGFX/build/bin/application.map` |
| STM32CubeIDE | `<configuration>/<project>.map`, for example `Debug/MyApp.map` |
| CMake | `build/<preset>/<project>.map`, if the linker flags contain `-Map` |

Then run, from the application root:

```
python .agents/skills/memory-footprint/scripts/footprint.py TouchGFX/build/bin/application.map
```

```
RAM at 0x20000000: 2045.2 KiB of 3008.0 KiB used (68%)
  1538.2 KiB  framebuffers and video buffers
   404.3 KiB  graphics accelerator buffers
    81.0 KiB  RTOS (with its heap) and middleware
     8.0 KiB  stack, heap and alignment padding
     6.3 KiB  TouchGFX target code
     3.5 KiB  FrontendHeap (screens, presenters, transitions)
      ...

FLASH at 0x08000000: 288.6 KiB of 4096.0 KiB used (7%)
   190.4 KiB  TouchGFX and graphics libraries
    25.3 KiB  drivers, BSP and startup
    21.4 KiB  fonts
     ...

EXT_FLASH at 0xA0000000: 2676.3 KiB of 131072.0 KiB used (2%)
  2676.0 KiB  images

Largest images:
   408.5 KiB  hero_light  (498x210 ARGB8888, solid area 92%)
   408.5 KiB  hero_dark  (498x210 ARGB8888, solid area 92%)
    68.5 KiB  metric_dark  (158x111 ARGB8888, solid area 81%)

Largest fonts:
     8.7 KiB  verdana_58_4bpp
     4.4 KiB  verdana_25_4bpp
```

- The regions are the memory regions of the linker script. "initial values of RAM data" is the flash copy of initialized variables.
- `--top <n>` lists more of the largest images, fonts and objects. `--json` prints the same as JSON.
- Image details come from `generated/images/src/BitmapDatabase.cpp`, found next to the map file, or given with `--bitmap-database`. The solid area is the largest rectangle without transparent pixels.
- `footprint.py` reads GCC map files only. For IAR, read the `MODULE SUMMARY` at the end of the `.map` file; for Keil, the `Image component sizes` table in the `.map` file. Group the modules as above: `generated/images` are images, `generated/fonts` are fonts, and so on.

Without a target build, estimate: an image takes width × height × bytes per pixel (L8: 1 byte per pixel plus the palette), and a framebuffer takes width × height × bytes per pixel, once per buffer.

## 2. Reduce flash

| What is large | What to do |
| --- | --- |
| Large ARGB8888 images with a high solid area, such as cards and panels with rounded corners or shadows | Draw the flat part with a Box, and only the corners or edges as small images, or use a 9-slice; see "rounded corners" and "shadow" in the `ui-recipes` skill's `design-assets.md`. On NeoChrom, a rounded rectangle can be drawn by the GPU; see the `target-platform` skill. |
| Images with few colors, such as icons and flat graphics | Use `L8_ARGB8888` (transparent) or `L8_RGB888` (opaque) in `application.config`. Check in `target-platform/accelerators.md` that the target draws L8 fast enough. |
| Opaque images in a 24 or 32 bit format on a 16 bpp framebuffer | Set `opaque_image_format` to `RGB565`. |
| Images that exist in several variants, such as light and dark themes | If the variants differ only in color, use one variant and change color with Boxes or text colors in code, or keep only the shape as an image. |
| Images that no screen uses | Every image file in `assets/images` is converted and linked, also when no widget uses it. Delete the unused files. |
| Large images that are seldom drawn | Compress them: `rgb_compression` or `l8_compression` in `application.config`. Compressed images are slower to draw and cannot be scaled or rotated. |
| Fonts | Each typography is a separate font: fewer sizes means fewer fonts. Limit `WildcardCharacterRanges` to the characters that can appear. Use `Bpp="2"` for large text where 4 is not needed. Use `IsCompressed="yes"` with `Bpp="4"` (30–70% smaller, see [`docs/development/ui-development/touchgfx-engine-features/font-compression.md`](../../../docs/development/ui-development/touchgfx-engine-features/font-compression.md)). Vector fonts share one outline for all sizes. See the `editing-texts` skill. |
| TouchGFX and graphics libraries | Only the widgets and features the application uses are linked. A large share usually comes from the accelerator libraries. Check the optimization level of the build (`-Os` for size). |

Change one thing at a time, then build, run `footprint.py` again, and look at the changed screens in the simulator, because formats, dithering and compression change how images look.

## 3. Reduce RAM

| What is large | What to do |
| --- | --- |
| Framebuffers | width × height × bytes per pixel × number of buffers. A lower color depth, single buffering, or a partial framebuffer (for displays with their own memory) uses less. Each choice changes tearing and performance; see [`docs/basic-concepts/framebuffer.md`](../../../docs/basic-concepts/framebuffer.md). Animation storage is one more buffer, needed only for slide transitions. |
| Framebuffer, display without its own memory (LTDC) | On MCUs with Chrom-GRC (GFXMMU), an emulated framebuffer replaces the full framebuffer with a small block that TouchGFX renders into just ahead of the display controller; the GFXMMU maps it into a full-size address range. RAM use drops to the full framebuffer size divided by the number of blocks. The cost: rendering is split into many small slices and must keep up with the display refresh, so widgets that are expensive to draw in slices (Circle, SVG, wrapped text, video) cause tearing. Keep the load even across the screen. See "Partial Buffering Strategy" in [`docs/basic-concepts/framebuffer.md`](../../../docs/basic-concepts/framebuffer.md) and "Framebuffer strategies" in [`docs/basic-concepts/performance.md`](../../../docs/basic-concepts/performance.md). Projects that already use it call `setFrameRefreshStrategy(HAL::REFRESH_STRATEGY_PARTIAL_BUFFER_TFT_CTRL)`. |
| Graphics accelerator buffers | The NeoChrom stencil buffer (`Nemagfx_Stencil_Buffer`, 1 byte per pixel) is needed only for vector rendering: SVG images and vector fonts. If the application uses neither, the user can turn off vector rendering in the TouchGFX Generator settings. |
| FrontendHeap | Sized for the largest screen with its presenter and transition. A large canvas buffer (`CanvasBufferSize`) is part of the screen; measure the real need as described in the `ui-recipes` skill's `vector-graphics.md`. |
| RTOS heap | The RTOS reserves a heap for tasks and queues, for example `configTOTAL_HEAP_SIZE` for FreeRTOS. Check how much is used before making it smaller. |

Framebuffers, animation storage and accelerator buffers are target configuration. In projects that use the TouchGFX Generator, they are set in STM32CubeMX; describe the change to the user and let them make it. See the `target-platform` skill for where these settings live in other projects. Never make a change that the display or the accelerator cannot handle without the user's agreement.
