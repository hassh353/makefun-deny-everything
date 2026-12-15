#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

Pure-stdlib raster painter (supersampled 2x, PNG written via zlib+struct).
One editorial cartoon, no text: a golden retriever sits bolt upright and
deeply pleased with itself in the middle of an exploded sofa cushion --
torn teal sofa behind it, fabric flaps hanging from the rips, white
stuffing everywhere, front paws planted proudly on top of the pile, one
puff stuck on its head like a wig, eyes half-lidded in smug innocence,
mouth curled into a one-sided smirk. It did nothing.
It saw nothing. It denies everything.

Writes one 1024x1024 PNG to /output/entry.png when /output exists,
otherwise to ./output/entry.png (relative to the current directory).
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024 * S
buf = bytearray(W * H * 3)

INK = (66, 40, 26)         # warm dark-brown outlines
WALL = (250, 233, 199)
WALL_D = (238, 214, 170)
FLOOR = (196, 132, 90)
RUG = (201, 96, 72)
RUG_D = (172, 76, 58)
TEAL = (38, 128, 128)      # sofa
TEAL_D = (27, 96, 102)
TEAL_L = (66, 156, 150)
GOLD = (238, 172, 66)      # retriever coat
GOLD_L = (250, 199, 102)
GOLD_D = (204, 132, 40)    # ears / shading
CREAM = (255, 240, 210)    # muzzle, chest, paws
FLUFF = (255, 253, 248)
FLUFF_S = (214, 222, 228)  # stuffing shadow
RED = (196, 58, 52)        # collar + throw pillow
MUSTARD = (232, 168, 52)
PINK = (244, 150, 140)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = [int(v * S) for v in (x0, y0, x1, y1)]
    x0c, x1c = max(0, x0), min(W, x1)
    if x1c <= x0c:
        return
    row = bytes(c) * (x1c - x0c)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0c) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = max(0, int(cx - dx)), min(W, int(cx + dx))
        if x1 <= x0:
            continue
        row = bytes(c) * (x1 - x0)
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        ellipse(cx, cy, r, r, c)


def poly(pts, c):
    pts = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        if not 0 <= y < H:
            continue
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            x0, x1 = max(0, int(a)), min(W, int(b) + 1)
            if x1 <= x0:
                continue
            row = bytes(c) * (x1 - x0)
            i = (y * W + x0) * 3
            buf[i:i + len(row)] = row


def line(x0, y0, x1, y1, wdt, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * S) + 1
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, wdt / 2, wdt / 2, c)


def arc(cx, cy, rx, ry, a0, a1, wdt, c):
    """Thick elliptical arc; angles in degrees, 0 = right, 90 = down."""
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], wdt, c)
        prev = p


def puff(cx, cy, r, outline=True, sx=1.0):
    """One cloud of cushion stuffing: clustered circles, ink underlay."""
    wob = ((int(cx) * 7 + int(cy) * 13) % 5 - 2) * 0.07
    blobs = [(0, 0, 1.0), (-0.62, 0.2, 0.66), (0.64, 0.14, 0.7),
             (-0.32 + wob, -0.4, 0.6), (0.36 - wob, -0.38, 0.64),
             (-0.08, 0.36, 0.72), (0.42, 0.34, 0.52)]
    if outline:
        for dx, dy, k in blobs:
            ellipse(cx + dx * r * sx, cy + dy * r, r * k * sx + 5,
                    r * k * 0.84 + 5, INK)
    for dx, dy, k in blobs:
        ellipse(cx + dx * r * sx, cy + dy * r, r * k * sx, r * k * 0.84, FLUFF)
    # faint grey underside, kept narrow/shallow so it never reads as a smile
    ellipse(cx + r * 0.16 * sx, cy + r * 0.58, r * 0.4 * sx, r * 0.17, FLUFF_S)
    ellipse(cx + r * 0.1 * sx, cy + r * 0.44, r * 0.42 * sx, r * 0.18, FLUFF)


