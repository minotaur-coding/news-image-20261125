#!/usr/bin/env python3
"""Render /output/entry.png (via MAKEFUN_OUTPUT_DIR) — world news of 25 Nov 2026."""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (22, 24, 29)
CARD = (30, 33, 40)
CARD2 = (26, 29, 35)
INK = (232, 235, 240)
MUT = (156, 162, 174)
MUT2 = (120, 126, 138)
RED = (227, 74, 64)
ORANGE = (236, 145, 48)
BLUE = (72, 138, 220)
AMBER = (222, 178, 62)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
def F(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)

F_KICK = F("DejaVuSans-Bold.ttf", 13)
F_MAST = F("DejaVuSans-Bold.ttf", 44)
F_DATE = F("DejaVuSans.ttf", 18)
F_TAG = F("DejaVuSans-Bold.ttf", 14)
F_HEAD = F("DejaVuSans-Bold.ttf", 29)
F_BODY = F("DejaVuSans.ttf", 18)
F_TAKE = F("DejaVuSans-Bold.ttf", 16)
F_FOOT = F("DejaVuSans-Bold.ttf", 13)
F_FOOTB = F("DejaVuSans.ttf", 14)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
M = 48  # page margin
G = 8   # grid unit
cw = W - 2 * M

# thin red kicker bar
d.rectangle([0, 0, W, 6], fill=RED)

# masthead
y = 30
d.text((M, y), "WORLD NEWS", font=F_MAST, fill=INK)
mast_w = d.textlength("WORLD NEWS", font=F_MAST)
date_line = "WEDNESDAY · 25 NOVEMBER 2026"
d.text((W - M - d.textlength(date_line, font=F_DATE), y + 22), date_line, font=F_DATE, fill=MUT)
y += 44 + 18
d.line([M, y, W - M, y], fill=(60, 64, 74), width=2)
y += 18

def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def card(x, y, w, h, color, tag, head, body_text, take, fills):
    d.rectangle([x, y, x + w, y + h], fill=fills)
    d.rectangle([x, y, x + 4, y + h], fill=color)
    pad = 22
    tx = x + pad
    tw = w - pad * 2 - 10
    d.text((tx, y + 18), tag, font=F_TAG, fill=color)
    ty = y + 18 + 24
    for line in head:
        d.text((tx, ty), line, font=F_HEAD, fill=INK)
        ty += 32
    ty += 10
    for line in wrap(body_text, F_BODY, tw):
        d.text((tx, ty), line, font=F_BODY, fill=MUT)
        ty += 25
    # takeaway wrapped, pinned to card bottom
    tl = wrap(take, F_TAKE, tw)
    tyy = y + h - 16 - len(tl) * 21
    for line in tl:
        d.text((tx, tyy), line, font=F_TAKE, fill=color)
        tyy += 21

stories = [
    dict(
        color=RED, tag="RUSSIA–UKRAINE · WAR",
        head=["112 drones hit Ukraine;", "3 refineries struck"],
        body="Russia's overnight Shahed drone barrage killed at least 7 people across 6 regions and knocked out a Naftogas gas plant in Poltava and a DTEK power plant — emergency cuts follow. Ukraine hit the Kuibyshev, Syzran and a Rostov region refineries overnight.",
        take="Putin: retaliation 'inevitable'."),
    dict(
        color=ORANGE, tag="MIDDLE EAST · ENERGY",
        head=["Tankers hit mines in", "Strait of Hormuz"],
        body="Iran's IRGC Navy says 2 'rogue' oil tankers and an LNG carrier caught fire on an 'unauthorized route'; the US insists the shipping lanes are mine-free. Saudi-led coalition intercepted 4 drones over Ras Tanura; Hodeidah struck.",
        take="Brent crude near $93; Gulf tension rises."),
    dict(
        color=BLUE, tag="US ECONOMY · TECH",
        head=["New tariffs on 14 partners;"],
        body="Washington targets factory overcapacity; Asia-Pacific shares off 3.2%. Huawei convicted of criminal fraud by a Brooklyn federal jury, acquitted of racketeering.",
        take="Dollar gains; Fed hike possible."),
    dict(
        color=AMBER, tag="ELSEWHERE",
        head=["Hormuz fallout & food", "warning; Kim: more nukes"],
        body="WFP warns grain disruption jeopardizes food aid for 7.3 million people, Somalia at risk of famine. Kim Jong Un urges wider tactical nuclear use; Solomon Islands signs bases treaty with Australia.",
        take="CAS restores Senegal as 2025 AFCON champions."),
]

# 2x2 grid of cards + footer, sized to fill the canvas to the bottom margin
gap = 12
cw2 = (cw - gap) // 2
FOOT_H = 92
avail = (H - M) - y - gap  # rows + footer
ch = (avail - gap - FOOT_H) // 2
for i, s in enumerate(stories):
    x = M + (i % 2) * (cw2 + gap)
    cy = y + (i // 2) * (ch + gap)
    fills = CARD if i % 2 == 0 else CARD2
    card(x, cy, cw2, ch, s["color"], s["tag"], s["head"], s["body"], s["take"], fills)

y = y + 2 * ch + gap

# footer strip
d.rectangle([M, y, W - M, y + FOOT_H], fill=CARD2)
d.text((M + 18, y + 10), "ALSO ON THE WIRE", font=F_FOOT, fill=RED)
foot = [
    ("UKRAINE→MED", "Ukrainian drone hits Russian ship in Benghazi port, killing 2 Libyan naval officers; Italy warns the conflict has spread."),
    ("IRAN", "Tehran denounces US use of AI in strikes; 14 Russian refineries hit since the start of November despite Trump's plea."),
]
fy = y + 34
fx = M + 18
for tag, text in foot:
    d.text((fx, fy), tag, font=F_FOOT, fill=AMBER)
    tw = d.textlength(tag, font=F_FOOT)
    d.text((fx + tw + 12, fy - 1), text, font=F_FOOTB, fill=MUT)
    fy += 24

out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/tmp/ni25")
os.makedirs(out, exist_ok=True)
img.save(os.path.join(out, "entry.png"), optimize=True)
print("saved", out, os.path.getsize(os.path.join(out, "entry.png")), "bytes")
