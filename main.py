#!/usr/bin/env python3
"""Wordless snack-heist cartoon, drawn pixel by pixel with the stdlib only.

Scene: a proud, dopey guard dog in a little blue cap boosts a tiny raccoon
up to a kitchen counter, holds the loot sack open with one paw and gives a
delighted thumbs-up with the other while cookies rain into the sack.
No words, letters, labels or signage anywhere in the picture.
"""

import math
import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- palette
WALL = (250, 226, 178)
WALL_SHADE = (243, 205, 145)
FLOOR = (176, 116, 72)
FLOOR_LINE = (146, 90, 52)
CABINET = (94, 150, 160)
CABINET_DARK = (70, 118, 128)
COUNTER = (120, 74, 44)
COUNTER_TOP = (156, 102, 60)
WINDOW = (178, 224, 240)
MOON = (255, 244, 190)
DOG = (232, 164, 84)
DOG_LIGHT = (250, 205, 140)
DOG_DARK = (176, 108, 48)
CREAM = (255, 240, 214)
CAP = (44, 84, 160)
CAP_DARK = (30, 58, 118)
BADGE = (250, 200, 60)
RACCOON = (128, 134, 146)
RACCOON_DARK = (66, 70, 84)
RACCOON_LIGHT = (205, 210, 220)
PINK = (244, 130, 150)
COOKIE = (198, 132, 66)
COOKIE_DARK = (120, 70, 32)
JAR = (170, 216, 228)
SACK = (110, 84, 52)
SACK_DARK = (84, 62, 36)
RED = (214, 64, 64)
GREEN = (92, 172, 96)
WHITE = (255, 255, 255)
BLACK = (38, 32, 30)
HEART = (238, 92, 120)
SPARK = (250, 190, 60)


class Canvas:
    """Tiny RGB raster with the handful of primitives the scene needs."""

    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        self.px = bytearray(background * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, int(x0)), min(self.w - 1, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h - 1, int(y1))
        row = bytes(color) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color, angle=0.0):
        ca, sa = math.cos(angle), math.sin(angle)
        reach = int(max(rx, ry)) + 2
        for y in range(int(cy - reach), int(cy + reach) + 1):
            for x in range(int(cx - reach), int(cx + reach) + 1):
                dx, dy = x - cx, y - cy
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                self.rect(a, y, b, y, color)

    def line(self, x1, y1, x2, y2, width, color):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)

    def arc(self, cx, cy, rx, ry, start, end, width, color):
        steps = 90
        for i in range(steps + 1):
            a = start + (end - start) * i / steps
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a), width / 2, color)

    def heart(self, cx, cy, size, color):
        self.circle(cx - size * 0.42, cy - size * 0.25, size * 0.45, color)
        self.circle(cx + size * 0.42, cy - size * 0.25, size * 0.45, color)
        self.polygon([(cx - size * 0.82, cy - size * 0.05),
                      (cx + size * 0.82, cy - size * 0.05),
                      (cx, cy + size * 0.95)], color)

    def sparkle(self, cx, cy, size, color):
        self.polygon([(cx, cy - size), (cx + size * 0.22, cy - size * 0.22),
                      (cx + size, cy), (cx + size * 0.22, cy + size * 0.22),
                      (cx, cy + size), (cx - size * 0.22, cy + size * 0.22),
                      (cx - size, cy), (cx - size * 0.22, cy - size * 0.22)], color)

    def cookie(self, cx, cy, r, angle=0.0):
        self.ellipse(cx, cy, r, r * 0.92, COOKIE, angle)
        self.ellipse(cx, cy - r * 0.08, r * 0.88, r * 0.78, (214, 152, 84), angle)
        for dx, dy in ((-0.4, -0.25), (0.25, -0.45), (0.45, 0.2),
                       (-0.15, 0.35), (-0.55, 0.25), (0.05, 0.0)):
            self.circle(cx + dx * r, cy + dy * r, max(3, r * 0.13), COOKIE_DARK)


