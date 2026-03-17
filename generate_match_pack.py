"""
VTFC Match Pack Generator v2
Professional match-day PDF packs for Verwood Town FC
Usage: python generate_match_pack.py
"""

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm, cm
from reportlab.lib.colors import HexColor, white, black, Color
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import math
import os

# ============================================================
# MATCH CONFIG - EDIT THIS SECTION FOR EACH MATCH
# ============================================================
MATCH_CONFIG = {
    "opponent": "HAMWORTHY REC RESERVES",
    "date": "TUESDAY 25TH MARCH 2026",
    "venue": "THE MEYSON PROPERTIES STADIUM",
    "home_away": "AWAY",
    "kickoff": "7:45PM",
    "arrive": "6:45PM",
    "surface": "GRASS",
    "kit": "WHITE (AWAY)",
    "attire": "TRACKSUIT, CLUB COAT",
    "captain": 6,
}

STARTING_XI = {
    1: ("RYAN KNIBBS", "GK"),
    2: ("MORGAN COLARELLI", "RB"),
    3: ("SAM DANVERS", "LB"),
    4: ("MATT POPE", "RCB"),
    5: ("HARRISON MARSH", "LCB"),
    6: ("TAYLOR EDWARDS", "CDM"),
    7: ("DAVE KERR", "RCM"),
    8: ("JACK KNOTT", "CAM"),
    9: ("GEORGE LANE", "ST"),
    10: ("SERGIU CRACIUN", "ST"),
    11: ("MAX NORRIS", "LCM"),
}

SUBS = {
    12: ("PAUL ANDREWS", "GK"),
    14: ("LEVI MIDDLEWICK", "RB"),
    15: ("CALLUM BEST", "LB/LW"),
    16: ("OLI BARTLETT", "CDM"),
    17: ("HARRY BENHAM", "CAM"),
    18: ("JORDAN FOUND", "LCB"),
    19: ("PAUL IORDACHE", "CF"),
    20: ("OLLY DARK", "RW"),
    21: ("MUSTAPHA AGHEBA", "RB"),
    22: ("TONY AGWAGAH", "#10"),
}

OBJECTIVES_IP = [
    "Play THROUGH, AROUND or OVER their press — recognise early.",
    "CHANGE THE POINT OF ATTACK quickly to exploit the diamond width.",
    "RUN BEYOND with second striker — channel runs to get in behind.",
    "TRANSITION FAST — first pass forward within 3 seconds of regain.",
    "Create END PRODUCT — shots, corners, cutbacks. Not just possession.",
]

OBJECTIVES_OOP = [
    "PRESS AGGRESSIVELY TOGETHER — #8 support sprint when ball goes wide.",
    "TRACK RUNNERS through midfield — don't let their CMs arrive late.",
    "Win FIRST CONTACTS and be proactive on second balls.",
    "RESET LINE after every clearance — step out 5-10 yards together.",
    "STOP THE CROSS EARLY — ball-side #8 sprint support is non-negotiable.",
]

MUST_DOS = [
    "COMPOSURE & CONFIDENCE ON THE BALL",
    "BE BRIGHT AT RESTARTS",
    "POSITIVE SUPPORT THROUGHOUT — BENCH INCLUDED",
    "PRESS TOGETHER, RECOVER TOGETHER",
    "EFFORT IS NON-NEGOTIABLE",
    "STANDARDS PROTECT THE TEAM",
]

# ============================================================
# COLOURS
# ============================================================
VTFC_RED = HexColor("#CC0000")
VTFC_DARK_RED = HexColor("#8B0000")
VTFC_DARK = HexColor("#1a1a1a")
VTFC_GREY = HexColor("#2d2d2d")
VTFC_MID_GREY = HexColor("#3a3a3a")
VTFC_WHITE = white
VTFC_GOLD = HexColor("#C9A84C")
PITCH_GREEN = HexColor("#2E7D32")
PITCH_DARK = HexColor("#1B5E20")
PITCH_LINE = HexColor("#FFFFFFCC")
PLAYER_RED = HexColor("#CC0000")
PLAYER_BLUE = HexColor("#1565C0")
PLAYER_YELLOW = HexColor("#F9A825")

PAGE_W, PAGE_H = landscape(A4)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FOOTBALL_DIR = os.path.dirname(os.path.dirname(SCRIPT_DIR))
BADGE_PATH = os.path.join(FOOTBALL_DIR, "vtfc_badge_rgba.png")
BADGE_RGB_PATH = os.path.join(FOOTBALL_DIR, "vtfc_badge_rgb.jpg")

TOTAL_PAGES = 12
current_page = [0]


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def draw_badge(c, x, y, w, h):
    """Draw the VTFC badge. Tries RGBA first, falls back to RGB."""
    for path in [BADGE_PATH, BADGE_RGB_PATH]:
        try:
            img = ImageReader(path)
            c.drawImage(img, x, y, w, h, preserveAspectRatio=True, mask='auto')
            return True
        except:
            continue
    return False


def draw_page_chrome(c, title="", page_num=None):
    """Draw consistent header bar and footer on every inner page."""
    # Dark background
    c.setFillColor(VTFC_DARK)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

    # Top header bar
    c.setFillColor(VTFC_DARK_RED)
    c.rect(0, PAGE_H - 48, PAGE_W, 48, fill=1, stroke=0)

    # Red accent line below header
    c.setFillColor(VTFC_RED)
    c.rect(0, PAGE_H - 50, PAGE_W, 2, fill=1, stroke=0)

    # Small badge in header
    draw_badge(c, 12, PAGE_H - 44, 30, 36)

    # Title in header
    if title:
        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica-Bold", 18)
        c.drawString(52, PAGE_H - 35, title)

    # Footer bar
    c.setFillColor(VTFC_GREY)
    c.rect(0, 0, PAGE_W, 22, fill=1, stroke=0)

    # Footer text
    c.setFillColor(VTFC_GOLD)
    c.setFont("Helvetica-Bold", 7)
    footer = "COMMITMENT  •  WORK RATE  •  ACCOUNTABILITY"
    c.drawString(15, 7, footer)

    # Opponent + page number
    c.setFillColor(HexColor("#888888"))
    c.setFont("Helvetica", 7)
    if page_num:
        right_text = f"VTFC vs {MATCH_CONFIG['opponent']}  |  {MATCH_CONFIG['date']}  |  Page {page_num}/{TOTAL_PAGES}"
    else:
        right_text = f"VTFC vs {MATCH_CONFIG['opponent']}  |  {MATCH_CONFIG['date']}"
    tw = c.stringWidth(right_text, "Helvetica", 7)
    c.drawString(PAGE_W - tw - 15, 7, right_text)


