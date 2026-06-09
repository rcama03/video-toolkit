"""
Aviation Video Polish - Full Animation Enhancement
Adds: animated intro, progress bar, chapter transitions,
ACHTUNG vignette pulses, chapter counter, animated outro CTA

USAGE:
  1. Set VIDEO_IN to your source MP4 path
  2. Set VIDEO_OUT to desired output path
  3. pip install moviepy pillow
  4. Download Barlow Condensed Black font to FONT_BLACK path (optional, falls back to system font)
     https://github.com/jpt/barlow/raw/main/fonts/ttf/BarlowCondensed-Black.ttf
  5. python3 aviation_build.py
"""

from moviepy import VideoFileClip, VideoClip, concatenate_videoclips
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import os, math

# ── Paths ────────────────────────────────────────────────────────
VIDEO_IN  = 'your-source-video.mp4'   # <-- change this
VIDEO_OUT = 'aviation-polished.mp4'   # <-- change this
FONT_BLACK = 'BarlowCondensed-Black.ttf'  # download link above, or leave as-is to use system font
FONT_BOLD  = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'  # Linux fallback

# ── Constants ───────────────────────────────────────────────────────
W, H  = 1280, 720
FPS   = 25
GOLD  = (255, 179, 0)
CYAN  = (0, 210, 220)
RED   = (220, 40, 40)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_NAVY = (5, 8, 22)

# ── Chapter data ──────────────────────────────────────────────────────
# (start_time_in_main_video, number, title)
CHAPTERS = [
    (0.0,   1, "Der Autopilot"),
    (93.0,  2, "Start — Gefährlichste Phase"),
    (187.0, 3, "Autoland — CAT III ILS"),
    (282.0, 4, "Air France 447 — Das Paradox"),
    (377.0, 5, "Zukunft: Einpiloten-Cockpit"),
    (476.0, 6, "KI im Cockpit"),
    (563.0, 7, "Das Finale Geheimnis"),
]

# ACHTUNG moments — red vignette pulse for 1.5s
ACHTUNG_TIMES = [119.0, 282.0, 359.0, 508.0, 568.0]

# ── Font helpers ────────────────────────────────────────────────────────
def load_font(size, bold=True):
    try:
        return ImageFont.truetype(FONT_BLACK, size)
    except Exception:
        try:
            return ImageFont.truetype(FONT_BOLD, size)
        except Exception:
            return ImageFont.load_default()

def text_size(draw, text, font):
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[2] - bb[0], bb[3] - bb[1]

# ── Easing functions ──────────────────────────────────────────────────────
def ease_out_cubic(t): return 1 - (1 - t) ** 3
def ease_in_out(t):    return t * t * (3 - 2 * t)
def pulse(t, freq=2):  return 0.5 + 0.5 * math.sin(2 * math.pi * freq * t)

# ── INTRO CLIP (prepended, 5 seconds) ───────────────────────────────────────
INTRO_DUR = 5.0