def draw_kitchen(c):
    c.rect(0, 0, W - 1, 790, WALL)
    for x in range(0, W, 128):                       # faint wall panels
        c.rect(x, 0, x + 3, 790, WALL_SHADE)
    c.rect(0, 790, W - 1, H - 1, FLOOR)
    for i in range(6):                               # floor boards
        y = 812 + i * 40
        c.line(0, y, W, y - 26, 5, FLOOR_LINE)
    # night window, top left, moon and stars (no words, obviously)
    c.rect(56, 56, 330, 356, CABINET_DARK)
    c.rect(74, 74, 312, 338, WINDOW)
    c.rect(74, 74, 312, 338, (150, 198, 226))
    c.circle(248, 140, 42, MOON)
    c.circle(228, 128, 38, (150, 198, 226))
    for sx, sy in ((110, 110), (150, 190), (104, 268), (196, 92), (282, 238)):
        c.sparkle(sx, sy, 13, WHITE)
    c.rect(186, 74, 200, 338, CABINET_DARK)
    c.rect(74, 198, 312, 212, CABINET_DARK)
    # hanging pans / utensils silhouettes on the right wall
    c.line(900, 70, 900, 150, 8, CABINET_DARK)
    c.circle(900, 196, 52, (90, 96, 108))
    c.circle(900, 196, 40, (120, 128, 142))
    c.line(986, 70, 986, 140, 8, CABINET_DARK)
    c.ellipse(986, 196, 34, 58, (120, 128, 142))
    # counter block on the right, top surface the raccoon raids
    c.rect(560, 560, W - 1, 800, CABINET)
    c.rect(540, 528, W - 1, 566, COUNTER_TOP)
    c.rect(540, 556, W - 1, 566, COUNTER)
    for x in (640, 790, 920):                        # cupboard doors
        c.rect(x, 596, x + 110, 764, CABINET_DARK)
        c.rect(x + 10, 606, x + 100, 754, CABINET)
        c.circle(x + 88, 680, 9, BADGE)
    # checkered tea towel hanging off the counter edge
    for row in range(5):
        for col in range(3):
            tone = RED if (row + col) % 2 == 0 else WHITE
            c.rect(566 + col * 26, 566 + row * 26, 590 + col * 26, 590 + row * 26, tone)


def draw_snacks(c):
    # tipped cookie jar on the counter, lid rolling away
    c.ellipse(880, 478, 86, 62, JAR, angle=-0.5)
    c.ellipse(880, 478, 70, 48, (196, 232, 242), angle=-0.5)
    c.ellipse(818, 512, 40, 26, (140, 190, 206), angle=-0.5)
    c.cookie(862, 470, 30, 0.4)
    c.cookie(902, 492, 26, -0.3)
    c.ellipse(972, 540, 34, 12, RED)                 # runaway lid
    c.ellipse(972, 534, 26, 9, (232, 96, 96))
    # cupcake with a cherry, untouched for now
    c.polygon([(958, 470), (1010, 470), (998, 528), (970, 528)], (240, 170, 90))
    c.ellipse(984, 462, 40, 26, PINK)
    c.ellipse(984, 438, 28, 20, (250, 160, 180))
    c.circle(984, 416, 13, RED)
    c.arc(984, 404, 12, 12, -1.8, -0.4, 5, GREEN)
    # cheese wedge and a string of sausages the dog is eyeing later
    c.polygon([(600, 528), (700, 528), (700, 462)], (250, 196, 70))
    for hx, hy, hr in ((668, 508, 13), (640, 520, 9), (688, 484, 8)):
        c.circle(hx, hy, hr, (232, 168, 48))
    for i in range(4):
        c.ellipse(596 + i * 8, 430 + i * 34, 20, 30, (196, 96, 74), angle=0.25)


