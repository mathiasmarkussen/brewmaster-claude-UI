---
name: measure-on-target
description: Measure TouchGFX rendering on the target board through the ST-LINK debugger while the application runs. Full-screen render time of a screen, time of a screen change or animation, frame rate, lost frames, MCU load, and screenshots of the board's display. Use whenever the user asks how long something takes to render on the board, hardware or target, or wants a picture of what the board shows. Always use scripts/tgfx_probe.py for these measurements.
---

# Measure on the target

Only the board gives real render times; the simulator has no accelerator and runs on a PC. This skill measures on the board with a small probe in the target code, `tgfx_perf`, that counts frames and render times in RAM. The debugger reads it while the application runs, so no UART, logic analyzer or extra pins are needed.

**Use `scripts/tgfx_probe.py` for every step:** it adds the probe to the target code, finds the probe in the linker map file, triggers and times full-screen redraws, and reads the results. Do not write your own probe or timing code, do not read memory with `STM32_Programmer_CLI`, GDB or OpenOCD yourself, and do not estimate target render times from the simulator. If the script fails, fix the cause it reports and run it again.

The commands below run from the application root, the folder that contains `AGENTS.md`. The script needs Python 3 and `STM32_Programmer_CLI` from STM32CubeProgrammer or STM32CubeCLT; set `STM32_PROGRAMMER_CLI` to its full path if the script does not find it. You need a debug probe connected to the board, such as the ST-LINK on a Discovery or Nucleo board, and a way to build and flash the target: see `target.md`, or the `target-platform` skill.

Check the board connection first: `python .agents/skills/measure-on-target/scripts/tgfx_probe.py probes` lists connected ST-LINK probes without a linker map. Windows device-name queries such as `Get-PnpDevice` can miss them.

## Full-screen render time of a screen

This is the time TouchGFX needs to draw every widget of the current screen once, the worst case for that screen.

