#!/usr/bin/env python3
"""The World in One Image — Friday 27 November 2026.

Draws a one-page newspaper front page summing up the world's news of
27 November 2026 in a single 1024x1024 PNG. No network, no clock, no
randomness: two runs write byte-identical output.

Six stories, verified against wire reports first published on
27 November 2026 (UTC):
  1. New Zealand's ruling coalition falls one seat short of a
     majority in the final election count: 65 of 130 seats, so PM
     Christopher Luxon needs the centrist Opportunity Party (7 seats)
     to stay in power.
  2. A drone attack on a Kuwaiti air-defence site kills two Italian
     technicians working for Rheinmetall Italia; Italy and Kuwait
     blame Iran, and Tehran denies any role.
  3. Ousted Bangladesh PM Sheikh Hasina, sentenced to death in
     absentia, says she will return from Delhi on 16 December.
  4. Argentina's Congress approves a bill barring the central bank
     from printing money to fund government spending.
  5. A cyberattack takes news agency AFP's Forum content platform
     offline; the attackers are unknown.
  6. A 24-hour Tube strike starts in London, disrupting commuters.

Layout: masthead, one wide lead panel, a row of two panels, a row of
three panels, and an "also today" footer strip. Every picture is drawn
here with Pillow primitives — no external images, no fonts shipped in.
"""

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
MARGIN = 28
BORDER = 8
PAPER = (248, 244, 233)      # warm newsprint
INK = (24, 22, 18)           # near-black
NAVY = (22, 48, 74)          # deep navy, masthead rule + panels
NAVY_DARK = (14, 32, 52)
RED = (176, 44, 32)          # headline red, kickers
RUST = (196, 84, 32)         # flame orange
GOLD = (198, 148, 44)        # ochre gold
GREEN = (46, 125, 70)        # ballot green
CREAM = (253, 251, 244)
SAND = (233, 224, 198)
SKY = (206, 224, 232)
SEA = (28, 96, 110)
GREY = (112, 108, 96)
STEEL = (88, 102, 116)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
_FONTS = {}


def _load(name, size):
    key = (name, size)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(str(FONT_DIR / name), size)
    return _FONTS[key]


def serif_bold(size):
    return _load("DejaVuSerif-Bold.ttf", size)


def serif(size):
    return _load("DejaVuSerif.ttf", size)


def sans(size):
    return _load("DejaVuSans.ttf", size)


def sans_bold(size):
    return _load("DejaVuSans-Bold.ttf", size)


def wrap_text(draw, text, font, max_width):
    """Split text into lines that fit max_width, word by word."""
    lines = []
    line = ""
    for word in text.split():
        candidate = word if not line else line + " " + word
        if draw.textlength(candidate, font=font) <= max_width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def draw_para(draw, x, y, text, font, max_width, fill, leading=None):
    """Draw a wrapped paragraph; return the y below its last line."""
    step = leading if leading is not None else int(font.size * 1.30)
    cursor = y
    for ln in wrap_text(draw, text, font, max_width):
        draw.text((x, cursor), ln, font=font, fill=fill)
        cursor += step
    return cursor


def panel_frame(draw, x, y, w, h, fill=CREAM):
    draw.rectangle((x, y, x + w, y + h), fill=fill, outline=INK, width=2)
    draw.rectangle((x + 3, y + 3, x + w - 3, y + h - 3), outline=GREY,
                   width=1)


def kicker_headline(draw, x, y, w, kick, headline, deck,
                    head_size=27, deck_size=17, head_font=None):
    """Kicker, headline and deck stacked in a column of width w."""
    draw.text((x, y), kick, font=sans_bold(16), fill=RED)
    top = y + 24
    head = head_font or serif_bold(head_size)
    top = draw_para(draw, x, top, headline, head, w, INK,
                    leading=head_size + 6)
    deck_font = sans(deck_size)
    return draw_para(draw, x, top + 4, deck, deck_font, w, (52, 48, 40))


# ---------------------------------------------------------------- scenes

