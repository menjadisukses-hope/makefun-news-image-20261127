#!/usr/bin/env python3
"""News Image — Friday 27 November 2026. One 1024x1024 flat-infographic
front page drawn from scratch with Pillow. Every illustration is drawn by
this program; no photos, no copied artwork. Data: research dossier
~/workspace/goals/bounty-make-fun-news-image-27-nov/hidden_files/research-20261127.md
(48 stories, all dated / first reported Fri 27 Nov 2026 UTC).
Run: python3 generate.py  ->  writes news.png (1024x1024, < 1 MiB).
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER   = (247, 243, 234)
INK     = (22, 19, 14)
MUTED   = (98, 90, 78)
RED     = (193, 39, 45)
DARKRED = (140, 22, 28)
CREAM   = (255, 252, 244)
LINE    = (190, 180, 162)
SKY     = (168, 205, 225)
SEA     = (176, 208, 224)
LAND    = (232, 214, 176)
LAND2   = (222, 200, 158)
REGION = {
    "NA": (142, 68, 173),   # purple
    "EU": (37, 99, 235),    # blue
    "ME": (217, 119, 6),    # amber
    "AF": (22, 163, 74),    # green
    "AS": (220, 38, 38),    # red
    "OC": (13, 148, 136),   # teal
}
REGION_NAME = {"NA": "N. America", "EU": "Europe", "ME": "Middle East",
               "AF": "Africa", "AS": "Asia", "OC": "Oceania"}

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype/dejavu"
def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)

F_SERIF      = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF_IT   = lambda s: ImageFont.truetype(
    "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf", s)
F_SANS       = lambda s: font("DejaVuSans.ttf", s)
F_SANS_B     = lambda s: font("DejaVuSans-Bold.ttf", s)
F_SANS_OB    = lambda s: ImageFont.truetype(
    "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf", s)
F_MONO       = lambda s: font("DejaVuSansMono.ttf", s)

# ---------------------------------------------------------------- text utils
def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def text_block(draw, x, y, text, fnt, max_w, fill=INK, leading=None, max_lines=None):
    """Draw wrapped text; returns y after the last line."""
    if leading is None:
        leading = int(fnt.size * 1.22)
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y

def fit_text(draw, text, fnt, max_w):
    """Shrink font size until text fits max_w (for headlines)."""
    size = fnt.size
    while size > 8 and draw.textlength(text, font=fnt) > max_w:
        size -= 1
        fnt = ImageFont.truetype(os.path.join(FD, "DejaVuSans-Bold.ttf"), size)
    return fnt

# ---------------------------------------------------------------- data
# (num, region, kicker, headline, sub, source, tag, badge, art)
LEADS = [
    (1, "ME", "KUWAIT \u00b7 DRONE STRIKE",
     "Two Italians killed in Kuwait drone strike blamed on Iran",
     "Two technicians on a Rheinmetall air-defence job die as Kuwaiti defences down drones; Kuwait and Italy blame Iran. Tehran calls it \u201csuspicious\u201d.",
     "BBC \u00b7 Al Jazeera \u00b7 CNBC", "CONFIRMED", "C", "kuwait"),
    (2, "NA", "US \u00b7 THANKSGIVING STORMS",
     "Thanksgiving storms leave 800,000+ without power across US",
     "Storms hit both coasts, cancel 400+ flights and force the first-ever postponement of the Macy\u2019s parade; waves near 9 m damage a California pier.",
     "AP \u00b7 BBC \u00b7 poweroutage.us", "CONFIRMED", "C", "storm"),
    (3, "EU", "BRUSSELS \u00b7 EU SUMMIT",
     "EU leaders fail to agree \u20ac1.58trn budget and \u20ac45bn Ukraine loan",
     "Summit ends early with no deal; 24 states back the loan but Germany wants all 27 to share it. Decisions pushed to December.",
     "European Council \u00b7 Guardian", "CONFIRMED", "C", "summit"),
]

SECONDARIES = [
    (4, "EU", "KYIV \u00b7 UKRAINE",
     "Trump: Putin must pull back; Zelensky warns",
     "Trump asked Putin to halt aggression; Zelensky warns of a strike.",
     "SCMP \u00b7 Al Jazeera \u00b7 BBC", "CONFIRMED", "C", "flags"),
    (5, "AF", "DR CONGO \u00b7 HEALTH",
     "Congo Ebola outbreak passes 12,000 cases",
     "12,021 cases, 5,904 deaths \u2014 second-largest outbreak on record.",
     "WAM \u00b7 NPR \u00b7 WHO", "REPORTED", "R", "virus"),
    (6, "NA", "WASHINGTON \u00b7 TRADE",
     "US proposes new tariffs on 14 trading partners",
     "Rates up to 40% on China, 15% on EU; partners reject rationale.",
     "AP \u00b7 BBC \u00b7 Guardian", "CONFIRMED", "C", "tariff"),
    (7, "ME", "SAUDI ARABIA \u00b7 ENERGY",
     "Houthi attack halts Jazan refinery; one killed",
     "One Nepali worker killed; Riyadh says it hit 50 Houthi targets.",
     "Al Jazeera \u00b7 AFP", "CONFIRMED", "C", "refinery"),
    (8, "ME", "GAZA \u00b7 WAR",
     "Israeli strikes kill 10 in Gaza",
     "10 dead; Israel says it killed Hamas deputy minister Abu Nada.",
     "AP \u00b7 BBC", "CONFIRMED", "C", "gaza"),
    (9, "EU", "BRUSSELS \u00b7 ECB",
     "Spain\u2019s De Cos chosen as next ECB president",
     "Ex-Bank of Spain chief takes over Feb 2027, first Spaniard in post.",
     "AP \u00b7 Guardian", "CONFIRMED", "C", "bank"),
    (10, "EU", "LONDON \u00b7 MIGRATION",
     "UK net migration falls to 77,000, lowest since 1997",
     "Down from a record 944,000 in 2023 after stricter visa rules.",
     "BBC \u00b7 ONS", "CONFIRMED", "C", "plane"),
    (11, "NA", "US \u00b7 TECH",
     "S&P warns Nvidia rating may be cut",
     "S&P cites governance risk; Nvidia halts AI-server shipments to Asia.",
     "CNBC \u00b7 NYT", "CONFIRMED", "C", "chip"),
    (12, "NA", "US \u00b7 SPACE",
     "Musk pledges two SpaceX shares for every US child",
     "One from the company, one from Musk; FCC cleared 1m satellites.",
     "Axios \u00b7 AP", "CONFIRMED", "C", "rocket"),
    (13, "NA", "US \u00b7 BLACK FRIDAY",
     "Black Friday: early deals, essentials, AI",
     "Shoppers hunt discounted essentials; AI tools nudge clicks.",
     "AP \u00b7 Reuters", "CONFIRMED", "C", "shop"),
    (14, "AS", "MYANMAR \u00b7 JUSTICE",
     "Myanmar defies ICJ genocide ruling",
     "UN court held a state responsible for genocide for the first time.",
     "BBC \u00b7 Sky News", "CONFIRMED", "C", "court"),
    (15, "OC", "WELLINGTON \u00b7 ELECTION",
     "NZ coalition falls one seat short of majority",
     "National-led bloc wins 65 of 130; Luxon needs the Opportunity Party.",
     "BBC \u00b7 Guardian", "CONFIRMED", "C", "ballot"),
]

BRIEFS = [
    (16, "AF", "13 Niger soldiers killed in attack near Mali border",
     "Gunmen hit a National Guard compound in Sanam; 20 wounded, no group claimed it.", "Al Jazeera", "CONFIRMED", "C", "attack"),
    (17, "AF", "Egypt detains driver after Cairo tanker fire kills 31",
     "Driver, 21, \u201cconfessed to speeding\u201d; 31 dead, 21 hurt on the Ring Road.", "BBC", "CONFIRMED", "C", "fire"),
    (18, "AF", "Sudan drone strikes kill 19 civilians in Blue Nile",
     "Rights group reports RSF drone deaths; UN condemns the strikes.", "Rights group \u00b7 UN", "REPORTED", "R", "drone"),
    (19, "AF", "Congo to suspend all cobalt exports from 30 November",
     "Regulator halts exports of the battery metal; DRC is the top producer.", "DRC regulator", "REPORTED", "R", "mine"),
    (20, "AF", "Guinea-Bissau delays elections to 2028",
     "Military government pushes polls from Dec 2026 to Nov 2028.", "Africanews \u00b7 Reuters", "CONFIRMED", "C", "ballot"),
    (21, "AF", "Nigeria: gunmen attack Obi rally as election violence rises",
     "Shots fired at Edo rally days after six died at an NDC event.", "AllAfrica \u00b7 France 24", "CONFIRMED", "C", "attack"),
    (22, "AF", "Twice-yearly HIV prevention shot reaches Africa",
     "Cheaper lenacapavir, nearly 100% effective, arrives on the continent.", "BBC", "REPORTED", "R", "health"),
    (23, "AF", "South Africa measles cases climb past 8,100",
     "NICD counts 8,177 confirmed cases as the resurgence spreads.", "NICD", "OFFICIAL", "O", "virus"),
    (24, "EU", "Spain votes Sunday as conservatives lead after final debate",
     "Popular Party leads polls; ~39m can vote in the snap election.", "France 24", "CONFIRMED", "C", "ballot"),
    (25, "EU", "Amazon workers strike at 11 German sites on Black Friday",
     "ver.di demands a wage deal; 20+ countries join \u201cMake Amazon Pay\u201d.", "MDR \u00b7 UNI Global", "CONFIRMED", "C", "strike"),
    (26, "EU", "Germany plans borrowing above \u20ac210bn for 2027",
     "Spending of \u20ac561bn planned as Berlin funds defence and investment.", "Reuters", "REPORTED", "R", "bank"),
    (27, "EU", "New antisemitism claims hit France\u2019s Bardella",
     "Le Monde publishes 2013 messages; Bardella\u2019s camp disputes them.", "France 24 \u00b7 Le Monde", "REPORTED", "R", "doc"),
    (28, "EU", "Depardieu ordered to stand trial for rape",
     "Paris court orders trial over the alleged 2018 rape of Charlotte Arnould.", "AP \u00b7 BBC", "CONFIRMED", "C", "court"),
    (29, "EU", "Europa League match halted after clashes over Palestinian flag",
     "Batumi game paused 30 min; police use pepper spray on Turkish fans.", "Al Jazeera \u00b7 AFP", "CONFIRMED", "C", "sport"),
    (30, "EU", "Britain and Spain reach Davis Cup semi-finals",
     "Britain beats Germany 2-1; Spain beats Austria 2-0 and faces Britain Sat.", "AFP", "CONFIRMED", "C", "sport"),
    (31, "EU", "Russia denies reports of nuclear satellite plan",
     "Moscow calls German media reports \u201callegations\u201d; treaty bans orbit nukes.", "Asharq Al-Awsat", "REPORTED", "R", "satellite"),
    (32, "EU", "Ukraine says it hit Russian airbase, damaging five aircraft",
     "Kyiv claims three MiG-31s and two Su-34s hit; Moscow silent.", "BBC \u00b7 Yonhap", "CLAIM", "CL", "plane"),
    (33, "ME", "Trump says Iran war ends \u201cwhenever I want it\u201d",
     "Trump tells Gulf troops victory is in reach; Iran ties Hormuz to 7 terms.", "Al Jazeera \u00b7 CNBC", "CONFIRMED", "C", "flags"),
    (34, "ME", "Iran vows to break US naval blockade",
     "MP claims \u201cfull control\u201d of Hormuz; oil revenue may hit zero by mid-Dec.", "ANI \u00b7 Al Jazeera", "CLAIM", "CL", "ship"),
    (35, "ME", "Settler attacks and demolitions continue in West Bank",
     "~50 structures demolished in Samra, Tubas; 27 arrested.", "Al Jazeera \u00b7 Guardian", "CONFIRMED", "C", "house"),
    (36, "ME", "Netanyahu trial judges urge dropping key charges",
     "Judges urge prosecutors to rethink; no government formed 4 weeks on.", "Euronews \u00b7 Al Jazeera", "CONFIRMED", "C", "court"),
    (37, "AS", "China industrial profits rise 20.1% in October on AI demand",
     "Five-month high; AI manufacturing and exports drive the gain.", "CNBC \u00b7 Yonhap", "CONFIRMED", "C", "chart"),
    (38, "AS", "Tokyo inflation strengthens case for Bank of Japan rate hike",
     "Core prices +2.9%, highest since July 2025; Dec hike \u201cquite possible\u201d.", "Japan Times", "CONFIRMED", "C", "chart"),
    (39, "AS", "South Korea raises rates to 3.25%, upgrades growth forecast",
     "Highest in two years; Kospi +4.2% as exports surge on AI chips.", "CNBC \u00b7 Reuters", "CONFIRMED", "C", "bank"),
    (40, "AS", "Bangladesh garment workers clash with police over wage",
     "~400 factories shut near Dhaka; workers reject 17,000-taka minimum.", "Al Jazeera \u00b7 BBC", "CONFIRMED", "C", "strike"),
    (41, "AS", "13 dead, 13 missing in illegal gold mine flood",
     "West Java shaft floods as a river bursts its banks; toll confirmed Fri.", "BBC \u00b7 Euronews", "CONFIRMED", "C", "mine"),
    (42, "AS", "North Korea expels Swiss envoy as 48-hour deadline falls",
     "Bern regrets the move; trigger was Swiss sanctions on a Wonsan camp.", "AP \u00b7 KCNA", "CONFIRMED", "C", "flags"),
    (43, "AS", "North Korea reportedly halts military aid to Russia",
     "Kyiv intel claims missile and shell shipments paused after a row.", "Ukrainian intel \u00b7 CNBC", "CLAIM", "CL", "rocket"),
    (44, "AS", "Hong Kong marks one year since Wang Fuk Court fire",
     "Flowers laid for the 168 killed; a ferry crash injures 22 the same day.", "BBC \u00b7 Euronews", "CONFIRMED", "C", "fire"),
    (45, "AS", "Flaw exposed personal data on India election site",
     "Researchers found voter details accessible; commission notified.", "Reuters", "REPORTED", "R", "doc"),
    (46, "OC", "Australia sanctions two alleged Iranian agents",
     "Pair accused of orchestrating antisemitic arson attacks for the IRGC.", "Reuters", "OFFICIAL", "O", "doc"),
    (47, "OC", "Earth exceeds 2\u00b0C of warming for seven straight days",
     "A first; Australia braces for a fiery summer as Flinders Island burns.", "Guardian \u00b7 Phys.org", "CONFIRMED", "C", "fire"),
    (48, "NA", "Eagles rally from 21 down to beat Cowboys 39-38",
     "Jake Elliott\u2019s 59-yard field goal seals it with two seconds left.", "AP \u00b7 Sky Sports", "CONFIRMED", "C", "sport"),
]

UTC_STRIP = [
    ("00:00", "Araghchi calls Kuwait deaths \u201csuspicious\u201d"),
    ("00:30", "Costa: no EU budget deal, talks to Dec"),
    ("04:06", "Niger attack: 13 soldiers killed"),
    ("04:52", "Australia sanctions two alleged Iranian agents"),
    ("05:35", "AP: 10 killed in Gaza strikes"),
    ("06:32", "China vows to defend capital markets"),
    ("MORNING", "Asian markets rally; Korea hikes to 3.25%"),
    ("DAYTIME", "Black Friday opens; Amazon strikes in Germany"),
]

NUMBERS = [
    ("800,000+", "US homes & firms without power after storms"),
    ("77,000", "UK net migration, lowest since 1997"),
    ("12,021", "Ebola cases in DR Congo (5,904 dead)"),
    ("\u20ac45bn", "Ukraine loan delayed as EU talks fail"),
    ("1,000,000", "satellites SpaceX cleared to launch"),
    ("+20.1%", "China industrial profit growth in Oct"),
]

DATE_CHECK = ("Left out \u2014 26 Nov news: Trump GDP probe \u00b7 Senegal AFCON CAS ruling (24 Nov) \u00b7 "
    "AFP cyberattack \u00b7 FCC satellite approval (25 Nov) \u00b7 Huang\u2019s Nvidia return (24 Nov) \u00b7 "
    "Lukoil asset deal \u00b7 Miss Universe \u00b7 FedEx Miami overrun (25 Nov) \u00b7 Cikande fire figures (23\u201324 Nov).  "
    "Not yet: Spain votes Sun 29 Nov \u00b7 Taiwan votes Sat 28 Nov \u00b7 Davis Cup semis Sat \u00b7 "
    "Hasina return 16 Dec \u00b7 DRC cobalt halt 30 Nov.")

# map pins: (num, label, lon, lat, display offset dx,dy in px)
PINS = [
    (1, "Kuwait \u2014 drone strike", 47.5, 29.3, 0, 0),
    (2, "US East Coast \u2014 storms", -75.0, 39.0, 0, 0),
    (3, "Brussels \u2014 EU summit", 4.4, 50.85, 0, 0),
    (4, "Kyiv \u2014 war warning", 30.5, 50.45, 0, 0),
    (5, "DR Congo \u2014 Ebola", 23.0, -2.5, 0, 0),
    (6, "Jazan \u2014 refinery hit", 42.5, 16.9, 0, 0),
    (7, "Gaza \u2014 strikes", 34.5, 31.5, -2, -11),
    (8, "Wellington \u2014 NZ result", 174.8, -41.3, 0, 0),
    (9, "London \u2014 migration", -0.1, 51.5, -13, -7),
    (10, "Sanam, Niger \u2014 attack", 3.0, 13.9, 0, 0),
    (11, "Cairo \u2014 tanker fire", 31.2, 30.0, 13, 9),
    (12, "Blue Nile \u2014 drone deaths", 33.5, 11.5, 0, 0),
    (13, "Madrid \u2014 Spain votes", -3.7, 40.4, 0, 0),
]
PIN_REGION = {1: "ME", 2: "NA", 3: "EU", 4: "EU", 5: "AF", 6: "ME", 7: "ME",
              8: "OC", 9: "EU", 10: "AF", 11: "AF", 12: "AF", 13: "EU"}

TALLY_ORDER = ["NA", "EU", "ME", "AF", "AS", "OC"]

# ---------------------------------------------------------------- illustration helpers
def rrect(d, box, rad, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)

def cloud(d, x, y, s, col):
    d.ellipse([x, y, x + 3 * s, y + 1.6 * s], fill=col)
    d.ellipse([x + 0.5 * s, y - 0.7 * s, x + 2.6 * s, y + 1.2 * s], fill=col)
    d.ellipse([x + 1.6 * s, y - 0.4 * s, x + 3.4 * s, y + 1.3 * s], fill=col)

def burst(d, cx, cy, r, col, col2=None):
    pts = []
    import math
    for i in range(16):
        ang = i * math.pi / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=col)
    if col2:
        d.ellipse([cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4], fill=col2)

def flame(d, x, y, s, col=(232, 90, 20), inner=(255, 190, 60)):
    d.polygon([(x, y), (x + 0.55 * s, y - 0.9 * s), (x + 0.8 * s, y - 0.3 * s),
               (x + 1.1 * s, y - 1.1 * s), (x + 1.5 * s, y - 0.2 * s), (x + 2 * s, y),
               (x + 1.5 * s, y + 0.4 * s), (x + 0.5 * s, y + 0.4 * s)], fill=col)
    d.polygon([(x + 0.5 * s, y), (x + 0.9 * s, y - 0.6 * s), (x + 1.3 * s, y),
               (x + 1.1 * s, y + 0.25 * s), (x + 0.7 * s, y + 0.25 * s)], fill=inner)

def drone_shape(d, cx, cy, s, col=(40, 40, 44)):
    d.rectangle([cx - 1.1 * s, cy - 0.25 * s, cx + 1.1 * s, cy + 0.25 * s], fill=col)
    for dx in (-1.2, 1.2):
        d.ellipse([cx + dx * s - 0.55 * s, cy - 0.75 * s, cx + dx * s + 0.55 * s, cy - 0.15 * s], fill=(120, 120, 125))
        d.line([cx + dx * s, cy - 0.5 * s, cx + dx * s * 0.55, cy], fill=col, width=2)

def building(d, x, y, w, h, col, win=(255, 230, 150)):
    d.rectangle([x, y, x + w, y + h], fill=col)
    for i in range(3):
        for j in range(max(1, int(h // 14))):
            d.rectangle([x + 4 + i * (w - 8) / 3, y + 5 + j * 14,
                         x + 4 + i * (w - 8) / 3 + (w - 8) / 5, y + 5 + j * 14 + 7], fill=win)

# ---------------------------------------------------------------- lead scenes (w~326, h~118)
def scene_kuwait(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 48, 66))
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(196, 120, 72))
    d.ellipse([x + w * 0.72, y + 8, x + w * 0.72 + 34, y + 42], fill=(255, 214, 130))
    cloud(d, x + 12, y + 12, 9, (226, 170, 130))
    cloud(d, x + w * 0.45, y + 26, 7, (226, 170, 130))
    # dunes
    d.polygon([(x, y + h * 0.62), (x + w * 0.35, y + h * 0.5), (x + w * 0.7, y + h * 0.62),
               (x + w, y + h * 0.55), (x + w, y + h), (x, y + h)], fill=(214, 164, 110))
    d.polygon([(x, y + h * 0.78), (x + w * 0.4, y + h * 0.66), (x + w, y + h * 0.8),
               (x + w, y + h), (x, y + h)], fill=(188, 138, 90))
    # air-defence site: low building + radar
    d.rectangle([x + 18, y + h - 42, x + 78, y + h - 6], fill=(74, 66, 78))
    d.rectangle([x + 24, y + h - 52, x + 44, y + h - 42], fill=(74, 66, 78))
    d.line([x + 34, y + h - 52, x + 34, y + h - 64], fill=(74, 66, 78), width=3)
    d.pieslice([x + 22, y + h - 78, x + 48, y + h - 54], 180, 360, fill=(210, 210, 215))
    # explosion burst over the site, with dark smoke
    burst(d, x + w * 0.42, y + h * 0.42, 26, (255, 96, 20), (255, 190, 60))
    cloud(d, x + w * 0.36, y + h * 0.16, 8, (70, 60, 66))
    cloud(d, x + w * 0.48, y + h * 0.10, 6, (90, 80, 84))
    for dx, dy in ((-38, -14), (30, -22), (44, 8), (-30, 18)):
        d.ellipse([x + w * 0.42 + dx - 2, y + h * 0.42 + dy - 2,
                   x + w * 0.42 + dx + 2, y + h * 0.42 + dy + 2], fill=(60, 50, 55))
    # drones
    drone_shape(d, x + w * 0.68, y + 26, 7)
    drone_shape(d, x + w * 0.86, y + 46, 5)
    # Italian tricolour tag
    for i, c in enumerate(((0, 146, 70), (255, 255, 255), (206, 43, 55))):
        d.rectangle([x + w - 52 + i * 11, y + h - 22, x + w - 52 + (i + 1) * 11, y + h - 10], fill=c)
    d.rectangle([x + w - 54, y + h - 24, x + w - 18, y + h - 8], outline=(255, 255, 255), width=1)

def scene_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 52, 74))
    d.rectangle([x, y, x + w, y + h * 0.42], fill=(24, 34, 54))
    cloud(d, x + 8, y + 6, 12, (70, 84, 108))
    cloud(d, x + w * 0.42, y + 2, 13, (60, 74, 98))
    cloud(d, x + w * 0.72, y + 12, 10, (70, 84, 108))
    # lightning
    d.polygon([(x + w * 0.58, y + 30), (x + w * 0.52, y + 62), (x + w * 0.56, y + 62),
               (x + w * 0.5, y + 92), (x + w * 0.62, y + 58), (x + w * 0.58, y + 58)],
              fill=(255, 226, 90))
    # rain streaks
    for i in range(26):
        rx = x + (i * 37) % w
        ry = y + 40 + (i * 23) % 60
        d.line([rx, ry, rx - 5, ry + 12], fill=(140, 170, 200), width=2)
    # street + houses, dark windows
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(52, 60, 66))
    for hx, hw, hh in ((14, 62, 34), (92, 70, 44), (182, 66, 36), (262, 50, 30)):
        d.rectangle([x + hx, y + h - hh - 8, x + hx + hw, y + h - 8], fill=(96, 88, 92))
        d.polygon([(x + hx - 4, y + h - hh - 8), (x + hx + hw / 2, y + h - hh - 22),
                   (x + hx + hw + 4, y + h - hh - 8)], fill=(64, 58, 62))
        d.rectangle([x + hx + 10, y + h - hh + 4, x + hx + 22, y + h - hh + 16], fill=(30, 32, 40))
        d.rectangle([x + hx + hw - 24, y + h - hh + 4, x + hx + hw - 12, y + h - hh + 16], fill=(30, 32, 40))
    # leaning power pole + fallen wire
    d.line([x + 150, y + h - 8, x + 158, y + h - 66], fill=(40, 36, 34), width=4)
    d.line([x + 158, y + h - 66, x + 210, y + h - 40], fill=(40, 36, 34), width=2)
    d.line([x + 140, y + h - 52, x + 176, y + h - 52], fill=(40, 36, 34), width=2)
    # fallen tree
    d.line([x + 250, y + h - 8, x + 296, y + h - 26], fill=(72, 52, 34), width=4)
    d.ellipse([x + 288, y + h - 44, x + 318, y + h - 16], fill=(46, 96, 52))
    # waves at bottom
    d.arc([x - 10, y + h - 16, x + 60, y + h + 12], 180, 360, fill=(150, 190, 220), width=3)
    d.arc([x + w - 70, y + h - 14, x + w + 10, y + h + 14], 180, 360, fill=(150, 190, 220), width=3)

def scene_summit(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 42, 92))
    # circle of stars
    import math
    cx, cy, r = x + w * 0.5, y + h * 0.42, 44
    for i in range(12):
        ang = -math.pi / 2 + i * math.pi / 6
        sx, sy = cx + r * math.cos(ang), cy + r * math.sin(ang)
        burst(d, sx, sy, 6, (255, 210, 60))
    # table with documents
    d.polygon([(x + 30, y + h - 34), (x + w - 30, y + h - 34), (x + w - 14, y + h - 6),
               (x + 14, y + h - 6)], fill=(120, 74, 40))
    d.rectangle([x + w * 0.32, y + h - 30, x + w * 0.5, y + h - 14], fill=(255, 252, 244))
    d.rectangle([x + w * 0.56, y + h - 30, x + w * 0.74, y + h - 14], fill=(235, 228, 210))
    for i in range(3):
        d.line([x + w * 0.35, y + h - 26 + i * 4, x + w * 0.47, y + h - 26 + i * 4], fill=(120, 120, 120), width=1)
    # big red X over the deal
    d.line([x + w * 0.36, y + h - 44, x + w * 0.46, y + h - 10], fill=(220, 40, 40), width=5)
    d.line([x + w * 0.46, y + h - 44, x + w * 0.36, y + h - 10], fill=(220, 40, 40), width=5)
    # euro coins
    d.ellipse([x + w - 62, y + 12, x + w - 30, y + 44], fill=(255, 210, 60), outline=(180, 140, 20), width=2)
    d.text((x + w - 54, y + 14), "\u20ac", font=F_SANS_B(22), fill=(120, 80, 10))
    d.text((x + 12, y + 10), "\u20ac1.58trn", font=F_SANS_B(15), fill=(255, 255, 255))
    d.line([x + 12, y + 30, x + 96, y + 30], fill=(220, 40, 40), width=3)

LEAD_SCENES = {"kuwait": scene_kuwait, "storm": scene_storm, "summit": scene_summit}

# ---------------------------------------------------------------- secondary scenes (w~163, h~52)
def _sec_bg(d, x, y, w, h, col):
    d.rectangle([x, y, x + w, y + h], fill=col)

def sec_flags(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (30, 52, 92))
    # US flag (simplified)
    d.rectangle([x + 10, y + 10, x + 62, y + 40], fill=(255, 255, 255))
    for i in range(4):
        d.rectangle([x + 10, y + 10 + i * 8, x + 62, y + 14 + i * 8], fill=(178, 34, 52))
    d.rectangle([x + 10, y + 10, x + 28, y + 24], fill=(30, 52, 92))
    # Russian tricolour
    for i, c in enumerate(((255, 255, 255), (0, 57, 166), (213, 0, 50))):
        d.rectangle([x + 74, y + 10 + i * 10, x + 126, y + 20 + i * 10], fill=c)
    d.polygon([(x + 138, y + 6), (x + 130, y + 28), (x + 136, y + 28),
               (x + 128, y + 48), (x + 144, y + 26), (x + 138, y + 26)], fill=(255, 226, 90))

def sec_virus(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (18, 66, 52))
    for cx, cy, r in ((x + 40, y + 26, 13), (x + 105, y + 22, 10), (x + 140, y + 34, 8)):
        import math
        for i in range(8):
            ang = i * math.pi / 4
            d.line([cx + r * math.cos(ang), cy + r * math.sin(ang),
                    cx + (r + 5) * math.cos(ang), cy + (r + 5) * math.sin(ang)], fill=(120, 200, 150), width=2)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(46, 160, 110))
        d.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.1, cy + r * 0.1], fill=(120, 220, 170))

def sec_tariff(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (20, 60, 110))
    d.rectangle([x, y + 34, x + w, y + h], fill=(16, 90, 140))
    d.rectangle([x + 12, y + 22, x + 118, y + 34], fill=(60, 60, 64))
    for i, c in enumerate(((198, 44, 44), (44, 120, 198), (230, 160, 40), (44, 140, 80))):
        d.rectangle([x + 16 + i * 26, y + 8, x + 38 + i * 26, y + 22], fill=c)
    d.ellipse([x + w - 48, y + 4, x + w - 8, y + 44], fill=(255, 255, 255), outline=(200, 40, 40), width=3)
    d.text((x + w - 40, y + 10), "%", font=F_SANS_B(22), fill=(200, 40, 40))

def sec_refinery(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (64, 48, 40))
    d.rectangle([x, y + 36, x + w, y + h], fill=(40, 32, 30))
    for tx, tw, th in ((16, 16, 26), (40, 20, 34), (68, 14, 22)):
        d.rectangle([x + tx, y + h - th, x + tx + tw, y + h], fill=(120, 110, 100))
        d.rectangle([x + tx + 3, y + h - th - 6, x + tx + tw - 3, y + h - th], fill=(90, 84, 78))
    d.ellipse([x + 96, y + 8, x + 118, y + 30], fill=(210, 205, 195))
    flame(d, x + 100, y + 30, 12)
    cloud(d, x + 110, y + 6, 8, (150, 140, 130))

def sec_gaza(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (196, 168, 130))
    for bx, bw, bh in ((8, 34, 30), (48, 28, 38), (82, 36, 26), (124, 30, 34)):
        building(d, x + bx, y + h - bh, bw, bh, (150, 128, 100))
    d.polygon([(x + 60, y + 4), (x + 72, y + 20), (x + 84, y + 4)], fill=(120, 120, 125))
    cloud(d, x + 96, y + 2, 9, (170, 165, 160))
    cloud(d, x + 20, y + 8, 7, (180, 175, 170))
    burst(d, x + 140, y + 14, 9, (255, 140, 40), (255, 210, 90))

def sec_bank(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (36, 64, 110))
    d.polygon([(x + 20, y + 8), (x + 82, y + 8), (x + 142, y + 8), (x + 152, y + 18),
               (x + 10, y + 18)], fill=(240, 235, 220))
    for i in range(4):
        d.rectangle([x + 26 + i * 30, y + 22, x + 34 + i * 30, y + 44], fill=(240, 235, 220))
    d.rectangle([x + 14, y + 44, x + 148, y + 50], fill=(240, 235, 220))
    d.ellipse([x + w - 44, y + 4, x + w - 10, y + 38], fill=(255, 210, 60), outline=(180, 140, 20), width=2)
    d.text((x + w - 36, y + 7), "\u20ac", font=F_SANS_B(20), fill=(120, 80, 10))

def sec_plane(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (150, 196, 224))
    cloud(d, x + 8, y + 6, 8, (255, 255, 255))
    cloud(d, x + 96, y + 30, 7, (255, 255, 255))
    # plane silhouette
    d.polygon([(x + 30, y + 22), (x + 96, y + 22), (x + 112, y + 27), (x + 96, y + 30),
               (x + 34, y + 30), (x + 22, y + 26)], fill=(255, 255, 255))
    d.polygon([(x + 60, y + 22), (x + 70, y + 10), (x + 76, y + 22)], fill=(255, 255, 255))
    # falling chart arrow
    d.line([x + 118, y + 8, x + 134, y + 22, x + 142, y + 18, x + 156, y + 34], fill=(198, 39, 45), width=3)
    d.polygon([(x + 156, y + 34), (x + 146, y + 32), (x + 154, y + 42)], fill=(198, 39, 45))

def sec_chip(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (28, 34, 46))
    d.rectangle([x + 52, y + 10, x + 106, y + 42], fill=(20, 90, 120), outline=(120, 200, 230), width=2)
    d.rectangle([x + 66, y + 20, x + 92, y + 32], fill=(120, 200, 230))
    for i in range(4):
        d.line([x + 60 + i * 12, y + 10, x + 60 + i * 12, y + 4], fill=(120, 200, 230), width=2)
        d.line([x + 60 + i * 12, y + 42, x + 60 + i * 12, y + 48], fill=(120, 200, 230), width=2)
    d.line([x + 116, y + 10, x + 138, y + 30, x + 146, y + 26, x + 156, y + 40], fill=(220, 60, 60), width=3)
    d.polygon([(x + 156, y + 40), (x + 146, y + 38), (x + 154, y + 48)], fill=(220, 60, 60))

def sec_rocket(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (12, 18, 38))
    for sx, sy in ((14, 10), (40, 30), (130, 8), (150, 34), (90, 6)):
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(255, 255, 255))
    d.polygon([(x + 66, y + 44), (x + 76, y + 10), (x + 86, y + 44)], fill=(240, 240, 244))
    d.polygon([(x + 76, y + 10), (x + 76, y + 2), (x + 82, y + 12)], fill=(220, 60, 60))
    d.polygon([(x + 66, y + 40), (x + 56, y + 50), (x + 68, y + 46)], fill=(220, 60, 60))
    d.polygon([(x + 86, y + 40), (x + 96, y + 50), (x + 84, y + 46)], fill=(220, 60, 60))
    flame(d, x + 70, y + 48, 6)
    d.ellipse([x + 116, y + 26, x + 142, y + 48], fill=(255, 210, 60), outline=(180, 140, 20), width=2)
    d.text((x + 122, y + 28), "$", font=F_SANS_B(16), fill=(120, 80, 10))

def sec_shop(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (120, 20, 60))
    d.rectangle([x + 22, y + 16, x + 74, y + 48], fill=(255, 255, 255))
    d.arc([x + 34, y + 6, x + 62, y + 26], 180, 360, fill=(255, 255, 255), width=3)
    d.text((x + 36, y + 24), "%", font=F_SANS_B(18), fill=(198, 39, 45))
    d.rectangle([x + 92, y + 26, x + 122, y + 48], fill=(255, 210, 60))
    d.rectangle([x + 92, y + 26, x + 122, y + 32], fill=(220, 60, 60))
    d.rectangle([x + 104, y + 26, x + 110, y + 48], fill=(220, 60, 60))
    d.text((x + 128, y + 10), "AI", font=F_SANS_B(15), fill=(255, 255, 255))

def sec_court(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (58, 48, 40))
    d.line([x + 82, y + 10, x + 82, y + 44], fill=(220, 200, 160), width=3)
    d.line([x + 46, y + 14, x + 118, y + 14], fill=(220, 200, 160), width=3)
    for cx in (52, 112):
        d.line([x + cx, y + 14, x + cx, y + 26], fill=(220, 200, 160), width=2)
        d.polygon([(x + cx - 12, y + 26), (x + cx + 12, y + 26), (x + cx, y + 38)], fill=(255, 210, 60))
    d.rectangle([x + 66, y + 44, x + 98, y + 48], fill=(220, 200, 160))
    d.rectangle([x + 18, y + 36, x + 38, y + 44], fill=(140, 110, 80))
    d.line([x + 28, y + 36, x + 28, y + 30], fill=(140, 110, 80), width=3)

def sec_ballot(d, x, y, w, h):
    _sec_bg(d, x, y, w, h, (14, 90, 80))
    d.rectangle([x + 46, y + 20, x + 116, y + 48], fill=(240, 235, 220))
    d.rectangle([x + 66, y + 14, x + 96, y + 22], fill=(40, 40, 44))
    d.polygon([(x + 122, y + 6), (x + 128, y + 16), (x + 146, y + 2), (x + 150, y + 8),
               (x + 130, y + 26), (x + 120, y + 16)], fill=(255, 210, 60))
    d.text((x + 14, y + 12), "65/130", font=F_SANS_B(13), fill=(255, 255, 255))

SEC_SCENES = {"flags": sec_flags, "virus": sec_virus, "tariff": sec_tariff,
              "refinery": sec_refinery, "gaza": sec_gaza, "bank": sec_bank,
              "plane": sec_plane, "chip": sec_chip, "rocket": sec_rocket,
              "shop": sec_shop, "court": sec_court, "ballot": sec_ballot}

# ---------------------------------------------------------------- brief glyphs (drawn in a 26x26 box)
def glyph(d, x, y, kind, col):
    """Draw a small flat glyph centred in a 26x26 box at (x,y)."""
    cx, cy = x + 13, y + 13
    if kind == "fire":
        flame(d, cx - 8, cy + 6, 8)
    elif kind == "attack":
        burst(d, cx, cy, 10, (220, 60, 40), (255, 200, 80))
    elif kind == "drone":
        drone_shape(d, cx, cy, 6, col)
    elif kind == "mine":
        d.polygon([(cx - 11, cy + 9), (cx, cy - 9), (cx + 11, cy + 9)], fill=(120, 110, 100))
        d.polygon([(cx - 4, cy - 2), (cx, cy - 9), (cx + 4, cy - 2)], fill=(255, 255, 255))
        d.rectangle([cx - 11, cy + 9, cx + 11, cy + 12], fill=(90, 80, 70))
    elif kind == "ballot":
        d.rectangle([cx - 9, cy - 2, cx + 9, cy + 11], fill=col)
        d.rectangle([cx - 5, cy - 7, cx + 5, cy - 2], fill=(40, 40, 44))
        d.polygon([(cx + 6, cy - 12), (cx + 8, cy - 6), (cx + 14, cy - 12), (cx + 15, cy - 9),
                   (cx + 9, cy + 1), (cx + 4, cy - 7)], fill=(220, 160, 20))
    elif kind == "health":
        d.rectangle([cx - 3, cy - 10, cx + 3, cy + 10], fill=(200, 40, 50))
        d.rectangle([cx - 10, cy - 3, cx + 10, cy + 3], fill=(200, 40, 50))
    elif kind == "virus":
        for i in range(8):
            import math
            ang = i * math.pi / 4
            d.line([cx + 6 * math.cos(ang), cy + 6 * math.sin(ang),
                    cx + 10 * math.cos(ang), cy + 10 * math.sin(ang)], fill=col, width=2)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=col)
    elif kind == "strike":
        d.rectangle([cx - 11, cy - 8, cx + 11, cy + 2], fill=(240, 235, 220), outline=col, width=2)
        d.text((cx - 8, cy - 7), "PAY", font=F_SANS_B(8), fill=col)
        d.line([cx - 6, cy + 2, cx - 6, cy + 11], fill=col, width=2)
        d.line([cx + 6, cy + 2, cx + 6, cy + 11], fill=col, width=2)
    elif kind == "bank":
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(255, 210, 60), outline=(180, 140, 20), width=2)
        d.text((cx - 6, cy - 8), "\u20ac", font=F_SANS_B(14), fill=(120, 80, 10))
    elif kind == "doc":
        d.rectangle([cx - 8, cy - 11, cx + 8, cy + 11], fill=(255, 255, 255), outline=col, width=2)
        for i in range(3):
            d.line([cx - 5, cy - 5 + i * 5, cx + 5, cy - 5 + i * 5], fill=col, width=1)
    elif kind == "court":
        d.line([cx, cy - 10, cx, cy + 8], fill=col, width=2)
        d.line([cx - 9, cy - 7, cx + 9, cy - 7], fill=col, width=2)
        d.polygon([(cx - 12, cy - 7), (cx - 6, cy - 7), (cx - 9, cy - 1)], fill=col)
        d.polygon([(cx + 6, cy - 7), (cx + 12, cy - 7), (cx + 9, cy - 1)], fill=col)
        d.rectangle([cx - 6, cy + 8, cx + 6, cy + 11], fill=col)
    elif kind == "sport":
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 255, 255), outline=col, width=2)
        d.polygon([(cx - 9, cy), (cx - 3, cy - 3), (cx + 3, cy + 3), (cx + 9, cy),
                   (cx + 3, cy + 9), (cx - 3, cy + 9)], fill=col)
    elif kind == "satellite":
        d.rectangle([cx - 8, cy - 2, cx + 2, cy + 6], fill=col)
        d.line([cx + 2, cy + 2, cx + 10, cy - 6], fill=col, width=2)
        d.ellipse([cx + 6, cy - 11, cx + 14, cy - 3], fill=(255, 210, 60))
    elif kind == "plane":
        d.polygon([(cx - 11, cy), (cx + 8, cy - 2), (cx + 12, cy), (cx + 8, cy + 2),
                   (cx - 11, cy + 2)], fill=col)
        d.polygon([(cx - 2, cy - 1), (cx + 2, cy - 8), (cx + 5, cy - 1)], fill=col)
    elif kind == "flags":
        d.rectangle([cx - 11, cy - 9, cx - 1, cy + 9], fill=(30, 52, 92))
        d.rectangle([cx + 1, cy - 9, cx + 11, cy + 9], fill=(213, 0, 50))
        d.line([cx - 1, cy - 9, cx - 1, cy + 11], fill=(255, 255, 255), width=1)
    elif kind == "ship":
        d.polygon([(cx - 11, cy + 2), (cx + 11, cy + 2), (cx + 7, cy + 10), (cx - 7, cy + 10)], fill=col)
        d.rectangle([cx - 6, cy - 7, cx + 6, cy + 2], fill=col)
        d.line([cx, cy - 7, cx, cy - 11], fill=col, width=2)
    elif kind == "house":
        d.polygon([(cx - 11, cy - 1), (cx, cy - 11), (cx + 11, cy - 1)], fill=col)
        d.rectangle([cx - 8, cy - 1, cx + 8, cy + 11], fill=col)
        d.rectangle([cx - 2, cy + 4, cx + 2, cy + 11], fill=(255, 255, 255))
    elif kind == "chart":
        for i, hh in enumerate((5, 9, 13)):
            d.rectangle([cx - 10 + i * 8, cy + 8 - hh, cx - 4 + i * 8, cy + 8], fill=col)
        d.line([cx - 11, cy - 10, cx - 4, cy - 4, cx + 2, cy - 7, cx + 11, cy + 1], fill=(200, 40, 50), width=2)
    elif kind == "rocket":
        d.polygon([(cx - 4, cy + 10), (cx, cy - 11), (cx + 4, cy + 10)], fill=col)
        d.polygon([(cx - 4, cy + 6), (cx - 9, cy + 11), (cx - 3, cy + 9)], fill=col)
        d.polygon([(cx + 4, cy + 6), (cx + 9, cy + 11), (cx + 3, cy + 9)], fill=col)
        d.ellipse([cx - 2, cy - 4, cx + 2, cy], fill=(255, 255, 255))
    else:  # default: star burst
        burst(d, cx, cy, 9, col, (255, 210, 60))

# ---------------------------------------------------------------- world map
# Hand-drawn continent outlines as (lon, lat) points, equirectangular.
NORTH_AMERICA = [(-168, 66), (-162, 60), (-155, 58), (-148, 61), (-140, 60),
    (-134, 57), (-129, 53), (-125, 49), (-124, 43), (-121, 36), (-116, 31),
    (-111, 26), (-106, 23), (-101, 19), (-97, 16), (-93, 15), (-89, 14),
    (-85, 12), (-82, 9), (-79, 8), (-77, 7), (-80, 9), (-81, 13), (-83, 15),
    (-86, 16), (-88, 18), (-90, 21), (-91, 19), (-94, 18), (-97, 16),
    (-96, 19), (-93, 22), (-90, 22), (-87, 22), (-84, 24), (-81, 26),
    (-80, 31), (-76, 35), (-74, 39), (-71, 41), (-69, 44), (-66, 45),
    (-61, 46), (-56, 47), (-60, 50), (-64, 54), (-65, 58), (-68, 58),
    (-72, 62), (-78, 62), (-84, 66), (-91, 66), (-95, 69), (-105, 68),
    (-115, 69), (-125, 70), (-135, 69), (-145, 70), (-155, 71), (-163, 70),
    (-168, 66)]
GREENLAND = [(-56, 60), (-50, 60), (-43, 60), (-40, 63), (-36, 66), (-30, 68),
    (-24, 70), (-20, 73), (-22, 76), (-28, 78), (-36, 79), (-46, 80),
    (-56, 78), (-64, 76), (-68, 74), (-62, 71), (-58, 67), (-56, 60)]
SOUTH_AMERICA = [(-77, 7), (-79, 4), (-81, 0), (-80, -4), (-78, -8), (-76, -13),
    (-72, -18), (-70, -22), (-70, -28), (-72, -34), (-73, -40), (-74, -46),
    (-74, -51), (-69, -54), (-66, -55), (-65, -50), (-64, -45), (-61, -40),
    (-58, -35), (-54, -33), (-50, -30), (-47, -26), (-42, -22), (-39, -17),
    (-37, -12), (-35, -8), (-36, -5), (-40, -3), (-44, -2), (-48, 0),
    (-52, 3), (-56, 6), (-60, 8), (-64, 10), (-69, 11), (-73, 12), (-77, 7)]
AFRICA = [(-17, 15), (-16, 19), (-13, 23), (-10, 29), (-6, 33), (-2, 35),
    (3, 37), (9, 37), (11, 34), (14, 32), (19, 31), (24, 32), (29, 31),
    (32, 31), (34, 28), (35, 24), (37, 20), (39, 16), (41, 12), (44, 11),
    (48, 11), (51, 11), (50, 7), (46, 4), (42, 0), (40, -4), (39, -9),
    (37, -14), (35, -19), (33, -25), (30, -30), (26, -34), (20, -35),
    (17, -32), (15, -27), (13, -20), (12, -15), (13, -10), (12, -5),
    (9, 3), (6, 4), (2, 6), (-3, 5), (-8, 5), (-12, 8), (-15, 11), (-17, 15)]
EURASIA = [(-9, 37), (-9, 42), (-5, 44), (-2, 44), (-1, 46), (-4, 48),
    (-1, 49), (1, 51), (4, 53), (7, 55), (8, 57), (10, 59), (6, 61),
    (6, 63), (11, 65), (15, 67), (19, 69), (24, 71), (29, 70), (34, 68),
    (39, 68), (44, 68), (49, 68), (54, 68), (59, 69), (64, 70), (69, 72),
    (74, 73), (79, 73), (84, 74), (89, 75), (94, 76), (99, 76), (104, 77),
    (109, 75), (114, 74), (119, 73), (124, 73), (129, 72), (134, 72),
    (139, 72), (144, 71), (149, 70), (154, 70), (159, 69), (163, 66),
    (168, 66), (173, 65), (178, 65), (179, 66), (174, 64), (170, 60),
    (164, 60), (160, 58), (158, 54), (156, 51), (152, 55), (147, 59),
    (142, 54), (141, 50), (140, 46), (138, 44), (135, 43), (132, 42),
    (129, 40), (127, 39), (126, 38), (124, 38), (122, 37), (120, 34),
    (121, 30), (120, 27), (118, 25), (115, 23), (111, 21), (108, 19),
    (106, 14), (105, 10), (104, 9), (102, 7), (100, 6), (98, 9),
    (98, 13), (96, 16), (93, 17), (92, 21), (90, 22), (88, 21),
    (86, 20), (83, 18), (80, 16), (78, 9), (76, 10), (74, 15),
    (72, 19), (69, 21), (67, 24), (64, 25), (61, 25), (58, 25),
    (57, 26), (55, 26), (53, 27), (51, 28), (50, 29), (48, 30),
    (49, 28), (51, 26), (53, 25), (55, 24), (57, 22), (59, 21),
    (59, 18), (57, 16), (55, 15), (52, 14), (49, 14), (46, 13),
    (44, 12), (42, 13), (40, 15), (39, 19), (38, 23), (37, 27),
    (36, 31), (35, 33), (36, 36), (33, 36), (30, 36), (27, 37),
    (26, 38), (23, 36), (22, 37), (21, 38), (19, 40), (18, 40),
    (16, 39), (15, 38), (14, 41), (12, 42), (10, 44), (8, 44),
    (6, 43), (3, 43), (1, 41), (0, 39), (-1, 37), (-4, 36), (-7, 36), (-9, 37)]
AUSTRALIA = [(114, -22), (114, -28), (115, -32), (117, -35), (121, -34),
    (125, -33), (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
    (144, -38), (147, -39), (150, -37), (152, -34), (153, -30), (153, -27),
    (151, -24), (148, -20), (146, -19), (143, -15), (142, -11), (141, -14),
    (140, -18), (137, -16), (135, -12), (132, -11), (130, -13), (127, -14),
    (124, -15), (121, -17), (118, -20), (114, -22)]
TASMANIA = [(145, -41), (148, -41), (148, -43), (146, -44), (144, -42)]
NEW_ZEALAND_N = [(173, -35), (175, -37), (177, -38), (178, -38), (176, -40),
                 (175, -41), (174, -40), (173, -37)]
NEW_ZEALAND_S = [(167, -45), (169, -43), (171, -42), (173, -41), (174, -42),
                 (172, -44), (169, -46), (167, -46)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (50, -19), (48, -22),
              (46, -25), (44, -24), (43, -20), (44, -16)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-4, 58), (-2, 57), (0, 53), (1, 51), (-2, 50)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
         (141, 41), (143, 42), (144, 44), (142, 45), (140, 42), (138, 38),
         (135, 35), (132, 33)]
SUMATRA = [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (104, -6),
           (101, -3), (98, 0), (95, 5)]
JAVA = [(105, -6), (108, -7), (111, -7), (114, -8), (114, -9), (109, -8),
        (106, -7)]
BORNEO = [(109, 1), (111, 3), (114, 5), (117, 6), (119, 2), (118, -1),
          (116, -3), (113, -3), (110, -2), (109, 1)]
NEW_GUINEA = [(131, -1), (134, -2), (137, -2), (141, -3), (144, -5),
              (147, -7), (150, -9), (147, -9), (143, -8), (139, -8),
              (135, -5), (132, -2)]
PHILIPPINES = [(120, 18), (122, 17), (123, 14), (122, 11), (120, 12), (120, 16)]

ISLANDS = [TASMANIA, NEW_ZEALAND_N, NEW_ZEALAND_S, MADAGASCAR, UK, JAPAN,
           SUMATRA, JAVA, BORNEO, NEW_GUINEA, PHILIPPINES]
CONTINENTS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EURASIA, AUSTRALIA]

def draw_map(d, x, y, w, h):
    """Equirectangular world map with graticule, ocean labels, numbered pins."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    def px(lon, lat):
        return (x + (lon + 180.0) / 360.0 * w, y + (90.0 - lat) / 180.0 * h)
    # graticule
    for lon in range(-150, 181, 30):
        gx = x + (lon + 180.0) / 360.0 * w
        d.line([gx, y, gx, y + h], fill=(255, 255, 255), width=1)
    for lat in range(-60, 91, 30):
        gy = y + (90.0 - lat) / 180.0 * h
        d.line([x, gy, x + w, gy], fill=(255, 255, 255), width=1)
    # continents
    for poly in CONTINENTS + ISLANDS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(176, 150, 108))
    # ocean labels
    f_lab = F_SANS_B(10)
    for label, lon, lat in (("PACIFIC", -150, 0), ("PACIFIC", 155, -32),
                            ("ATLANTIC", -30, 8), ("INDIAN", 75, -28),
                            ("SOUTHERN", 0, -62), ("ARCTIC", 0, 78)):
        lx, ly = px(lon, lat)
        tw = d.textlength(label, font=f_lab)
        d.text((lx - tw / 2, ly - 5), label, font=f_lab, fill=(90, 130, 160))
    # pins with leader lines for offset ones
    f_pin = F_SANS_B(8)
    for num, label, lon, lat, dx, dy in PINS:
        bx, by = px(lon, lat)
        col = REGION[PIN_REGION[num]]
        tx, ty = bx + dx, by + dy
        if dx or dy:
            d.line([bx, by, tx, ty], fill=INK, width=1)
            d.ellipse([bx - 2, by - 2, bx + 2, by + 2], fill=INK)
        d.ellipse([tx - 8, ty - 8, tx + 8, ty + 8], fill=col, outline=(255, 255, 255), width=2)
        tw = d.textlength(str(num), font=f_pin)
        d.text((tx - tw / 2, ty - 5.5), str(num), font=f_pin, fill=(255, 255, 255))
    return px

