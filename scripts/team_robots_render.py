import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FPS = 30
DURATION = 10.0
FRAMES = int(FPS * DURATION)
random.seed(42)

FONT_DIR = "/home/appuser/.local/lib/python3.12/site-packages/matplotlib/mpl-data/fonts/ttf/"
FONT_BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
FONT_MONO = FONT_DIR + "DejaVuSansMono-Bold.ttf"

base = Image.open("robot.jpg").convert("RGB")

def cover_crop(img, w, h):
    sw, sh = img.size
    scale = max(w / sw, h / sh)
    nw, nh = int(sw * scale) + 2, int(sh * scale) + 2
    img = img.resize((nw, nh), Image.LANCZOS)
    x, y = (nw - w) // 2, (nh - h) // 2
    return img.crop((x, y, x + w, y + h))

bg = cover_crop(base, W, H)

def ease_out(t):
    return 1 - (1 - t) ** 3

def glow_text(ov, text, font, center, fill, glow_color, glow_radius, letter_spacing=0):
    size = ov.size
    draw_layer = ImageDraw.Draw(ov)
    if letter_spacing:
        widths = [draw_layer.textlength(ch, font=font) + letter_spacing for ch in text]
        total = sum(widths) - letter_spacing
        x = center[0] - total / 2
        positions = []
        for ch in text:
            positions.append((ch, x))
            x += draw_layer.textlength(ch, font=font) + letter_spacing
        for pass_i, r in enumerate([glow_radius * 3, glow_radius * 2, glow_radius]):
            g = Image.new("RGBA", size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(g)
            for ch, cx in positions:
                gd.text((cx, center[1]), ch, font=font, fill=glow_color)
            g = g.filter(ImageFilter.GaussianBlur(r))
            ov.alpha_composite(g)
        for ch, cx in positions:
            draw_layer.text((cx, center[1]), ch, font=font, fill=fill)
    else:
        for r in [glow_radius * 3, glow_radius * 2, glow_radius]:
            g = Image.new("RGBA", size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(g)
            gd.text(center, text, font=font, fill=glow_color)
            g = g.filter(ImageFilter.GaussianBlur(r))
            ov.alpha_composite(g)
        draw_layer.text(center, text, font=font, fill=fill)

particles = []
for _ in range(90):
    particles.append({
        "x": random.uniform(0, W),
        "y": random.uniform(0, H),
        "r": random.uniform(1.5, 5.0),
        "spd": random.uniform(25, 120),
        "hue": random.choice([(80, 200, 255), (180, 120, 255), (255, 255, 255)]),
        "ph": random.uniform(0, math.tau),
    })

scan = Image.open("robot.jpg").convert("RGB")

import imageio
writer = imageio.get_writer(
    "team_robots_legends.mp4", fps=FPS, codec="libx264",
    quality=8, macro_block_size=None,
    ffmpeg_params=["-pix_fmt", "yuv420p", "-movflags", "+faststart", "-profile:v", "high"],
)
for f in range(FRAMES):
    t = f / FRAMES
    ts = f / FPS

    zoom = 1.08 + 0.22 * ease_out(t)
    zw, zh = int(W / zoom), int(H / zoom)
    cx = W / 2 + math.sin(t * 2.2) * 18
    cy = H / 2 - 60 * ease_out(t)
    x0 = int(cx - zw / 2); y0 = int(cy - zh / 2)
    frame = bg.crop((x0, y0, x0 + zw, y0 + zh)).resize((W, H), Image.BILINEAR)

    strobe = max(0.0, 1.0 - ts * 3.0)
    if strobe > 0:
        frame = Image.blend(frame, Image.new("RGB", (W, H), (10, 8, 30)), strobe * 0.9)

    arr = np.asarray(frame).astype(np.float32)
    arr[..., 0] *= 0.82
    arr[..., 1] *= 0.92
    arr[..., 2] *= 1.18
    arr = np.clip(arr, 0, 255)
    frame = Image.fromarray(arr.astype(np.uint8))

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)

    for p in particles:
        y = (p["y"] - p["spd"] * ts) % (H + 40) - 20
        a = int(120 + 100 * math.sin(p["ph"] + ts * 3))
        if a > 0:
            od.ellipse([p["x"] - p["r"], y - p["r"], p["x"] + p["r"], y + p["r"]],
                       fill=p["hue"] + (a,))

    grd = ImageDraw.Draw(ov)
    for i in range(H):
        a = int(160 * max(0, (i / H - 0.45)) ** 1.2)
        grd.line([(0, i), (W, i)], fill=(5, 2, 18, a))
    od = ImageDraw.Draw(ov)

    f_title = ImageFont.truetype(FONT_BOLD, 92)
    f_sub = ImageFont.truetype(FONT_BOLD, 44)
    f_tag = ImageFont.truetype(FONT_MONO, 34)

    a1 = min(1.0, max(0.0, (ts - 0.6) / 0.7))
    if a1 > 0:
        sl = "TEAM ROBOTS"
        al = int(255 * ease_out(a1))
        ybase = int(280 + (1 - ease_out(a1)) * 60)
        glow_text(ov, sl, f_title, (W // 2, ybase), (255, 255, 255, al), (120, 190, 255, al // 2), 6, letter_spacing=6)

    a2 = min(1.0, max(0.0, (ts - 1.3) / 0.7))
    if a2 > 0:
        al = int(255 * ease_out(a2))
        ybase = int(400 + (1 - ease_out(a2)) * 60)
        glow_text(ov, "LEGENDS", f_title, (W // 2, ybase), (255, 215, 80, al), (255, 170, 40, al // 2), 6, letter_spacing=14)

    a3 = min(1.0, max(0.0, (ts - 2.2) / 0.7))
    if a3 > 0:
        al = int(220 * ease_out(a3))
        od.text((W // 2, 530), "FUSAMO  \u2022  IRON ACRESS", font=f_sub,
                fill=(220, 225, 255, al), anchor="mm")

    a4 = min(1.0, max(0.0, (ts - 3.2) / 0.7))
    if a4 > 0:
        al = int(235 * ease_out(a4))
        txt = "XRP  BOOTCAMP"
        tw = od.textlength(txt, font=f_tag)
        pad = 26
        bx0, by0 = W // 2 - tw / 2 - pad, 600
        od.rounded_rectangle([bx0, by0, bx0 + tw + 2 * pad, by0 + 66], radius=33,
                             outline=(110, 200, 255, al), width=3,
                             fill=(20, 40, 90, int(al * 0.55)))
        od.text((W // 2, by0 + 33), txt, font=f_tag, fill=(190, 230, 255, al), anchor="mm")

    a5 = min(1.0, max(0.0, (ts - 6.0) / 0.6))
    if a5 > 0:
        al = int(255 * ease_out(a5))
        glow_text(ov, "HECHO CON IA", f_sub, (W // 2, 1640), (255, 255, 255, al), (255, 90, 160, al // 2), 5, letter_spacing=4)
        od.text((W // 2, 1712), "#TeamRobotsLegends", font=f_tag,
                fill=(150, 210, 255, int(al * 0.85)), anchor="mm")

    frame = Image.alpha_composite(frame.convert("RGBA"), ov).convert("RGB")

    va = np.asarray(frame).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2) / (W * 0.72)
    vig = np.clip(1.0 - 0.55 * d ** 2.2, 0.35, 1.0)[..., None]
    va *= vig
    frame = Image.fromarray(np.clip(va, 0, 255).astype(np.uint8))

    writer.append_data(np.asarray(frame))
    if f % 60 == 0:
        print(f"frame {f}/{FRAMES}")

writer.close()
print("VIDEO LISTO")