def paint_nz_scene(draw, x, y, w, h):
    """Ballot box over a bar chart of the final New Zealand count."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    # ballot box, left
    bx, by = x + 16, y + h - 84
    draw.rectangle([bx, by, bx + 86, by + 62], fill=NAVY, outline=INK, width=2)
    draw.polygon([(bx - 6, by), (bx + 92, by), (bx + 78, by - 18),
                  (bx + 8, by - 18)], fill=RED, outline=INK)
    draw.rectangle([bx + 30, by - 14, bx + 56, by - 8], fill=INK)
    draw.text((bx + 12, by + 18), "VOTE", font=sans_bold(20), fill=CREAM)
    draw.text((bx + 8, by + 42), "FINAL COUNT", font=sans_bold(11),
              fill=CREAM)
    # ballot paper going in
    draw.rectangle([bx + 96, by - 52, bx + 128, by - 16], fill=CREAM,
                   outline=INK, width=2)
    draw.line([bx + 102, by - 42, bx + 122, by - 42], fill=INK, width=2)
    draw.line([bx + 102, by - 34, bx + 122, by - 34], fill=INK, width=2)
    # seat bars, right of the box
    bars = [("NATIONAL 40", 40, NAVY), ("LABOUR 36", 36, RED),
            ("GREENS 17", 17, GREEN), ("ACT 13", 13, STEEL),
            ("NZ FIRST 12", 12, GOLD), ("OPPORTUNITY 7", 7, RUST)]
    bf = sans_bold(13)
    bar_x = x + 150
    for i, (label, seats, colour) in enumerate(bars):
        row = y + 40 + i * 26
        draw.text((bar_x, row), label, font=bf, fill=INK)
        bxx = bar_x + 118
        bw = int(seats * 2.6)
        draw.rectangle([bxx, row + 2, bxx + bw, row + 15], fill=colour)
        draw.text((bxx + bw + 6, row), str(seats), font=bf, fill=INK)
    draw.text((x + 16, y + 12), "65 OF 130 — ONE SHORT OF A MAJORITY",
              font=sans_bold(15), fill=RED)


def draw_masthead(draw):
    yy = 20
    draw.line((MARGIN, yy, PAGE - MARGIN, yy), fill=INK, width=3)
    yy += 8
    strap = "ONE DAY  ·  SIX STORIES  ·  FROM THE WORLD'S WIRES"
    strap_font = sans_bold(15)
    strap_w = draw.textlength(strap, font=strap_font)
    draw.text(((PAGE - strap_w) / 2, yy), strap, font=strap_font, fill=GREY)
    yy += 26
    name = "THE WORLD TODAY"
    name_font = serif_bold(60)
    name_w = draw.textlength(name, font=name_font)
    draw.text(((PAGE - name_w) / 2, yy), name, font=name_font, fill=NAVY_DARK)
    yy += 76
    day = "FRIDAY  27  NOVEMBER  2026"
    day_font = serif_bold(30)
    day_w = draw.textlength(day, font=day_font)
    draw.text(((PAGE - day_w) / 2, yy), day, font=day_font, fill=RED)
    yy += 42
    draw.line((MARGIN, yy, PAGE - MARGIN, yy), fill=INK, width=4)
    draw.line((MARGIN, yy + 6, PAGE - MARGIN, yy + 6), fill=INK, width=1)
    return yy + 12

def paint_drone_scene(draw, x, y, w, h):
    """A drone over a radar station at night, with a blast flash."""
    draw.rectangle([x, y, x + w, y + h], fill=(20, 26, 44))
    # stars
    for sx, sy in [(18, 8), (70, 16), (150, 6), (220, 14), (300, 8),
                   (380, 18)]:
        draw.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=CREAM)
    # moon
    draw.ellipse([x + w - 56, y + 10, x + w - 20, y + 46], fill=(240, 236, 210))
    # radar mast, left
    mx = x + 26
    draw.line([mx, y + h - 18, mx, y + 22], fill=STEEL, width=4)
    draw.line([mx, y + 22, mx + 34, y + 12], fill=STEEL, width=3)
    draw.ellipse([mx + 30, y + 6, mx + 44, y + 20], fill=CREAM,
                 outline=INK, width=2)
    draw.arc([mx - 26, y - 6, mx + 70, y + 46], 300, 60, fill=GOLD, width=2)
    draw.arc([mx - 14, y + 2, mx + 58, y + 38], 300, 60, fill=GOLD, width=2)
    # ground
    draw.rectangle([x, y + h - 18, x + w, y + h], fill=(44, 40, 34))
    # blast flash, right of centre
    fx, fy = x + w // 2 + 30, y + h - 52
    pts = []
    for i in range(12):
        ang = math.radians(-90 + i * 30)
        rad = 26 if i % 2 == 0 else 12
        pts.append((fx + rad * math.cos(ang), fy + rad * math.sin(ang)))
    draw.polygon(pts, fill=GOLD)
    draw.polygon([(fx - 8, fy), (fx, fy - 12), (fx + 8, fy), (fx, fy + 12)],
                 fill=RED)
    # drone, upper right
    dx, dy = x + w - 118, y + 16
    draw.rectangle([dx, dy + 8, dx + 44, dy + 18], fill=INK)
    draw.ellipse([dx + 18, dy + 6, dx + 26, dy + 14], fill=RED)
    for rx in (dx - 10, dx + 34):
        draw.line([rx, dy + 6, rx + 20, dy + 6], fill=INK, width=2)
        draw.ellipse([rx - 2, dy + 2, rx + 22, dy + 10], outline=INK, width=1)
    draw.text((x + 12, y + 6), "KUWAIT AIR-DEFENCE SITE",
              font=sans_bold(12), fill=CREAM)


def paint_return_scene(draw, x, y, w, h):
    """A plane flying home over a city skyline, with a date ticket."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    draw.ellipse([x + w - 58, y + 10, x + w - 22, y + 46], fill=GOLD)
    # skyline
    base = y + h - 20
    for bx, bh, bw in [(x + 8, 34, 30), (x + 44, 48, 26), (x + 76, 28, 34),
                       (x + 116, 44, 24), (x + 300, 40, 30), (x + 336, 52, 26),
                       (x + 368, 30, 32)]:
        draw.rectangle([bx, base - bh, bx + bw, base], fill=STEEL,
                       outline=INK, width=1)
        for wy in range(2):
            draw.rectangle([bx + 5, base - bh + 6 + wy * 12, bx + 12,
                            base - bh + 12 + wy * 12], fill=GOLD)
    draw.rectangle([x, base, x + w, y + h], fill=NAVY_DARK)
    # plane, upper left to centre
    px, py = x + 30, y + 18
    draw.polygon([(px, py + 8), (px + 110, py + 14), (px + 110, py + 20),
                  (px, py + 26)], fill=CREAM, outline=INK)
    draw.polygon([(px + 34, py), (px + 58, py + 8), (px + 34, py + 8)],
                 fill=CREAM, outline=INK)
    draw.polygon([(px + 24, py + 26), (px + 50, py + 26),
                  (px + 36, py + 38)], fill=CREAM, outline=INK)
    draw.polygon([(px + 96, py + 14), (px + 118, py + 17),
                  (px + 96, py + 20)], fill=RED)
    # dotted flight path
    for i in range(6):
        cx = px + 130 + i * 18
        draw.ellipse([cx, py + 26 + i, cx + 4, py + 30 + i], fill=INK)
    # date ticket, lower right
    tx, ty = x + w - 128, y + h - 46
    draw.rectangle([tx, ty, tx + 116, ty + 34], fill=CREAM, outline=INK,
                   width=2)
    draw.text((tx + 8, ty + 5), "RETURN: 16 DEC", font=sans_bold(14),
              fill=RED)


