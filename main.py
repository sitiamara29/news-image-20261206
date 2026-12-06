#!/usr/bin/env python3
import os
import struct
import zlib
import math

# Dimensions (render at 2400x1256, downsample 2x to 1200x628 for anti-aliasing)
W_HI = 2400
H_HI = 1256
W = 1200
H = 628

# Color palette (RGB tuples, 0-255)
BG_DARK = (15, 18, 24)
PANEL_BG = (24, 30, 42)
PANEL_BORDER = (45, 55, 75)
TEXT_LIGHT = (235, 240, 248)
TEXT_MUTED = (140, 155, 175)

# Accent colors
ACCENT_RED = (230, 70, 70)
ACCENT_GOLD = (240, 180, 50)
ACCENT_BLUE = (60, 140, 240)
ACCENT_GREEN = (50, 200, 120)

# Minimal 5x7 bitmap font dictionary
FONT_5X7 = {
    'A': [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    'B': [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    'C': [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    'D': [0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E],
    'E': [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    'F': [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    'G': [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0E],
    'H': [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    'I': [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    'J': [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    'K': [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    'L': [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    'M': [0x11, 0x1B, 0x15, 0x11, 0x11, 0x11, 0x11],
    'N': [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    'O': [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    'P': [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    'Q': [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    'R': [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    'S': [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    'T': [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    'U': [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    'V': [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    'W': [0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11],
    'X': [0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11],
    'Y': [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    'Z': [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    'a': [0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F],
    'b': [0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E],
    'c': [0x00, 0x00, 0x0E, 0x10, 0x10, 0x11, 0x0E],
    'd': [0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F],
    'e': [0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E],
    'f': [0x06, 0x09, 0x08, 0x1C, 0x08, 0x08, 0x08],
    'g': [0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E],
    'h': [0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11],
    'i': [0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E],
    'j': [0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C],
    'k': [0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12],
    'l': [0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    'm': [0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15],
    'n': [0x00, 0x00, 0x16, 0x19, 0x11, 0x11, 0x11],
    'o': [0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E],
    'p': [0x00, 0x00, 0x1E, 0x11, 0x1E, 0x10, 0x10],
    'q': [0x00, 0x00, 0x0F, 0x11, 0x0F, 0x01, 0x01],
    'r': [0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10],
    's': [0x00, 0x00, 0x0E, 0x10, 0x0E, 0x01, 0x1E],
    't': [0x08, 0x08, 0x1C, 0x08, 0x08, 0x09, 0x06],
    'u': [0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D],
    'v': [0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04],
    'w': [0x00, 0x00, 0x11, 0x11, 0x15, 0x15, 0x0A],
    'x': [0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11],
    'y': [0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E],
    'z': [0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F],
    '0': [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    '1': [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    '2': [0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F],
    '3': [0x1F, 0x01, 0x02, 0x06, 0x01, 0x11, 0x0E],
    '4': [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    '5': [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    '6': [0x0E, 0x10, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    '7': [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    '8': [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    '9': [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x01, 0x0E],
    '.': [0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C],
    ',': [0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C, 0x04],
    ':': [0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00],
    '-': [0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00],
    '/': [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x00],
    '%': [0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x03],
    '$': [0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04],
    '\'': [0x04, 0x04, 0x02, 0x00, 0x00, 0x00, 0x00],
    ' ': [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
}

def create_canvas(w, h):
    return [c for _ in range(w * h) for c in BG_DARK]

def set_pixel(canvas, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        idx = (y * w + x) * 3
        canvas[idx] = color[0]
        canvas[idx+1] = color[1]
        canvas[idx+2] = color[2]

def draw_rect(canvas, w, h, x1, y1, x2, y2, color):
    x_min = max(0, min(x1, x2))
    x_max = min(w - 1, max(x1, x2))
    y_min = max(0, min(y1, y2))
    y_max = min(h - 1, max(y1, y2))
    r, g, b = color
    for y in range(y_min, y_max + 1):
        row_offset = y * w * 3
        for x in range(x_min, x_max + 1):
            idx = row_offset + x * 3
            canvas[idx] = r
            canvas[idx+1] = g
            canvas[idx+2] = b

def draw_rect_outline(canvas, w, h, x1, y1, x2, y2, color):
    draw_rect(canvas, w, h, x1, y1, x2, y1, color)
    draw_rect(canvas, w, h, x1, y2, x2, y2, color)
    draw_rect(canvas, w, h, x1, y1, x1, y2, color)
    draw_rect(canvas, w, h, x2, y1, x2, y2, color)

def draw_line(canvas, w, h, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        set_pixel(canvas, w, h, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy

def draw_circle_filled(canvas, w, h, cx, cy, r, color):
    r2 = r * r
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx)**2 + (y - cy)**2 <= r2:
                set_pixel(canvas, w, h, x, y, color)

def draw_char(canvas, w, h, x, y, char, color, scale=1):
    glyph = FONT_5X7.get(char, FONT_5X7['A'])
    for row_idx, row_byte in enumerate(glyph):
        for col_idx in range(5):
            if (row_byte >> (4 - col_idx)) & 1:
                for sy in range(scale):
                    for sx in range(scale):
                        px = x + col_idx * scale + sx
                        py = y + row_idx * scale + sy
                        set_pixel(canvas, w, h, px, py, color)

def draw_text(canvas, w, h, x, y, text, color, scale=1):
    cx = x
    char_w = 6 * scale
    for char in text:
        if char == '\n':
            cx = x
            y += 8 * scale
            continue
        draw_char(canvas, w, h, cx, y, char, color, scale)
        cx += char_w

# --- Vector Drawing Helpers ---

def draw_jet(canvas, w, h, cx, cy, scale=1, crashed=False):
    col = ACCENT_RED if crashed else ACCENT_BLUE
    draw_rect(canvas, w, h, cx - 20*scale, cy - 4*scale, cx + 20*scale, cy + 4*scale, col)
    for i in range(12*scale):
        draw_line(canvas, w, h, cx + 20*scale, cy - 4*scale + int(i*4/12), cx + 32*scale, cy, col)
    for i in range(15*scale):
        draw_line(canvas, w, h, cx - 5*scale, cy, cx - 15*scale - i, cy - 25*scale, col)
        draw_line(canvas, w, h, cx - 5*scale, cy, cx - 15*scale - i, cy + 25*scale, col)
    if crashed:
        draw_circle_filled(canvas, w, h, cx - 25*scale, cy, 10*scale, ACCENT_GOLD)
        draw_circle_filled(canvas, w, h, cx - 35*scale, cy - 8*scale, 6*scale, (200, 80, 40))

def draw_bitcoin_chart(canvas, w, h, x1, y1, x2, y2):
    draw_rect(canvas, w, h, x1, y1, x2, y2, PANEL_BG)
    for gy in range(y1 + 15, y2, 25):
        draw_line(canvas, w, h, x1 + 10, gy, x2 - 10, gy, PANEL_BORDER)
    pts = [
        (x1 + 15, y1 + 20),
        (x1 + 55, y1 + 25),
        (x1 + 95, y1 + 15),
        (x1 + 135, y1 + 40),
        (x1 + 175, y2 - 20),
        (x1 + 215, y2 - 10)
    ]
    for i in range(len(pts) - 1):
        draw_line(canvas, w, h, pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], ACCENT_RED)
        draw_line(canvas, w, h, pts[i][0], pts[i][1]+1, pts[i+1][0], pts[i+1][1]+1, ACCENT_RED)
    for pt in pts:
        draw_circle_filled(canvas, w, h, pt[0], pt[1], 4, ACCENT_RED)

def draw_shield_cyber(canvas, w, h, cx, cy, scale=1):
    draw_rect(canvas, w, h, cx - 18*scale, cy - 22*scale, cx + 18*scale, cy + 22*scale, (40, 50, 70))
    draw_line(canvas, w, h, cx - 22*scale, cy - 26*scale, cx + 22*scale, cy + 26*scale, ACCENT_RED)
    draw_line(canvas, w, h, cx - 22*scale, cy - 25*scale, cx + 22*scale, cy + 27*scale, ACCENT_RED)
    draw_rect(canvas, w, h, cx - 4*scale, cy - 12*scale, cx + 4*scale, cy + 12*scale, TEXT_LIGHT)
    draw_rect(canvas, w, h, cx - 12*scale, cy - 4*scale, cx + 12*scale, cy + 4*scale, TEXT_LIGHT)

def draw_podium(canvas, w, h, cx, cy, scale=1):
    draw_rect(canvas, w, h, cx - 20*scale, cy - 8*scale, cx + 20*scale, cy + 30*scale, (50, 65, 90))
    draw_rect_outline(canvas, w, h, cx - 20*scale, cy - 8*scale, cx + 20*scale, cy + 30*scale, ACCENT_GOLD)
    draw_circle_filled(canvas, w, h, cx, cy + 10*scale, 6*scale, ACCENT_GOLD)

def draw_protest_banner(canvas, w, h, cx, cy, scale=1):
    draw_line(canvas, w, h, cx - 30*scale, cy - 22*scale, cx - 30*scale, cy + 25*scale, TEXT_MUTED)
    draw_line(canvas, w, h, cx + 30*scale, cy - 22*scale, cx + 30*scale, cy + 25*scale, TEXT_MUTED)
    draw_rect(canvas, w, h, cx - 30*scale, cy - 18*scale, cx + 30*scale, cy + 2*scale, ACCENT_RED)
    draw_text(canvas, w, h, cx - 24*scale, cy - 10*scale, "JUSTICE", TEXT_LIGHT, scale=1)

def draw_gavel(canvas, w, h, cx, cy, scale=1):
    draw_rect(canvas, w, h, cx - 18*scale, cy - 3*scale, cx + 18*scale, cy + 3*scale, ACCENT_GOLD)
    draw_rect(canvas, w, h, cx - 5*scale, cy - 15*scale, cx + 5*scale, cy + 15*scale, (180, 140, 80))
    draw_rect(canvas, w, h, cx - 25*scale, cy + 12*scale, cx + 25*scale, cy + 20*scale, (120, 90, 50))

def draw_building(canvas, w, h, cx, cy, scale=1):
    draw_rect(canvas, w, h, cx - 25*scale, cy - 18*scale, cx + 25*scale, cy + 25*scale, (60, 70, 90))
    for px in [-15, -5, 5, 15]:
        draw_rect(canvas, w, h, (cx + px*scale) - 2*scale, cy - 8*scale, (cx + px*scale) + 2*scale, cy + 20*scale, TEXT_LIGHT)

def draw_trophy(canvas, w, h, cx, cy, scale=1):
    draw_circle_filled(canvas, w, h, cx, cy - 10*scale, 10*scale, ACCENT_GOLD)
    draw_rect(canvas, w, h, cx - 3*scale, cy, cx + 3*scale, cy + 15*scale, ACCENT_GOLD)
    draw_rect(canvas, w, h, cx - 12*scale, cy + 15*scale, cx + 12*scale, cy + 22*scale, (100, 100, 100))

# --- Main Rendering Function ---

def render():
    canvas = create_canvas(W_HI, H_HI)
    s = 2

    # 1. Top Header Banner
    draw_rect(canvas, W_HI, H_HI, 0, 0, W_HI, 110 * s, (20, 25, 35))
    draw_line(canvas, W_HI, H_HI, 0, 110 * s, W_HI, 110 * s, ACCENT_GOLD)
    
    draw_text(canvas, W_HI, H_HI, 40 * s, 25 * s, "WORLD NEWS CHRONICLE", ACCENT_GOLD, scale=3)
    draw_text(canvas, W_HI, H_HI, 40 * s, 68 * s, "DECEMBER 6, 2026 -- SPECIAL EDITION: GLOBAL SECURITY, MARKETS & JUSTICE", TEXT_MUTED, scale=1)

    # 2. Grid Layout for 8 Stories (2 rows x 4 columns)
    panels = [
        # Row 0
        {
            "x1": 30, "y1": 135, "x2": 300, "y2": 375,
            "title": "F-16 JET GOES DOWN",
            "sub": ["Fighter jet crashes near Iran border;", "heightened Middle East tensions", "spark emergency security talks."],
            "draw": lambda cx, cy: draw_jet(canvas, W_HI, H_HI, cx, cy, scale=2, crashed=True)
        },
        {
            "x1": 315, "y1": 135, "x2": 585, "y2": 375,
            "title": "TRUMP AT REAGAN FORUM",
            "sub": ["Defends foreign-policy legacy at", "Reagan National Defense Forum,", "addressing global alliances."],
            "draw": lambda cx, cy: draw_podium(canvas, W_HI, H_HI, cx, cy, scale=2)
        },
        {
            "x1": 600, "y1": 135, "x2": 870, "y2": 375,
            "title": "NYC SUBWAY PROTESTS",
            "sub": ["Thousands protest in Manhattan", "following tragic death of Chinese", "immigrant Jie Cai Liang."],
            "draw": lambda cx, cy: draw_protest_banner(canvas, W_HI, H_HI, cx, cy, scale=2)
        },
        {
            "x1": 885, "y1": 135, "x2": 1170, "y2": 375,
            "title": "FORT HOOD EXECUTION",
            "sub": ["Gunman executed by firing squad,", "first US military execution in", "decades under federal order."],
            "draw": lambda cx, cy: draw_gavel(canvas, W_HI, H_HI, cx, cy, scale=2)
        },
        # Row 1
        {
            "x1": 30, "y1": 395, "x2": 300, "y2": 605,
            "title": "NVIDIA CAPITOL GRILLING",
            "sub": ["Jensen Huang faces accounting probe", "and intense congressional scrutiny", "on Capitol Hill."],
            "draw": lambda cx, cy: draw_building(canvas, W_HI, H_HI, cx, cy, scale=1)
        },
        {
            "x1": 315, "y1": 395, "x2": 585, "y2": 605,
            "title": "BITCOIN CRASHES ~11%",
            "sub": ["Crypto plunges to ~$44,000 amid", "security overhaul and massive", "leveraged liquidations."],
            "draw": lambda cx, cy: draw_bitcoin_chart(canvas, W_HI, H_HI, (315+20)*s, (395+50)*s, (585-20)*s, (395+125)*s)
        },
        {
            "x1": 600, "y1": 395, "x2": 870, "y2": 605,
            "title": "HOSPITAL CYBERATTACKS",
            "sub": ["Malicious cyberattacks paralyze", "patient data networks from major", "drugmakers to IVF clinics."],
            "draw": lambda cx, cy: draw_shield_cyber(canvas, W_HI, H_HI, cx, cy, scale=1)
        },
        {
            "x1": 885, "y1": 395, "x2": 1170, "y2": 605,
            "title": "COLLEGE FOOTBALL FINALS",
            "sub": ["Georgia clinches SEC championship;", "Wake Forest stuns Miami in", "dramatic ACC upset."],
            "draw": lambda cx, cy: draw_trophy(canvas, W_HI, H_HI, cx, cy, scale=1)
        }
    ]

    for p in panels:
        x1 = p["x1"] * s
        y1 = p["y1"] * s
        x2 = p["x2"] * s
        y2 = p["y2"] * s

        # Panel background and border
        draw_rect(canvas, W_HI, H_HI, x1, y1, x2, y2, PANEL_BG)
        draw_rect_outline(canvas, W_HI, H_HI, x1, y1, x2, y2, PANEL_BORDER)

        # Panel Title
        draw_rect(canvas, W_HI, H_HI, x1, y1, x2, y1 + 32 * s, (32, 40, 56))
        draw_text(canvas, W_HI, H_HI, x1 + 10 * s, y1 + 8 * s, p["title"], TEXT_LIGHT, scale=2)

        # Draw vector illustration
        center_x = (x1 + x2) // 2
        center_y = y1 + 95 * s if (y2 - y1) > 200 * s else y1 + 85 * s
        p["draw"](center_x, center_y)

        # Subtitles / Captions
        sub_y = y2 - 62 * s if (y2 - y1) > 200 * s else y2 - 54 * s
        for line in p["sub"]:
            draw_text(canvas, W_HI, H_HI, x1 + 12 * s, sub_y, line, TEXT_MUTED, scale=1)
            sub_y += 18 * s

    # Footer note
    draw_text(canvas, W_HI, H_HI, 40 * s, H_HI - 22, "MAKE.FUN COMPETITION NEWS-IMAGE-20261206 -- VERIFIED GLOBAL EVENTS", (100, 115, 135), scale=1)

    # Downsample 2x (box filter averaging)
    out_canvas = bytearray(W * H * 3)
    for y in range(H):
        row_offset = y * W * 3
        hy = y * 2
        hy_w_hi = hy * W_HI * 3
        hy1_w_hi = (hy + 1) * W_HI * 3
        for x in range(W):
            hx = x * 2
            idx00 = hy_w_hi + hx * 3
            idx01 = hy_w_hi + (hx + 1) * 3
            idx10 = hy1_w_hi + hx * 3
            idx11 = hy1_w_hi + (hx + 1) * 3

            r = (canvas[idx00] + canvas[idx01] + canvas[idx10] + canvas[idx11]) >> 2
            g = (canvas[idx00+1] + canvas[idx01+1] + canvas[idx10+1] + canvas[idx11+1]) >> 2
            b = (canvas[idx00+2] + canvas[idx01+2] + canvas[idx10+2] + canvas[idx11+2]) >> 2

            out_idx = row_offset + x * 3
            out_canvas[out_idx] = r
            out_canvas[out_idx+1] = g
            out_canvas[out_idx+2] = b

    return out_canvas

def write_png(filename, width, height, rgb_data):
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw_data = bytearray()
    row_size = width * 3
    for y in range(height):
        raw_data.append(0)
        raw_data.extend(rgb_data[y * row_size : (y + 1) * row_size])

    compressed = zlib.compress(bytes(raw_data), level=6)

    png = bytearray(b'\x89PNG\r\n\x1a\n')
    png.extend(chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)))
    png.extend(chunk(b'IDAT', compressed))
    png.extend(chunk(b'IEND', b''))

    with open(filename, 'wb') as f:
        f.write(png)

if __name__ == '__main__':
    print("Rendering 6 December 2026 world news image...")
    rgb = render()
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR') or os.path.dirname(os.path.abspath(__file__))
    os.makedirs(outdir, exist_ok=True)
    write_png(os.path.join(outdir, "news-image.png"), W, H, rgb)
    print("Successfully generated news-image.png (1200x628)")
