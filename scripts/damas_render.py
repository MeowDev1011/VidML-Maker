import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FPS = 30
SCENES = [
    {"img": "dama_board.jpg",      "dur": 4.5, "dir": "in",  "accent": (110, 200, 255)},
    {"img": "dama_casual.jpg",     "dur": 4.5, "dir": "out", "accent": (255, 170, 80)},
    {"img": "dama_olimpiadas.jpg", "dur": 5.0, "dir": "in",  "accent": (170, 130, 255)},
    {"img": "dama_board.jpg",      "dur": 5.0, "dir": "out", "accent": (255, 120, 160)},
    {"img": "dama_cerebro.jpg",    "dur": 6.0, "dir": "in",  "accent": (120, 255, 200)},
]
CROSS = 0.6
DURATION = sum(s["dur"] for s in SCENES)
FRAMES = int(FPS * DURATION)
random.seed(7)

FONT_DIR = "/home/appuser/.local/lib/python3.12/site-packages/matplotlib/mpl-data/fonts/ttf/"
F_XBOLD = ImageFont.truetype(FONT_DIR + "DejaVuSans-Bold.ttf", 96)
F_BIG = ImageFont.truetype(FONT_DIR + "DejaVuSans-Bold.ttf", 72)
F_MED = ImageFont.truetype(FONT_DIR + "DejaVuSans-Bold.ttf", 52)
F_TAG = ImageFont.truetype(FONT_DIR + "DejaVuSansMono-Bold.ttf", 36)

def cover_crop(img, w, h):
    sw, sh = img.size
    scale = max(w / sw, h / sh)
    img = img.resize((int(sw * scale) + 2, int(sh * scale) + 2), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))

BGS = {s["img"]: cover_crop(Image.open(s["img"]).convert("RGB"), W, H) for s in SCENES}

def ease_out(t):
    return 1 - (1 - t) ** 3