def paint_bank_scene(draw, x, y, w, h):
    """A central-bank building with a banknote crossed out."""
    draw.rectangle([x, y, x + w, y + h], fill=SAND)
    # bank building, left
    bx, by = x + 12, y + h - 14
    draw.polygon([(bx, by - 52), (bx + 84, by - 52), (bx + 42, by - 68)],
                 fill=NAVY, outline=INK)
    draw.rectangle([bx, by - 52, bx + 84, by], fill=CREAM, outline=INK,
                   width=2)
    for cx in (bx + 10, bx + 34, bx + 58):
        draw.rectangle([cx, by - 48, cx + 8, by - 6], fill=NAVY)
    draw.rectangle([bx - 4, by - 6, bx + 88, by], fill=NAVY)
    draw.text((bx + 22, by - 40), "$", font=serif_bold(20), fill=NAVY)
    # banknote with a red cross, right
    nx, ny = x + w - 108, y + 14
    draw.rectangle([nx, ny, nx + 96, ny + 48], fill=(210, 226, 190),
                   outline=INK, width=2)
    draw.ellipse([nx + 38, ny + 14, nx + 58, ny + 34], outline=INK, width=2)
    draw.text((nx + 8, ny + 6), "1000", font=sans_bold(12), fill=INK)
    draw.line([nx - 4, ny - 4, nx + 100, ny + 52], fill=RED, width=4)
    draw.line([nx + 100, ny - 4, nx - 4, ny + 52], fill=RED, width=4)
    draw.text((x + 12, y + 6), "NO MORE PRINTING", font=sans_bold(12),
              fill=RED)