# ---------------------------------------------------------------- page chrome
TAG_FILL = {"CONFIRMED": (22, 120, 60), "OFFICIAL": (37, 99, 235),
            "REPORTED": (180, 120, 10), "CLAIM": (198, 39, 45)}
OVERLAY = {1: "DRONE STRIKE", 2: "800,000+ OUT", 3: "NO DEAL"}

def tag_pill(d, x, y, tag, badge):
    """Status tag pill + source-strength badge circle. Returns width used."""
    f = F_SANS_B(8)
    tw = d.textlength(tag, font=f)
    bw = tw + 12
    d.rounded_rectangle([x, y, x + bw, y + 13], radius=6, fill=TAG_FILL[tag])
    d.text((x + 6, y + 2), tag, font=f, fill=(255, 255, 255))
    d.ellipse([x + bw + 3, y, x + bw + 16, y + 13], fill=(255, 255, 255),
              outline=TAG_FILL[tag], width=1)
    d.text((x + bw + 7, y + 2), badge, font=F_SANS_B(8), fill=TAG_FILL[tag])
    return bw + 16

def num_badge(d, x, y, num, r=11, col=RED):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(255, 255, 255), width=2)
    f = F_SANS_B(12 if r >= 10 else 9)
    tw = d.textlength(str(num), font=f)
    d.text((x - tw / 2, y - 7 if r >= 10 else -5.5), str(num), font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- layout
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 12                      # margin
    CW = W - 2 * M              # content width = 1000

    # ---- top bar
    d.rectangle([0, 0, W, 15], fill=RED)
    d.text((M, 2), "ONE DAY OF WORLD NEWS", font=F_SANS_B(10), fill=(255, 255, 255))
    right = "48 STORIES \u00b7 6 REGIONS \u00b7 EVERY ONE FROM FRIDAY 27 NOVEMBER 2026"
    d.text((W - M - d.textlength(right, font=F_SANS_B(10)), 2), right,
           font=F_SANS_B(10), fill=(255, 255, 255))

    # ---- masthead
    y = 15
    title = "Friday 27 November 2026"
    tf = F_SERIF(42)
    d.text(((W - d.textlength(title, font=tf)) / 2, y + 2), title, font=tf, fill=INK)
    y += 50
    sub = ("Kuwait drone strike kills two Italians  \u00b7  Thanksgiving storms cut power to 800,000  "
           "\u00b7  EU summit fails on budget")
    sf = F_SERIF_IT(13)
    d.text(((W - d.textlength(sub, font=sf)) / 2, y), sub, font=sf, fill=MUTED)
    y += 18
    d.line([M, y, W - M, y], fill=INK, width=2)
    y += 3

    # ---- region tally (recounted from the story lists)
    all_stories = LEADS + SECONDARIES + BRIEFS
    tally = {r: 0 for r in TALLY_ORDER}
    for s in all_stories:
        tally[s[1]] += 1
    assert sum(tally.values()) == len(all_stories) == 48, (tally, len(all_stories))
    tx = M
    for r in TALLY_ORDER:
        seg_w = CW * tally[r] / 48.0
        d.rectangle([tx, y, tx + seg_w, y + 19], fill=REGION[r])
        lab = "%s %d" % (REGION_NAME[r], tally[r])
        lf = F_SANS_B(10)
        d.text((tx + (seg_w - d.textlength(lab, font=lf)) / 2, y + 4), lab, font=lf,
               fill=(255, 255, 255))
        tx += seg_w
    y += 20

    # ---- THE DAY IN UTC
    d.rectangle([M, y, M + 86, y + 36], fill=INK)
    d.text((M + 7, y + 4), "THE DAY", font=F_SANS_B(11), fill=(255, 255, 255))
    d.text((M + 7, y + 18), "IN UTC", font=F_SANS_B(11), fill=(255, 210, 60))
    cx = M + 86
    cell_w = (CW - 86) / len(UTC_STRIP)
    for i, (t, label) in enumerate(UTC_STRIP):
        x0 = cx + i * cell_w
        d.text((x0 + 5, y + 3), t, font=F_SANS_B(10), fill=RED)
        text_block(d, x0 + 5, y + 16, label, F_SANS(8), cell_w - 10, fill=INK,
                   leading=10, max_lines=2)
        if i:
            d.line([x0, y + 4, x0, y + 32], fill=LINE, width=1)
    y += 36
    d.line([M, y, W - M, y], fill=LINE, width=1)
    y += 3

    # ---- IN NUMBERS
    d.rectangle([M, y, M + 86, y + 32], fill=INK)
    d.text((M + 7, y + 3), "IN", font=F_SANS_B(11), fill=(255, 255, 255))
    d.text((M + 7, y + 16), "NUMBERS", font=F_SANS_B(11), fill=(255, 210, 60))
    cx = M + 86
    cell_w = (CW - 86) / len(NUMBERS)
    for i, (num, cap) in enumerate(NUMBERS):
        x0 = cx + i * cell_w
        d.text((x0 + 6, y + 2), num, font=F_SANS_B(15), fill=INK)
        text_block(d, x0 + 6, y + 19, cap, F_SANS(8), cell_w - 12, fill=MUTED,
                   leading=9, max_lines=2)
        if i:
            d.line([x0, y + 4, x0, y + 28], fill=LINE, width=1)
    y += 32
    d.line([M, y, W - M, y], fill=INK, width=2)
    y += 5

    # ---- leads (3 columns)
    lead_w = (CW - 16) / 3
    lead_top = y
    banner_h = 96
    lead_end = y
    for i, s in enumerate(LEADS):
        num, reg, kicker, head, sub2, src, tag, badge, art = s
        x0 = M + i * (lead_w + 8)
        LEAD_SCENES[art](d, x0, y, lead_w, banner_h)
        d.rectangle([x0, y, x0 + lead_w, y + banner_h], outline=(0, 0, 0), width=1)
        num_badge(d, x0 + 13, y + 13, num)
        # overlay label bottom-left
        ov = OVERLAY[num]
        of = F_SANS_B(13)
        ow = d.textlength(ov, font=of) + 14
        d.rectangle([x0, y + banner_h - 22, x0 + ow, y + banner_h], fill=RED)
        d.text((x0 + 7, y + banner_h - 19), ov, font=of, fill=(255, 255, 255))
        ty = y + banner_h + 5
        d.text((x0, ty), kicker, font=F_SANS_B(9), fill=REGION[reg])
        tag_pill(d, x0 + lead_w - 78, ty - 1, tag, badge)
        ty += 14
        ty = text_block(d, x0, ty, head, F_SANS_B(15), lead_w, leading=18, max_lines=3)
        ty = text_block(d, x0, ty + 2, sub2, F_SANS(10), lead_w, fill=MUTED,
                        leading=11.5, max_lines=3)
        d.text((x0, ty + 3), "Sources: " + src, font=F_SANS(8), fill=MUTED)
        lead_end = max(lead_end, ty + 13)
    y = lead_end + 4
    d.line([M, y, W - M, y], fill=LINE, width=1)
    y += 4

    # ---- secondaries (2 rows x 6)
    sec_w = (CW - 5 * 4) / 6
    sec_h = 106
    sec_top = y
    for row in range(2):
        for col in range(6):
            s = SECONDARIES[row * 6 + col]
            num, reg, kicker, head, sub2, src, tag, badge, art = s
            x0 = M + col * (sec_w + 4)
            yy = sec_top + row * sec_h
            SEC_SCENES[art](d, x0, yy, sec_w, 40)
            d.rectangle([x0, yy, x0 + sec_w, yy + 40], outline=(0, 0, 0), width=1)
            num_badge(d, x0 + 11, yy + 11, num, r=9)
            ty = yy + 44
            d.text((x0, ty), kicker, font=F_SANS_B(8), fill=REGION[reg])
            d.text((x0 + sec_w - 14, ty - 1), badge, font=F_SANS_B(9),
                   fill=TAG_FILL[tag])
            ty += 11
            ty = text_block(d, x0, ty, head, F_SANS_B(10), sec_w, leading=10.5, max_lines=3)
            sub_lines = wrap(d, sub2, F_SANS(8.5), sec_w)[:2]
            if sub_lines:
                last = sub_lines[-1]
                while d.textlength(last, font=F_SANS(8.5)) > sec_w and len(last) > 3:
                    last = last[:-1]
                if last != sub_lines[-1]:
                    sub_lines[-1] = last.rstrip() + "\u2026"
            for ln in sub_lines:
                d.text((x0, ty + 1), ln, font=F_SANS(8.5), fill=MUTED)
                ty += 9.5
            d.text((x0, yy + sec_h - 10), src, font=F_SANS(7.5), fill=MUTED)
    y = sec_top + 2 * sec_h
    d.line([M, y, W - M, y], fill=INK, width=2)
    y += 4

    # ---- briefs (left) + map (right)
    sec_y = y
    brief_w = 656
    map_x = M + brief_w + 8
    map_w = W - M - map_x
    d.text((M, y), "ALSO ON FRIDAY 27 NOVEMBER \u00b7 33 MORE, BY REGION",
           font=F_SANS_B(11), fill=INK)
    d.text((M + 430, y), "C 2+ outlets \u00b7 O official \u00b7 R one outlet \u00b7 CL one side\u2019s claim",
           font=F_SANS(8), fill=MUTED)
    y += 17
    d.line([M, y, M + brief_w, y], fill=INK, width=1)
    y += 5
    col_w = brief_w / 3
    row_h = 31
    for idx, s in enumerate(BRIEFS):
        num, reg, head, sub2, src, tag, badge, art = s
        col = idx // 11
        row = idx % 11
        x0 = M + col * col_w
        yy = y + row * row_h
        # glyph box
        d.rectangle([x0, yy, x0 + 24, yy + 24], fill=CREAM, outline=LINE, width=1)
        glyph(d, x0 - 1, yy - 1, art, REGION[reg])
        tx0 = x0 + 28
        tw = col_w - 28 - 6
        # number chip
        d.ellipse([tx0, yy + 1, tx0 + 15, yy + 16], fill=REGION[reg])
        nf = F_SANS_B(8)
        ntw = d.textlength(str(num), font=nf)
        d.text((tx0 + (15 - ntw) / 2, yy + 3.5), str(num), font=nf, fill=(255, 255, 255))
        hx = tx0 + 19
        hw = tw - 19
        hlines = wrap(d, head, F_SANS_B(9), hw)
        max_sub = 3 - len(hlines)
        sub_lines = wrap(d, sub2, F_SANS(8), hw)[:max(0, max_sub)]
        if max_sub <= 0:
            hlines = hlines[:2]
            sub_lines = []
        # truncate last sub line with ellipsis if it overflows
        if sub_lines:
            last = sub_lines[-1]
            while d.textlength(last, font=F_SANS(8)) > hw and len(last) > 3:
                last = last[:-1]
            if last != sub_lines[-1]:
                sub_lines[-1] = last.rstrip() + "\u2026"
        ly = yy
        for ln in hlines[:2]:
            d.text((hx, ly), ln, font=F_SANS_B(9), fill=INK)
            ly += 10
        for ln in sub_lines:
            d.text((hx, ly), ln, font=F_SANS(8), fill=MUTED)
            ly += 9.5
        # badge letter at row end
        d.text((x0 + col_w - 12, yy + 1), badge, font=F_SANS_B(8), fill=TAG_FILL[tag])

    # ---- map panel
    mx, my = map_x, sec_y
    d.rectangle([mx, my, mx + map_w, my + 363], fill=CREAM, outline=INK, width=1)
    d.text((mx + 8, my + 5), "WHERE IT HAPPENED \u00b7 PINS 1\u201313",
           font=F_SANS_B(11), fill=INK)
    map_h = 200
    draw_map(d, mx + 6, my + 24, map_w - 12, map_h)
    d.rectangle([mx + 6, my + 24, mx + map_w - 6, my + 24 + map_h], outline=INK, width=1)
    iy = my + 24 + map_h + 8
    d.text((mx + 8, iy), "PINS", font=F_SANS_B(9), fill=RED)
    iy += 13
    # pin index, two columns
    idx_col_w = (map_w - 16) / 2
    for i, (num, label, lon, lat, dx, dy) in enumerate(PINS):
        col = i // 7
        row = i % 7
        ix = mx + 8 + col * idx_col_w
        iyy = iy + row * 15
        d.ellipse([ix, iyy, ix + 11, iyy + 11], fill=REGION[PIN_REGION[num]])
        nf = F_SANS_B(7)
        ntw = d.textlength(str(num), font=nf)
        d.text((ix + (11 - ntw) / 2, iyy + 1.5), str(num), font=nf, fill=(255, 255, 255))
        d.text((ix + 14, iyy + 1), label, font=F_SANS(8), fill=INK)
    iy += 7 * 15 + 4
    # region legend
    lx = mx + 8
    for r in TALLY_ORDER:
        d.ellipse([lx, iy + 1, lx + 9, iy + 10], fill=REGION[r])
        d.text((lx + 12, iy + 1), REGION_NAME[r][:4], font=F_SANS(8), fill=INK)
        lx += 52
    y = sec_y + 363
    d.line([M, y, W - M, y], fill=INK, width=2)
    y += 4

    # ---- DATE CHECK
    d.rectangle([M, y, M + 86, y + 24], fill=RED)
    d.text((M + 6, y + 6), "DATE CHECK", font=F_SANS_B(10), fill=(255, 255, 255))
    text_block(d, M + 94, y + 1, DATE_CHECK, F_SANS(8.5), CW - 94, fill=INK,
               leading=10.5, max_lines=3)
    y += 25
    d.line([M, y, W - M, y], fill=LINE, width=1)
    y += 3

    # ---- footer
    foot = ("Every story happened or was first reported on Friday 27 November 2026 (UTC) \u00b7 "
            "sources named on each item \u00b7 original drawings, no photos")
    d.text(((W - d.textlength(foot, font=F_SANS(8))) / 2, y), foot,
           font=F_SANS(8), fill=MUTED)
    y += 11
    d.text(((W - d.textlength("THE WORLD IN ONE PAGE \u2014 FRIDAY 27 NOVEMBER 2026",
                              font=F_SANS_B(8))) / 2, y),
           "THE WORLD IN ONE PAGE \u2014 FRIDAY 27 NOVEMBER 2026",
           font=F_SANS_B(8), fill=INK)
    return img, y

def main():
    # layout self-check: no secondary headline/sub may overflow its card
    probe = ImageDraw.Draw(Image.new("RGB", (W, H)))
    for s in SECONDARIES:
        num, reg, k, head, sub2, src, tag, badge, art = s
        assert len(wrap(probe, head, F_SANS_B(10), (W - 24 - 20) / 6)) <= 2, num
        assert len(wrap(probe, sub2, F_SANS(8.5), (W - 24 - 20) / 6)) <= 2, num
    for s in LEADS:
        num, reg, k, head, sub2, src, tag, badge, art = s
        assert len(wrap(probe, head, F_SANS_B(15), (W - 24 - 16) / 3)) <= 2, num
        assert len(wrap(probe, sub2, F_SANS(10), (W - 24 - 16) / 3)) <= 3, num
    img, end_y = build()
    out = os.path.join(HERE, "news.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    import hashlib
    sha = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print("end_y=%d size=%d sha256=%s" % (end_y, size, sha))
    assert img.size == (1024, 1024)
    assert size <= 1048576, size
    print("OK: 48 stories (3 leads + 12 secondaries + 33 briefs), tally NA6 EU13 ME7 AF9 AS10 OC3")

if __name__ == "__main__":
    main()
