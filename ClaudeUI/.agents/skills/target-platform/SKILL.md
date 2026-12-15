---
name: target-platform
description: Determine the MCU, graphics accelerator (Chrom-ART/DMA2D, NeoChrom/GPU2D, NeoChromVG), framebuffer format and buffering that a TouchGFX application runs on, and apply target-specific guidance. Use before improving render time or MCU load, choosing image formats for speed on the target, writing a custom widget's draw code, or calling accelerator functions such as nema_* directly.
---

# Target platform

The same TouchGFX UI code runs on very different hardware. How fast a widget draws, which image formats are cheap, and how custom drawing should be written all depend on the MCU and on how TouchGFX is set up on it. Find these facts before you give target-specific advice or write target-specific code. Advice for the wrong accelerator can make rendering slower.

## Determine the target

First look for `target.md` in the application root, the folder that contains `AGENTS.md`. If it exists and the user has confirmed it, use it and skip the search.

Otherwise find the facts below. Not every project has every source:

- Projects made with STM32CubeMX and the TouchGFX Generator have generated target code in `TouchGFX/target/generated/`.
- Projects made with STM32CubeMX2, or with their own drivers and board support code, have no TouchGFX Generator. Their target files are written by hand or copied from another project, even when they keep the generated file names.
- Projects made without TouchGFX Designer have no `.touchgfx` or `.touchgfx.part` file, or one that is not kept up to date.

Search the whole application, not only `TouchGFX/target/`. The code that is compiled for the target decides. If two sources disagree, trust the code that is compiled, and tell the user about the mismatch. Readme files and comments are often out of date.

| Fact | Where to look, best first |
| --- | --- |
| MCU | 1. The device define in the build files, such as `STM32U5G9xx` in a makefile, `CMakeLists.txt`, `.uvprojx` (Keil), `.ewp` (IAR) or `.cproject` (STM32CubeIDE). 2. The STM32CubeMX project: `Mcu.CPN` in the `.ioc` file, or `mcuUID` in the `.ioc2` file. 3. The linker script name, such as `STM32U5G9xx_FLASH.ld`. 4. `SubFamily` in `*.touchgfx.part`. The `#include <stm32u5xx_hal.h>` in the target code gives only the family. |
| LCD class | The `display` object passed to the HAL constructor, `TouchGFXHAL hal(dma, display, tc, width, height)`, usually in `TouchGFXConfiguration.cpp`. Search for `LCD16bpp`, `LCD24bpp`, `LCD32bpp`, `LCDGPU2D` and `LCDDMA2D3_CMDList`. `AvailableLCDs` in `*.touchgfx.part` names it too. |
| DMA class and what it accelerates | The `dma` object passed to the HAL constructor. Read its `getBlitCaps()` function. Returning `0` means no hardware acceleration. A list of `BLIT_OP_*` flags, in a `.cpp` file that uses `hal_dma2d.h`, means Chrom-ART. The generated class is called `STM32DMA` in both cases, so the class name alone does not tell. |
| Graphics accelerator | Follows from the two rows above. See the identification table in [accelerators.md](accelerators.md). `OptionalComponents` containing `GPU2D` in `*.touchgfx.part` means NeoChrom. |
| Vector renderer | The definition of `VectorRenderer::getInstance()` in the target code. `GPU2DVectorRenderer` means NeoChrom draws SVG images and vector fonts. `CWRVectorRenderer...` means software. No definition means vector rendering is off: SVG images and vector fonts do not link. |
| Framebuffer format | `display.setFrameBufferFormat(Bitmap::...)` in the target code, the LCD class (`LCD16bpp` is RGB565), or `-DUSE_BPP=16` in the build flags. |
| Buffering and animation storage | `setFrameBufferStartAddresses(fb0, fb1, animationStorage)` in the target HAL code. `fb1` equal to `0` means single buffering. A third argument of `0` means no animation storage, so slide transitions are instant. `setFrameBufferAllocator` together with `REFRESH_STRATEGY_PARTIAL_FRAMEBUFFER` means a partial framebuffer, usually for displays with their own GRAM. `REFRESH_STRATEGY_PARTIAL_BUFFER_TFT_CTRL` means an emulated framebuffer: a small block mapped by the GFXMMU (Chrom-GRC) for an LTDC display, rendered in slices just ahead of the display controller. |
| Framebuffer location | The address passed to `setFrameBufferStartAddresses`, or the linker section `TouchGFX_Framebuffer` of the framebuffer array. Find where the linker script places that section: internal SRAM, or external RAM such as SDRAM or PSRAM. |
| TouchGFX version | `Version` in the `.touchgfx` file, or the TouchGFX installation that the build uses. Some APIs, such as `touchgfx_nema/NemaState.hpp`, exist only in newer versions. Check that a header exists in the project before you use it. |
| Build, flash and debug | How the user builds and loads the target: `tgfx compile --target` and `tgfx flash` for Designer projects, an IDE, CMake presets, STM32CubeProgrammer, or board scripts such as a `Loading/` folder. Ask the user if you cannot tell. |

