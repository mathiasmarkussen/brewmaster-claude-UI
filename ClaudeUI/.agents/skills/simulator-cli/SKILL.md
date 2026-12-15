---
name: simulator-cli
description: Run the TouchGFX PC simulator headless (--cli, --dump-framebuffer) to list and inspect widgets by name, click controls, advance ticks, switch screens and render PNG frames. Use after compiling to verify that a screen looks right, to test interactions and navigation, to check text clipping and layout, and to record render profiles.
---

# Simulator CLI

The PC simulator can run without a window. It renders the application tick by tick and writes frames as PNG files. Only a rendered frame tells you whether a screen looks right. Exit codes, reply formats, `inspect` fields and how names are resolved are in [reference.md](reference.md).

## Build

From the folder that contains the `.touchgfx` file:

```
tgfx generate -p <file.touchgfx>
tgfx compile -p <file.touchgfx> --simulator
```

The executable is `build/bin/simulator.exe` (`simulator.out` on Linux). Run it from the project folder. If you only need the simulator, `tgfx generate --simulator` skips updating the target IDE project. An empty `screens` list in the ready line means the code was generated before headless support: generate and rebuild.

## One frame

```
build/bin/simulator.exe --dump-framebuffer out.png --screen Settings [--ticks N]
```

Stdout is one JSON line with the `path` of the PNG. Open it with your image viewer tool.

## Scripted session

A session is a batch run: write the commands to a file, run the simulator once, then read the replies and look at the frames. To react to a result, change the file and run again. Runs are deterministic.

1. Write `commands.txt` with your file tool (ASCII or UTF-8; not PowerShell `>` or `Out-File`, which write UTF-16), in a scratch folder outside the project:

   ```
   screen Settings
   tree
   inspect nav.historyButton
   click nav.historyButton
   settle
   frame after.png
   quit
   ```

2. Run it from the project folder with stdin and stdout redirected. Never start `--cli` without redirected input; it would wait forever.

   | Shell | Command |
   | --- | --- |
   | bash, cmd | `build/bin/simulator.exe --cli < commands.txt > replies.jsonl 2> stderr.txt` |
   | PowerShell | `cmd /c "build\bin\simulator.exe --cli < commands.txt > replies.jsonl 2> stderr.txt"` |

3. Read `replies.jsonl`: a ready line, then one reply per command. On `"ok":false`, read `"error"`, fix the command and run again. Fewer lines than commands mean the session stopped early; read `stderr.txt`.

## Commands

`press`, `release` and `key` run one tick; `click` runs a press and a release tick. Only `tick`, `settle` and `screen` also tick.

| Command | Notes |
| --- | --- |
| `tree` | List named widgets on the current screen with absolute bounds, visibility and touchability. |
| `inspect <name>` | Bounds, flags, expanded text, checked and pressed state. |
| `click <name>` | Press the center of the visible part, then release, through normal touch dispatch. |
| `press <name>` / `press <x> <y>` | Press, then 1 tick. `press` again while pressed is a drag. Follow with `release`. |
| `release` | Release, then 1 tick. |
| `key <key>` | Key code 1–255, a single character, or `Return`, `Escape`, `Backspace`, `Tab`, `Space`, `Delete`. |
| `tick [n]` | Run n ticks (default 1). |
| `settle [max]` | Tick until the frame is unchanged for 3 ticks, at most `max` (default 300). |
| `screen <Name>` | Switch screen without a transition. |
| `frame [path] [<x> <y> <w> <h>]` | Write the frame, or a region of it, as PNG (default `frame.png`). |
| `crc [<x> <y> <w> <h>]` | CRC-32 of the frame or a region, without writing a file. |
| `profile start`, `profile report [n]` | Render profile; see the `performance` skill. |
| `quit` | End the session. |

## Use widget names, not pixels

Run `tree` once, then `inspect` and `click` by name, such as `nav.historyButton`. A short name works only when it is unique. Use coordinates only for drags, for items inside ScrollList and ScrollWheel (they share one template, so names there are rejected), and to test hit-testing. If widget commands reply with an error about `objdump` or debug information, follow the error text; see [reference.md](reference.md#widget-names). Do not fall back to coordinates silently.

Keep frames for clipping, rendering and visual polish: `inspect` reports logical state, not whether text fits.

## Pitfalls

- Run `settle` after input that changes screen or starts an animation, before taking the frame. An element that animates all the time makes `settle` reply `"settled":false`; use `tick <n>` and `crc` on the region you care about.
- `screen` skips the transition. To test navigation, `click` the real button and `settle`.
- A drag needs one `press` per position. A `release` within 7 ticks of a large drag step is a swipe; run `tick 10` before `release` to avoid it.
- Do not assert whole-frame `crc32` values; compare `crc` of the region that should change, or `inspect` fields.
- Frames are uncompressed (width × height × 3 bytes). Write regions when you only need part of the screen, and delete frames when done.