def draw_dog(c):
    # wagging tail with motion arcs, far left
    c.arc(196, 690, 120, 96, 2.4, 4.4, 46, DOG)
    c.circle(104, 612, 34, DOG_LIGHT)
    for r in (150, 196):
        c.arc(210, 700, r, r * 0.8, 2.7, 4.1, 9, DOG_DARK)
    # hind legs and big feet planted proudly
    c.ellipse(300, 850, 74, 104, DOG, angle=0.25)
    c.ellipse(492, 856, 74, 100, DOG, angle=-0.2)
    c.ellipse(272, 956, 92, 40, DOG_LIGHT)
    c.ellipse(522, 958, 96, 40, DOG_LIGHT)
    for tx in (226, 272, 318, 476, 522, 568):        # toe beans
        c.ellipse(tx, 946, 15, 20, DOG_DARK)
    # round belly body
    c.ellipse(400, 690, 196, 228, DOG)
    c.ellipse(408, 724, 132, 168, CREAM)
    # raised left paw: a big cheerful thumbs-up
    c.line(268, 640, 168, 500, 74, DOG)
    c.circle(158, 486, 56, DOG_LIGHT)
    c.ellipse(196, 424, 26, 52, DOG_LIGHT, angle=-0.25)   # the thumb itself
    for fx in (122, 156, 190):
        c.ellipse(fx, 452, 17, 30, DOG)
    c.ellipse(158, 500, 30, 24, PINK)                # paw pad
    # right arm stretched out as the raccoon's personal elevator platform
    c.line(540, 650, 690, 560, 76, DOG)
    c.ellipse(716, 552, 66, 34, DOG_LIGHT, angle=-0.12)
    for fx in (742, 770):
        c.ellipse(fx, 536, 16, 24, DOG_LIGHT)
    # floppy ears
    c.ellipse(258, 372, 62, 128, DOG_DARK, angle=0.35)
    c.ellipse(566, 366, 62, 124, DOG_DARK, angle=-0.4)
    c.ellipse(272, 392, 34, 88, (196, 132, 70), angle=0.35)
    # head
    c.ellipse(412, 372, 178, 162, DOG)
    c.ellipse(412, 448, 116, 82, CREAM)              # muzzle
    c.ellipse(412, 402, 46, 34, BLACK)               # nose
    c.ellipse(396, 390, 16, 10, (110, 100, 100))
    # huge open grin with tongue lolling out sideways
    c.arc(412, 452, 92, 62, 0.15, math.pi - 0.15, 13, BLACK)
    c.ellipse(478, 512, 34, 58, PINK, angle=0.35)
    c.line(486, 470, 498, 540, 6, (214, 96, 120))
    c.polygon([(356, 486), (384, 486), (370, 522)], WHITE)   # one goofy fang
    # blissful closed happy eyes, raised brows
    c.arc(322, 348, 40, 30, math.pi * 1.08, math.pi * 1.92, 13, BLACK)
    c.arc(502, 348, 40, 30, math.pi * 1.08, math.pi * 1.92, 13, BLACK)
    c.arc(322, 316, 44, 26, math.pi * 1.15, math.pi * 1.8, 10, DOG_DARK)
    c.arc(502, 316, 44, 26, math.pi * 1.2, math.pi * 1.85, 10, DOG_DARK)
    # rosy cheeks and freckles
    c.ellipse(292, 440, 34, 20, (246, 168, 130))
    c.ellipse(532, 440, 34, 20, (246, 168, 130))
    for fx, fy in ((330, 428), (352, 442), (472, 442), (494, 428)):
        c.circle(fx, fy, 5, DOG_DARK)
    # little guard cap, worn at a proud tilt, plain badge (no lettering)
    c.ellipse(404, 232, 150, 66, CAP, angle=-0.1)
    c.ellipse(404, 206, 118, 54, (58, 102, 186), angle=-0.1)
    c.ellipse(470, 272, 128, 26, CAP_DARK, angle=-0.1)       # brim
    c.circle(404, 196, 30, BADGE)
    c.sparkle(404, 196, 20, (255, 232, 140))
    c.circle(404, 196, 9, CAP_DARK)


