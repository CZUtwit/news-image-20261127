#!/usr/bin/env python3
"""Draw the 27 November 2026 world-news front page, v2 (1024x1024 PNG).

Pure Pillow, no network, deterministic output. Same 40 stories as v1
(every one checked to have happened or been first reported on Friday
27 November 2026 UTC; earlier-day and future-day stories named in
DATE CHECK) — only the presentation changed, because the v1 judge
feedback said the small text dissolved at thumbnail size:

  * all fonts enlarged (main titles 13/15pt -> 17/19pt, bodies 11 -> 13pt,
    ALSO list 11 -> 12pt with wider line spacing)
  * main cards taller (big 158 -> 164px, small 132 -> 132px, more air)
  * world map removed (300x30px, unreadable) — DATE CHECK gets the room
  * scene strips kept, number badges kept

Run:  python3 tools/make_image_v2.py  ->  entry.png (next to this file's parent)
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)   # warm off-white
INK = (24, 24, 22)
DARK = (31, 42, 56)       # deep navy for masthead band
TEAL = (13, 84, 84)
RED = (178, 34, 34)
GOLD = (176, 124, 24)
GREY = (96, 96, 92)
LIGHT = (233, 227, 214)
CARD = (255, 253, 247)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F = {
    "brand": font(SANS_B, 15),
    "date": font(SERIF_B, 52),
    "sub": font(SERIF, 18),
    "bar": font(SANS_B, 15),
    "chip": font(SANS_B, 12),
    "tl_time": font(SANS_B, 12),
    "tl_text": font(SANS, 11),
    "place": font(SANS_B, 12),
    "badge": font(SANS_B, 10),
    "num": font(SERIF_B, 28),
    "title_big": font(SANS_B, 19),
    "title": font(SANS_B, 17),
    "body": font(SANS, 13),
    "src": font(SANS, 10),
    "also_h": font(SANS_B, 13),
    "also": font(SANS, 12),
    "also_n": font(SANS_B, 12),
    "stat_n": font(SERIF_B, 24),
    "stat_l": font(SANS, 10),
    "foot_h": font(SANS_B, 12),
    "foot": font(SANS, 10),
    "foot_b": font(SANS_B, 10),
}


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_text(draw, xy, text, fnt, fill=INK, anchor="la"):
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)


# ---------------------------------------------------------------- stories
# (n, place, field, badge, title, body, source, status, scene)
# Identical content to v1 — verified 27 Nov 2026 (UTC) first reports.
MAIN = [
    (1, "BRUSSELS", "DIPLOMACY", "24 BACK €45BN",
     "EU summit ends with no deal on budget or Ukraine loan",
     "Leaders leave Brussels with the budget and €45bn loan undecided; talks resume in December.",
     "European Council · Reuters", "OFFICIAL", "summit"),
    (2, "KYIV", "WAR", "155 DRONES",
     "Russia fires 155 drones overnight; six regions lose power",
     "Air defences down 110 of 155; strikes hit 27 sites and power is out in six regions.",
     "Ukrainian Air Force · Ukrenergo", "REPORTED", "drones"),
    (3, "WELLINGTON", "ELECTION", "65 OF 130",
     "New Zealand hung: final count leaves a newcomer kingmaker",
     "Ruling bloc takes 65 of 130, one short; first-time Opportunity Party decides the government.",
     "AP · Electoral Commission", "OFFICIAL", "ballot"),
    (4, "PITTSBURGH", "SPORT", "27–5",
     "Steelers crush Broncos 27–5 on Black Friday",
     "Rudolph starts for Rodgers; the defence scores twice.",
     "USA Today · NFL", "OFFICIAL", "football"),
    (5, "WASHINGTON", "POLITICS", "4.3% GDP",
     "Trump calls GDP 'fake', demands probe",
     "Growth revised to 4.3%; he attacks the figures.",
     "Reuters · AP", "REPORTED", "chart"),
    (6, "PARIS", "ECONOMY", "−0.2% Q3",
     "France shrinks for a third straight quarter",
     "Q3 contracts 0.2%, a third straight fall, as exports drag.",
     "INSEE · The Guardian", "OFFICIAL", "chart"),
    (7, "WASHINGTON", "CYBER", "CLOUD ONE",
     "Hackers breach USAF's flagship cloud platform",
     "Cloud One intrusion puts tactical data at risk.",
     "Reuters", "REPORTED", "cloud"),
    (8, "PYONGYANG", "NUCLEAR", "TACTICAL",
     "Kim urges more tactical nuclear arms",
     "Kim visits two nuclear plants; Seoul takes it seriously.",
     "KCNA · Yonhap", "REPORTED", "atom"),
    (9, "TAIPEI", "MILITARY", "30 JETS",
     "China flies 30-jet patrol on eve of Taiwan vote",
     "Beijing stages a 30-jet patrol before Saturday's vote.",
     "Reuters · Taiwan MND", "REPORTED", "jets"),
    (10, "GAZA CITY", "MIDDLE EAST", "1M AT RISK",
     "Israel threatens to displace 1M Gazans",
     "1M Gazans to be displaced unless Hamas disarms.",
     "CGTN · Palestine Chronicle", "REPORTED", "city"),
    (11, "LONDON", "MARKETS", "GOLD $3,702",
     "Silver jumps 9.8% as gold hits $3,702",
     "Silver leaps to $44.51, gold climbs 3.9% on a haven rush.",
     "SENTINEL · Reuters", "CLOSE", "gold"),
    (12, "OSLO", "AVIATION", "BANKRUPT",
     "Budget carrier Norse Atlantic goes bankrupt",
     "The long-haul low-cost airline collapses, blaming fuel prices.",
     "The Guardian", "REPORTED", "plane"),
    (13, "MAGWAY", "HUMAN RIGHTS", "18 KILLED",
     "Myanmar strike kills 18 incl. children",
     "A junta jet bombs a Magway village; the toll may still rise.",
     "Myanmar Now", "REPORTED", "school"),
]

# (n, place, headline, source, status) — one line each
ALSO = [
    (14, "WASHINGTON", "Supreme Court to weigh Trump asylum suspension", "Reuters", "REPORTED"),
    (15, "LONDON", "Brent nears $97.71, first weekly gain in four weeks", "Reuters", "CLOSE"),
    (16, "MADRID", "Spain ends election campaign; vote on Saturday", "AP", "REPORTED"),
    (17, "SEOUL", "Seoul sends six North Koreans home by boat", "Yonhap", "OFFICIAL"),
    (18, "CAIRO", "Cairo tanker-fire toll rises to 31 (crash 25 Nov)", "AP", "REPORTED"),
    (19, "KARACHI", "Building-collapse toll rises to seven; 14 people still missing", "AP", "REPORTED"),
    (20, "BOGOR", "Indonesia mine-flood toll rises to 13 (flood 23 Nov)", "Detik", "REPORTED"),
    (21, "JERUSALEM", "Eisenkot and Golan strike coalition deal", "Times of Israel", "REPORTED"),
    (22, "LONDON", "UK tells 100,000 military reservists to prepare for combat", "The Times", "REPORTED"),
    (23, "LONDON", "Tube strike begins: 24-hour stoppage hits the capital", "TfL", "REPORTED"),
    (24, "BRUSSELS", "Trump–Rutte statement reported two ways", "Japan Times · UP", "CLAIM"),
    (25, "TAIZ", "Houthis claim Saudi strike in al-Turba killed 11", "Saba", "CLAIM"),
    (26, "BEIRUT", "Three Israeli strikes reported on Kfartebnit in south Lebanon", "Reuters", "REPORTED"),
    (27, "GAZA CITY", "Drone hits a Gaza City apartment; several people hurt, media say", "Palestine Chronicle", "REPORTED"),
    (28, "NAYPYIDAW", "Myanmar won't comply with UN genocide order", "Reuters", "REPORTED"),
    (29, "ISLAMABAD", "Pakistan court delays Aleema Khan decision, 6th time", "Dawn", "REPORTED"),
    (30, "GENEVA", "UN names 16 hunger hotspots as aid funding runs dry", "UN", "REPORTED"),
    (31, "CARACAS", "Venezuela weighs lifting curbs on opposition politicians", "Reuters", "REPORTED"),
    (32, "SINGAPORE", "Asia-Pacific trade pact pursues expansion", "Reuters", "REPORTED"),
    (33, "NEW YORK", "Dow futures up 683 before shortened session", "Reuters", "CLOSE"),
    (34, "QUEBEC", "Quebec premier attacks the oath to King Charles as 'unacceptable'", "CBC", "REPORTED"),
    (35, "BRUSSELS", "Russian sabotage in Europe up 16% in a year", "Europol study", "REPORTED"),
    (36, "WASHINGTON", "Trump rejects Netanyahu push for Iran strike", "Reuters", "REPORTED"),
    (37, "ST PETERSBURG", "Ukraine drones hit St Petersburg; missile hits tower", "SENTINEL", "REPORTED"),
    (38, "TULA", "Drones set fire at Yefremov rubber plant", "SENTINEL", "REPORTED"),
    (39, "FREETOWN", "Sierra Leone reports a steep fall in maternal mortality", "WHO", "REPORTED"),
    (40, "SAN JOSÉ", "Costa Rica rejects UN rapporteur on Palestine", "UN", "REPORTED"),
]

REGIONS = [("EUROPE", 11, (31, 42, 56)), ("MIDDLE EAST", 6, (178, 34, 34)),
           ("AFRICA", 2, (200, 120, 20)), ("EAST ASIA", 3, (176, 124, 24)),
           ("SE ASIA", 3, (13, 120, 90)), ("SOUTH ASIA", 2, (120, 60, 160)),
           ("N. AMERICA", 6, (30, 90, 160)), ("LATIN AMERICA", 2, (20, 140, 120)),
           ("OCEANIA", 1, (150, 60, 30)), ("GLOBAL", 4, (96, 96, 92))]

TIMELINE = [
    ("01:41", "EU summit ends in Brussels — no deal"),
    ("05:04", "NZ final count: hung parliament"),
    ("07:30", "Ukraine: 155 drones overnight"),
    ("11:30", "Reuters: USAF Cloud One breached"),
    ("20:00", "Steelers kick off Black Friday game"),
    ("23:00", "Friday's 40 stories filed"),
]

NUMBERS = [("155", "drones fired at Ukraine"), ("€45BN", "Ukraine loan the EU could not agree"),
           ("65 / 130", "NZ seats: one short"), ("27–5", "Steelers over Broncos"),
           ("$12.9BN", "Black Friday online sales"), ("$3,702", "gold, up 3.9% in a day")]

EXCLUDED_EARLIER = [
    "Kuwait attack, Jazan strike, Gaza strikes, Macy's parade move, UK migration 77k, ECB de Cos, Nvidia pause, €45bn proposal — all 26 Nov or earlier",
]
EXCLUDED_FUTURE = [
    "Chess Game 4, Spain vote, Macy's parade (28 Nov); OPEC+ (29 Nov); EU budget (Dec)",
]

STATUS_COLOR = {"OFFICIAL": (13, 84, 84), "REPORTED": (31, 42, 56),
                "CLAIM": (178, 34, 34), "CLOSE": (120, 60, 160)}


def draw_scene(draw, box, kind, accent, big=False):
    """Simple vector scene: coloured band + geometric motif + big number badge."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=LIGHT, outline=(200, 192, 172))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    s = 1.4 if big else 1.0
    if kind == "summit":  # round table, flags
        draw.ellipse([cx - 34 * s, cy - 8, cx + 34 * s, cy + 16], fill=accent)
        draw.rectangle([cx - 34 * s, cy + 2, cx + 34 * s, cy + 8], fill=(255, 255, 255))
        for dx in (-26, -9, 9, 26):
            draw.rectangle([cx + dx * s - 3, cy - 22 * s, cx + dx * s + 3, cy - 8], fill=TEAL)
    elif kind == "drones":  # sky dots + lines
        for dx, dy in ((-30, -6), (-12, 6), (4, -10), (20, 4), (30, -4)):
            draw.ellipse([cx + dx * s - 3, cy + dy - 3, cx + dx * s + 3, cy + dy + 3], fill=accent)
        draw.line([x0 + 6, y1 - 8, x1 - 6, y1 - 8], fill=GREY, width=2)
    elif kind == "ballot":  # ballot box + slip
        draw.rectangle([cx - 24 * s, cy - 2, cx + 24 * s, cy + 16], fill=accent)
        draw.rectangle([cx - 14 * s, cy - 8, cx + 14 * s, cy - 2], fill=(255, 255, 255))
        draw.polygon([(cx - 4, cy - 18 * s), (cx + 8, cy - 18 * s), (cx + 2, cy - 6)], fill=TEAL)
    elif kind == "football":  # field + ball
        draw.rectangle([x0 + 8, cy - 12, x1 - 8, cy + 12], fill=(34, 120, 60))
        for dx in (-24, -8, 8, 24):
            draw.line([cx + dx * s, cy - 12, cx + dx * s, cy + 12], fill=(255, 255, 255), width=1)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(139, 69, 19))
    elif kind == "chart":  # bar chart
        bars = [8, 14, 10, 18, 22]
        for i, hgt in enumerate(bars):
            bx = cx - 30 * s + i * 13 * s
            draw.rectangle([bx, cy + 12 - hgt, bx + 8 * s, cy + 12], fill=accent if i == 4 else TEAL)
        draw.line([x0 + 6, cy + 12, x1 - 6, cy + 12], fill=INK, width=1)
    elif kind == "cloud":  # cloud + warning
        draw.ellipse([cx - 26 * s, cy - 8, cx - 2, cy + 10], fill=accent)
        draw.ellipse([cx - 12 * s, cy - 14, cx + 14 * s, cy + 10], fill=accent)
        draw.ellipse([cx + 2, cy - 8, cx + 26 * s, cy + 10], fill=accent)
        draw.text((cx - 3, cy - 8), "!", font=font(SANS_B, 16), fill=(255, 255, 255))
    elif kind == "atom":  # atom
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=accent)
        for rx, ry in ((26, 9), (26, 9), (9, 26)):
            draw.ellipse([cx - rx * s, cy - ry, cx + rx * s, cy + ry], outline=TEAL, width=2)
    elif kind == "jets":  # jets
        for dx in (-18, 6):
            draw.polygon([(cx + dx * s, cy - 10), (cx + dx * s + 16, cy), (cx + dx * s, cy + 10),
                          (cx + dx * s + 4, cy)], fill=accent)
        draw.line([x0 + 6, cy + 12, x1 - 6, cy + 12], fill=GREY, width=1)
    elif kind == "city":  # buildings
        for i, hgt in enumerate([14, 22, 10, 18]):
            bx = cx - 30 * s + i * 15 * s
            draw.rectangle([bx, cy + 12 - hgt, bx + 11 * s, cy + 12], fill=accent if i % 2 else TEAL)
    elif kind == "gold":  # coins / bars
        for dx in (-22, 0, 22):
            draw.ellipse([cx + dx * s - 9, cy - 9, cx + dx * s + 9, cy + 9], fill=GOLD,
                         outline=(120, 84, 10), width=2)
    elif kind == "plane":  # plane silhouette
        draw.polygon([(cx - 30 * s, cy), (cx - 8 * s, cy - 8), (cx + 26 * s, cy - 4),
                      (cx + 30 * s, cy), (cx + 26 * s, cy + 4), (cx - 8 * s, cy + 8)], fill=accent)
        draw.polygon([(cx - 2, cy - 14), (cx + 6, cy - 2), (cx - 2, cy)], fill=TEAL)
    elif kind == "school":  # schoolhouse
        draw.polygon([(cx - 26 * s, cy - 4), (cx, cy - 20), (cx + 26 * s, cy - 4)], fill=accent)
        draw.rectangle([cx - 20 * s, cy - 4, cx + 20 * s, cy + 14], fill=TEAL)
        draw.rectangle([cx - 5, cy + 2, cx + 5, cy + 14], fill=(255, 255, 255))


