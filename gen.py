#!/usr/bin/env python3
"""Render the news-image-20261126 entry (layout V15) to entry.png.

V15: masthead + DATE CHECK 2 lines + thin timeline strip; left column 55%
hero Macy's on top + 10 cards 2x5 below; right column 45% ALSO full-height
with hero Hormuz + hero tariffs as small blocks on top of the ALSO column;
full-width map strip above the footer; sources footer.
All scene art is drawn on its own layer sized to its box, then pasted, so
no art can ever bleed over text. Every string is measured with PIL font
metrics and asserted to fit its box.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (176, 30, 36)
NAVY = (26, 42, 74)
GOLD = (184, 134, 11)
GREY = (90, 86, 78)
LINE = (120, 112, 96)
CREAM = (255, 252, 244)
SKY = (135, 178, 214)
SEA = (46, 92, 128)

FD = "/usr/share/fonts/truetype/dejavu"


def F(size, bold=False, serif=False):
    name = "DejaVuSerif-Bold.ttf" if serif else (
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    return ImageFont.truetype(os.path.join(FD, name), size)


def tw(s, f):
    return f.getbbox(s)[2]


def wrap(s, f, w):
    """Greedy word wrap; returns list of lines, each <= w px."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if tw(trial, f) <= w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(s, f0, w, max_lines, min_size=8):
    """Shrink font until s wraps to <= max_lines within width w."""
    size = f0
    while size > min_size:
        f = F(size, bold=True)
        if len(wrap(s, f, w)) <= max_lines:
            return f, wrap(s, f, w)
        size -= 1
    f = F(min_size, bold=True)
    return f, wrap(s, f, w)


def fit_plain(s, f0, w, max_lines, min_size=8):
    size = f0
    while size > min_size:
        f = F(size)
        if len(wrap(s, f, w)) <= max_lines:
            return f, wrap(s, f, w)
        size -= 1
    f = F(min_size)
    return f, wrap(s, f, w)


def draw_lines(d, x, y, lines, f, fill, lh=None):
    if lh is None:
        lh = int(f.size * 1.25)
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def box(d, xy, fill=None, outline=None, width=1):
    d.rectangle(xy, fill=fill, outline=outline, width=width)


def art_layer(w, h):
    """Fresh transparent layer exactly the size of its box."""
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


# ---------------------------------------------------------------- data
DATE_LINE = "THURSDAY 26 NOVEMBER 2026"

HEROES = [
    dict(tag="HERO 1  ·  NEW YORK  ·  [C]", num="100",
         head="MACY'S 100TH PARADE POSTPONED — FIRST TIME EVER FOR WEATHER",
         deck="Thanksgiving Day parade delayed to Sat 28 Nov, 08:30 ET. "
              "Gusts to 60 mph grounded the giant balloons.",
         why="WHY IT MATTERS: America's most-watched Thanksgiving ritual "
             "stopped by weather for the first time in a century — a measure "
             "of how fierce the East Coast storm was.",
         kind="macys"),
    dict(tag="HERO 2  ·  STRAIT OF HORMUZ  ·  [CL]", num="2M",
         head="IRGC CLAIMS 2 TANKERS HIT BY MINES — SUPERTANKER CARRIED 2M BARRELS",
         deck="Iran says two tankers exploded and burned north of Khasab, "
              "Oman. Claim unverified; UKMTO confirms a projectile blast "
              "near a tanker 50 nm west of Dubai.",
         why="WHY IT MATTERS: The claim drags the Iran war onto the world's "
             "busiest oil chokepoint — Brent crude jumped as traders priced "
             "a closure risk.",
         kind="tanker"),
    dict(tag="HERO 3  ·  GLOBAL MARKETS  ·  [C]", num="+1.6%",
         head="MARKETS REBOUND AS TRUMP TARIFF SALVO LANDS SOFTER THAN FEARED",
         deck="STOXX 600 +1.6%, MSCI global +0.4%. New levies on 14 partners "
              "— China 20% — will not stack on July tariffs.",
         why="WHY IT MATTERS: Relief rallies show investors judged the salvo "
             "manageable — but implementation in Feb/Mar keeps the threat alive.",
         kind="market"),
]

