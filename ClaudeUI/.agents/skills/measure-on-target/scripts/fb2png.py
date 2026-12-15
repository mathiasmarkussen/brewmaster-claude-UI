"""Convert a raw TouchGFX framebuffer dump to PNG. Uses only the Python standard library.

    python fb2png.py framebuffer.bin out.png --width 800 --height 480 --format RGB565 [--stride 1600]

Formats: RGB565, RGB888 (bytes B, G, R) and ARGB8888 (bytes B, G, R, A), as TouchGFX stores them.
--stride is the number of bytes per line, if it is larger than width * bytes per pixel.
"""
import argparse
import struct
import sys
import zlib

BYTES_PER_PIXEL = {"RGB565": 2, "RGB888": 3, "ARGB8888": 4}


def to_rgb(line, fmt, width):
    out = bytearray(width * 3)
    if fmt == "RGB565":
        for x in range(width):
            v = line[2 * x] | (line[2 * x + 1] << 8)
            r, g, b = (v >> 11) & 0x1F, (v >> 5) & 0x3F, v & 0x1F
            out[3 * x] = (r << 3) | (r >> 2)
            out[3 * x + 1] = (g << 2) | (g >> 4)
            out[3 * x + 2] = (b << 3) | (b >> 2)
    else:
        bpp = BYTES_PER_PIXEL[fmt]
        for x in range(width):
            b, g, r = line[bpp * x], line[bpp * x + 1], line[bpp * x + 2]
            out[3 * x], out[3 * x + 1], out[3 * x + 2] = r, g, b
    return bytes(out)


def png_chunk(kind, data):
    chunk = kind + data
    return struct.pack(">I", len(data)) + chunk + struct.pack(">I", zlib.crc32(chunk) & 0xFFFFFFFF)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--width", type=int, required=True)
    parser.add_argument("--height", type=int, required=True)
    parser.add_argument("--format", choices=sorted(BYTES_PER_PIXEL), required=True)
    parser.add_argument("--stride", type=int, default=0)
    args = parser.parse_args()

    stride = args.stride or args.width * BYTES_PER_PIXEL[args.format]
    data = open(args.input, "rb").read()
    if len(data) < stride * (args.height - 1) + args.width * BYTES_PER_PIXEL[args.format]:
        sys.exit("%s has %d bytes, too few for %dx%d %s with stride %d" % (args.input, len(data), args.width, args.height, args.format, stride))

    raw = bytearray()
    for y in range(args.height):
        raw.append(0)  # PNG filter type: none
        raw += to_rgb(data[y * stride:(y + 1) * stride], args.format, args.width)

    header = struct.pack(">IIBBBBB", args.width, args.height, 8, 2, 0, 0, 0)
    with open(args.output, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(png_chunk(b"IHDR", header))
        f.write(png_chunk(b"IDAT", zlib.compress(bytes(raw), 6)))
        f.write(png_chunk(b"IEND", b""))
    print("wrote %s (%dx%d %s)" % (args.output, args.width, args.height, args.format))


if __name__ == "__main__":
    main()
