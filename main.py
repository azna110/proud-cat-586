"""Proud Cat, Obvious Crime Scene -- a wordless picture.

A deterministic, hand-drawn-with-code illustration: an orange tabby sits
tall and smug beside the flowerpot it has just knocked over, one soil-
stained paw, a leaf on its head, and a trail of paw prints leading
straight from the mess to the culprit. No text anywhere in the picture.

Rendered at twice the final size and downsampled for clean edges.
No clock, no randomness, no network: every run writes the same PNG.
"""

import math
import os

from PIL import Image, ImageDraw

S = 2  # supersampling factor; final image is 1024 x 1024
W = 1024

# Palette: warm picture-book room, orange cat, terracotta, deep teal rug.
WALL_TOP = (253, 238, 214)
WALL_BOT = (247, 214, 172)
FLOOR = (196, 138, 92)
FLOOR_DARK = (172, 114, 72)
RUG = (38, 110, 112)
RUG_EDGE = (24, 82, 86)
RUG_DOT = (240, 205, 140)
INK = (74, 44, 32)
CAT = (242, 150, 62)
CAT_LIGHT = (250, 178, 96)
CAT_DARK = (205, 105, 38)
CREAM = (255, 240, 218)
PINK = (238, 130, 140)
POT = (196, 96, 58)
POT_DARK = (158, 70, 40)
POT_LIGHT = (219, 128, 82)
SOIL = (96, 62, 40)
SOIL_DARK = (70, 42, 26)
LEAF = (74, 150, 82)
LEAF_DARK = (48, 116, 62)
LEAF_LIGHT = (116, 184, 104)


def sc(points):
    return [(x * S, y * S) for x, y in points]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, W * S), WALL_TOP)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, box, fill, outline=None, width=1):
        self.d.ellipse([v * S for v in box], fill=fill,
                       outline=outline, width=width * S)

    def circle(self, cx, cy, r, fill, outline=None, width=1):
        self.ellipse((cx - r, cy - r, cx + r, cy + r), fill, outline, width)

    def poly(self, points, fill, outline=None, width=1):
        self.d.polygon(sc(points), fill=fill)
        if outline:
            self.line(points + [points[0]], outline, width)

    def line(self, points, fill, width=4):
        self.d.line(sc(points), fill=fill, width=width * S, joint="curve")
        for x, y in (points[0], points[-1]):
            self.circle(x, y, width / 2, fill)

    def arc(self, box, start, end, fill, width=4):
        self.d.arc([v * S for v in box], start, end, fill=fill, width=width * S)

    def bezier(self, p0, p1, p2, p3, n=28):
        pts = []
        for i in range(n + 1):
            t = i / n
            u = 1 - t
            x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
            y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
            pts.append((x, y))
        return pts

    def blob(self, segments, fill, outline=None, width=5):
        """Closed shape from a list of cubic bezier segments (p0,p1,p2,p3)."""
        pts = []
        for seg in segments:
            pts.extend(self.bezier(*seg)[:-1])
        self.poly(pts, fill, outline, width)
        return pts

    def leaf(self, cx, cy, length, width, angle_deg, fill):
        a = math.radians(angle_deg)
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        tip = (cx + dx * length, cy + dy * length)
        base = (cx - dx * length * 0.25, cy - dy * length * 0.25)
        left = (cx + dx * length * 0.35 + px * width,
                cy + dy * length * 0.35 + py * width)
        right = (cx + dx * length * 0.35 - px * width,
                 cy + dy * length * 0.35 - py * width)
        pts = self.bezier(base, left, left, tip) + self.bezier(tip, right, right, base)
        self.poly(pts, fill, INK, 3)
        self.line([base, tip], LEAF_DARK, 3)