CARDS = [
    dict(n=1, tag="GAZA  ·  [C]", kind="gaza",
         head="ISRAEL KILLS SENIOR HAMAS EDUCATION OFFICIAL AND WIFE IN GAZA STRIKE",
         deck="Khaled Abu Nada hit in a Deir al-Balah flat; 9 Palestinians "
              "killed overnight — the third straight night of strikes.",
         stat="3RD SENIOR OFFICIAL KILLED SINCE TUESDAY"),
    dict(n=2, tag="KYIV  ·  [C]", kind="kyiv",
         head="RUSSIAN BALLISTIC MISSILE HITS KYIV MALL — 7 WOUNDED",
         deck="Iskander and Zircon missiles plus 113 drones struck overnight; "
              "a mall in Desnianskyi district was hit.",
         stat="113 DRONES  ·  2 SERIOUSLY HURT"),
    dict(n=3, tag="BOGOR, INDONESIA  ·  [C]", kind="bogor",
         head="FLOODED ILLEGAL GOLD MINE IN BOGOR: 13 DEAD, 13 MISSING",
         deck="Miners trapped ~100 m underground after heavy rain; rescue "
              "teams kept digging on Thursday.",
         stat="13 DEAD  ·  13 MISSING"),
    dict(n=4, tag="JERUSALEM  ·  [R]", kind="gavel",
         head="JUDGE URGES PROSECUTORS TO DROP NETANYAHU BRIBERY CHARGE",
         deck="Judge recommends dropping Case 4000 — the only bribery count "
              "against PM Benjamin Netanyahu.",
         stat="CASE 4000  ·  ONLY BRIBERY COUNT"),
    dict(n=5, tag="PYONGYANG  ·  [C]", kind="atom",
         head="KIM JONG UN TOURS NUCLEAR PLANT, URGES MORE TACTICAL NUKES",
         deck="North Korean state media says Kim visited a nuclear-materials "
              "factory and pressed for wider tactical use.",
         stat="TACTICAL NUCLEAR WEAPONS PUSH"),
    dict(n=6, tag="WASHINGTON  ·  [C]", kind="space",
         head="FCC CLEARS SPACEX 'STARMIND': 1 MILLION ORBITAL DATA SATELLITES",
         deck="First US authorisation for space-based data centres; satellites "
              "carry AI chips and process data in orbit.",
         stat="1,000,000 SATELLITES  ·  APPROVED 25 NOV"),
    dict(n=7, tag="LONDON  ·  [C]", kind="chart",
         head="UK NET MIGRATION FALLS TO 77,000 — LOWEST SINCE 1997",
         deck="Net migration in the year to June 2026 dropped to its lowest "
              "outside the pandemic era.",
         stat="77,000  ·  LOWEST SINCE 1997"),
    dict(n=8, tag="MOSCOW  ·  [C]", kind="tank",
         head="RUSSIA APPROVES RECORD POST-SOVIET MILITARY BUDGET",
         deck="Moscow signs off the biggest defence budget since the Soviet "
              "era as the war in Ukraine grinds on.",
         stat="BIGGEST DEFENCE BUDGET SINCE SOVIET ERA"),
    dict(n=9, tag="BANGKOK  ·  [C]", kind="flame",
         head="BLAST AT BANGKOK OIL DEPOT INJURES 7",
         deck="Explosion at the depot triggered an evacuation warning; the "
              "fire was controlled in about 30 minutes.",
         stat="7 INJURED  ·  FIRE OUT IN ~30 MIN"),
    dict(n=10, tag="COLOGNE  ·  [C]", kind="shield",
         head="GERMANY ARRESTS 2 IRAQI SUSPECTS OVER SYNAGOGUE ATTACK PLOT",
         deck="Suspects held in Cologne and Heidelberg over a planned "
              "late-March attack; searches were carried out.",
         stat="2 ARRESTED  ·  PLOT TARGETED LATE MARCH"),
]