def draw_pitch_full(c, x, y, w, h):
    """Draw a full football pitch with gradient-style two-tone green."""
    # Two-tone pitch
    c.setFillColor(PITCH_GREEN)
    c.roundRect(x, y, w, h, 6, fill=1, stroke=0)

    # Alternating stripes for depth
    stripe_h = h / 10
    c.setFillColor(PITCH_DARK)
    for i in range(0, 10, 2):
        c.rect(x, y + i * stripe_h, w, stripe_h, fill=1, stroke=0)

    c.setStrokeColor(PITCH_LINE)
    c.setLineWidth(1.2)

    m = 8
    px, py = x + m, y + m
    pw, ph = w - 2 * m, h - 2 * m

    # Outer boundary
    c.rect(px, py, pw, ph, fill=0, stroke=1)

    # Centre line + circle
    c.line(px, py + ph / 2, px + pw, py + ph / 2)
    c.circle(px + pw / 2, py + ph / 2, ph * 0.08, fill=0, stroke=1)
    c.setFillColor(PITCH_LINE)
    c.circle(px + pw / 2, py + ph / 2, 2, fill=1, stroke=0)

    # Penalty areas
    pa_w, pa_h = pw * 0.44, ph * 0.15
    c.rect(px + (pw - pa_w) / 2, py, pa_w, pa_h, fill=0, stroke=1)
    c.rect(px + (pw - pa_w) / 2, py + ph - pa_h, pa_w, pa_h, fill=0, stroke=1)

    # Goal areas
    ga_w, ga_h = pw * 0.2, ph * 0.055
    c.rect(px + (pw - ga_w) / 2, py, ga_w, ga_h, fill=0, stroke=1)
    c.rect(px + (pw - ga_w) / 2, py + ph - ga_h, ga_w, ga_h, fill=0, stroke=1)

    # Goals
    goal_w = pw * 0.1
    c.setStrokeColor(VTFC_GOLD)
    c.setLineWidth(2)
    c.rect(px + (pw - goal_w) / 2, py - 5, goal_w, 5, fill=0, stroke=1)
    c.rect(px + (pw - goal_w) / 2, py + ph, goal_w, 5, fill=0, stroke=1)
    c.setStrokeColor(PITCH_LINE)
    c.setLineWidth(1.2)

    # Penalty spots
    c.setFillColor(PITCH_LINE)
    c.circle(px + pw / 2, py + pa_h * 0.72, 1.5, fill=1, stroke=0)
    c.circle(px + pw / 2, py + ph - pa_h * 0.72, 1.5, fill=1, stroke=0)

    # Corner arcs
    r = 10
    c.arc(px - r, py - r, px + r, py + r, 0, 90)
    c.arc(px + pw - r, py - r, px + pw + r, py + r, 90, 90)
    c.arc(px - r, py + ph - r, px + r, py + ph + r, 270, 90)
    c.arc(px + pw - r, py + ph - r, px + pw + r, py + ph + r, 180, 90)

    return px, py, pw, ph


def draw_half_pitch(c, x, y, w, h):
    """Draw a half-pitch (attacking end at top) with striped green."""
    c.setFillColor(PITCH_GREEN)
    c.roundRect(x, y, w, h, 6, fill=1, stroke=0)

    stripe_h = h / 6
    c.setFillColor(PITCH_DARK)
    for i in range(0, 6, 2):
        sy = y + i * stripe_h
        c.rect(x, sy, w, stripe_h, fill=1, stroke=0)

    c.setStrokeColor(PITCH_LINE)
    c.setLineWidth(1.2)

    m = 6
    px, py = x + m, y + m
    pw, ph = w - 2 * m, h - 2 * m

    c.rect(px, py, pw, ph, fill=0, stroke=1)

    # Halfway line at bottom
    c.line(px, py, px + pw, py)

    # Penalty area (top)
    pa_w, pa_h = pw * 0.48, ph * 0.25
    c.rect(px + (pw - pa_w) / 2, py + ph - pa_h, pa_w, pa_h, fill=0, stroke=1)

    # Goal area (top)
    ga_w, ga_h = pw * 0.22, ph * 0.09
    c.rect(px + (pw - ga_w) / 2, py + ph - ga_h, ga_w, ga_h, fill=0, stroke=1)

    # Goal
    goal_w = pw * 0.12
    c.setStrokeColor(VTFC_GOLD)
    c.setLineWidth(2.5)
    c.rect(px + (pw - goal_w) / 2, py + ph, goal_w, 6, fill=0, stroke=1)
    c.setStrokeColor(PITCH_LINE)
    c.setLineWidth(1.2)

    # Penalty spot
    c.setFillColor(PITCH_LINE)
    c.circle(px + pw / 2, py + ph - pa_h * 0.6, 1.5, fill=1, stroke=0)

    # Penalty arc
    c.arc(px + pw / 2 - 30, py + ph - pa_h - 25, px + pw / 2 + 30, py + ph - pa_h + 5, 200, 140)

    # Corner arcs at top
    r = 10
    c.arc(px - r, py + ph - r, px + r, py + ph + r, 270, 90)
    c.arc(px + pw - r, py + ph - r, px + pw + r, py + ph + r, 180, 90)

    return px, py, pw, ph


def draw_player(c, x, y, number, name="", color=PLAYER_RED, size=13):
    """Draw player marker with name label that doesn't clip."""
    # Shadow
    c.setFillColor(HexColor("#00000066"))
    c.circle(x + 1.5, y - 1.5, size, fill=1, stroke=0)

    # Circle
    c.setFillColor(color)
    c.setStrokeColor(white)
    c.setLineWidth(1.5)
    c.circle(x, y, size, fill=1, stroke=1)

    # Number
    c.setFillColor(white)
    font_size = size * 0.85 if number < 10 else size * 0.7
    c.setFont("Helvetica-Bold", font_size)
    ns = str(number)
    tw = c.stringWidth(ns, "Helvetica-Bold", font_size)
    c.drawString(x - tw / 2, y - font_size * 0.35, ns)

    # Name label below (with background pill)
    if name:
        surname = name.split()[-1] if " " in name else name
        # Truncate long names
        if len(surname) > 9:
            surname = surname[:8] + "."
        c.setFont("Helvetica-Bold", 6.5)
        tw = c.stringWidth(surname, "Helvetica-Bold", 6.5)
        label_x = x - tw / 2 - 3
        label_y = y - size - 12
        label_w = tw + 6
        label_h = 10

        # Dark pill background
        c.setFillColor(HexColor("#000000BB"))
        c.roundRect(label_x, label_y, label_w, label_h, 3, fill=1, stroke=0)

        # Text
        c.setFillColor(white)
        c.drawString(x - tw / 2, label_y + 2.5, surname)


