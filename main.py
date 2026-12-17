#!/usr/bin/env python3
"""Sofa Fluff Denial: a proud golden retriever, an exploded cushion, no regrets.

Procedural editorial cartoon drawn with the standard library only.
Deterministic: fixed seed, supersampled 2x, box-downscaled, PNG via zlib.
Writes /output/entry.png (1024x1024).
"""
import math
import os
import random
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
rng = random.Random(20261219)

# palette
WALL = (246, 231, 205)
WALL_D = (238, 217, 184)
FLOOR = (176, 124, 84)
FLOOR_D = (150, 102, 66)
RUG = (154, 62, 58)
RUG_D = (128, 48, 48)
SOFA = (38, 128, 128)
SOFA_D = (27, 99, 102)
SOFA_L = (62, 154, 150)
CUSH = (232, 164, 62)
CUSH_D = (199, 132, 42)
FLUFF = (255, 252, 244)
FLUFF_S = (232, 224, 205)
DOG = (233, 176, 92)
DOG_D = (205, 142, 62)
DOG_L = (247, 205, 140)
CREAM = (252, 238, 214)
INK = (58, 42, 34)
PINK = (226, 132, 132)
WHITE = (255, 255, 255)

px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = int(px[i] * (1 - a) + c[0] * a)
        px[i + 1] = int(px[i + 1] * (1 - a) + c[1] * a)
        px[i + 2] = int(px[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, a=1.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            if a >= 1.0:
                put(x, y, c)
            else:
                blend(x, y, c, a)


def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def poly(points, c, a=1.0):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                if a >= 1.0:
                    put(x, y, c)
                else:
                    blend(x, y, c, a)


def line(x0, y0, x1, y1, w, c, a=1.0):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * S) + 1
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c, a)


def arc(cx, cy, r, a0, a1, w, c):
    steps = 90
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(t), cy + r * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def fluff(cx, cy, r):
    for _ in range(7):
        ox = rng.uniform(-r * 0.55, r * 0.55)
        oy = rng.uniform(-r * 0.35, r * 0.35)
        circle(cx + ox, cy + oy + r * 0.18, r * rng.uniform(0.35, 0.6), FLUFF_S)
    for _ in range(9):
        ox = rng.uniform(-r * 0.6, r * 0.6)
        oy = rng.uniform(-r * 0.45, r * 0.3)
        circle(cx + ox, cy + oy, r * rng.uniform(0.35, 0.62), FLUFF)


# tiny 5x7 bitmap font for the speech bubble
FONT = {
    'A': "01110 10001 10001 11111 10001 10001 10001",
    'B': "11110 10001 10001 11110 10001 10001 11110",
    'C': "01110 10001 10000 10000 10000 10001 01110",
    'D': "11100 10010 10001 10001 10001 10010 11100",
    'E': "11111 10000 10000 11110 10000 10000 11111",
    'F': "11111 10000 10000 11110 10000 10000 10000",
    'G': "01110 10001 10000 10111 10001 10001 01111",
    'H': "10001 10001 10001 11111 10001 10001 10001",
    'I': "01110 00100 00100 00100 00100 00100 01110",
    'K': "10001 10010 10100 11000 10100 10010 10001",
    'L': "10000 10000 10000 10000 10000 10000 11111",
    'M': "10001 11011 10101 10101 10001 10001 10001",
    'N': "10001 11001 10101 10011 10001 10001 10001",
    'O': "01110 10001 10001 10001 10001 10001 01110",
    'P': "11110 10001 10001 11110 10000 10000 10000",
    'R': "11110 10001 10001 11110 10100 10010 10001",
    'S': "01111 10000 10000 01110 00001 00001 11110",
    'T': "11111 00100 00100 00100 00100 00100 00100",
    'U': "10001 10001 10001 10001 10001 10001 01110",
    'V': "10001 10001 10001 10001 10001 01010 00100",
    'W': "10001 10001 10001 10101 10101 11011 10001",
    'Y': "10001 10001 01010 00100 00100 00100 00100",
    "'": "00100 00100 01000 00000 00000 00000 00000",
    '.': "00000 00000 00000 00000 00000 01100 01100",
    ' ': "00000 00000 00000 00000 00000 00000 00000",
}


def text(s, cx, cy, scale, c):
    w = len(s) * 6 * scale - scale
    x = cx - w / 2
    for ch in s:
        glyph = FONT.get(ch, FONT[' ']).split()
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x + gx * scale, cy + gy * scale,
                         x + (gx + 1) * scale, cy + (gy + 1) * scale, c)
        x += 6 * scale