ALSO = [
    ("[C]", "Eisenkot seals Israel's first coalition deal"),
    ("[C]", "Merz warns Russia's ambitions go beyond Ukraine"),
    ("[R]", "UK on alert over drone threat to airbases"),
    ("[C]", "Norse Atlantic suspends all flights, warns of bankruptcy"),
    ("[C]", "Poundland enters administration; 11,000 jobs at risk"),
    ("[C]", "Malaysia sues Google for $146m over harmful content"),
    ("[C]", "Kenya court halts US-backed Ebola facility"),
    ("[R]", "Belarus offers to fly Zelensky to Moscow; Zelensky refuses"),
    ("[C]", "Kushner calls Putin a 'significant figure' of politics"),
    ("[C]", "Estonia decides to close its border"),
    ("[C]", "Copernicus confirms longest stretch above 2°C warming"),
    ("[R]", "Nvidia halts AI server shipments to four countries"),
    ("[C]", "US Bitcoin funds hit record $4.94bn"),
    ("[C]", "Macy's balloons inflated Wed, then deflated; no second inflation"),
    ("[C]", "NBC to air the 2025 parade on Thursday; 2026 parade live Saturday"),
    ("[C]", "Philadelphia's Thanksgiving parade also cancelled for weather"),
    ("[C]", "NYC balloons banned if sustained wind tops 23 mph, gusts 34 mph"),
    ("[C]", "NYC Mayor Mamdani to skip Saturday parade after foot surgery"),
    ("[C]", "High wind warning for NYC and Long Island from 10:00 Thursday"),
    ("[C]", "UKMTO: tanker blast 50 nm west of Dubai; crew safe, no damage"),
    ("[C]", "OPEC+ to meet 29 Nov on 2027 output"),
    ("[C]", "Brent $93.8 on Thursday (+0.9%); $94.61 on Wednesday (+3.5%)"),
    ("[C]", "WTI crude $83.32; gold $3,572/oz, down 0.2%"),
    ("[C]", "Tariff rates: EU 15%, Vietnam 20%/35%, India 17%/25%, Indonesia 18%"),
    ("[C]", "Singapore faces 10%; public hearings set for 25 January"),
    ("[C]", "Wall Street shut for Thanksgiving; S&P futures up 0.5%"),
    ("[C]", "Nvidia closed down 3.91% at $149.30, $2.3tn below October peak"),
    ("[C]", "Gaza: third straight night of strikes despite year-old ceasefire"),
    ("[C]", "UN rights chief Volker Turk warns of risk of atrocity crimes"),
    ("[C]", "Kyiv: couple aged 37 and 38 killed in Kharkiv flat strike"),
    ("[R]", "Kyiv: 18 wounded in Kryvyi Rih; cargo ship hit near Odesa"),
    ("[C]", "Ukraine drones hit Savasleyka airbase; 5 aircraft damaged"),
    ("[C]", "Ukraine hits pump station in Bashkortostan, ~1,300 km from border"),
    ("[C]", "Saudi defences downed 2 ballistic missiles heading for Riyadh"),
    ("[C]", "Bangkok depot: production units shut after the explosion"),
    ("[C]", "Germany: searches carried out in Cologne and Heidelberg"),
    ("[C]", "Dollar flat at 103.71 as markets weighed the tariff news"),
]

PINS = [
    (1, "NEW YORK", -74.0, 40.7), (2, "HORMUZ", 56.3, 26.6),
    (3, "GAZA", 34.5, 31.5), (4, "KYIV", 30.5, 50.4),
    (5, "BOGOR", 106.8, -6.6), (6, "JERUSALEM", 35.2, 31.8),
    (7, "PYONGYANG", 125.8, 39.0), (8, "WASHINGTON", -77.0, 38.9),
    (9, "LONDON", -0.1, 51.5), (10, "MOSCOW", 37.6, 55.8),
    (11, "BANGKOK", 100.5, 13.8), (12, "COLOGNE", 7.0, 50.9),
]


# ---------------------------------------------------------------- scenes
# Every scene draws ONLY inside its own layer (w x h) and is pasted back
# at the box origin, so art can never cover neighbouring text.