def draw_arrow(c, x1, y1, x2, y2, color=VTFC_GOLD, width=1.5, dashed=False):
    """Draw an arrow with optional dashing."""
    c.setStrokeColor(color)
    c.setLineWidth(width)
    if dashed:
        c.setDash(5, 3)
    else:
        c.setDash()
    c.line(x1, y1, x2, y2)

    angle = math.atan2(y2 - y1, x2 - x1)
    al = 7
    c.setFillColor(color)
    p = c.beginPath()
    p.moveTo(x2, y2)
    p.lineTo(x2 - al * math.cos(angle - 0.35), y2 - al * math.sin(angle - 0.35))
    p.lineTo(x2 - al * math.cos(angle + 0.35), y2 - al * math.sin(angle + 0.35))
    p.close()
    c.drawPath(p, fill=1, stroke=0)
    c.setDash()


def draw_curved_arrow(c, x1, y1, x2, y2, color=VTFC_GOLD, width=1.5):
    """Draw a curved dashed arrow (for delivery arcs)."""
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.setDash(4, 3)

    # Simple bezier curve
    cx = (x1 + x2) / 2 + (y2 - y1) * 0.3
    cy = (y1 + y2) / 2 - (x2 - x1) * 0.3

    p = c.beginPath()
    p.moveTo(x1, y1)
    p.curveTo(cx, cy, cx, cy, x2, y2)
    c.drawPath(p, fill=0, stroke=1)
    c.setDash()

    # Arrowhead
    angle = math.atan2(y2 - cy, x2 - cx)
    al = 7
    c.setFillColor(color)
    p = c.beginPath()
    p.moveTo(x2, y2)
    p.lineTo(x2 - al * math.cos(angle - 0.35), y2 - al * math.sin(angle - 0.35))
    p.lineTo(x2 - al * math.cos(angle + 0.35), y2 - al * math.sin(angle + 0.35))
    p.close()
    c.drawPath(p, fill=1, stroke=0)


def draw_text_block(c, x, y, instructions, max_width=250):
    """Draw a list of (text, color, bold) tuples. Returns final y."""
    for item in instructions:
        if len(item) == 2:
            text, color = item
            bold = color in (VTFC_GOLD, VTFC_RED, VTFC_DARK_RED)
        else:
            text, color, bold = item

        if not text:
            y -= 8
            continue

        c.setFillColor(color)
        font = "Helvetica-Bold" if bold else "Helvetica"
        c.setFont(font, 10)
        c.drawString(x, y, text)
        y -= 15
    return y


# ============================================================
# PAGE BUILDERS
# ============================================================

def page_cover(c):
    """Page 1: Cover"""
    c.setFillColor(VTFC_DARK)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

    # Top red bar
    c.setFillColor(VTFC_RED)
    c.rect(0, PAGE_H - 6, PAGE_W, 6, fill=1, stroke=0)
    # Bottom red bar
    c.rect(0, 0, PAGE_W, 6, fill=1, stroke=0)

    # Diagonal red accent stripe (subtle)
    c.setFillColor(HexColor("#CC000015"))
    p = c.beginPath()
    p.moveTo(PAGE_W * 0.6, 0)
    p.lineTo(PAGE_W, 0)
    p.lineTo(PAGE_W, PAGE_H)
    p.lineTo(PAGE_W * 0.4, PAGE_H)
    p.close()
    c.drawPath(p, fill=1, stroke=0)

    # Badge - centred, large
    badge_h = 120
    badge_w = 98
    badge_x = PAGE_W / 2 - badge_w / 2
    badge_y = PAGE_H - 180
    draw_badge(c, badge_x, badge_y, badge_w, badge_h)

    # Title
    y = badge_y - 30
    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica-Bold", 14)
    vtfc_label = "VERWOOD TOWN FC"
    tw = c.stringWidth(vtfc_label, "Helvetica-Bold", 14)
    c.drawString(PAGE_W / 2 - tw / 2, y, vtfc_label)

    y -= 35
    c.setFont("Helvetica-Bold", 28)
    vs_text = f"vs {MATCH_CONFIG['opponent']}"
    tw = c.stringWidth(vs_text, "Helvetica-Bold", 28)
    if tw > PAGE_W - 100:
        c.setFont("Helvetica-Bold", 22)
        tw = c.stringWidth(vs_text, "Helvetica-Bold", 22)
    c.drawString(PAGE_W / 2 - tw / 2, y, vs_text)

    # Away/Home tag
    y -= 30
    tag = MATCH_CONFIG['home_away']
    c.setFont("Helvetica-Bold", 13)
    tw = c.stringWidth(tag, "Helvetica-Bold", 13)
    tag_w = tw + 24
    tag_x = PAGE_W / 2 - tag_w / 2
    c.setFillColor(VTFC_RED)
    c.roundRect(tag_x, y - 5, tag_w, 24, 4, fill=1, stroke=0)
    c.setFillColor(VTFC_WHITE)
    c.drawString(PAGE_W / 2 - tw / 2, y, tag)

    # Match details box
    y -= 55
    box_w = 460
    box_h = 140
    box_x = PAGE_W / 2 - box_w / 2

    c.setFillColor(VTFC_GREY)
    c.setStrokeColor(VTFC_RED)
    c.setLineWidth(1.5)
    c.roundRect(box_x, y - box_h + 15, box_w, box_h, 8, fill=1, stroke=1)

    details = [
        ("VENUE", MATCH_CONFIG['venue']),
        ("DATE", MATCH_CONFIG['date']),
        ("ARRIVE", f"{MATCH_CONFIG['arrive']}  |  KICK OFF: {MATCH_CONFIG['kickoff']}"),
        ("SURFACE", f"{MATCH_CONFIG['surface']}  |  KIT: {MATCH_CONFIG['kit']}"),
        ("ATTIRE", MATCH_CONFIG['attire']),
    ]

    dy = y - 8
    for label, value in details:
        c.setFillColor(VTFC_GOLD)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(box_x + 20, dy, label + ":")
        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica", 12)
        c.drawString(box_x + 90, dy, value)
        dy -= 24

    # Bottom pillars
    c.setFillColor(VTFC_GOLD)
    c.setFont("Helvetica-Bold", 12)
    msg = "COMMITMENT   •   WORK RATE   •   ACCOUNTABILITY"
    tw = c.stringWidth(msg, "Helvetica-Bold", 12)
    c.drawString(PAGE_W / 2 - tw / 2, 25, msg)