def draw_room(c):
    # Wall: soft vertical gradient.
    for y in range(W):
        t = y / W
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        c.d.line([(0, y * S), (W * S, y * S)], fill=col, width=S)
    # Floor and planks.
    c.poly([(0, 742), (W, 742), (W, W), (0, W)], FLOOR)
    for i, y in enumerate((792, 852, 922)):
        c.line([(0, y), (W, y - 14)], FLOOR_DARK, 4)
    for x in (120, 360, 620, 880):
        c.line([(x, 748), (x - 46, W)], FLOOR_DARK, 3)
    # Baseboard.
    c.poly([(0, 716), (W, 716), (W, 746), (0, 746)], (255, 246, 228), INK, 4)
    # Crooked picture frame: the only other casualty. Wordless landscape.
    frame = Image.new("RGBA", (300 * S, 240 * S), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle([4 * S, 4 * S, 296 * S, 236 * S], 10 * S,
                         fill=(120, 76, 46, 255), outline=INK + (255,), width=5 * S)
    fd.rectangle([26 * S, 26 * S, 274 * S, 214 * S], fill=(178, 222, 226, 255))
    fd.ellipse([186 * S, 44 * S, 244 * S, 102 * S], fill=(250, 196, 84, 255))
    fd.polygon(sc([(26, 214), (110, 118), (180, 214)]), fill=(96, 160, 104, 255))
    fd.polygon(sc([(130, 214), (216, 132), (274, 214)]), fill=(70, 138, 88, 255))
    frame = frame.rotate(7, resample=Image.BICUBIC, expand=True)
    c.img.paste(frame, (648 * S, 62 * S), frame)
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # Warm window light pooling from the upper left.
    c.poly([(0, 0), (430, 0), (240, 742), (0, 742)], (255, 250, 225, 52))
    # Rug anchoring cat and crime scene.
    c.ellipse((86, 776, 952, 972), RUG_EDGE)
    c.ellipse((104, 788, 934, 960), RUG)
    for x in range(190, 900, 92):
        c.circle(x, 928, 7, RUG_DOT)
        c.circle(x + 44, 812, 6, RUG_DOT)


def draw_soil_and_pot(c):
    # Soil spill: a fat splat pouring left out of the fallen pot.
    c.blob([
        ((742, 812), (640, 772), (548, 800), (520, 852)),
        ((520, 852), (500, 896), (590, 916), (680, 908)),
        ((680, 908), (786, 900), (852, 880), (856, 838)),
        ((856, 838), (858, 796), (800, 812), (742, 812)),
    ], SOIL, SOIL_DARK, 4)
    for x, y, r in ((596, 846, 26), (668, 872, 32), (742, 850, 24),
                    (640, 820, 16), (788, 884, 18), (560, 884, 14)):
        c.circle(x, y, r, SOIL_DARK)
        c.circle(x - r * 0.3, y - r * 0.3, r * 0.45, (122, 84, 54))
    # Scattered clumps and one shard.
    for x, y, r in ((492, 828, 11), (470, 876, 8), (902, 902, 10),
                    (868, 780, 8), (516, 918, 7)):
        c.circle(x, y, r, SOIL)
    c.poly([(884, 852), (934, 876), (896, 902)], POT_LIGHT, INK, 4)
    c.poly([(884, 852), (910, 884), (896, 902)], POT, None)

    # The pot itself, on its side, mouth toward the cat. Drawn upright on
    # its own layer, then tipped over.
    layer = Image.new("RGBA", (420 * S, 460 * S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    body = [(86, 128), (334, 128), (292, 404), (128, 404)]
    ld.polygon(sc(body), fill=POT + (255,))
    ld.line(sc(body + [body[0]]), fill=INK + (255,), width=6 * S, joint="curve")
    ld.polygon(sc([(86, 128), (150, 128), (138, 404), (128, 404)]),
               fill=POT_LIGHT + (255,))
    ld.polygon(sc([(286, 128), (334, 128), (292, 404), (262, 404)]),
               fill=POT_DARK + (255,))
    ld.rounded_rectangle([58 * S, 62 * S, 362 * S, 140 * S], 16 * S,
                         fill=POT_LIGHT + (255,), outline=INK + (255,), width=6 * S)
    ld.ellipse([76 * S, 74 * S, 344 * S, 128 * S], fill=SOIL_DARK + (255,))
    ld.ellipse([110 * S, 84 * S, 310 * S, 120 * S], fill=SOIL + (255,))
    layer = layer.resize((340 * S, 372 * S), Image.LANCZOS)
    layer = layer.rotate(78, resample=Image.BICUBIC, expand=True)
    c.img.paste(layer, (596 * S, 548 * S), layer)
    c.d = ImageDraw.Draw(c.img, "RGBA")

    # The plant, splayed out of the mouth, leaves everywhere.
    c.line(c.bezier((688, 700), (622, 664), (578, 676), (540, 626)), LEAF_DARK, 8)
    c.line(c.bezier((694, 742), (640, 730), (600, 752), (562, 724)), LEAF_DARK, 8)
    c.line(c.bezier((700, 668), (664, 612), (678, 566), (642, 528)), LEAF_DARK, 7)
    c.leaf(534, 618, 92, 34, 205, LEAF)
    c.leaf(556, 716, 84, 30, 168, LEAF_LIGHT)
    c.leaf(638, 518, 88, 32, -96, LEAF)
    c.leaf(612, 596, 76, 28, -140, LEAF_LIGHT)
    c.leaf(606, 774, 70, 26, 140, LEAF_DARK)
    c.leaf(716, 596, 72, 26, -52, LEAF_LIGHT)
    # A crack down the pot and two leaves that did not survive.
    c.line([(812, 682), (836, 728), (818, 762), (842, 806)], POT_DARK, 5)
    c.leaf(756, 872, 56, 20, 18, LEAF_DARK)
    c.leaf(648, 818, 50, 18, -24, LEAF)


def paw_print(c, cx, cy, scale, angle_deg, fill):
    a = math.radians(angle_deg)
    def rot(x, y):
        return (cx + (x * math.cos(a) - y * math.sin(a)) * scale,
                cy + (x * math.sin(a) + y * math.cos(a)) * scale)
    pad = [rot(16 * math.cos(t), 12 * math.sin(t) + 6)
           for t in [i * math.pi / 10 for i in range(21)]]
    c.poly(pad, fill)
    for tx, ty in ((-20, -12), (-7, -19), (7, -19), (20, -12)):
        x, y = rot(tx, ty)
        c.ellipse((x - 6 * scale, y - 8 * scale, x + 6 * scale, y + 8 * scale), fill)


def draw_cat(c):
    # Tail first: it sweeps out to the left, tip curled up, striped.
    tail = c.bezier((268, 820), (150, 856), (128, 760), (176, 690))
    c.line(tail, INK, 56)
    c.line(tail, CAT, 46)
    for t in (0.30, 0.52, 0.74):
        i = int(t * (len(tail) - 1))
        x, y = tail[i]
        c.line([(x - 22, y - 8), (x + 22, y + 10)], CAT_DARK, 12)
    c.circle(180, 682, 26, CREAM, INK, 4)

    # Haunches.
    c.ellipse((196, 650, 396, 902), CAT, INK, 6)
    c.ellipse((424, 650, 606, 902), CAT, INK, 6)
    # Body: tall, chest puffed, sitting like royalty.
    c.blob([
        ((408, 392), (300, 420), (258, 560), (262, 700)),
        ((262, 700), (264, 830), (330, 896), (408, 896)),
        ((408, 896), (492, 896), (554, 826), (556, 694)),
        ((556, 694), (560, 548), (516, 418), (408, 392)),
    ], CAT, INK, 6)
    # Cream chest bib.
    c.blob([
        ((408, 470), (344, 500), (330, 620), (348, 740)),
        ((348, 740), (362, 838), (386, 884), (408, 884)),
        ((408, 884), (434, 884), (460, 832), (470, 732)),
        ((470, 732), (486, 612), (470, 500), (408, 470)),
    ], CREAM)
    # Body stripes.
    for pts in ([(282, 560), (330, 576)], [(278, 632), (326, 644)],
                [(536, 560), (490, 576)], [(540, 632), (494, 644)]):
        c.line(pts, CAT_DARK, 14)

    # Front legs, straight and prim, paws together.
    for x in (348, 436):
        c.d.rounded_rectangle([x * S, 668 * S, (x + 58) * S, 884 * S],
                              26 * S, fill=CAT_LIGHT, outline=INK, width=5 * S)
    for x in (348, 436):
        c.ellipse((x - 8, 852, x + 68, 908), CREAM, INK, 5)
        c.line([(x + 16, 872), (x + 16, 892)], INK, 4)
        c.line([(x + 40, 872), (x + 40, 892)], INK, 4)
    # The guilty paw: caked in soil.
    c.ellipse((428, 848, 512, 910), SOIL, INK, 5)
    c.circle(452, 866, 13, SOIL_DARK)
    c.circle(482, 882, 10, SOIL_DARK)
    c.line([(456, 872), (456, 894)], INK, 4)
    c.line([(482, 872), (482, 894)], INK, 4)

    # Ears.
    c.poly([(286, 268), (262, 116), (392, 196)], CAT, INK, 6)
    c.poly([(530, 268), (556, 116), (426, 196)], CAT, INK, 6)
    c.poly([(296, 238), (284, 152), (362, 202)], PINK)
    c.poly([(520, 238), (534, 152), (456, 202)], PINK)
    # Head, chin high.
    c.ellipse((256, 172, 562, 478), CAT, INK, 6)
    c.ellipse((300, 196, 520, 330), CAT_LIGHT)
    # Forehead stripes.
    for pts in ([(368, 196), (372, 246)], [(409, 188), (409, 240)],
                [(450, 196), (446, 246)]):
        c.line(pts, CAT_DARK, 13)
    # Cheek stripes.
    for pts in ([(272, 348), (322, 360)], [(278, 392), (326, 398)],
                [(546, 348), (496, 360)], [(540, 392), (492, 398)]):
        c.line(pts, CAT_DARK, 11)
    # Muzzle.
    c.ellipse((330, 356, 488, 468), CREAM)
    # Eyes: half-lidded, sliding sideways away from the mess. Smug.
    for cx in (344, 474):
        c.ellipse((cx - 42, 292, cx + 42, 348), (255, 252, 244), INK, 5)
        c.ellipse((cx - 38, 300, cx - 8, 342), (58, 96, 66))
        c.ellipse((cx - 29, 304, cx - 19, 338), (30, 24, 20))
        c.circle(cx - 31, 310, 5, (255, 255, 255))
        # Heavy lid pressing down.
        c.blob([
            ((cx - 46, 316), (cx - 20, 282), (cx + 24, 282), (cx + 46, 314)),
            ((cx + 46, 314), (cx + 20, 326), (cx - 22, 326), (cx - 46, 316)),
        ], CAT)
        c.line(c.bezier((cx - 46, 316), (cx - 16, 330), (cx + 20, 330),
                        (cx + 46, 314)), INK, 6)
    # Brows: one raised in innocence, one flat with contempt.
    c.line(c.bezier((306, 266), (332, 248), (362, 248), (384, 264)), INK, 6)
    c.line(c.bezier((436, 274), (458, 264), (488, 264), (512, 276)), INK, 6)
    # Faint blush: pleased with itself.
    c.ellipse((286, 376, 344, 408), (244, 150, 120, 110))
    c.ellipse((476, 376, 534, 408), (244, 150, 120, 110))
    # Nose and a proper smirk, curling up away from the pot.
    c.poly([(392, 382), (428, 382), (410, 404)], PINK, INK, 4)
    c.line(c.bezier((410, 404), (408, 418), (394, 426), (380, 422)), INK, 5)
    c.line(c.bezier((410, 404), (418, 424), (442, 434), (464, 418)), INK, 6)
    c.circle(464, 418, 4, INK)
    # Whiskers.
    for pts in ([(322, 392), (228, 376)], [(324, 412), (236, 416)],
                [(496, 392), (590, 376)], [(494, 412), (582, 416)]):
        c.line(pts, (255, 252, 244), 5)
    # A leaf stuck on its head. It has noticed nothing.
    c.leaf(492, 176, 78, 28, -38, LEAF)


def main():
    c = Canvas()
    draw_room(c)
    # Soft shadows.
    c.ellipse((196, 852, 640, 934), (0, 0, 0, 46))
    c.ellipse((540, 822, 946, 922), (0, 0, 0, 40))
    draw_soil_and_pot(c)
    draw_cat(c)
    # The evidence: paw prints from the soil straight to the culprit,
    # dark on the teal rug where they cannot be missed.
    paw_print(c, 634, 922, 0.95, -18, SOIL_DARK)
    paw_print(c, 560, 934, 0.9, 12, SOIL_DARK)
    paw_print(c, 700, 884, 0.8, -30, (150, 106, 70))
    # And one incriminating print stamped on the cream chest.
    paw_print(c, 408, 640, 0.62, -14, (150, 106, 70, 190))
    # One more fallen leaf, right by the clean paw.
    c.leaf(300, 922, 58, 22, 24, LEAF_LIGHT)

    img = c.img.resize((W, W), Image.LANCZOS)
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        img.save(path, "PNG", optimize=True)
    except OSError:
        img.save("entry.png", "PNG", optimize=True)


if __name__ == "__main__":
    main()
