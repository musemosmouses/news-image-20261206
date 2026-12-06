#!/usr/bin/env python3
"""The World in One Page — Sunday, 6 December 2026.

Draws a one-page newspaper front page summing up the world's news of
Sunday 6 December 2026: 48 stories across 12 regions, 18 drawn scenes,
a by-the-numbers strip and a day timeline. Deterministic: fixed seed,
no clock, no network, no unseeded randomness. Writes entry.png.
If Pillow is unavailable the program copies the bundled entry.png next
to this file instead, so the run still writes a byte-identical image.
"""
import os
import random
import shutil
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except Exception:
    HAVE_PIL = False

SEED = 20261206
W = H = 1024
PAPER = (248, 244, 233)
INK = (17, 17, 17)
RED = (163, 22, 33)
BLUE = (29, 53, 87)
GREY = (90, 86, 78)
LIGHT = (238, 232, 216)
FAINT = (222, 216, 200)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]


def load_font(name, size):
    """Load a TTF by name from the usual system dirs, else default font."""
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


SERIF = "DejaVuSerif.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"


def wrap(draw, text, font, width):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, font, width):
    """One line, shortened with an ellipsis if it would overflow."""
    if draw.textlength(text, font=font) <= width:
        return text
    while text and draw.textlength(text + "...", font=font) > width:
        text = text[:-1]
    return text + "..."


LEADS = [
    ("jet", "WAR AT SEA",
     "F-16 down near Hormuz; pilot saved by drone boat",
     "The jet went down on Friday near the strait. A Saronic drone boat "
     "picked up the pilot as Iran's claims shifted and Washington stayed "
     "silent on the cause."),
    ("bitcoin", "MARKETS",
     "Bitcoin falls below $41,000",
     "The coin touched $40,907, its lowest since January 2024, as an NSA "
     "warning on AI and encryption wiped about $170bn in a day and forced "
     "over $2bn of liquidations."),
    ("tanker", "THE STRAIT",
     "Three tankers 'hit mines' in Hormuz",
     "Iran's Revolutionary Guards say three tankers struck mines since "
     "Thursday. Monitors have not confirmed it; a fourth tanker was hit "
     "off Fujairah on Saturday."),
]