def scene():
    # room
    rect(0, 0, 1024, 700, WALL)
    for i in range(9):
        rect(0, 80 + i * 72, 1024, 84 + i * 72, WALL_D)
    rect(0, 700, 1024, 1024, FLOOR)
    for i in range(6):
        line(0, 730 + i * 52, 1024, 716 + i * 52, 4, FLOOR_D)
    ellipse(512, 905, 470, 105, RUG)
    ellipse(512, 905, 420, 88, RUG_D)
    ellipse(512, 905, 375, 74, RUG)

    # crooked picture frame + clock, knocked by the blast
    poly([(96, 108), (268, 84), (292, 238), (120, 262)], INK)
    poly([(112, 122), (256, 102), (276, 224), (132, 244)], (196, 224, 228))
    circle(170, 150, 26, (244, 198, 92))
    poly([(120, 238), (190, 168), (240, 210), (272, 186), (276, 224), (132, 244)],
         (96, 150, 110))
    circle(862, 158, 62, WHITE)
    arc(862, 158, 62, 0, math.tau, 8, INK)
    line(862, 158, 862, 116, 7, INK)
    line(862, 158, 896, 176, 7, INK)
    circle(862, 158, 7, INK)

    # sofa: back, arms, base
    rrect(120, 330, 904, 640, 46, SOFA_D)
    rrect(140, 348, 884, 560, 40, SOFA)
    for x in (300, 512, 724):
        line(x, 360, x, 545, 5, SOFA_D)
    rrect(88, 470, 226, 720, 42, SOFA)
    rrect(798, 470, 936, 720, 42, SOFA)
    ellipse(157, 488, 62, 26, SOFA_L)
    ellipse(867, 488, 62, 26, SOFA_L)
    rrect(120, 600, 904, 730, 30, SOFA_D)
    rect(160, 724, 196, 772, INK)
    rect(828, 724, 864, 772, INK)
    # surviving side cushions
    rrect(238, 520, 430, 640, 26, CUSH_D)
    rrect(250, 530, 418, 628, 22, CUSH)
    rrect(594, 520, 786, 640, 26, CUSH_D)
    rrect(606, 530, 774, 628, 22, CUSH)

    # exploded middle cushion: two torn halves rearing up behind the dog
    poly([(512, 650), (360, 650), (316, 400), (392, 330), (492, 462)], CUSH_D)
    poly([(498, 636), (376, 636), (340, 424), (398, 366), (484, 470)], CUSH)
    poly([(512, 650), (664, 650), (708, 400), (632, 330), (532, 462)], CUSH_D)
    poly([(526, 636), (648, 636), (684, 424), (626, 366), (540, 470)], CUSH)
    # torn lining flaps
    poly([(392, 330), (452, 402), (404, 486), (360, 404)], CREAM)
    poly([(632, 330), (572, 402), (620, 486), (664, 404)], CREAM)
    # burst lines
    for ang in (205, 232, 308, 335):
        t = math.radians(ang)
        line(512 + 215 * math.cos(t), 452 + 215 * math.sin(t),
             512 + 252 * math.cos(t), 452 + 252 * math.sin(t), 8, CUSH_D)

    # fluff mounds on sofa and floor, drifts everywhere
    for cx, cy, r in ((300, 640, 62), (724, 640, 62), (512, 660, 78),
                      (180, 760, 58), (850, 760, 58), (330, 850, 66),
                      (700, 855, 70), (512, 905, 84), (140, 900, 52),
                      (890, 905, 52), (430, 790, 48), (600, 795, 48)):
        fluff(cx, cy, r)
    for _ in range(46):
        fluff(rng.uniform(60, 964), rng.uniform(700, 985), rng.uniform(12, 30))
    for _ in range(26):  # floating puffs
        fluff(rng.uniform(90, 934), rng.uniform(120, 560), rng.uniform(9, 22))

    dog()

    # a few hero puffs in front of the paws
    fluff(420, 918, 40)
    fluff(612, 922, 42)
    fluff(512, 948, 46)

    bubble()


