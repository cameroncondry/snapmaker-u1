"""Temporarily draw a magenta border in the U1 stock screen's Linux framebuffer."""

import argparse
import fcntl
import math
import mmap
import signal
import struct
import time
from pathlib import Path


def probe(buffer, stride):
    width, height, thickness = 480, 320, 4
    edges = []
    for y in range(height):
        spans = [(0, width)]
        if thickness <= y < height - thickness:
            spans = [(0, thickness), (width - thickness, width)]
        for left, right in spans:
            start = y * stride + left * 4
            area = slice(start, y * stride + right * 4)
            original = bytearray(buffer[area])
            magenta = bytearray(original)
            for channel, value in enumerate((255, 0, 255)):
                magenta[channel::4] = bytes([value]) * (right - left)
            edges.append((area, original, magenta))

    try:
        deadline = None
        while True:
            for area, original, magenta in edges:
                current = buffer[area]
                if current == magenta:
                    continue
                for i in range(0, len(current), 4):
                    pixel = slice(i, i + 4)
                    if current[pixel] != magenta[pixel]:
                        original[pixel] = current[pixel]
                        magenta[i + 3] = current[i + 3]
                buffer[area] = magenta
            if deadline is None:
                deadline = time.monotonic() + 20
                print("Border is on. Take your photo now.", flush=True)
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            time.sleep(min(remaining, 0.1))
    finally:
        for area, original, magenta in edges:
            for i in range(0, len(original), 4):
                pixel = slice(area.start + i, area.start + i + 4)
                if buffer[pixel] == magenta[i : i + 4]:
                    buffer[pixel] = original[i : i + 4]


DIGITS = (
    "111101101101111", "010110010010111", "111001111100111",
    "111001111001111", "101101111001001", "111100111001111",
    "111100111101111", "111001010010010", "111101111101111",
    "111101111001111",
)
STYLES = ("Clockwise", "Clockwise + glow", "Twin comets", "Breathing glow", "Marching dashes")
NEW_STYLES = ("Bright twin tips", "Comet echoes", "Breathing comets",
              "Deep breath", "Double beat", "Regenerating line")
WIDTH, HEIGHT = 480, 320
PERIMETER = 2 * (WIDTH + HEIGHT) - 4