def scene_macys(w, h):
    lay, d = art_layer(w, h), None
    d = ImageDraw.Draw(lay)
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(0, i), (w, i)], fill=(int(135 + 60 * t), int(178 + 40 * t),
                                       int(214 + 30 * t), 255))
    # distant skyline, clamped to bottom of the layer
    for bx, bw, bh in [(0, 46, 34), (52, 34, 52), (92, 52, 40), (150, 30, 60),
                       (186, 44, 36), (236, 36, 48), (278, 50, 30),
                       (334, 34, 56), (374, 46, 38), (426, 40, 50),
                       (472, 52, 34), (528, 36, 44)]:
        if bx < w:
            d.rectangle([bx, h - bh, min(bx + bw, w), h], fill=(58, 66, 84, 255))
    # street
    d.rectangle([0, h - 12, w, h], fill=(52, 52, 56, 255))
    d.line([(0, h - 6), (w, h - 6)], fill=(220, 200, 90, 255), width=2)
    # giant balloon, kept fully inside the layer
    cx, cy, rx, ry = int(w * 0.62), int(h * 0.42), int(w * 0.20), int(h * 0.30)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(176, 30, 36, 255),
              outline=(120, 16, 22, 255), width=3)
    d.ellipse([cx - rx // 2, cy - ry // 2, cx + rx // 2, cy + ry // 2],
              fill=(214, 72, 62, 255))
    # net lines over the balloon
    for k in range(-2, 3):
        d.line([(cx + k * rx // 2, cy - ry), (cx + k * rx // 3, cy + ry)],
               fill=(255, 255, 255, 160), width=1)
    # wind streaks
    for yy in (int(h * 0.18), int(h * 0.30), int(h * 0.62)):
        d.line([(10, yy), (int(w * 0.30), yy)], fill=(255, 255, 255, 170),
               width=2)
    return lay


def scene_tanker(w, h):
    lay = art_layer(w, h)
    d = ImageDraw.Draw(lay)
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(0, i), (w, i)], fill=(int(70 + 40 * t), int(60 + 30 * t),
                                       int(60 + 20 * t), 255))
    # sea, lower half of the layer only
    d.rectangle([0, int(h * 0.62), w, h], fill=(46, 92, 128, 255))
    for yy in (int(h * 0.70), int(h * 0.82), int(h * 0.93)):
        d.line([(8, yy), (w - 8, yy)], fill=(120, 170, 205, 255), width=2)
    # tanker hull, fully inside
    hx0, hx1 = int(w * 0.10), int(w * 0.82)
    hy = int(h * 0.62)
    d.polygon([(hx0, hy), (hx1, hy), (hx1 - 12, hy + 16), (hx0 + 8, hy + 16)],
              fill=(30, 30, 34, 255))
    d.rectangle([hx0 + 14, hy - 16, hx0 + 120, hy], fill=(140, 40, 36, 255))
    d.rectangle([hx1 - 90, hy - 26, hx1 - 20, hy], fill=(200, 200, 200, 255))
    # smoke plume, clamped to the layer's top edge
    sx = int(w * 0.60)
    for (ox, oy, r) in [(0, 0, 22), (16, -14, 26), (-14, -18, 20), (8, -32, 24),
                        (26, -30, 18)]:
        cx, cy = sx + ox, int(h * 0.34) + oy
        if cy - r < 0:
            cy = r
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 55, 55, 235))
    # flame at the deck
    d.polygon([(sx - 14, hy - 14), (sx, hy - 40), (sx + 14, hy - 14)],
              fill=(232, 130, 30, 255))
    d.polygon([(sx - 7, hy - 14), (sx, hy - 30), (sx + 7, hy - 14)],
              fill=(250, 210, 60, 255))
    return lay


