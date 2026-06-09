"""
Aviation Video - Full Animation Suite v2
All features: color grading, grain, zoom punches, screen shake, flash cuts,
fact callouts, lower thirds, tooltips, timeline, comparison bars, flight map,
alert banners, Did You Know popups, retention hook, chapter teasers, outro CTA.

USAGE:
  pip install moviepy pillow numpy
  Edit VIDEO_IN and VIDEO_OUT below, then: python aviation_build_v2.py
"""

from moviepy import VideoFileClip, VideoClip, concatenate_videoclips
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os, math, random

# ── Paths ────────────────────────────────────────────────────────────────────
VIDEO_IN   = r'C:\Users\Acer\Downloads\source-video-final.mp4'   # <-- your source
VIDEO_OUT  = r'C:\Users\Acer\Desktop\aviation-polished-v2.mp4'   # <-- output
FONT_BLACK = 'BarlowCondensed-Black.ttf'   # download once, put next to this script
FONT_BOLD  = r'C:\Windows\Fonts\arialbd.ttf'
FONT_REG   = r'C:\Windows\Fonts\arial.ttf'

# ── Video constants ───────────────────────────────────────────────────────────
W, H  = 1280, 720
FPS   = 25

# ── Colors ────────────────────────────────────────────────────────────────────
GOLD       = (255, 179, 0)
CYAN       = (0, 210, 220)
WHITE      = (255, 255, 255)
BLACK      = (0, 0, 0)
DARK_NAVY  = (5, 8, 22)
RED        = (220, 40, 40)
ORANGE     = (255, 100, 0)
GREEN      = (40, 200, 100)

# ── Chapter map ───────────────────────────────────────────────────────────────
# (start_sec, number, title, color_mood)
# moods: 'warm' | 'cool' | 'red' | 'neutral' | 'tech' | 'dark'
CHAPTERS = [
    (0.0,   1, "Der Autopilot",               "warm"),
    (93.0,  2, "Start — Gefährlichste Phase",  "neutral"),
    (187.0, 3, "Autoland — CAT III ILS",       "cool"),
    (282.0, 4, "Air France 447 — Das Paradox", "red"),
    (377.0, 5, "Zukunft: Einpiloten-Cockpit",  "cool"),
    (476.0, 6, "KI im Cockpit",                "tech"),
    (563.0, 7, "Das Finale Geheimnis",         "dark"),
]

# ── Animated fact callouts (time, stat_text, label, duration) ─────────────────
FACT_CALLOUTS = [
    (10.0,  "99%",   "Autopilot-Anteil auf Langstrecke", 3.5),
    (62.0,  "1914",  "Erster Autopilot — Lawrence Sperry", 3.5),
    (200.0, "CAT III", "Blindlandung bei 0m Sicht möglich", 3.5),
    (295.0, "346",   "Todesopfer — Boeing 737 MAX", 3.5),
    (455.0, "155",   "Überlebende — Wunder auf dem Hudson", 3.5),
    (480.0, "2030",  "Geplantes Einpiloten-Cockpit", 3.5),
]

# ── Lower thirds (time, title_line, subtitle_line, duration) ──────────────────
LOWER_THIRDS = [
    (15.0,  "AUTOPILOT", "Übernimmt 99% aller Langstreckenflüge", 4.0),
    (97.0,  "V1-GESCHWINDIGKEIT", "Entscheidungspunkt — kein Abbruch mehr möglich", 4.0),
    (192.0, "CAT III ILS", "Präzisionslandung bei nahezu null Sichtweite", 4.0),
    (286.0, "AIR FRANCE 447", "Rio → Paris — 1. Juni 2009", 4.0),
    (381.0, "SINGLE-PILOT OPS", "Airbus & Boeing testen Einpiloten-Cockpits", 4.0),
    (480.0, "KI IM COCKPIT", "EASA prüft erste Regulierungen", 4.0),
    (567.0, "DAS FINALE GEHEIMNIS", "Was Piloten nie öffentlich sagen", 4.0),
]

# ── Zoom punch-ins (time, duration, zoom_factor) ─────────────────────────────
ZOOM_PUNCHES = [
    (10.5,  0.4, 1.08),
    (62.5,  0.4, 1.06),
    (97.5,  0.5, 1.10),
    (200.5, 0.4, 1.07),
    (295.5, 0.5, 1.12),
    (360.0, 0.4, 1.08),
    (455.5, 0.5, 1.10),
    (567.5, 0.4, 1.08),
]

# ── Screen shakes (time, duration, intensity) ─────────────────────────────────
SCREEN_SHAKES = [
    (119.5, 0.6, 8),
    (295.5, 0.8, 12),
    (360.5, 0.6, 8),
    (508.5, 0.5, 6),
]