def dog():
    cx = 512
    # tail thumping innocently at the side
    arc(cx + 128, 800, 92, -0.4, 1.15, 44, DOG_D)
    arc(cx + 128, 800, 92, -0.4, 0.7, 30, DOG)
    # haunches + body, sitting tall and proud
    ellipse(cx - 108, 812, 78, 96, DOG_D)
    ellipse(cx + 108, 812, 78, 96, DOG_D)
    ellipse(cx, 700, 138, 178, DOG)
    ellipse(cx, 742, 92, 128, CREAM)
    # front legs straight, paws neat
    rrect(cx - 86, 742, cx - 30, 918, 26, DOG)
    rrect(cx + 30, 742, cx + 86, 918, 26, DOG)
    ellipse(cx - 58, 922, 44, 24, DOG_L)
    ellipse(cx + 58, 922, 44, 24, DOG_L)
    for dx in (-74, -58, -42, 42, 58, 74):
        line(cx + dx, 912, cx + dx, 930, 4, DOG_D)
    # chest ruff: soft scallops along the cream bib edge
    for i in range(7):
        a = math.radians(200 + i * 23)
        circle(cx + 88 * math.cos(a), 716 + 118 * math.sin(a), 20, CREAM)
    # ears, long and silky, one with a fluff tuft stuck on it
    ellipse(cx - 118, 452, 46, 108, DOG_D)
    ellipse(cx + 118, 452, 46, 108, DOG_D)
    ellipse(cx - 112, 462, 30, 84, DOG)
    ellipse(cx + 112, 462, 30, 84, DOG)
    fluff(cx + 128, 392, 26)
    # head held high
    ellipse(cx, 440, 124, 112, DOG)
    ellipse(cx, 392, 104, 72, DOG_L)
    # fluff wig perched on top
    fluff(cx - 34, 332, 40)
    fluff(cx + 30, 326, 44)
    fluff(cx, 310, 36)
    # muzzle, smug closed smile
    ellipse(cx, 500, 66, 50, CREAM)
    ellipse(cx, 472, 30, 20, INK)
    ellipse(cx - 9, 465, 10, 6, WHITE)
    line(cx, 490, cx, 506, 5, INK)
    arc(cx - 26, 500, 27, 0.25, 1.75, 6, INK)
    arc(cx + 26, 500, 27, 1.4, 2.9, 6, INK)
    circle(cx - 52, 522, 5, PINK)
    # half-lidded eyes glancing sideways, the picture of innocence
    for sx in (-56, 56):
        ellipse(cx + sx, 438, 25, 21, WHITE)
        circle(cx + sx + 11, 442, 10, INK)
        circle(cx + sx + 14, 438, 3.5, WHITE)
        poly([(cx + sx - 27, 420), (cx + sx + 27, 420),
              (cx + sx + 27, 436), (cx + sx - 27, 442)], DOG)
        arc(cx + sx, 436, 26, math.pi * 1.08, math.pi * 1.92, 6, INK)
    # raised brows
    arc(cx - 56, 404, 30, math.pi * 1.15, math.pi * 1.8, 7, DOG_D)
    arc(cx + 56, 404, 30, math.pi * 1.2, math.pi * 1.85, 7, DOG_D)
    # blush
    ellipse(cx - 88, 496, 22, 13, PINK, 0.55)
    ellipse(cx + 88, 496, 22, 13, PINK, 0.55)
    # halo of innocence, slightly tilted
    arc(cx, 268, 58, 0, math.tau, 10, (244, 198, 92))
    # collar with a tag that says nothing incriminating
    arc(cx, 560, 86, 0.35, math.pi - 0.35, 20, RUG)
    circle(cx, 650, 17, (244, 198, 92))
    circle(cx, 650, 10, (232, 176, 66))


def bubble():
    # speech bubble, top left, tail toward the dog
    poly([(316, 196), (414, 302), (358, 318)], WHITE)
    rrect(40, 30, 492, 216, 34, WHITE)
    for x0, y0, x1, y1 in ((40, 64, 48, 182), (484, 64, 492, 182),
                           (74, 30, 458, 38), (74, 208, 458, 216)):
        rect(x0, y0, x1, y1, INK)
    text("IT WAS LIKE THIS", 266, 60, 4.1, INK)
    text("WHEN I GOT HERE.", 266, 124, 4.1, INK)


def downscale():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += px[i]
                    g += px[i + 1]
                    b += px[i + 2]
            j = (y * 1024 + x) * 3
            n = S * S
            out[j] = r // n
            out[j + 1] = g // n
            out[j + 2] = b // n
    return bytes(out)


def png_bytes(rgb):
    raw = b"".join(b"\x00" + rgb[y * 3072:(y + 1) * 3072] for y in range(1024))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    scene()
    data = png_bytes(downscale())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isdir(path):
            for sub in os.listdir(path):
                os.remove(os.path.join(path, sub))
            os.rmdir(path)
        else:
            os.remove(path)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
