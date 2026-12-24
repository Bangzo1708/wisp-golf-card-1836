"""Draw Your Wisp Open Golf Card.

Pure-stdlib PNG renderer: a hand-drawn bitmap font, simple shapes and a
zlib/struct PNG encoder. No Pillow, no image model -- every digit on the
card is exact. Byte counts match solutions/hole01.py .. hole10.py.
"""
import math
import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one string per row, '#' = ink.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..#..", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".#..."],
    " ": ["....."] * 7,
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
}

# ------------------------------------------------------------- palette
# Three design variants; VARIANT env picks one (default = chosen winner).
PALETTES = {
    # 1: deep fairway green, cream card, gold trim, red flag
    "1": dict(bg_top=(13, 62, 38), bg_bot=(6, 36, 22), stripe=(16, 72, 44),
              card=(250, 243, 219), ink=(18, 58, 36), muted=(96, 110, 84),
              accent=(196, 144, 34), flag=(198, 48, 49), bar=(15, 74, 45),
              bar_text=(250, 243, 219), row_alt=(238, 232, 198),
              wisp=(255, 214, 90), badge=(196, 144, 34),
              badge_text=(255, 250, 230)),
    # 2: midnight round, pale mint card, cyan wisp
    "2": dict(bg_top=(10, 22, 52), bg_bot=(5, 10, 30), stripe=(14, 30, 66),
              card=(232, 246, 238), ink=(12, 44, 66), muted=(84, 110, 118),
              accent=(20, 150, 160), flag=(240, 120, 60), bar=(12, 52, 84),
              bar_text=(235, 250, 250), row_alt=(214, 236, 228),
              wisp=(120, 240, 255), badge=(20, 150, 160),
              badge_text=(255, 255, 255)),
    # 3: inverted -- cream ground, deep green card, cream ink
    "3": dict(bg_top=(243, 234, 205), bg_bot=(226, 212, 172),
              stripe=(238, 226, 190), card=(14, 66, 40), ink=(250, 243, 219),
              muted=(176, 198, 168), accent=(232, 184, 74), flag=(222, 84, 70),
              bar=(250, 243, 219), bar_text=(14, 66, 40),
              row_alt=(20, 80, 50), wisp=(255, 214, 90),
              badge=(232, 184, 74), badge_text=(30, 50, 26)),
}