def page_lineup(c):
    """Page 2: Line-up"""
    draw_page_chrome(c, "LINE-UP  —  4-1-2-1-2 DIAMOND", 2)

    # Pitch (left)
    pitch_x, pitch_y = 25, 30
    pitch_w = PAGE_W * 0.54
    pitch_h = PAGE_H - 90
    px, py, pw, ph = draw_pitch_full(c, pitch_x, pitch_y, pitch_w, pitch_h)

    # 4-1-2-1-2 positions (attacking upward)
    positions = {
        1: (0.5, 0.06),
        2: (0.82, 0.22),
        4: (0.62, 0.18),
        5: (0.38, 0.18),
        3: (0.18, 0.22),
        6: (0.5, 0.37),
        7: (0.72, 0.50),
        11: (0.28, 0.50),
        8: (0.5, 0.63),
        9: (0.58, 0.79),
        10: (0.42, 0.79),
    }

    for num, (fx, fy) in positions.items():
        name, pos = STARTING_XI[num]
        display = name + " (C)" if num == MATCH_CONFIG["captain"] else name
        draw_player(c, px + pw * fx, py + ph * fy, num, display, PLAYER_RED)

    # Squad list (right panel)
    lx = pitch_x + pitch_w + 20
    ly = PAGE_H - 80
    panel_w = PAGE_W - lx - 15

    # Starting XI header
    c.setFillColor(VTFC_RED)
    c.roundRect(lx, ly, panel_w, 26, 4, fill=1, stroke=0)
    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(lx + 10, ly + 7, "STARTING XI")

    y = ly - 20
    for num in sorted(STARTING_XI.keys()):
        name, pos = STARTING_XI[num]
        cap = " (C)" if num == MATCH_CONFIG["captain"] else ""

        # Number pill
        c.setFillColor(PLAYER_RED)
        c.circle(lx + 14, y + 4, 10, fill=1, stroke=0)
        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica-Bold", 8)
        ns = str(num)
        ntw = c.stringWidth(ns, "Helvetica-Bold", 8)
        c.drawString(lx + 14 - ntw / 2, y + 1, ns)

        # Name
        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica", 11)
        c.drawString(lx + 30, y, f"{name}{cap}")

        # Position tag
        c.setFillColor(VTFC_GOLD)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(lx + panel_w - 35, y, pos)

        y -= 21

    # Subs header
    y -= 10
    c.setFillColor(VTFC_GREY)
    c.setStrokeColor(VTFC_GOLD)
    c.setLineWidth(1)
    c.roundRect(lx, y, panel_w, 24, 4, fill=1, stroke=1)
    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(lx + 10, y + 6, "SUBSTITUTES")

    y -= 18
    for num in sorted(SUBS.keys()):
        name, pos = SUBS[num]

        c.setFillColor(PLAYER_BLUE)
        c.circle(lx + 14, y + 3, 8, fill=1, stroke=0)
        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica-Bold", 7)
        ns = str(num)
        ntw = c.stringWidth(ns, "Helvetica-Bold", 7)
        c.drawString(lx + 14 - ntw / 2, y + 0.5, ns)

        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica", 9.5)
        c.drawString(lx + 28, y, name)

        c.setFillColor(VTFC_GOLD)
        c.setFont("Helvetica-Bold", 7)
        c.drawString(lx + panel_w - 35, y, pos)

        y -= 17


def page_playing_out(c):
    """Page 3: Playing out shape"""
    draw_page_chrome(c, "PLAYING OUT SHAPE  —  BUILD-UP OPTIONS", 3)

    pitch_x, pitch_y = 25, 30
    pitch_w = PAGE_W * 0.50
    pitch_h = PAGE_H - 90
    px, py, pw, ph = draw_pitch_full(c, pitch_x, pitch_y, pitch_w, pitch_h)

    # Build-up 3-2 shape
    build_pos = {
        1: (0.5, 0.06), 4: (0.62, 0.18), 5: (0.38, 0.18),
        3: (0.20, 0.16), 2: (0.85, 0.35), 6: (0.42, 0.32),
        11: (0.28, 0.45), 7: (0.72, 0.52), 8: (0.50, 0.58),
        9: (0.58, 0.78), 10: (0.42, 0.78),
    }

    for num, (fx, fy) in build_pos.items():
        name = STARTING_XI[num][0]
        draw_player(c, px + pw * fx, py + ph * fy, num, name, PLAYER_RED)

    # Passing arrows from GK
    gk_x, gk_y = px + pw * 0.5, py + ph * 0.06
    draw_arrow(c, gk_x - 5, gk_y + 14, px + pw * 0.40, py + ph * 0.16, VTFC_GOLD, 1.2)
    draw_arrow(c, gk_x + 5, gk_y + 14, px + pw * 0.60, py + ph * 0.16, VTFC_GOLD, 1.2)

    # Instructions panel
    panel_x = pitch_x + pitch_w + 20
    y = PAGE_H - 80

    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(panel_x, y, "BUILD-OUT: 3-2 SHAPE")

    y -= 8
    # Thin red line under title
    c.setStrokeColor(VTFC_RED)
    c.setLineWidth(2)
    c.line(panel_x, y, panel_x + 200, y)

    y -= 22
    options = [
        ("OPTION 1 — \"PLAY\" (Short)", [
            "When they press 2 (or passive 3)",
            "GK → CB → other CB → WB/FB → #10/ST → forward",
            "\"One bounce pass, then go.\"",
        ]),
        ("OPTION 2 — \"BOUNCE\" (Mid)", [
            "When they press 3 (2+1) & lock #6",
            "GK → CB → #10 (bounce) → diagonal/channel",
            "\"Beat first wave once — attack space.\"",
        ]),
        ("OPTION 3 — \"DIRECT\" (Long)", [
            "When they press 4 / trap the side",
            "GK long into channel → compete → knockdown",
            "\"Go direct, win the next one, play.\"",
        ]),
    ]

    for title, lines in options:
        c.setFillColor(VTFC_GOLD)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(panel_x, y, title)
        y -= 15
        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica", 9)
        for line in lines:
            c.drawString(panel_x + 5, y, line)
            y -= 12
        y -= 10

    # Non-negotiables
    c.setFillColor(VTFC_RED)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(panel_x, y, "NON-NEGOTIABLES:")
    y -= 16
    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica", 9)
    for line in [
        "• No risky square passes inside our box",
        "• First contact + second ball = OURS",
        "• If we go long: press the landing zone",
        "• LB drops to form 3 — RB pushes high",
        "• COMMUNICATE ROTATIONS",
    ]:
        c.drawString(panel_x, y, line)
        y -= 13