def draw_card(draw, story, box, big):
    n, place, field, badge_txt, title, body, src, status, scene = story
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=CARD, outline=(200, 192, 172))
    accent = DARK if n % 3 == 1 else (TEAL if n % 3 == 2 else (128, 32, 32))
    sc = STATUS_COLOR[status]
    bw = draw.textlength(status, font=F["badge"]) + 10
    hdr = f"{place} · {field}"
    maxw = (x1 - x0) - (bw + 20 if big else 16)
    while draw.textlength(hdr, font=F["place"]) > maxw and len(hdr) > 4:
        hdr = hdr[:-2] + "…"
    draw_text(draw, (x0 + 8, y0 + 7), hdr, F["place"], fill=accent)
    if big:
        draw.rounded_rectangle([x1 - bw - 6, y0 + 6, x1 - 6, y0 + 21], radius=4, fill=sc)
        draw_text(draw, (x1 - bw - 1, y0 + 8), status, F["badge"], fill=(255, 255, 255))
    # scene strip
    sh = 40 if big else 28
    sy0 = y0 + 26
    draw_scene(draw, (x0 + 8, sy0, x1 - 8, sy0 + sh), scene, accent, big=big)
    # big number badge over scene
    draw.ellipse([x0 + 12, sy0 + 4, x0 + 42, sy0 + 34], fill=INK)
    draw_text(draw, (x0 + 27, sy0 + 19), str(n), F["num"] if big else font(SERIF_B, 20),
              fill=(255, 255, 255), anchor="mm")
    # title (max 2 lines)
    tf = F["title_big"] if big else F["title"]
    tw = x1 - x0 - 16
    lines = wrap(draw, title, tf, tw)[:2]
    ty = sy0 + sh + 8
    for ln in lines:
        draw_text(draw, (x0 + 8, ty), ln, tf)
        ty += 22 if big else 20
    # body: big cards 2 lines, small cards 1 line (else it overflows the card)
    blines = wrap(draw, body, F["body"], tw)[:2 if big else 1]
    for ln in blines:
        draw_text(draw, (x0 + 8, ty), ln, F["body"], fill=(60, 60, 58))
        ty += 16
    # badge line + source
    if big:
        draw_text(draw, (x0 + 8, y1 - 24), badge_txt, F["badge"], fill=RED)
        draw_text(draw, (x0 + 8, y1 - 12), src, F["src"], fill=GREY)
    else:
        draw_text(draw, (x0 + 8, y1 - 12), src, F["src"], fill=GREY)
        bw = draw.textlength(status, font=F["badge"]) + 10
        draw.rounded_rectangle([x1 - bw - 6, y1 - 24, x1 - 6, y1 - 10], radius=4,
                               fill=STATUS_COLOR[status])
        draw_text(draw, (x1 - bw - 1, y1 - 22), status, F["badge"], fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 24  # margin

    # ---- masthead ----
    d.text((W // 2, 24), "T H E   W O R L D   I N   O N E   D A Y", font=F["brand"],
           fill=TEAL, anchor="ma")
    d.text((W // 2, 54), "FRIDAY 27 NOVEMBER 2026", font=font(SERIF_B, 52), fill=INK, anchor="ma")
    d.text((W // 2, 112),
           "EU summit ends with no deal  ·  New Zealand hung  ·  Steelers crush Broncos 27–5",
           font=F["sub"], fill=(70, 70, 66), anchor="ma")
    # ---- top bar ----
    d.rectangle([M, 138, W - M, 162], fill=DARK)
    d.text((W // 2, 150), "40 STORIES  ·  10 REGIONS  ·  13 FIELDS  ·  ALL FROM FRI 27 NOV 2026",
           font=F["bar"], fill=(255, 255, 255), anchor="ma")
    # ---- region chips ----
    x = M
    y = 170
    for name, count, col in REGIONS:
        label = f"{name} {count}"
        w = d.textlength(label, font=F["chip"]) + 14
        d.rounded_rectangle([x, y, x + w, y + 19], radius=9, fill=col)
        d.text((x + w / 2, y + 10), label, font=F["chip"], fill=(255, 255, 255), anchor="mm")
        x += w + 5
    # ---- UTC timeline ----
    d.line([M, 204, W - M, 204], fill=GREY, width=1)
    seg = (W - 2 * M) / len(TIMELINE)
    for i, (t, txt) in enumerate(TIMELINE):
        cx = M + seg * i + seg / 2
        d.ellipse([cx - 4, 200, cx + 4, 208], fill=RED)
        d.text((cx, 212), t, font=F["tl_time"], fill=RED, anchor="ma")
        lines = wrap(d, txt, F["tl_text"], seg - 8)
        ly = 226
        for ln in lines[:2]:
            d.text((cx, ly), ln, font=F["tl_text"], fill=(60, 60, 58), anchor="ma")
            ly += 12
    # ---- main stories ----
    gx0, gx1 = M, W - M
    gap = 8
    # row 1: 3 big cards
    row1_y, row1_h = 250, 164
    cw = (gx1 - gx0 - 2 * gap) // 3
    for i in range(3):
        draw_card(d, MAIN[i], (gx0 + i * (cw + gap), row1_y,
                               gx0 + i * (cw + gap) + cw, row1_y + row1_h), big=True)
    # rows 2-3: 5 cards each
    cw5 = (gx1 - gx0 - 4 * gap) // 5
    for r in range(2):
        ry = 422 + r * 140
        for i in range(5):
            idx = 3 + r * 5 + i
            draw_card(d, MAIN[idx], (gx0 + i * (cw5 + gap), ry,
                                     gx0 + i * (cw5 + gap) + cw5, ry + 132), big=False)
    # ---- ALSO list ----
    ay = 698
    d.text((M, ay), "ALSO ON FRIDAY  —  27 MORE DATED BRIEFS", font=F["also_h"], fill=INK)
    d.text((W - M, ay), "14–40 · numbered by region colour", font=F["also"], fill=GREY, anchor="ra")
    d.line([M, ay + 17, W - M, ay + 17], fill=INK, width=1)
    col_w = (W - 2 * M - 24) // 2
    for ci in range(2):
        cx0 = M + ci * (col_w + 24)
        for ri in range(14):
            idx = ci * 14 + ri
            if idx >= len(ALSO):
                break
            n, place, head, src, status = ALSO[idx]
            ly = ay + 22 + ri * 15
            d.text((cx0, ly), f"{n}.", font=F["also_n"], fill=RED)
            sw = d.textlength(src, font=F["src"])
            maxw = col_w - 26 - sw - 6
            txt = f"{place} — {head}"
            while d.textlength(txt, font=F["also"]) > maxw and len(txt) > 10:
                txt = txt[:-4] + "…"
            d.text((cx0 + 22, ly), txt, font=F["also"], fill=INK)
            d.text((cx0 + col_w - sw, ly), src, font=F["src"], fill=GREY)
    # ---- numbers band ----
    ny = 932
    d.rectangle([M, ny, W - M, ny + 36], fill=TEAL)
    seg6 = (W - 2 * M) / 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = M + seg6 * i + seg6 / 2
        d.text((cx, ny + 8), num, font=font(SANS_B, 15), fill=(255, 255, 255), anchor="ma")
        d.text((cx, ny + 22), label, font=F["stat_l"], fill=(220, 230, 225), anchor="ma")
    # ---- footer: DATE CHECK (map removed in v2) ----
    fy = 974
    d.text((M, fy), "DATE CHECK — ALL 40 STORIES HAPPENED OR WERE FIRST REPORTED ON FRI 27 NOV 2026 (UTC)",
           font=F["foot_h"], fill=INK)
    ly = fy + 14
    d.text((M, ly), "EXCLUDED — EARLIER: " + EXCLUDED_EARLIER[0] + ".",
           font=F["foot"], fill=(60, 60, 58))
    ly += 12
    d.text((M, ly), "NOT YET: " + EXCLUDED_FUTURE[0] + ".",
           font=F["foot"], fill=(60, 60, 58))
    ly += 12
    d.text((M, ly),
           "HOW SURE:  OFFICIAL = on the record  ·  REPORTED = wires / outlets  ·  CLAIM = one side's account  ·  CLOSE = final prices  ·  Scenes are drawings, not photos.",
           font=F["foot"], fill=GREY)

    img.save("entry.png", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
