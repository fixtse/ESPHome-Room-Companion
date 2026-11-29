#!/usr/bin/env python3
"""Composes the README's promotional images from emulator renders and
configuration-page screenshots (dev/emulator/promo.sh runs it).

    python3 dev/emulator/promo-compose.py dev/emulator/out docs/images

Needs Pillow. Device renders sit in a panel bezel, web screenshots in a
browser window, on the project's dark gradient.
"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT, DEST = (sys.argv[1:3] + ['dev/emulator/out', 'docs/images'][len(sys.argv[1:3]):])
os.makedirs(DEST, exist_ok=True)
BOLD, MEDIUM = 'firmware/fonts/MiSans-Bold.ttf', 'firmware/fonts/MiSans-Medium.ttf'
ACCENT = (98, 176, 255)
TEXT, MUTED = (236, 240, 245), (150, 160, 175)


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else MEDIUM, size)


def shot(model, suffix):
    """A device render by its screen name (e.g. 'page01', 'detail-light_living_room')."""
    exact = suffix.endswith('.')
    suffix = suffix.rstrip('.')
    hits = sorted(glob.glob(os.path.join(OUT, f'{model}-*-{suffix}{"" if exact else "*"}.png')))
    if not hits:
        raise SystemExit(f'missing render {model} {suffix}')
    return Image.open(hits[0]).convert('RGB')


def backdrop(w, h):
    """A deep blue-black gradient with a soft accent glow."""
    img = Image.new('RGB', (w, h))
    px = img.load()
    for y in range(h):
        for x in range(0, w):
            t = (x / w * 0.6 + y / h * 0.4)
            px[x, y] = (int(11 + 10 * t), int(14 + 14 * t), int(20 + 30 * t))
    glow = Image.new('L', (w, h), 0)
    ImageDraw.Draw(glow).ellipse((w * 0.45, -h * 0.3, w * 1.2, h * 0.9), fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(min(w, h) // 5))
    img.paste(Image.new('RGB', (w, h), (40, 90, 160)), (0, 0), glow)
    return img


def shadow(canvas, box, radius, blur=28, strength=160):
    mask = Image.new('L', canvas.size, 0)
    x0, y0, x1, y1 = box
    ImageDraw.Draw(mask).rounded_rectangle((x0, y0 + blur // 2, x1, y1 + blur // 2), radius, fill=strength)
    canvas.paste((0, 0, 0), (0, 0), mask.filter(ImageFilter.GaussianBlur(blur)))


def rounded(img, radius):
    mask = Image.new('L', img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius, fill=255)
    return mask


def device(screen, scale):
    """The render in a slim black panel bezel, as the OpenNextion panels look."""
    s = screen.resize((int(screen.width * scale), int(screen.height * scale)), Image.LANCZOS)
    pad = int(14 * scale)
    w, h = s.width + 2 * pad, s.height + 2 * pad
    frame = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(frame)
    r = int(18 * scale)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=(18, 19, 22, 255), outline=(58, 62, 70, 255), width=max(2, int(1.5 * scale)))
    d.rounded_rectangle((3, 3, w - 4, h - 4), r - 2, outline=(32, 34, 40, 255), width=2)
    frame.paste(s, (pad, pad), rounded(s, int(4 * scale)))
    return frame


def place(canvas, item, x, y, radius=30):
    shadow(canvas, (x, y, x + item.width, y + item.height), radius)
    canvas.paste(item, (x, y), item)


def caption(canvas, text, cx, y, size=26, color=TEXT):
    f = font(size)
    w = ImageDraw.Draw(canvas).textlength(text, font=f)
    ImageDraw.Draw(canvas).text((cx - w / 2, y), text, font=f, fill=color)


def browser(img, width):
    """A screenshot in a minimal dark browser window."""
    s = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    bar = 44
    win = Image.new('RGBA', (s.width, s.height + bar), (0, 0, 0, 0))
    d = ImageDraw.Draw(win)
    d.rounded_rectangle((0, 0, win.width - 1, win.height - 1), 14, fill=(28, 31, 38, 255), outline=(60, 66, 78, 255), width=2)
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        d.ellipse((18 + i * 22, 16, 30 + i * 22, 28), fill=c)
    d.rounded_rectangle((110, 10, min(win.width - 20, 560), 34), 12, fill=(16, 18, 23, 255))
    d.text((128, 13), 'room-companion.local  ·  Visit', font=font(15), fill=MUTED)
    body = Image.new('RGBA', s.size)
    body.paste(s)
    mask = Image.new('L', s.size, 255)
    ImageDraw.Draw(mask).rectangle((0, 0, 1, 1), fill=255)
    win.paste(body, (0, bar))
    corner = rounded(win, 14)
    out = Image.new('RGBA', win.size, (0, 0, 0, 0))
    out.paste(win, (0, 0), corner)
    return out


def save(img, name):
    path = os.path.join(DEST, name)
    img.convert('RGB').save(path, optimize=True)
    print('wrote', path)


def hero():
    W, H = 2120, 860
    c = backdrop(W, H)
    d = ImageDraw.Draw(c)
    d.text((90, 210), 'Room Companion', font=font(78, True), fill=TEXT)
    d.text((92, 310), 'A beautiful Home Assistant panel', font=font(38), fill=TEXT)
    d.text((92, 360), 'for every room.', font=font(38), fill=ACCENT)
    for i, line in enumerate(['Lights, climate, music, cameras and voice —',
                              'one tap away on a compact ESP32 touchscreen.',
                              'Set up and arranged from your browser.']):
        d.text((92, 450 + i * 40), line, font=font(26), fill=MUTED)
    chips = ['Open source · AGPL', 'ESPHome 2026.11', '2.8" & 3.5" panels']
    x = 92
    for t in chips:
        w = d.textlength(t, font=font(20))
        d.rounded_rectangle((x, 600, x + w + 36, 644), 22, outline=(70, 110, 170), width=2, fill=(20, 32, 52))
        d.text((x + 18, 609), t, font=font(20), fill=TEXT)
        x += w + 52
    left = device(shot(35, 'detail-light_living_room'), 1.35)
    mid = device(shot(35, 'page01'), 1.6)
    right = device(shot(35, 'detail-media_player_kitchen_speaker'), 1.35)
    place(c, left, 1000, 150)
    place(c, right, 1590, 150)
    place(c, mid, 1255, 50)
    save(c, 'hero.png')


def gallery(items, name, title, subtitle, scale=1.0, cols=None, model=35):
    cols = cols or len(items)
    frames = [(device(shot(model, s), scale), label) for s, label in items]
    fw, fh = frames[0][0].size
    gap, top = 46, 190
    rows = (len(frames) + cols - 1) // cols
    W = cols * fw + (cols + 1) * gap + 40
    H = top + rows * (fh + 80) + 40
    c = backdrop(W, H)
    d = ImageDraw.Draw(c)
    caption(c, title, W / 2, 50, 54, TEXT)
    caption(c, subtitle, W / 2, 122, 26, MUTED)
    x0 = (W - (cols * fw + (cols - 1) * gap)) // 2
    for i, (f, label) in enumerate(frames):
        x = x0 + (i % cols) * (fw + gap)
        y = top + (i // cols) * (fh + 80)
        place(c, f, x, y)
        caption(c, label, x + fw / 2, y + fh + 16, 24, TEXT)
    save(c, name)


def sizes():
    small, large = device(shot(28, 'page10'), 1.5), device(shot(35, 'page10'), 1.5)
    W = small.width + large.width + 300
    H = large.height + 300
    c = backdrop(W, H)
    caption(c, 'Two sizes, one app', W / 2, 40, 54, TEXT)
    base = 160 + large.height
    place(c, small, 120, base - small.height)
    place(c, large, 180 + small.width, base - large.height)
    caption(c, '2.8"  ·  ONX2432G028', 120 + small.width / 2, base + 24, 26, MUTED)
    caption(c, '3.5"  ·  ONX3248G035', 180 + small.width + large.width / 2, base + 24, 26, MUTED)
    save(c, 'sizes.png')


def web(file, name, title, subtitle, phone=None):
    img = Image.open(os.path.join(OUT, 'promo', file)).convert('RGB')
    win = browser(img, 1500)
    W, H = 1700, win.height + 260
    c = backdrop(W, H)
    caption(c, title, W / 2, 46, 54, TEXT)
    caption(c, subtitle, W / 2, 118, 26, MUTED)
    place(c, win, (W - win.width) // 2 - (80 if phone else 0), 200, 14)
    if phone:
        p = device(shot(35, phone), 1.05)
        place(c, p, W - p.width - 40, H - p.height - 40)
    save(c, name)


def landscape():
    items = [('page01', 'Split'), ('detail-media_player_kitchen_speaker', 'Synced lyrics'),
             ('detail-climate_calentador', 'Climate'), ('page04', 'Action grid')]
    frames = [(device(shot('35L', s), 1.05), label) for s, label in items]
    fw, fh = frames[0][0].size
    gap, top, cols = 50, 190, 2
    W = cols * fw + (cols + 1) * gap + 60
    H = top + 2 * (fh + 80) + 30
    c = backdrop(W, H)
    caption(c, 'Portrait or landscape', W / 2, 50, 54, TEXT)
    caption(c, 'Turn the panel any way: layouts adapt, rotated in hardware.', W / 2, 122, 26, MUTED)
    x0 = (W - (cols * fw + (cols - 1) * gap)) // 2
    for i, (f, label) in enumerate(frames):
        x, y = x0 + (i % cols) * (fw + gap), top + (i // cols) * (fh + 80)
        place(c, f, x, y)
        caption(c, label, x + fw / 2, y + fh + 16, 24, TEXT)
    save(c, 'landscape.png')


def voice():
    items = [('"Okay Nabu, show the thermostat"', 'detail-climate_calentador', 'Opens any entity'),
             ('"Show the front door"', 'detail-camera_front_door', 'Cameras too'),
             ('"Show the weather page"', 'page02', 'Jumps to a page'),
             ('"Switch to the evening preset"', 'preset-progress', 'Changes the whole layout')]
    frames = [(device(shot(35, s), 0.95), said, label) for said, s, label in items]
    fw, fh = frames[0][0].size
    gap, top = 56, 300
    W = len(frames) * fw + (len(frames) + 1) * gap + 40
    H = top + fh + 120
    c = backdrop(W, H)
    caption(c, 'Just ask the panel', W / 2, 50, 54, TEXT)
    caption(c, 'Say what you want to see. The panel that heard you shows it: any entity, page or preset.', W / 2, 122, 26, MUTED)
    x0 = (W - (len(frames) * fw + (len(frames) - 1) * gap)) // 2
    d = ImageDraw.Draw(c)
    f = font(23)
    for i, (frame, said, label) in enumerate(frames):
        x = x0 + i * (fw + gap)
        # Speech bubble above the panel, its tail pointing down at it.
        lines, line = [], ''
        for word in said.split():
            test = (line + ' ' + word).strip()
            if d.textlength(test, font=f) > fw - 40 and line:
                lines.append(line); line = word
            else:
                line = test
        lines.append(line)
        bh = 22 + 32 * len(lines)
        by = top - 40 - bh
        d.rounded_rectangle((x, by, x + fw, by + bh), 22, fill=(36, 70, 120), outline=ACCENT, width=2)
        d.polygon([(x + fw / 2 - 14, by + bh), (x + fw / 2 + 14, by + bh), (x + fw / 2, by + bh + 18)], fill=(36, 70, 120))
        for j, t in enumerate(lines):
            tw = d.textlength(t, font=f)
            d.text((x + (fw - tw) / 2, by + 12 + j * 32), t, font=f, fill=TEXT)
        place(c, frame, x, top)
        caption(c, label, x + fw / 2, top + fh + 18, 24, TEXT)
    save(c, 'voice.png')


hero()
voice()
landscape()
gallery([('page01', 'Split'), ('page02', 'Large + 3'), ('page04', 'Action grid'),
         ('page07', 'Card + chips'), ('page05', 'Cameras & vacuums')],
        'pages.png', 'Lay out every room your way',
        'Full, split, sensor boards, stacks and action grids — up to 250 entities.', 1.0)
gallery([('detail-climate_calentador', 'Climate'), ('detail-light_bedroom_strip', 'Colour lights'),
         ('detail-weather_home', 'Weather'), ('detail-cover_office_blind', 'Blinds'),
         ('detail-sensor_power_usage', 'History graphs'), ('detail-timer_pasta', 'Timers'),
         ('detail-vacuum_roborock', 'Vacuums'), ('detail-alarm_control_panel_home_alarm', 'Alarm keypad')],
        'controls.png', 'A full-screen control for everything',
        'Tap any card for a dedicated screen: drag, swipe and tap — no phone needed.', 1.0, cols=4)
sizes()
gallery([('page05', 'Camera + vacuum cards'), ('detail-camera_front_door', 'Live camera'),
         ('detail-vacuum_roborock.', 'Live vacuum map'), ('detail-vacuum_roborock_rooms', 'Clean by room')],
        'camera-vacuum.png', 'See the door. Send the robot.',
        'Camera snapshots and live streams, vacuum maps and room-by-room cleaning.', 1.0)
web('web-editor.png', 'web-editor.png', 'Design it in your browser',
    'Drag pages together with a live preview of your panel. Saved straight to the device.')
web('web-idle.png', 'web-idle.png', 'An idle screen that earns its place',
    'Clock and weather, a streamed dashboard, or your Immich photos.')
web('web-settings.png', 'web-settings.png', 'Make it match your room',
    'Brightness, orientation, themes and accent colours — all from the browser.')
