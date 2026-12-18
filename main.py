#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Pure-standard-library rasterizer. Draws a frantic little alarm clock
shouting through a megaphone into the ear of an enormous, blissfully
asleep orange cat (who has folded that ear shut), at 2x supersampling,
then downsamples and writes a 1024x1024 PNG. No text anywhere.
"""
import math
import os
import struct
import zlib

W = 1024
SS = 2
S = W * SS
buf = bytearray(S * S * 3)


def C(hexs):
    return (int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16))


INK = C("#3a2418")        # warm dark-brown outline
WALL_TOP = C("#ffd9a8")
WALL_BOT = C("#ffb98a")
FLOOR = C("#b06a3b")
FLOOR_D = C("#96552c")
RUG = C("#1f7a8c")
RUG_D = C("#16616f")
RUG_RING = C("#f4d35e")
CAT = C("#f59b23")
CAT_D = C("#d97a10")
CAT_L = C("#ffb84d")
CREAM = C("#fff1d6")
PINK = C("#ff8fab")
PINK_D = C("#e56b8c")
RED = C("#e63946")
RED_D = C("#b91f30")
GOLD = C("#ffc53d")
GOLD_D = C("#e09f1f")
FACE = C("#fff8e7")
TEAL = C("#2a9d8f")
WHITE = C("#ffffff")
SKY = C("#aee7ff")
SUN = C("#ffd60a")
SWEAT = C("#4cc9f0")


def span(y, x0, x1, col):
    if y < 0 or y >= S:
        return
    x0 = max(0, int(x0))
    x1 = min(S - 1, int(x1))
    if x1 < x0:
        return
    i = (y * S + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def blend_px(x, y, col, a):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        buf[i] = int(buf[i] * (1 - a) + col[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + col[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + col[2] * a)


def ellipse(cx, cy, rx, ry, col, alpha=1.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        if alpha >= 1.0:
            span(y, cx - dx, cx + dx, col)
        else:
            for x in range(int(cx - dx), int(cx + dx) + 1):
                blend_px(x, y, col, alpha)


def ellipse_o(cx, cy, rx, ry, col, ow=7, outline=INK):
    ellipse(cx, cy, rx + ow, ry + ow, outline)
    ellipse(cx, cy, rx, ry, col)


def poly(points, col):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], col)


def capsule(x1, y1, x2, y2, w, col, alpha=1.0):
    x1, y1, x2, y2, r = x1 * SS, y1 * SS, x2 * SS, y2 * SS, w * SS / 2
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy or 1
    for y in range(int(min(y1, y2) - r), int(max(y1, y2) + r) + 1):
        for x in range(int(min(x1, x2) - r), int(max(x1, x2) + r) + 1):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / L2))
            px, py = x1 + t * dx - x, y1 + t * dy - y
            if px * px + py * py <= r * r:
                if alpha >= 1.0:
                    if 0 <= x < S and 0 <= y < S:
                        i = (y * S + x) * 3
                        buf[i:i + 3] = bytes(col)
                else:
                    blend_px(x, y, col, alpha)


def polyline(points, w, col, alpha=1.0):
    for i in range(len(points) - 1):
        capsule(points[i][0], points[i][1], points[i + 1][0],
                points[i + 1][1], w, col, alpha)


def poly_o(points, col, ow=7, outline=INK):
    poly(points, col)
    polyline(points + [points[0]], ow * 2, outline)


def arc(cx, cy, rx, ry, a1, a2, w, col, alpha=1.0):
    steps = max(8, int(abs(a2 - a1) / 6))
    pts = []
    for i in range(steps + 1):
        a = math.radians(a1 + (a2 - a1) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, w, col, alpha)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS)):
        span(y, x0 * SS, x1 * SS - 1, col)


def drop(cx, cy, r, col, alpha=1.0):
    """Teardrop: circle with a pointy top."""
    ellipse(cx, cy + r * 0.25, r * 0.72, r * 0.8, col, alpha)
    poly([(cx - r * 0.62, cy + r * 0.1), (cx + r * 0.62, cy + r * 0.1),
          (cx, cy - r * 1.15)], col) if alpha >= 1 else None
    if alpha < 1:
        ellipse(cx, cy - r * 0.5, r * 0.4, r * 0.65, col, alpha)


def draw():
    # ---- room: dawn wall gradient + wooden floor ----
    for y in range(0, 760 * SS):
        t = y / (760 * SS)
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        span(y, 0, S - 1, col)
    rect(0, 760, W, W, FLOOR)
    for i, yy in enumerate(range(800, 1024, 56)):
        capsule(0, yy, W, yy, 5, FLOOR_D)
    for xx in (140, 420, 700, 920):
        capsule(xx, 760, xx - 60, 1024, 5, FLOOR_D)
    capsule(0, 760, W, 760, 8, INK)

    # ---- round window, sun just up, top right ----
    ellipse_o(858, 168, 118, 118, SKY, 10)
    ellipse(858, 205, 52, 52, SUN)
    ellipse(800, 128, 42, 20, WHITE)
    ellipse(838, 118, 34, 17, WHITE)
    capsule(858, 52, 858, 284, 10, INK)
    capsule(742, 168, 974, 168, 10, INK)
    # sun rays peeking
    for ang in (200, 240, 300, 340):
        a = math.radians(ang)
        capsule(858 + 66 * math.cos(a), 205 + 66 * math.sin(a),
                858 + 84 * math.cos(a), 205 + 84 * math.sin(a), 9, SUN)

    # ---- rug ----
    ellipse_o(545, 862, 470, 138, RUG, 8)
    ellipse(545, 862, 408, 106, RUG_D)
    ellipse(545, 862, 352, 84, RUG)
    arc(545, 862, 408, 106, 15, 165, 7, RUG_RING)
    # soft shadow under cat
    ellipse(620, 872, 370, 78, INK, 0.18)

    # ---- cat tail curling round the right side (behind body) ----
    polyline([(920, 780), (988, 700), (983, 570), (935, 500)], 74, INK)
    polyline([(920, 780), (988, 700), (983, 570), (935, 500)], 58, CAT)
    for (tx, ty) in ((986, 632), (968, 552)):
        capsule(tx - 26, ty + 12, tx + 26, ty - 12, 17, CAT_D)
    ellipse_o(932, 492, 40, 40, CREAM, 6)

    # ---- cat body: one enormous belly-up sprawl ----
    ellipse_o(690, 680, 320, 225, CAT, 9)
    ellipse(690, 712, 210, 155, CREAM)          # belly
    ellipse(640, 650, 140, 85, CAT_L, 0.55)     # sheen
    # body stripes (kept inside the silhouette)
    for (sx, sy, ex, ey) in ((800, 495, 828, 560), (880, 540, 895, 602),
                             (930, 620, 928, 678)):
        capsule(sx, sy, ex, ey, 26, CAT_D)
    # hind foot kicked out right, toe beans up
    ellipse_o(918, 812, 86, 62, CAT, 8)
    ellipse(922, 806, 34, 26, PINK)
    for (bx, by) in ((880, 762), (922, 750), (962, 766)):
        ellipse(bx, by, 15, 19, PINK)
    # other hind foot flopped at bottom centre
    ellipse_o(585, 888, 92, 52, CAT, 8)
    ellipse(578, 884, 32, 22, PINK)
    for (bx, by) in ((535, 850), (578, 842), (620, 852)):
        ellipse(bx, by, 14, 17, PINK)

    # front paw draped over the belly, utterly limp
    polyline([(640, 600), (715, 700), (770, 750)], 92, INK)
    polyline([(640, 600), (715, 700), (770, 750)], 74, CAT)
    ellipse_o(782, 758, 52, 44, CAT, 7)
    for dx in (-26, 0, 26):
        capsule(782 + dx, 734, 782 + dx, 758, 7, INK)
    # other front paw flopped up in the air, curled
    polyline([(620, 600), (660, 500), (730, 460)], 88, INK)
    polyline([(620, 600), (660, 500), (730, 460)], 70, CAT)
    ellipse_o(748, 455, 50, 46, CAT, 7)
    ellipse(748, 459, 22, 18, PINK)
    for (bx, by) in ((716, 425), (748, 417), (780, 427)):
        ellipse(bx, by, 11, 14, PINK)

    # ---- cat head ----
    # far ear (upright, relaxed)
    poly_o([(545, 395), (605, 272), (658, 390)], CAT, 8)
    poly([(572, 380), (603, 318), (630, 378)], PINK)
    ellipse_o(535, 530, 165, 152, CAT, 9)
    ellipse(535, 580, 115, 88, CREAM)           # muzzle / cheeks
    # head stripes
    for (sx, ex) in ((490, 482), (535, 535), (580, 588)):
        capsule(sx, 392, ex, 445, 20, CAT_D)
    # blissful closed eyes: happy downward arcs
    arc(478, 518, 34, 26, 15, 165, 11, INK)
    arc(592, 518, 34, 26, 15, 165, 11, INK)
    # nose + open smiling mouth + tongue lolling out
    poly_o([(518, 560), (552, 560), (535, 580)], PINK_D, 5)
    arc(535, 580, 44, 38, 10, 170, 10, INK)
    ellipse(535, 622, 38, 25, C("#7a2e35"))     # open mouth
    ellipse_o(562, 655, 25, 37, PINK, 6)        # tongue hanging out
    capsule(562, 634, 562, 678, 6, PINK_D)
    # blush + whiskers
    ellipse(432, 590, 30, 17, PINK, 0.65)
    ellipse(638, 590, 30, 17, PINK, 0.65)
    for (x1, y1, x2, y2) in ((630, 575, 722, 552), (628, 598, 716, 602)):
        capsule(x1, y1, x2, y2, 6, INK)
    # drool bubble at the mouth corner + sleep bubbles drifting up
    ellipse(588, 628, 17, 17, SKY, 0.75)
    ellipse(582, 621, 6, 6, WHITE, 0.9)
    for (bx, by, br) in ((662, 362, 17), (694, 292, 25), (720, 212, 33)):
        ellipse(bx, by, br, br, SKY, 0.45)
        arc(bx, by, br, br, 0, 360, 5, WHITE, 0.8)
        ellipse(bx - br * 0.35, by - br * 0.35, br * 0.22, br * 0.22,
                WHITE, 0.9)

    # ================= the hopeless alarm clock =================
    cx, cy, r = 188, 655, 112
    # legs: one planted, one kicking back in fury
    polyline([(158, 745), (136, 825)], 34, INK)
    polyline([(158, 745), (136, 825)], 22, RED_D)
    polyline([(243, 735), (315, 788), (345, 738)], 34, INK)
    polyline([(243, 735), (315, 788), (345, 738)], 22, RED_D)
    ellipse_o(126, 838, 46, 24, INK, 5)         # planted shoe
    ellipse_o(356, 725, 44, 26, INK, 5)         # kicking shoe

    # bells + hammer, ringing themselves silly
    capsule(cx - 66, cy - 84, cx - 92, cy - 138, 18, INK)
    capsule(cx + 66, cy - 84, cx + 92, cy - 138, 18, INK)
    ellipse_o(cx - 104, cy - 155, 52, 42, GOLD, 8)
    ellipse_o(cx + 104, cy - 155, 52, 42, GOLD, 8)
    ellipse(cx - 120, cy - 172, 19, 11, WHITE, 0.75)
    ellipse(cx + 88, cy - 172, 19, 11, WHITE, 0.75)
    capsule(cx, cy - 104, cx + 24, cy - 158, 13, INK)
    ellipse_o(cx + 32, cy - 168, 18, 18, RED, 6)
    # bell motion arcs
    arc(cx - 104, cy - 155, 68, 58, 135, 230, 10, INK)
    arc(cx - 104, cy - 155, 84, 74, 145, 220, 10, INK)
    arc(cx + 104, cy - 155, 80, 66, -55, 50, 10, INK)

    # waving free arm (left), fist shaking
    polyline([(90, 615), (40, 520), (54, 438)], 36, INK)
    polyline([(90, 615), (40, 520), (54, 438)], 24, RED_D)
    ellipse_o(58, 422, 29, 29, FACE, 7)
    for ang in (200, 245, 290):
        a = math.radians(ang)
        capsule(58 + 43 * math.cos(a), 422 + 43 * math.sin(a),
                58 + 64 * math.cos(a), 422 + 64 * math.sin(a), 9, INK)

    # clock body + face
    ellipse_o(cx, cy, r, r, RED, 10)
    ellipse(cx - 44, cy - 52, 52, 34, WHITE, 0.35)
    ellipse_o(cx, cy, r - 30, r - 30, FACE, 7)
    # tick marks only -- no numerals, ever
    for k in range(12):
        a = math.radians(k * 30)
        big = (k % 3 == 0)
        r1 = r - 52 if big else r - 46
        capsule(cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                cx + (r - 36) * math.cos(a), cy + (r - 36) * math.sin(a),
                11 if big else 7, INK)
    # one bent hand drooping uselessly from the centre pin
    capsule(cx, cy - 44, cx + 8, cy - 16, 10, RED_D)
    ellipse(cx, cy - 46, 9, 9, INK)

    # furious determined face: squeezed eyes angled at the cat,
    # huge open shouting mouth
    capsule(cx - 62, cy - 34, cx - 18, cy - 18, 12, INK)   # brow L
    capsule(cx + 62, cy - 34, cx + 18, cy - 18, 12, INK)   # brow R
    ellipse(cx - 40, cy + 2, 13, 17, INK)                  # eye L
    ellipse(cx + 40, cy + 2, 13, 17, INK)                  # eye R
    ellipse(cx - 35, cy - 4, 5, 6, WHITE)
    ellipse(cx + 45, cy - 4, 5, 6, WHITE)
    ellipse_o(cx, cy + 58, 40, 34, C("#7a2e35"), 7)        # shouting mouth
    ellipse(cx, cy + 74, 24, 15, PINK)                     # tongue inside
    rect(cx - 26, cy + 26, cx + 26, cy + 42, WHITE)        # gritted teeth
    capsule(cx - 26, cy + 42, cx + 26, cy + 42, 5, INK)

    # sweat flying off in every direction
    for (sx, sy, sr, tilt) in ((52, 320, 20, -1), (175, 300, 24, 0),
                               (315, 345, 19, 1)):
        drop(sx, sy, sr, SWEAT)
        ellipse(sx - sr * 0.25, sy - sr * 0.1, sr * 0.22, sr * 0.3, WHITE)

    # arm thrusting a megaphone straight at the folded ear
    polyline([(262, 660), (298, 578)], 36, INK)
    polyline([(262, 660), (298, 578)], 24, RED_D)
    # megaphone cone: narrow at the clock, wide end pressed to the ear
    poly_o([(270, 470), (270, 540), (352, 565), (352, 445)], TEAL, 8)
    ellipse_o(352, 505, 24, 62, C("#1d7874"), 8)
    ellipse(352, 505, 12, 44, C("#0f4c4a"))
    rect(254, 488, 274, 522, GOLD_D)
    capsule(288, 545, 288, 588, 14, INK)        # handle
    ellipse_o(292, 570, 23, 23, FACE, 6)        # gripping hand
    # sound arcs bouncing off the folded ear onto the cheek
    arc(358, 505, 40, 82, -48, 48, 11, RED)
    arc(358, 505, 68, 112, -44, 44, 11, GOLD_D)

    # the cat's near ear, folded shut OVER the megaphone rim
    poly_o([(425, 428), (338, 468), (418, 528)], CAT_D, 8)
    poly([(408, 458), (362, 478), (406, 505)], PINK_D)

    # impact star where the blast hits the folded ear
    for (ix, iy) in ((322, 412),):
        for ang in (0, 60, 120):
            a = math.radians(ang)
            capsule(ix - 20 * math.cos(a), iy - 20 * math.sin(a),
                    ix + 20 * math.cos(a), iy + 20 * math.sin(a), 8, GOLD_D)


def downsample():
    out = bytearray(W * W * 3)
    for y in range(W):
        r0 = (2 * y) * S * 3
        r1 = (2 * y + 1) * S * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] +
                          buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] +
                          buf[i1 + 2] + buf[i1 + 5]) >> 2
    return out


def write_png(path, px):
    raw = bytearray()
    stride = W * 3
    for y in range(W):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    px = downsample()
    try:
        os.makedirs("/output", exist_ok=True)
        write_png("/output/entry.png", px)
    except OSError:
        write_png("entry.png", px)


if __name__ == "__main__":
    main()