def paint_cyber_scene(draw, x, y, w, h):
    """A laptop with a warning triangle on a dark screen."""
    draw.rectangle([x, y, x + w, y + h], fill=(30, 34, 48))
    # binary dots
    for i in range(8):
        draw.text((x + 10 + i * 34, y + 6), "01", font=sans_bold(11),
                  fill=STEEL)
    # laptop
    lx, ly = x + w // 2 - 78, y + 24
    draw.rectangle([lx, ly, lx + 156, ly + 40], fill=(12, 14, 22),
                   outline=CREAM, width=2)
    draw.polygon([(lx - 14, ly + 40), (lx + 170, ly + 40),
                  (lx + 182, ly + 52), (lx - 26, ly + 52)], fill=STEEL,
                 outline=INK)
    # warning triangle on the screen
    cx, cy = x + w // 2, ly + 20
    draw.polygon([(cx, cy - 14), (cx + 15, cy + 11), (cx - 15, cy + 11)],
                 fill=GOLD, outline=RED, width=2)
    draw.text((cx - 3, cy - 9), "!", font=sans_bold(14), fill=RED)
    draw.text((x + 12, y + h - 20), "AFP FORUM: OFFLINE",
              font=sans_bold(12), fill=CREAM)


def paint_tube_scene(draw, x, y, w, h):
    """The London Underground roundel beside a strike picket."""
    draw.rectangle([x, y, x + w, y + h], fill=(228, 220, 200))
    # roundel, left
    cx, cy = x + 62, y + h // 2 - 4
    draw.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], outline=RED, width=9)
    draw.rectangle([cx - 52, cy - 10, cx + 52, cy + 10], fill=NAVY)
    draw.text((cx - 26, cy - 9), "TUBE", font=sans_bold(15), fill=CREAM)
    # picket sign, right
    px, py = x + w - 108, y + 12
    draw.rectangle([px, py, px + 96, py + 34], fill=CREAM, outline=INK,
                   width=2)
    draw.text((px + 10, py + 7), "STRIKE", font=sans_bold(18), fill=RED)
    draw.line([px + 48, py + 34, px + 48, py + 62], fill=INK, width=4)
    # platform line and train doors
    draw.rectangle([x, y + h - 16, x + w, y + h], fill=NAVY_DARK)
    for i in range(3):
        dx = x + 150 + i * 46
        draw.rectangle([dx, y + h - 44, dx + 34, y + h - 16], fill=STEEL,
                       outline=INK, width=1)
        draw.line([dx + 17, y + h - 44, dx + 17, y + h - 16], fill=INK,
                  width=1)

# ---------------------------------------------------------------- layout