def draw_raccoon(c):
    # striped tail curling up behind, very pleased with itself
    for i in range(7):
        t = i / 6
        x = 806 + 120 * math.sin(t * 2.2)
        y = 520 - 150 * t
        tone = RACCOON_DARK if i % 2 else RACCOON_LIGHT
        c.circle(x, y, 34 - i * 2, tone)
    # body perched on the counter edge / dog's paw
    c.ellipse(736, 452, 86, 98, RACCOON, angle=0.15)
    c.ellipse(728, 478, 54, 66, RACCOON_LIGHT, angle=0.15)
    c.ellipse(700, 548, 44, 22, RACCOON_DARK)        # feet gripping the edge
    c.ellipse(782, 544, 44, 22, RACCOON_DARK)
    # one arm hauling the cookie jar's contents, other hugging a cookie
    c.line(792, 430, 856, 472, 40, RACCOON)
    c.circle(862, 476, 24, RACCOON_DARK)
    c.line(676, 452, 640, 500, 40, RACCOON)
    c.cookie(626, 516, 38, 0.3)
    c.circle(646, 500, 22, RACCOON_DARK)
    # head with mask, stuffed cheeks, smug grin
    c.polygon([(668, 300), (700, 238), (736, 292)], RACCOON)   # ears
    c.polygon([(772, 292), (806, 238), (838, 304)], RACCOON)
    c.polygon([(684, 292), (702, 258), (722, 290)], PINK)
    c.polygon([(788, 288), (806, 258), (822, 296)], PINK)
    c.ellipse(752, 356, 96, 84, RACCOON)
    c.ellipse(700, 402, 44, 36, RACCOON_LIGHT)       # bulging cheeks
    c.ellipse(806, 402, 44, 36, RACCOON_LIGHT)
    c.ellipse(752, 338, 88, 40, RACCOON_DARK)        # bandit mask
    c.ellipse(752, 404, 46, 34, WHITE)               # muzzle
    c.ellipse(752, 384, 20, 14, BLACK)               # nose
    c.arc(752, 402, 34, 24, 0.2, math.pi - 0.6, 8, BLACK)    # smug smirk
    c.polygon([(724, 420), (744, 420), (734, 444)], WHITE)
    # gleeful eyes inside the mask, looking at the viewer
    for ex in (714, 790):
        c.circle(ex, 338, 21, WHITE)
        c.circle(ex + 4, 342, 11, BLACK)
        c.circle(ex + 8, 336, 4, WHITE)
    c.arc(714, 306, 26, 16, math.pi * 1.1, math.pi * 1.85, 8, RACCOON_DARK)
    c.arc(790, 306, 26, 16, math.pi * 1.15, math.pi * 1.9, 8, RACCOON_DARK)
    c.ellipse(676, 384, 20, 13, (246, 168, 160))
    c.ellipse(830, 384, 20, 13, (246, 168, 160))
    # tiny burglar sack slung over one shoulder, already bulging
    c.line(700, 420, 646, 470, 12, SACK_DARK)
    c.ellipse(622, 520, 52, 62, SACK, angle=0.2)
    c.ellipse(622, 472, 30, 20, SACK_DARK)
    c.cookie(606, 500, 22, 0.5)
    c.ellipse(648, 540, 20, 14, (250, 196, 70))


def draw_loot_and_joy(c):
    # the big loot sack the dog holds open under the counter, cookies raining in
    c.polygon([(852, 646), (988, 646), (1010, 820), (972, 916),
               (868, 916), (830, 820)], SACK)
    c.ellipse(920, 820, 92, 104, SACK)
    c.ellipse(920, 640, 84, 30, SACK_DARK)
    c.polygon([(884, 618), (920, 576), (956, 618)], SACK_DARK)
    c.ellipse(920, 632, 66, 20, (60, 42, 24))
    c.ellipse(920, 790, 58, 74, (126, 98, 62))
    c.cookie(920, 778, 34, 0.2)                      # cookie emblem on the sack
    for cx, cy, r, a in ((884, 596, 30, 0.4), (946, 566, 26, -0.3),
                         (918, 520, 24, 0.9), (972, 606, 22, 0.1),
                         (856, 540, 20, -0.6)):
        c.cookie(cx, cy, r, a)                       # falling cookies
    for cx, cy in ((830, 700), (1010, 720), (880, 940), (980, 946), (790, 880)):
        c.circle(cx, cy, 8, COOKIE)                  # crumbs
        c.circle(cx + 18, cy + 10, 5, COOKIE_DARK)
    # hearts and sparkles: pure dopey pride
    c.heart(150, 300, 44, HEART)
    c.heart(640, 210, 34, HEART)
    c.heart(560, 330, 26, (246, 140, 164))
    c.sparkle(250, 150, 26, SPARK)
    c.sparkle(700, 120, 22, SPARK)
    c.sparkle(120, 560, 20, SPARK)
    c.sparkle(1010, 330, 24, SPARK)
    # motion ticks around the raccoon's busy paws and the dog's wag
    for x1, y1, x2, y2 in ((600, 430, 566, 404), (612, 470, 574, 462),
                            (96, 500, 64, 462), (84, 560, 44, 540)):
        c.line(x1, y1, x2, y2, 9, DOG_DARK)


def render():
    c = Canvas(W, H, WALL)
    draw_kitchen(c)
    draw_snacks(c)
    draw_dog(c)
    draw_raccoon(c)
    draw_loot_and_joy(c)
    return c


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    data = png_bytes(render())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(
        os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print(f"wrote {path} ({len(data)} bytes, {W}x{H}, wordless)")


if __name__ == "__main__":
    main()