def page_objectives(c):
    """Page 4: Match objectives — better space usage."""
    draw_page_chrome(c, "MATCH OBJECTIVES", 4)

    mid_x = PAGE_W / 2
    box_margin = 25
    box_gap = 15
    box_w = (PAGE_W - 2 * box_margin - box_gap) / 2
    box_y = 30
    box_h = PAGE_H - 100

    # IN POSSESSION (left)
    bx = box_margin
    c.setFillColor(VTFC_GREY)
    c.roundRect(bx, box_y, box_w, box_h, 8, fill=1, stroke=0)

    # Header
    c.setFillColor(VTFC_RED)
    c.roundRect(bx, box_y + box_h - 38, box_w, 38, 8, fill=1, stroke=0)
    c.rect(bx, box_y + box_h - 38, box_w, 20, fill=1, stroke=0)
    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(bx + 18, box_y + box_h - 28, "IN POSSESSION")

    y = box_y + box_h - 60
    c.setFont("Helvetica", 12)
    for i, obj in enumerate(OBJECTIVES_IP):
        # Number bullet
        c.setFillColor(VTFC_GOLD)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(bx + 15, y, f"{i+1}.")

        # Wrap text
        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica", 11.5)
        words = obj.split()
        line = ""
        lx = bx + 38
        max_w = box_w - 55
        for word in words:
            test = line + " " + word if line else word
            if c.stringWidth(test, "Helvetica", 11.5) > max_w:
                c.drawString(lx, y, line)
                y -= 16
                line = word
            else:
                line = test
        if line:
            c.drawString(lx, y, line)
        y -= 32

    # OUT OF POSSESSION (right)
    bx2 = box_margin + box_w + box_gap
    c.setFillColor(VTFC_GREY)
    c.roundRect(bx2, box_y, box_w, box_h, 8, fill=1, stroke=0)

    c.setFillColor(PLAYER_BLUE)
    c.roundRect(bx2, box_y + box_h - 38, box_w, 38, 8, fill=1, stroke=0)
    c.rect(bx2, box_y + box_h - 38, box_w, 20, fill=1, stroke=0)
    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(bx2 + 18, box_y + box_h - 28, "OUT OF POSSESSION")

    y = box_y + box_h - 60
    for i, obj in enumerate(OBJECTIVES_OOP):
        c.setFillColor(VTFC_GOLD)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(bx2 + 15, y, f"{i+1}.")

        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica", 11.5)
        words = obj.split()
        line = ""
        lx = bx2 + 38
        max_w = box_w - 55
        for word in words:
            test = line + " " + word if line else word
            if c.stringWidth(test, "Helvetica", 11.5) > max_w:
                c.drawString(lx, y, line)
                y -= 16
                line = word
            else:
                line = test
        if line:
            c.drawString(lx, y, line)
        y -= 32


def page_roles(c):
    """Page 5: Set piece roles & responsibilities."""
    draw_page_chrome(c, "SET PIECE  —  ROLES & RESPONSIBILITIES", 5)

    mid_x = PAGE_W / 2
    margin = 25

    # ATTACKING (left panel)
    panel_w = mid_x - margin - 8
    panel_h = 250
    panel_y = PAGE_H - 85 - panel_h

    c.setFillColor(VTFC_DARK_RED)
    c.roundRect(margin, panel_y, panel_w, panel_h, 8, fill=1, stroke=0)

    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(margin + 15, panel_y + panel_h - 25, "ATTACKING SET PIECES")

    y = panel_y + panel_h - 50
    roles_atk = [
        ("DELIVERY:", "#7 or #11 depending on side"),
        ("SCREENS:", "#9, #10, #5 depending on routine"),
        ("EDGE OF BOX:", "#8 — EVERY TIME"),
        ("SECURITY:", "#6 & #3"),
        ("COUNTER THREAT:", "#9 or #11 depending on routine"),
        ("", ""),
        ("PENALTIES:", "#9 GEORGE LANE"),
        ("DIRECT FK:", "#8 JACK KNOTT"),
    ]

    for label, val in roles_atk:
        if not label:
            y -= 8
            continue
        c.setFillColor(VTFC_GOLD)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(margin + 15, y, label)
        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica", 10)
        c.drawString(margin + 140, y, val)
        y -= 20

    # DEFENDING (right panel)
    rx = mid_x + 8
    c.setFillColor(PLAYER_BLUE)
    c.roundRect(rx, panel_y, panel_w, panel_h, 8, fill=1, stroke=0)

    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(rx + 15, panel_y + panel_h - 25, "DEFENSIVE SET PIECES")

    y = panel_y + panel_h - 50
    roles_def = [
        ("NEAR POST:", "#4 first contact, #3 cover"),
        ("BACK POST:", "#5 attack ball, #2 cover"),
        ("GK PROTECT:", "#8 — knockdowns"),
        ("BLOCK CORNER:", "#7 + immediate counter"),
        ("BLOCK RUNNERS:", "#6 & #10"),
        ("COUNTER:", "#9 — STAY HIGH"),
        ("GK:", "#1 commands the box"),
    ]

    for label, val in roles_def:
        c.setFillColor(VTFC_GOLD)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(rx + 15, y, label)
        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica", 10)
        c.drawString(rx + 140, y, val)
        y -= 20

    # SIGNAL PLAYBOOK (bottom)
    sig_y = panel_y - 20
    sig_h = 105
    sig_y_start = sig_y - sig_h

    c.setFillColor(VTFC_MID_GREY)
    c.setStrokeColor(VTFC_GOLD)
    c.setLineWidth(1)
    c.roundRect(margin, sig_y_start, PAGE_W - 2 * margin, sig_h, 8, fill=1, stroke=1)

    c.setFillColor(VTFC_GOLD)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(margin + 15, sig_y_start + sig_h - 22, "CORNER SIGNAL PLAYBOOK")

    signals = [
        ("ALPHA", "1 ARM UP", "Near post attack — in-swinger", VTFC_RED),
        ("BETA", "2 ARMS UP", "Far post overload — in-swinger", VTFC_RED),
        ("CHARLIE", "BALL BOUNCED", "Short corner combo — in-swinger", VTFC_RED),
        ("DELTA", "2 ARMS LOW", "The train — staggered far post runs", VTFC_RED),
    ]

    y = sig_y_start + sig_h - 42
    for name, signal, desc, col in signals:
        c.setFillColor(col)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(margin + 25, y, name)
        c.setFillColor(VTFC_GOLD)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(margin + 110, y, signal)
        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica", 10)
        c.drawString(margin + 250, y, desc)
        y -= 17