def make_intro_frame(t):
    img = Image.new('RGB', (W, H), DARK_NAVY)
    draw = ImageDraw.Draw(img)

    bar_progress = ease_out_cubic(min(1.0, t / 0.6))
    bar_w = int(W * 0.72 * bar_progress)
    cx = W // 2
    cy = H // 2
    draw.rectangle([(cx - bar_w // 2, cy - 100), (cx + bar_w // 2, cy - 97)], fill=GOLD)
    draw.rectangle([(cx - bar_w // 2, cy + 97), (cx + bar_w // 2, cy + 100)], fill=GOLD)

    t1_alpha = min(1.0, max(0.0, (t - 0.4) / 0.5))
    if t1_alpha > 0:
        font_big = load_font(96)
        title1 = "7 GEHEIMNISSE"
        tw, th = text_size(draw, title1, font_big)
        slide_y = int((1 - ease_out_cubic(t1_alpha)) * 40)
        overlay = img.copy(); od = ImageDraw.Draw(overlay)
        od.text(((W - tw) // 2, cy - 95 + slide_y - th), title1, font=font_big, fill=WHITE)
        img = Image.blend(img, overlay, t1_alpha); draw = ImageDraw.Draw(img)

    t2_alpha = min(1.0, max(0.0, (t - 0.7) / 0.5))
    if t2_alpha > 0:
        font_big2 = load_font(88)
        title2 = "DES AUTOPILOTEN"
        tw, th = text_size(draw, title2, font_big2)
        slide_y = int((1 - ease_out_cubic(t2_alpha)) * 35)
        overlay = img.copy(); od = ImageDraw.Draw(overlay)
        od.text(((W - tw) // 2, cy - 5 + slide_y), title2, font=font_big2, fill=GOLD)
        img = Image.blend(img, overlay, t2_alpha); draw = ImageDraw.Draw(img)

    t3_alpha = min(1.0, max(0.0, (t - 1.2) / 0.6))
    if t3_alpha > 0:
        font_sub = load_font(30)
        subtitle = "Was die Luftfahrtindustrie dir nicht sagt"
        tw, _ = text_size(draw, subtitle, font_sub)
        overlay = img.copy(); od = ImageDraw.Draw(overlay)
        col = tuple(int(c * 0.75) for c in WHITE)
        od.text(((W - tw) // 2, cy + 120), subtitle, font=font_sub, fill=col)
        img = Image.blend(img, overlay, t3_alpha); draw = ImageDraw.Draw(img)

    for i, dot_t in enumerate([1.6, 1.75, 1.9]):
        d_alpha = min(1.0, max(0.0, (t - dot_t) / 0.3))
        if d_alpha > 0:
            dx = W // 2 - 20 + i * 20
            draw.ellipse([(dx - 3, cy + 170 - 3), (dx + 3, cy + 170 + 3)],
                         fill=tuple(int(c * d_alpha) for c in GOLD))

    fade = min(1.0, max(0.0, (INTRO_DUR - t) / 0.8))
    if fade < 1.0:
        black = Image.new('RGB', (W, H), BLACK)
        img = Image.blend(black, img, fade)

    return np.array(img)

intro_clip = VideoClip(make_intro_frame, duration=INTRO_DUR).with_fps(FPS)

# ── LOAD SOURCE VIDEO ───────────────────────────────────────────────────────
print("Loading source video...")
src = VideoFileClip(VIDEO_IN)
DURATION = src.duration
print(f"  {DURATION:.1f}s  |  {W}x{H}  |  {FPS}fps")

# ── MAIN VIDEO FRAME TRANSFORM ───────────────────────────────────────────────────
def get_current_chapter(t):
    ch = CHAPTERS[0]
    for c in CHAPTERS:
        if t >= c[0]: ch = c
    return ch

def draw_progress_bar(draw, t):
    progress = min(1.0, t / DURATION)
    bar_w = int(W * progress)
    draw.rectangle([(0, 0), (W, 5)], fill=(30, 30, 30))
    if bar_w > 0:
        draw.rectangle([(0, 0), (bar_w, 5)], fill=GOLD)
    if bar_w < W:
        draw.rectangle([(max(0, bar_w - 4), 0), (bar_w, 5)], fill=(255, 220, 80))

def draw_chapter_counter(draw, t):
    ch = get_current_chapter(t)
    label = f"KAP. {ch[1]} / 7"
    font = load_font(20)
    tw, th = text_size(draw, label, font)
    pad_x, pad_y = 12, 6
    rx = W - tw - pad_x * 2 - 18; ry = 12
    rw = W - 18; rh = ry + th + pad_y * 2
    draw.rounded_rectangle([(rx, ry), (rw, rh)], radius=8, fill=(15, 20, 40))
    draw.rounded_rectangle([(rx, ry), (rw, rh)], radius=8, outline=CYAN, width=1)
    draw.text((rx + pad_x, ry + pad_y), label, font=font, fill=CYAN)

def draw_chapter_transition(img, t_local, ch_num, ch_title):
    TRANS_DUR = 1.7
    if t_local < 0 or t_local > TRANS_DUR:
        return img
    if t_local < 0.4:
        alpha = ease_out_cubic(t_local / 0.4)
    elif t_local < TRANS_DUR - 0.5:
        alpha = 1.0
    else:
        alpha = ease_out_cubic((TRANS_DUR - t_local) / 0.5)

    overlay = Image.new('RGB', (W, H), (4, 6, 18))
    od = ImageDraw.Draw(overlay)
    slide_alpha = ease_out_cubic(min(1.0, t_local / 0.5))
    content_x = int((1 - slide_alpha) * -80)

    od.rectangle([(content_x + 160, H // 2 - 80), (content_x + 166, H // 2 + 80)], fill=GOLD)

    font_badge = load_font(24)
    badge_text = f"KAPITEL {ch_num}"
    btw, bth = text_size(od, badge_text, font_badge)
    bx, by = content_x + 190, H // 2 - 70
    od.rounded_rectangle([(bx - 10, by - 6), (bx + btw + 10, by + bth + 6)], radius=6, fill=CYAN)
    od.text((bx, by), badge_text, font=font_badge, fill=(5, 8, 22))

    font_title = load_font(62)
    title = ch_title.upper()
    tw, th = text_size(od, title, font_title)
    if tw > W - 240:
        parts = ch_title.split("—") if "—" in ch_title else ch_title.split(":")
        if len(parts) >= 2:
            line1 = parts[0].strip().upper()
            line2 = ("—" if "—" in ch_title else ":") + " " + parts[1].strip().upper()
            font_title2 = load_font(52)
            tw1, th1 = text_size(od, line1, font_title2)
            od.text((content_x + 190, H // 2 - 15), line1, font=font_title2, fill=WHITE)
            od.text((content_x + 190, H // 2 - 15 + th1 + 4), line2, font=font_title2, fill=(200, 200, 200))
        else:
            od.text((content_x + 190, H // 2 - 15), title, font=load_font(48), fill=WHITE)
    else:
        od.text((content_x + 190, H // 2 - 15), title, font=font_title, fill=WHITE)

    line_prog = ease_out_cubic(min(1.0, (t_local - 0.1) / 0.6))
    lw = int((W - 200) * line_prog)
    if lw > 0:
        od.rectangle([(190, H // 2 + 55), (190 + lw, H // 2 + 57)], fill=(60, 60, 80))

    return Image.blend(img, overlay, alpha * 0.88)

def draw_achtung_vignette(img, t_achtung):
    PULSE_DUR = 1.5
    if t_achtung < 0 or t_achtung > PULSE_DUR:
        return img
    if t_achtung < 0.15:
        alpha = t_achtung / 0.15
    else:
        alpha = 1.0 - ease_out_cubic((t_achtung - 0.15) / (PULSE_DUR - 0.15))
    alpha *= 0.65

    overlay = Image.new('RGB', (W, H), (0, 0, 0))
    od = ImageDraw.Draw(overlay)
    border = 120
    for i in range(border, 0, -4):
        intensity = int(180 * (1 - i / border))
        od.rectangle([(i, i), (W - i, H - i)], outline=(intensity, 0, 0), width=4)
    return Image.blend(img, overlay, alpha)

def draw_outro_cta(img, t_local):
    CTA_DUR = 20.0
    if t_local < 0 or t_local > CTA_DUR:
        return img
    SLIDE_IN = SLIDE_OUT = 0.7
    if t_local < SLIDE_IN:
        slide = ease_out_cubic(t_local / SLIDE_IN)
    elif t_local > CTA_DUR - SLIDE_OUT:
        slide = ease_out_cubic((CTA_DUR - t_local) / SLIDE_OUT)
    else:
        slide = 1.0

    card_w, card_h = 420, 130
    card_x = int(W - 20 - card_w * slide)
    card_y = H - 20 - card_h
    overlay = img.copy()
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle([(card_x, card_y), (card_x + card_w, card_y + card_h)], radius=14, fill=(8, 10, 28))
    od.rounded_rectangle([(card_x, card_y), (card_x + card_w, card_y + card_h)], radius=14, outline=GOLD, width=2)
    od.rounded_rectangle([(card_x + 12, card_y + 12), (card_x + 56, card_y + card_h - 12)], radius=8, fill=(30, 20, 0))
    bell_col = tuple(int(c * (0.7 + 0.3 * pulse(t_local, 1.2))) for c in GOLD)
    od.text((card_x + 15, card_y + 30), "🔔", font=load_font(36), fill=bell_col)
    od.text((card_x + 72, card_y + 18), "JETZT ABONNIEREN", font=load_font(32), fill=GOLD)
    od.text((card_x + 72, card_y + 58), "Jeden Freitag neue Einblicke", font=load_font(20), fill=(180, 180, 180))
    t_sub = t_local - 1.0
    if t_sub > 0:
        like_alpha = min(1.0, t_sub / 0.5)
        like_col = tuple(int(c * like_alpha) for c in (140, 140, 140))
        od.text((card_x + 72, card_y + 88), "👍  Daumen hoch nicht vergessen!", font=load_font(18), fill=like_col)
    return Image.blend(img, overlay, 0.95)

# ── MAIN FRAME COMPOSITOR ───────────────────────────────────────────────────
def make_frame(t):
    base = src.get_frame(t)
    img = Image.fromarray(base)
    draw = ImageDraw.Draw(img)

    draw_progress_bar(draw, t)
    draw_chapter_counter(draw, t)

    for ch_t, ch_num, ch_title in CHAPTERS[1:]:
        t_local = t - ch_t
        if -0.1 < t_local < 1.8:
            img = draw_chapter_transition(img, t_local, ch_num, ch_title)
            break

    for acht_t in ACHTUNG_TIMES:
        t_local = t - acht_t
        if -0.05 < t_local < 1.6:
            img = draw_achtung_vignette(img, t_local)
            break

    outro_start = DURATION - 20.0
    if t >= outro_start:
        img = draw_outro_cta(img, t - outro_start)

    return np.array(img)

# ── BUILD & RENDER ───────────────────────────────────────────────────────────────
print("Building enhanced main video...")
enhanced = VideoClip(make_frame, duration=DURATION).with_fps(FPS)
enhanced = enhanced.with_audio(src.audio)

print("Concatenating intro + main video...")
final = concatenate_videoclips([intro_clip, enhanced])

os.makedirs(os.path.dirname(os.path.abspath(VIDEO_OUT)), exist_ok=True)
print(f"Rendering to {VIDEO_OUT}  (~{DURATION/60:.1f} min @ {FPS}fps)...")
print("This will take several minutes. Hang tight.")

final.write_videofile(
    VIDEO_OUT,
    fps=FPS,
    codec='libx264',
    audio_codec='aac',
    preset='medium',
    ffmpeg_params=['-crf', '20'],
    logger='bar',
)

src.close()
print(f"\nDone! Output: {VIDEO_OUT}")
