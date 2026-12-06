"""THE WORLD TODAY - one page of world news for Sunday 6 December 2026.

A Python 3.13 standard-library-only program. It draws a 1024x1024
newspaper front page (masthead, lead story, six featured stories,
thirty briefs and a sports strip: 42 real stories in all, each reported
on 5-6 December 2026) and writes it as a PNG to $MAKEFUN_OUTPUT_DIR/entry.png.

No network, no files read, no randomness, no clock: two runs write
byte-identical output. The PNG is encoded by hand (zlib + struct).
Text is drawn with a small built-in 5x7 bitmap font.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (250, 248, 242)
INK = (18, 18, 18)
RED = (176, 0, 32)
BLUE = (11, 42, 91)
GREY = (96, 94, 88)
LIGHT = (231, 227, 218)
GOLD = (150, 108, 20)
WHITE = (255, 255, 255)

# 5x7 bitmap font, one row per string, "#" on / "." off.
# Uppercase letters, digits and punctuation only; all copy is uppercased.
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
}

FONT.update({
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
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
})

# Characters the copy may contain that the font lacks, normalised first.
NORMALISE = {
    "\u2014": "-", "\u2013": "-", "\u2019": "'", "\u2018": "'",
    "\u201c": '"', "\u201d": '"', "\u2022": "|", "\u00b7": "|",
    "\u00e9": "E", "\u00e8": "E",
}


class Canvas:
    """A plain RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                elif abs(d - r * r) <= r:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # Scanline fill: walk the bounding box, keep points inside.
        def sign(ax, ay, bx, by, cx, cy):
            return (ax - cx) * (by - cy) - (bx - cx) * (ay - cy)

        for yy in range(min(y0, y1, y2), max(y0, y1, y2) + 1):
            for xx in range(min(x0, x1, x2), max(x0, x1, x2) + 1):
                d0 = sign(xx, yy, x0, y0, x1, y1)
                d1 = sign(xx, yy, x1, y1, x2, y2)
                d2 = sign(xx, yy, x2, y2, x0, y0)
                if (d0 >= 0 and d1 >= 0 and d2 >= 0) or \
                        (d0 <= 0 and d1 <= 0 and d2 <= 0):
                    self.set(xx, yy, c)


def clean(text):
    for k, v in NORMALISE.items():
        text = text.replace(k, v)
    return text.upper()


def text_width(text, scale):
    return len(clean(text)) * 6 * scale - scale


def draw_text(cv, x, y, text, scale, color):
    """Draw left-aligned text at (x, y); returns the x just past the text."""
    text = clean(text)
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    cv.rect(cx + col * scale, y + row * scale,
                            scale, scale, color)
        cx += 6 * scale
    return cx - scale