def _corner_page(c, title, signal_text, page_num, positions, instructions, arrows_func=None):
    """Generic corner set piece page builder."""
    draw_page_chrome(c, title, page_num)

    # Signal in header
    c.setFillColor(VTFC_GOLD)
    c.setFont("Helvetica-Bold", 10)
    tw = c.stringWidth(signal_text, "Helvetica-Bold", 10)
    c.drawString(PAGE_W - tw - 20, PAGE_H - 35, signal_text)

    # Half pitch — use full available height
    hp_x, hp_y = 20, 28
    hp_w = PAGE_W * 0.52
    hp_h = PAGE_H - 82
    px, py, pw, ph = draw_half_pitch(c, hp_x, hp_y, hp_w, hp_h)

    # Draw players
    for num, (fx, fy) in positions.items():
        name = STARTING_XI[num][0] if num in STARTING_XI else ""
        # Security players in blue
        is_security = num in [6, 3] if num != 1 else False
        color = PLAYER_BLUE if is_security else PLAYER_RED
        player_x = px + pw * fx
        player_y = py + ph * fy
        draw_player(c, player_x, player_y, num, name, color, size=12)

    # Draw movement arrows
    if arrows_func:
        arrows_func(c, px, py, pw, ph, positions)

    # Instructions panel
    panel_x = hp_x + hp_w + 18
    y = PAGE_H - 80
    draw_text_block(c, panel_x, y, instructions)


def page_corner_alpha(c):
    """Corner Alpha: Near Post Attack"""
    positions = {
        7: (0.95, 0.95), 9: (0.45, 0.82), 4: (0.35, 0.88),
        5: (0.50, 0.72), 2: (0.70, 0.78), 11: (0.75, 0.68),
        8: (0.50, 0.50), 6: (0.35, 0.32), 3: (0.65, 0.32),
        10: (0.55, 0.60),
    }

    def arrows(c, px, py, pw, ph, pos):
        p = lambda n: (px + pw * pos[n][0], py + ph * pos[n][1])
        draw_arrow(c, *p(4), px + pw * 0.38, py + ph * 0.95)
        draw_arrow(c, *p(5), px + pw * 0.55, py + ph * 0.85)
        draw_arrow(c, *p(9), px + pw * 0.42, py + ph * 0.90, VTFC_GOLD, 1.5, True)
        draw_curved_arrow(c, *p(7), px + pw * 0.40, py + ph * 0.92)

    instructions = [
        ("ALPHA — NEAR POST ATTACK", VTFC_GOLD),
        ("", None), ("RED = TARGET MEN", VTFC_RED),
        ("", None),
        ("#9 blocks goalkeeper", VTFC_WHITE),
        ("#4 attacks near post", VTFC_WHITE),
        ("#5 curved run across 6-yard box", VTFC_WHITE),
        ("#2 / #11 far-post zone", VTFC_WHITE),
        ("#8 edge of box for rebounds", VTFC_WHITE),
        ("#6 & #3 security", VTFC_WHITE),
        ("", None), ("DELIVERY:", VTFC_GOLD),
        ("In-swinger to near post zone", VTFC_WHITE),
        ("", None), ("KEY POINTS:", VTFC_GOLD),
        ("• #9 screens GK movement", VTFC_WHITE),
        ("• #4 attacks ball — don't wait", VTFC_WHITE),
        ("• #5 curved run for knockdowns", VTFC_WHITE),
        ("• #8 reacts to any rebounds", VTFC_WHITE),
        ("• #7 & #11 swap if other side", VTFC_WHITE),
        ("", None),
        ("ALWAYS A GOOD FOUL", VTFC_RED),
        ("NO COUNTER ATTACK", VTFC_RED),
    ]

    _corner_page(c, "CORNER FOR — ALPHA: NEAR POST ATTACK",
                 "SIGNAL: 1 ARM UP  •  IN-SWINGER", 6, positions, instructions, arrows)


def page_corner_beta(c):
    """Corner Beta: The Overload"""
    positions = {
        7: (0.95, 0.95), 10: (0.65, 0.80), 2: (0.70, 0.72),
        9: (0.60, 0.72), 5: (0.35, 0.85), 4: (0.55, 0.58),
        8: (0.50, 0.45), 11: (0.15, 0.70), 6: (0.35, 0.32),
        3: (0.65, 0.32),
    }

    def arrows(c, px, py, pw, ph, pos):
        p = lambda n: (px + pw * pos[n][0], py + ph * pos[n][1])
        draw_arrow(c, *p(2), px + pw * 0.55, py + ph * 0.88)
        draw_arrow(c, *p(4), px + pw * 0.70, py + ph * 0.85)
        draw_arrow(c, *p(10), px + pw * 0.60, py + ph * 0.90, VTFC_GOLD, 1.5, True)
        draw_curved_arrow(c, *p(7), px + pw * 0.62, py + ph * 0.88)

    instructions = [
        ("BETA — THE OVERLOAD", VTFC_GOLD),
        ("", None),
        ("#10 / #2 / #9 far-post cluster", VTFC_WHITE),
        ("#10 blocks #4's marker", VTFC_WHITE),
        ("#2 runs across 6-yard box", VTFC_WHITE),
        ("#5 near-post blocker/knockdowns", VTFC_WHITE),
        ("#4 late back-post run", VTFC_WHITE),
        ("#8 edge of box", VTFC_WHITE),
        ("#11 short corner / 2nd phase", VTFC_WHITE),
        ("#6 & #3 counter-attack security", VTFC_WHITE),
        ("", None), ("MOVEMENT:", VTFC_GOLD),
        ("• Far post cluster: staggered runs", VTFC_WHITE),
        ("• Near post blocker screens GK", VTFC_WHITE),
        ("• #8 ready for rebounds", VTFC_WHITE),
        ("• Short corner provides variation", VTFC_WHITE),
        ("", None),
        ("ALWAYS A GOOD FOUL", VTFC_RED),
        ("NO COUNTER ATTACK", VTFC_RED),
    ]

    _corner_page(c, "CORNER FOR — BETA: THE OVERLOAD",
                 "SIGNAL: 2 ARMS UP  •  IN-SWINGER", 7, positions, instructions, arrows)