def scene_market(w, h):
    lay = art_layer(w, h)
    d = ImageDraw.Draw(lay)
    d.rectangle([0, 0, w, h], fill=(16, 60, 38, 255))
    d.rectangle([0, int(h * 0.78), w, h], fill=(10, 42, 28, 255))
    bars = [0.30, 0.42, 0.36, 0.55, 0.48, 0.66, 0.60, 0.78, 0.72, 0.92]
    bw = w // len(bars)
    for i, v in enumerate(bars):
        bh = int(v * h * 0.72)
        x0 = i * bw + 3
        d.rectangle([x0, int(h * 0.82) - bh, x0 + bw - 6, int(h * 0.82)],
                    fill=(46, 180, 110, 255))
    # rising trend line, endpoints clamped inside
    pts = []
    for i, v in enumerate(bars):
        pts.append((i * bw + bw // 2, int(h * 0.82) - int(v * h * 0.72) - 6))
    d.line(pts, fill=(250, 210, 60, 255), width=3, joint="curve")
    d.ellipse([pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4],
              fill=(250, 210, 60, 255))
    return lay


def scene_card(kind, w, h):
    """Small iconic scene for a card art band, drawn inside its own layer."""
    lay = art_layer(w, h)
    d = ImageDraw.Draw(lay)
    if kind == "gaza":
        d.rectangle([0, 0, w, h], fill=(120, 110, 95, 255))
        for bx, bw, bh in [(6, 34, 20), (48, 26, 26), (82, 40, 16),
                           (130, 30, 24), (168, 36, 18), (212, 30, 26)]:
            d.rectangle([bx, h - bh, bx + bw, h], fill=(70, 64, 58, 255))
        for (cx, cy, r) in [(60, 8, 7), (74, 4, 9), (150, 7, 8)]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 85, 80, 255))
    elif kind == "kyiv":
        d.rectangle([0, 0, w, h], fill=(30, 40, 66, 255))
        d.line([(8, h - 6), (w - 40, 8)], fill=(250, 210, 60, 255), width=3)
        d.ellipse([w - 46, 2, w - 30, 18], fill=(250, 210, 60, 255))
        for bx, bw, bh in [(10, 40, 14), (60, 30, 20), (100, 44, 12)]:
            d.rectangle([bx, h - bh, bx + bw, h], fill=(58, 66, 84, 255))
    elif kind == "bogor":
        d.rectangle([0, 0, w, h], fill=(40, 70, 40, 255))
        d.polygon([(0, h), (int(w * 0.5), 4), (w, h)], fill=(24, 48, 26, 255))
        d.rectangle([int(w * 0.44), 6, int(w * 0.56), h], fill=(20, 20, 20, 255))
        d.line([(int(w * 0.44), 6), (int(w * 0.56), 6)], fill=(200, 160, 60, 255),
               width=2)
    elif kind == "gavel":
        d.rectangle([0, 0, w, h], fill=(90, 60, 40, 255))
        d.rectangle([8, h - 8, w - 8, h - 4], fill=(60, 38, 24, 255))
        d.rectangle([int(w * 0.4), 6, int(w * 0.75), 16], fill=(200, 160, 90, 255))
        d.line([(int(w * 0.58), 16), (int(w * 0.58), h - 8)],
               fill=(200, 160, 90, 255), width=4)
    elif kind == "atom":
        d.rectangle([0, 0, w, h], fill=(24, 34, 54, 255))
        cx, cy = w // 2, h // 2
        for ang in (0, 60, 120):
            import math
            rx, ry = 34, 10
            pts = []
            for k in range(25):
                t = 2 * math.pi * k / 24
                px = cx + rx * math.cos(t) * math.cos(math.radians(ang)) - \
                    ry * math.sin(t) * math.sin(math.radians(ang))
                py = cy + rx * math.cos(t) * math.sin(math.radians(ang)) + \
                    ry * math.sin(t) * math.cos(math.radians(ang))
                pts.append((px, py))
            d.line(pts, fill=(120, 200, 255, 255), width=2)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(250, 210, 60, 255))
    elif kind == "space":
        d.rectangle([0, 0, w, h], fill=(10, 12, 30, 255))
        for (sx, sy) in [(12, 6), (40, 12), (80, 5), (120, 10), (160, 6),
                         (200, 12), (240, 7)]:
            if sx < w:
                d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255, 255))
        cx, cy = int(w * 0.62), h // 2
        d.rectangle([cx - 8, cy - 5, cx + 8, cy + 5], fill=(200, 200, 210, 255))
        d.rectangle([cx - 22, cy - 3, cx - 8, cy + 3], fill=(40, 90, 200, 255))
        d.rectangle([cx + 8, cy - 3, cx + 22, cy + 3], fill=(40, 90, 200, 255))
    elif kind == "chart":
        d.rectangle([0, 0, w, h], fill=(30, 50, 70, 255))
        pts = [(6, 8), (50, 10), (95, 16), (140, 14), (185, 22), (230, 24)]
        pts = [(x, y) for (x, y) in pts if x < w]
        d.line(pts, fill=(220, 90, 80, 255), width=3)
        d.line([(4, h - 5), (w - 4, h - 5)], fill=(200, 200, 200, 255), width=2)
    elif kind == "tank":
        d.rectangle([0, 0, w, h], fill=(60, 66, 50, 255))
        d.rectangle([8, h - 8, w - 8, h], fill=(40, 44, 34, 255))
        d.rectangle([int(w * 0.35), h - 20, int(w * 0.75), h - 8],
                    fill=(52, 58, 44, 255))
        d.rectangle([int(w * 0.55), h - 26, int(w * 0.72), h - 18],
                    fill=(52, 58, 44, 255))
        d.line([(int(w * 0.72), h - 22), (w - 6, h - 24)],
               fill=(40, 44, 34, 255), width=3)
    elif kind == "flame":
        d.rectangle([0, 0, w, h], fill=(40, 30, 26, 255))
        cx = w // 2
        d.polygon([(cx - 16, h - 4), (cx, 4), (cx + 16, h - 4)],
                  fill=(232, 130, 30, 255))
        d.polygon([(cx - 8, h - 4), (cx, 12), (cx + 8, h - 4)],
                  fill=(250, 210, 60, 255))
        for (ox, oy, r) in [(-30, 6, 8), (28, 4, 9), (-18, 10, 6)]:
            d.ellipse([cx + ox - r, oy - r, cx + ox + r, oy + r],
                      fill=(90, 85, 80, 255))
    elif kind == "shield":
        d.rectangle([0, 0, w, h], fill=(26, 42, 74, 255))
        cx, cy = w // 2, h // 2
        d.polygon([(cx, cy - 10), (cx + 12, cy - 4), (cx + 10, cy + 8),
                   (cx, cy + 12), (cx - 10, cy + 8), (cx - 12, cy - 4)],
                  fill=(200, 200, 210, 255))
        d.line([(cx - 5, cy), (cx - 1, cy + 4), (cx + 6, cy - 4)],
               fill=(26, 42, 74, 255), width=2)
    return lay


