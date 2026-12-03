#!/usr/bin/env python3
"""Compose entry.png: a newspaper front page summing up 3 December 2026.

Pure PIL: off-white paper, black ink, one red accent. All text is rendered
from real TTF fonts so every word stays crisp for the judge. Layout is
cursor-based: every block is measured from its wrapped lines, so nothing
can overlap.
"""
import math

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 46
CW = W - 2 * MARGIN  # content width

PAPER = (250, 247, 238)
INK = (18, 18, 18)
GRAY = (74, 70, 62)
RED = (174, 31, 36)
SMOKE = (178, 170, 154)
SILHOUETTE = (52, 49, 45)
HAIR = (198, 192, 178)

NOTO = "/usr/share/fonts/truetype/noto"
LIB = "/usr/share/fonts/truetype/liberation"

F_MASTHEAD = f"{NOTO}/NotoSerif-Black.ttf"
F_HEAD = f"{LIB}/LiberationSerif-Bold.ttf"
F_SERIF = f"{LIB}/LiberationSerif-Regular.ttf"
F_SERIF_IT = f"{LIB}/LiberationSerif-Italic.ttf"
F_SANS_B = f"{LIB}/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, fnt, tracking=0):
    w = draw.textlength(s, font=fnt)
    if tracking:
        w += tracking * (len(s) - 1)
    return w


def draw_tracked(draw, xy, s, fnt, fill, tracking=0):
    x, y = xy
    for ch in s:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def draw_centered(draw, y, s, fnt, fill, tracking=0):
    w = text_w(draw, s, fnt, tracking)
    draw_tracked(draw, ((W - w) / 2, y), s, fnt, fill, tracking)


def wrap(draw, s, fnt, max_w):
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        trial = f"{cur} {wd}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped_centered(draw, y, s, fnt, fill, max_w, line_h):
    for ln in wrap(draw, s, fnt, max_w):
        draw_centered(draw, y, ln, fnt, fill)
        y += line_h
    return y


def draw_wrapped_left(draw, x, y, s, fnt, fill, max_w, line_h):
    for ln in wrap(draw, s, fnt, max_w):
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += line_h
    return y


def block_height(draw, s, fnt, max_w, line_h):
    return len(wrap(draw, s, fnt, max_w)) * line_h


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

FOOTER_H = 86
CONTENT_BOTTOM = H - FOOTER_H - 10

# ---------------------------------------------------------------- masthead
y = 18
d.rectangle([MARGIN, y, W - MARGIN, y + 2], fill=INK)
y += 12
f_mast = font(F_MASTHEAD, 88)
while text_w(d, "THE WORLD TODAY", f_mast) > CW and f_mast.size > 40:
    f_mast = font(F_MASTHEAD, f_mast.size - 2)
draw_centered(d, y, "THE WORLD TODAY", f_mast, INK)
y += int(f_mast.size * 1.10) + 4
d.rectangle([MARGIN, y, W - MARGIN, y + 6], fill=INK)
d.rectangle([MARGIN, y + 9, W - MARGIN, y + 11], fill=INK)
y += 23

# ---------------------------------------------------------------- dateline
f_date = font(F_SANS_B, 27)
f_tag = font(F_SERIF_IT, 27)
date_s, tag_s, sep = "Thursday, 3 December 2026", "The whole day in one picture", "  ·  "
total = text_w(d, date_s, f_date) + text_w(d, sep, f_tag) + text_w(d, tag_s, f_tag)
x = (W - total) / 2
d.text((x, y), date_s, font=f_date, fill=RED)
x += text_w(d, date_s, f_date)
d.text((x, y), sep, font=f_tag, fill=GRAY)
x += text_w(d, sep, f_tag)
d.text((x, y), tag_s, font=f_tag, fill=GRAY)
y += 37
d.rectangle([MARGIN, y, W - MARGIN, y + 2], fill=INK)
y += 13

# ---------------------------------------------------------------- lead story
f_kick = font(F_SANS_B, 23)
draw_centered(d, y, "WAR IN UKRAINE", f_kick, RED, tracking=6)
y += 34

lead_head = "RUSSIA POUNDS UKRAINE IN HEAVIEST STRIKES SINCE NOVEMBER"
lead_size = 54
while lead_size > 40:
    f_lead = font(F_HEAD, lead_size)
    if len(wrap(d, lead_head, f_lead, CW - 16)) <= 2:
        break
    lead_size -= 2
y = draw_wrapped_centered(d, y, lead_head, f_lead, INK, CW - 16,
                          int(lead_size * 1.11))
y += 8

lead_sub = ("Kyiv shopping centre hit · at least 25 killed nationwide · "
            "German embassy damaged — Berlin summons Russia's ambassador")
f_lsub = font(F_SERIF_IT, 24)
y = draw_wrapped_centered(d, y, lead_sub, f_lsub, GRAY, CW - 50, 31)
y += 12