# ── Flash cuts (time, color, duration) ───────────────────────────────────────
FLASH_CUTS = [
    (93.0,  WHITE, 0.15),
    (187.0, WHITE, 0.15),
    (282.0, (80, 0, 0), 0.2),
    (377.0, WHITE, 0.15),
    (476.0, (0, 20, 40), 0.2),
    (563.0, BLACK, 0.2),
]

# ── ACHTUNG vignette pulses (time) ────────────────────────────────────────────
ACHTUNG_TIMES = [119.0, 282.0, 359.0, 508.0, 568.0]

# ── Alert banners (time, text, color, duration) ───────────────────────────────
ALERT_BANNERS = [
    (120.0, "⚠  ACHTUNG: Nur 3% der Flugzeit fliegt der Mensch wirklich", RED,    5.0),
    (283.0, "⚠  ACHTUNG: Air France 447 — 228 Todesopfer",                RED,    5.0),
    (360.0, "⚠  ACHTUNG: Boeing 737 MAX MCAS — 346 Tote",                 RED,    5.0),
    (509.0, "⚠  ACHTUNG: KI kann in Notfällen nicht improvisieren",       ORANGE, 5.0),
]

# ── Did You Know popups (time, text, duration) ────────────────────────────────
DID_YOU_KNOW = [
    (130.0, "Wusstest du?\nDer Autopilot reagiert 100x\nschneller als ein Mensch.", 5.0),
    (255.0, "Wusstest du?\nCAT IIIc-Landung ist möglich\nbei 0 Meter Sichtweite.", 5.0),
    (395.0, "Wusstest du?\nJe mehr ein Pilot dem Autopiloten\nvertraut, desto langsamer reagiert er.", 5.0),
    (510.0, "Wusstest du?\nKI hat noch nie einen echten\nNotfall selbstständig gelöst.", 5.0),
]

# ── Retention hook at 30s ─────────────────────────────────────────────────────
RETENTION_HOOK_TIME = 28.0
RETENTION_HOOK_DUR  = 5.0
RETENTION_HOOK_TEXT = "Bleib bis zum Ende — Geheimnis #7\nschockiert selbst erfahrene Piloten"

# ── Chapter teasers — shown 5s before each chapter break ─────────────────────
CHAPTER_TEASERS = [
    (85.0,  "Als nächstes:", "Start — Gefährlichste Phase"),
    (179.0, "Als nächstes:", "Autoland — CAT III ILS"),
    (274.0, "Als nächstes:", "Air France 447 — Das Paradox"),
    (369.0, "Als nächstes:", "Zukunft: Einpiloten-Cockpit"),
    (468.0, "Als nächstes:", "KI im Cockpit"),
    (555.0, "Als nächstes:", "Das Finale Geheimnis"),
]

# ── Animated timeline shown at ~50s ──────────────────────────────────────────
TIMELINE_START = 50.0
TIMELINE_DUR   = 6.0
TIMELINE_YEARS = ["1914", "1947", "1970", "1990", "2009", "2024"]

# ── Airbus vs Boeing comparison bars at ~330s ─────────────────────────────────
COMPARISON_START = 328.0
COMPARISON_DUR   = 6.0

# ── Air France 447 flight map at ~290s ────────────────────────────────────────
FLIGHTMAP_START = 291.0
FLIGHTMAP_DUR   = 8.0

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def load_font(size):
    for path in [FONT_BLACK, FONT_BOLD, FONT_REG]:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    return ImageFont.load_default()

def ts(draw, text, font):
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[2] - bb[0], bb[3] - bb[1]

def ease_out(t):  return 1 - (1 - min(1, max(0, t))) ** 3
def ease_in(t):   return min(1, max(0, t)) ** 2
def pulse(t, f=1.5): return 0.5 + 0.5 * math.sin(2 * math.pi * f * t)
def clamp(v, lo=0.0, hi=1.0): return max(lo, min(hi, v))

def alpha_blend(base, overlay, alpha):
    a = clamp(alpha)
    return Image.blend(base, overlay, a)

def get_chapter(t):
    ch = CHAPTERS[0]
    for c in CHAPTERS:
        if t >= c[0]: ch = c
    return ch

# ─────────────────────────────────────────────────────────────────────────────
# VISUAL EFFECTS
# ─────────────────────────────────────────────────────────────────────────────