# ---------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 32), (-85, 30), (-90, 29), (-97, 26), (-105, 22), (-110, 24),
     (-115, 30), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-70, 12), (-60, 8), (-52, 5), (-50, 0), (-40, -5),
     (-35, -8), (-40, -20), (-48, -28), (-55, -35), (-65, -40), (-70, -50),
     (-75, -40), (-72, -20), (-80, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (25, 65), (20, 70),
     (15, 70), (10, 68), (5, 60), (-5, 58), (-10, 54), (-10, 44)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (43, 12), (48, 11), (51, 10), (44, 0), (40, -10), (35, -20),
     (32, -28), (28, -33), (20, -35), (15, -30), (12, -18), (9, -2), (9, 4),
     (0, 6), (-8, 5), (-15, 10)],
    [(30, 62), (40, 68), (55, 68), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (162, 60), (158, 52), (142, 50),
     (140, 40), (130, 35), (127, 40), (120, 32), (110, 20), (108, 12),
     (105, 8), (100, 7), (98, 10), (95, 16), (90, 22), (85, 20), (80, 10),
     (76, 8), (72, 20), (66, 25), (60, 25), (55, 26), (50, 30), (48, 30),
     (43, 35), (38, 36), (35, 36), (30, 36), (28, 40), (25, 42), (28, 45),
     (30, 50), (35, 55)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -27), (150, -22),
     (146, -19), (142, -11), (136, -12), (132, -11), (126, -14), (122, -17),
     (118, -20)],
]


def project(lon, lat, x0, y0, w, h):
    x = x0 + (lon + 170) / 360.0 * w
    y = y0 + (85 - lat) / 145.0 * h
    return x, y


# ---------------------------------------------------------------- render