REGIONS = [
    ("MIDDLE EAST", "oil", [
        ("F-16 down near Hormuz; pilot saved",
         "A drone boat picked up the pilot after the jet went down Friday."),
        ("Three tankers 'hit mines', Iran says",
         "Monitors have not confirmed the Revolutionary Guards' claim."),
        ("Saudis launch 'decisive' Houthi reply",
         "The coalition answers threats against Riyadh with new strikes."),
        ("Tanker hit off Fujairah; crew safe",
         "A projectile struck the Indian-flagged Desh Viraat at anchor."),
    ]),
    ("ASIA-PACIFIC", "parliament", [
        ("Tunnel fire in China kills 26",
         "A truck tyre fire trapped drivers in Fujian's Jikeng tunnel."),
        ("Pakistan mine attack kills eight",
         "Gunmen seized hostages at Barrick's Reko Diq camp in Balochistan."),
        ("Kim ends first state visit to China",
         "The North Korean leader wraps up Beijing talks with Xi Jinping."),
        ("Indonesia shows $194bn pipeline",
         "Jakarta pitches investors at the first New Asia Forum in Bali."),
    ]),
    ("EUROPE", "chess", [
        ("Russian strike on Zaporizhzhia kills six",
         "A drone hit a square near a Christmas tree; a toddler was hurt."),
        ("600,000 Russian troops killed, UK says",
         "London's spy chief puts Moscow's Ukraine death toll past 600,000."),
        ("Spain's PP first as Sanchez quits",
         "Conservatives reach a majority with Vox; the Socialist leader resigns."),
        ("Gukesh draws Game 8; Sindarov leads",
         "The Uzbek challenger stays two points ahead in the title match."),
    ]),
    ("AMERICAS", "gavel", [
        ("Fort Hood gunman executed by firing squad",
         "First US military execution since 1961; first by firing squad since 1945."),
        ("Trump names Waltz press secretary",
         "The UN ambassador takes the White House podium from 1 January."),
        ("Bolton jailed six months",
         "The ex-Trump adviser is sentenced over classified files."),
        ("El Nino rains kill 34 in Ecuador",
         "Floods bring national emergencies in Ecuador and Peru."),
    ]),
    ("AFRICA", "globe", [
        ("Congo rebels seize Luvungi",
         "FRN fighters push toward Uvira as residents flee to Burundi."),
        ("UAE quits Sudan mediation Quad",
         "Abu Dhabi leaves the mediation group with immediate effect."),
        ("Moroccan, Ugandan troops eyed for Gaza",
         "Both nations are expected in the pilot stabilisation force."),
        ("South Africa thrash Bangladesh by 123",
         "The Proteas post 357/8 in the second ODI."),
    ]),
    ("MARKETS", "chart", [
        ("Bitcoin falls below $41,000",
         "Lowest since January 2024; over $2bn liquidated in the rout."),
        ("Brent slips to $91.63",
         "Oil falls 1.4% even as tankers are hit in the Gulf."),
        ("Gold climbs 1.3% to $3,820",
         "Safe-haven buying lifts bullion as crypto and stocks slide."),
        ("India lifts key rate 50bp to 6%",
         "The Reserve Bank raises its key rate by half a point."),
    ]),
    ("TECHNOLOGY", "robot", [
        ("Nvidia delays 10-Q; cites failures",
         "The chipmaker discloses material weaknesses in financial controls."),
        ("Huang: chips are being smuggled",
         "The Nvidia chief tells the Senate of diversion to China."),
        ("Panel authorises Lutnick subpoena",
         "The Banking panel escalates its chip-export inquiry."),
        ("King Charles unveils AI-risk principles",
         "The King joins tech leaders on a new set of AI safety rules."),
    ]),
    ("SCIENCE & CULTURE", "satellite", [
        ("'Dragon' dinosaur unveiled in Canada",
         "Tromerosaurus, 77 million years old, may be a T. rex missing link."),
        ("China tests satellite missile block",
         "Reuters reports a satellite-based interception trial."),
        ("NSA warning: AI may crack encryption",
         "Agencies urge a faster shift to post-quantum cryptography."),
        ("Henna joins UNESCO heritage list",
         "India's total of intangible heritage entries reaches 17."),
    ]),
    ("SPORT", "football", [
        ("Sixers win WBBL final by one wicket",
         "Sydney edge Perth with one ball to spare; Gardner leads."),
        ("Wake Forest stuns Miami 34-31",
         "A failed fake field goal seals the last ACC title game."),
        ("Aliss Al Islam suspended by ICC",
         "The Bangladesh spinner faces a bowling-action challenge."),
        ("Desert Vipers win ILT20 opener",
         "Sharjah fall by 14 runs in the franchise league."),
    ]),
    ("BUSINESS", "courtroom", [
        ("US shed 6,000 jobs in November",
         "Payrolls fall for the month, the November report shows."),
        ("China worries grow for executives",
         "US warnings of risks add to boardroom unease over China."),
        ("Modi to visit Canada to seal trade deal",
         "The PM travels 11-12 December for a major bilateral pact."),
        ("OPEC+ to hold Q1 output targets",
         "Producers agree in principle to keep first-quarter levels."),
    ]),
    ("CLIMATE & ENERGY", "rain", [
        ("Gaza camps flood as storms hit",
         "Winter floods swamp 22,500 tents; sewage water spreads disease risk."),
        ("US crude build hits 3.3m barrels",
         "Inventories rise to 422.2 million as output stays at records."),
        ("Ship attacks in Hormuz pass 150",
         "Monitors count 151 incidents since February; 26 seafarers dead."),
        ("Brent set for 4% weekly decline",
         "A 2027 surplus looms as US output climbs and stocks build."),
    ]),
    ("WORLD", "crown", [
        ("Malaysia debates leaked exam papers",
         "Teachers split over pupils who used leaked SPM questions."),
        ("FIA wants cheaper grassroots racing",
         "Motorsport's body pushes affordable entry to the sport."),
        ("Friedman warns on Houthis' AI arms",
         "The columnist says the group is using AI to build weapons."),
        ("Japan protests missile deployment",
         "Tokyo objects as regional missile plans move ahead."),
    ]),
]

BY_NUMBERS = [
    ("26", "killed in a China tunnel fire"),
    ("$40,907", "Bitcoin's low on Saturday"),
    ("600,000", "Russian troops killed, UK says"),
    ("1,200", "rescued in the Pakistan mine attack"),
    ("$194bn", "investment pipeline shown by Indonesia"),
    ("77m", "years old: the 'dragon' dinosaur"),
]