1. Add the probe to the target code:

   ```
   python .agents/skills/measure-on-target/scripts/tgfx_probe.py install
   ```

   It edits the target HAL, `TouchGFXHAL.cpp` (and `TouchGFXHAL.hpp` if it lacks `beginFrame()` and `endFrame()`), and copies `tgfx_perf_probe.hpp` next to it. Every change is marked with `// tgfx_perf probe` comments. On Cortex-M7 (STM32F7, STM32H7), see [Cortex-M7](#cortex-m7-d-cache) first. Pass `--hal <file>` if the project has no single `TouchGFXHAL.cpp`.
2. Build and flash the target.
3. Show the screen to measure on the board. The start screen needs nothing. For another screen, ask the user to go there on the board, or add a command that changes screen (see [Commands](#drive-the-application-with-commands)) and pass `--command <n>` in the next step.
4. Time it:

   ```
   python .agents/skills/measure-on-target/scripts/tgfx_probe.py fullscreen
   ```

   ```json
   {
    "fullRedrawUs": {"min": 12270, "median": 12282, "max": 12319},
    "samples": [12273, 12270, 12282, 12290, 12319],
    "framebuffer": "800x480 RGB565",
    "cpuHz": 160000000,
    "otherDrawnFrames": 0,
    "lostFrames": 0,
    "refreshUs": 16649,
    "fitsInOneRefresh": true
   }
   ```

   Report the median of `fullRedrawUs`. On this STM32U5G9J-DK2, the screen takes 12.3 ms to draw in full, within one display refresh of 16.6 ms. Another screen of the same application took 26.1 ms: `fitsInOneRefresh` was `false`, and a `notes` entry said that a full-screen change shows after 2 refreshes. `notes` also appears when other frames draw during the measurement, or when the samples vary a lot.
5. Compare after each change by flashing and running `fullscreen` again. When done, remove the probe with `uninstall`, then build and flash.

`fullscreen` asks the probe to redraw the whole screen 5 times (`--count`). The probe calls `Application::requestRedraw()` at the start of a frame and times that frame from `beginFrame()` to the end of `endFrame()`: tick handling, drawing the whole screen, and waiting for the accelerator. No application code is needed, and frames drawn by animations in between do not change the samples. It is the same span as the `RENDER_TIME` GPIO signal in [`scenarios-measure-performance.md`](../../../docs/development/touchgfx-hal-development/scenarios/scenarios-measure-performance.md).

A full redraw is not a screen change. A screen change also constructs the new View and Presenter and runs `setupScreen()`; measure it with `measure 2 --command <n>` and read `renderUsMax`.

## Other measurements

| Action | Use |
| --- | --- |
| `fullscreen [--count n] [--command n] [--wait s]` | Time full-screen redraws of the current screen, optionally after a command and `--wait` seconds (default 1). |
| `measure <seconds> [--command n]` | Reset the counters, optionally send a command, wait, and print the counters. For animations, scrolling and screen changes. |
| `read` | Print the counters without resetting them. |
| `reset` | Reset the counters. |
| `command <n>` | Write a command for the application, see below. |
| `screenshot <file.png>` | Save the framebuffer shown on the display as PNG. RGB565, RGB888 and ARGB8888. |
| `install`, `uninstall` | Add or remove the probe. |

The script uses the newest `*.map` file below the current folder that contains `tgfx_perf`, and prints which one. Pass `--map <file.map>` before the action to choose another, for example when several build configurations exist. After a rebuild the address can change; the script stops with "No probe at ..." when it reads the wrong one.

`measure 5` on an idle screen prints:

```json
{
 "cpuHz": 160000000, "elapsedUs": 4478642, "frames": 269, "drawnFrames": 3, "lostFrames": 0,
 "renderUsLast": 1780, "renderUsMax": 7278, "renderUsSum": 15147, "busyUsSum": 17300, "mcuLoadPct": 1,
 "maxVsyncsPerFrame": 1, "vsyncs": 269, "fullRedrawUs": 7290, "fullRedraws": 5,
 "framebufferAddress": "0x200C4E00", "framebufferWidth": 800, "framebufferHeight": 480,
 "framebufferFormat": "RGB565", "framebufferStride": 1600,
 "framesPerSecond": 60.1, "drawnFramesPerSecond": 0.7, "guiBusyPct": 0.4, "renderUsAverage": 5049, "refreshUs": 16649
}
```

| Field | Meaning |
| --- | --- |
| `frames`, `drawnFrames` | Frames processed, and frames that drew something. |
| `renderUsLast`, `renderUsMax`, `renderUsAverage` | Render time of the last, the longest, and the average frame that drew something. |
| `lostFrames`, `maxVsyncsPerFrame` | Display refreshes that showed the same frame again because rendering or other tasks took too long. `maxVsyncsPerFrame` 1 means no frame was lost. |
| `refreshUs` | Time between display refreshes. |
| `guiBusyPct` | Share of time the TouchGFX task spent in frames. |
| `mcuLoadPct` | `HAL::getMCULoadPct()`. Valid only when the project calls `enableMCULoadCalculation(true)` and has an idle hook that calls `setMCUActive()`; otherwise use `guiBusyPct`. |
| `fullRedrawUs`, `fullRedraws` | Time of the last full-screen redraw requested by `fullscreen`, and how many were done. |

`renderUsMax` of `measure` is the longest frame of any kind. Do not use it as the full-screen render time: with double buffering, the frame after a full redraw draws the screen again, and animations add frames of their own. Use `fullscreen`.

## Drive the application with commands

The board has no automated touch input. To measure a specific screen or animation, let the application react to commands that the script writes into `tgfx_perf[15]`. Add this to `Model::tick()` in `gui/src/model/Model.cpp`, and include `gui/common/FrontendApplication.hpp`:

```cpp
#ifndef SIMULATOR
extern "C" volatile uint32_t tgfx_perf[];
#endif

void Model::tick()
{
#ifndef SIMULATOR
    const uint32_t command = tgfx_perf[15]; // tgfx_perf command hook
    if (command != 0)
    {
        tgfx_perf[15] = 0;
        FrontendApplication* app = static_cast<FrontendApplication*>(touchgfx::Application::getInstance());
        if (command == 1)
        {
            app->gotoDashboardScreenNoTransition();
        }
        else if (command == 2)
        {
            app->gotoSettingsScreenNoTransition();
        }
    }
#endif
    // ... existing code ...
}
```

Then `fullscreen --command 2` times full redraws of Settings, and `measure 2 --command 2` measures the change to Settings. For other scenarios, call a Presenter through the `ModelListener`, for example to start an animation, and use `measure`.

Target builds have `goto<Screen>ScreenNoTransition()` in `FrontendApplicationBase` only for the start screen and for screens that an interaction changes to with no transition. For another screen, add a function to `FrontendApplication` that does what `goto<Screen>ScreenNoTransitionImpl()` in `generated/gui_generated/src/common/FrontendApplicationBase.cpp` does:

```cpp
// gui/include/gui/common/FrontendApplication.hpp, in the class
public:
    void gotoSettingsForProbe();
private:
    void gotoSettingsForProbeImpl();
    touchgfx::Callback<FrontendApplication> probeTransition;

// gui/src/common/FrontendApplication.cpp
#include <gui/common/FrontendHeap.hpp>

void FrontendApplication::gotoSettingsForProbe()
{
    probeTransition = touchgfx::Callback<FrontendApplication>(this, &FrontendApplication::gotoSettingsForProbeImpl);
    pendingScreenTransitionCallback = &probeTransition;
}

void FrontendApplication::gotoSettingsForProbeImpl()
{
    touchgfx::makeTransition<SettingsView, SettingsPresenter, touchgfx::NoTransition, Model>(&currentScreen, &currentPresenter, frontendHeap, &currentTransition, &model);
}
```

`uninstall` does not remove these hooks. Remove them by hand when done.

## Look at the display

```
python .agents/skills/measure-on-target/scripts/tgfx_probe.py screenshot target.png
```

The script reads the framebuffer address, size and format from the probe, reads the framebuffer through the debugger and writes a PNG. Compare it with the simulator frame of the same screen. Expect small differences in anti-aliased edges and blended pixels, because the accelerator rounds differently from the simulator's software rendering. Large differences point to target-only problems, such as missing images in external flash, cache problems or wrong accelerator state.

The screenshot does not work with partial framebuffers, where the full frame exists only in the display's own memory. `scripts/fb2png.py` converts a raw framebuffer dump made with another tool:

```
python .agents/skills/measure-on-target/scripts/fb2png.py framebuffer.bin target.png --width 800 --height 480 --format RGB565
```

## Cortex-M7 D-cache

The debugger reads and writes RAM, not the CPU's data cache. If `tgfx_perf` is in cacheable RAM, the script reads old values and its requests get lost; it then warns that the application did not take a reset or command, or that the board did not redraw. Install the probe in RAM that is not cached, such as DTCM, by naming its linker section (GCC and armclang; check the section name in the linker script):

```
python .agents/skills/measure-on-target/scripts/tgfx_probe.py install --section .DTCMRAM
```

If there is no such section, use `install --dcache`: the probe then cleans its cache lines after every frame. If the probe is already installed, run `uninstall` first.

## Add the probe by hand

`install` stops when the target HAL does not look like the one the TouchGFX Generator writes, for example in projects with their own HAL class. Then add the probe by hand to the class that derives from `TouchGFXGeneratedHAL` or `HAL`, as shown at the top of `scripts/tgfx_perf_probe.hpp`: copy the header next to the `.cpp` file, include it in that file only, and call `tgfxPerfInit()`, `tgfxPerfBeginFrame()` and `tgfxPerfEndFrame()` from `initialize()`, `beginFrame()` and `endFrame()`. Add the overrides of `beginFrame()` and `endFrame()` if the class has none. Mark the lines with `// tgfx_perf probe begin` and `// tgfx_perf probe end` so `uninstall` can remove them.

- **Clock.** The probe uses the DWT cycle counter, which exists on Cortex-M3, M4, M7, M33, M55 and M85, but not on Cortex-M0 and M0+ (such as STM32G0 and STM32C0). There, measure with the GPIO signals and a logic analyzer as described in [`scenarios-measure-performance.md`](../../../docs/development/touchgfx-hal-development/scenarios/scenarios-measure-performance.md).
- **Other debug probes.** The address of `tgfx_perf` is in the map file, and the fields are the 32-bit words listed in `TgfxPerfField` in the header. For example `mem32 <address> 24` in J-Link Commander, or `mdw <address> 24` in OpenOCD. Write `1` to word 3 to reset, and `2` to redraw the whole screen once; the probe writes the time to word 21 and sets word 3 back to 0.
- **Keep it out of releases.** The probe costs a few microseconds per frame and 96 bytes of RAM. Run `uninstall` before release.
