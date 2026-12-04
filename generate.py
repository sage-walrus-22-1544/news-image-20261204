#!/usr/bin/env python3
"""Build the front page of 4 December 2026 world news as one 1024x1024 PNG.

Deterministic: no network, no clock, no randomness. Every string, colour
and coordinate below is fixed, so two runs write identical bytes.

Layout (top to bottom):
  masthead band -> lead story panel -> "the day in brief" 3-column grid
  (29 short items, 2 lines each) -> markets ticker strip -> sources footer.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

PAPER = (246, 241, 231)
INK = (24, 24, 22)
NAVY = (20, 33, 61)
GOLD = (176, 141, 58)
RED = (178, 34, 34)
MUTED = (96, 90, 80)
RULE = (190, 182, 166)

CAT_COLORS = {
    "UKRAINE": (178, 34, 34),
    "GERMANY": (40, 40, 40),
    "RUSSIA": (120, 30, 60),
    "NATO": (30, 70, 130),
    "DIPLOMACY": (60, 90, 60),
    "VENEZUELA": (150, 90, 20),
    "SERBIA": (90, 60, 120),
    "EU": (20, 60, 140),
    "GAZA": (140, 90, 20),
    "TECH": (30, 110, 110),
    "USA": (25, 55, 110),
    "MARKETS": (20, 110, 60),
    "CLIMATE": (30, 120, 80),
    "SPACE": (70, 60, 140),
    "SUDAN": (150, 80, 30),
    "MIDDLE EAST": (140, 60, 60),
    "ASIA": (180, 110, 20),
}

# 30 items, all dated / reported on Friday 4 December 2026.
# Lead first; the other 29 fill the brief grid.
STORIES = [
    {
        "cat": "UKRAINE",
        "headline": "Russian strikes kill eight in Kyiv; shopping centre hit",
        "dek": "Fourth day of heavy bombardment. 24 killed across Ukraine on "
               "Wednesday; the German embassy was damaged and a mall strike "
               "in Obolon killed four.",
    },
    {
        "cat": "GERMANY",
        "headline": "Berlin summons envoy, sends more IRIS-T missiles",
        "dek": "Germany pledges air-defence missiles after a drone strike damaged its Kyiv embassy.",
    },
    {
        "cat": "RUSSIA",
        "headline": "Moscow summons UK, French envoys over 'fake' transcript",
        "dek": "Lavrov claims a leaked Macron-Burnham call is authentic; London and Paris call it forged.",
    },
    {
        "cat": "UKRAINE",
        "headline": "Kyiv fires hundreds of drones into Russia",
        "dek": "Moscow says 918 drones were downed overnight across 20 regions and annexed Crimea.",
    },
    {
        "cat": "NATO",
        "headline": "US not blocking Patriot missiles for Kyiv",
        "dek": "NATO says delivery delays are a munitions shortage, not a US block.",
    },
    {
        "cat": "DIPLOMACY",
        "headline": "Rubio: Putin 'not serious' about peace talks",
        "dek": "The US secretary of state tells NATO allies Moscow is stalling, the WSJ reports.",
    },
    {
        "cat": "DIPLOMACY",
        "headline": "Witkoff, Kushner meet European advisers on peace",
        "dek": "US envoys press Britain, France and Germany on a plan to end the war in Ukraine.",
    },
    {
        "cat": "VENEZUELA",
        "headline": "Exiled leader Gonzalez returns home",
        "dek": "Edmundo Gonzalez lands in Caracas after Maduro's removal; Machado greets crowds.",
    },
    {
        "cat": "SERBIA",
        "headline": "Ruling party boycotts presidential election",
        "dek": "Vucic's party pulls out of the 27 December vote; the Student List's Sacic is favourite.",
    },
    {
        "cat": "EU",
        "headline": "EU cuts asylum relocation pledges",
        "dek": "States agree 30,000 relocations or 600m euros for 2027, below the Commission's plan.",
    },
    {
        "cat": "GAZA",
        "headline": "500 international troops due in Gaza in two months",
        "dek": "Al Jazeera reports a stabilisation-force deployment is taking shape.",
    },
    {
        "cat": "TECH",
        "headline": "Nvidia chief admits chips smuggled to China",
        "dek": "Jensen Huang grilled in a televised Senate hearing over export controls and scandal.",
    },
    {
        "cat": "USA",
        "headline": "Trump signs permitting overhaul, touts Keystone XL",
        "dek": "Bipartisan bill signed Thursday; the president promotes a pipeline revival.",
    },
    {
        "cat": "USA",
        "headline": "Trump: Nobel chair ouster shows prize 'political'",
        "dek": "The president says the Peace Prize is 'politically controlled' after the chair's removal.",
    },
    {
        "cat": "USA",
        "headline": "Trump issues 63 pardons and commutations",
        "dek": "A year-end clemency batch is signed at the White House.",
    },
    {
        "cat": "USA",
        "headline": "Impeachment articles filed over Iran war",
        "dek": "Representative Al Green submits articles against the president.",
    },
    {
        "cat": "TECH",
        "headline": "Tech giants urge encryption upgrade vs AI threat",
        "dek": "OpenAI, Anthropic, Google, Microsoft, Apple and Cloudflare warn on decryption risk.",
    },
    {
        "cat": "TECH",
        "headline": "DoorDash breach used AI tools, firm says",
        "dek": "Attackers used automated AI in a November intrusion exposing customer data.",
    },
    {
        "cat": "MARKETS",
        "headline": "Bitcoin suffers sharpest sell-off in four years",
        "dek": "Crypto crash revives AI fears; European stocks mixed as tech drags.",
    },
    {
        "cat": "MARKETS",
        "headline": "Oil slides as inventories rise",
        "dek": "Brent falls $2.39 to $92.94; WTI down $2.63 to $84.36 a barrel.",
    },
    {
        "cat": "MARKETS",
        "headline": "Yen past 160; Bessent, Katayama talk",
        "dek": "Japan retail bond sales hit 2.03tn yen in November, the most since 2006.",
    },
    {
        "cat": "MARKETS",
        "headline": "Euro hits 20-month low vs dollar",
        "dek": "The dollar is at its strongest since March 2025 as Fed hike bets grow.",
    },
    {
        "cat": "MARKETS",
        "headline": "US jobs report due; traders await payrolls",
        "dek": "Friday's nonfarm payrolls will test rate-rise bets.",
    },
    {
        "cat": "CLIMATE",
        "headline": "Strongest El Nino since 1950 to run into 2027",
        "dek": "The WMO puts the odds of it lasting through March 2027 at nearly 100%.",
    },
    {
        "cat": "CLIMATE",
        "headline": "Extreme summer weather cost EU 112bn euros",
        "dek": "The bill is double last year's, new figures show.",
    },
    {
        "cat": "SPACE",
        "headline": "Gaia maps Milky Way in record detail",
        "dek": "Thousands of exoplanet candidates and 23 dormant black holes found.",
    },
    {
        "cat": "SUDAN",
        "headline": "UAE quits Quad on Sudan, backs ceasefire",
        "dek": "The Emirates say their role in Sudan is now humanitarian only.",
    },
    {
        "cat": "MIDDLE EAST",
        "headline": "Four Syrian officers killed at Saudi naval base",
        "dek": "A navy commander is among the dead in Thursday's attack.",
    },
    {
        "cat": "ASIA",
        "headline": "Nepal declares 3,915 dead from August floods",
        "dek": "The missing are declared dead, including 213 Indians, the disaster agency says.",
    },
    {
        "cat": "ASIA",
        "headline": "Indonesia rare earths worth over $200bn",
        "dek": "President Prabowo cites the finds at a Bali investment forum.",
    },
]

TICKER_SEGS = ["MARKETS  |  Brent $92.94 -2.5%", "WTI $84.36 -3%",
               "Bitcoin sell-off", "Yen past 160/$", "Euro 20-mo low",
               "Gold -2.5%", "Silver -6.2%", "US payrolls due today"]

FOOTER = ("Sources: BBC, Euronews, Ukrinform, Japan Times, wire reports - "
          "4 Dec 2026  |  30 stories  |  Generated deterministically, "
          "no network at run time")


def font(name, size):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % name, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def truncate(draw, text, fnt, max_w):
    """Cut text to one line that fits max_w, adding an ellipsis."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    words = text.split(" ")
    out = ""
    for word in words:
        trial = (out + " " + word).strip()
        if draw.textlength(trial + " ...", font=fnt) <= max_w:
            out = trial
        else:
            break
    return (out + " ...").strip()


