"""Summarize flash and RAM use of a TouchGFX target build from its GCC linker map file.

    python footprint.py <build>/application.map [--top 15] [--json]

Uses only the Python standard library. Prints, for each memory region of the linker script, how
much is used and by what: images, fonts, texts, framebuffers, the FrontendHeap with the screens,
TouchGFX, application code, and so on. Then lists the largest images, fonts and other objects.

Sizes are what the linker placed, so they are exact for the build. Initialized data (.data) also
takes its size in flash for the initial values; this is listed as "initial values of RAM data".
Only GCC map files (STM32CubeIDE, CMake, makefiles) are supported.
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict

SKIP_SECTIONS = re.compile(r"^\.(debug|comment|ARM\.attributes|stab|group)")
INPUT_SAME_LINE = re.compile(r"^ (\S+)\s+0x([0-9a-fA-F]+)\s+0x([0-9a-fA-F]+)\s+(.+)$")
INPUT_NAME_ONLY = re.compile(r"^ (\S+)\s*$")
ADDRESS_SIZE_FILE = re.compile(r"^\s+0x([0-9a-fA-F]+)\s+0x([0-9a-fA-F]+)\s+(.+)$")
OUTPUT_SECTION = re.compile(r"^(\S+)\s+0x([0-9a-fA-F]+)\s+0x([0-9a-fA-F]+)(?:\s+load address 0x([0-9a-fA-F]+))?")
OUTPUT_NAME_ONLY = re.compile(r"^(\S+)\s*$")
OUTPUT_ADDRESS = re.compile(r"^\s+0x([0-9a-fA-F]+)\s+0x([0-9a-fA-F]+)(?:\s+load address 0x([0-9a-fA-F]+))?\s*$")
REGION = re.compile(r"^(\S+)\s+0x([0-9a-fA-F]+)\s+0x([0-9a-fA-F]+)")


def parse(path):
    lines = open(path, errors="replace").read().splitlines()
    regions = []
    i = 0
    while i < len(lines) and not lines[i].startswith("Memory Configuration"):
        i += 1
    i += 1
    while i < len(lines) and not lines[i].startswith("Linker script and memory map"):
        m = REGION.match(lines[i])
        if m and m.group(1) != "*default*":
            regions.append({"name": m.group(1), "origin": int(m.group(2), 16), "length": int(m.group(3), 16)})
        i += 1
    if not regions:
        sys.exit("%s has no memory configuration. Is it a GCC linker map file?" % path)

    inputs = []
    outputs = []
    output = ""
    load_offset = 0  # load address - run address of the current output section, for .data
    pending_input = None
    pending_output = None
    for line in lines[i:]:
        if pending_output is not None:
            m = OUTPUT_ADDRESS.match(line)
            if m:
                load_offset = (int(m.group(3), 16) - int(m.group(1), 16)) if m.group(3) else 0
                outputs.append((pending_output, int(m.group(1), 16), int(m.group(2), 16)))
            output = pending_output
            pending_output = None
            continue
        if pending_input is not None:
            m = ADDRESS_SIZE_FILE.match(line)
            if m:
                inputs.append((pending_input, int(m.group(1), 16), int(m.group(2), 16), m.group(3).strip(), load_offset, output))
            pending_input = None
            continue
        if line and not line[0].isspace():
            m = OUTPUT_SECTION.match(line)
            if m:
                output = m.group(1)
                load_offset = (int(m.group(4), 16) - int(m.group(2), 16)) if m.group(4) else 0
                outputs.append((output, int(m.group(2), 16), int(m.group(3), 16)))
            elif OUTPUT_NAME_ONLY.match(line):
                pending_output = line.strip()
            continue
        m = INPUT_SAME_LINE.match(line)
        if m:
            inputs.append((m.group(1), int(m.group(2), 16), int(m.group(3), 16), m.group(4).strip(), load_offset, output))
            continue
        m = INPUT_NAME_ONLY.match(line)
        if m and not m.group(1).startswith("*("):
            pending_input = m.group(1)
    return regions, inputs, outputs


def region_of(regions, address):
    for r in regions:
        if r["origin"] <= address < r["origin"] + r["length"]:
            return r["name"]
    return None


def classify(section, obj):
    o = obj.replace("\\", "/")
    base = os.path.basename(o)
    data = not section.startswith((".text", ".rodata"))
    if "TouchGFX_Framebuffer" in section or "Video_RGB_Buffer" in section or (data and ("MJPEG" in obj or "Data_OutBuffer" in section)):
        return "framebuffers and video buffers", section
    if data and re.search(r"Stencil|Scratchbuffer|Ringbuffer|Linearbuffers|Nemagfx", section, re.I):
        return "graphics accelerator buffers", section
    if "FrontendHeap" in section:
        return "FrontendHeap (screens, presenters, transitions)", "FrontendHeap"
    if "/generated/images/" in o:
        name = re.sub(r"\.o$", "", base)
        return "images", re.sub(r"^image_", "", name)
    if "/generated/fonts/" in o:
        m = re.match(r"(?:Table|Kerning|Font)_(.+?)(?:_\d+)?\.o$", base)
        return "fonts", m.group(1) if m else re.sub(r"\.o$", "", base)
    if "/generated/texts/" in o:
        return "texts", re.sub(r"\.o$", "", base)
    if "/generated/videos/" in o:
        return "videos", re.sub(r"\.o$", "", base)
    if "/generated/gui_generated/" in o or "/gui/" in o:
        return "application UI code", re.sub(r"\.o$", "", base)
    if "libtouchgfx" in o or "/touchgfx/framework/" in o or "libnemagfx" in o or "touchgfx_components" in o:
        return "TouchGFX and graphics libraries", re.sub(r"\(.*\)$", "", base)
    if "/target/" in o.lower() or "/TouchGFX/App/" in o:
        return "TouchGFX target code", re.sub(r"\.o$", "", base)
    if "Third_Party" in o or "FreeRTOS" in o or "threadx" in o.lower():
        return "RTOS (with its heap) and middleware", re.sub(r"\(.*\)$", "", base)
    if "/Drivers/" in o or "/Core/" in o or "startup_" in base:
        return "drivers, BSP and startup", re.sub(r"\.o$", "", base)
    if re.search(r"lib(c|m|g|gcc|stdc\+\+|supc\+\+|nosys)(_nano)?\.a", o):
        return "C and C++ libraries", re.sub(r"\(.*\)$", "", base)
    return "other", re.sub(r"\.o$", "", base)


def summarize(regions, inputs, outputs):
    usage = defaultdict(lambda: defaultdict(int))
    items = defaultdict(lambda: defaultdict(int))
    counted = defaultdict(int)
    # The map lists merged input sections, such as .rodata.str1.4, with their size before merging, so
    # input ranges can overlap. Count each byte once.
    covered_end = {}
    for section, address, size, obj, load_offset, output in sorted(inputs, key=lambda e: e[1]):
        if size == 0 or SKIP_SECTIONS.match(section) or obj.startswith("*fill*"):
            continue
        region = region_of(regions, address)
        if region is None:
            continue
        end = address + size
        size = end - max(address, covered_end.get(region, 0))
        if size <= 0:
            continue
        covered_end[region] = end
        counted[output] += size
        category, item = classify(section, obj)
        usage[region][category] += size
        items[category][item] += size
        # Only initialized data has its initial values stored at the load address; .bss is zeroed
        if load_offset and not output.startswith((".bss", ".tbss")) and not section.startswith((".bss", "COMMON")):
            load_region = region_of(regions, address + load_offset)
            if load_region and load_region != region:
                usage[load_region]["initial values of RAM data"] += size
    # Space in output sections that no object file fills: stack and heap reserved by the linker script, alignment
    for name, address, size in outputs:
        region = region_of(regions, address)
        if region is None or SKIP_SECTIONS.match(name) or size <= counted[name]:
            continue
        usage[region]["stack, heap and alignment padding"] += size - counted[name]
    return usage, items


def bitmap_info(path):
    """Size, format and solid area of each image, from the generated BitmapDatabase.cpp."""
    info = {}
    if not path or not os.path.isfile(path):
        return info
    pattern = re.compile(r"\{\s*image_(\w+),\s*[^,]+,\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*\(\(uint8_t\)touchgfx::Bitmap::(\w+)\)\s*>>\s*3,\s*(\d+),")
    for m in pattern.finditer(open(path, errors="replace").read()):
        name, w, h, sw, fmt, sh = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(6)), m.group(7), int(m.group(8))
        solid = 100 * sw * sh // (w * h) if w * h else 0
        info[name] = "%dx%d %s, solid area %d%%" % (w, h, fmt, solid)
    return info


def find_bitmap_database(map_path):
    folder = os.path.dirname(os.path.abspath(map_path))
    for _ in range(4):
        candidate = os.path.join(folder, "generated", "images", "src", "BitmapDatabase.cpp")
        if os.path.isfile(candidate):
            return candidate
        for sub in os.listdir(folder) if os.path.isdir(folder) else []:
            candidate = os.path.join(folder, sub, "generated", "images", "src", "BitmapDatabase.cpp")
            if os.path.isfile(candidate):
                return candidate
        folder = os.path.dirname(folder)
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("map")
    parser.add_argument("--top", type=int, default=15, help="How many of the largest images, fonts and objects to list")
    parser.add_argument("--bitmap-database", help="generated/images/src/BitmapDatabase.cpp, to show image sizes and formats (found automatically if omitted)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    regions, inputs, outputs = parse(args.map)
    usage, items = summarize(regions, inputs, outputs)
    images = bitmap_info(args.bitmap_database or find_bitmap_database(args.map))

    result = {"regions": [], "largest": {}}
    for r in regions:
        used = sum(usage[r["name"]].values())
        result["regions"].append({
            "name": r["name"], "origin": "0x%08X" % r["origin"], "length": r["length"], "used": used,
            "categories": dict(sorted(usage[r["name"]].items(), key=lambda kv: -kv[1]))})
    for category in ("images", "fonts", "texts", "application UI code", "TouchGFX and graphics libraries", "other"):
        if category in items:
            entries = sorted(items[category].items(), key=lambda kv: -kv[1])[:args.top]
            result["largest"][category] = [
                {"name": name, "bytes": size, "details": images.get(name, "")} if category == "images" else {"name": name, "bytes": size}
                for name, size in entries]

    if args.json:
        print(json.dumps(result, indent=1))
        return

    for r in result["regions"]:
        if not r["used"]:
            continue
        print("%s at %s: %s of %s used (%.0f%%)" % (r["name"], r["origin"], kb(r["used"]), kb(r["length"]), 100.0 * r["used"] / r["length"]))
        for category, size in r["categories"].items():
            print("  %10s  %s" % (kb(size), category))
        print()
    for category, entries in result["largest"].items():
        print("Largest %s:" % category)
        for e in entries:
            details = e.get("details")
            print("  %10s  %s%s" % (kb(e["bytes"]), e["name"], ("  (%s)" % details) if details else ""))
        print()


def kb(size):
    return "%.1f KiB" % (size / 1024.0)


if __name__ == "__main__":
    main()
