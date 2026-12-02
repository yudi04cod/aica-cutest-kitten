#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown — deterministic kitten generator.

Draws a single endearing kitten picture with Pillow only (no randomness,
no network, no external assets) and writes it to /output/entry.png.

Scene: a tiny orange tabby kitten sitting on a soft cushion in warm
morning light, big amber eyes looking straight at the viewer, a small
red yarn ball beside its paws and two little hearts floating above.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
OUT = "/output/entry.png"


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bottom):
    """Vertical gradient image."""
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(size[1]):
        c = lerp(top, bottom, y / max(1, size[1] - 1))
        for x in range(size[0]):
            px[x, y] = c
    return img


def soft_circle(draw, cx, cy, r, fill, outline=None, width=1):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=outline, width=width)


def draw_background(img):
    """Warm peach morning light with soft bokeh dots and a sun glow."""
    bg = vgrad((W, H), (255, 214, 170), (255, 178, 140))
    img.paste(bg, (0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    soft_circle(gd, 800, 170, 260, (255, 240, 200, 90))
    soft_circle(gd, 800, 170, 170, (255, 246, 220, 110))
    soft_circle(gd, 800, 170, 95, (255, 252, 240, 130))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))

    d = ImageDraw.Draw(img, "RGBA")
    # soft bokeh dots, fixed positions
    for (x, y, r, a) in [
        (150, 180, 26, 46), (250, 110, 16, 40), (90, 330, 20, 38),
        (900, 420, 18, 36), (950, 240, 24, 42), (700, 90, 14, 34),
        (420, 80, 12, 30), (60, 560, 15, 30),
    ]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 235, a))
    # floor band
    d.rectangle([0, 830, W, H], fill=(238, 178, 138, 255))
    d.rectangle([0, 830, W, 838], fill=(226, 158, 118, 255))


def draw_cushion(d):
    """Round rose cushion the kitten sits on."""
    d.ellipse([180, 760, 844, 950], fill=(232, 122, 140))
    d.ellipse([200, 772, 824, 918], fill=(244, 150, 165))
    d.ellipse([230, 786, 794, 900], fill=(250, 172, 184))
    # cushion stitching dashes
    for x in range(250, 780, 46):
        d.line([x, 905, x + 24, 905], fill=(214, 96, 116), width=4)


def draw_yarn_ball(d, cx, cy, r):
    """Small red yarn ball with wrapped strands and a loose thread."""
    soft_circle(d, cx, cy, r, (214, 48, 63))
    d.arc([cx - r, cy - r, cx + r, cy + r], 20, 160, fill=(168, 24, 40), width=5)
    d.arc([cx - r, cy - r, cx + r, cy + r], 200, 330, fill=(168, 24, 40), width=5)
    d.arc([cx - r + 10, cy - r + 14, cx + r - 10, cy + r - 6], 300, 60, fill=(240, 110, 125), width=4)
    d.arc([cx - r + 16, cy - r + 4, cx + r - 8, cy + r - 14], 110, 250, fill=(240, 110, 125), width=4)
    # loose thread curling toward the kitten
    pts = []
    for i in range(41):
        t = i / 40
        pts.append((cx + r * 0.7 + t * 150, cy + r * 0.5 + 26 * math.sin(t * 5.2) - t * 18))
    d.line(pts, fill=(214, 48, 63), width=5, joint="curve")


def draw_heart(d, cx, cy, s, fill):
    """Small heart centred at (cx, cy), size s."""
    d.ellipse([cx - s, cy - s * 0.9, cx - s * 0.05, cy + s * 0.1], fill=fill)
    d.ellipse([cx + s * 0.05, cy - s * 0.9, cx + s, cy + s * 0.1], fill=fill)
    d.polygon([(cx - s, cy - s * 0.15), (cx + s, cy - s * 0.15), (cx, cy + s)], fill=fill)


