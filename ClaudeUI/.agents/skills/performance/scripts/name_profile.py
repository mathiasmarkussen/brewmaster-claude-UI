"""Add class names to the "profile report" replies of the headless TouchGFX simulator.

    python name_profile.py replies.jsonl build/bin/simulator.exe [--nm path/to/nm] [--json]

Reads the replies written by "simulator.exe --cli", finds each "profile report" reply, and
prints its drawables as a table with class names. The names come from the "vtable for ..."
symbols in the simulator executable, read with nm (GCC simulator builds only). With --json the
replies are printed as JSON lines with a "class" field added to each drawable and parent.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys


def find_nm(explicit):
    candidates = [explicit, os.environ.get("NM"), shutil.which("nm")]
    candidates += sorted(glob.glob(r"C:\TouchGFX\*\env\MinGW\bin\nm.exe"), reverse=True)
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    sys.exit("nm not found. Run from the TouchGFX environment, or pass --nm.")


def vtable_names(nm, exe):
    out = subprocess.run([nm, "-C", exe], capture_output=True, text=True).stdout
    names = {}
    for line in out.splitlines():
        m = re.match(r"([0-9a-fA-F]+)\s+\w\s+vtable for (.+)$", line.strip())
        if m:
            names[m.group(2)] = int(m.group(1), 16)
    return names


def address_map(names, reference):
    """Maps run-time vtable pointers to class names, using the reference vtable in the reply."""
    symbol = names.get(reference["class"])
    if symbol is None:
        sys.exit("The simulator has no symbol for %s. Is it the executable that wrote the replies?" % reference["class"])
    runtime = int(reference["vtable"], 16)
    # The hex width gives the pointer size. An object's vtable pointer points past the
    # offset-to-top and typeinfo entries, two pointers into the vtable symbol.
    pointer_size = (len(reference["vtable"]) - 2) // 2
    delta = runtime - (symbol + 2 * pointer_size)
    return dict((address + 2 * pointer_size + delta, name) for name, address in names.items())


def annotate(node, names):
    node["class"] = names.get(int(node["vtable"], 16), "?")


def short(name):
    return name.replace("touchgfx::", "")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("replies")
    parser.add_argument("simulator")
    parser.add_argument("--nm")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    symbols = vtable_names(find_nm(args.nm), args.simulator)
    for line in open(args.replies, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        reply = json.loads(line)
        if "drawables" not in reply:
            continue
        names = address_map(symbols, reply["referenceVtable"])
        for d in reply["drawables"]:
            annotate(d, names)
            d["screenClass"] = names.get(int(d.get("screen", "0x0"), 16), "?")
            for p in d["parents"]:
                annotate(p, names)
        if args.json:
            print(json.dumps(reply))
            continue
        print("tick %d, screen %s: %d ticks, %d drew, %d invalidated pixels, %d drawn pixels, overdraw %.2f" % (
            reply["tick"], reply.get("screen", "?"), reply["ticks"], reply["drawnTicks"],
            reply["areaPixels"], reply["drawnPixels"], reply["overdraw"]))
        w = reply.get("worstTick")
        if w:
            print("  worst tick %d: %d invalidated pixels in %d areas %s" % (w["tick"], w["areaPixels"], w["numAreas"], w["areas"]))
        print("  %-28s %-20s %6s %5s %9s %9s %8s  %s" % ("class", "x,y,w,h", "draws", "ticks", "pixels", "nonSolid", "simUs", "inside"))
        for d in reply["drawables"]:
            rect = "%d,%d,%d,%d" % (d["x"], d["y"], d["width"], d["height"])
            inside = " < ".join(["%s@%d,%d" % (short(p["class"]), p["x"], p["y"]) for p in d["parents"]] + [short(d["screenClass"])])
            print("  %-28s %-20s %6d %5d %9d %9d %8d  %s" % (short(d["class"])[:28], rect, d["draws"], d["ticks"],
                                                           d["pixels"], d["nonSolidPixels"], d["simulatorUs"], inside))
        if reply["numDrawables"] > len(reply["drawables"]):
            print("  ... %d more drawables" % (reply["numDrawables"] - len(reply["drawables"])))
        print()


if __name__ == "__main__":
    main()