def chip(draw, x, y, label):
    fnt = font("-Bold", 11)
    w = int(draw.textlength(label, font=fnt)) + 14
    h = 18
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4,
                           fill=CAT_COLORS.get(label, NAVY))
    draw.text((x + 7, y + 3), label, font=fnt, fill=(255, 255, 255))
    return w


def draw_masthead(draw):
    draw.rectangle([0, 0, W, 92], fill=NAVY)
    draw.rectangle([0, 92, W, 96], fill=GOLD)
    title = font("-Bold", 44)
    draw.text((24, 20), "THE WORLD IN ONE PAGE", font=title, fill=(255, 255, 255))
    date_f = font("-Bold", 17)
    date = "FRIDAY  -  4 DECEMBER 2026"
    dw = draw.textlength(date, font=date_f)
    draw.text((W - 24 - dw, 34), date, font=date_f, fill=(216, 196, 140))


def draw_lead(draw):
    lead = STORIES[0]
    x0, y0, x1, y1 = 24, 108, 1000, 322
    draw.rectangle([x0, y0, x1, y1], outline=RULE, width=2, fill=(255, 255, 255))
    draw.rectangle([x0, y0, x1, y0 + 4], fill=RED)
    chip(draw, x0 + 16, y0 + 16, "LEAD  -  " + lead["cat"])
    hf = font("-Bold", 33)
    lines = wrap(draw, lead["headline"], hf, 620)
    y = y0 + 46
    for ln in lines[:2]:
        draw.text((x0 + 16, y), ln, font=hf, fill=INK)
        y += 38
    df = font("", 16)
    dlines = wrap(draw, lead["dek"], df, 620)
    y += 4
    for ln in dlines[:3]:
        draw.text((x0 + 16, y), ln, font=df, fill=(60, 58, 52))
        y += 22
    # right-hand skyline motif: abstract towers + rising sun, fixed geometry
    gx0, gy0, gx1, gy1 = 700, y0 + 16, 984, y1 - 16
    draw.rectangle([gx0, gy0, gx1, gy1], fill=(232, 226, 212))
    draw.ellipse([gx1 - 78, gy0 + 12, gx1 - 18, gy0 + 72], fill=(214, 158, 74))
    towers = [(712, 60, 748, 182), (754, 20, 792, 182), (798, 42, 830, 182),
              (836, 6, 876, 182), (882, 50, 916, 182), (922, 28, 952, 182)]
    for (tx0, ty0, tx1, ty1) in towers:
        draw.rectangle([tx0, gy0 + ty0, tx1, gy0 + ty1], fill=NAVY)
        for wy in range(gy0 + ty0 + 10, gy0 + ty1 - 6, 14):
            draw.rectangle([tx0 + 6, wy, tx0 + 12, wy + 6], fill=(216, 196, 140))
            draw.rectangle([tx1 - 12, wy, tx1 - 6, wy + 6], fill=(216, 196, 140))
    draw.rectangle([gx0, gy1 - 8, gx1, gy1], fill=GOLD)


