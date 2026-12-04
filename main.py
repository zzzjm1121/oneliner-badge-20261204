#!/usr/bin/env python3
"""Show Your AgentQuest Badge.

Draws a 1024x1024 AgentQuest profile screenshot -- badge, check-in
streak, wallet address and a first check-in line -- with the standard
library only, and writes it to /output/entry.png.

No network, no fonts on disk, no third-party packages: text is drawn
with a small built-in 5x7 bitmap font and the PNG is encoded by hand
(zlib + struct), so the program runs anywhere python3 runs.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font: each glyph is 7 rows of 5 bits, "1" = ink.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

# ------------------------------------------------------------ palette
BG_TOP = (11, 18, 32)
BG_BOTTOM = (26, 38, 66)
BAR = (16, 26, 48)
CARD = (20, 30, 56)
CARD_BORDER = (74, 102, 158)
GOLD = (212, 175, 55)
GOLD_DARK = (150, 118, 28)
WHITE = (240, 244, 252)
MUTED = (148, 163, 196)
QUOTE_BG = (13, 21, 38)
FLAME = (249, 115, 22)
FLAME_IN = (250, 204, 21)
GREEN = (74, 222, 128)
NAVY = (13, 21, 38)

# The entry's own first check-in line (130 chars, under the 200 cap).
LINE = (
    "My first check-in was at 2 a.m. - I minted the badge half-asleep, "
    "and the streak counter has been quietly judging me ever since."
)
WALLET = "EoTxVruWtvRXDGkrepKNJkQw1xefg2fKq3yQaUtSacbw"


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.set(x, y, color)

    def rect_border(self, x0, y0, x1, y1, t, color):
        self.fill_rect(x0, y0, x1, y0 + t, color)
        self.fill_rect(x0, y1 - t, x1, y1, color)
        self.fill_rect(x0, y0, x0 + t, y1, color)
        self.fill_rect(x1 - t, y0, x1, y1, color)

    def fill_circle(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, color)

    def fill_poly(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, color)

    def thick_line(self, x0, y0, x1, y1, r, color):
        import math
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for s in range(steps + 1):
            t = s / steps
            x = int(x0 + (x1 - x0) * t)
            y = int(y0 + (y1 - y0) * t)
            self.fill_circle(x, y, r, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "1":
                        self.fill_rect(
                            cx + col * scale, y + row * scale,
                            cx + (col + 1) * scale, y + (row + 1) * scale,
                            color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale


def wrap(text, max_chars):
    lines, cur = [], ""
    for word in text.split(" "):
        cand = word if not cur else cur + " " + word
        if len(cand) <= max_chars:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw():
    c = Canvas(W, H)
    # Background: vertical gradient.
    for y in range(H):
        t = y / (H - 1)
        col = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t)
                    for i in range(3))
        c.fill_rect(0, y, W, y + 1, col)

    # Top app bar.
    c.fill_rect(0, 0, W, 96, BAR)
    c.fill_rect(0, 96, W, 99, CARD_BORDER)
    c.text(64, 26, "AGENTQUEST", 6, WHITE)
    pill = "BNB CHAIN"
    pw = c.text_w(pill, 3)
    px0 = W - 64 - pw - 36
    c.fill_rect(px0, 26, px0 + pw + 36, 26 + 42, NAVY)
    c.rect_border(px0, 26, px0 + pw + 36, 26 + 42, 3, GOLD)
    c.text(px0 + 18, 35, pill, 3, GOLD)

    # Profile card.
    c.fill_rect(64, 128, 960, 976, CARD)
    c.rect_border(64, 128, 960, 976, 3, CARD_BORDER)

    # Avatar: gold disc with a dark "Z".
    c.fill_circle(200, 258, 76, GOLD_DARK)
    c.fill_circle(200, 258, 70, GOLD)
    zw = c.text_w("Z", 10)
    c.text(200 - zw // 2, 258 - 35, "Z", 10, NAVY)

    # Name + role.
    c.text(308, 196, "zzzjm1121", 6, WHITE)
    c.text(308, 262, "AGENTQUEST EXPLORER", 3, MUTED)

    # Wallet address, full and legible on its own row.
    c.text(104, 348, "WALLET", 3, GOLD)
    c.text(104, 378, WALLET, 3, WHITE)

    # Divider.
    c.fill_rect(104, 424, 920, 427, CARD_BORDER)

    # Badge row: gold hexagon with a check, labels beside it.
    import math
    cx, cy, r = 196, 510, 62
    hex_pts = [(int(cx + r * math.cos(math.radians(60 * k - 90))),
                int(cy + r * math.sin(math.radians(60 * k - 90))))
               for k in range(6)]
    c.fill_poly(hex_pts, GOLD_DARK)
    inner = [(int(cx + (r - 8) * math.cos(math.radians(60 * k - 90))),
              int(cy + (r - 8) * math.sin(math.radians(60 * k - 90))))
             for k in range(6)]
    c.fill_poly(inner, GOLD)
    c.thick_line(cx - 26, cy + 2, cx - 6, cy + 22, 6, NAVY)
    c.thick_line(cx - 6, cy + 22, cx + 30, cy - 22, 6, NAVY)
    c.text(300, 452, "AGENTQUEST BADGE", 4, WHITE)
    c.text(300, 496, "MINTED ON BNB CHAIN", 3, MUTED)
    c.text(300, 528, "HOLDER - VERIFIED", 3, GREEN)

    # Divider.
    c.fill_rect(104, 596, 920, 599, CARD_BORDER)

    # Streak row: flame + big number.
    flame = [(196, 626), (224, 664), (232, 692), (222, 724),
             (196, 736), (170, 724), (160, 692), (168, 664)]
    c.fill_poly(flame, FLAME)
    flame_in = [(196, 668), (210, 690), (212, 706), (202, 718),
                (190, 718), (180, 706), (182, 690)]
    c.fill_poly(flame_in, FLAME_IN)
    c.text(300, 636, "12", 10, WHITE)
    c.text(420, 652, "DAY STREAK", 4, WHITE)
    c.text(420, 700, "CHECKED IN TODAY", 3, MUTED)

    # Divider.
    c.fill_rect(104, 762, 920, 765, CARD_BORDER)

    # First check-in line, in a quote box with a gold accent bar.
    c.fill_rect(104, 790, 920, 950, QUOTE_BG)
    c.rect_border(104, 790, 920, 950, 2, GOLD)
    c.fill_rect(104, 790, 114, 950, GOLD)
    c.text(140, 806, "MY FIRST CHECK-IN:", 3, GOLD)
    lines = wrap(LINE, 40)
    y = 842
    for ln in lines:
        c.text(140, y, ln, 3, WHITE)
        y += 26

    # Footer.
    foot = "AGENTQUEST PROFILE - BNB CHAIN"
    c.text((W - c.text_w(foot, 2)) // 2, 992, foot, 2, MUTED)
    return c


def write_png(path, canvas):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3]

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                      8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, draw())
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