def glow_text(ov, text, font, center, fill, glow_color, radius, spacing=0):
    d = ImageDraw.Draw(ov)
    if spacing:
        widths = [d.textlength(c, font=font) + spacing for c in text]
        total = sum(widths) - spacing
        x = center[0] - total / 2
        pos = []
        for c in text:
            pos.append((c, x))
            x += d.textlength(c, font=font) + spacing
    else:
        pos = [(text, center[0])]
    for r in [radius * 3, radius * 2, radius]:
        g = Image.new("RGBA", ov.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text(center, text if not spacing else "", font=font, fill=glow_color)
        gd = ImageDraw.Draw(g)
        for c, cx in pos:
            gd.text((cx, center[1]), c, font=font, fill=glow_color, anchor="lm" if spacing else "la")
        ov.alpha_composite(g.filter(ImageFilter.GaussianBlur(r)))
    for c, cx in pos:
        d.text((cx, center[1]), c, font=font, fill=fill, anchor="lm" if spacing else "la")

particles = [{
    "x": random.uniform(0, W), "y": random.uniform(0, H),
    "r": random.uniform(1.5, 4.5), "spd": random.uniform(20, 90),
    "c": random.choice([(255, 255, 255), (120, 200, 255), (255, 180, 120)]),
    "ph": random.uniform(0, math.tau),
} for _ in range(70)]

def base_frame(scene, lt, t):
    bg = BGS[scene["img"]]
    if scene["dir"] == "in":
        zoom = 1.30 - 0.24 * ease_out(min(1.0, lt / scene["dur"]))
    else:
        zoom = 1.06 + 0.24 * ease_out(min(1.0, lt / scene["dur"]))
    zw, zh = int(W / zoom), int(H / zoom)
    x0 = int(W / 2 - zw / 2 + math.sin(t * 1.7) * 14)
    y0 = int(H / 2 - zh / 2 - 40 * ease_out(min(1.0, t / DURATION)))
    fr = bg.crop((x0, y0, x0 + zw, y0 + zh)).resize((W, H), Image.BILINEAR)

    arr = np.asarray(fr).astype(np.float32)
    ac = scene["accent"]
    arr[..., 0] = arr[..., 0] * 0.88 + ac[0] * 0.04
    arr[..., 1] = arr[..., 1] * 0.94 + ac[1] * 0.03
    arr[..., 2] = arr[..., 2] * 1.12 + ac[2] * 0.05
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2) / (W * 0.72)
    arr *= np.clip(1.0 - 0.5 * dist ** 2.2, 0.35, 1.0)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def overlay(scene, lt, t, idx):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    ac = scene["accent"] + (255,)
    ap = min(1.0, lt / 0.6)

    grd = ImageDraw.Draw(ov)
    for i in range(H):
        a = int(150 * max(0.0, i / H - 0.40) ** 1.2)
        grd.line([(0, i), (W, i)], fill=(4, 2, 14, a))
    for i in range(int(H * 0.35)):
        a = int(120 * max(0.0, 1 - i / (H * 0.35)) ** 1.5)
        grd.line([(0, i), (W, i)], fill=(4, 2, 14, a))
    d = ImageDraw.Draw(ov)

    for p in particles:
        y = (p["y"] - p["spd"] * t) % (H + 40) - 20
        a = int(90 + 90 * math.sin(p["ph"] + t * 3))
        if a > 0:
            d.ellipse([p["x"] - p["r"], y - p["r"], p["x"] + p["r"], y + p["r"]],
                      fill=p["c"] + (a,))

    if idx == 0:
        if ap > 0:
            a = int(255 * ease_out(ap))
            glow_text(ov, "\u00bfPOR QU\u00c9 LAS", F_XBOLD, (W // 2, 300),
                      (255, 255, 255, a), ac[:3] + (a // 2,), 6, spacing=2)
        a2 = min(1.0, max(0.0, (lt - 0.9) / 0.7))
        if a2 > 0:
            a = int(255 * ease_out(a2))
            glow_text(ov, "DAMAS", F_XBOLD, (W // 2, 420),
                      (255, 210, 70, a), (255, 150, 30, a // 2,), 7, spacing=16)
        a3 = min(1.0, max(0.0, (lt - 1.8) / 0.7))
        if a3 > 0:
            a = int(255 * ease_out(a3))
            glow_text(ov, "NO SON DEPORTE?", F_MED, (W // 2, 530),
                      (255, 90, 110, a), (255, 40, 80, a // 2,), 5, spacing=3)
    else:
        a = int(255 * ease_out(ap))
        tag = ["", "RAZ\u00d3N 1", "RAZ\u00d3N 2", "RAZ\u00d3N 3", "EL GIRO"][idx]
        tw = d.textlength(tag, font=F_TAG)
        pad = 24
        bx0, by0 = W // 2 - tw / 2 - pad, 250
        d.rounded_rectangle([bx0, by0, bx0 + tw + 2 * pad, by0 + 60], radius=30,
                            outline=ac, width=3, fill=(15, 15, 40, int(160 * ap)))
        d.text((W // 2, by0 + 30), tag, font=F_TAG, fill=ac, anchor="mm")

    lines = {
        1: [(F_BIG, "CERO EXIGENCIA", (255, 255, 255)), (F_BIG, "F\u00cdSICA", (255, 200, 70)),
            (F_MED, "Se juega sentado, sin sudar", (215, 220, 235)),
            (F_MED, "y sin mover una sola pierna", (215, 220, 235))],
        2: [(F_BIG, "NO EST\u00c1 EN EL", (255, 255, 255)), (F_BIG, "COMIT\u00c9 OL\u00cdMPICO", (200, 150, 255)),
            (F_MED, "El ajedrez s\u00ed es reconocido", (215, 220, 235)),
            (F_MED, "por el COI... desde 1999.", (215, 220, 235)),
            (F_MED, "Las damas a\u00fan esperan", (215, 220, 235))],
        3: [(F_BIG, "EL MUNDO LA VE", (255, 255, 255)), (F_BIG, "COMO UN JUEGO", (255, 120, 160)),
            (F_MED, "Es entretenimiento de mesa:", (215, 220, 235)),
            (F_MED, "parque, casa, recreo...", (215, 220, 235)),
            (F_MED, "no una competencia atl\u00e9tica", (215, 220, 235))],
        4: [(F_BIG, "PERO... OJO \ud83e\udde0", (255, 255, 255)),
            (F_MED, "Calcula jugadas 10 movimientos", (215, 220, 235)),
            (F_MED, "adelante: hay quienes la llaman", (215, 220, 235)),
            (F_BIG, "DEPORTE MENTAL", (120, 255, 200))],
    }
    if idx in lines:
        y = 700
        for i, (fnt, txt, col) in enumerate(lines[idx]):
            aa = min(1.0, max(0.0, (lt - 0.5 - i * 0.25) / 0.55))
            if aa > 0:
                al = int(255 * ease_out(aa))
                yoff = int((1 - ease_out(aa)) * 40)
                if idx == 4 and txt == "DEPORTE MENTAL":
                    glow_text(ov, txt, fnt, (W // 2, y + yoff), col + (al,), (40, 200, 150, al // 2), 7, spacing=3)
                else:
                    d.text((W // 2, y + yoff), txt, font=fnt, fill=col + (al,), anchor="mm")
            y += 95 if fnt is F_MED else 115

    if idx == 4:
        aa = min(1.0, max(0.0, (lt - 2.8) / 0.6))
        if aa > 0:
            al = int(255 * ease_out(aa))
            d.rounded_rectangle([90, 1560, W - 90, 1700], radius=40,
                                outline=(120, 255, 200, al), width=4,
                                fill=(10, 40, 35, int(al * 0.6)))
            d.text((W // 2, 1610), "\u00bfT\u00da QU\u00c9 CREES?", font=F_BIG,
                   fill=(255, 255, 255, al), anchor="mm")
            d.text((W // 2, 1668), "D\u00e9jalo en comentarios \ud83d\udc47", font=F_TAG,
                   fill=(150, 230, 205, al), anchor="mm")

    if idx == 4:
        aa = min(1.0, max(0.0, (lt - 3.6) / 0.6))
        if aa > 0:
            d.text((W // 2, 1770), "#Damas #DeporteMental #Checkers", font=F_TAG,
                   fill=(150, 210, 255, int(200 * ease_out(aa))), anchor="mm")

    d.rectangle([0, H - 14, int(W * min(1.0, t / DURATION)), H], fill=ac)
    return ov

def scene_at(t):
    acc = 0.0
    for i, s in enumerate(SCENES):
        if t < acc + s["dur"] or i == len(SCENES) - 1:
            return i, t - acc
        acc += s["dur"]

def frame_at(t):
    idx, lt = scene_at(t)
    fr = base_frame(SCENES[idx], lt, t).convert("RGBA")
    ov = overlay(SCENES[idx], lt, t, idx)
    fr = Image.alpha_composite(fr, ov)
    if idx > 0 and lt < CROSS:
        p, plt = scene_at(t - SCENES[idx - 1]["dur"])
        prev = Image.alpha_composite(base_frame(SCENES[idx - 1], plt, t).convert("RGBA"),
                                     overlay(SCENES[idx - 1], plt, t, idx - 1))
        fr = Image.blend(prev, fr, ease_out(lt / CROSS))
    return fr.convert("RGB")

import imageio
writer = imageio.get_writer(
    "damas_deporte.mp4", fps=FPS, codec="libx264", quality=8, macro_block_size=None,
    ffmpeg_params=["-pix_fmt", "yuv420p", "-movflags", "+faststart", "-profile:v", "high"],
)
for f in range(FRAMES):
    writer.append_data(np.asarray(frame_at(f / FPS)))
    if f % 120 == 0:
        print(f"frame {f}/{FRAMES}")
writer.close()
print("VIDEO DAMAS LISTO:", round(DURATION, 1), "s,", FRAMES, "frames")
