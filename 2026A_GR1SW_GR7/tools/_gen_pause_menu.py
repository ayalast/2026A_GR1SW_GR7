"""Genera menu de pausa estilo horror Backrooms (como splash / menu_start)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import random

out_dir = os.path.join(os.path.dirname(__file__), "..", "textures")
os.makedirs(out_dir, exist_ok=True)

W, H = 1920, 1080
GOLD = (212, 185, 110)
GOLD_DIM = (140, 120, 70)
CREAM = (220, 210, 175)
GRAY = (120, 115, 105)
DARK = (10, 9, 7)
BTN_GOLD_BG = (48, 42, 22)
BTN_DARK_BG = (22, 20, 18)
BTN_EDGE = (180, 150, 70)


def try_fonts():
    candidates = [
        ("C:/Windows/Fonts/georgia.ttf", "C:/Windows/Fonts/georgiab.ttf"),
        ("C:/Windows/Fonts/times.ttf", "C:/Windows/Fonts/timesbd.ttf"),
        ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
    ]
    for reg, bold in candidates:
        if os.path.exists(reg):
            return reg, bold if os.path.exists(bold) else reg
    return None, None


def load_font(path, size):
    if path:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    return ImageFont.load_default()


def grain(img, amount=18):
    rnd = Image.new("RGB", img.size)
    px = rnd.load()
    random.seed(7)
    for y in range(0, img.size[1], 2):
        for x in range(0, img.size[0], 2):
            v = random.randint(0, amount)
            px[x, y] = (v, v, v)
            if x + 1 < img.size[0]:
                px[x + 1, y] = (v, v, v)
            if y + 1 < img.size[1]:
                px[x, y + 1] = (v, v, v)
                if x + 1 < img.size[0]:
                    px[x + 1, y + 1] = (v, v, v)
    return Image.blend(img.convert("RGB"), rnd, 0.07)


def draw_frame(d):
    m = 48
    # outer thin gold rect
    d.rectangle([m, m, W - m, H - m], outline=GOLD_DIM, width=1)
    # corner brackets
    L = 70
    t = 2
    corners = [
        (m, m, m + L, m, m, m + L),  # TL horizontal + vertical via lines
    ]
    pts = [
        # TL
        [(m, m), (m + L, m)],
        [(m, m), (m, m + L)],
        # TR
        [(W - m, m), (W - m - L, m)],
        [(W - m, m), (W - m, m + L)],
        # BL
        [(m, H - m), (m + L, H - m)],
        [(m, H - m), (m, H - m - L)],
        # BR
        [(W - m, H - m), (W - m - L, H - m)],
        [(W - m, H - m), (W - m, H - m - L)],
    ]
    for a, b in pts:
        d.line([a, b], fill=GOLD, width=2)


def draw_button(d, cy, text, primary, font):
    bw, bh = 420, 64
    x0 = W // 2 - bw // 2
    y0 = cy - bh // 2
    bg = BTN_GOLD_BG if primary else BTN_DARK_BG
    # outer gold rim
    d.rounded_rectangle([x0 - 2, y0 - 2, x0 + bw + 2, y0 + bh + 2], radius=4, outline=BTN_EDGE, width=2)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=3, fill=bg, outline=GOLD_DIM, width=1)
    d.text((W // 2, cy), text, fill=GOLD if primary else CREAM, font=font, anchor="mm")


def make_pause(path, light_label, subtitle="las luces no son eternas"):
    img = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(img)

    # soft vignette
    for i in range(0, 400, 4):
        a = int(8 + i * 0.04)
        c = (a, a - 1, max(0, a - 3))
        d.ellipse([W // 2 - 700 - i, H // 2 - 420 - i, W // 2 + 700 + i, H // 2 + 420 + i], outline=c)

    draw_frame(d)

    reg, bold = try_fonts()
    f_title = load_font(bold or reg, 92)
    f_sub = load_font(reg, 28)
    f_btn = load_font(bold or reg, 30)
    f_hint = load_font(reg, 20)
    f_foot = load_font(reg, 18)

    d.text((W // 2, 250), "BACKROOMS", fill=GOLD, font=f_title, anchor="mm")
    d.text((W // 2, 330), "PAUSA", fill=GRAY, font=f_sub, anchor="mm")
    d.line([(W // 2 - 40, 360), (W // 2 + 40, 360)], fill=GOLD_DIM, width=1)
    d.text((W // 2, 395), subtitle, fill=GRAY, font=f_hint, anchor="mm")

    # y fractions match hitboxes: 0.48, 0.56, 0.64, 0.72
    buttons = [
        (0.48, "CONTINUAR", True),
        (0.56, light_label, True),
        (0.64, "REINICIAR", False),
        (0.72, "SALIR", False),
    ]
    for cyf, label, primary in buttons:
        draw_button(d, int(H * cyf), label, primary, f_btn)

    d.line([(W // 2 - 280, int(H * 0.86)), (W // 2 + 280, int(H * 0.86))], fill=GOLD_DIM, width=1)
    d.text((W // 2, int(H * 0.90)), "Enter = Continuar  ·  L = Luces  ·  R = Reiniciar  ·  Esc = Continuar",
           fill=GRAY, font=f_foot, anchor="mm")
    d.text((W // 2, int(H * 0.935)), "EPN  ·  Sistemas  ·  Grupo 7", fill=(70, 65, 55), font=f_foot, anchor="mm")

    img = grain(img, 14)
    img.save(path, quality=95)
    print("wrote", path, img.size)


make_pause(os.path.join(out_dir, "menu_pause.png"), "APAGAR LUCES", "todavia hay luz... por ahora")
make_pause(os.path.join(out_dir, "menu_pause_lights_off.png"), "ENCENDER LUCES", "oscuridad total  ·  usa la linterna (F)")
print("done")
