#!/usr/bin/env python3
"""Draw the Sunday 6 December 2026 front page (1024x1024 PNG).

The page is rendered at 2x and downscaled so type stays crisp, then
palette-quantised to keep the file small (size breaks ties). Running
this script twice writes identical bytes: no clock, no randomness,
no network. Fonts are the DejaVu/Liberation faces that ship with the
build image; only the layout below decides the pixels.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor
W = H = 1024

PAPER = (247, 242, 231)
INK = (20, 20, 20)
RED = (179, 32, 44)
NAVY = (27, 58, 92)
GOLD = (176, 124, 18)
TEAL = (20, 102, 90)
GREY = (92, 88, 80)
LIGHT = (238, 231, 214)
SEA = (46, 92, 120)
FLAME = (232, 116, 28)
SMOKE = (70, 66, 60)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
COND_B = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBold.ttf"
COND_XB = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedExtraBold.ttf"

_fonts = {}


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size * S)
    return _fonts[key]


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w * S or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, fill, max_w, leading, max_lines=99):
    lines = wrap(draw, text, fnt, max_w)[:max_lines]
    for line in lines:
        draw.text((x * S, y * S), line, font=fnt, fill=fill)
        y += leading
    return y


def tag(draw, x, y, label, source):
    f = font(SANS_B, 9)
    w = draw.textlength(label, font=f) / S + 10
    draw.rounded_rectangle(
        [x * S, y * S, (x + w) * S, (y + 14) * S], radius=3 * S, fill=RED
    )
    draw.text(((x + 5) * S, (y + 2) * S), label, font=f, fill=(255, 255, 255))
    draw.text(
        ((x + w + 5) * S, (y + 2) * S), source, font=font(SANS_B, 9), fill=GREY
    )
    return y + 19


def rule(draw, x0, x1, y, fill=INK, width=1):
    draw.line([x0 * S, y * S, x1 * S, y * S], fill=fill, width=width * S)


# ---------------------------------------------------------------- scenes
def scene_hormuz(d, x, y, w, h):
    """Tanker under fire: hull, flames, missile arc, jet, sea."""
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=(203, 220, 228))
    d.ellipse(
        [(x + w - 70) * S, (y + 10) * S, (x + w - 34) * S, (y + 46) * S],
        fill=(245, 197, 66),
    )
    sea_y = y + h - 20
    d.rectangle([x * S, sea_y * S, (x + w) * S, (y + h) * S], fill=SEA)
    for i in range(7):
        wy = sea_y + 5 + i * 4
        d.line(
            [(x + 8 + (i % 3) * 14) * S, wy * S, (x + 70 + (i % 3) * 14) * S, wy * S],
            fill=(140, 185, 205),
            width=2 * S,
        )
    # tanker hull
    hx, hy = x + 40, sea_y - 22
    d.polygon(
        [
            (hx * S, hy * S),
            ((hx + 250) * S, hy * S),
            ((hx + 232) * S, (hy + 26) * S),
            ((hx + 18) * S, (hy + 26) * S),
        ],
        fill=(52, 52, 58),
    )
    d.rectangle(
        [(hx + 200) * S, (hy - 24) * S, (hx + 238) * S, hy * S], fill=(235, 232, 224)
    )
    for i in range(4):
        d.rectangle(
            [(hx + 24 + i * 44) * S, (hy - 8) * S, (hx + 56 + i * 44) * S, hy * S],
            fill=(120, 70, 50),
        )
    # distant second tanker on the horizon
    dx, dy = x + 400, sea_y - 12
    d.polygon(
        [
            (dx * S, dy * S),
            ((dx + 120) * S, dy * S),
            ((dx + 108) * S, (dy + 12) * S),
            ((dx + 10) * S, (dy + 12) * S),
        ],
        fill=(90, 100, 110),
    )
    d.polygon(
        [
            ((dx + 52) * S, dy * S),
            ((dx + 60) * S, (dy - 20) * S),
            ((dx + 68) * S, dy * S),
        ],
        fill=FLAME,
    )
    # flames first, smoke drifting up-right so the fire stays visible
    for fx, fh in ((hx + 60, 30), (hx + 108, 42), (hx + 152, 26)):
        d.polygon(
            [
                (fx * S, (hy - 6) * S),
                ((fx + 14) * S, (hy - fh) * S),
                ((fx + 28) * S, (hy - 6) * S),
            ],
            fill=FLAME,
        )
        d.polygon(
            [
                ((fx + 6) * S, (hy - 6) * S),
                ((fx + 14) * S, (hy - fh + 16) * S),
                ((fx + 22) * S, (hy - 6) * S),
            ],
            fill=(250, 205, 60),
        )
        d.ellipse(
            [(fx + 16) * S, (hy - fh - 20) * S, (fx + 44) * S, (hy - fh - 2) * S],
            fill=SMOKE,
        )
        d.ellipse(
            [(fx + 30) * S, (hy - fh - 28) * S, (fx + 52) * S, (hy - fh - 12) * S],
            fill=(100, 96, 90),
        )
    # missile arc + jet
    d.arc(
        [(x + 150) * S, (y + 6) * S, (x + 330) * S, (y + 130) * S],
        start=200,
        end=340,
        fill=RED,
        width=3 * S,
    )
    jx, jy = x + 24, y + 26
    d.polygon(
        [
            (jx * S, jy * S),
            ((jx + 44) * S, (jy + 6) * S),
            ((jx + 30) * S, (jy + 12) * S),
            ((jx + 34) * S, (jy + 22) * S),
            ((jx + 24) * S, (jy + 13) * S),
            ((jx + 8) * S, (jy + 20) * S),
            ((jx + 12) * S, (jy + 10) * S),
        ],
        fill=NAVY,
    )
    d.text(
        ((x + 8) * S, (y + h - 16) * S),
        "STRAIT OF HORMUZ  •  SUNDAY",
        font=font(SANS_B, 9),
        fill=(255, 255, 255),
    )


def icon(d, kind, x, y, s=26):
    """Small flat glyphs so every story carries a picture cue."""
    c = NAVY
    if kind == "columns":
        for i in range(3):
            d.rectangle(
                [(x + 3 + i * 8) * S, (y + 7) * S, (x + 7 + i * 8) * S, (y + s - 4) * S],
                fill=c,
            )
        d.polygon([(x * S, (y + 6) * S), ((x + s) * S, (y + 6) * S), ((x + s // 2) * S, y * S)], fill=RED)
        d.rectangle([x * S, (y + s - 3) * S, (x + s) * S, (y + s) * S], fill=c)
    elif kind == "tunnel":
        d.pieslice([x * S, y * S, (x + s) * S, (y + s + 8) * S], 180, 360, fill=(90, 90, 90))
        d.polygon(
            [((x + 9) * S, (y + s) * S), ((x + 13) * S, (y + 10) * S), ((x + 17) * S, (y + s) * S)],
            fill=FLAME,
        )
    elif kind == "mine":
        d.polygon([(x * S, (y + s) * S), ((x + 10) * S, (y + 6) * S), ((x + 18) * S, (y + 14) * S), ((x + s) * S, (y + s) * S)], fill=(110, 88, 60))
        d.line([(x + 6) * S, (y + 4) * S, (x + 20) * S, (y + 18) * S], fill=INK, width=2 * S)
        d.line([(x + 20) * S, (y + 4) * S, (x + 6) * S, (y + 18) * S], fill=INK, width=2 * S)
    elif kind == "star":
        pts = []
        import math

        for i in range(10):
            r = s // 2 if i % 2 == 0 else s // 5
            a = -math.pi / 2 + i * math.pi / 5
            pts.append(((x + s // 2 + r * math.cos(a)) * S, (y + s // 2 + r * math.sin(a)) * S))
        d.polygon(pts, fill=GOLD)
    elif kind == "shield":
        d.polygon([(x * S, (y + 3) * S), ((x + s) * S, (y + 3) * S), ((x + s) * S, (y + 14) * S), ((x + s // 2) * S, (y + s) * S), (x * S, (y + 14) * S)], fill=TEAL)
        d.polygon([((x + 4) * S, (y + 6) * S), ((x + s - 4) * S, (y + 6) * S), ((x + s - 4) * S, (y + 13) * S), ((x + s // 2) * S, (y + s - 4) * S), ((x + 4) * S, (y + 13) * S)], fill=(255, 255, 255))
    elif kind == "chip":
        d.rectangle([(x + 5) * S, (y + 5) * S, (x + s - 5) * S, (y + s - 5) * S], fill=NAVY)
        for i in range(3):
            d.line([(x + 1) * S, (y + 8 + i * 6) * S, (x + 5) * S, (y + 8 + i * 6) * S], fill=NAVY, width=2 * S)
            d.line([(x + s - 5) * S, (y + 8 + i * 6) * S, (x + s - 1) * S, (y + 8 + i * 6) * S], fill=NAVY, width=2 * S)
        d.rectangle([(x + 10) * S, (y + 10) * S, (x + s - 10) * S, (y + s - 10) * S], fill=GOLD)
    elif kind == "sat":
        d.rectangle([(x + 9) * S, (y + 9) * S, (x + 17) * S, (y + 17) * S], fill=NAVY)
        d.rectangle([x * S, (y + 11) * S, (x + 8) * S, (y + 15) * S], fill=TEAL)
        d.rectangle([(x + 18) * S, (y + 11) * S, (x + s) * S, (y + 15) * S], fill=TEAL)
        d.line([(x + 13) * S, (y + 17) * S, (x + 20) * S, (y + s) * S], fill=RED, width=2 * S)
    elif kind == "lock":
        d.rectangle([(x + 4) * S, (y + 11) * S, (x + s - 4) * S, (y + s) * S], fill=GOLD)
        d.arc([(x + 7) * S, (y + 2) * S, (x + s - 7) * S, (y + 16) * S], 180, 360, fill=INK, width=3 * S)
        d.ellipse([(x + 11) * S, (y + 15) * S, (x + 15) * S, (y + 19) * S], fill=INK)
    elif kind == "coin":
        d.ellipse([x * S, y * S, (x + s) * S, (y + s) * S], fill=GOLD)
        d.text(((x + 7) * S, (y + 5) * S), "$", font=font(SANS_B, 13), fill=(255, 255, 255))
    elif kind == "doc":
        d.rectangle([(x + 4) * S, y * S, (x + s - 4) * S, (y + s) * S], fill=(255, 255, 255), outline=INK, width=2 * S)
        for i in range(3):
            d.line([(x + 7) * S, (y + 7 + i * 6) * S, (x + s - 7) * S, (y + 7 + i * 6) * S], fill=GREY, width=2 * S)
    elif kind == "tent":
        d.polygon([(x * S, (y + s) * S), ((x + s // 2) * S, y * S), ((x + s) * S, (y + s) * S)], fill=TEAL)
        d.polygon([((x + 9) * S, (y + s) * S), ((x + s // 2) * S, (y + 10) * S), ((x + s - 9) * S, (y + s) * S)], fill=(255, 255, 255))
    elif kind == "chess":
        for r in range(3):
            for cc in range(3):
                fill = INK if (r + cc) % 2 == 0 else (255, 255, 255)
                d.rectangle(
                    [(x + cc * 8) * S, (y + r * 8) * S, (x + cc * 8 + 8) * S, (y + r * 8 + 8) * S],
                    fill=fill,
                    outline=GREY,
                )
    elif kind == "ball":
        d.ellipse([x * S, y * S, (x + s) * S, (y + s) * S], fill=(255, 255, 255), outline=INK, width=2 * S)
        d.ellipse([(x + 9) * S, (y + 9) * S, (x + 17) * S, (y + 17) * S], fill=INK)
    else:
        d.ellipse([x * S, y * S, (x + s) * S, (y + s) * S], fill=RED)


def world_strip(d, x, y, w, h):
    """Simplified dotted world map with six continent labels."""
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=NAVY)
    # crude continent blobs as dot clusters (lon/lat -> strip coords)
    blobs = [
        (0.10, 0.30, 0.16, 0.38),  # N America
        (0.22, 0.66, 0.09, 0.26),  # S America
        (0.47, 0.28, 0.10, 0.22),  # Europe
        (0.50, 0.58, 0.12, 0.34),  # Africa
        (0.68, 0.32, 0.20, 0.36),  # Asia
        (0.84, 0.72, 0.10, 0.20),  # Oceania
    ]
    for bx, by, bw, bh in blobs:
        cols = max(2, int(bw * w / 9))
        rows = max(2, int(bh * h / 9))
        for r in range(rows):
            for cc in range(cols):
                if (r * 7 + cc * 3) % 5 == 4:
                    continue
                px = x + (bx + bw * cc / cols) * w
                py = y + (by + bh * r / rows) * h
                d.ellipse([px * S, py * S, (px + 3) * S, (py + 3) * S], fill=(160, 195, 220))
    labels = [
        ("N.AMERICA 10", 0.06),
        ("S.AMERICA 1", 0.20),
        ("EUROPE 5", 0.42),
        ("AFRICA 3", 0.54),
        ("ASIA 16", 0.68),
        ("OCEANIA 1", 0.84),
    ]
    d.rectangle([x * S, (y + h - 16) * S, (x + w) * S, (y + h) * S], fill=NAVY)
    for text, fx in labels:
        d.text(
            ((x + fx * w) * S, (y + h - 14) * S),
            text,
            font=font(SANS_B, 8),
            fill=(255, 255, 255),
        )
    d.text(
        ((x + 8) * S, (y + 5) * S),
        "36 DATED STORIES  •  6 CONTINENTS  •  EVERY STORY SOURCED",
        font=font(SANS_B, 10),
        fill=(245, 197, 66),
    )


# ---------------------------------------------------------------- content
RAIL = [
    ("columns", "6 DEC", "TIMES OF ISRAEL", "Eisenkot faces midnight deadline",
     "Yashar reaches 27 seats, even with Likud; bloc holds 47. He must tell Herzog by 23:59 if he can govern."),
    ("shield", "6 DEC", "REUTERS / AP", "Israel kills Hamas chief Sabih",
     "Pre-dawn Gaza City strike kills the 5th Hamas military chief since 2023. Shifa: 6 dead, 8 wounded."),
    ("shield", "6 DEC", "REUTERS", "Russia hits Kyiv, Kaniv dam; 12 dead",
     "Ballistic missiles strike Kyiv and the Dnipro dam; road closed. 25 cruise missiles, 123 drones fired."),
    ("mine", "6 DEC", "SCMP / PTI", "Pakistan mine: 8 hostages dead",
     "All 7 Reko Diq gunmen killed. India calls Pakistan's 'Indian proxy' claim baseless propaganda."),
]

GRID = [
    ("shield", "6 DEC", "CIA / EUROPE SAYS", "CIA: no peace before spring",
     "Ratcliffe: Putin unlikely to seek a Ukraine deal before spring 2027."),
    ("coin", "6 DEC", "AP / UDN", "Trump warns of 300% tariffs",
     "At the Reagan Library he defends his foreign policy after electoral setbacks and threatens firms not building in the US."),
    ("doc", "6 DEC", "UDN", "Nvidia delays filing; Huang probed",
     "10-Q held over control weaknesses. Huang faces an independent probe."),
    ("lock", "6 DEC", "THE VERGE", "AI models crack crypto maths",
     "OpenAI and Anthropic say unreleased models found flaws in internet cryptography; US told."),
    ("sat", "6 DEC", "REUTERS", "China fires missile from satellite",
     "Shiyan-33 launched a projectile at a ground missile in late October — first known test."),
    ("coin", "6 DEC", "REUTERS", "Japan eyes $18.8B household aid",
     "Tokyo weighs household support of up to $18.8 billion a year as living costs bite."),
    ("doc", "6 DEC", "LTN", "Taiwan premier blocks NT$1T again",
     "Cho refuses countersignature an 11th time, stopping NT$1T+ incl. NT$20,000 handouts."),
    ("columns", "6 DEC", "JAPAN TODAY", "Democrats press Iran-war lever",
     "Shutdown talks give Democrats leverage to curb Trump's Iran war."),
    ("star", "6 DEC", "PBS", "ICE shoots painter in Texas",
     "Jose Marcos Izaguirre, 48, is critical but stable after agents stop his family crew en route to paint a gym."),
    ("doc", "6 DEC", "BBC / SCMP", "Mangione: 'I am not a hero'",
     "Lawyers seek a 25-year maximum as he apologises to the Thompson family before federal sentencing."),
    ("tunnel", "5 DEC ->", "AFP / CCTV", "China tunnel fire kills 26",
     "Truck blaze in the Jikeng Tunnel, Fujian, kills 26, mostly bus passengers, state media reports."),
    ("star", "5 DEC ->", "BBC / AP", "First US execution since 1961",
     "Nidal Hasan faces a Fort Hood firing squad for murdering 13. Trump calls it an act of justice."),
]

SPORT = [
    ("chess", "6 DEC", "CHESS.COM", "Gukesh must win Game 10",
     "White vs Sindarov, trails 3.5-5.5. Nakamura: 'last opportunity'."),
    ("chess", "6 DEC", "CHESS-RESULTS", "London: Nihal, Salem lead 7/7",
     "After round 7 Carlsen sits 6.5; three rounds left tonight."),
    ("ball", "6 DEC", "CRASH.NET", "F1: Norris leads McLaren 1-2",
     "Late in Abu Dhabi finale Norris heads Piastri; Verstappen 3rd."),
    ("ball", "6 DEC", "TNT SPORTS", "Blackpool win 3-0 at Salisbury",
     "Hamilton, Yates, Bowler score in FA Cup round 2."),
]

TICKER = [
    "LONDON: corgis in jumpers honour Queen Elizabeth II (6 DEC)",
    "WALTZ becomes White House press secretary 1 Jan 2027 (6 DEC)",
    "INDIA-CANADA hold CEPA trade talks in New Delhi (6 DEC)",
    "HENNA joins UNESCO heritage list — India's 17th (6 DEC)",
    "INDONESIA pitches $194B pipeline at Bali forum (6 DEC)",
    "INDIA-ANGOLA sign 7 MoUs (6 DEC)",
    "CRICKET: KL Rahul is India's new ODI vice-captain (6 DEC)",
    "HAITI: record 1.5M displaced, UN migration agency (6 DEC)",
    "EBOLA: 12,515 cases, 6,166 deaths; Nigeria countdown to 7 Dec (6 DEC)",
    "AUSTRALIA: surfer, 22, killed by shark at Narooma (6 DEC)",
    "GAMBIA awaits Sunday result; Barrow seeks 3rd term (5 DEC ->)",
    "ECUADOR: El Nino floods kill 1, 3 missing (6 DEC)",
]


def build(out_path):
    img = Image.new("RGB", (W * S, H * S), PAPER)
    d = ImageDraw.Draw(img)
    M = 28

    # masthead
    rule(d, M, W - M, 16, width=3)
    d.text((M * S, 22 * S), "THE SUNDAY WORLD", font=font(COND_XB, 17), fill=NAVY)
    right = "No. 36  •  WORLD EDITION"
    d.text(
        ((W - M) * S - d.textlength(right, font=font(SANS_B, 10)), 26 * S),
        right,
        font=font(SANS_B, 10),
        fill=GREY,
    )
    d.text((M * S, 42 * S), "SUNDAY 6 DECEMBER 2026", font=font(COND_XB, 52), fill=INK)
    d.text(
        (M * S, 96 * S),
        "One page for the whole planet: the day's biggest story first, then 35 more — each dated, each sourced.",
        font=font(SERIF, 12),
        fill=GREY,
    )
    rule(d, M, W - M, 114, width=2)

    # lead
    lx, ly, lw = M, 122, 632
    y = tag(d, lx, ly, "6 DEC", "AP / UKMTO / WSJ  •  LEAD STORY")
    y = text_block(d, lx, y + 2, "HORMUZ IN FLAMES", font(COND_XB, 44), RED, lw, 45, 1)
    y = text_block(
        d, lx, y + 2,
        "Five tankers burn as Iran war widens on Sunday",
        font(SERIF_B, 19), INK, lw, 23, 2,
    )
    scene_hormuz(d, lx, y + 4, lw, 104)
    y = y + 112
    bullets = [
        "IRGC says five tankers exploded during ship-to-ship transfers; AP cannot verify the footage. UKMTO logs 4 incidents off Fujairah.",
        "India-flagged Desh Viraat hit at Fujairah anchorage; 3 crew evacuated. Saudi downs Riyadh-bound missile; Houthis threaten Aramco HQ.",
        "US probes whether friendly fire downed its F-16 near Iran; Tehran claims the rescue drone boat.",
        "Araghchi meets Saudi FM in Doha as Guterres floats a reopening formula tied to Iran's nuclear rights.",
    ]
    for b in bullets:
        d.ellipse([lx * S, (y + 4) * S, (lx + 6) * S, (y + 10) * S], fill=RED)
        y = text_block(d, lx + 12, y, b, font(SANS, 12), INK, lw - 12, 15, 3) + 3

    # rail
    rx, rw = 676, W - M - 676
    ry = 122
    d.text((rx * S, ry * S), "ALSO ON SUNDAY", font=font(COND_XB, 15), fill=NAVY)
    ry += 20
    for kind, tg, src, head, body in RAIL:
        icon(d, kind, rx, ry + 20, 26)
        yy = tag(d, rx + 32, ry, tg, src)
        yy = text_block(d, rx + 32, yy + 1, head, font(SERIF_B, 14), INK, rw - 32, 16, 2)
        yy = text_block(d, rx + 32, yy + 1, body, font(SANS, 11), INK, rw - 32, 13, 4)
        ry = yy + 5
        rule(d, rx, rx + rw, ry, fill=(200, 192, 172))
        ry += 6

    # world strip
    wy = max(y, ry) + 2
    world_strip(d, M, wy, W - 2 * M, 50)
    gy = wy + 54

    # grid 4x3
    col_w = (W - 2 * M - 3 * 14) // 4
    row_h = 78
    for i, (kind, tg, src, head, body) in enumerate(GRID):
        cx = M + (i % 4) * (col_w + 14)
        cy = gy + (i // 4) * row_h
        icon(d, kind, cx, cy + 18, 22)
        yy = tag(d, cx + 27, cy, tg, src)
        yy = text_block(d, cx + 27, yy + 1, head, font(SERIF_B, 12), INK, col_w - 27, 14, 2)
        text_block(d, cx, max(yy + 2, cy + 44), body, font(SANS, 10), INK, col_w, 12, 3)
        if i % 4 != 3:
            d.line(
                [(cx + col_w + 7) * S, cy * S, (cx + col_w + 7) * S, (cy + row_h - 8) * S],
                fill=(200, 192, 172),
                width=S,
            )
    gy = gy + 3 * row_h + 6
    rule(d, M, W - M, gy, width=2)
    gy += 7
    d.text((M * S, gy * S), "SPORT ON SUNDAY", font=font(COND_XB, 15), fill=TEAL)
    gy += 22
    scol = (W - 2 * M - 3 * 14) // 4
    for i, (kind, tg, src, head, body) in enumerate(SPORT):
        cx = M + i * (scol + 14)
        icon(d, kind, cx, gy + 18, 22)
        yy = tag(d, cx + 27, gy, tg, src)
        yy = text_block(d, cx + 27, yy + 1, head, font(SERIF_B, 12), INK, scol - 27, 14, 2)
        text_block(d, cx, max(yy + 2, gy + 44), body, font(SANS, 10), INK, scol, 12, 3)
    gy += 74
    rule(d, M, W - M, gy, width=2)
    gy += 7
    d.text((M * S, gy * S), "AROUND THE WORLD IN 12 LINES", font=font(COND_XB, 13), fill=NAVY)
    gy += 19
    tcol = (W - 2 * M - 14) // 2
    for i, line in enumerate(TICKER):
        cx = M + (i % 2) * (tcol + 14)
        cy = gy + (i // 2) * 13
        d.ellipse([cx * S, (cy + 3) * S, (cx + 5) * S, (cy + 8) * S], fill=GOLD)
        text_block(d, cx + 9, cy, line, font(SANS, 10), INK, tcol - 9, 12, 1)
    gy += 6 * 13 + 3
    rule(d, M, W - M, gy, width=1)
    d.text(
        (M * S, (gy + 5) * S),
        "Sources on every story. '6 DEC' = happened or first reported Sunday 6 Dec 2026 (any time zone); '->' = earlier event carried into Sunday, labelled as background.",
        font=font(SANS, 9),
        fill=GREY,
    )

    img = img.resize((W, H), Image.LANCZOS)
    # Saving the 48-colour palette image directly (not expanded back
    # to RGB) keeps the PNG under the v1 size; at thumbnail size the
    # flat palette reads identically to a full-colour save.
    img = img.quantize(colors=48, method=Image.MEDIANCUT, dither=Image.NONE)
    img.save(out_path, format="PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    target = here / "entry.png"
    build(target)
    print(f"wrote {target} ({target.stat().st_size} bytes)")