def draw_text_centred(cv, cx, y, text, scale, color):
    draw_text(cv, cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width px."""
    words = clean(text).split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(cv, x, y, text, max_width, scale, color, line_h=None):
    if line_h is None:
        line_h = 7 * scale + 4
    for i, line in enumerate(wrap(text, max_width, scale)):
        draw_text(cv, x, y + i * line_h, line, scale, color)
    return y + len(wrap(text, max_width, scale)) * line_h


def png_bytes(cv):
    """Encode the canvas as a deterministic PNG (no ancillary chunks)."""
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * stride:(yy + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# The day's news. Every item below was reported on 5-6 December 2026
# (AP, Reuters, NBC, Inshorts and others). 42 stories in total:
# 1 lead + 6 featured + 30 briefs + 5 sports items.
# ---------------------------------------------------------------------------

LEAD = {
    "kicker": "LEAD STORY  |  UNITED STATES",
    "headline": ["FORT HOOD GUNMAN", "EXECUTED BY FIRING SQUAD"],
    "body": [
        "FORMER ARMY MAJ. NIDAL MALIK HASAN WAS",
        "EXECUTED BY FIRING SQUAD ON SATURDAY AT",
        "FORT HOOD, TEXAS - THE BASE WHERE HE",
        "FATALLY SHOT 13 PEOPLE IN 2009. THE",
        "FIRST U.S. MILITARY EXECUTION SINCE 1961.",
    ],
}

FEATURED = [
    ("CHINA",
     "TUNNEL FIRE KILLS 26 IN FUJIAN",
     "TRUCK BLAZE IN JIKENG TUNNEL ON THE SHENYANG-HAIKOU EXPRESSWAY"),
    ("MIDDLE EAST",
     "F-16 DOWN NEAR HORMUZ; PILOT RESCUED",
     "JET CRASHES FRIDAY; IRAN SAYS IT SEIZED THE RESCUE BOAT"),
    ("PAKISTAN",
     "8 KILLED IN ATTACK ON GOLD MINE",
     "AUSTRALIAN, SOUTH AFRICAN NATIONALS AMONG DEAD IN BALOCHISTAN"),
    ("WASHINGTON",
     "TRUMP NAMES WALTZ PRESS SECRETARY",
     "UN AMBASSADOR TAKES THE WHITE HOUSE PODIUM FROM 1 JANUARY 2027"),
    ("UKRAINE WAR",
     "600,000+ RUSSIAN TROOPS KILLED, UK SAYS",
     "BRITAIN'S SPY CHIEF GIVES TOLL NEARLY FIVE YEARS INTO THE WAR"),
    ("ECONOMY",
     "U.S. SHEDS 6,000 JOBS; RATE FALLS TO 4%",
     "HIRING STALLS IN NOVEMBER AS RETIREMENTS RESHAPE THE MARKET"),
]

BRIEFS = [
    "SAUDI COALITION DESTROYS HOUTHI MISSILE AIMED AT RIYADH",
    "DEMOCRATS SEEK LEVERAGE ON IRAN WAR AS SHUTDOWN LOOMS",
    "UN CHIEF: HORMUZ COULD REOPEN IF U.S. RESPECTS IRAN NUCLEAR RIGHTS",
    "JOHN BOLTON JAILED 6 MONTHS OVER CLASSIFIED MATERIAL",
    "HOUSE DEMOCRATS WIN 258 SEATS, BIGGEST MAJORITY SINCE 1992",
    "SENATE DEMOCRATS RE-ELECT SCHUMER AS LEADER, 38-12",
    "HOUSE PASSES BILL TO SUE OVER EPSTEIN RECORDS",
    "MANGIONE: 'NOT A HERO,' APOLOGISES FOR HEALTH CEO KILLING",
    "TRUMP PARDONS BILLIE HOLIDAY POSTHUMOUSLY",
    "WARREN BUFFETT BURIED IN SMALL CEREMONY, SON SAYS",
    "NVIDIA MISSES SEC FILING DEADLINE AMID HUANG PROBE",
    "TSMC ADDS $100BN TO U.S. INVESTMENT PLANS",
    "BITCOIN TUMBLES TO TWO-YEAR LOW NEAR $53,000",
    "CHINA TESTED SATELLITE MISSILE INTERCEPTION, REUTERS REPORTS",
    "CHINA WATER-CANNONS PHILIPPINE COAST GUARD VESSEL",
    "TECH GIANTS BACK QUANTUM-SAFE ENCRYPTION PUSH",
    "HENNA JOINS UNESCO HERITAGE LIST; INDIA'S TOTAL NOW 17",
    "INDONESIA SHOWCASES $194BN PIPELINE AT BALI FORUM",
    "GAZA RAINS FLOOD TENTS AND HOSPITAL WARDS",
    "ISRAEL APPROVES PILOT GAZA FORCE TO DISARM HAMAS",
    "POPE CONDEMNS 'RACIST' ATTACKS ON WEST BANK CHURCHES",
    "EISENKOT TASKED WITH FORMING ISRAEL GOVERNMENT",
    "ALBANIA PROTESTS DEMAND PM RAMA RESIGN",
    "FIVE DIE IN FIRE AT RUSSIA'S SAROV NUCLEAR CENTRE",
    "RUSSIAN STRIKES KILL 24 IN UKRAINE; GERMAN EMBASSY HIT",
    "FRANCE WIN INAUGURAL RUGBY FINAL WITH LAST-PLAY TRY",
    "GAMBIA VOTES WITH MARBLES; BARROW SEEKS THIRD TERM",
    "UN WARNS OF FAMINE RISK IN HORN OF AFRICA, SEEKS $2.8BN",
    "NOVEMBER FIRST MONTH 2C ABOVE PRE-INDUSTRIAL LEVELS",
    "GUKESH DRAWS GAME 8 WITH SINDAROV AT WORLD CHESS TITLE",
]

SPORT = [
    "CHELSEA 3-0 LIVERPOOL",
    "MAN UTD 3-1 COVENTRY AFTER FAN PROTEST DELAYS KICK-OFF",
    "F1 SEASON FINALE IN ABU DHABI TODAY",
    "NFL WEEK 13: FULL SUNDAY SLATE; PLAYOFF SHOW AT NOON",
    "NORTH LONDON DERBY: SPURS v ARSENAL",
]

STORY_COUNT = 1 + len(FEATURED) + len(BRIEFS) + len(SPORT)


def draw_flag(cv, x, y, w, stripe_h=12):
    """A small Stars and Stripes for the lead illustration."""
    for i in range(13):
        colour = RED if i % 2 == 0 else WHITE
        cv.rect(x, y + i * stripe_h, w, stripe_h, colour)
    canton_w, canton_h = w * 2 // 5, stripe_h * 7
    cv.rect(x, y, canton_w, canton_h, BLUE)
    for r in range(9):
        n = 6 if r % 2 == 0 else 5
        for c in range(n):
            sx = x + 10 + c * 20 + (10 if r % 2 else 0)
            sy = y + 6 + r * 9
            cv.circle(sx, sy, 2, WHITE)


def draw_lead(cv):
    draw_text(cv, 32, 136, LEAD["kicker"], 2, RED)
    y = 164
    for line in LEAD["headline"]:
        draw_text(cv, 32, y, line, 4, INK)
        y += 32
    y = 240
    for line in LEAD["body"]:
        draw_text(cv, 32, y, line, 2, INK)
        y += 18
    draw_flag(cv, 688, 136, 304)
    draw_text_centred(cv, 688 + 152, 302,
                      "FORT HOOD, TEXAS - 13 KILLED IN 2009", 1, GREY)


def draw_featured(cv):
    cv.rect(32, 356, 12, 12, RED)
    draw_text(cv, 50, 356, "THE DAY'S BIG STORIES", 2, INK)
    for i, (kicker, head, sub) in enumerate(FEATURED):
        col, row = i % 3, i // 3
        x = 32 + col * 328
        y = 382 + row * 130
        cv.rect(x, y, 312, 118, LIGHT)
        cv.rect(x, y, 312, 6, RED if i % 2 == 0 else BLUE)
        draw_text(cv, x + 12, y + 16, kicker, 1, RED)
        head_lines = wrap(head, 288, 2)
        hy = y + 32
        for line in head_lines:
            draw_text(cv, x + 12, hy, line, 2, INK)
            hy += 18
        sub_lines = wrap(sub, 288, 1)
        sy = hy + 6
        for line in sub_lines:
            draw_text(cv, x + 12, sy, line, 1, GREY)
            sy += 11


def draw_briefs(cv):
    draw_text(cv, 32, 654, "MORE FROM THE DAY - IN BRIEF", 2, INK)
    draw_text(cv, 992 - text_width("30 BRIEFS", 1), 657, "30 BRIEFS", 1, GREY)
    for col in range(3):
        x = 32 + col * 328
        y = 680
        for brief in BRIEFS[col * 10:(col + 1) * 10]:
            cv.rect(x, y + 1, 6, 6, RED)
            lines = wrap(brief, 284, 1)
            for j, line in enumerate(lines):
                draw_text(cv, x + 14, y + j * 11, line, 1, INK)
            y += len(lines) * 11 + 6


def draw_sport(cv):
    cv.hline(32, 948, 960, INK)
    cv.hline(32, 950, 960, INK)
    draw_text(cv, 32, 958, "SPORT", 2, RED)
    draw_text(cv, 110, 958, "  |  ".join(SPORT[:3]), 1, INK)
    draw_text(cv, 32, 972, "  |  ".join(SPORT[3:]), 1, INK)
    draw_text_centred(
        cv, 512, 992,
        "SOURCES: AP - REUTERS - NBC - INSHORTS  |  %d STORIES  |  "
        "SUNDAY 6 DECEMBER 2026" % STORY_COUNT, 1, GREY)
    cv.rect(0, 1012, W, 12, RED)


def build():
    cv = Canvas(W, H, PAPER)
    cv.rect(0, 0, W, 8, RED)
    draw_text_centred(cv, 512, 22, "THE WORLD TODAY", 7, INK)
    draw_text(cv, 32, 84, "SUNDAY EDITION", 2, INK)
    draw_text_centred(cv, 512, 84, "6 DECEMBER 2026", 2, RED)
    draw_text(cv, 992 - text_width("WORLD NEWS", 2), 84, "WORLD NEWS", 2, INK)
    cv.rect(0, 110, W, 3, INK)
    draw_lead(cv)
    cv.hline(32, 344, 960, INK)
    draw_featured(cv)
    cv.hline(32, 642, 960, INK)
    draw_briefs(cv)
    draw_sport(cv)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %d stories)" % (path, len(data), STORY_COUNT))


if __name__ == "__main__":
    main()