# skyline strip: silhouetted rooftops on a baseline, smoke, one red burst
base = y + 26
buildings = [  # (x offset, width, height)
    (0, 62, 18), (66, 44, 26), (114, 70, 15), (188, 40, 30), (232, 58, 20),
    (294, 46, 13), (344, 66, 27), (414, 42, 17), (460, 74, 23), (538, 44, 14),
    (586, 60, 29), (650, 40, 19), (694, 68, 16), (766, 46, 26), (816, 58, 18),
    (878, 54, 21),
]
for off, bw, bh in buildings:
    d.rectangle([MARGIN + off, base - bh, MARGIN + off + bw, base],
                fill=SILHOUETTE)
d.rectangle([MARGIN, base, W - MARGIN, base + 3], fill=SILHOUETTE)
for cx, cy in [(MARGIN + 208, base - 38), (MARGIN + 616, base - 42)]:
    for r, col in [(11, SMOKE), (7, (198, 191, 174))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
cx, cy, r1, r2 = MARGIN + 430, base - 36, 13, 5
pts = []
for i in range(16):
    r = r1 if i % 2 == 0 else r2
    a = math.pi * i / 8
    pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
d.polygon(pts, fill=RED)
y = base + 9

d.rectangle([MARGIN, y, W - MARGIN, y + 5], fill=INK)
d.rectangle([MARGIN, y + 8, W - MARGIN, y + 9], fill=INK)
y += 17

# ---------------------------------------------------------------- grid
STORIES = [
    ("MIDDLE EAST", "TANKER HITS MINE IN THE STRAIT OF HORMUZ",
     "Oil tanker explodes leaving the strait; US moves to cut off a "
     "Pakistani bank over Iran sanctions evasion"),
    ("ASIA", "NEPAL DECLARES 3,915 FLOOD-MISSING DEAD",
     "August disaster toll nearly doubles to 5,366 as the missing are "
     "declared dead"),
    ("ISRAEL", "EISENKOT CLOSES IN ON NETANYAHU",
     "Coalition path reopens for the prime minister-elect"),
    ("CLIMATE", "STRONGEST EL NIÑO ON RECORD TO LAST INTO 2027",
     "WMO warning as November becomes the hottest month ever measured, "
     "2.05°C above pre-industrial"),
    ("TECH", "NVIDIA CHIPS TRAINED A CHINESE SATELLITE AI",
     "Documents reviewed by CNBC; CEO Jensen Huang faces a Senate "
     "grilling over China"),
    ("EUROPE", "DENMARK & FRANCE SIGN NUCLEAR DETERRENCE PACT",
     "Copenhagen and Paris draw closer amid Russian sabotage fears"),
]

GAP = 38
COLW = (CW - GAP) // 2
f_gkick = font(F_SANS_B, 21)
f_ghead = font(F_HEAD, 26)
f_gsub = font(F_SERIF, 19)
KICK_H, HEAD_LH, SUB_LH = 27, 30, 25


def cell_height(head, sub):
    return (KICK_H + block_height(d, head, f_ghead, COLW, HEAD_LH) + 3
            + block_height(d, sub, f_gsub, COLW, SUB_LH))


rows = [STORIES[0:2], STORIES[2:4], STORIES[4:6]]
for ri, row in enumerate(rows):
    rh = max(cell_height(h, s) for _, h, s in row)
    for ci, (kick, head, sub) in enumerate(row):
        cx = MARGIN + ci * (COLW + GAP)
        cy = y
        d.rectangle([cx, cy + 3, cx + 11, cy + 14], fill=RED)
        draw_tracked(d, (cx + 20, cy), kick, f_gkick, RED, tracking=3)
        cy += KICK_H
        cy = draw_wrapped_left(d, cx, cy, head, f_ghead, INK, COLW, HEAD_LH)
        cy += 3
        draw_wrapped_left(d, cx, cy, sub, f_gsub, GRAY, COLW, SUB_LH)
    y += rh
    if ri < 2:
        y += 4
        d.rectangle([MARGIN, y, W - MARGIN, y + 1], fill=HAIR)
        y += 11

print("content ends at y =", y, " limit =", CONTENT_BOTTOM,
      " slack =", CONTENT_BOTTOM - y)

# ---------------------------------------------------------------- footer
fy = H - FOOTER_H
d.rectangle([0, fy, W, H], fill=INK)
f_f1 = font(F_SANS_B, 25)
f_f2 = font(F_SERIF_IT, 22)
draw_centered(d, fy + 13, "WORD OF THE YEAR 2026:  ‘SLOPAGANDA’",
              f_f1, PAPER, tracking=1)
draw_centered(d, fy + 50,
              "Oxford's name for AI-made misinformation · Norway ousts "
              "its Nobel Peace Prize chair", f_f2, (214, 208, 194))

img.save("/home/hatch/workspace/makefun/news-image/repo/entry.png",
         optimize=True)
print("saved entry.png")