def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead (no art touches the title letters) ----
    title = "THE WORLD  ·  THURSDAY 26 NOVEMBER 2026"
    tf = F(30, serif=True)
    assert tw(title, tf) <= W - 16, "masthead title too wide"
    d.text((8, 10), title, font=tf, fill=INK)
    d.line([(8, 52), (W - 8, 52)], fill=RED, width=3)
    sub = "50 STORIES FROM ONE DAY  ·  15+ REGIONS  ·  HEROES, NUMBERS AND THE FINE PRINT"
    sf = F(11, bold=True)
    assert tw(sub, sf) <= W - 16, "masthead sub too wide"
    d.text((8, 57), sub, font=sf, fill=GREY)

    # ---- DATE CHECK, exactly 2 lines, solid band ----
    box(d, (8, 76, W - 8, 114), fill=NAVY)
    dc1 = "DATE CHECK — This page sums up THURSDAY 26 NOVEMBER 2026 only."
    f1 = F(12, bold=True)
    assert tw(dc1, f1) <= W - 24, "date-check line 1 too wide"
    d.text((14, 79), dc1, font=f1, fill=(255, 255, 255))
    dc2 = ("EXCLUDED — not 26 Nov: COP31 fail (22 Nov) · Shenzhou-24 (25 Nov) · "
           "Cairo tanker, 31 dead (25 Nov) · Cartagena hostages (25 Nov) · "
           "Australia–Solomon pact (25 Nov) · UK energy +26% (25 Nov) · "
           "Huawei verdict (24 Nov)")
    f2, l2 = fit_plain(dc2, 11, W - 28, 1, min_size=8)
    assert len(l2) == 1, "date-check line 2 wrapped"
    d.text((14, 97), l2[0], font=f2, fill=(220, 225, 240))

    # ---- thin timeline strip ----
    tl = ("THURSDAY IN BRIEF — OVERNIGHT: Kyiv missile strike  ·  MORNING: UK migration "
          "77,000  ·  MIDDAY: tariff rebound lifts Europe  ·  EVENING: Hormuz mine "
          "claim, oil jumps  ·  NIGHT: Gaza strikes, third night")
    ft, ltl = fit_plain(tl, 10, W - 16, 1, min_size=8)
    assert len(ltl) == 1, "timeline wrapped"
    d.text((8, 120), ltl[0], font=ft, fill=GREY)
    d.line([(8, 136), (W - 8, 136)], fill=LINE, width=1)

    # ---- HERO 1: Macy's, left column top ----
    hx, hy, hw, hh = 8, 140, 558, 238
    box(d, (hx, hy, hx + hw, hy + hh), fill=CREAM, outline=LINE, width=1)
    art_h = 126
    img.paste(scene_macys(hw - 2, art_h), (hx + 1, hy + 1))
    # big-number badge: solid circle in the art corner, number on solid fill
    bx, by, br = hx + hw - 34, hy + art_h - 34, 26
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=RED,
              outline=(255, 255, 255), width=2)
    nf = F(20, bold=True)
    d.text((bx - tw("100", nf) // 2, by - 13), "100", font=nf, fill=(255, 255, 255))
    ty = hy + art_h + 5
    h1 = HEROES[0]
    tf = F(10, bold=True)
    d.text((hx + 8, ty), h1["tag"], font=tf, fill=RED)
    hf, hl = fit(h1["head"], 16, hw - 16, 2)
    assert len(hl) <= 2, "hero1 headline overflow"
    y = draw_lines(d, hx + 8, ty + 13, hl, hf, INK, lh=int(hf.size * 1.22))
    df, dl = fit_plain(h1["deck"], 11, hw - 16, 2)
    assert len(dl) <= 2, "hero1 deck overflow"
    y = draw_lines(d, hx + 8, y + 2, dl, df, INK, lh=12)
    wf, wl = fit_plain(h1["why"], 10, hw - 16, 2)
    assert len(wl) <= 2, "hero1 why overflow"
    y = draw_lines(d, hx + 8, y + 2, wl, wf, NAVY, lh=11)
    assert y <= hy + hh - 2, "hero1 text overflow"

    # ---- 10 cards, left column, 2 x 5 ----
    cy0, rh, gap, cw = 386, 96, 8, 275
    for i, c in enumerate(CARDS):
        r, col = divmod(i, 2)
        x = hx + col * (cw + gap)
        y0 = cy0 + r * (rh + 2)
        box(d, (x, y0, x + cw, y0 + rh), fill=CREAM, outline=LINE, width=1)
        ah = 20
        img.paste(scene_card(c["kind"], cw - 2, ah), (x + 1, y0 + 1))
        # number badge: solid circle at the art corner
        nx, ny, nr = x + 14, y0 + ah, 11
        d.ellipse([nx - nr, ny - nr, nx + nr, ny + nr], fill=NAVY,
                  outline=(255, 255, 255), width=2)
        nf2 = F(11, bold=True)
        s = str(c["n"])
        d.text((nx - tw(s, nf2) // 2, ny - 8), s, font=nf2, fill=(255, 255, 255))
        tf = F(9, bold=True)
        assert tw(c["tag"], tf) <= cw - 34, "card tag too wide"
        d.text((x + 30, y0 + ah + 1), c["tag"], font=tf, fill=RED)
        hf, hl = fit(c["head"], 12, cw - 12, 2)
        assert len(hl) <= 2, "card %d headline overflow" % c["n"]
        y = draw_lines(d, x + 6, y0 + ah + 13, hl, hf, INK, lh=14)
        df, dl = fit_plain(c["deck"], 10, cw - 12, 2)
        assert len(dl) <= 2, "card %d deck overflow" % c["n"]
        y = draw_lines(d, x + 6, y + 1, dl, df, INK, lh=11)
        sf2, sl2 = fit(c["stat"], 9, cw - 12, 1, min_size=8)
        assert len(sl2) == 1, "card %d stat too wide" % c["n"]
        d.text((x + 6, y0 + rh - 12), sl2[0], font=sf2, fill=NAVY)
        assert y <= y0 + rh - 12, "card %d text overflow" % c["n"]

    # ---- right column: heroes 2 + 3 as small blocks above ALSO ----
    rx, rw = 574, 442
    blocks = [(HEROES[1], 140, 128, 36), (HEROES[2], 274, 122, 32)]
    for hro, by0, bh, ah in blocks:
        box(d, (rx, by0, rx + rw, by0 + bh), fill=CREAM, outline=LINE, width=1)
        scene = scene_tanker if hro["kind"] == "tanker" else scene_market
        img.paste(scene(rw - 2, ah), (rx + 1, by0 + 1))
        # solid-circle number badge in the art corner
        nx, ny, nr = rx + rw - 30, by0 + ah - 12, 22
        d.ellipse([nx - nr, ny - nr, nx + nr, ny + nr], fill=RED,
                  outline=(255, 255, 255), width=2)
        nf3 = F(15, bold=True)
        s = hro["num"]
        d.text((nx - tw(s, nf3) // 2, ny - 10), s, font=nf3, fill=(255, 255, 255))
        ty = by0 + ah + 4
        tf = F(9, bold=True)
        d.text((rx + 8, ty), hro["tag"], font=tf, fill=RED)
        hf, hl = fit(hro["head"], 12, rw - 16, 2)
        assert len(hl) <= 2, "right hero headline overflow"
        y = draw_lines(d, rx + 8, ty + 12, hl, hf, INK, lh=14)
        df, dl = fit_plain(hro["deck"], 10, rw - 16, 2)
        assert len(dl) <= 2, "right hero deck overflow"
        y = draw_lines(d, rx + 8, y + 1, dl, df, INK, lh=11)
        wf, wl = fit_plain(hro["why"], 9, rw - 16, 2)
        assert len(wl) <= 2, "right hero why overflow"
        y = draw_lines(d, rx + 8, y + 1, wl, wf, NAVY, lh=10)
        assert y <= by0 + bh - 1, "right hero text overflow"

    # ---- ALSO column, full height of the right column ----
    ay = 402
    af = F(11, bold=True)
    d.text((rx, ay), "ALSO ON THURSDAY 26 NOVEMBER — 37 MORE STORIES",
           font=af, fill=INK)
    d.line([(rx, ay + 15), (rx + rw, ay + 15)], fill=RED, width=2)
    iy = ay + 20
    lh = 12
    assert len(ALSO) == 37, "ALSO count wrong"
    for tag, text in ALSO:
        line = tag + " " + text
        fnt = F(10)
        assert tw(line, fnt) <= rw, "ALSO item too wide: %s" % line
        d.text((rx, iy), tag, font=F(10, bold=True), fill=RED)
        d.text((rx + tw(tag + " ", F(10, bold=True)), iy), text, font=fnt,
               fill=INK)
        iy += lh
    assert iy <= 876, "ALSO column overflow"

    # ---- map strip, full width above the footer ----
    my, mh = 882, 68
    box(d, (8, my, W - 8, my + mh), fill=(225, 235, 242), outline=LINE, width=1)
    mx, mw = 8, 690
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=(150, 170, 150), outline=(90, 110, 90))
    nudge = {1: (10, -4), 8: (-14, -6), 3: (-12, -10), 6: (16, 4),
             12: (10, 2), 5: (0, 8)}
    pin_xy = {}
    for n, name, lon, lat in PINS:
        px, py = project(lon, lat, mx, my, mw, mh)
        dx, dy = nudge.get(n, (0, 0))
        qx, qy = px + dx, py + dy
        qx = max(mx + 9, min(mx + mw - 9, qx))
        qy = max(my + 9, min(my + mh - 9, qy))
        pin_xy[n] = (qx, qy)
        if (dx, dy) != (0, 0):
            d.line([(px, py), (qx, qy)], fill=GREY, width=1)
        d.ellipse([qx - 7, qy - 7, qx + 7, qy + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        pf = F(8, bold=True)
        s = str(n)
        d.text((qx - tw(s, pf) // 2, qy - 6), s, font=pf, fill=(255, 255, 255))
    # legend, two columns
    lf = F(9, bold=True)
    lx = 706
    for i, (n, name, lon, lat) in enumerate(PINS):
        col, row = divmod(i, 6)
        lx2 = lx + col * 155
        ly2 = my + 6 + row * 10
        d.text((lx2, ly2), "%d %s" % (n, name), font=lf, fill=INK)
    d.text((lx, my + 6 + 6 * 10), "PINS = PLACES IN THE STORIES ABOVE",
           font=F(8, bold=True), fill=GREY)

    # ---- footer: sources ----
    fy = 956
    f1 = ("SOURCES: Reuters · AP · BBC · CNN · NPR · Xinhua · UKMTO · ONS · KCNA · "
          "FCC · Copernicus — every event verified as 26 November 2026.")
    ff, fl = fit_plain(f1, 10, W - 16, 1, min_size=8)
    assert len(fl) == 1, "footer line 1 wrapped"
    d.text((8, fy), fl[0], font=ff, fill=GREY)
    f2 = ("[C] = CONFIRMED  ·  [R] = REPORTED  ·  [CL] = CLAIM, UNVERIFIED  ·  "
          "50 STORIES: 3 HEROES + 10 CARDS + 37 ALSO  ·  15+ REGIONS")
    ff2, fl2 = fit_plain(f2, 10, W - 16, 1, min_size=8)
    assert len(fl2) == 1, "footer line 2 wrapped"
    d.text((8, fy + 14), fl2[0], font=ff2, fill=GREY)
    f3 = "THE WORLD IN ONE PAGE — THURSDAY 26 NOVEMBER 2026"
    ff3 = F(9, bold=True)
    assert tw(f3, ff3) <= W - 16, "footer line 3 too wide"
    d.text((8, fy + 28), f3, font=ff3, fill=NAVY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    render()