def tear(cx, cy, w, h, seed=0):
    """Irregular ripped slit in fabric, stuffing bulging out of it."""
    # jagged lens-shaped hole, deliberately lopsided
    top = [(-1.0, -0.28), (-0.7, -0.62), (-0.44, -0.2), (-0.16, -0.82),
           (0.14, -0.34), (0.42, -0.7), (0.68, -0.26), (1.0, 0.34)]
    bot = [(0.7, 0.62), (0.38, 0.3), (0.1, 0.78), (-0.22, 0.36),
           (-0.52, 0.72), (-0.8, 0.4)]
    if seed % 2:  # flip some tears so they don't all match
        top = [(-x, y) for x, y in reversed(top)]
        bot = [(-x, y) for x, y in reversed(bot)]
    poly([(cx + x * w, cy + y * h) for x, y in top + bot], INK)
    # shadowed inner lining first, so the hole is not a flat white diamond
    poly([(cx + x * w * 0.88, cy + y * h * 0.82) for x, y in top + bot],
         FLUFF_S)
    ellipse(cx - w * 0.3, cy - h * 0.12, w * 0.38, h * 0.34, FLUFF)
    ellipse(cx + w * 0.22, cy + h * 0.16, w * 0.44, h * 0.36, FLUFF)
    ellipse(cx + w * 0.48, cy - h * 0.18, w * 0.24, h * 0.24, FLUFF)
    # two long torn fabric flaps hanging OUT of the rip, ink-outlined,
    # clearly darker than the cushion so they read as ripped upholstery
    for flap in [([(cx - w * 0.62, cy - h * 0.34), (cx - w * 0.08, cy - h * 0.6),
                   (cx - w * 0.3, cy + h * 0.95), (cx - w * 0.52, cy + h * 0.55)]),
                 ([(cx + w * 0.16, cy - h * 0.58), (cx + w * 0.66, cy - h * 0.24),
                   (cx + w * 0.52, cy + h * 0.62), (cx + w * 0.3, cy + h * 1.02)])]:
        poly([(x + (6 if x > cx else -6), y + 5) for x, y in flap], INK)
        # pale underside of the upholstery: contrasts with both the teal
        # cushion and the white stuffing, so the flap actually reads
        poly(flap, (150, 205, 195))
        line(flap[0][0], flap[0][1], flap[1][0], flap[1][1], 5, TEAL_D)


def sofa():
    ellipse(512, 856, 460, 54, (150, 96, 64))          # ground shadow
    # backrest, wide and tall enough to frame the dog
    rrect(64, 268, 960, 700, 60, INK)
    rrect(72, 276, 952, 692, 54, TEAL_D)
    rrect(88, 262, 936, 344, 40, INK)                 # top bolster roll
    rrect(96, 270, 928, 336, 34, TEAL)
    line(120, 322, 904, 322, 6, TEAL_D)                # bolster piping
    rrect(104, 330, 496, 632, 44, TEAL)                # left back cushion
    rrect(528, 330, 920, 632, 44, TEAL)                # right back cushion
    for bx in (176, 300, 724, 848):                    # tufting buttons
        for by in (392, 500):
            ellipse(bx, by, 11, 11, TEAL_D)
            ellipse(bx - 3, by - 3, 4, 4, TEAL_L)
    # rips in the back cushions, clear of the dog's head and ears
    tear(196, 452, 94, 68, seed=1)
    puff(188, 446, 34)
    puff(226, 502, 22)                 # stuffing spilling down the cushion
    tear(828, 452, 94, 68, seed=4)
    puff(836, 446, 34)
    puff(798, 502, 22)
    # seat base + seat cushions
    rrect(150, 632, 874, 828, 40, INK)
    rrect(158, 640, 866, 820, 34, TEAL_D)
    rrect(178, 648, 498, 760, 30, TEAL)
    rrect(526, 648, 846, 760, 30, TEAL)
    tear(262, 712, 80, 38, seed=3)                     # seat rips
    tear(762, 712, 80, 38, seed=6)
    # armrests: boxy upholstered arms, flat top pad, piping seam
    for x0, x1 in [(44, 244), (780, 980)]:
        rrect(x0, 496, x1, 836, 44, INK)
        rrect(x0 + 8, 504, x1 - 8, 828, 38, TEAL_D)
        rrect(x0 + 2, 488, x1 - 2, 566, 36, INK)       # top pad
        rrect(x0 + 10, 496, x1 - 10, 558, 30, TEAL)
        line(x0 + 22, 552, x1 - 22, 552, 6, TEAL_D)    # pad piping
        rrect(x0 + 30, 596, x1 - 30, 796, 26, TEAL)   # front panel
        line(x0 + 30, 626, x1 - 30, 626, 5, TEAL_D)
    tear(880, 700, 70, 56, seed=5)                     # right arm shredded
    puff(874, 694, 28)
    puff(902, 744, 18)
    tear(144, 712, 64, 52, seed=8)
    puff(138, 706, 25)
    puff(118, 752, 16)
    # stubby wooden legs
    for lx in (110, 880):
        rect(lx, 828, lx + 36, 878, INK)
        rect(lx + 5, 828, lx + 31, 878, (120, 76, 44))