def draw_kitten(d):
    """Front-facing orange tabby kitten, sitting, looking at the viewer."""
    # tail curled around the right side, base tucked behind the body
    d.arc([640, 700, 900, 920], 180, 20, fill=(232, 138, 54), width=52)
    d.arc([640, 700, 900, 920], 230, 330, fill=(196, 102, 34), width=52)
    # body (top tucks under the head so they connect)
    d.ellipse([330, 590, 694, 900], fill=(246, 164, 82))
    # cream belly patch
    d.ellipse([420, 690, 604, 900], fill=(255, 224, 178))
    # tabby stripes on body
    for (x0, y0, x1, y1) in [(360, 700, 470, 730), (360, 760, 470, 790),
                             (556, 700, 664, 730), (556, 760, 664, 790)]:
        d.arc([x0, y0, x1, y1], 180, 360, fill=(214, 120, 44), width=10)
    # hind paws peeking out at the base
    d.ellipse([330, 830, 430, 890], fill=(246, 164, 82))
    d.ellipse([594, 830, 694, 890], fill=(246, 164, 82))
    d.ellipse([348, 838, 412, 884], fill=(255, 224, 178))
    d.ellipse([612, 838, 676, 884], fill=(255, 224, 178))

    # ears (behind head)
    d.polygon([(348, 330), (392, 190), (468, 300)], fill=(246, 164, 82))
    d.polygon([(676, 330), (632, 190), (556, 300)], fill=(246, 164, 82))
    d.polygon([(372, 310), (398, 224), (446, 292)], fill=(255, 150, 160))
    d.polygon([(652, 310), (626, 224), (578, 292)], fill=(255, 150, 160))
    # ear stripes
    d.line([380, 250, 420, 285], fill=(214, 120, 44), width=7)
    d.line([644, 250, 604, 285], fill=(214, 120, 44), width=7)

    # head
    d.ellipse([300, 250, 724, 620], fill=(246, 164, 82))
    # forehead tabby stripes
    for (x0, y0, x1, y1) in [(452, 262, 512, 330), (512, 262, 572, 330)]:
        d.arc([x0, y0, x1, y1], 90, 270, fill=(214, 120, 44), width=9)
    d.arc([400, 262, 470, 330], 60, 300, fill=(214, 120, 44), width=8)
    d.arc([554, 262, 624, 330], 240, 120, fill=(214, 120, 44), width=8)
    # cheek fluff
    d.ellipse([300, 470, 400, 580], fill=(255, 224, 178))
    d.ellipse([624, 470, 724, 580], fill=(255, 224, 178))

    # big amber eyes
    for cx in (410, 614):
        soft_circle(d, cx, 452, 62, (255, 255, 255))
        soft_circle(d, cx, 452, 48, (176, 96, 26))
        soft_circle(d, cx, 452, 40, (226, 140, 40))
        soft_circle(d, cx, 452, 26, (58, 32, 18))
        soft_circle(d, cx - 14, 438, 12, (255, 255, 255))
        soft_circle(d, cx + 12, 464, 6, (255, 255, 255))

    # tiny pink nose + mouth
    d.polygon([(498, 520), (526, 520), (512, 542)], fill=(232, 92, 110))
    d.arc([472, 538, 512, 576], 10, 170, fill=(120, 60, 40), width=5)
    d.arc([512, 538, 552, 576], 10, 170, fill=(120, 60, 40), width=5)
    # blush
    d.ellipse([348, 520, 398, 548], fill=(255, 150, 140))
    d.ellipse([626, 520, 676, 548], fill=(255, 150, 140))

    # whiskers
    for (x0, y0, x1, y1) in [
        (330, 500, 220, 478), (332, 528, 226, 528), (330, 556, 224, 578),
        (694, 500, 804, 478), (692, 528, 798, 528), (694, 556, 800, 578),
    ]:
        d.line([x0, y0, x1, y1], fill=(255, 240, 220), width=4)

    # front paws together in front
    d.ellipse([430, 800, 512, 884], fill=(246, 164, 82))
    d.ellipse([512, 800, 594, 884], fill=(246, 164, 82))
    d.ellipse([448, 824, 500, 872], fill=(255, 224, 178))
    d.ellipse([524, 824, 576, 872], fill=(255, 224, 178))
    # toe lines
    d.line([478, 838, 478, 868], fill=(214, 120, 44), width=4)
    d.line([546, 838, 546, 868], fill=(214, 120, 44), width=4)


def main():
    img = Image.new("RGB", (W, H), (255, 214, 170))
    draw_background(img)
    d = ImageDraw.Draw(img, "RGBA")
    draw_cushion(d)
    draw_yarn_ball(d, 208, 862, 52)
    draw_kitten(d)
    # floating hearts above the kitten
    draw_heart(d, 268, 210, 26, (232, 92, 110))
    draw_heart(d, 758, 250, 20, (244, 150, 165))
    draw_heart(d, 830, 150, 15, (232, 92, 110))

    # gentle vignette to make the kitten pop
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-160, -160, W + 160, H + 160], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(180))
    dark = Image.new("RGB", (W, H), (120, 60, 30))
    img = Image.composite(img, dark, vig)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} ({W}x{H})")


if __name__ == "__main__":
    main()
