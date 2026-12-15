---
name: performance
description: Find out why a TouchGFX application renders slowly or uses much MCU time, and what to change. Covers render profiles in the headless simulator (which widgets draw the most pixels, invalidated areas, overdraw) and how to read and fix them. Use when the user reports low frame rate, stuttering animations, high MCU load or slow screen changes, or before optimizing drawing code. To measure times on the board, use the measure-on-target skill.
---

# Performance

Render time is the time TouchGFX needs to draw the invalidated areas of one frame. When it is longer than the display refresh interval, frames are lost and animations stutter. Render time depends on how many pixels are drawn, how they are drawn, and the hardware. So:

1. **Find the target** with the `target-platform` skill. Advice depends on the accelerator.
2. **Find what is drawn** with a render profile in the simulator (below). It shows which areas are invalidated and which widgets draw the most pixels, without hardware. `tgfx check` also lists large semi-transparent and software-rendered widgets, and image settings that are slow to draw, as `info` hints.
3. **Measure on the target** when a board is available, with the `measure-on-target` skill and its `tgfx_probe.py`. Only the target gives real render times. For the render time of a whole screen, use its `fullscreen` action.
4. **Fix the biggest cost first** with the table below and `target-platform/accelerators.md`.
5. **Measure again**, the same way, and compare. Keep the user's look and behavior unchanged unless they agree to a change.

Read [`docs/basic-concepts/performance.md`](../../../docs/basic-concepts/performance.md) for how TouchGFX renders and what affects render time.

## Render profile in the simulator

The headless simulator (`simulator-cli` skill) records a render profile between `profile start` and `profile report`. All commands that run ticks in between, such as `tick`, `press`, `release`, `settle` and `screen`, add to it.

```
screen Dashboard
settle
tick 130
profile start
tick 125
profile report 10
screen Settings
settle
profile start
press 387 189
release
settle
profile report 10
quit
```

The first profile covers 125 idle ticks on Dashboard, which update the sensor readings once; the second covers pressing a button and everything it redraws.

**Double buffering.** With two framebuffers, the areas drawn in one frame are drawn again in the next frame that draws anything, to bring the other framebuffer up to date. So the first update after a screen change also redraws the whole screen. Let one update pass, as `tick 130` does above, before `profile start` to see the cost of a normal update.

A reply to `profile report`:

```json
{"ok":true,"tick":261,"screen":"Dashboard","ticks":125,"drawnTicks":1,"areaPixels":56282,"drawnPixels":114540,"overdraw":2.04,"simulatorUs":1004,
 "worstTick":{"tick":240,"areaPixels":56282,"drawnPixels":114540,"simulatorUs":1004,"numAreas":8,"areas":[[460,393,140,32],[88,149,165,30],[88,231,165,30],[88,313,165,30],[88,395,165,30],[299,175,281,82],[290,393,140,32],[630,393,140,32]]},
 "numDrawables":21,"referenceVtable":{"class":"touchgfx::HeadlessProfiler","vtable":"0x00880238"},
 "drawables":[{"vtable":"0x008809e8","x":278,"y":95,"width":498,"height":210,"screen":"0x0087f838","draws":1,"ticks":1,"pixels":23042,"nonSolidPixels":0,"simulatorUs":306,"parents":[]},
              {"vtable":"0x00880574","x":299,"y":175,"width":281,"height":82,"screen":"0x0087f838","draws":1,"ticks":1,"pixels":23042,"nonSolidPixels":23042,"simulatorUs":78,"parents":[]},
              {"vtable":"0x00880574","x":88,"y":395,"width":165,"height":30,"screen":"0x0087f838","draws":1,"ticks":1,"pixels":4950,"nonSolidPixels":4950,"simulatorUs":18,"parents":[{"vtable":"0x0087f710","x":24,"y":364,"width":236,"height":68}]}]}
```

| Field | Meaning |
| --- | --- |
| `ticks`, `drawnTicks` | Ticks profiled, and ticks that drew something. |
| `areaPixels` | Pixels invalidated, summed over all ticks. |
| `drawnPixels` | Pixels drawn by all widgets. Larger than `areaPixels` when widgets overlap. |
| `overdraw` | `drawnPixels / areaPixels`. 1.0 means every pixel was drawn once. |
| `worstTick` | The tick that drew the most pixels, with up to 16 of its invalidated areas. |
| `drawables` | The widgets that drew the most pixels, at most the number given to `profile report` (default 20). `numDrawables` is the total. |
| `x`, `y`, `width`, `height` | The widget's position on the screen, in absolute coordinates. |
| `draws` | How many times the widget's `draw()` was called. Opaque widgets in front split the areas behind them, so a background can be drawn in many pieces. |
| `ticks` | In how many ticks the widget was drawn. |
| `pixels` | Pixels the widget drew. |
| `nonSolidPixels` | Pixels outside the widget's solid area (`getSolidRect()`). These are blended, or transparent, and the widgets behind them are drawn too. |
| `simulatorUs` | Time spent in the widget's `draw()` on the PC. Use it to compare widgets with each other, never as a target render time. |
| `parents` | The containers around the widget, innermost first, up to the screen. |
| `screen` | Identifies the screen's View class, so widgets of different screens are kept apart when a profile covers a screen change. |
| `vtable` | Identifies the widget's class; see below. |