def page_corner_charlie(c):
    """Corner Charlie: Short"""
    positions = {
        7: (0.95, 0.95), 9: (0.85, 0.85), 10: (0.45, 0.82),
        5: (0.50, 0.72), 8: (0.35, 0.88), 11: (0.40, 0.60),
        4: (0.70, 0.72), 2: (0.65, 0.60), 6: (0.35, 0.32),
        3: (0.65, 0.32),
    }

    def arrows(c, px, py, pw, ph, pos):
        p = lambda n: (px + pw * pos[n][0], py + ph * pos[n][1])
        draw_arrow(c, *p(7), px + pw * 0.87, py + ph * 0.87, VTFC_GOLD, 1.5)
        draw_arrow(c, px + pw * 0.87, py + ph * 0.87, px + pw * 0.70, py + ph * 0.95, VTFC_GOLD, 1.5)
        draw_arrow(c, *p(5), px + pw * 0.65, py + ph * 0.85, VTFC_GOLD, 1.5, True)
        draw_arrow(c, *p(8), px + pw * 0.38, py + ph * 0.95, VTFC_GOLD, 1.5)

    instructions = [
        ("CHARLIE — SHORT", VTFC_GOLD),
        ("", None),
        ("#7 + #9 short combination", VTFC_WHITE),
        ("#7 delivers back post after combo", VTFC_WHITE),
        ("#10 / #5 screen on goalkeeper", VTFC_WHITE),
        ("#8 front-post run", VTFC_WHITE),
        ("#11 at penalty spot", VTFC_WHITE),
        ("#4 / #2 far-post attackers", VTFC_WHITE),
        ("#5 curved run to back post", VTFC_WHITE),
        ("#6 & #3 security", VTFC_WHITE),
        ("", None), ("MOVEMENT:", VTFC_GOLD),
        ("• #9 runs from back for short combo", VTFC_WHITE),
        ("• #7 plays then delivers back post", VTFC_WHITE),
        ("• #8 attacks front post zone", VTFC_WHITE),
        ("• #5 joins #2 & #4 at back post", VTFC_WHITE),
        ("", None),
        ("ALWAYS A GOOD FOUL", VTFC_RED),
        ("NO COUNTER ATTACK", VTFC_RED),
    ]

    _corner_page(c, "CORNER FOR — CHARLIE: SHORT",
                 "SIGNAL: BALL BOUNCED  •  IN-SWINGER", 8, positions, instructions, arrows)


def page_corner_delta(c):
    """Corner Delta: The Train"""
    positions = {
        7: (0.95, 0.95), 10: (0.62, 0.58), 5: (0.58, 0.53),
        9: (0.54, 0.48), 4: (0.66, 0.63), 6: (0.38, 0.82),
        8: (0.50, 0.38), 11: (0.15, 0.68), 2: (0.65, 0.28),
        3: (0.35, 0.28),
    }

    def arrows(c, px, py, pw, ph, pos):
        p = lambda n: (px + pw * pos[n][0], py + ph * pos[n][1])
        draw_arrow(c, *p(10), px + pw * 0.70, py + ph * 0.85)
        draw_arrow(c, *p(4), px + pw * 0.72, py + ph * 0.88)
        draw_arrow(c, *p(9), px + pw * 0.42, py + ph * 0.88)
        draw_arrow(c, *p(5), px + pw * 0.45, py + ph * 0.85)
        draw_curved_arrow(c, *p(7), px + pw * 0.55, py + ph * 0.90)

    instructions = [
        ("DELTA — THE TRAIN", VTFC_GOLD),
        ("", None),
        ("#10 / #5 / #9 / #4 far-post train", VTFC_WHITE),
        ("#10 & #4 back-post runs", VTFC_WHITE),
        ("#9 & #5 front-post runs", VTFC_WHITE),
        ("#6 near-post GK blocker/knockdowns", VTFC_WHITE),
        ("#8 edge of box", VTFC_WHITE),
        ("#11 short corner / 2nd phase", VTFC_WHITE),
        ("#2 & #3 counter-attack security", VTFC_WHITE),
        ("", None), ("MOVEMENT:", VTFC_GOLD),
        ("• Staggered runs from the cluster", VTFC_WHITE),
        ("• Near post blocker screens GK", VTFC_WHITE),
        ("• #8 ready for rebounds", VTFC_WHITE),
        ("• Short corner provides variation", VTFC_WHITE),
        ("", None),
        ("ALWAYS A GOOD FOUL", VTFC_RED),
        ("NO COUNTER ATTACK", VTFC_RED),
    ]

    _corner_page(c, "CORNER FOR — DELTA: THE TRAIN",
                 "SIGNAL: 2 ARMS LOW  •  IN-SWINGER", 9, positions, instructions, arrows)


def page_defending_corners(c):
    """Defending corners."""
    positions = {
        1: (0.50, 0.92), 4: (0.35, 0.82), 5: (0.65, 0.80),
        2: (0.75, 0.75), 3: (0.28, 0.78), 8: (0.48, 0.82),
        11: (0.42, 0.70), 7: (0.18, 0.88), 6: (0.55, 0.60),
        10: (0.45, 0.53), 9: (0.50, 0.38),
    }

    instructions = [
        ("DEFENDING CORNERS", VTFC_GOLD),
        ("", None), ("HYBRID ZONAL / MAN-TO-MAN:", VTFC_GOLD),
        ("", None),
        ("#4 near-post — first contact clearance", VTFC_WHITE),
        ("#3 near-post cover", VTFC_WHITE),
        ("#5 back-post — attack the ball", VTFC_WHITE),
        ("#2 back-post cover + second ball", VTFC_WHITE),
        ("#8 protect GK — deal with knockdowns", VTFC_WHITE),
        ("#11 first contact or knockdowns", VTFC_WHITE),
        ("#7 block corner + immediate counter", VTFC_WHITE),
        ("#6 / #10 block runners", VTFC_WHITE),
        ("#9 counter-attack outlet — STAY HIGH", VTFC_WHITE),
        ("#1 GK commands the box", VTFC_WHITE),
        ("", None), ("NON-NEGOTIABLES:", VTFC_RED),
        ("• ZONES — don't move until clear", VTFC_WHITE),
        ("• No shots from edge — block everything", VTFC_WHITE),
        ("• Nearest man releases to edge", VTFC_WHITE),
        ("• Win first contact — be aggressive", VTFC_WHITE),
        ("• Counter immediately on clearance", VTFC_WHITE),
    ]

    # Override security colouring: defending = all blue except #9 counter outlet
    def custom_draw(c, px, py, pw, ph, pos):
        pass  # No arrows needed for defensive setup

    _corner_page(c, "CORNER AGAINST — HYBRID ZONAL / MAN-TO-MAN",
                 "", 10, positions, instructions, custom_draw)

    # Recolour: on defending pages, override player colours
    # (Already handled by security check in _corner_page — #6 and #3 are blue)


