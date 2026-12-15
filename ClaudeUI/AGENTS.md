# TouchGFX project

If this file is already in your context, do not read it again.

TouchGFX applications mix code generated from the `.touchgfx` project file with user code. Model the UI in the `.touchgfx` file first, put what it cannot express in the user classes in `gui/`, and write C++ UI classes from scratch only when neither is feasible. User code is invisible in the Designer GUI.

The application root is the folder containing this file. Paths such as `assets/`, `gui/` and `generated/` are relative to the `.touchgfx` file's folder, which is `TouchGFX/` in board projects.

## Workflow

1. `tgfx generate -p <file.touchgfx>`, so the generated code matches the project file.
2. Edit the `.touchgfx` file and `assets/texts/texts.xml`. Run `tgfx check` until it reports no errors, then `tgfx generate` again.
3. Write the remaining code in the user classes in `gui/`. Read the screen's generated `ViewBase` header first (see [Generated names](#generated-names)).
4. `tgfx compile -p <file.touchgfx> --simulator`, and fix build errors.
5. Verify in the headless simulator: `tree` for widget names, `click <name>` and `inspect <name>` for behavior, and rendered frames for clipping and visual polish. Look at the frames.
6. Remove assets your change left unused; they still take flash. Search the `.touchgfx` file and user code for `BITMAP_<NAME>_ID`, `T_<ID>` and `Typography::<ID>` before deleting. Ask before removing assets that were unused before your change.

## Skills

Read a skill when its trigger applies, not up front.

| When | Read |
| --- | --- |
| Before editing the `.touchgfx` file: screens, widgets, interactions, custom containers, settings, placing text | `edit-touchgfx-file` |
| Before editing texts, translations, typographies, fonts, wildcards, right-to-left | `editing-texts` |
| When `tgfx check` reports a code whose fix is unclear | `check-touchgfx-file` |
| Before the first simulator run | `simulator-cli` |
| When building navigation, lists, reusable components, charts, animation, SVG or canvas widgets, localization, or assets from a design (image formats, compression, colors, fonts) | `ui-recipes` |
| For MCU, accelerator and framebuffer facts, or target-specific drawing code | `target-platform` |
| Before profiling slow rendering in the simulator or optimizing drawing code | `performance` |
| Before measuring rendering time, frame rate or MCU load on the board, or capturing the board's display | `measure-on-target` (use `tgfx_probe.py`, not custom timing code) |
| For flash and RAM use | `memory-footprint` |

## Code

- Generated classes end with `Base` (`MainViewBase`); each has a user subclass in `gui/` (`MainView`). Never edit generated files. Edit the user-code stubs in `gui/` in place; `tgfx generate` recreates missing stubs.
- Do not browse `generated/` or `target/generated/`. Read only the `ViewBase` or `Base` header of the screen or container you write code for, and files that a skill names.
- MVP: one screen (View and Presenter) is active at a time. The View holds widgets and UI logic, the Presenter screen logic, and the Model data shared between screens or exchanged with other tasks and hardware (poll in `Model::tick()`, notify through `ModelListener`).
- Use built-in widgets first. A widget group that appears more than once (cards, rows, value controls) must be a custom container with instances, never copies. Subclass `touchgfx::Widget` only when you need your own `draw()`.

## tgfx

Use the `tgfx.exe` of the TouchGFX version in the `.touchgfx` file's `Version`; another version upgrades the project or fails. It is `<installation>/designer/tgfx.exe`; call it by full path. Find the installation, checking that `tgfx.exe version` matches:

1. `touchgfx_installation_path` in `generated/user.config`.
2. From 4.27.1: `reg query "HKCU\Software\STMicroelectronics" /s /v InstallDir`, key `TouchGFX <Version>` (possibly with a suffix such as `-alpha-…`).
3. `C:\TouchGFX\<Version>` (possibly with a suffix).
4. Otherwise ask the user. Do not use another version.

- `tgfx <command> --help` lists options. `generate` and `compile` exit with 0 on success and 2 on failure; the failing step's output is on stderr.
- In Windows PowerShell 5.1, run `cmd /c "<path>\tgfx.exe compile -p <file.touchgfx> --simulator 2>&1"` to get plain stderr.
- `tgfx generate` can rewrite the `.touchgfx` file, `application.config` and `texts.xml`. Re-read them before editing.

## Generated names

| Source | Generated name |
| --- | --- |
| Screen `Main` | Folder `main_screen` in `gui/` and `generated/gui_generated/`; classes `MainView`, `MainPresenter`, `MainViewBase` |
| Custom container `ZoneCard` | `gui/include/gui/containers/ZoneCard.hpp`; base `ZoneCardBase` in `gui_generated/containers/` |
| Image `assets/images/icons/Card-Hot air.png` | `BITMAP_CARD_HOT_AIR_ID`: file name without folder and extension; space, `-` and `.` become `_`; upper case. Include `<images/BitmapDatabase.hpp>` |
| Text `Id="TargetValue"` | `T_TARGETVALUE`: upper case, spaces to `_`, other non-alphanumerics removed. Include `<texts/TextKeysAndLanguages.hpp>` |
| Typography `Large` | `Typography::LARGE` |
| Widget `targetValue` | Member `targetValue` in the ViewBase; a buffered wildcard adds `targetValueBuffer` and `TARGETVALUE_SIZE` |

Callbacks, custom trigger emitters (`emit<Trigger>Callback`) and virtual functions for custom actions are declared in `generated/gui_generated/include/gui_generated/<screen>_screen/<Screen>ViewBase.hpp` (or `containers/<Name>Base.hpp`).

## Rules

- TouchGFX runs on Cortex-M MCUs: no dynamic memory allocation or heavy `std` features unless the application already uses them. Use `float` sparingly, never `double`.
- TouchGFX runs in one task and is not thread safe. Never call UI functions from other tasks.
- Call `invalidate()` on a widget after changing it or showing or hiding it.
- A typography used by a wildcard must include every character the code writes into it.
- For localized UIs, check the longest labels and dynamic texts in every language for clipping, missing glyphs, and wrong units or separators.
- The Windows simulator includes `windows.h` everywhere. Do not use its names, such as `WORD`, `DWORD`, `BYTE`, `ERROR`, `OPAQUE`, `TRANSPARENT`, `DELETE`, `IN`, `OUT`, `small`, `near` and `far`, as identifiers.
- Without a backend, feed the UI clearly labeled simulated data from the Model, never actuate hardware, and state whether settings persist.
- Keep scratch files (scripts, command files, notes, frames) out of the project folder; use your session or temp folder.
- Some skill scripts need Python 3 (and Pillow for images). If `python` is missing, ask the user to install it rather than rewriting the script.

## Documentation

`docs/INDEX.md` lists every page of the TouchGFX documentation in `docs/` with a one-line summary; grep it and read only relevant pages. For the C++ API, `docs/API-INDEX.md` maps classes to headers under `<TouchGfxPath>/framework/include/` (`TouchGfxPath` from the `.touchgfx` file, typically `Middlewares/ST/touchgfx`).