def badge(number):
    # White 3x5 digits, scaled fourfold on a dark field.
    digits = [DIGITS[int(d)] for d in str(number)]
    rows = []
    for y in range(28):
        colors = []
        for x in range(4 + 16 * len(digits)):
            col, within = divmod(x - 4, 16)
            lit = (4 <= y < 24 and 0 <= col < len(digits) and within < 12
                   and digits[col][(y - 4) // 4 * 3 + within // 4] == "1")
            colors.append(255 if lit else 24)
        rows.append(colors)
    return rows


def edge_position(x, y, depth):
    if y == depth:
        return x
    if WIDTH - 1 - x == depth:
        return WIDTH - 1 + y
    if HEIGHT - 1 - y == depth:
        return WIDTH - 1 + HEIGHT - 1 + WIDTH - 1 - x
    return PERIMETER - y


def add_row(rows, buffer, stride, x, y, pixels):
    start = y * stride + x * 4
    area = slice(start, start + 4 * len(pixels))
    old = bytearray(buffer[area])
    rows.append((area, old, bytearray(old), pixels))


def comparison_rows(buffer, stride, number, width, glow, right_extra=0):
    halo = 3 if glow else 0
    extent = width + 2 * halo
    rows = []
    for y in range(HEIGHT):
        spans = [(0, WIDTH)]
        if extent <= y < HEIGHT - extent:
            spans = [(0, extent), (WIDTH - extent - right_extra, WIDTH)]
        for left, right in spans:
            pixels = []
            for x in range(left, right):
                depth = min(x, y, max(0, WIDTH - 1 - x - right_extra), HEIGHT - 1 - y)
                distance = max(halo - depth, depth - (halo + width - 1), 0)
                opacity = (255, 140, 70, 26)[distance]
                pixels.append((edge_position(x, y, min(x, y, WIDTH - 1 - x, HEIGHT - 1 - y)), opacity))
            add_row(rows, buffer, stride, left, y, pixels)
    if number is not None:
        for y, colors in enumerate(badge(number), 20):
            add_row(rows, buffer, stride, 20, y, [(-1, v) for v in colors])
    return rows


def paint(buffer, rows, colors):
    for area, original, last, pixels in rows:
        current = buffer[area]
        if current != last:
            for i in range(0, len(last), 4):
                if current[i:i + 4] != last[i:i + 4]:
                    original[i:i + 4] = current[i:i + 4]
        for j, (position, value) in enumerate(pixels):
            i = 4 * j
            if position < 0:
                last[i:i + 3] = bytes([value]) * 3
            else:
                color = colors[position]
                if value == 255:
                    last[i:i + 3] = color
                else:
                    for k, target in enumerate(color):
                        base = original[i + k]
                        last[i + k] = base + (target - base) * value // 255
            last[i + 3] = original[i + 3]
        if current != last:
            buffer[area] = last


def restore(buffer, rows):
    for area, original, last, _ in rows:
        for i in range(0, len(last), 4):
            pixel = slice(area.start + i, area.start + i + 4)
            if buffer[pixel] == last[i:i + 4]:
                buffer[pixel] = original[i:i + 4]


def rgb_color(value):
    digits = value[1:] if value.startswith("#") else value
    if len(digits) != 6 or any(c not in "0123456789abcdefABCDEF" for c in digits):
        raise argparse.ArgumentTypeError("expected a six-digit RGB hex color")
    return bytes.fromhex(digits)


def color_palette(rgb):
    # A tint keeps the spool hue. Very light spools use a shade for contrast.
    target = 0 if min(rgb) > 180 else 255
    return [bytes(c + (target - c) * level * 3 // (255 * 5) for c in reversed(rgb))
            for level in range(256)]


def color_trail(style, palette):
    trail = []
    for pos in range(PERIMETER):
        if style == "Twin comets":
            tail = (-pos) % (PERIMETER // 2)
            level = max(0, 255 - tail * 255 // 175)
        elif style == "Marching dashes":
            level = 225 if pos % (PERIMETER // 12) < 30 else 0
        else:
            distance = min(pos, PERIMETER - pos)
            level = max(0, 255 - 255 * distance // 150)
        trail.append(palette[level])
    return trail


def contrast_palette(rgb):
    # Index 128 is the exact spool color, with dark shades below and tints above.
    palette = []
    for level in range(256):
        if level <= 128:
            color = [c * (32 + 3 * level // 4) // 128 for c in rgb]
        else:
            color = [c + (255 - c) * (level - 128) * 9 // 1270 for c in rgb]
        palette.append(bytes(reversed(color)))
    return palette


def comet_levels(name):
    levels = []
    for pos in range(PERIMETER):
        tail = (-pos) % (PERIMETER // 2)
        level = 128
        if tail < 26:
            level = 255
        elif tail < 160:
            level = 250 - (tail - 26) * 122 // 134
        if name == "Comet echoes":
            if 70 <= tail < 97 or 132 <= tail < 148:
                level = 240
            elif 42 <= tail < 165:
                level = 45
        levels.append(level)
    return levels


def contrast_frame(name, elapsed, palette, levels):
    cycle = (elapsed % 2.5) / 2.5
    breath = (1 - math.cos(cycle * math.tau)) / 2
    if name == "Deep breath":
        return [palette[round(22 + 224 * breath)]] * PERIMETER
    if name == "Double beat":
        beat = max(0, 1 - abs(cycle - 0.18) / 0.13,
                   0.85 - abs(cycle - 0.48) / 0.19)
        return [palette[round(80 + 175 * beat)]] * PERIMETER
    if name == "Regenerating line":
        phase = int(PERIMETER * cycle)
        return levels[-phase:] + levels[:-phase]
    phase = int(elapsed * PERIMETER / 3) % PERIMETER
    if name == "Breathing comets":
        # Keep the tips bright while the surrounding green breathes.
        floor = round(28 + 100 * breath)
        colors = [palette[floor + (level - 128) * (255 - floor) // 127]
                  for level in levels]
    else:
        colors = [palette[level] for level in levels]
    return colors[-phase:] + colors[:-phase]


def regenerating_trail(palette):
    # Sample a closed loop once, then rotate it. Each pixel brightens as the
    # leading edge arrives, settles to the spool color, then fades behind it.
    stops = ((0.0, 255), (0.06, 128), (0.34, 128), (0.85, 10),
             (0.97, 10), (1.0, 255))
    trail = []
    for pos in range(PERIMETER):
        age = (-pos % PERIMETER) / PERIMETER
        for (left, start), (right, end) in zip(stops, stops[1:]):
            if age <= right:
                t = (age - left) / (right - left)
                t = t * t * (3 - 2 * t)
                trail.append(palette[round(start + (end - start) * t)])
                break
    return trail


def compare(buffer, stride, rgb, video=None, right_extra=0, finalists=False):
    palette = color_palette(rgb)
    for number, name in enumerate(STYLES + NEW_STYLES, 1):
        new = number > len(STYLES)
        if finalists and number not in (9, 11):
            continue
        if video is None and not new:
            continue
        if video is not None and number != video:
            continue
        duration = 20 if video is not None else 5
        label = number if video is None else None
        rows = comparison_rows(buffer, stride, label, 3, name != "Clockwise", right_extra or new)
        trail = color_trail(name, palette) if not new else None
        if new:
            contrast = contrast_palette(rgb)
            levels = (regenerating_trail(contrast) if name == "Regenerating line"
                      else comet_levels(name))
        try:
            start = time.monotonic()
            print(f"{number}: {name}, 3 px, #{rgb.hex().upper()}", flush=True)
            while True:
                elapsed = time.monotonic() - start
                if new:
                    colors = contrast_frame(name, elapsed, contrast, levels)
                elif name == "Breathing glow":
                    level = round(100 * (1 - math.cos(elapsed * math.tau / 2.5)))
                    colors = [palette[level]] * PERIMETER
                else:
                    phase = int(elapsed * PERIMETER / 3) % PERIMETER
                    colors = trail[-phase:] + trail[:-phase]
                paint(buffer, rows, colors)
                remaining = duration - (time.monotonic() - start)
                if remaining <= 0:
                    break
                time.sleep(min(0.06, remaining))
        finally:
            restore(buffer, rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--swatches", type=rgb_color, nargs="+", metavar="RRGGBB",
                      help="preview designs 9 and 11 in each supplied color")
    mode.add_argument("--compare", action="store_true")
    mode.add_argument("--video", type=int, choices=range(1, len(STYLES) + len(NEW_STYLES) + 1), metavar="1-11")
    parser.add_argument("--color", type=rgb_color, default="009639")
    parser.add_argument("--right-extra", action="store_true", help="widen the right edge inward by one pixel")
    args = parser.parse_args()
    # Linux FBIOGET_VSCREENINFO returns 32-bit fields in native byte order.
    with open("/dev/fb0", "r+b", buffering=0) as fb:
        info = bytearray(160)
        fcntl.ioctl(fb, 0x4600, info)
        x, y, vx, vy, ox, oy, bpp, gray = struct.unpack_from("=8I", info)
        rgb = struct.unpack_from("=9I", info, 32)
        expected = (480, 320, 480, 320, 0, 0, 32, 0)
        if (x, y, vx, vy, ox, oy, bpp, gray) != expected:
            raise SystemExit("Skipped: unexpected framebuffer geometry or depth.")
        if rgb != (16, 8, 0, 8, 8, 0, 0, 8, 0):
            raise SystemExit("Skipped: unexpected framebuffer color layout.")
        stride = int(Path("/sys/class/graphics/fb0/stride").read_text())
        if stride != 1920:
            raise SystemExit("Skipped: unexpected framebuffer row length.")
        with mmap.mmap(fb.fileno(), 320 * stride, access=mmap.ACCESS_WRITE) as buf:
            if args.swatches:
                for color in args.swatches:
                    compare(buf, stride, color, finalists=True)
            elif args.compare or args.video is not None:
                compare(buf, stride, args.color, args.video, int(args.right_extra))
            else:
                probe(buf, stride)


def interrupted(signum, frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    for sig in (signal.SIGHUP, signal.SIGTERM):
        signal.signal(sig, interrupted)
    main()