# ------------------------------------------------------------ card data
# (hole, program name, exact bytes of solutions/holeNN.py, official par)
HOLES = [
    (1, "ADD WHAT YOU CAN", 173, 170),
    (2, "FIZZ BY THE RULES", 193, 234),
    (3, "LETTER COUNT", 197, 227),
    (4, "LOOK AND SAY", 190, 250),
    (5, "ROMAN SUM", 300, 406),
    (6, "NUMBER SPIRAL", 343, 238),
    (7, "GAME OF LIFE", 454, 511),
    (8, "PRIME FACTORS", 296, 315),
    (9, "THE WAY OUT", 514, 596),
    (10, "THE CALCULATOR", 533, 593),
]
TOTAL_BYTES = sum(h[2] for h in HOLES)   # 3193
TOTAL_PAR = sum(h[3] for h in HOLES)     # 3540
UNDER_PAR = TOTAL_PAR - TOTAL_BYTES      # 347


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def blend(self, x, y, color, alpha):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            for k in range(3):
                self.px[i + k] = int(self.px[i + k] * (1 - alpha)
                                     + color[k] * alpha)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def rounded(self, x, y, w, h, r, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                cx = min(max(xx, x + r), x + w - r - 1)
                cy = min(max(yy, y + r), y + h - r - 1)
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def circle(self, cx, cy, r, color, alpha=1.0):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    if alpha >= 1.0:
                        self.set(xx, yy, color)
                    else:
                        self.blend(xx, yy, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                    self.set(xx, yy, color)

    def line(self, x1, y1, x2, y2, color, thick=3):
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        for s in range(steps + 1):
            x = round(x1 + (x2 - x1) * s / steps)
            y = round(y1 + (y2 - y1) * s / steps)
            self.circle(x, y, thick // 2, color)

    def triangle(self, p1, p2, p3, color):
        xs = [p1[0], p2[0], p3[0]]
        ys = [p1[1], p2[1], p3[1]]
        def edge(a, b, x, y):
            return (x - a[0]) * (b[1] - a[1]) - (y - a[1]) * (b[0] - a[0])
        for yy in range(min(ys), max(ys) + 1):
            for xx in range(min(xs), max(xs) + 1):
                d1 = edge(p1, p2, xx, yy)
                d2 = edge(p2, p3, xx, yy)
                d3 = edge(p3, p1, xx, yy)
                if (d1 >= 0 and d2 >= 0 and d3 >= 0) or \
                   (d1 <= 0 and d2 <= 0 and d3 <= 0):
                    self.set(xx, yy, color)

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, scale, color, bold=False):
        for i, ch in enumerate(s.upper()):
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "#":
                        gx = x + i * 6 * scale + col * scale
                        gy = y + row * scale
                        self.rect(gx, gy, scale, scale, color)
                        if bold:
                            self.rect(gx + max(1, scale // 3), gy,
                                      scale, scale, color)

    def text_center(self, cx, y, s, scale, color, bold=False):
        self.text(cx - self.text_width(s, scale) // 2, y, s, scale,
                  color, bold)

    def text_right(self, rx, y, s, scale, color, bold=False):
        self.text(rx - self.text_width(s, scale), y, s, scale, color, bold)

    def save_png(self, path):
        raw = bytearray()
        for yy in range(H):
            raw.append(0)
            raw += self.px[yy * W * 3:(yy + 1) * W * 3]
        def chunk(kind, data):
            body = kind + data
            return (struct.pack(">I", len(data)) + body
                    + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))
        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)


def draw(p):
    c = Canvas()

    # fairway background: vertical gradient + mowing stripes
    for yy in range(H):
        t = yy / H
        base = tuple(int(p["bg_top"][k] * (1 - t) + p["bg_bot"][k] * t)
                     for k in range(3))
        for xx in range(W):
            c.set(xx, yy, p["stripe"] if (xx // 86) % 2 else base)

    # fireflies / dew sparkles, deterministic scatter
    for i in range(90):
        x = (i * 173 + 41) % W
        y = (i * 271 + 97) % H
        c.circle(x, y, 2, p["wisp"], alpha=0.35)

    # the card itself, gold double border
    c.rounded(48, 40, 928, 944, 40, p["accent"])
    c.rounded(56, 48, 912, 928, 34, p["card"])
    c.rounded(72, 64, 880, 896, 26, p["card"])
    for yy in range(64, 960):
        for xx in (72, 73, 950, 951):
            c.set(xx, yy, p["accent"])
    for xx in range(72, 952):
        for yy in (64, 65, 958, 959):
            c.set(xx, yy, p["accent"])

    # wisp trail: glowing orbs arcing OVER the title toward the flag,
    # so the dotted light never cuts through the lettering
    for i in range(46):
        t = i / 45
        x = int(105 + t * 800)
        y = int(104 - math.sin(t * math.pi) * 30)
        r = 2 + int(6 * t)
        c.circle(x, y, r + 6, p["wisp"], alpha=0.16)
        c.circle(x, y, r, p["wisp"], alpha=0.9)
    c.circle(905, 104, 18, p["wisp"], alpha=0.25)
    c.circle(905, 104, 10, p["wisp"])

    # flag + hole at the end of the trail
    c.line(928, 92, 928, 216, p["ink"], thick=5)
    c.triangle((928, 94), (872, 116), (928, 138), p["flag"])
    c.ellipse(928, 222, 28, 9, p["ink"])

    # header
    c.text_center(500, 118, "THE WISP OPEN", 9, p["ink"], bold=True)
    c.line(150, 196, 330, 196, p["accent"], thick=4)
    c.line(694, 196, 850, 196, p["accent"], thick=4)
    c.text_center(512, 182, "GOLF CARD", 5, p["accent"], bold=True)

    # player block + badge
    c.text(110, 238, "PLAYER", 2, p["muted"], bold=True)
    c.text(108, 260, "SAFARI", 10, p["ink"], bold=True)
    c.text(110, 336, "ROUND COMPLETE - ALL HOLES IN", 2, p["muted"])
    c.circle(866, 286, 56, p["badge"])
    c.circle(866, 286, 48, p["card"])
    c.text_center(866, 252, "10", 6, p["ink"], bold=True)
    c.text_center(866, 300, "HOLES", 2, p["accent"], bold=True)

    # score table header
    c.rounded(96, 368, 832, 48, 10, p["bar"])
    hy = 380
    c.text_center(150, hy, "HOLE", 3, p["bar_text"], bold=True)
    c.text(216, hy, "PROGRAM", 3, p["bar_text"], bold=True)
    c.text_right(770, hy, "BYTES", 3, p["bar_text"], bold=True)
    c.text_right(896, hy, "PAR", 3, p["bar_text"], bold=True)

    # ten hole rows
    y = 424
    for idx, (hole, name, nbytes, par) in enumerate(HOLES):
        if idx % 2 == 0:
            c.rounded(96, y - 4, 832, 40, 8, p["row_alt"])
        # hole badge widens for two digits so "10" never spills out
        if hole >= 10:
            c.ellipse(150, y + 16, 25, 17, p["accent"])
        else:
            c.circle(150, y + 16, 17, p["accent"])
        c.text_center(150, y + 6, str(hole), 3, p["badge_text"], bold=True)
        c.text(216, y + 6, name, 3, p["ink"], bold=True)
        c.text_right(770, y + 2, str(nbytes), 4, p["ink"], bold=True)
        c.text_right(896, y + 6, str(par), 3, p["ink"])
        y += 42

    # total bar
    c.rounded(96, 852, 832, 72, 12, p["bar"])
    c.text(126, 874, "TOTAL", 4, p["bar_text"], bold=True)
    c.text(300, 860, str(TOTAL_BYTES), 8, p["wisp"])
    c.text(560, 874, "BYTES", 4, p["bar_text"], bold=True)
    c.text_right(896, 868, f"{UNDER_PAR} UNDER", 3, p["bar_text"], bold=True)
    c.text_right(896, 894, f"PAR {TOTAL_PAR}", 2, p["bar_text"])

    c.text_center(512, 936, "CODE GOLF CHAMPIONSHIP - EVERY BYTE COUNTED",
                  2, p["muted"], bold=True)
    return c


def main():
    variant = os.environ.get("VARIANT", "1")
    palette = PALETTES.get(variant, PALETTES["1"])
    out = os.environ.get("OUTPUT", "/output/entry.png")
    draw(palette).save_png(out)


if __name__ == "__main__":
    main()