If you cannot find a fact, say so, and ask the user. Do not guess the accelerator from the MCU alone. Many MCUs have Chrom-ART or NeoChrom, but the project does not use it.

## Write it down

Write the result to `target.md` in the application root, then ask the user to confirm it. Later sessions read this file instead of searching again. Keep the source of each fact, so a reader can check it when the project changes.

```markdown
# Target

Confirmed by the user: no

| Fact | Value | Source |
| --- | --- | --- |
| MCU | STM32U5G9ZJT6Q | -DSTM32U5G9xx in gcc/Makefile, Mcu.CPN in AgenticTest3.ioc |
| LCD class | LCDGPU2D | TouchGFX/target/generated/TouchGFXConfiguration.cpp |
| DMA | STM32DMA, Chrom-ART: fills, copies, ARGB8888, L8, A4, A8 | getBlitCaps() in TouchGFX/target/generated/STM32DMA.cpp |
| Graphics accelerator | NeoChromVG, Chrom-ART for L8 images | LCD class and MCU |
| Vector renderer | GPU2DVectorRenderer | TouchGFX/target/generated/TouchGFXGeneratedHAL.cpp |
| Framebuffer | RGB565, double buffering, no animation storage, internal SRAM | TouchGFXGeneratedHAL.cpp, STM32U5G9xx_FLASH.ld |
| TouchGFX version | 4.27.1 | AgenticTest3.touchgfx |
| Build and flash | tgfx compile --target, tgfx flash | Designer project |
| Unknown | Display refresh rate | |
```

Update the file when you change the target configuration, and set `Confirmed by the user` back to `no`.

## Then

| Task | Read |
| --- | --- |
| Choosing image formats, widgets and effects for speed on the target, or writing a custom widget's draw code | [accelerators.md](accelerators.md) |
| Drawing shapes such as rounded rectangles with NeoChrom (GPU2D) calls from a custom widget | [recipes/neochrom-direct-drawing.md](recipes/neochrom-direct-drawing.md) |
| How rendering, render time and frame rate work | The `performance` skill, [`docs/basic-concepts/performance.md`](../../../docs/basic-concepts/performance.md) |
| Measuring render time, such as a full-screen redraw, on the board | The `measure-on-target` skill |
| Framebuffer strategies and memory | [`docs/basic-concepts/framebuffer.md`](../../../docs/basic-concepts/framebuffer.md), [`docs/basic-concepts/memory-usage.md`](../../../docs/basic-concepts/memory-usage.md) |

## Pitfalls

- Code in `TouchGFX/target/generated/` can come from another board in projects without the TouchGFX Generator. Check that the MCU in the build files matches the family in the target code's `#include <stm32...xx_hal.h>`.
- The simulator has no accelerator. Render time in the simulator says nothing about render time on the target. Code that calls accelerator functions must be guarded with `#ifndef SIMULATOR` and needs a software path for the simulator.
- In projects that use the TouchGFX Generator, never edit generated target files such as `TouchGFXGeneratedHAL.cpp` and `TouchGFXConfiguration.cpp`. Put target changes in `TouchGFXHAL.cpp`, or change the STM32CubeMX configuration and generate again. In projects without the generator, these files are ordinary source files.
