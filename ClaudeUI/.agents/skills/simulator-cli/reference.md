# Simulator CLI reference

## Modes and exit codes

| Option | Meaning |
| --- | --- |
| `--dump-framebuffer FILE.png` | Render one frame, write it, print one JSON line and exit. |
| `--cli` | Read commands from stdin, one per line. Write one JSON reply per command to stdout. |
| `--screen NAME` | Switch to this screen before anything else. |
| `--ticks N` | Run N extra ticks before dumping or before the ready line. |

Without either mode, the simulator opens its normal window. Unknown arguments are rejected only in the two headless modes.

| Exit code | Meaning |
| --- | --- |
| 0 | Success. |
| 1 | The frame could not be written, or the protocol stream could not be set up. |
| 2 | Bad arguments: unknown argument, missing value, negative `--ticks`, both modes, or `--screen`/`--ticks` without a mode. |
| 3 | Unknown `--screen` name. |

On Windows the simulator is a GUI program; it reads and writes stdin and stdout only when they are redirected or piped. Only protocol lines go to stdout; application output such as `touchgfx_printf` goes to stderr.

## Replies

`--dump-framebuffer` prints:

```json
{"ok":true,"tick":3,"path":"C:/project/out.png","width":480,"height":272,"crc32":"5b1d2c3e"}
```

The first `--cli` line is the ready line:

```json
{"ok":true,"event":"ready","width":480,"height":272,"format":"RGB565","tick":1,"screens":["Main","Settings"],"screen":"Main"}
```

Then exactly one line per non-empty command, in order. Every reply has `"ok"`; successful replies have `"tick"` and `"screen"`. The session continues after an error and ends on `quit` or at the end of stdin. `settle` replies with `"ticks"` and `"settled"`. `screens` and `info` repeat the ready line's fields.

A frame taken after `press` shows the pressed state. A button's interaction normally runs on the `release` tick; toggle controls can change on press. `key` sends the code to `handleKeyEvent`, which triggers Designer interactions with a "Hardware button is clicked" trigger (`key 5` sends code 5, not the character `5`).

## inspect

```json
{"ok":true,"tick":1,"widget":{"name":"filter2","x":20,"y":30,"width":100,"height":40,"visible":true,"touchable":true,"text":"Active","checked":true,"pressed":true}}
```

- `text` is the current language's text with up to two wildcards expanded, for TextArea variants, ButtonWithLabel, and a single TextArea label inside a flex button.
- `checked` is for ToggleButton, flex ToggleButtonTrigger and RadioButton. `pressed` is for button classes that expose it; for flex toggles it is the toggled state. Unsupported or unset values are `null`.
- `visible` includes ancestor visibility, parent clipping and display bounds; it does not detect occlusion or transparency. `touchable` is the widget's own flag.

Named input rejects hidden, fully clipped and non-touchable widgets, and a center intercepted by another touch target; it does not search for another point. Release an existing touch first. Successful replies include the resolved name and the chosen `x`, `y`. Errors do not tick.

## Widget names

Names are the C++ member names, read from the simulator's debug information on the first widget command, and resolved again for every command. Nested custom container instances keep their own scopes; ambiguous short names are rejected.

- They need the GCC simulator built with `-g` (the default). The Visual Studio simulator has no such information; only coordinate input works there.
- The simulator runs `objdump` from `TOUCHGFX_OBJDUMP` if set, then from `PATH`, then, on Windows, `<installation>/env/MinGW/bin/objdump.exe` with the installation from `generated/user.config`.
- "objdump not found": set `TOUCHGFX_OBJDUMP` to `<TouchGFX installation>/env/MinGW/bin/objdump.exe` for the simulator process and run again.
- "no debug information": rebuild the GCC simulator with `-g`.
- By-value members of the screen, its base classes, custom containers and structs are named (`items[2]`, `group.box`). Widgets reached only through pointers and framework-internal children are not. Paths over 1023 bytes are rejected; `tree` sets `truncated:true` if any path could not be emitted.

## Reading frames

- Coordinates are pixels in the PNG, top-left 0, 0. The frame is the display only, without the skin.
- `crc32` is the CRC-32 of the RGB pixel data. Equal values mean the screen did not change. A region written with `frame <path> <x> <y> <w> <h>` has the same `crc32` as `crc` of that region.
- `settle` stops early during a pause in an animation, such as a toast held before it fades; use `tick <n>` to get past it.
- When matching a reference design, measure positions in the rendered frame. Text is placed differently than in a browser.
- Dither patterns, bands or color mismatches between images and Boxes come from the RGB565 framebuffer and image conversion; see [colors on the display](../ui-recipes/recipes/design-assets.md#2-colors-on-the-display).

## Further reading

- [Simulator](../../../docs/development/ui-development/working-with-touchgfx/simulator.md)