def fluff_pile_back():
    """Stuffing mound the dog is enthroned on (behind its paws)."""
    for cx, cy, r in [(238, 842, 72), (376, 868, 88), (512, 852, 98),
                      (648, 868, 88), (786, 842, 72), (306, 798, 56),
                      (718, 798, 56), (512, 810, 78)]:
        puff(cx, cy, r, sx=1.35)


def dog():
    cx = 512
    # feathery tail curled along the floor to the right, tip in the fluff
    arc(cx + 168, 786, 168, 72, -52, 66, 58, INK)
    arc(cx + 168, 786, 168, 72, -52, 66, 44, GOLD)
    poly([(770, 824), (852, 852), (788, 872), (838, 900), (748, 884),
          (706, 846)], CREAM)                          # tail feathering
    # haunches
    for sgn in (-1, 1):
        ellipse(cx + sgn * 172, 738, 104, 132, INK)
        ellipse(cx + sgn * 172, 738, 96, 124, GOLD)
        arc(cx + sgn * 196, 700, 62, 92, -60 if sgn > 0 else 150,
            70 if sgn > 0 else 280, 10, GOLD_D)        # haunch shading
    # body, sitting bolt upright
    ellipse(cx, 618, 188, 240, INK)
    ellipse(cx, 618, 180, 232, GOLD)
    # front legs: tapered, shoulders tucked under the chest fur,
    # straight and parallel -- extremely proper
    for lx in (cx - 56, cx + 56):
        poly([(lx - 42, 596), (lx + 42, 596), (lx + 30, 848),
              (lx - 30, 848)], INK)
        poly([(lx - 34, 596), (lx + 34, 596), (lx + 23, 848),
              (lx - 23, 848)], GOLD)
        # paw itself is drawn later, on top of the fluff pile
        # (front_paws_on_fluff), so it is not buried by the foreground
    # cream chest with a zigzag feathered edge, over the leg tops
    chest = [(cx - 88, 500), (cx + 88, 500), (cx + 98, 606),
             (cx + 56, 580), (cx + 64, 648), (cx + 28, 618),
             (cx + 30, 676), (cx, 640), (cx - 30, 676), (cx - 28, 618),
             (cx - 64, 648), (cx - 56, 580), (cx - 98, 606)]
    poly(chest, CREAM)
    ellipse(cx, 568, 88, 92, CREAM)
    # hind paws stay tucked under the haunches/fluff: only the planted
    # front pair shows, so the paws never read as a row of identical rolls
    # red collar + gold tag: a respectable household dog
    arc(cx, 478, 128, 66, 18, 162, 30, INK)
    arc(cx, 478, 128, 66, 18, 162, 20, RED)
    ellipse(cx, 552, 24, 24, INK)
    ellipse(cx, 552, 18, 18, MUSTARD)
    ellipse(cx - 5, 546, 6, 6, (255, 226, 140))

    # floppy retriever ears, darker gold, hanging long
    for sgn in (-1, 1):
        ex = cx + sgn * 168
        ellipse(ex, 392, 80, 158, INK)
        ellipse(ex, 392, 71, 149, GOLD_D)
        ellipse(ex - sgn * 8, 420, 44, 108, (222, 152, 56))
        # wavy feathered ear tips
        poly([(ex - 58, 500), (ex - 30, 556), (ex - 6, 508), (ex + 18, 562),
              (ex + 40, 506), (ex + 62, 540), (ex + 58, 478), (ex - 54, 478)],
             GOLD_D)
    # head, chin up
    ellipse(cx, 356, 190, 172, INK)
    ellipse(cx, 356, 182, 164, GOLD_L)
    # forehead tuft
    poly([(cx - 70, 224), (cx - 40, 186), (cx - 12, 214), (cx + 18, 182),
          (cx + 42, 212), (cx + 70, 194), (cx + 84, 232), (cx - 84, 236)],
         GOLD)
    ellipse(cx - 140, 438, 36, 21, PINK)               # blush
    ellipse(cx + 140, 438, 36, 21, PINK)
    # broad cream muzzle
    ellipse(cx, 448, 110, 76, INK)
    ellipse(cx, 448, 102, 68, CREAM)
    ellipse(cx, 418, 40, 28, INK)                      # nose
    ellipse(cx - 13, 408, 13, 8, (150, 116, 96))
    line(cx, 444, cx, 466, 8, INK)
    # the smirk, now unmistakable: short and flat on the left, long and
    # curling high into the right cheek, with a cheek crease at its end
    arc(cx - 30, 466, 32, 18, 35, 115, 9, INK)
    arc(cx + 44, 452, 50, 34, -12, 128, 12, INK)
    arc(cx + 88, 438, 20, 30, -55, 55, 8, GOLD_D)      # smug cheek crease
    ellipse(cx + 92, 462, 7, 7, INK)                   # smirk dimple dot
    # half-lidded smug eyes: white almond, pupil slid hard sideways away
    # from the evidence, heavy slanted lid, brows at unequal heights
    for sgn in (-1, 1):
        ex = cx + sgn * 80
        ellipse(ex, 350, 37, 31, INK)
        ellipse(ex + 3, 354, 31, 24, FLUFF)            # sclera crescent
        ellipse(ex - 16, 356, 16, 19, (52, 32, 22))    # pupil slid sideways
        ellipse(ex - 22, 347, 7, 7, FLUFF)             # highlight
        # heavy upper lid pressed down and slanted: pure unbothered
        drop = 10 if sgn < 0 else 0                   # one lid much heavier
        poly([(ex - 42, 326), (ex + 42, 320), (ex + 40, 342 + drop),
              (ex + 4, 334 + drop), (ex - 40, 346 + drop)], GOLD_L)
        arc(ex, 342 + drop // 2, 41, 27, 182, 358, 12, INK)   # lid line
        if sgn < 0:                                    # low, flat brow
            arc(ex, 306, 42, 20, 200, 332, 10, GOLD_D)
        else:                                          # brow cocked high
            arc(ex, 288, 44, 26, 198, 338, 11, GOLD_D)
    # evidence stuck to the suspect: fluff wig + ear puff; the cheek puff
    # moved down onto the ear tip so it no longer hides the smirk/blush
    puff(cx + 96, 206, 52)
    puff(cx - 172, 322, 27)
    puff(cx + 182, 508, 28)


def foreground():
    # torn cushion-cover scraps draped on the pile, stitching still on them
    poly([(196, 856), (344, 826), (388, 892), (300, 936), (212, 918)], INK)
    poly([(208, 858), (340, 836), (374, 888), (298, 924), (224, 908)], TEAL)
    for i in range(5):
        line(240 + i * 26, 868 - i * 4, 254 + i * 26, 862 - i * 4, 5, CREAM)
    puff(382, 876, 32)
    poly([(680, 830), (824, 862), (796, 926), (664, 910), (640, 864)], INK)
    poly([(686, 842), (810, 868), (788, 914), (672, 900), (654, 866)], TEAL_L)
    for i in range(5):
        line(684 + i * 26, 876 + i * 3, 698 + i * 26, 878 + i * 3, 5, CREAM)
    puff(644, 874, 30)
    # front row of stuffing, deliberately irregular in size/height so it
    # reads as a torn-out pile, not a row of identical clouds
    for cx, cy, r, sx in [(188, 950, 58, 1.35), (512, 968, 50, 1.45),
                          (836, 948, 56, 1.3), (356, 984, 42, 1.5),
                          (668, 986, 40, 1.5), (512, 922, 30, 1.4)]:
        puff(cx, cy, r, sx=sx)
    # small wisps still drifting near the wreckage -- kept tiny and close
    # to the sofa so they read as airborne stuffing, not clouds in a sky
    for cx, cy, r in [(150, 238, 17), (874, 230, 19), (262, 176, 13),
                      (768, 168, 14), (96, 372, 14), (930, 362, 15)]:
        puff(cx, cy, r, sx=1.55)



def front_paws_on_fluff():
    """Front legs come down IN FRONT of the pile and the paws plant
    proudly on top of the stuffing -- enthroned, not buried in it."""
    for lx in (456, 568):
        poly([(lx - 30, 812), (lx + 30, 812), (lx + 36, 884),
              (lx - 36, 884)], INK)
        poly([(lx - 22, 812), (lx + 22, 812), (lx + 28, 884),
              (lx - 28, 884)], GOLD)
        ellipse(lx, 894, 56, 35, INK)
        ellipse(lx, 894, 48, 28, CREAM)
        # short toe separations at the front edge only -- full-height
        # lines turned the paws into barcoded ovals
        for dx in (-18, 0, 18):
            line(lx + dx, 904, lx + dx, 918, 6, GOLD_D)


def scene():
    rect(0, 0, 1024, 1024, WALL)
    rect(0, 792, 1024, 1024, FLOOR)
    rect(0, 782, 1024, 794, WALL_D)
    for fx in range(0, 1024, 128):                     # floorboards
        line(fx, 794, fx - 40, 1024, 5, (172, 110, 72))
    ellipse(512, 922, 452, 118, RUG_D)
    ellipse(512, 916, 438, 108, RUG)
    arc(512, 916, 380, 86, 0, 360, 7, (226, 138, 104))
    sofa()
    fluff_pile_back()
    dog()
    foreground()
    front_paws_on_fluff()


def downscale():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            i = (y * 1024 + x) * 3
            for k in range(3):
                s = 0
                for dy in range(S):
                    row = ((y * S + dy) * W + x * S) * 3 + k
                    for dx in range(S):
                        s += buf[row + dx * 3]
                out[i + k] = s // (S * S)
    return bytes(out)


def write_png(path, raw):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    scan = b"".join(b"\x00" + raw[y * 3072:(y + 1) * 3072]
                    for y in range(1024))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(scan, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    raw = downscale()
    if os.path.isdir("/output"):
        target = "/output/entry.png"
    else:
        os.makedirs("output", exist_ok=True)
        target = os.path.join("output", "entry.png")
    size = write_png(target, raw)
    print(f"wrote {target}: 1024x1024 PNG, {size} bytes")


if __name__ == "__main__":
    main()
