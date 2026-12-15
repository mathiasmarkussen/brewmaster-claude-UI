---
name: check-touchgfx-file
description: Validate a TouchGFX project after editing its .touchgfx file (or texts.xml) by running "tgfx check". Use after every direct edit to a .touchgfx, .touchgfx.part or texts.xml file, before running "tgfx generate" or compiling, and when Designer-generated code does not match the edits you made.
---

# Check a .touchgfx file

`tgfx check` validates a TouchGFX project without modifying it. Designer loads many broken edits silently: a misspelled property is dropped, and a reference to a missing screen becomes an empty reference. Only trust an edit after `tgfx check` reports no errors.

## Run it

Use the `tgfx.exe` that matches the project's `Version` (see "tgfx" in `AGENTS.md`).

```
tgfx check -p <path to .touchgfx or its folder> --format json
```

`--format json` gives machine-readable output on stdout. `--warnings-as-errors` makes warnings fail the check.

| Exit code | Meaning |
| --- | --- |
| 0 | No errors. Warnings may still be present. |
| 1 | The project has errors. Fix them and run the check again. |
| 2 | The check could not run: invalid JSON, a missing file, or several `.touchgfx` files in the folder. |

## Workflow

1. Run `tgfx check --format json`.
2. Fix every `error`. Treat `warning`s as likely mistakes. `info` diagnostics are performance hints: act on them only when the user cares about render time (`performance` skill).
3. Repeat until the exit code is 0, then run `tgfx generate -p <file>` and compile.

Fix errors in the order they are reported. Errors that prevent loading (`invalid-value`, `unknown-type`, `missing-type`, `missing-file`, undeclared languages in `texts.xml`) stop the check early, so reference and validator errors can appear after you fix them.

Never "fix" a check error by opening and saving the project in Designer; Designer may upgrade or rewrite the file. Never edit `Version` by hand to silence `project-outdated` or `unsupported-version`; ask the user to upgrade the project in Designer.

## Reading the output

```json
{
  "ok": false,
  "aborted": false,
  "summary": { "errors": 1, "warnings": 0, "info": 0 },
  "diagnostics": [
    {
      "severity": "error",
      "code": "unknown-property",
      "stage": "schema",
      "file": "MyApplication.touchgfx",
      "jsonPath": "Application.Screens[0].Components[0].Widht",
      "message": "Unknown property \"Widht\" on Box \"box1\". The loader silently ignores it. Did you mean \"Width\"?"
    }
  ]
}
```

- `message` names the object and, for most codes, the fix.
- `file` is relative to the project folder: the `.touchgfx` file, a `.touchgfx.part` file, or `assets/texts/texts.xml`.
- `jsonPath` locates the problem in `file`; `line` is set for `texts.xml`.
- `modelPath` (validator errors) is the Designer name, for example `Screen1/button1.ReleasedImageAsset`.
- `value` is the offending value; `refKind` is what an `unresolved-reference` expected (`screen`, `component`, `text`, `typography`, `customAction`, ...). Names are case-sensitive.

Every code, what it means and how to fix it: [diagnostic-codes.md](diagnostic-codes.md). Grep it for the code rather than reading it whole.