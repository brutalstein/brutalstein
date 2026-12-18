"""Procedural 1-bit dither art: hero.gif (animated) and drone.png. Usage: python art.py OUTDIR"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1]
W, H, S, N = 300, 110, 3, 20  # low-res size, upscale, frames
HY = 62  # horizon
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
THEMES = {"": ((13, 17, 23), (230, 237, 243)), "-light": ((255, 255, 255), (31, 35, 40))}
FONT = ImageFont.load_default(8)
rng = np.random.default_rng(7)
STARS = [(int(rng.integers(0, W)), int(rng.integers(0, 40))) for _ in range(45)]


def dither(tone):
    h, w = tone.shape
    th = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    return tone > th


def shade_disc(tone, cx, cy, r, light=(-0.5, -0.6, 0.62), base=0.04):
    yy, xx = np.mgrid[0:tone.shape[0], 0:tone.shape[1]]
    dx, dy = (xx - cx) / r, (yy - cy) / r
    d2 = dx * dx + dy * dy
    m = d2 <= 1
    dz = np.sqrt(np.clip(1 - d2, 0, 1))
    lam = np.clip(dx * light[0] + dy * light[1] + dz * light[2], 0, 1)
    tone[m] = base + (1 - base) * lam[m]


def drone(tone, ink, cx, cy, f, scale=1.0):
    """Quadcopter, front view. tone gets the shaded body, ink (bool) gets crisp lines."""
    s = scale
    shade_disc(tone, cx, cy - 1 * s, 8 * s, base=0.15)
    yy, xx = np.mgrid[0:tone.shape[0], 0:tone.shape[1]]
    # flat body plate
    plate = (np.abs(xx - cx) <= 13 * s) & (np.abs(yy - cy) <= 3 * s)
    tone[plate] = 0.55
    # arms
    img = Image.fromarray(np.zeros(tone.shape, np.uint8))
    d = ImageDraw.Draw(img)
    for sx in (-1, 1):
        ax, ay = cx + sx * 26 * s, cy - 6 * s
        d.line([cx + sx * 8 * s, cy - 1 * s, ax, ay], fill=255)
        d.line([ax, ay, ax, ay + 3 * s], fill=255)
        # prop: width flickers between frames to fake spin
        pw = (15 if f % 2 == 0 else 9) * s
        d.line([ax - pw / 2, ay - 2 * s, ax + pw / 2, ay - 2 * s], fill=255)
        d.line([ax - pw / 3, ay - 3 * s, ax + pw / 3, ay - 3 * s], fill=255)
    # legs + camera
    for sx in (-1, 1):
        d.line([cx + sx * 6 * s, cy + 3 * s, cx + sx * 10 * s, cy + 9 * s], fill=255)
        d.line([cx + sx * 10 * s, cy + 9 * s, cx + sx * 14 * s, cy + 9 * s], fill=255)
    d.ellipse([cx - 2 * s, cy + 4 * s, cx + 2 * s, cy + 8 * s], outline=255)
    ink |= np.array(img) > 0


def box(ink, x0, y0, x1, y1, label, on):
    img = Image.fromarray(np.zeros(ink.shape, np.uint8))
    d = ImageDraw.Draw(img)
    c = 4
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([x, y, x + sx * c, y], fill=255)
        d.line([x, y, x, y + sy * c], fill=255)
    ink |= np.array(img) > 0
    tw = int(d.textlength(label, font=FONT)) + 7
    ink[y0 - 9:y0 - 1, x0:x0 + tw] = True  # label plate, text knocked out
    t = Image.fromarray(np.zeros(ink.shape, np.uint8))
    td = ImageDraw.Draw(t); td.fontmode = "1"; td.text((x0 + 2, y0 - 10), label, fill=255, font=FONT)
    ink[np.array(t) > 0] = False


def frame(f):
    ph = f / N
    tone = np.zeros((H, W))
    ink = np.zeros((H, W), bool)
    yy, xx = np.mgrid[0:H, 0:W]
    # sky
    tone[:HY] = (0.02 + 0.13 * (yy[:HY] / HY) ** 1.8)
    for (x, y) in STARS:
        if (x * 7 + y * 3 + f // 5) % 9:
            ink[y, x] = True
    shade_disc(tone, 232, 30, 19)
    # ridge
    ridge = HY - 7 - 5 * np.sin(xx[0] * 0.045) - 3 * np.sin(xx[0] * 0.13 + 1.0)
    for x in range(W):
        tone[int(ridge[x]):HY, x] = 0.0
        ink[int(ridge[x]), x] = True
    # ground and road
    tone[HY:] = 0.0
    for y in range(HY, H):
        t = (y - HY) / (H - HY)
        hw = 6 + 104 * t
        x0, x1 = int(150 - hw), int(150 + hw)
        tone[y, max(x0, 0):min(x1, W)] = 0.07 + 0.10 * t
        for x in (x0, x1):
            if 0 <= x < W:
                ink[y, x] = True
        if t > 0.02 and ((1 / t) * 0.9 - ph) % 1 < 0.45:
            w = max(1, int(3 * t))
            ink[y, 150 - w // 2:150 + w // 2 + 1] = True
    # car (rear view) in the right lane
    cx, cy = 178, 92
    tone[cy - 12:cy - 5, cx - 7:cx + 8] = 0.30
    tone[cy - 5:cy + 2, cx - 12:cx + 13] = 0.80
    ink[cy - 12, cx - 7:cx + 8] = True
    ink[cy - 5, cx - 12:cx + 13] = True
    ink[cy + 2, cx - 12:cx + 13] = True
    ink[cy - 3:cy - 1, cx - 10:cx - 7] = True
    ink[cy - 3:cy - 1, cx + 8:cx + 11] = True
    tone[cy + 2:cy + 4, cx - 10:cx - 6] = 0.0
    tone[cy + 2:cy + 4, cx + 7:cx + 11] = 0.0
    # drone, bobbing
    dy = 2.2 * math.sin(2 * math.pi * ph)
    dcx, dcy = 74, 30 + dy
    drone(tone, ink, dcx, int(dcy), f)
    # scan band
    sy = int(ph * (H + 12)) - 6
    if 0 <= sy < H - 1:
        tone[sy:sy + 2] = np.clip(tone[sy:sy + 2] + 0.25, 0, 1)
    bits = dither(np.clip(tone, 0, 1)) | ink
    # detection boxes on top
    conf_c = ("0.96", "0.97", "0.98", "0.97")[(f // 5) % 4]
    box(bits, cx - 17, cy - 19, cx + 17, cy + 8, "car " + conf_c, True)
    box(bits, int(dcx) - 33, int(dcy) - 16, int(dcx) + 33, int(dcy) + 14, "uav 0.99", True)
    return bits


def to_img(bits, theme):
    bg, fg = THEMES[theme]
    im = Image.fromarray((bits * 255).astype(np.uint8), "L").resize((W * S, H * S), Image.NEAREST)
    p = Image.new("P", im.size)
    p.putpalette(list(bg) + list(fg) + [0] * 762)
    p.paste(im.point(lambda v: 1 if v > 127 else 0))
    return p


def drone_still(theme):
    w, h, s = 110, 80, 4
    tone = np.zeros((h, w)); ink = np.zeros((h, w), bool)
    # soft ground shadow
    yy, xx = np.mgrid[0:h, 0:w]
    sh = ((xx - 55) / 34.0) ** 2 + ((yy - 70) / 4.0) ** 2 < 1
    tone[sh] = 0.22
    drone(tone, ink, 55, 34, 0, scale=1.5)
    bits = dither(np.clip(tone, 0, 1)) | ink
    bg, fg = THEMES[theme]
    im = Image.fromarray((bits * 255).astype(np.uint8), "L").resize((w * s, h * s), Image.NEAREST)
    p = Image.new("P", im.size); p.putpalette(list(bg) + list(fg) + [0] * 762)
    p.paste(im.point(lambda v: 1 if v > 127 else 0))
    return p


os.makedirs(out, exist_ok=True)
frames_bits = [frame(f) for f in range(N)]
for th in THEMES:
    fr = [to_img(b, th) for b in frames_bits]
    fr[0].save(os.path.join(out, f"hero{th}.gif"), save_all=True, append_images=fr[1:], duration=90, loop=0, optimize=True)
    drone_still(th).save(os.path.join(out, f"drone{th}.png"), optimize=True)
print("ok")
