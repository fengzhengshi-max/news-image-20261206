#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page (1024x1024 PNG).

One image, seven verified stories from 6 December 2026, drawn with Pillow
at build time. The shipped entry.png is the output; main.py only copies it.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 24)
NAVY = (18, 33, 61)
NAVY2 = (28, 52, 92)
GOLD = (198, 158, 74)
RED = (178, 34, 34)
TEAL = (15, 118, 110)
RUST = (190, 90, 30)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def centred(draw, cx, y, text, fnt, fill):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text,
              font=fnt, fill=fill)


def draw_lead_scene(d, x, y, w, h):
    """Stylised Strait of Hormuz at dusk: sea, tankers, smoke, jet."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 42, 68))
    # dusk sky gradient bands
    for i, col in enumerate([(58, 48, 66), (84, 58, 58), (122, 74, 52)]):
        d.rectangle([x, y + i * h // 6, x + w, y + (i + 1) * h // 6], fill=col)
    # sun glow
    d.ellipse([x + w - 150, y + 8, x + w - 70, y + 88], fill=(232, 150, 60))
    # sea
    d.rectangle([x, y + h * 2 // 3, x + w, y + h], fill=(16, 44, 66))
    d.line([x, y + h * 2 // 3, x + w, y + h * 2 // 3], fill=(120, 170, 200), width=2)
    # tanker silhouettes with funnels and smoke
    for tx, tw in [(x + 26, 150), (x + 210, 180), (x + 430, 140)]:
        top = y + h * 2 // 3 - 34
        d.rectangle([tx, top, tx + tw, y + h * 2 // 3 + 26], fill=(10, 14, 20))
        d.rectangle([tx + tw - 34, top - 22, tx + tw - 12, top], fill=(10, 14, 20))
        d.ellipse([tx + tw - 30, top - 52, tx + tw - 2, top - 24],
                  fill=(150, 150, 150))
        d.ellipse([tx + tw - 44, top - 78, tx + tw - 8, top - 46],
                  fill=(120, 120, 120))
    # jet silhouette crossing the sky: fuselage, swept wings, tail
    jx, jy = x + 60, y + 30
    d.polygon([(jx, jy), (jx + 88, jy + 6), (jx + 96, jy + 10),
               (jx, jy + 12)], fill=(8, 8, 10))
    d.polygon([(jx + 34, jy + 2), (jx + 52, jy - 14), (jx + 60, jy + 4)],
              fill=(8, 8, 10))
    d.polygon([(jx + 30, jy + 10), (jx + 44, jy + 22), (jx + 52, jy + 10)],
              fill=(8, 8, 10))
    d.polygon([(jx + 84, jy + 2), (jx + 94, jy - 8), (jx + 96, jy + 6)],
              fill=(8, 8, 10))
    d.line([jx, jy + 6, jx - 34, jy + 10], fill=(240, 200, 120), width=2)


def story_card(d, x, y, w, h, kicker, colour, headline, body, glyph):
    d.rounded_rectangle([x, y, x + w, y + h], radius=10,
                        fill=(255, 255, 255),
                        outline=(205, 198, 186), width=2)
    d.rounded_rectangle([x, y, x + w, y + 34], radius=10, fill=colour)
    d.rectangle([x, y + 22, x + w, y + 34], fill=colour)
    d.text((x + 12, y + 7), kicker, font=font(SANS_B, 17), fill=(255, 255, 255))
    glyph(d, x + w - 44, y + 4)
    f_head = font(SERIF_B, 25)
    lines = wrap(d, headline, f_head, w - 24)
    yy = y + 44
    for ln in lines[:2]:
        d.text((x + 12, yy), ln, font=f_head, fill=INK)
        yy += 30
    f_body = font(SANS, 18)
    for ln in wrap(d, body, f_body, w - 24)[:3]:
        d.text((x + 12, yy), ln, font=f_body, fill=(64, 64, 70))
        yy += 23


def glyph_dome(d, x, y):
    d.polygon([(x + 4, y + 22), (x + 20, y + 4), (x + 36, y + 22)],
              fill=(255, 255, 255))
    d.rectangle([x + 2, y + 22, x + 38, y + 28], fill=(255, 255, 255))


def glyph_star(d, x, y):
    cx, cy, r = x + 18, y + 15, 13
    pts = []
    for i in range(10):
        ang = -90 + i * 36
        rr = r if i % 2 == 0 else r * 0.45
        import math
        pts.append((cx + rr * math.cos(math.radians(ang)),
                    cy + rr * math.sin(math.radians(ang))))
    d.polygon(pts, fill=(255, 255, 255))


def glyph_mountain(d, x, y):
    d.polygon([(x, y + 26), (x + 16, y + 2), (x + 26, y + 18),
               (x + 34, y + 8), (x + 40, y + 26)], fill=(255, 255, 255))


def glyph_wave(d, x, y):
    for yy in (y + 8, y + 18):
        d.arc([x, yy, x + 40, yy + 16], 180, 360, fill=(255, 255, 255), width=3)


def glyph_yen(d, x, y):
    d.text((x + 8, y + 2), "\u00a5", font=font(SANS_B, 26),
           fill=(255, 255, 255))


def glyph_chess(d, x, y):
    d.ellipse([x + 12, y + 2, x + 28, y + 16], fill=(255, 255, 255))
    d.polygon([(x + 8, y + 28), (x + 32, y + 28), (x + 26, y + 14),
               (x + 14, y + 14)], fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 124], fill=GOLD)
    centred(d, W // 2, 14, "THE WORLD IN ONE PAGE", font(SERIF_B, 52),
            (255, 255, 255))
    centred(d, W // 2, 76, "SUNDAY  \u00b7  6 DECEMBER 2026  \u00b7  WORLD NEWS",
            font(SANS_B, 24), GOLD)

    # ---- lead story: Gulf on edge ----
    lx, ly, lw, lh = 24, 140, W - 48, 300
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=12, fill=NAVY2)
    draw_lead_scene(d, lx + 12, ly + 12, 560, lh - 24)
    d.text((lx + 596, ly + 18), "MIDDLE EAST", font=font(SANS_B, 19),
           fill=(240, 180, 90))
    f_lead = font(SERIF_B, 46)
    yy = ly + 48
    for ln in wrap(d, "Gulf on edge", f_lead, lw - 620):
        d.text((lx + 596, yy), ln, font=f_lead, fill=(255, 255, 255))
        yy += 54
    f_sub = font(SANS, 21)
    lead_body = ("F-16 down over the Strait of Hormuz. Fires aboard "
                 "five oil tankers. A Riyadh-bound missile shot down "
                 "as Iran warns US bases are fair game.")
    for ln in wrap(d, lead_body, f_sub, lw - 620):
        d.text((lx + 596, yy), ln, font=f_sub, fill=(214, 222, 235))
        yy += 27
    yy += 8
    d.line([lx + 596, yy, lx + lw - 16, yy], fill=(90, 110, 150), width=1)
    yy += 12
    f_plus = font(SANS, 18)
    for ln in wrap(d, "Also: Trump defends his foreign policy in a "
                      "Reagan Library speech.", f_plus, lw - 620):
        d.text((lx + 596, yy), ln, font=f_plus, fill=(240, 180, 90))
        yy += 24

    # ---- story grid: 2 columns x 3 rows ----
    gx, gy = 24, 456
    cw, ch, gap = (W - 48 - 16) // 2, 152, 14
    cards = [
        ("WASHINGTON", NAVY2, "Waltz to the podium",
         "Trump names UN envoy Mike Waltz press secretary from 1 January.",
         glyph_dome),
        ("TEXAS", RED, "Justice, by firing squad",
         "Fort Hood gunman Nidal Hasan executed; Trump calls it justice.",
         glyph_star),
        ("PAKISTAN", RUST, "Siege ends in blood",
         "Reko Diq mine attack over: militants killed, eight hostages dead.",
         glyph_mountain),
        ("GAZA", TEAL, "Floods swamp the tents",
         "Rising water deepens health risks; UN condemns church attacks.",
         glyph_wave),
        ("TOKYO", (34, 94, 68), "$18.8bn for households",
         "Japan weighs yearly support to ease the cost of living.",
         glyph_yen),
        ("CULTURE & SPORT", (96, 58, 120), "Henna makes history",
         "UNESCO lists henna; Gukesh draws Game 8 of the chess crown.",
         glyph_chess),
    ]
    for i, (kick, col, head, body, glyph) in enumerate(cards):
        cx = gx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (ch + gap)
        story_card(d, cx, cy, cw, ch, kick, col, head, body, glyph)

    # ---- footer ----
    fy = gy + 3 * ch + 2 * gap + 12
    d.line([24, fy, W - 24, fy], fill=(180, 172, 158), width=2)
    centred(d, W // 2, fy + 10,
            "All events of 6 December 2026  \u00b7  Sources: AP, Reuters, AFP, "
            "CCTV, Xinhua, UN News", font(SANS, 17), (90, 88, 82))
    centred(d, W // 2, fy + 36,
            "And finally: corgis in Christmas jumpers parade through London "
            "for the late Queen.", font(SANS, 17), (120, 100, 60))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