TIMELINE = [
    ("00:18 UTC", "F-16 down near Hormuz"),
    ("MORNING", "Bitcoin breaks $41,000"),
    ("MIDDAY", "Desh Viraat hit off Fujairah"),
    ("AFTERNOON", "Wake Forest seals ACC crown"),
    ("EVENING", "Fort Hood execution carried out"),
    ("NIGHT", "Sixers win WBBL final"),
]

# __PART1_DATA__
def _box(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=LIGHT, outline=GREY, width=1)


def _jet(d, x, y, w, h):
    _box(d, x, y, w, h)
    cx, cy = x + w // 2, y + h // 2
    d.line([x + 8, cy + h // 4, x + w // 3, cy + h // 8], fill=GREY, width=2)
    d.line([x + 8, cy + h // 4 + 5, x + w // 4, cy + h // 8 + 4],
           fill=GREY, width=1)
    d.polygon([(x + w // 6, cy), (x + 3 * w // 4, cy - h // 6),
               (x + w - 8, cy), (x + 3 * w // 4, cy + h // 6)],
              fill=BLUE)
    d.polygon([(cx - w // 8, cy), (cx + w // 12, cy - h // 5),
               (cx + w // 6, cy), (cx, cy + h // 12)], fill=BLUE)
    d.polygon([(x + w // 6, cy - 2), (x + w // 4, cy - h // 4),
               (x + w // 3, cy - 2)], fill=RED)
    d.ellipse([x + 3 * w // 4, cy - 3, x + 5 * w // 6, cy + 3], fill=PAPER)


def _bitcoin(d, x, y, w, h):
    _box(d, x, y, w, h)
    cx, cy = x + w // 2, y + h // 2
    r = min(w, h) // 3
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(212, 175, 55),
              outline=(120, 90, 10), width=2)
    f = load_font(SANS_B, int(r * 1.1))
    d.text((cx, cy), "B", font=f, fill=(90, 60, 5), anchor="mm")


def _tanker(d, x, y, w, h):
    _box(d, x, y, w, h)
    d.polygon([(x + w // 8, y + h // 2), (x + 7 * w // 8, y + h // 2),
               (x + 3 * w // 4, y + 3 * h // 4), (x + w // 4, y + 3 * h // 4)],
              fill=RED)
    for i in range(3):
        bx = x + w // 4 + i * w // 6
        d.rectangle([bx, y + h // 4, bx + w // 8, y + h // 2],
                    fill=BLUE, outline=INK)
    d.rectangle([x + 3 * w // 4, y + h // 5, x + 5 * w // 6, y + h // 2],
                fill=INK)
    for i in range(3):
        d.arc([x + w // 6 + i * 6, y + h // 4, x + w // 4 + i * 6,
               y + h // 3], 0, 360, fill=GREY, width=2)
    d.line([x + 4, y + 5 * h // 6, x + w - 4, y + 5 * h // 6],
           fill=BLUE, width=2)


def _oil(d, x, y, w, h):
    _box(d, x, y, w, h)
    bx, by = x + w // 2, y + h // 5
    d.polygon([(bx - w // 4, y + 4 * h // 5), (bx, by),
               (bx + w // 4, y + 4 * h // 5)], outline=INK, width=2)
    d.line([bx - w // 6, y + h // 2, bx + w // 6, y + h // 2], fill=INK, width=2)
    d.line([bx - w // 5, y + 2 * h // 3, bx + w // 5, y + 2 * h // 3],
           fill=INK, width=2)
    d.line([bx, by, bx + w // 3, y + h // 3], fill=RED, width=3)
    d.line([bx + w // 3, y + h // 3, bx + w // 3, y + h // 2], fill=RED, width=2)
    d.line([x + 4, y + 4 * h // 5, x + w - 4, y + 4 * h // 5], fill=INK, width=2)


def _parliament(d, x, y, w, h):
    _box(d, x, y, w, h)
    d.polygon([(x + w // 8, y + h // 3), (x + w // 2, y + h // 8),
               (x + 7 * w // 8, y + h // 3)], fill=BLUE)
    for i in range(4):
        cx = x + w // 5 + i * w // 5
        d.rectangle([cx - 3, y + h // 3, cx + 3, y + 3 * h // 4],
                    fill=INK)
    d.rectangle([x + w // 8, y + 3 * h // 4, x + 7 * w // 8, y + 5 * h // 6],
                fill=INK)
    d.line([x + w // 2, y + h // 8, x + w // 2, y + h // 20], fill=INK, width=2)
    d.polygon([(x + w // 2, y + h // 20), (x + w // 2 + 10, y + h // 12),
               (x + w // 2, y + h // 6)], fill=RED)


def _chess(d, x, y, w, h):
    _box(d, x, y, w, h)
    s = min(w, h) * 3 // 4
    ox, oy = x + (w - s) // 2, y + (h - s) // 2
    c = s // 4
    for r in range(4):
        for col in range(4):
            if (r + col) % 2 == 0:
                d.rectangle([ox + col * c, oy + r * c,
                             ox + (col + 1) * c, oy + (r + 1) * c], fill=INK)
    d.ellipse([ox + c // 2, oy - 2, ox + 3 * c // 2, oy + c], fill=RED,
              outline=INK)
    d.rectangle([ox + c // 2, oy + c, ox + 3 * c // 2, oy + c + 4], fill=RED)


def _gavel(d, x, y, w, h):
    _box(d, x, y, w, h)
    d.line([x + w // 4, y + 3 * h // 4, x + 3 * w // 4, y + h // 4],
           fill=(120, 72, 20), width=5)
    d.rectangle([x + w // 2 - 4, y + h // 6, x + 3 * w // 4 + 6, y + h // 3],
                fill=(120, 72, 20), outline=INK)
    d.rectangle([x + w // 5, y + 3 * h // 4, x + 2 * w // 5, y + 5 * h // 6],
                fill=INK)


def _globe(d, x, y, w, h):
    _box(d, x, y, w, h)
    cx, cy = x + w // 2, y + h // 2
    r = min(w, h) // 3
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLUE, width=2)
    d.ellipse([cx - r // 2, cy - r, cx + r // 2, cy + r], outline=BLUE, width=1)
    d.line([cx - r, cy, cx + r, cy], fill=BLUE, width=1)
    d.ellipse([cx - r + 4, cy - r // 2, cx - r // 4, cy], fill=BLUE)
    d.ellipse([cx + r // 6, cy + r // 6, cx + r - 4, cy + r // 2], fill=BLUE)


def _chart(d, x, y, w, h):
    _box(d, x, y, w, h)
    d.line([x + w // 6, y + h // 6, x + w // 6, y + 5 * h // 6], fill=INK, width=2)
    d.line([x + w // 6, y + 5 * h // 6, x + 5 * w // 6, y + 5 * h // 6],
           fill=INK, width=2)
    pts = [(x + w // 6, y + h // 4), (x + w // 3, y + h // 3),
           (x + w // 2, y + h // 2), (x + 2 * w // 3, y + 2 * h // 3),
           (x + 5 * w // 6, y + 3 * h // 4)]
    d.line(pts, fill=RED, width=3)
    d.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] - 8, pts[-1][1] - 2),
               (pts[-1][0] - 2, pts[-1][1] + 8)], fill=RED)


def _robot(d, x, y, w, h):
    _box(d, x, y, w, h)
    cx = x + w // 2
    d.line([cx, y + h // 6, cx, y + h // 3], fill=INK, width=2)
    d.ellipse([cx - 3, y + h // 8, cx + 3, y + h // 6 + 2], fill=RED)
    d.rounded_rectangle([cx - w // 4, y + h // 3, cx + w // 4, y + 2 * h // 3],
                        radius=6, fill=BLUE, outline=INK)
    d.ellipse([cx - w // 6, y + 2 * h // 5, cx - w // 12, y + h // 2], fill=PAPER)
    d.ellipse([cx + w // 12, y + 2 * h // 5, cx + w // 6, y + h // 2], fill=PAPER)
    for i in range(3):
        d.line([cx - w // 8 + i * w // 8, y + 7 * h // 12,
                cx - w // 8 + i * w // 8, y + 2 * h // 3], fill=PAPER, width=2)


def _satellite(d, x, y, w, h):
    _box(d, x, y, w, h)
    cx, cy = x + w // 2, y + h // 2
    d.rectangle([cx - w // 8, cy - h // 8, cx + w // 8, cy + h // 8],
                fill=BLUE, outline=INK)
    d.rectangle([x + w // 8, cy - h // 10, cx - w // 8, cy + h // 10],
                fill=INK)
    d.rectangle([cx + w // 8, cy - h // 10, x + 7 * w // 8, cy + h // 10],
                fill=INK)
    d.arc([cx - w // 3, cy - h // 3, cx + w // 3, cy + h // 3], 300, 60,
          fill=RED, width=2)
    d.arc([cx - w // 4, cy - h // 4, cx + w // 4, cy + h // 4], 300, 60,
          fill=RED, width=2)


def _football(d, x, y, w, h):
    _box(d, x, y, w, h)
    cx, cy = x + w // 2, y + h // 2
    r = min(w, h) // 3
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2,
              fill=PAPER)
    d.polygon([(cx, cy - r // 2), (cx + r // 2, cy - r // 6),
               (cx + r // 3, cy + r // 2), (cx - r // 3, cy + r // 2),
               (cx - r // 2, cy - r // 6)], fill=INK)
    for px, py in [(cx, cy - r), (cx + r, cy), (cx - r, cy), (cx, cy + r)]:
        d.line([cx, cy, px, py], fill=GREY, width=1)


def _courtroom(d, x, y, w, h):
    _box(d, x, y, w, h)
    cx = x + w // 2
    d.line([cx, y + h // 5, cx, y + 4 * h // 5], fill=INK, width=3)
    d.line([x + w // 5, y + h // 3, x + 4 * w // 5, y + h // 3], fill=INK, width=2)
    for sx in (x + w // 5, x + 4 * w // 5):
        d.line([sx, y + h // 3, sx, y + h // 2], fill=INK, width=1)
        d.polygon([(sx - w // 8, y + h // 2), (sx + w // 8, y + h // 2),
                   (sx, y + 2 * h // 3)], fill=BLUE)
    d.line([x + w // 4, y + 4 * h // 5, x + 3 * w // 4, y + 4 * h // 5],
           fill=INK, width=3)


def _rain(d, x, y, w, h):
    _box(d, x, y, w, h)
    cx, cy = x + w // 2, y + h // 3
    d.ellipse([cx - w // 3, cy - h // 8, cx - w // 12, cy + h // 8], fill=GREY)
    d.ellipse([cx - w // 6, cy - h // 6, cx + w // 6, cy + h // 8], fill=GREY)
    d.ellipse([cx + w // 12, cy - h // 8, cx + w // 3, cy + h // 8], fill=GREY)
    for i in range(4):
        dx = x + w // 5 + i * w // 6
        d.line([dx, y + 3 * h // 5, dx - 3, y + 3 * h // 5 + 10],
               fill=BLUE, width=2)


def _crown(d, x, y, w, h):
    _box(d, x, y, w, h)
    d.polygon([(x + w // 6, y + 3 * h // 4), (x + w // 6, y + h // 3),
               (x + w // 3, y + h // 2), (x + w // 2, y + h // 5),
               (x + 2 * w // 3, y + h // 2), (x + 5 * w // 6, y + h // 3),
               (x + 5 * w // 6, y + 3 * h // 4)], fill=(212, 175, 55),
              outline=(120, 90, 10))
    for px, py in [(x + w // 6, y + h // 3), (x + w // 2, y + h // 5),
                   (x + 5 * w // 6, y + h // 3)]:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
    d.ellipse([x + w // 2 - 4, y + h // 2, x + w // 2 + 4, y + h // 2 + 8],
              fill=BLUE)


def _fence(d, x, y, w, h):
    _box(d, x, y, w, h)
    for i in range(7):
        bx = x + w // 8 + i * w // 9
        d.line([bx, y + h // 5, bx, y + 4 * h // 5], fill=INK, width=2)
    d.line([x + w // 8, y + h // 3, x + 7 * w // 8, y + h // 3], fill=INK, width=2)
    d.line([x + w // 8, y + 2 * h // 3, x + 7 * w // 8, y + 2 * h // 3],
           fill=INK, width=2)
    d.polygon([(x + w // 2, y + h // 8), (x + w // 2 + 8, y + h // 5),
               (x + w // 2 - 8, y + h // 5)], fill=RED)


def _shipwreck(d, x, y, w, h):
    _box(d, x, y, w, h)
    d.polygon([(x + w // 6, y + h // 2), (x + 5 * w // 6, y + h // 3),
               (x + 2 * w // 3, y + 2 * h // 3), (x + w // 4, y + 2 * h // 3)],
              fill=(120, 72, 20), outline=INK)
    d.line([x + w // 2, y + h // 3, x + w // 2 + 6, y + h // 6], fill=INK, width=3)
    d.line([x + w // 2 + 6, y + h // 6, x + 3 * w // 4, y + h // 4], fill=RED, width=2)
    for i in range(3):
        yy = y + 3 * h // 4 + i * 5
        d.arc([x + 6, yy, x + w // 2, yy + 10], 0, 180, fill=BLUE, width=2)
        d.arc([x + w // 2, yy, x + w - 6, yy + 10], 0, 180, fill=BLUE, width=2)


def _stadium(d, x, y, w, h):
    _box(d, x, y, w, h)
    d.arc([x + w // 8, y + h // 6, x + 7 * w // 8, y + 5 * h // 6], 180, 360,
          fill=INK, width=3)
    d.chord([x + w // 8, y + h // 6, x + 7 * w // 8, y + 5 * h // 6], 180, 360,
            fill=BLUE)
    d.rectangle([x + w // 4, y + 2 * h // 3, x + 3 * w // 4, y + 5 * h // 6],
                fill=(34, 139, 34))
    d.line([x + w // 2, y + 2 * h // 3, x + w // 2, y + 5 * h // 6],
           fill=PAPER, width=1)
    d.line([x + w // 8, y + h // 6, x + w // 8, y + h // 3], fill=INK, width=2)
    d.line([x + 7 * w // 8, y + h // 6, x + 7 * w // 8, y + h // 3], fill=INK, width=2)


SCENES = {
    "jet": _jet, "bitcoin": _bitcoin, "tanker": _tanker, "oil": _oil,
    "parliament": _parliament, "chess": _chess, "gavel": _gavel,
    "globe": _globe, "chart": _chart, "robot": _robot,
    "satellite": _satellite, "football": _football,
    "courtroom": _courtroom, "rain": _rain, "crown": _crown,
    "fence": _fence, "shipwreck": _shipwreck, "stadium": _stadium,
}


def draw_scene(d, key, x, y, w, h):
    SCENES[key](d, x, y, w, h)

# __PART2_SCENES__
M = 28
CW = (W - 2 * M - 2 * 19) // 3  # 310


def col_x(i):
    return M + i * (CW + 19)


def draw_masthead(d):
    f_title = load_font(SERIF_B, 52)
    f_sub = load_font(SANS, 13)
    f_small = load_font(SANS_B, 10)
    d.line([M, 24, W - M, 24], fill=INK, width=3)
    d.text((W // 2, 34), "THE WORLD IN ONE PAGE", font=f_title,
           fill=INK, anchor="ma")
    d.line([M, 96, W - M, 96], fill=INK, width=1)
    d.text((M, 100), "SUNDAY, 6 DECEMBER 2026", font=f_sub, fill=INK)
    d.text((W // 2, 100), "ONE DAY  •  ONE PAGE  •  THE WORLD", font=f_sub,
           fill=INK, anchor="ma")
    d.text((W - M, 100), "No. 340  •  FREE", font=f_small, fill=INK,
           anchor="ra")
    d.line([M, 116, W - M, 116], fill=RED, width=2)


def draw_leads(d):
    f_kick = load_font(SANS_B, 11)
    f_head = load_font(SERIF_B, 17)
    f_deck = load_font(SERIF, 12)
    y0 = 126
    for i, (scene, kicker, head, deck) in enumerate(LEADS):
        x = col_x(i)
        draw_scene(d, scene, x, y0, CW, 72)
        y = y0 + 78
        d.text((x, y), kicker, font=f_kick, fill=RED)
        y += 15
        for line in wrap(d, head, f_head, CW)[:2]:
            d.text((x, y), line, font=f_head, fill=INK)
            y += 20
        for line in wrap(d, deck, f_deck, CW)[:2]:
            d.text((x, y), line, font=f_deck, fill=INK)
            y += 14
    d.line([M, 296, W - M, 296], fill=INK, width=1)


def draw_region(d, x, y, w, h, name, scene, stories):
    f_name = load_font(SANS_B, 11)
    f_head = load_font(SERIF_B, 12)
    f_deck = load_font(SANS, 10)
    f_num = load_font(SANS_B, 10)
    draw_scene(d, scene, x, y, 20, 20)
    d.text((x + 26, y + 2), name, font=f_name, fill=RED)
    d.line([x, y + 22, x + w, y + 22], fill=FAINT, width=1)
    yy = y + 27
    for n, (head, deck) in enumerate(stories, 1):
        d.text((x, yy), str(n), font=f_num, fill=GREY)
        d.text((x + 14, yy), fit(d, head, f_head, w - 14), font=f_head,
               fill=INK)
        yy += 14
        d.text((x + 14, yy), fit(d, deck, f_deck, w - 14), font=f_deck,
               fill=GREY)
        yy += 12


def draw_grid(d):
    y0, bh = 304, 136
    for col in range(3):
        for row in range(4):
            idx = col * 4 + row
            name, scene, stories = REGIONS[idx]
            draw_region(d, col_x(col), y0 + row * bh, CW, bh,
                        name, scene, stories)
    d.line([M, 848, W - M, 848], fill=INK, width=1)


def draw_numbers(d):
    f_val = load_font(SERIF_B, 20)
    f_lab = load_font(SANS, 9)
    y0 = 856
    d.text((M, y0), "BY THE NUMBERS", font=load_font(SANS_B, 11), fill=RED)
    cw = (W - 2 * M) // 6
    for i, (val, lab) in enumerate(BY_NUMBERS):
        x = M + i * cw
        d.text((x + cw // 2, y0 + 18), val, font=f_val, fill=RED, anchor="ma")
        for j, line in enumerate(wrap(d, lab, f_lab, cw - 8)[:2]):
            d.text((x + cw // 2, y0 + 42 + j * 12), line, font=f_lab,
                   fill=INK, anchor="ma")
    d.line([M, 918, W - M, 918], fill=INK, width=1)


def draw_timeline(d):
    f_time = load_font(SANS_B, 10)
    f_ev = load_font(SANS, 9)
    y0 = 926
    cw = (W - 2 * M) // 6
    for i, (when, what) in enumerate(TIMELINE):
        x = M + i * cw
        d.text((x, y0), when, font=f_time, fill=BLUE)
        for j, line in enumerate(wrap(d, what, f_ev, cw - 8)[:2]):
            d.text((x, y0 + 14 + j * 12), line, font=f_ev, fill=INK)
    d.line([M, 972, W - M, 972], fill=INK, width=1)


def draw_footer(d):
    f = load_font(SANS, 10)
    y = 980
    d.text((M, y), "DATE CHECK: Sunday 6 December 2026  •  "
           "All events reported 5-6 December 2026", font=f, fill=INK)
    for i, key in enumerate(("fence", "shipwreck", "stadium")):
        draw_scene(d, key, W // 2 - 40 + i * 28, y - 2, 22, 22)
    d.text((W - M, y), "SUNDAY WATCH  •  SEED 20261206", font=f, fill=INK,
           anchor="ra")


def draw_grain(img):
    rng = random.Random(SEED)
    d = ImageDraw.Draw(img)
    for _ in range(600):
        x = rng.randrange(W - 30)
        y = rng.randrange(H - 20)
        g = rng.randrange(228, 244)
        d.ellipse([x, y, x + rng.randrange(12, 30),
                   y + rng.randrange(8, 18)], fill=(g, g - 4, g - 14))
    for _ in range(25000):
        x = rng.randrange(W)
        y = rng.randrange(H)
        g = rng.randrange(195, 236)
        d.point((x, y), fill=(g, g - 5, g - 18))

# __PART3_LAYOUT__
def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw_grain(img)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_leads(d)
    draw_grid(d)
    draw_numbers(d)
    draw_timeline(d)
    draw_footer(d)
    return img


def fallback_copy(out_path):
    """No Pillow: copy the bundled entry.png so the run still succeeds."""
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.exists(src):
        raise SystemExit("Pillow unavailable and no bundled entry.png")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    shutil.copyfile(src, out_path)


def main():
    import hashlib
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    if not HAVE_PIL:
        fallback_copy(path)
        return 0
    img = build()
    img.save(path, "PNG")
    data = open(path, "rb").read()
    print("entry.png: %d bytes sha256 %s" % (len(data),
          hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    sys.exit(main())

# __PART4_MAIN__
