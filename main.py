#!/usr/bin/env python3
"""World's worst alarm clock, variant 6: the one-cat marching band.

A red alarm clock blows a trumpet straight at an orange cat's earmuff
while crashing a cymbal and ringing its own bells. The cat, wearing huge
magenta earmuffs, sleeps on and dreams of a fish. No text anywhere.

Pure standard library. Writes a 1024x1024 PNG to /output/entry.png
(or to a path given as argv[1], for local testing).
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024

# Palette: warm wall, teal floor, red clock, orange cat, magenta earmuffs.
INK = (74, 44, 36)
WALL = (255, 232, 194)
WALL_D = (250, 214, 164)
FLOOR = (106, 191, 176)
FLOOR_D = (84, 168, 152)
RUG = (255, 244, 214)
SUN = (255, 196, 64)
RED = (226, 62, 58)
RED_D = (178, 38, 42)
CREAM = (255, 250, 235)
GOLD = (245, 178, 49)
GOLD_L = (255, 214, 110)
GOLD_D = (196, 128, 26)
ORANGE = (247, 141, 44)
ORANGE_D = (214, 102, 26)
ORANGE_L = (255, 196, 120)
MAGENTA = (205, 55, 140)
MAGENTA_L = (240, 130, 195)
PURPLE = (122, 90, 180)
PURPLE_D = (96, 66, 150)
PINK = (255, 150, 160)
BLUE = (84, 156, 214)
WHITE = (255, 255, 255)
GREY = (120, 120, 130)

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, x0), min(W, x1)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def disc(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, rx, ry, thick, c):
    ellipse(cx, cy, rx, ry, c)
    ellipse(cx, cy, max(1, rx - thick), max(1, ry - thick), WHITE)


def polygon(points, c):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, c)


def line(x0, y0, x1, y1, thick, c):
    """Thick segment: stamp discs along it (round caps)."""
    dist = max(1.0, math.hypot(x1 - x0, y1 - y0))
    steps = int(dist * 2) + 1
    r = max(1, thick // 2)
    for s in range(steps + 1):
        t = s / steps
        disc(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), r, c)


def polyline(points, thick, c):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], thick, c)


def arc(cx, cy, rx, ry, a0, a1, thick, c):
    """Elliptical arc, angles in degrees, 0 = east, going clockwise."""
    steps = max(8, int(abs(a1 - a0) * 2))
    pts = []
    for s in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * s / steps)
        pts.append((int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a))))
    polyline(pts, thick, c)


def outlined_ellipse(cx, cy, rx, ry, fill, ow=9):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, fill)


def outlined_disc(cx, cy, r, fill, ow=9):
    disc(cx, cy, r + ow, INK)
    disc(cx, cy, r, fill)


def background():
    rect(0, 0, W, 760, WALL)
    rect(0, 760, W, H, FLOOR)
    rect(0, 752, W, 764, FLOOR_D)
    # Wall dots, kept subtle so the gag stays readable.
    for gy in range(90, 720, 150):
        for gx in range(70 + (gy // 150 % 2) * 75, 1000, 150):
            disc(gx, gy, 9, WALL_D)
    # Morning sun, top left corner, with fat rays.
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        line(int(96 + 78 * math.cos(a)), int(104 + 78 * math.sin(a)),
             int(96 + 122 * math.cos(a)), int(104 + 122 * math.sin(a)), 16, SUN)
    outlined_disc(96, 104, 64, SUN, 7)
    # Rug under both performers.
    outlined_ellipse(512, 918, 470, 86, RUG, 7)
    ellipse(512, 918, 390, 58, (255, 232, 190))


def sweat(x, y, s=1.0):
    polygon([(x, y - int(26 * s)), (x - int(15 * s), y + int(12 * s)),
             (x + int(15 * s), y + int(12 * s))], BLUE)
    disc(x, y + int(12 * s), int(15 * s), BLUE)


def music_note(x, y, c):
    ellipse(x, y, 20, 14, c)
    line(x + 18, y - 4, x + 18, y - 64, 9, c)
    polygon([(x + 18, y - 64), (x + 52, y - 50), (x + 18, y - 34)], c)


def clock():
    cx, cy, r = 278, 512, 188
    # Marching legs: one planted, one kicked high mid-parade.
    line(220, 660, 196, 856, 34, INK)
    line(220, 660, 196, 856, 22, RED_D)
    line(348, 648, 438, 718, 34, INK)
    line(348, 648, 438, 718, 22, RED_D)
    outlined_ellipse(182, 878, 62, 26, INK, 0)
    outlined_ellipse(466, 732, 58, 26, INK, 0)
    ellipse(182, 870, 52, 17, (60, 60, 72))
    ellipse(466, 724, 48, 17, (60, 60, 72))
    # Left arm swung out, crashing a cymbal.
    line(116, 560, 66, 668, 36, INK)
    line(116, 560, 66, 668, 24, RED)
    outlined_ellipse(94, 716, 72, 96, GOLD, 8)
    ellipse(94, 716, 50, 70, GOLD_L)
    ellipse(94, 716, 24, 36, GOLD)
    disc(94, 716, 13, GOLD_D)
    for a0 in (140, 175, 210):
        arc(94, 716, 108, 132, a0, a0 + 26, 10, GOLD_D)
    # Bells on top, shaking: gold domes plus motion arcs.
    for bx, tilt in ((150, -1), (406, 1)):
        line(cx + tilt * 60, cy - r + 26, bx, 338, 20, INK)
        polygon([(bx - 74, 352), (bx + 74, 352), (bx + 44, 262),
                  (bx - 44, 262)], INK)
        polygon([(bx - 62, 344), (bx + 62, 344), (bx + 36, 272),
                  (bx - 36, 272)], GOLD)
        ellipse(bx, 276, 40, 20, GOLD_L)
        disc(bx, 252, 17, RED)
        arc(bx, 306, 104, 84, 200 if tilt < 0 else 300,
            248 if tilt < 0 else 348, 11, RED_D)
        arc(bx, 306, 130, 108, 205 if tilt < 0 else 305,
            243 if tilt < 0 else 343, 11, GOLD_D)
    # Hammer between the bells, mid-swing.
    line(cx, cy - r - 6, cx + 44, 268, 16, INK)
    outlined_disc(cx + 52, 258, 24, RED, 6)
    # Body and face.
    outlined_disc(cx, cy, r, RED, 10)
    outlined_disc(cx, cy, r - 38, CREAM, 6)
    for ang in range(0, 360, 30):  # tick dots, never numerals
        a = math.radians(ang)
        disc(int(cx + 118 * math.cos(a)), int(cy + 118 * math.sin(a)),
             10 if ang % 90 == 0 else 6, INK)
    # Hands at seven sharp: long hand up, short hand down-left.
    line(cx, cy, cx, cy - 104, 18, INK)
    line(cx, cy, cx - 66, cy + 62, 22, INK)
    disc(cx, cy, 17, RED)
    disc(cx, cy, 8, GOLD)
    # Straining face: squeezed-shut eyes, puffed cheeks, sweat flying.
    arc(cx - 58, cy - 66, 30, 20, 15, 165, 11, INK)
    arc(cx + 58, cy - 66, 30, 20, 15, 165, 11, INK)
    line(cx - 92, cy - 108, cx - 34, cy - 88, 12, INK)
    line(cx + 92, cy - 108, cx + 34, cy - 88, 12, INK)
    ellipse(cx - 96, cy + 44, 34, 26, PINK)
    ellipse(cx + 96, cy + 44, 34, 26, PINK)
    sweat(96, 420, 1.1)
    sweat(478, 402, 0.9)
    sweat(452, 300, 0.75)


def trumpet():
    # Puckered mouth on the clock face, blowing for all it is worth.
    outlined_ellipse(352, 596, 30, 24, RED_D, 6)
    ellipse(358, 596, 15, 12, (120, 30, 34))
    # Arm reaching out to work the valves.
    line(438, 596, 462, 672, 36, INK)
    line(438, 596, 462, 672, 24, RED)
    # Gold tube flaring into a bell aimed point-blank at the earmuff,
    # which sits at x 484..576: the bell stops just short of it.
    polygon([(368, 578), (478, 606), (478, 700), (368, 614)], INK)
    polygon([(374, 586), (470, 614), (470, 692), (374, 608)], GOLD)
    polygon([(428, 600), (528, 566), (528, 742), (428, 706)], INK)
    polygon([(436, 608), (516, 580), (516, 728), (436, 698)], GOLD)
    ellipse(518, 654, 24, 74, GOLD_L)
    ellipse(522, 654, 13, 56, GOLD_D)
    # Valves and a loop of tubing under the main pipe.
    for vx in (404, 438, 472):
        rect(vx - 12, 552, vx + 12, 634, INK)
        rect(vx - 7, 558, vx + 7, 628, GOLD_L)
        disc(vx, 544, 16, GOLD_D)
    arc(430, 702, 66, 40, 0, 180, 20, INK)
    arc(430, 702, 66, 40, 0, 180, 12, GOLD)
    disc(466, 678, 23, RED)  # hand on the valves
    # The blast itself: fat yellow zigzags that hit the earmuff cup
    # (drawn later, over their tips) and bounce straight back.
    polyline([(540, 600), (584, 556), (548, 520), (596, 484)], 17, SUN)
    polyline([(536, 706), (574, 748), (532, 782)], 15, SUN)
    polyline([(520, 566), (496, 518), (540, 492)], 15, GOLD_D)
    music_note(560, 470, PURPLE)
    music_note(668, 430, MAGENTA)
    music_note(492, 378, BLUE)


def cat():
    # Plump cushion.
    outlined_ellipse(798, 852, 228, 96, PURPLE, 9)
    ellipse(798, 838, 194, 70, (150, 118, 204))
    for bx in (664, 798, 932):
        disc(bx, 876, 13, PURPLE_D)
    # Curled body with darker stripes and a tail wrapped round the front.
    outlined_ellipse(816, 742, 204, 138, ORANGE, 10)
    for sx, sy in ((872, 648), (938, 676), (978, 736)):
        arc(sx, sy, 44, 58, 250, 330, 17, ORANGE_D)
    polyline([(966, 842), (890, 892), (776, 894), (702, 862)], 52, INK)
    polyline([(966, 842), (890, 892), (776, 894), (702, 862)], 38, ORANGE)
    for tx in (906, 832, 756):
        line(tx, 862, tx - 14, 900, 15, ORANGE_D)
    # Front paw tucked under the chin.
    outlined_ellipse(722, 846, 66, 34, ORANGE_L, 7)
    line(698, 830, 698, 858, 8, ORANGE_D)
    line(730, 828, 730, 860, 8, ORANGE_D)
    # Head resting toward the clock, ears poking above the earmuff band.
    hx, hy = 720, 664
    polygon([(hx - 104, hy - 62), (hx - 118, hy - 168), (hx - 30, hy - 104)], INK)
    polygon([(hx - 94, hy - 74), (hx - 104, hy - 148), (hx - 42, hy - 100)], ORANGE)
    polygon([(hx - 88, hy - 88), (hx - 94, hy - 132), (hx - 56, hy - 100)], PINK)
    polygon([(hx + 104, hy - 62), (hx + 118, hy - 168), (hx + 30, hy - 104)], INK)
    polygon([(hx + 94, hy - 74), (hx + 104, hy - 148), (hx + 42, hy - 100)], ORANGE)
    polygon([(hx + 88, hy - 88), (hx + 94, hy - 132), (hx + 56, hy - 100)], PINK)
    outlined_disc(hx, hy, 128, ORANGE, 10)
    for sx in (-52, 0, 52):  # forehead stripes
        line(hx + sx, hy - 122, hx + sx, hy - 84, 15, ORANGE_D)
    # Cream muzzle, blissfully shut eyes, tiny smile, whiskers at rest.
    ellipse(hx, hy + 58, 72, 50, CREAM)
    arc(hx - 56, hy - 18, 30, 20, 15, 165, 12, INK)
    arc(hx + 56, hy - 18, 30, 20, 15, 165, 12, INK)
    polygon([(hx - 17, hy + 34), (hx + 17, hy + 34), (hx, hy + 56)], PINK)
    arc(hx - 24, hy + 52, 24, 18, 10, 150, 9, INK)
    arc(hx + 24, hy + 52, 24, 18, 30, 170, 9, INK)
    ellipse(hx - 96, hy + 44, 26, 18, ORANGE_L)
    ellipse(hx + 96, hy + 44, 26, 18, ORANGE_L)
    for wy, tilt in ((30, -14), (52, 2), (74, 18)):
        line(hx - 84, hy + wy, hx - 168, hy + wy + tilt, 7, INK)
        line(hx + 84, hy + wy, hx + 168, hy + wy + tilt, 7, INK)
    # THE earmuffs: fat magenta cups and a band over the top. Nothing
    # the clock does gets past these.
    arc(hx, hy - 6, 142, 148, 180, 360, 30, INK)
    arc(hx, hy - 6, 142, 148, 180, 360, 20, MAGENTA)
    outlined_ellipse(hx - 138, hy + 6, 46, 66, MAGENTA, 9)
    ellipse(hx - 138, hy + 6, 28, 46, MAGENTA_L)
    outlined_ellipse(hx + 138, hy + 6, 46, 66, MAGENTA, 9)
    ellipse(hx + 138, hy + 6, 28, 46, MAGENTA_L)
    # A sleep bubble swelling at the nose: proof of deep, deep sleep.
    outlined_disc(hx + 44, hy + 84, 22, (190, 226, 248), 5)
    disc(hx + 36, hy + 76, 7, WHITE)


def dream():
    # Thought bubbles rising to a fish the cat is happily dreaming of.
    outlined_disc(742, 452, 17, WHITE, 6)
    outlined_disc(792, 398, 26, WHITE, 6)
    outlined_ellipse(872, 268, 128, 96, WHITE, 8)
    # The fish: blue body, triangle tail, one contented eye.
    polygon([(900, 268), (962, 216), (962, 320)], INK)
    polygon([(906, 268), (950, 230), (950, 306)], BLUE)
    outlined_ellipse(848, 268, 74, 48, BLUE, 7)
    arc(862, 268, 30, 40, 250, 110, 8, (52, 110, 168))
    disc(812, 254, 11, WHITE)
    disc(812, 254, 6, INK)
    arc(786, 282, 16, 12, 300, 80, 7, INK)
    polygon([(842, 226), (878, 196), (896, 232)], (52, 110, 168))
    for bx, by, br in ((772, 214, 10), (796, 188, 8), (748, 182, 7)):
        ring(bx, by, br, br, 4, BLUE)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    background()
    clock()
    trumpet()
    cat()
    dream()
    if len(sys.argv) > 1:
        out = sys.argv[1]
    else:
        out = "/output/entry.png"
        try:
            os.makedirs("/output", exist_ok=True)
        except OSError:
            out = "entry.png"
    size = write_png(out)
    print(f"wrote {out} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
