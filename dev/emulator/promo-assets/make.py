#!/usr/bin/env python3
"""Builds the promo scenario's camera snapshot and vacuum map (needs Pillow).

    python3 dev/emulator/promo-assets/make.py SOURCE_PHOTO

SOURCE_PHOTO: "A man in red polo shirt holding a box" by RDNE Stock project
(Pexels, https://www.pexels.com/photo/7363160/, Pexels License). It is turned
into a doorbell-camera frame; the vacuum map is drawn here from scratch.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', '..', 'firmware', 'fonts', 'MiSans-Medium.ttf')


def camera(src):
    img = Image.open(src).convert('RGB')
    w, h = img.size
    # A wider 16:9 frame from slightly above, like a doorbell camera.
    th = int(w * 9 / 16)
    img = img.crop((0, max(0, (h - th) // 2), w, max(0, (h - th) // 2) + min(th, h))).resize((960, 540), Image.LANCZOS)
    # Mild barrel distortion.
    W, H = img.size
    src_px, out = img.load(), Image.new('RGB', img.size)
    dst = out.load()
    cx, cy, k = W / 2, H / 2, 0.18
    for y in range(H):
        for x in range(W):
            nx, ny = (x - cx) / cx, (y - cy) / cx
            r2 = nx * nx + ny * ny
            f = 1 / (1 + k * r2) * (1 + k * 0.5)
            sx, sy = cx + nx * f * cx, cy + ny * f * cx
            dst[x, y] = src_px[min(W - 1, max(0, int(sx))), min(H - 1, max(0, int(sy)))]
    out = ImageEnhance.Color(out).enhance(0.85)
    out = ImageEnhance.Contrast(out).enhance(1.05)
    # Vignette.
    v = Image.new('L', out.size, 0)
    ImageDraw.Draw(v).ellipse((-W * 0.15, -H * 0.3, W * 1.15, H * 1.3), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(90))
    out = Image.composite(out, Image.new('RGB', out.size, (0, 0, 0)), v)
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(FONT, 26)
    d.text((24, 18), 'FRONT DOOR', font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 300, 18), '2026-11-29  14:32:07', font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    d.ellipse((24, H - 46, 42, H - 28), fill=(235, 60, 60))
    d.text((52, H - 52), 'Person detected', font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    out.save(os.path.join(HERE, 'front-door.jpg'), quality=88)


def vacuum_map():
    W, H = 640, 640
    img = Image.new('RGB', (W, H), (16, 20, 26))
    d = ImageDraw.Draw(img)
    rooms = [  # name, polygon (grid units of 20 px), colour
        ('Living room', [(4, 4), (17, 4), (17, 15), (4, 15)], (64, 120, 200)),
        ('Kitchen', [(17, 4), (27, 4), (27, 12), (17, 12)], (230, 160, 70)),
        ('Hallway', [(17, 12), (21, 12), (21, 27), (17, 27)], (120, 170, 120)),
        ('Bedroom', [(4, 15), (17, 15), (17, 27), (4, 27)], (170, 110, 200)),
        ('Bathroom', [(21, 12), (27, 12), (27, 20), (21, 20)], (80, 180, 190)),
        ('Office', [(21, 20), (27, 20), (27, 27), (21, 27)], (210, 110, 120)),
    ]
    s, ox, oy = 20, 20, 30
    pt = lambda p: (ox + p[0] * s, oy + p[1] * s)
    for _, poly, c in rooms:
        d.polygon([pt(p) for p in poly], fill=tuple(int(v * 0.55) for v in c))
    for _, poly, _ in rooms:
        d.line([pt(p) for p in poly + [poly[0]]], fill=(225, 230, 238), width=6, joint='curve')
    # Doors: gaps in the walls.
    for a, b in [((17, 8), (17, 10)), ((17, 13), (17, 14.5)), ((19, 12), (20.5, 12)), ((21, 15), (21, 17)), ((21, 23), (21, 25)), ((10, 15), (12, 15))]:
        d.line([pt(a), pt(b)], fill=(16, 20, 26), width=8)
    # Cleaned path in the living room: back-and-forth lanes.
    path = []
    for i, x in enumerate(range(5, 17)):
        ys = (5, 14) if i % 2 == 0 else (14, 5)
        path += [(x + 0.4, ys[0] + 0.3), (x + 0.4, ys[1] + 0.4)]
    path = path[:17]
    d.line([pt(p) for p in path], fill=(235, 240, 248), width=2)
    # Furniture as soft obstacles.
    for box in [((6, 6), (10, 8)), ((13, 11), (16, 14)), ((6, 20), (12, 26)), ((23, 22), (26, 24)), ((18, 5), (26, 6))]:
        d.rounded_rectangle([pt(box[0]), pt(box[1])], 6, outline=(150, 160, 175), width=2)
    # Dock and robot.
    dx, dy = pt((19, 26.3))
    d.rounded_rectangle((dx - 14, dy - 8, dx + 14, dy + 8), 4, fill=(90, 200, 120))
    rx, ry = pt(path[-1])
    d.ellipse((rx - 15, ry - 15, rx + 15, ry + 15), fill=(250, 250, 250), outline=(98, 176, 255), width=4)
    d.ellipse((rx - 5, ry - 13, rx + 5, ry - 3), fill=(98, 176, 255))
    f = ImageFont.truetype(FONT, 22)
    for name, poly, c in rooms:
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        cxp, cyp = pt(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))
        tw = d.textlength(name, font=f)
        d.text((cxp - tw / 2, cyp - 12), name, font=f, fill=(245, 247, 250), stroke_width=2, stroke_fill=(16, 20, 26))
    img.crop((80, 90, 585, 595)).save(os.path.join(HERE, 'vacuum-map.png'), optimize=True)


camera(sys.argv[1])
vacuum_map()