# Color grade LUTs per mood
COLOR_GRADES = {
    "warm":    (1.08, 0.95, 0.88),   # warm orange tint
    "cool":    (0.88, 0.95, 1.12),   # cold blue tint
    "red":     (1.15, 0.85, 0.82),   # danger red
    "neutral": (1.00, 1.00, 1.00),
    "tech":    (0.90, 1.00, 1.10),   # cyan-tech
    "dark":    (0.85, 0.85, 0.90),   # desaturated dark
}

def apply_color_grade(arr, mood):
    if mood == "neutral":
        return arr
    r, g, b = COLOR_GRADES.get(mood, (1, 1, 1))
    out = arr.astype(np.float32)
    out[:, :, 0] = np.clip(out[:, :, 0] * r, 0, 255)
    out[:, :, 1] = np.clip(out[:, :, 1] * g, 0, 255)
    out[:, :, 2] = np.clip(out[:, :, 2] * b, 0, 255)
    return out.astype(np.uint8)

def apply_grain(arr, intensity=18):
    noise = np.random.randint(-intensity, intensity, arr.shape, dtype=np.int16)
    out = arr.astype(np.int16) + noise
    return np.clip(out, 0, 255).astype(np.uint8)

def apply_vignette(arr, strength=0.55):
    rows, cols = arr.shape[:2]
    X = np.linspace(-1, 1, cols)
    Y = np.linspace(-1, 1, rows)
    xx, yy = np.meshgrid(X, Y)
    mask = 1.0 - strength * (xx**2 + yy**2)
    mask = np.clip(mask, 0, 1)[:, :, np.newaxis]
    return (arr * mask).astype(np.uint8)

def apply_zoom_punch(arr, zoom):
    if zoom <= 1.0:
        return arr
    img = Image.fromarray(arr)
    nw, nh = int(W / zoom), int(H / zoom)
    x0, y0 = (W - nw) // 2, (H - nh) // 2
    img = img.crop((x0, y0, x0 + nw, y0 + nh)).resize((W, H), Image.LANCZOS)
    return np.array(img)

def apply_screen_shake(arr, intensity):
    dx = random.randint(-intensity, intensity)
    dy = random.randint(-intensity, intensity)
    img = Image.fromarray(arr)
    shifted = Image.new('RGB', (W, H), (0, 0, 0))
    shifted.paste(img, (dx, dy))
    return np.array(shifted)

def apply_flash(arr, color, alpha):
    overlay = np.full_like(arr, color)
    return (arr * (1 - alpha) + overlay * alpha).astype(np.uint8)

# ─────────────────────────────────────────────────────────────────────────────
# OVERLAY DRAWERS
# ─────────────────────────────────────────────────────────────────────────────

def draw_progress_bar(draw, t, duration):
    progress = min(1.0, t / duration)
    bar_w = int(W * progress)
    draw.rectangle([(0, 0), (W, 5)], fill=(30, 30, 30))
    if bar_w > 0:
        draw.rectangle([(0, 0), (bar_w, 5)], fill=GOLD)
    if 0 < bar_w < W:
        draw.rectangle([(max(0, bar_w - 5), 0), (bar_w, 5)], fill=(255, 230, 100))