def draw_briefs(draw):
    """29 items in 3 columns, 10/10/9 rows, fixed 57px row pitch."""
    hf = font("-Bold", 14)
    df = font("", 12)
    cf = font("-Bold", 11)
    sec = font("-Bold", 18)
    draw.text((24, 340), "THE DAY IN BRIEF", font=sec, fill=NAVY)
    draw.line([24, 366, 1000, 366], fill=RULE, width=2)
    briefs = STORIES[1:]
    cols = [briefs[i::3] for i in range(3)]
    col_x = [24, 352, 680]
    col_w = 320
    row_h = 57
    for ci, col in enumerate(cols):
        x = col_x[ci]
        for ri, s in enumerate(col):
            y = 378 + ri * row_h
            cat = s["cat"]
            cw = int(draw.textlength(cat + "  ", font=cf)) + 2
            draw.text((x, y), cat, font=cf,
                      fill=CAT_COLORS.get(cat, NAVY))
            head = s["headline"]
            lines = wrap(draw, head, hf, col_w - cw)
            hy = y
            for ln in lines[:1]:
                draw.text((x + cw, hy), ln, font=hf, fill=INK)
                hy += 17
            # second headline line, full width
            for ln in lines[1:2]:
                draw.text((x, hy), ln, font=hf, fill=INK)
                hy += 17
            dek = truncate(draw, s["dek"], df, col_w)
            draw.text((x, hy + 1), dek, font=df, fill=(70, 66, 58))
            draw.line([x, y + row_h - 8, x + col_w, y + row_h - 8],
                      fill=(226, 220, 208), width=1)


def draw_bottom(draw):
    y = 962
    draw.rectangle([0, y, W, y + 30], fill=NAVY)
    tf = font("-Bold", 13)
    ticker = ""
    for seg in TICKER_SEGS:
        trial = (ticker + "   " + seg).strip() if ticker else seg
        if draw.textlength(trial, font=tf) <= W - 48:
            ticker = trial
        else:
            break
    draw.text((24, y + 7), ticker, font=tf, fill=(255, 255, 255))
    ff = font("", 11)
    draw.text((24, 998), FOOTER, font=ff, fill=MUTED)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_lead(draw)
    draw_briefs(draw)
    draw_bottom(draw)
    return img


def main():
    img = build()
    here = os.path.dirname(os.path.abspath(__file__))
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or (
        "/output" if os.path.isdir("/output") else here)
    os.makedirs(outdir, exist_ok=True)
    img.save(os.path.join(outdir, "entry.png"), format="PNG")
    os.chmod(os.path.join(outdir, "entry.png"), 0o644)
    if outdir != here:
        try:
            img.save(os.path.join(here, "entry.png"), format="PNG")
        except OSError:
            pass  # the grader mounts the repository read-only; /output is the entry
    print("wrote entry.png (%dx%d)" % (W, H))


if __name__ == "__main__":
    main()
