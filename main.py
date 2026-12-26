#!/usr/bin/env python3
"""Wordless Standoff: a robot vacuum duels one stubborn sock at high noon.

Pure-stdlib programmatic cartoon. Draws at 2x and downsamples to a
1024x1024 PNG at /output/entry.png. No text anywhere in the picture.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)

INK = (43, 26, 18)


def _set(x, y, c, a=255):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if a >= 255:
            buf[i], buf[i + 1], buf[i + 2] = c
        else:
            t = a / 255.0
            buf[i] = int(buf[i] * (1 - t) + c[0] * t)
            buf[i + 1] = int(buf[i + 1] * (1 - t) + c[1] * t)
            buf[i + 2] = int(buf[i + 2] * (1 - t) + c[2] * t)


def span(y, x0, x1, c, a=255):
    y0 = int(round(y * SS))
    x0 = max(0, int(round(x0 * SS)))
    x1 = min(CW - 1, int(round(x1 * SS)))
    if x1 < x0:
        return
    for y in range(y0, y0 + SS):
        if not (0 <= y < CH):
            continue
        if a >= 255:
            row = bytes(c) * (x1 - x0 + 1)
            i = (y * CW + x0) * 3
            buf[i:i + len(row)] = row
        else:
            for x in range(x0, x1 + 1):
                _set(x, y, c, a)


def rect(x0, y0, x1, y1, c, a=255):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, c, a)


def ellipse(cx, cy, rx, ry, c, a=255):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(yy, cx - dx, cx + dx, c, a)


def circle(cx, cy, r, c, a=255):
    ellipse(cx, cy, r, r, c, a)


def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i], xs[i + 1], c, a)


def line(x0, y0, x1, y1, w, c, a=255):
    dist = max(abs(x1 - x0), abs(y1 - y0), 1)
    steps = int(dist * 2) + 1
    r = w / 2.0
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, c, a)


def polyline(pts, w, c, a=255, close=False):
    seq = list(pts) + ([pts[0]] if close else [])
    for i in range(len(seq) - 1):
        line(seq[i][0], seq[i][1], seq[i + 1][0], seq[i + 1][1], w, c, a)


def ellipse_outline(cx, cy, rx, ry, w, c, a=255, a0=0.0, a1=2 * math.pi):
    steps = max(24, int(max(rx, ry) * abs(a1 - a0)))
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
            cy + ry * math.sin(a0 + (a1 - a0) * i / steps)) for i in range(steps + 1)]
    polyline(pts, w, c, a)


def star(cx, cy, r, c, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        ang = rot + i * math.pi / 5
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    poly(pts, c)
    polyline(pts, 4, INK, close=True)


def dust_puff(cx, cy, s, a=150):
    for dx, dy, r in [(-38, 6, 26), (-12, -8, 34), (18, -4, 30), (42, 8, 22), (0, 12, 30)]:
        circle(cx + dx * s, cy + dy * s, r * s, (238, 220, 190), a)


def sweat(cx, cy, s, flip=1):
    pts = [(cx, cy - 26 * s), (cx + 13 * s * flip, cy + 8 * s),
           (cx + 6 * s * flip, cy + 22 * s), (cx - 8 * s * flip, cy + 22 * s),
           (cx - 13 * s * flip, cy + 6 * s)]
    poly(pts, (120, 205, 240))
    polyline(pts, 4, (40, 110, 160), close=True)
    circle(cx - 3 * s * flip, cy + 8 * s, 4 * s, (230, 250, 255))


def draw():
    # ---- wall (warm gradient) ----
    for y in range(0, 585):
        t = y / 585.0
        c = (int(250 - 34 * t), int(224 - 42 * t), int(178 - 48 * t))
        span(y, 0, 1023, c)
    # faint wallpaper diamonds
    for gy in range(40, 560, 86):
        for gx in range(46, 1024, 86):
            if 360 < gx < 670 and gy < 400:
                continue
            poly([(gx, gy - 13), (gx + 13, gy), (gx, gy + 13), (gx - 13, gy)],
                 (232, 196, 150), 90)

    # ---- window with high-noon sun ----
    rect(382, 62, 642, 382, (122, 78, 46))
    rect(398, 78, 626, 366, (168, 222, 245))
    for i in range(12):  # sun rays
        ang = i * math.pi / 6
        line(512 + 62 * math.cos(ang), 185 + 62 * math.sin(ang),
             512 + 92 * math.cos(ang), 185 + 92 * math.sin(ang), 9, (255, 190, 60))
    circle(512, 185, 58, (255, 205, 66))
    circle(512, 185, 46, (255, 224, 110))
    ellipse(452, 300, 62, 20, (255, 255, 255), 220)
    ellipse(575, 322, 54, 17, (255, 255, 255), 220)
    rect(504, 78, 520, 366, (122, 78, 46))
    rect(398, 214, 626, 228, (122, 78, 46))
    # curtains
    for side, x0 in ((-1, 382), (1, 642)):
        pts = [(x0, 58), (x0 - side * 74, 58), (x0 - side * 52, 210),
               (x0 - side * 66, 392), (x0, 392)]
        poly(pts, (178, 62, 58))
        for k in range(3):
            line(x0 - side * (16 + 18 * k), 70, x0 - side * (12 + 16 * k), 380,
                 6, (140, 42, 40))
    rect(360, 44, 664, 66, (96, 58, 34))
    circle(356, 55, 14, (96, 58, 34))
    circle(668, 55, 14, (96, 58, 34))

    # ---- wall clock striking twelve (high noon, wordless) ----
    circle(168, 196, 74, (122, 78, 46))
    circle(168, 196, 62, (252, 248, 236))
    ellipse_outline(168, 196, 74, 74, 6, INK)
    for i in range(12):
        ang = i * math.pi / 6
        r0 = 48 if i % 3 == 0 else 53
        line(168 + r0 * math.cos(ang), 196 + r0 * math.sin(ang),
             168 + 58 * math.cos(ang), 196 + 58 * math.sin(ang),
             6 if i % 3 == 0 else 4, INK)
    line(168, 196, 168, 146, 9, INK)   # minute hand straight up
    line(168, 196, 164, 158, 12, (196, 52, 52))  # hour hand on twelve too
    circle(168, 196, 8, INK)

    # ---- wanted-style poster: sock silhouette only, no words ----
    poly([(792, 120), (940, 112), (948, 300), (800, 308)], (244, 226, 188))
    polyline([(792, 120), (940, 112), (948, 300), (800, 308)], 6, (122, 78, 46),
             close=True)
    mini = [(846, 158), (892, 158), (890, 226), (900, 252), (884, 266),
            (838, 266), (820, 254), (828, 234), (844, 228)]
    poly(mini, (70, 48, 38))
    rect(824, 282, 922, 290, (150, 116, 80))
    rect(844, 296, 902, 302, (150, 116, 80))

    # ---- sofa behind (living room) ----
    rect(28, 452, 330, 612, (64, 128, 128))
    rect(694, 452, 996, 612, (64, 128, 128))
    for x0 in (28, 694):
        rect(x0 + 18, 470, x0 + 140, 560, (82, 152, 148))
        rect(x0 + 158, 470, x0 + 284, 560, (82, 152, 148))
        ellipse(x0 + 26, 545, 30, 62, (50, 108, 108))
        ellipse(x0 + 276, 545, 30, 62, (50, 108, 108))
    rect(70, 492, 150, 556, (240, 178, 84))   # cushion
    rect(874, 492, 954, 556, (222, 110, 92))  # cushion

    # ---- floor ----
    for y in range(585, 1024):
        t = (y - 585) / 439.0
        c = (int(176 - 40 * t), int(120 - 30 * t), int(74 - 18 * t))
        span(y, 0, 1023, c)
    for i, y in enumerate(range(625, 1024, 58)):
        line(0, y, 1023, y + 14, 4, (128, 84, 48), 160)
        for x in range((i % 3) * 180 + 60, 1024, 340):
            line(x, y, x - 18, y + 56, 4, (128, 84, 48), 140)

    # ---- rug ----
    rug = [(128, 598), (896, 598), (982, 968), (42, 968)]
    poly(rug, (166, 52, 52))
    poly([(158, 622), (866, 622), (940, 940), (84, 940)], (196, 74, 62))
    poly([(196, 652), (828, 652), (892, 908), (132, 908)], (226, 178, 118))
    poly([(228, 678), (796, 678), (848, 884), (176, 884)], (172, 60, 56))
    for gy, s in ((716, 0.8), (782, 1.0), (850, 1.2)):
        for gx in range(300, 760, 92):
            poly([(gx, gy - 20 * s), (gx + 26 * s, gy), (gx, gy + 20 * s),
                  (gx - 26 * s, gy)], (240, 205, 140), 200)
            circle(gx, gy, 6 * s, (64, 128, 128))
    polyline(rug, 7, INK, close=True)
    # rug fringe
    for x in range(70, 970, 34):
        line(x, 968, x - 6, 992, 5, (240, 220, 180))

    # noon light shaft from window onto rug
    poly([(410, 380), (614, 380), (760, 880), (300, 880)], (255, 232, 150), 52)

    # long duel shadows
    poly([(180, 792), (430, 792), (640, 900), (330, 918)], (70, 30, 26), 105)
    poly([(640, 782), (850, 782), (760, 912), (470, 900)], (70, 30, 26), 105)

    # ================= ROBOT VACUUM (left, outlaw) =================
    vx, vy = 292, 706
    ellipse(vx, vy + 88, 196, 34, (60, 26, 22), 120)          # contact shadow
    # spinning side brush, left (dust flying)
    for ang in (2.6, 2.95, 3.3, 3.65):
        line(vx - 150, vy + 62, vx - 150 + 78 * math.cos(ang),
             vy + 62 + 46 * math.sin(ang), 9, (240, 190, 70))
    ellipse_outline(vx - 176, vy + 66, 58, 26, 5, (255, 240, 200), 150,
                    math.pi * 0.7, math.pi * 1.75)
    # body: thick disc
    ellipse(vx, vy + 44, 192, 102, (38, 84, 92))
    rect(vx - 192, vy, vx + 192, vy + 44, (38, 84, 92))
    ellipse(vx, vy, 192, 102, (52, 116, 124))
    ellipse(vx, vy - 6, 176, 90, (238, 246, 240))
    ellipse(vx, vy - 10, 150, 74, (250, 252, 248))
    ellipse_outline(vx, vy, 192, 102, 8, INK)
    ellipse_outline(vx, vy + 44, 192, 102, 8, INK, 255, 0.05, math.pi - 0.05)
    line(vx - 192, vy + 2, vx - 192, vy + 42, 8, INK)
    line(vx + 192, vy + 2, vx + 192, vy + 42, 8, INK)
    # front bumper + sensor strip facing the sock
    ellipse_outline(vx + 26, vy + 26, 164, 82, 16, (30, 60, 70), 255,
                    -0.62, 0.78)
    for k in range(5):
        ang = -0.45 + k * 0.26
        circle(vx + 26 + 164 * math.cos(ang), vy + 26 + 82 * math.sin(ang),
               7, (255, 120, 90))
    # top panel details
    ellipse_outline(vx - 40, vy - 16, 108, 52, 5, (170, 196, 196))
    circle(vx + 96, vy - 52, 13, (52, 116, 124))
    circle(vx + 96, vy - 52, 6, (140, 230, 190))
    circle(vx + 58, vy - 66, 9, (200, 214, 214))
    # lidar turret wearing a cowboy hat
    ellipse(vx - 92, vy - 62, 52, 30, (52, 116, 124))
    rect(vx - 144, vy - 92, vx - 40, vy - 62, (52, 116, 124))
    ellipse(vx - 92, vy - 92, 52, 28, (70, 140, 148))
    ellipse_outline(vx - 92, vy - 92, 52, 28, 6, INK)
    circle(vx - 92, vy - 92, 15, (30, 60, 70))
    circle(vx - 92, vy - 92, 7, (255, 120, 90))
    # hat, tilted low like a gunslinger (crown first, brim over its base)
    poly([(vx - 140, vy - 116), (vx - 132, vy - 186), (vx - 104, vy - 202),
          (vx - 88, vy - 184), (vx - 66, vy - 204), (vx - 40, vy - 188),
          (vx - 36, vy - 116)], (168, 112, 62))
    polyline([(vx - 140, vy - 116), (vx - 132, vy - 186), (vx - 104, vy - 202),
              (vx - 88, vy - 184), (vx - 66, vy - 204), (vx - 40, vy - 188),
              (vx - 36, vy - 116)], 6, INK)
    poly([(vx - 138, vy - 140), (vx - 38, vy - 140), (vx - 36, vy - 118),
          (vx - 140, vy - 118)], (110, 52, 44))
    ellipse(vx - 88, vy - 112, 104, 27, (146, 96, 52))
    ellipse(vx - 88, vy - 116, 104, 24, (178, 122, 68))
    ellipse_outline(vx - 88, vy - 114, 104, 26, 6, INK)
    # angry narrowed eyes on the top face, glaring right
    for ex, ey in ((vx + 38, vy - 34), (vx + 104, vy - 22)):
        ellipse(ex, ey, 26, 17, (255, 255, 255))
        ellipse_outline(ex, ey, 26, 17, 5, INK)
        circle(ex + 12, ey + 1, 9, INK)
        circle(ex + 15, ey - 3, 3, (255, 255, 255))
    line(vx + 8, vy - 62, vx + 62, vy - 44, 11, INK)      # brow L
    line(vx + 76, vy - 52, vx + 130, vy - 38, 11, INK)    # brow R
    # gritted vent mouth
    for k in range(4):
        line(vx + 52 + k * 16, vy + 22, vx + 52 + k * 16, vy + 38, 6, INK)
    line(vx + 44, vy + 30, vx + 108, vy + 30, 6, INK)
    # gunslinger brush-hand hovering at its side, fingers twitching
    hx, hy = vx + 196, vy + 58
    circle(hx, hy, 24, (52, 116, 124))
    ellipse_outline(hx, hy, 24, 24, 6, INK)
    for dx, dy in ((58, -34), (70, -8), (68, 20), (52, 44), (28, 58)):
        line(hx + 10, hy + 6, hx + dx, hy + dy, 13, (240, 190, 70))
        line(hx + 10, hy + 6, hx + dx, hy + dy, 5, (196, 140, 40))
        circle(hx + dx, hy + dy, 8, (240, 190, 70))
    for r in (52, 74):  # twitch arcs
        ellipse_outline(hx + 30, hy + 4, r, r * 0.8, 5, (255, 240, 200), 170,
                        -0.7, 0.7)
    sweat(vx - 196, vy - 66, 0.9, -1)

    # ================= THE SOCK (right, sheriff) =================
    # silhouette: upright leg, heel, toe pointing left at the vacuum
    sock = [(730, 396), (838, 396), (834, 588), (850, 664), (846, 740),
            (800, 776), (676, 776), (612, 762), (590, 718), (606, 674),
            (664, 652), (706, 640), (724, 596), (726, 500)]
    ellipse(736, 790, 152, 26, (60, 26, 22), 120)
    poly(sock, (252, 246, 230))
    # knit shading on the right edge
    poly([(802, 396), (838, 396), (834, 588), (850, 664), (846, 740),
          (800, 776), (794, 700), (798, 552)], (234, 222, 198))
    # cuff stripes (classic athletic sock)
    rect(730, 396, 838, 424, (196, 52, 52))
    rect(730, 434, 837, 452, (250, 244, 228))
    rect(730, 462, 836, 488, (52, 116, 140))
    # toe + heel patches
    ellipse(630, 718, 42, 42, (196, 52, 52))
    ellipse(826, 716, 30, 44, (52, 116, 140))
    # sole line so the foot reads as a foot
    polyline([(612, 752), (676, 764), (800, 764), (842, 736)], 6, INK)
    polyline(sock, 8, INK, close=True)
    # bandana knot at the cuff corner
    circle(848, 420, 17, (196, 52, 52))
    poly([(848, 430), (884, 478), (852, 486)], (196, 52, 52))
    poly([(848, 430), (872, 492), (838, 478)], (172, 42, 42))
    # sheriff star pinned low on its chest, clear of the mouth
    star(800, 656, 27, (255, 198, 64))
    # face: stubborn glare to the left
    for ex, ey in ((748, 536), (806, 536)):
        ellipse(ex, ey, 21, 24, (255, 255, 255))
        ellipse_outline(ex, ey, 21, 24, 5, INK)
        circle(ex - 9, ey + 2, 9, INK)
        circle(ex - 12, ey - 2, 3, (255, 255, 255))
    line(724, 500, 768, 518, 11, INK)
    line(830, 500, 788, 518, 11, INK)
    # gritted zigzag mouth
    pts = [(750 + k * 11, 584 + (7 if k % 2 else -7)) for k in range(6)]
    polyline(pts, 6, INK)
    # yarn arm akimbo (right), other hand hovering gunslinger-style (left)
    polyline([(842, 574), (902, 626), (866, 682)], 15, (250, 244, 228))
    polyline([(842, 574), (902, 626), (866, 682)], 6, INK)
    circle(864, 686, 15, (250, 244, 228))
    ellipse_outline(864, 686, 15, 15, 5, INK)
    polyline([(728, 576), (662, 592), (640, 624)], 15, (250, 244, 228))
    polyline([(728, 576), (662, 592), (640, 624)], 6, INK)
    for dx, dy in ((-30, 20), (-12, 32), (8, 34), (24, 24)):
        line(640, 626, 640 + dx, 626 + dy, 9, (250, 244, 228))
        line(640, 626, 640 + dx, 626 + dy, 4, INK)
    sweat(692, 452, 1.0, -1)
    sweat(876, 486, 0.85, 1)
    # trembling-but-standing marks
    for x0, y0 in ((688, 640), (884, 640)):
        polyline([(x0, y0), (x0 + 12, y0 + 26), (x0, y0 + 52)], 5,
                 (255, 240, 200), 190)

    # ---- tumbleweed dust-bunny rolling between them ----
    tx, ty = 540, 856
    ellipse(tx, ty + 44, 62, 14, (60, 26, 22), 110)
    for i in range(26):
        ang = i * 2.39996
        r = 14 + (i % 5) * 9
        ellipse_outline(tx + 22 * math.cos(ang * 3), ty + 16 * math.sin(ang * 2),
                        r, r * 0.72, 4, (150, 116, 76), 210,
                        ang, ang + 2.4)
    for k in range(3):  # motion streaks
        line(tx - 118, ty - 18 + k * 26, tx - 70, ty - 18 + k * 26, 6,
             (255, 240, 200), 170)
    dust_puff(150, 822, 1.0)
    dust_puff(452, 852, 0.8)
    dust_puff(884, 818, 0.9)
    dust_puff(640, 872, 0.7, 110)

    # ---- lightning crackle where the glares meet ----
    bolt = [(578, 492), (548, 552), (572, 552), (540, 618), (596, 540),
            (570, 540), (602, 492)]
    poly(bolt, (255, 214, 74))
    polyline(bolt, 5, INK, close=True)
    for ang in (0.3, 1.1, 2.4, 3.6, 4.7, 5.7):
        line(570 + 58 * math.cos(ang), 552 + 58 * math.sin(ang),
             570 + 78 * math.cos(ang), 552 + 78 * math.sin(ang), 6, (255, 190, 60))


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            o = (y * W + x) * 3
            n = SS * SS
            out[o], out[o + 1], out[o + 2] = r // n, g // n, b // n
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    pixels = downsample()
    try:
        os.makedirs("/output", exist_ok=True)
        write_png("/output/entry.png", pixels)
    except OSError:
        write_png(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "entry.png"), pixels)


if __name__ == "__main__":
    main()