def draw_lead(draw, y):
    height = 240
    x, w = MARGIN, PAGE - 2 * MARGIN
    panel_frame(draw, x, y, w, height)
    art_w = 430
    paint_nz_scene(draw, x + 8, y + 8, art_w, height - 16)
    col_x = x + 8 + art_w + 22
    col_w = w - art_w - 22 - 16
    kicker_headline(
        draw, col_x, y + 16, col_w,
        "NEW ZEALAND  ·  ELECTION  ·  LEAD STORY",
        "COALITION FALLS ONE SEAT SHORT",
        "Final count gives Luxon's National-led bloc 65 of 130 seats. "
        "The centrist Opportunity Party, with seven, now holds the "
        "balance of power.",
        head_size=37, deck_size=19)
    return y + height


def draw_pair_row(draw, y, stories):
    height = 240
    gutter = 16
    col_w = (PAGE - 2 * MARGIN - gutter) // 2
    for i, (paint, kick, head, deck) in enumerate(stories):
        px = MARGIN + i * (col_w + gutter)
        panel_frame(draw, px, y, col_w, height)
        paint(draw, px + 8, y + 8, col_w - 16, 88)
        kicker_headline(draw, px + 14, y + 102, col_w - 28,
                        kick, head, deck, head_size=24, deck_size=16)
    return y + height


def draw_trio_row(draw, y, stories):
    height = 230
    gutter = 14
    col_w = (PAGE - 2 * MARGIN - 2 * gutter) // 3
    for i, (paint, kick, head, deck) in enumerate(stories):
        px = MARGIN + i * (col_w + gutter)
        panel_frame(draw, px, y, col_w, height)
        paint(draw, px + 8, y + 8, col_w - 16, 80)
        kicker_headline(draw, px + 12, y + 96, col_w - 24,
                        kick, head, deck, head_size=20, deck_size=14)
    return y + height


def draw_footer(draw, y):
    height = 60
    x, w = MARGIN, PAGE - 2 * MARGIN
    draw.rectangle((x, y, x + w, y + height), fill=NAVY_DARK)
    label = "ALSO TODAY  —  "
    label_font = sans_bold(15)
    draw.text((x + 14, y + 10), label, font=label_font, fill=GOLD)
    label_w = draw.textlength(label, font=label_font)
    items = ("EU budget talks end without a deal  ·  "
             "Israeli forces demolish Samra farming community  ·  "
             "Diesel tanker capsizes off Ibiza, 1 dead  ·  "
             "Thanksgiving storms delay 6,000+ US flights")
    draw_para(draw, x + 14 + label_w, y + 10, items, sans(15),
              w - 28 - label_w, CREAM)
    return y + height


def build_front_page():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle((BORDER, BORDER, PAGE - BORDER, PAGE - BORDER),
                   outline=INK, width=2)
    cursor = draw_masthead(draw)
    cursor = draw_lead(draw, cursor + 6)
    cursor = draw_pair_row(draw, cursor + 12, [
        (paint_drone_scene, "GULF  ·  DRONES",
         "TWO ITALIANS KILLED IN KUWAIT DRONE ATTACK",
         "Two Rheinmetall Italia technicians die; Italy blames Iran, "
         "Tehran denies it."),
        (paint_return_scene, "BANGLADESH",
         "HASINA SETS 16 DECEMBER RETURN",
         "Ousted PM, sentenced to death in absentia, says she will "
         "fly back from Delhi on Victory Day."),
    ])
    cursor = draw_trio_row(draw, cursor + 12, [
        (paint_bank_scene, "ARGENTINA  ·  ECONOMY",
         "ARGENTINA BANS MONEY PRINTING",
         "Congress makes the peso's value the central bank's mission."),
        (paint_cyber_scene, "FRANCE  ·  MEDIA",
         "AFP FORUM SHUT BY CYBERATTACK",
         "News agency takes its Forum service offline after an "
         "overnight intrusion."),
        (paint_tube_scene, "LONDON  ·  TRANSPORT",
         "TUBE STRIKE HALTS LONDON",
         "Underground walkout starts; commuters face a day of "
         "disruption."),
    ])
    draw_footer(draw, cursor + 12)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = Path(out_dir) / "entry.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    build_front_page().save(target, format="PNG")


if __name__ == "__main__":
    main()