def draw_fact_callout(img, t_local, stat, label, total_dur):
    if t_local < 0 or t_local > total_dur:
        return img
    # Envelope
    if t_local < 0.3:
        alpha = ease_out(t_local / 0.3)
    elif t_local > total_dur - 0.4:
        alpha = ease_out((total_dur - t_local) / 0.4)
    else:
        alpha = 1.0

    # Scale animation on stat number
    scale_t = clamp(t_local / 0.4)
    scale = 0.4 + 0.6 * ease_out(scale_t)

    ov = img.copy()
    od = ImageDraw.Draw(ov)

    # Background pill
    pw, ph = 340, 120
    px, py = W - pw - 30, 30
    od.rounded_rectangle([(px, py), (px + pw, py + ph)], radius=16, fill=(8, 10, 28))
    od.rounded_rectangle([(px, py), (px + pw, py + ph)], radius=16, outline=GOLD, width=2)

    # Gold accent bar left
    od.rectangle([(px, py + 10), (px + 5, py + ph - 10)], fill=GOLD)

    # Stat number (big, scaled)
    sz = int(64 * scale)
    f_stat = load_font(sz)
    tw, th = ts(od, stat, f_stat)
    od.text((px + (pw - tw) // 2, py + 10), stat, font=f_stat, fill=GOLD)

    # Label text
    f_lbl = load_font(18)
    # wrap label if too long
    words = label.split()
    lines, line = [], ""
    for w in words:
        test = (line + " " + w).strip()
        if ts(od, test, f_lbl)[0] > pw - 20:
            lines.append(line); line = w
        else:
            line = test
    lines.append(line)
    ly = py + 10 + th + 6
    for ln in lines:
        lw, lh = ts(od, ln, f_lbl)
        od.text((px + (pw - lw) // 2, ly), ln, font=f_lbl, fill=(200, 200, 200))
        ly += lh + 2

    return alpha_blend(img, ov, alpha)

def draw_lower_third(img, t_local, title, subtitle, total_dur):
    if t_local < 0 or t_local > total_dur:
        return img
    SLIDE_IN = 0.35
    SLIDE_OUT = 0.35
    if t_local < SLIDE_IN:
        slide = ease_out(t_local / SLIDE_IN)
    elif t_local > total_dur - SLIDE_OUT:
        slide = ease_out((total_dur - t_local) / SLIDE_OUT)
    else:
        slide = 1.0

    bar_h = 72
    bar_y = H - 110
    bar_w = int(780 * slide)
    off_x = int((1 - slide) * -200)

    ov = img.copy()
    od = ImageDraw.Draw(ov)

    # Dark background strip
    od.rectangle([(off_x, bar_y), (off_x + bar_w, bar_y + bar_h)], fill=(6, 8, 22))
    # Gold left accent
    od.rectangle([(off_x, bar_y), (off_x + 6, bar_y + bar_h)], fill=GOLD)

    # Title
    f_t = load_font(30)
    od.text((off_x + 18, bar_y + 8), title, font=f_t, fill=GOLD)
    # Subtitle
    f_s = load_font(20)
    od.text((off_x + 18, bar_y + 42), subtitle, font=f_s, fill=(200, 200, 200))

    return alpha_blend(img, ov, slide)

def draw_tooltip_arrow(img, t_local, tx, ty, text, total_dur):
    """Arrow pointing to (tx,ty) with label"""
    if t_local < 0 or t_local > total_dur:
        return img
    alpha = ease_out(clamp(t_local / 0.4))
    if t_local > total_dur - 0.3:
        alpha *= ease_out((total_dur - t_local) / 0.3)

    ov = img.copy()
    od = ImageDraw.Draw(ov)
    # Arrow line
    ax, ay = tx + 60, ty - 30
    od.line([(tx, ty), (ax, ay)], fill=GOLD, width=2)
    od.ellipse([(tx - 5, ty - 5), (tx + 5, ty + 5)], fill=GOLD)
    # Label box
    f = load_font(20)
    tw, th = ts(od, text, f)
    od.rounded_rectangle([(ax, ay - 6), (ax + tw + 16, ay + th + 6)], radius=6, fill=(10, 12, 30))
    od.rounded_rectangle([(ax, ay - 6), (ax + tw + 16, ay + th + 6)], radius=6, outline=GOLD, width=1)
    od.text((ax + 8, ay), text, font=f, fill=WHITE)

    return alpha_blend(img, ov, alpha)

def draw_alert_banner(img, t_local, text, color, total_dur):
    if t_local < 0 or t_local > total_dur:
        return img
    SLIDE = 0.3
    if t_local < SLIDE:
        alpha = ease_out(t_local / SLIDE)
    elif t_local > total_dur - SLIDE:
        alpha = ease_out((total_dur - t_local) / SLIDE)
    else:
        alpha = 1.0

    ov = img.copy()
    od = ImageDraw.Draw(ov)
    bh = 46
    by = H - 55
    od.rectangle([(0, by), (W, by + bh)], fill=(10, 0, 0))
    # Animated color stripe
    stripe_w = int(W * clamp(t_local / 0.5))
    od.rectangle([(0, by), (stripe_w, by + 3)], fill=color)
    od.rectangle([(0, by + bh - 3), (stripe_w, by + bh)], fill=color)
    # Text
    f = load_font(24)
    tw, th = ts(od, text, f)
    od.text(((W - tw) // 2, by + (bh - th) // 2), text, font=f, fill=color)

    return alpha_blend(img, ov, alpha)

def draw_did_you_know(img, t_local, text, total_dur):
    if t_local < 0 or t_local > total_dur:
        return img
    if t_local < 0.4:
        alpha = ease_out(t_local / 0.4)
        slide = ease_out(t_local / 0.4)
    elif t_local > total_dur - 0.5:
        alpha = ease_out((total_dur - t_local) / 0.5)
        slide = 1.0
    else:
        alpha = slide = 1.0

    ov = img.copy()
    od = ImageDraw.Draw(ov)
    card_w, card_h = 480, 148
    cx = int(30 + (1 - slide) * -card_w)
    cy = H // 2 - card_h // 2

    # Card
    od.rounded_rectangle([(cx, cy), (cx + card_w, cy + card_h)], radius=14, fill=(6, 10, 28))
    od.rounded_rectangle([(cx, cy), (cx + card_w, cy + card_h)], radius=14, outline=CYAN, width=2)
    # Header badge
    f_badge = load_font(20)
    badge = "💡 WUSSTEST DU?"
    bw, bh = ts(od, badge, f_badge)
    od.rounded_rectangle([(cx + 14, cy + 12), (cx + bw + 28, cy + 12 + bh + 8)],
                          radius=6, fill=CYAN)
    od.text((cx + 21, cy + 16), badge, font=f_badge, fill=DARK_NAVY)
    # Body text
    f_body = load_font(22)
    lines = text.split('\n')
    ly = cy + 12 + bh + 18
    for line in lines:
        od.text((cx + 18, ly), line, font=f_body, fill=WHITE)
        _, lh = ts(od, line, f_body)
        ly += lh + 4

    return alpha_blend(img, ov, alpha)

def draw_retention_hook(img, t_local, text, total_dur):
    if t_local < 0 or t_local > total_dur:
        return img
    if t_local < 0.5:
        alpha = ease_out(t_local / 0.5)
    elif t_local > total_dur - 0.5:
        alpha = ease_out((total_dur - t_local) / 0.5)
    else:
        alpha = 1.0

    ov = img.copy()
    od = ImageDraw.Draw(ov)
    card_w, card_h = 600, 100
    cx = (W - card_w) // 2
    cy = 28

    od.rounded_rectangle([(cx, cy), (cx + card_w, cy + card_h)], radius=12, fill=(5, 8, 22))
    od.rounded_rectangle([(cx, cy), (cx + card_w, cy + card_h)], radius=12, outline=GOLD, width=2)

    f = load_font(26)
    lines = text.split('\n')
    ly = cy + (card_h - len(lines) * 30) // 2
    for line in lines:
        lw, lh = ts(od, line, f)
        od.text(((W - lw) // 2, ly), line, font=f, fill=GOLD)
        ly += lh + 4

    return alpha_blend(img, ov, alpha)

def draw_chapter_teaser(img, t_local, label, title, total_dur=5.0):
    if t_local < 0 or t_local > total_dur:
        return img
    if t_local < 0.4:
        alpha = ease_out(t_local / 0.4)
    elif t_local > total_dur - 0.4:
        alpha = ease_out((total_dur - t_local) / 0.4)
    else:
        alpha = 1.0

    ov = img.copy()
    od = ImageDraw.Draw(ov)
    card_w, card_h = 500, 80
    cx = W - card_w - 20
    cy = H - card_h - 20

    od.rounded_rectangle([(cx, cy), (cx + card_w, cy + card_h)], radius=10, fill=(6, 8, 22))
    od.rounded_rectangle([(cx, cy), (cx + card_w, cy + card_h)], radius=10, outline=(60, 60, 80), width=1)
    od.rectangle([(cx, cy), (cx + 5, cy + card_h)], fill=CYAN)

    f_lbl = load_font(18)
    f_title = load_font(26)
    od.text((cx + 16, cy + 8), label, font=f_lbl, fill=CYAN)
    od.text((cx + 16, cy + 34), title, font=f_title, fill=WHITE)

    return alpha_blend(img, ov, alpha)

def draw_animated_timeline(img, t_local, total_dur):
    if t_local < 0 or t_local > total_dur:
        return img

    progress = ease_out(clamp(t_local / (total_dur * 0.7)))
    if t_local < 0.4:
        alpha = ease_out(t_local / 0.4)
    elif t_local > total_dur - 0.5:
        alpha = ease_out((total_dur - t_local) / 0.5)
    else:
        alpha = 1.0

    ov = img.copy()
    od = ImageDraw.Draw(ov)
    # Dark background band
    band_y = H // 2 - 55
    od.rectangle([(0, band_y), (W, band_y + 110)], fill=(5, 7, 20))

    # Timeline line
    lx0, lx1 = 80, W - 80
    ly = band_y + 55
    line_end = int(lx0 + (lx1 - lx0) * progress)
    od.rectangle([(lx0, ly - 1), (line_end, ly + 1)], fill=(60, 60, 80))
    od.rectangle([(lx0, ly - 2), (lx0 + int((lx1 - lx0) * progress), ly + 2)], fill=GOLD)

    # Year markers
    n = len(TIMELINE_YEARS)
    f_yr = load_font(22)
    f_label = load_font(16)
    for i, year in enumerate(TIMELINE_YEARS):
        frac = i / (n - 1)
        if frac > progress:
            break
        mx = int(lx0 + (lx1 - lx0) * frac)
        od.ellipse([(mx - 6, ly - 6), (mx + 6, ly + 6)], fill=GOLD)
        yw, _ = ts(od, year, f_yr)
        od.text((mx - yw // 2, ly - 34), year, font=f_yr, fill=WHITE)
        if i == 0:
            od.text((mx - 20, ly + 14), "Sperry", font=f_label, fill=(150, 150, 150))
        elif i == len(TIMELINE_YEARS) - 1:
            od.text((mx - 30, ly + 14), "Heute", font=f_label, fill=(150, 150, 150))

    return alpha_blend(img, ov, alpha)

def draw_comparison_bars(img, t_local, total_dur):
    if t_local < 0 or t_local > total_dur:
        return img
    progress = ease_out(clamp(t_local / (total_dur * 0.6)))
    if t_local < 0.4:
        alpha = ease_out(t_local / 0.4)
    elif t_local > total_dur - 0.4:
        alpha = ease_out((total_dur - t_local) / 0.4)
    else:
        alpha = 1.0

    ov = img.copy()
    od = ImageDraw.Draw(ov)

    # Background
    od.rectangle([(0, H // 2 - 120), (W, H // 2 + 120)], fill=(5, 7, 20))

    # Title
    f_t = load_font(32)
    title = "AIRBUS  vs.  BOEING"
    tw, _ = ts(od, title, f_t)
    od.text(((W - tw) // 2, H // 2 - 110), title, font=f_t, fill=WHITE)

    bar_max_h = 100
    bar_w = 200
    items = [
        (W // 2 - 260, CYAN,   "AIRBUS",  0.85, "Fly-by-Wire\nmit Grenzen"),
        (W // 2 + 60,  ORANGE, "BOEING",  0.70, "Pilot hat\nletztes Wort"),
    ]
    for bx, col, brand, fill_frac, desc in items:
        bh = int(bar_max_h * fill_frac * progress)
        by_bot = H // 2 + 60
        # Bar
        od.rectangle([(bx, by_bot - bh), (bx + bar_w, by_bot)], fill=col)
        # Brand label
        f_b = load_font(26)
        bw, _ = ts(od, brand, f_b)
        od.text((bx + (bar_w - bw) // 2, by_bot + 6), brand, font=f_b, fill=col)
        # Description
        f_d = load_font(18)
        for i, ln in enumerate(desc.split('\n')):
            dw, dh = ts(od, ln, f_d)
            od.text((bx + (bar_w - dw) // 2, by_bot + 34 + i * 22), ln, font=f_d, fill=(180, 180, 180))

    return alpha_blend(img, ov, alpha)

def draw_flight_map(img, t_local, total_dur):
    """Simple animated Atlantic flight path — Air France 447"""
    if t_local < 0 or t_local > total_dur:
        return img
    progress = ease_out(clamp(t_local / (total_dur * 0.8)))
    if t_local < 0.5:
        alpha = ease_out(t_local / 0.5)
    elif t_local > total_dur - 0.5:
        alpha = ease_out((total_dur - t_local) / 0.5)
    else:
        alpha = 1.0

    ov = img.copy()
    od = ImageDraw.Draw(ov)

    # Dark panel right side
    px, py, pw, ph = W - 380, 80, 360, 260
    od.rounded_rectangle([(px, py), (px + pw, py + ph)], radius=12, fill=(4, 6, 18))
    od.rounded_rectangle([(px, py), (px + pw, py + ph)], radius=12, outline=(40, 40, 60), width=1)

    # Title
    f_t = load_font(22)
    od.text((px + 14, py + 10), "AIR FRANCE 447", font=f_t, fill=RED)
    f_s = load_font(16)
    od.text((px + 14, py + 36), "Rio de Janeiro → Paris  |  1. Juni 2009", font=f_s, fill=(160, 160, 160))

    # Map area
    mx0, my0, mx1, my1 = px + 14, py + 62, px + pw - 14, py + ph - 40

    # Simplified continent blobs
    # South America (left)
    sa_pts = [(mx0+10,my1-20),(mx0+30,my0+40),(mx0+50,my0+20),(mx0+70,my0+40),(mx0+60,my1-10),(mx0+20,my1)]
    od.polygon(sa_pts, fill=(20, 35, 20))
    # Europe/Africa (right)
    eu_pts = [(mx1-60,my0+10),(mx1-20,my0+20),(mx1-10,my0+60),(mx1-30,my1-60),(mx1-70,my1-40),(mx1-80,my0+40)]
    od.polygon(eu_pts, fill=(20, 35, 20))

    # Flight path (arc from left to right)
    path_pts = []
    for i in range(40):
        frac = i / 39
        if frac > progress:
            break
        x = int(mx0 + 70 + (mx1 - mx0 - 80) * frac)
        # Curve upward (transatlantic arc)
        arc = math.sin(frac * math.pi) * 30
        y = int((my0 + my1) // 2 - 10 - arc)
        path_pts.append((x, y))

    if len(path_pts) > 1:
        od.line(path_pts, fill=RED, width=2)

    # Crash marker X
    if progress > 0.85:
        crash_x = int(mx0 + 70 + (mx1 - mx0 - 80) * 0.55)
        crash_y = int((my0 + my1) // 2 - 10 - math.sin(0.55 * math.pi) * 30)
        sz = 8
        od.line([(crash_x-sz,crash_y-sz),(crash_x+sz,crash_y+sz)], fill=RED, width=3)
        od.line([(crash_x+sz,crash_y-sz),(crash_x-sz,crash_y+sz)], fill=RED, width=3)
        f_c = load_font(16)
        od.text((crash_x + 10, crash_y - 10), "Absturz", font=f_c, fill=RED)

    # Legend
    f_leg = load_font(16)
    od.text((px + 14, py + ph - 30), "■ 228 Todesopfer", font=f_leg, fill=RED)

    return alpha_blend(img, ov, alpha)

def draw_achtung_vignette(img, t_local):
    DUR = 1.5
    if t_local < 0 or t_local > DUR:
        return img
    if t_local < 0.15:
        a = t_local / 0.15
    else:
        a = 1.0 - ease_out((t_local - 0.15) / (DUR - 0.15))
    a *= 0.6
    ov = img.copy()
    od = ImageDraw.Draw(ov)
    for i in range(100, 0, -4):
        intensity = int(180 * (1 - i / 100))
        od.rectangle([(i, i), (W - i, H - i)], outline=(intensity, 0, 0), width=4)
    return alpha_blend(img, ov, a)

def draw_outro_cta(img, t_local):
    DUR = 20.0
    if t_local < 0 or t_local > DUR:
        return img
    SLIDE = 0.6
    if t_local < SLIDE:
        slide = ease_out(t_local / SLIDE)
    elif t_local > DUR - SLIDE:
        slide = ease_out((DUR - t_local) / SLIDE)
    else:
        slide = 1.0

    card_w, card_h = 400, 120
    cx = int(W - 20 - card_w * slide)
    cy = H - 20 - card_h
    ov = img.copy()
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle([(cx, cy), (cx+card_w, cy+card_h)], radius=14, fill=(8, 10, 28))
    od.rounded_rectangle([(cx, cy), (cx+card_w, cy+card_h)], radius=14, outline=GOLD, width=2)
    bell_c = tuple(int(c * (0.7 + 0.3 * pulse(t_local, 1.2))) for c in GOLD)
    f_big = load_font(30); f_sm = load_font(19)
    od.text((cx + 18, cy + 14), "🔔  JETZT ABONNIEREN", font=f_big, fill=bell_c)
    od.text((cx + 18, cy + 50), "Jeden Freitag neue Einblicke", font=f_sm, fill=(180, 180, 180))
    if t_local > 1.0:
        a2 = min(1.0, (t_local - 1.0) / 0.5)
        f_like = load_font(17)
        lc = tuple(int(c * a2) for c in (140, 140, 140))
        od.text((cx + 18, cy + 82), "👍  Daumen hoch nicht vergessen!", font=f_like, fill=lc)
    return alpha_blend(img, ov, slide)

# ─────────────────────────────────────────────────────────────────────────────
# LOAD SOURCE
# ─────────────────────────────────────────────────────────────────────────────
print("Loading source video...")
src = VideoFileClip(VIDEO_IN)
DURATION = src.duration
print(f"  {DURATION:.1f}s | {W}x{H} | {FPS}fps")

# Grain only on historical footage (chapter 1: 0-93s)
GRAIN_RANGE = (0.0, 93.0)

# ─────────────────────────────────────────────────────────────────────────────
# MAIN FRAME COMPOSITOR
# ─────────────────────────────────────────────────────────────────────────────
def make_frame(t):
    arr = src.get_frame(t)
    ch = get_chapter(t)
    mood = ch[3]

    # 1. Color grade
    arr = apply_color_grade(arr, mood)

    # 2. Grain (historical chapter 1 only)
    if GRAIN_RANGE[0] <= t <= GRAIN_RANGE[1]:
        arr = apply_grain(arr, intensity=14)

    # 3. Vignette (always subtle, stronger on dark/red chapters)
    strength = {"dark": 0.65, "red": 0.60, "cool": 0.45}.get(mood, 0.40)
    arr = apply_vignette(arr, strength)

    # 4. Zoom punch-ins
    for zp_t, zp_dur, zp_zoom in ZOOM_PUNCHES:
        dt = t - zp_t
        if 0 <= dt < zp_dur:
            frac = math.sin(dt / zp_dur * math.pi)
            arr = apply_zoom_punch(arr, 1.0 + (zp_zoom - 1.0) * frac)
            break

    # 5. Screen shake
    for ss_t, ss_dur, ss_int in SCREEN_SHAKES:
        dt = t - ss_t
        if 0 <= dt < ss_dur:
            decay = 1.0 - dt / ss_dur
            arr = apply_screen_shake(arr, int(ss_int * decay))
            break

    # 6. Flash cuts
    for fc_t, fc_col, fc_dur in FLASH_CUTS:
        dt = t - fc_t
        if 0 <= dt < fc_dur:
            a = 1.0 - dt / fc_dur
            arr = apply_flash(arr, fc_col, a * 0.9)
            break

    # Convert to PIL for overlay drawing
    img = Image.fromarray(arr)
    draw = ImageDraw.Draw(img)

    # 7. Progress bar
    draw_progress_bar(draw, t, DURATION)

    # 8. ACHTUNG vignette
    for acht_t in ACHTUNG_TIMES:
        dt = t - acht_t
        if -0.05 < dt < 1.6:
            img = draw_achtung_vignette(img, dt)
            break

    # 9. Fact callouts
    for fc_t, stat, label, dur in FACT_CALLOUTS:
        dt = t - fc_t
        if -0.05 < dt < dur + 0.05:
            img = draw_fact_callout(img, dt, stat, label, dur)
            break

    # 10. Lower thirds
    for lt_t, title, subtitle, dur in LOWER_THIRDS:
        dt = t - lt_t
        if -0.05 < dt < dur + 0.05:
            img = draw_lower_third(img, dt, title, subtitle, dur)
            break

    # 11. Alert banners
    for ab_t, text, color, dur in ALERT_BANNERS:
        dt = t - ab_t
        if -0.05 < dt < dur + 0.05:
            img = draw_alert_banner(img, dt, text, color, dur)
            break

    # 12. Did You Know popups
    for dyk_t, text, dur in DID_YOU_KNOW:
        dt = t - dyk_t
        if -0.05 < dt < dur + 0.05:
            img = draw_did_you_know(img, dt, text, dur)
            break

    # 13. Retention hook
    dt = t - RETENTION_HOOK_TIME
    if -0.05 < dt < RETENTION_HOOK_DUR + 0.05:
        img = draw_retention_hook(img, dt, RETENTION_HOOK_TEXT, RETENTION_HOOK_DUR)

    # 14. Chapter teasers
    for ct_t, label, title in CHAPTER_TEASERS:
        dt = t - ct_t
        if -0.05 < dt < 5.05:
            img = draw_chapter_teaser(img, dt, label, title)
            break

    # 15. Animated timeline
    dt = t - TIMELINE_START
    if -0.05 < dt < TIMELINE_DUR + 0.05:
        img = draw_animated_timeline(img, dt, TIMELINE_DUR)

    # 16. Comparison bars
    dt = t - COMPARISON_START
    if -0.05 < dt < COMPARISON_DUR + 0.05:
        img = draw_comparison_bars(img, dt, COMPARISON_DUR)

    # 17. Flight map
    dt = t - FLIGHTMAP_START
    if -0.05 < dt < FLIGHTMAP_DUR + 0.05:
        img = draw_flight_map(img, dt, FLIGHTMAP_DUR)

    # 18. Outro CTA
    outro_start = DURATION - 20.0
    if t >= outro_start:
        img = draw_outro_cta(img, t - outro_start)

    return np.array(img)

# ─────────────────────────────────────────────────────────────────────────────
# RENDER
# ─────────────────────────────────────────────────────────────────────────────
print("Building video with all animations...")
enhanced = VideoClip(make_frame, duration=DURATION).with_fps(FPS)
enhanced = enhanced.with_audio(src.audio)

os.makedirs(os.path.dirname(os.path.abspath(VIDEO_OUT)), exist_ok=True)
print(f"Rendering → {VIDEO_OUT}")
print(f"Estimated time: {DURATION / 60 * 1.5:.0f}–{DURATION / 60 * 2.5:.0f} minutes on a laptop")

enhanced.write_videofile(
    VIDEO_OUT,
    fps=FPS,
    codec='libx264',
    audio_codec='aac',
    preset='medium',
    ffmpeg_params=['-crf', '20'],
    logger='bar',
)
src.close()
print(f"\nDone! → {VIDEO_OUT}")