**Class names.** Run `name_profile.py` from this skill's `scripts/` folder on the replies to get the class of each widget and its parents (GCC simulator builds). From the folder with the `.touchgfx` file:

```
python <application root>/.agents/skills/performance/scripts/name_profile.py replies.jsonl build/bin/simulator.exe
```

```
tick 261, screen Dashboard: 125 ticks, 1 drew, 56282 invalidated pixels, 114540 drawn pixels, overdraw 2.04
  worst tick 240: 56282 invalidated pixels in 8 areas [[460, 393, 140, 32], [88, 149, 165, 30], [88, 231, 165, 30], [88, 313, 165, 30], [88, 395, 165, 30], [299, 175, 281, 82], [290, 393, 140, 32], [630, 393, 140, 32]]
  class                        x,y,w,h               draws ticks    pixels  nonSolid    simUs  inside
  Image                        278,95,498,210            1     1     23042         0      306  DashboardView
  TextAreaWithOneWildcard      299,175,281,82            1     1     23042     23042       78  DashboardView
  TextAreaWithOneWildcard      88,395,165,30             1     1      4950      4950       18  SensorCard@24,364 < DashboardView
```

Here an update of the readings invalidates 8 text areas. Every pixel is drawn twice (`overdraw` 2.04): once by the image behind the text, and once by the text.

It needs `nm`, which is in the TouchGFX environment (`env/MinGW/bin/nm.exe` in the TouchGFX installation); pass it with `--nm` if it is not on `PATH`. The last name in the `inside` column is the screen's View. To find the widget in the `.touchgfx` file, match the class and position. Positions in the file are relative to the parent, so add the parent's position for widgets inside containers.

**Limits.** The profile lists the widgets that TouchGFX draws, with JSMOC or with the painter's algorithm (`useSMOCDrawing(false)`). A widget that draws other widgets itself, such as a CacheableContainer drawn from its cache, counts as one widget. The simulator has no accelerator, so `simulatorUs` reflects software rendering on a PC.

## Reading the numbers

| You see | Likely cause | Fix |
| --- | --- | --- |
| `worstTick` covers the whole screen, but only a small part changed, also after the first update (see Double buffering) | `invalidate()` on the View, the screen container or a large container | Call `invalidate()` on the widgets that changed. To update a value, invalidate only its TextArea. |
| `worstTick` has a few large areas, although many small widgets changed | TouchGFX keeps at most 8 invalidated areas per frame, and merges the rest into larger rectangles | Update fewer widgets per frame, or place widgets that change together close to each other. |
| `drawnTicks` close to `ticks` on a screen that should be idle | Something invalidates every tick, such as `handleTickEvent` code or an animation that never stops | Invalidate only when a value changed. Stop animations that are not visible. |
| `overdraw` well above 1 | Widgets overlap: a large background behind cards, images behind images. Or the screen uses the painter's algorithm (`useSMOCDrawing(false)`), which draws every widget completely, also where it is hidden | Make the front widget opaque, so the area behind it is skipped. Remove hidden backgrounds. Use opaque image formats for images without transparency. Keep JSMOC on, which is the default. |
| A widget has many `nonSolidPixels` | Large transparent image, or alpha below 255 | Use an opaque image or a Box where possible. Crop transparent borders of images. Avoid alpha on large widgets. |
| A canvas widget, SVG image, TextureMapper or ScalableImage has high `simulatorUs` | Software rendering of shapes, scaling or rotation | Check which of them the target accelerates in `target-platform/accelerators.md`. Make them smaller, redraw them less often, or pre-render them as images. |
| The target loses frames but the profile looks small | Other tasks, slow memory, or an accelerator that is not used | Measure on the target (`measure-on-target` skill). Check where images and framebuffers are placed, and that the accelerator is set up (`target.md`). |

For each change, profile the same commands again and compare `areaPixels`, `drawnPixels` and the top widgets. On the target, compare `fullRedrawUs` from `fullscreen`, or `renderUsMax` and `lostFrames` from `measure` (`measure-on-target` skill).
