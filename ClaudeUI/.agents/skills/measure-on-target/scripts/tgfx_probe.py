"""Measure TouchGFX render time on a running STM32 board through an ST-LINK, with the tgfx_perf probe.

Uses STM32_Programmer_CLI from STM32CubeProgrammer or STM32CubeCLT, and only the Python standard library.

    python tgfx_probe.py probes                                            list connected ST-LINK probes
    python tgfx_probe.py install [--hal TouchGFX/target/TouchGFXHAL.cpp]    add the probe to the target code
    (build and flash the target)
    python tgfx_probe.py fullscreen [--count 5] [--command 2]               time full-screen redraws
    python tgfx_probe.py measure 5 [--command 2]                            counters over 5 seconds
    python tgfx_probe.py read | reset | command 2
    python tgfx_probe.py screenshot target.png
    python tgfx_probe.py uninstall                                          remove the probe again

The probe address is read from the newest linker map file below the current folder that contains tgfx_perf.
Pass --map <file.map> or --address 0x20001234 to choose. Set STM32_PROGRAMMER_CLI to the full path of
STM32_Programmer_CLI if it is not found.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True  # Do not leave __pycache__ in the project
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import fb2png  # noqa: E402

FIELDS = ["magic", "version", "cpuHz", "control", "elapsedUs", "frames", "drawnFrames", "lostFrames",
          "renderUsLast", "renderUsMax", "renderUsSum", "busyUsSum", "mcuLoadPct", "maxVsyncsPerFrame",
          "vsyncs", "command", "framebufferAddress", "framebufferWidth", "framebufferHeight",
          "framebufferFormat", "framebufferStride", "fullRedrawUs", "fullRedraws", "reserved"]
MAGIC = 0x46524550
CONTROL, COMMAND = 3, 15
CONTROL_RESET, CONTROL_FULL_REDRAW = 1, 2
FORMATS = {0: "RGB565", 1: "RGB888", 2: "ARGB8888"}
HEADER = "tgfx_perf_probe.hpp"
BEGIN, END, REPLACED = "// tgfx_perf probe begin", "// tgfx_perf probe end", "// tgfx_perf probe replaced: "
SKIP_DIRS = {".git", ".svn", "node_modules", "Middlewares", "Drivers", "__pycache__"}


def walk(root):
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            yield os.path.join(folder, f)


def find_cli():
    candidates = [os.environ.get("STM32_PROGRAMMER_CLI"), shutil.which("STM32_Programmer_CLI")]
    patterns = [r"C:\ST\STM32CubeCLT*\STM32CubeProgrammer\bin\STM32_Programmer_CLI.exe",
                r"C:\Program Files*\STMicroelectronics\STM32Cube\STM32CubeProgrammer\bin\STM32_Programmer_CLI.exe",
                "/opt/st/stm32cubeclt*/STM32CubeProgrammer/bin/STM32_Programmer_CLI",
                os.path.expanduser("~/STMicroelectronics/STM32Cube/STM32CubeProgrammer/bin/STM32_Programmer_CLI")]
    for pattern in patterns:
        candidates += sorted(glob.glob(pattern), reverse=True)
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    sys.exit("STM32_Programmer_CLI not found. Install STM32CubeProgrammer or set STM32_PROGRAMMER_CLI.")


def list_probes(cli):
    result = subprocess.run([cli, "-l", "st"], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit("STM32_Programmer_CLI could not list ST-LINK probes:\n" + result.stdout + result.stderr)

    probes, current = {}, None
    for line in result.stdout.splitlines():
        m = re.match(r"\s*ST-?LINK SN\s*:\s*(\S+)", line, re.I)
        if m:
            serial = m.group(1)
            current = probes.setdefault(serial, {"serial": serial})
        m = re.match(r"\s*Board Name\s*:\s*(.+?)\s*$", line, re.I)
        if m and current is not None:
            current["board"] = m.group(1)
    print(json.dumps({"probes": list(probes.values())}, indent=1))
    if not probes:
        sys.exit("No ST-LINK found. Check the USB cable, close other tools that use the ST-LINK, and run again.")


def address_from_map(path):
    text = open(path, errors="replace").read()
    m = re.search(r"^\s+(0x[0-9a-fA-F]+)\s+tgfx_perf\s*$", text, re.M)  # GCC
    if not m:
        m = re.search(r"\btgfx_perf\s+(0x[0-9a-fA-F']+)", text)  # IAR, Keil
    if not m:
        sys.exit("tgfx_perf not found in %s. Is the probe compiled in (tgfx_probe.py install), and is this the map "
                 "file of the flashed build?" % path)
    return int(m.group(1).replace("'", ""), 16)


def find_map():
    maps = []
    for path in walk("."):
        if path.lower().endswith(".map"):
            with open(path, errors="replace") as f:
                if "tgfx_perf" in f.read():
                    maps.append(path)
    if not maps:
        sys.exit("No linker map file with tgfx_perf below %s. Run tgfx_probe.py install, build and flash the target, "
                 "run from the project folder, or pass --map." % os.getcwd())
    newest = max(maps, key=os.path.getmtime)
    sys.stderr.write("Using %s%s\n" % (newest, " (newest of %d map files with tgfx_perf)" % len(maps) if len(maps) > 1 else ""))
    return newest


class Probe:
    def __init__(self, cli, address):
        self.cli, self.address = cli, address

    def run(self, *args):
        result = subprocess.run([self.cli, "-c", "port=SWD", "mode=HOTPLUG"] + list(args), capture_output=True, text=True)
        if result.returncode != 0 or "Error" in result.stdout:
            sys.exit("STM32_Programmer_CLI failed:\n" + result.stdout + result.stderr)
        return result.stdout

    def read(self):
        out = self.run("-r32", hex(self.address), hex(4 * len(FIELDS)))
        words = []
        for line in out.splitlines():
            m = re.match(r"\s*0x[0-9A-Fa-f]+\s*:\s*((?:[0-9A-Fa-f]{8}\s*)+)$", line)
            if m:
                words += [int(w, 16) for w in m.group(1).split()]
        values = dict(zip(FIELDS, words))
        if values.get("magic") != MAGIC:
            sys.exit("No probe at %s (read 0x%08X). Rebuild, flash, and use the map file of that build." % (hex(self.address), values.get("magic", 0)))
        return values

    def write(self, index, value):
        self.run("-w32", hex(self.address + 4 * index), hex(value))

    def write_and_confirm(self, index, value, what, timeout=1.0):
        """Writes a word that the application clears when it has seen it, and waits for that."""
        self.write(index, value)
        deadline = time.time() + timeout
        while True:
            time.sleep(0.1)
            if self.read()[FIELDS[index]] == 0:
                return True
            if time.time() > deadline:
                sys.stderr.write("warning: the application did not take the %s within %g s. Is it running%s? On Cortex-M7 with "
                                 "D-cache, see the measure-on-target skill.\n"
                                 % (what, timeout, " and does it handle commands" if index == COMMAND else ""))
                return False


def summary(v):
    s = dict(v)
    s["framebufferAddress"] = "0x%08X" % v["framebufferAddress"]
    s["framebufferFormat"] = FORMATS.get(v["framebufferFormat"], str(v["framebufferFormat"]))
    seconds = v["elapsedUs"] / 1e6
    if seconds > 0:
        s["framesPerSecond"] = round(v["frames"] / seconds, 1)
        s["drawnFramesPerSecond"] = round(v["drawnFrames"] / seconds, 1)
        s["guiBusyPct"] = round(100.0 * v["busyUsSum"] / v["elapsedUs"], 1)
    if v["drawnFrames"]:
        s["renderUsAverage"] = v["renderUsSum"] // v["drawnFrames"]
    if v["vsyncs"] and v["frames"]:
        s["refreshUs"] = v["elapsedUs"] // v["vsyncs"]
    for k in ("magic", "version", "control", "command", "reserved"):
        s.pop(k, None)
    if v["version"] < 2:
        s.pop("fullRedrawUs", None)
        s.pop("fullRedraws", None)
    return s


def fullscreen(probe, args):
    v = probe.read()
    if v["version"] < 2:
        sys.exit("The probe on the board is version %d, which cannot redraw the full screen. Remove the old probe code from "
                 "the target HAL, run tgfx_probe.py install, then build and flash." % v["version"])
    if args.command:
        probe.write_and_confirm(COMMAND, args.command, "command")
        time.sleep(args.wait)
    probe.write_and_confirm(CONTROL, CONTROL_RESET, "reset")
    samples = []
    for _ in range(args.count):
        before = probe.read()["fullRedraws"]
        probe.write(CONTROL, CONTROL_FULL_REDRAW)
        deadline = time.time() + 3.0
        while True:
            time.sleep(0.1)
            now = probe.read()
            if now["control"] == 0 and now["fullRedraws"] != before:
                samples.append(now["fullRedrawUs"])
                break
            if time.time() > deadline:
                sys.exit("The board did not redraw within 3 s. Is the application running, and is TouchGFX ticking? "
                         "On Cortex-M7 with D-cache, see the measure-on-target skill.")
        time.sleep(0.2)
    v = summary(probe.read())
    ordered = sorted(samples)
    result = {
        "fullRedrawUs": {"min": ordered[0], "median": ordered[len(ordered) // 2], "max": ordered[-1]},
        "samples": samples,
        "framebuffer": "%dx%d %s" % (v["framebufferWidth"], v["framebufferHeight"], v["framebufferFormat"]),
        "cpuHz": v["cpuHz"],
        "otherDrawnFrames": max(0, v["drawnFrames"] - len(samples)),
        "lostFrames": v["lostFrames"],
    }
    notes = []
    if "refreshUs" in v:
        result["refreshUs"] = v["refreshUs"]
        result["fitsInOneRefresh"] = ordered[-1] <= v["refreshUs"]
        if not result["fitsInOneRefresh"]:
            notes.append("A full redraw takes longer than one display refresh, so a full-screen change shows after %d refreshes."
                         % -(-ordered[-1] // v["refreshUs"]))
    if result["otherDrawnFrames"]:
        notes.append("The screen also drew %d other frames while measuring, from animations or periodic updates. The samples "
                     "are still full redraws only." % result["otherDrawnFrames"])
    if ordered[-1] > 1.5 * ordered[0]:
        notes.append("The samples vary a lot. Other tasks, interrupts or animations compete with rendering; use the median.")
    if notes:
        result["notes"] = notes
    print(json.dumps(result, indent=1))


# ---- install / uninstall ------------------------------------------------------------------------------------------

def find_hal():
    found = [p for p in walk(".") if os.path.basename(p) == "TouchGFXHAL.cpp"
             and "generated" not in os.path.normpath(p).split(os.sep)]
    if len(found) != 1:
        sys.exit("%s TouchGFXHAL.cpp below %s%s. Pass --hal <the target HAL .cpp file that overrides beginFrame()>."
                 % ("Found more than one" if found else "Found no", os.getcwd(), ": " + ", ".join(found) if found else ""))
    return found[0]


def read_text(path):
    data = open(path, "rb").read()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        text = data.decode("latin-1")
    newline = "\r\n" if "\r\n" in text else "\n"
    return text.replace("\r\n", "\n"), newline


def write_text(path, text, newline):
    with open(path, "wb") as f:
        f.write(text.replace("\n", newline).encode("utf-8"))


def strip_comments(code):
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", code, flags=re.S)


def body(text, ret, name):
    """Returns (class, open, close) indexes of the braces of the definition of '<ret> <Class>::<name>()'."""
    m = re.search(r"\b%s\s+(\w+)::%s\s*\(\s*\)\s*(?:const\s*)?\{" % (ret, name), text)
    if not m:
        return None
    start = m.end() - 1
    depth, i = 0, start
    while 0 <= i < len(text):
        if text.startswith("//", i):
            i = text.find("\n", i)
        elif text.startswith("/*", i):
            i = text.find("*/", i)
            i = i + 1 if i >= 0 else -1
        elif text[i] in "\"'":
            q, i = text[i], i + 1
            while i < len(text) and text[i] != q:
                i += 2 if text[i] == "\\" else 1
        elif text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return m.group(1), start, i
        if i < 0:
            break
        i += 1
    return None


def block(indent, lines):
    return "".join(indent + line + "\n" for line in [BEGIN] + lines + [END])


def by_hand(message):
    sys.exit(message + " Add the probe by hand, see 'Add the probe by hand' in the measure-on-target skill.")


def insert_at_end(text, ret, name, lines, hal):
    found = body(text, ret, name)
    _, start, close = found
    if re.search(r"\breturn\b", strip_comments(text[start:close])):
        by_hand("%s::%s() in %s has a return statement." % (found[0], name, hal))
    line_start = text.rfind("\n", 0, close) + 1
    return text[:line_start] + block("    ", lines) + text[line_start:]


def class_header(hal, cls):
    """Returns (path, text, newline, base class) of the header that declares the HAL class."""
    folder = os.path.dirname(hal) or "."
    names = [os.path.splitext(os.path.basename(hal))[0] + ".hpp"] + sorted(os.listdir(folder))
    for name in names:
        path = os.path.join(folder, name)
        if name.endswith((".hpp", ".h")) and os.path.isfile(path):
            text, newline = read_text(path)
            m = re.search(r"\bclass\s+%s\s*:\s*public\s+([\w:]+)" % cls, text)
            if m:
                return path, text, newline, m.group(1)
    by_hand("No header next to %s declares class %s." % (hal, cls))


BEGIN_FRAME_BODY = ["const uint8_t tgfxPerfVsyncs = getVSyncCount();",
                    "const bool tgfxPerfRendering = %s::beginFrame();",
                    "tgfxPerfBeginFrame(tgfxPerfRendering, tgfxPerfVsyncs);",
                    "return tgfxPerfRendering;"]
END_FRAME_CALL = "tgfxPerfEndFrame(frameBufferUpdatedThisFrame, getMCULoadPct(), getTFTFrameBuffer());"


def install(args):
    hal = args.hal or find_hal()
    text, newline = read_text(hal)
    target_header = os.path.join(os.path.dirname(hal), HEADER)
    if BEGIN in text:
        shutil.copyfile(os.path.join(SCRIPT_DIR, HEADER), target_header)
        print("The probe is already in %s. Updated %s." % (hal, target_header))
        return
    if "tgfx_perf" in text:
        sys.exit("%s already has probe code that was added by hand. Remove it (the tgfx_perf array and the perf* calls), "
                 "then run install again." % hal)
    init = body(text, "void", "initialize")
    if not init:
        by_hand("%s has no definition of void <Class>::initialize()." % hal)
    cls = init[0]

    includes = []
    if args.section:
        includes.append('#define TGFX_PERF_SECTION __attribute__((section("%s")))' % args.section)
    if args.dcache:
        includes.append("#define TGFX_PERF_DCACHE")
    includes.append('#include "%s"' % HEADER)
    m = re.search(r"^using namespace touchgfx;[ \t]*\n", text, re.M)
    if not m:
        m = list(re.finditer(r"^#include\b.*\n", text, re.M))
        if not m:
            by_hand("%s has no #include lines." % hal)
        m = m[-1]
    text = text[:m.end()] + block("", includes) + text[m.end():]
    text = insert_at_end(text, "void", "initialize", ["tgfxPerfInit();"], hal)

    # Projects from older TouchGFX Generators do not override beginFrame() and endFrame(): add the overrides
    missing = [f for f in ("beginFrame", "endFrame") if not body(text, "bool" if f == "beginFrame" else "void", f)]
    header = None
    if missing:
        hpp, hpp_text, hpp_newline, base = class_header(hal, cls)
        for f in missing:
            if re.search(r"\b%s\s*\(" % f, strip_comments(hpp_text)):
                by_hand("%s declares %s() but %s does not define it." % (hpp, f, hal))
        public = re.search(r"\bclass\s+%s\b[^{]*\{[^}]*?^\s*public:[ \t]*\n" % cls, hpp_text, re.M)
        if not public:
            by_hand("No 'public:' in class %s in %s." % (cls, hpp))
        declarations = ["virtual bool beginFrame();" if f == "beginFrame" else "virtual void endFrame();" for f in missing]
        hpp_text = hpp_text[:public.end()] + block("    ", declarations) + hpp_text[public.end():]
        header = (hpp, hpp_text, hpp_newline)
        definitions = []
        if "beginFrame" in missing:
            definitions += ["bool %s::beginFrame()" % cls, "{"] + ["    " + (line % base if "%s" in line else line) for line in BEGIN_FRAME_BODY] + ["}", ""]
        if "endFrame" in missing:
            definitions += ["void %s::endFrame()" % cls, "{", "    %s::endFrame();" % base, "    " + END_FRAME_CALL, "}"]
        end = re.search(r"^/\* USER CODE END %s" % re.escape(os.path.basename(hal)), text, re.M)
        at = end.start() if end else len(text)
        text = text[:at] + block("", definitions) + "\n" + text[at:]

    if "endFrame" not in missing:
        text = insert_at_end(text, "void", "endFrame", [END_FRAME_CALL], hal)
    if "beginFrame" not in missing:
        _, start, close = body(text, "bool", "beginFrame")
        returns = list(re.finditer(r"^([ \t]*)return\s+([\w:]+)::beginFrame\s*\(\s*\)\s*;[ \t]*$", text[start:close], re.M))
        if len(returns) != 1 or len(re.findall(r"\breturn\b", strip_comments(text[start:close]))) != 1:
            by_hand("%s::beginFrame() in %s does not end with 'return <Base>::beginFrame();'." % (cls, hal))
        r = returns[0]
        lines = [line % r.group(2) if "%s" in line else line for line in BEGIN_FRAME_BODY]
        replacement = block(r.group(1), lines + [REPLACED + r.group(0).strip()])
        text = text[:start + r.start()] + replacement.rstrip("\n") + text[start + r.end():]

    shutil.copyfile(os.path.join(SCRIPT_DIR, HEADER), target_header)
    write_text(hal, text, newline)
    changed = [hal]
    if header:
        write_text(*header)
        changed.append(header[0])
    print("Added the probe to %s and copied %s next to it.\nNext: build and flash the target, then run "
          "'python %s fullscreen' from the project folder." % (" and ".join(changed), HEADER, os.path.relpath(os.path.abspath(__file__))))


def remove_blocks(text):
    def restore(m):
        r = re.search(r"^([ \t]*)" + re.escape(REPLACED) + r"(.*)$", m.group(1), re.M)
        return r.group(1) + r.group(2) + "\n" if r else ""

    # A block that was appended as a whole is followed by one blank line
    text = re.sub(r"^" + re.escape(BEGIN) + r"\n((?:bool|void) .*?)^" + re.escape(END) + r"\n\n", "", text, flags=re.S | re.M)
    return re.sub(r"^[ \t]*" + re.escape(BEGIN) + r"\n(.*?)^[ \t]*" + re.escape(END) + r"\n", restore, text, flags=re.S | re.M)


def uninstall(args):
    hal = args.hal or find_hal()
    folder = os.path.dirname(hal) or "."
    removed = []
    for name in [os.path.basename(hal)] + sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if path in removed or not name.endswith((".cpp", ".hpp", ".h")) or not os.path.isfile(path):
            continue
        text, newline = read_text(path)
        new = remove_blocks(text)
        if new != text:
            write_text(path, new, newline)
            removed.append(path)
    header = os.path.join(folder, HEADER)
    if os.path.isfile(header):
        os.remove(header)
    if not removed:
        print("No probe found next to %s." % hal)
        return
    print("Removed the probe from %s and deleted %s. Remove any tgfx_perf command hook (for example in Model::tick()) "
          "by hand, then build and flash." % (" and ".join(removed), HEADER))

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    where = parser.add_mutually_exclusive_group()
    where.add_argument("--map", help="Linker map file of the flashed build (default: newest *.map with tgfx_perf below the current folder)")
    where.add_argument("--address", help="Address of tgfx_perf")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("probes", help="List connected ST-LINK probes; run this first to check the board connection")
    i = sub.add_parser("install", help="Add the probe to the target HAL (TouchGFXHAL.cpp)")
    i.add_argument("--hal", help="Target HAL .cpp file (default: the only TouchGFXHAL.cpp below the current folder)")
    i.add_argument("--section", help="Linker section for tgfx_perf in RAM that is not cached, such as .DTCMRAM (GCC, armclang)")
    i.add_argument("--dcache", action="store_true", help="Clean the D-cache for tgfx_perf after each frame (Cortex-M7)")
    u = sub.add_parser("uninstall", help="Remove the probe from the target HAL")
    u.add_argument("--hal")
    f = sub.add_parser("fullscreen", help="Redraw the whole current screen a few times and print its render time")
    f.add_argument("--count", type=int, default=5, help="Number of full redraws (default 5)")
    f.add_argument("--command", type=int, default=0, help="Send this command first, for example to change screen")
    f.add_argument("--wait", type=float, default=1.0, help="Seconds to wait after --command (default 1)")
    sub.add_parser("read", help="Print the counters as JSON")
    sub.add_parser("reset", help="Reset the counters")
    c = sub.add_parser("command", help="Write a command for the application")
    c.add_argument("value", type=int)
    m = sub.add_parser("measure", help="Reset, optionally send a command, wait, and print the counters")
    m.add_argument("seconds", type=float)
    m.add_argument("--command", type=int, default=0)
    s = sub.add_parser("screenshot", help="Save the framebuffer shown on the display as PNG")
    s.add_argument("output")
    args = parser.parse_args()

    if args.action == "probes":
        return list_probes(find_cli())
    if args.action == "install":
        return install(args)
    if args.action == "uninstall":
        return uninstall(args)

    address = int(args.address, 16) if args.address else address_from_map(args.map or find_map())
    probe = Probe(find_cli(), address)

    if args.action == "fullscreen":
        fullscreen(probe, args)
    elif args.action == "read":
        print(json.dumps(summary(probe.read()), indent=1))
    elif args.action == "reset":
        probe.read()
        probe.write_and_confirm(CONTROL, CONTROL_RESET, "reset")
    elif args.action == "command":
        probe.read()
        probe.write_and_confirm(COMMAND, args.value, "command")
    elif args.action == "measure":
        probe.read()
        probe.write_and_confirm(CONTROL, CONTROL_RESET, "reset")
        if args.command:
            probe.write_and_confirm(COMMAND, args.command, "command")
        time.sleep(args.seconds)
        print(json.dumps(summary(probe.read()), indent=1))
    elif args.action == "screenshot":
        v = probe.read()
        fmt = FORMATS.get(v["framebufferFormat"])
        if fmt is None or not v["framebufferAddress"]:
            sys.exit("Framebuffer format %d at 0x%08X cannot be captured." % (v["framebufferFormat"], v["framebufferAddress"]))
        size = v["framebufferStride"] * v["framebufferHeight"]
        tmp = os.path.join(tempfile.gettempdir(), "tgfx_framebuffer.bin")
        probe.run("-u", hex(v["framebufferAddress"]), str(size), tmp)
        sys.argv = ["fb2png", tmp, args.output, "--width", str(v["framebufferWidth"]), "--height", str(v["framebufferHeight"]),
                    "--format", fmt, "--stride", str(v["framebufferStride"])]
        fb2png.main()
        os.remove(tmp)


if __name__ == "__main__":
    main()