def page_defending_fks(c):
    """Defending free kicks — split page."""
    draw_page_chrome(c, "FREE KICK AGAINST — WIDE & CENTRAL", 11)

    mid_x = PAGE_W / 2
    margin = 25
    box_w = (PAGE_W - 2 * margin - 15) / 2
    box_y = 30
    box_h = PAGE_H - 100

    # WIDE FK (left)
    c.setFillColor(VTFC_GREY)
    c.roundRect(margin, box_y, box_w, box_h, 8, fill=1, stroke=0)

    c.setFillColor(PLAYER_BLUE)
    c.roundRect(margin, box_y + box_h - 35, box_w, 35, 8, fill=1, stroke=0)
    c.rect(margin, box_y + box_h - 35, box_w, 18, fill=1, stroke=0)
    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(margin + 15, box_y + box_h - 27, "WIDE FREE KICK DEFENCE")

    y = box_y + box_h - 55
    items = [
        ("SETUP:", VTFC_GOLD), ("Wall covers just beyond near post", VTFC_WHITE),
        ("Line set at penalty spot", VTFC_WHITE), ("", None),
        ("POSITIONS:", VTFC_GOLD),
        ("#5 & #4 near post (height)", VTFC_WHITE),
        ("#7 & #10 far post", VTFC_WHITE),
        ("#2 reactive to outside ball & headers", VTFC_WHITE),
        ("#8 rebounds from wall & counter", VTFC_WHITE),
        ("", None), ("NOTE:", VTFC_GOLD),
        ("#2 & #3 switch roles on strong sides", VTFC_WHITE),
        ("Everyone else keeps same jobs", VTFC_WHITE),
        ("", None),
        ("Arms out — get distances right", VTFC_RED),
        ("High starting positions", VTFC_RED),
    ]
    for text, color in items:
        if not text:
            y -= 8
            continue
        c.setFillColor(color)
        f = "Helvetica-Bold" if color in (VTFC_GOLD, VTFC_RED) else "Helvetica"
        c.setFont(f, 10)
        c.drawString(margin + 15, y, text)
        y -= 16

    # DEEP WIDE FK (right)
    rx = margin + box_w + 15
    c.setFillColor(VTFC_GREY)
    c.roundRect(rx, box_y, box_w, box_h, 8, fill=1, stroke=0)

    c.setFillColor(PLAYER_BLUE)
    c.roundRect(rx, box_y + box_h - 35, box_w, 35, 8, fill=1, stroke=0)
    c.rect(rx, box_y + box_h - 35, box_w, 18, fill=1, stroke=0)
    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(rx + 15, box_y + box_h - 27, "DEEP WIDE FREE KICK DEFENCE")

    y = box_y + box_h - 55
    items = [
        ("SETUP:", VTFC_GOLD), ("Wall/blocker beyond near post", VTFC_WHITE),
        ("Line set at 18-yard box", VTFC_WHITE), ("", None),
        ("POSITIONS:", VTFC_GOLD),
        ("#8 on ball (1 man) — jumps out if 2", VTFC_WHITE),
        ("#11 jumps out if 2 on ball", VTFC_WHITE),
        ("All other players in the line", VTFC_WHITE),
        ("1-FOR-1 & 2-FOR-2 marking", VTFC_WHITE),
        ("", None),
        ("#7 set for 2nd phase ball", VTFC_WHITE),
        ("#9 & #10 stay high", VTFC_WHITE),
        ("#2 reactive to over-hit ball", VTFC_WHITE),
        ("", None),
        ("Wall ALWAYS jumps", VTFC_RED),
        ("Toes down — don't break", VTFC_RED),
    ]
    for text, color in items:
        if not text:
            y -= 8
            continue
        c.setFillColor(color)
        f = "Helvetica-Bold" if color in (VTFC_GOLD, VTFC_RED) else "Helvetica"
        c.setFont(f, 10)
        c.drawString(rx + 15, y, text)
        y -= 16


def page_must_dos(c):
    """Final page: Must do's."""
    c.setFillColor(VTFC_DARK)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

    # Subtle diagonal accent
    c.setFillColor(HexColor("#CC000010"))
    p = c.beginPath()
    p.moveTo(0, 0)
    p.lineTo(PAGE_W * 0.5, 0)
    p.lineTo(PAGE_W, PAGE_H)
    p.lineTo(PAGE_W * 0.5, PAGE_H)
    p.close()
    c.drawPath(p, fill=1, stroke=0)

    # Red banner
    banner_y = PAGE_H / 2 + 80
    c.setFillColor(VTFC_RED)
    c.rect(0, banner_y, PAGE_W, 70, fill=1, stroke=0)

    c.setFillColor(VTFC_WHITE)
    c.setFont("Helvetica-Bold", 38)
    title = "MUST DO'S"
    tw = c.stringWidth(title, "Helvetica-Bold", 38)
    c.drawString(PAGE_W / 2 - tw / 2, banner_y + 18, title)

    # Items with numbered bullets
    y = banner_y - 25
    for i, item in enumerate(MUST_DOS):
        # Gold number
        c.setFillColor(VTFC_GOLD)
        c.setFont("Helvetica-Bold", 16)
        num = f"{i+1}."
        ntw = c.stringWidth(num, "Helvetica-Bold", 16)
        c.drawString(PAGE_W / 2 - 230, y, num)

        # White text
        c.setFillColor(VTFC_WHITE)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(PAGE_W / 2 - 200, y, item)
        y -= 32

    # Badge at bottom
    draw_badge(c, PAGE_W / 2 - 35, 40, 70, 85)

    # Footer
    c.setFillColor(VTFC_GOLD)
    c.setFont("Helvetica-Bold", 11)
    msg = "COMMITMENT   •   WORK RATE   •   ACCOUNTABILITY"
    tw = c.stringWidth(msg, "Helvetica-Bold", 11)
    c.drawString(PAGE_W / 2 - tw / 2, 20, msg)

    # Page number
    c.setFillColor(HexColor("#888888"))
    c.setFont("Helvetica", 7)
    c.drawString(PAGE_W - 80, 8, f"Page {TOTAL_PAGES}/{TOTAL_PAGES}")


# ============================================================
# MAIN
# ============================================================
def generate_match_pack():
    opponent_short = MATCH_CONFIG["opponent"].replace(" ", "_")
    filename = f"VTFC_vs_{opponent_short}_Match_Pack.pdf"
    output_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(output_dir, filename)

    c = canvas.Canvas(filepath, pagesize=landscape(A4))
    c.setTitle(f"VTFC vs {MATCH_CONFIG['opponent']} - Match Pack")
    c.setAuthor("Verwood Town FC")
    c.setSubject("Match Day Pack")

    pages = [
        page_cover,
        page_lineup,
        page_playing_out,
        page_objectives,
        page_roles,
        page_corner_alpha,
        page_corner_beta,
        page_corner_charlie,
        page_corner_delta,
        page_defending_corners,
        page_defending_fks,
        page_must_dos,
    ]

    for i, page_func in enumerate(pages):
        page_func(c)
        if i < len(pages) - 1:
            c.showPage()

    c.save()
    print(f"\nMatch pack generated: {filepath}")
    print(f"Pages: {len(pages)}")
    return filepath


if __name__ == "__main__":
    generate_match_pack()
