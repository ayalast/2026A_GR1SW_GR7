"""Menu de pausa Backrooms: 5 botones (incl. MODO ADMIRACION rojo) + VOLUMEN con tracks dorados."""
from PIL import Image, ImageDraw, ImageFont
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
RED_EDGE = (196, 48, 48)
RED_DIM = (120, 32, 32)
BTN_ADM_BG = (32, 14, 14)
TRACK_BG = (22, 20, 16)
TRACK_EDGE = (160, 135, 70)

# Layout (ny 0..1 top-origin) — debe coincidir con main.cpp
BTN_YS = [0.28, 0.355, 0.43, 0.505, 0.58]
VOL_TITLE_Y = 0.655
SLIDER_YS = [0.71, 0.77, 0.83]
TRACK_X0, TRACK_X1 = 0.40, 0.74
LABEL_X = 0.37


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


def grain(img, amount=12):
    rnd = Image.new("RGB", img.size)
    px = rnd.load()
    random.seed(7)
    for y in range(0, img.size[1], 2):
        for x in range(0, img.size[0], 2):
            v = random.randint(0, amount)
            for dx in (0, 1):
                for dy in (0, 1):
                    if x + dx < img.size[0] and y + dy < img.size[1]:
                        px[x + dx, y + dy] = (v, v, v)
    return Image.blend(img.convert("RGB"), rnd, 0.06)


def draw_frame(d):
    m = 48
    d.rectangle([m, m, W - m, H - m], outline=GOLD_DIM, width=1)
    L = 70
    pts = [
        [(m, m), (m + L, m)], [(m, m), (m, m + L)],
        [(W - m, m), (W - m - L, m)], [(W - m, m), (W - m, m + L)],
        [(m, H - m), (m + L, H - m)], [(m, H - m), (m, H - m - L)],
        [(W - m, H - m), (W - m - L, H - m)], [(W - m, H - m), (W - m, H - m - L)],
    ]
    for a, b in pts:
        d.line([a, b], fill=GOLD, width=2)


def draw_button(d, cy, text, font, kind="gold"):
    """kind: gold | dark | admiracion (borde rojo)"""
    bw, bh = 460, 54
    x0 = W // 2 - bw // 2
    y0 = cy - bh // 2
    if kind == "admiracion":
        edge, bg, fill = RED_EDGE, BTN_ADM_BG, (230, 180, 180)
        d.rounded_rectangle([x0 - 3, y0 - 3, x0 + bw + 3, y0 + bh + 3], radius=5, outline=edge, width=3)
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=3, fill=bg, outline=RED_DIM, width=1)
        d.text((W // 2, cy), text, fill=fill, font=font, anchor="mm")
    elif kind == "gold":
        d.rounded_rectangle([x0 - 2, y0 - 2, x0 + bw + 2, y0 + bh + 2], radius=4, outline=BTN_EDGE, width=2)
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=3, fill=BTN_GOLD_BG, outline=GOLD_DIM, width=1)
        d.text((W // 2, cy), text, fill=GOLD, font=font, anchor="mm")
    else:
        d.rounded_rectangle([x0 - 2, y0 - 2, x0 + bw + 2, y0 + bh + 2], radius=4, outline=BTN_EDGE, width=2)
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=3, fill=BTN_DARK_BG, outline=GOLD_DIM, width=1)
        d.text((W // 2, cy), text, fill=CREAM, font=font, anchor="mm")


def draw_volume_row(d, cy, label, font_label):
    label_x = int(W * LABEL_X)
    track_x0 = int(W * TRACK_X0)
    track_x1 = int(W * TRACK_X1)
    th = 16
    y0 = cy - th // 2
    d.text((label_x, cy), label, fill=GOLD, font=font_label, anchor="rm")
    # Track estilo boton (borde dorado + interior oscuro); el fill lo pinta el juego
    d.rounded_rectangle(
        [track_x0 - 2, y0 - 2, track_x1 + 2, y0 + th + 2],
        radius=4, outline=BTN_EDGE, width=2,
    )
    d.rounded_rectangle([track_x0, y0, track_x1, y0 + th], radius=3, fill=TRACK_BG, outline=GOLD_DIM, width=1)


def make_pause(path, light_label, subtitle):
    img = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(img)

    for i in range(0, 360, 4):
        a = int(8 + i * 0.035)
        c = (a, max(0, a - 1), max(0, a - 3))
        d.ellipse(
            [W // 2 - 680 - i, H // 2 - 400 - i, W // 2 + 680 + i, H // 2 + 400 + i],
            outline=c,
        )

    draw_frame(d)

    reg, bold = try_fonts()
    f_title = load_font(bold or reg, 78)
    f_sub = load_font(reg, 24)
    f_btn = load_font(bold or reg, 26)
    f_hint = load_font(reg, 17)
    f_vol = load_font(bold or reg, 18)
    f_sec = load_font(reg, 17)
    f_foot = load_font(reg, 15)

    d.text((W // 2, 130), "BACKROOMS", fill=GOLD, font=f_title, anchor="mm")
    d.text((W // 2, 180), "PAUSA", fill=GRAY, font=f_sub, anchor="mm")
    d.line([(W // 2 - 32, 198), (W // 2 + 32, 198)], fill=GOLD_DIM, width=1)
    d.text((W // 2, 220), subtitle, fill=GRAY, font=f_hint, anchor="mm")

    # 5 botones
    buttons = [
        (BTN_YS[0], "CONTINUAR", "gold"),
        (BTN_YS[1], light_label, "gold"),
        (BTN_YS[2], "MODO ADMIRACION", "admiracion"),
        (BTN_YS[3], "REINICIAR", "dark"),
        (BTN_YS[4], "SALIR", "dark"),
    ]
    for cyf, label, kind in buttons:
        draw_button(d, int(H * cyf), label, f_btn, kind)

    # Seccion volumen
    d.line([(W // 2 - 300, int(H * 0.625)), (W // 2 + 300, int(H * 0.625))], fill=GOLD_DIM, width=1)
    d.text((W // 2, int(H * VOL_TITLE_Y)), "VOLUMEN", fill=GOLD, font=f_sec, anchor="mm")

    for cyf, lab in zip(SLIDER_YS, ("MASTER", "MUSICA", "EFECTOS")):
        draw_volume_row(d, int(H * cyf), lab, f_vol)

    d.text(
        (W // 2, int(H * 0.885)),
        "MASTER = todo   ·   MUSICA = BGM   ·   EFECTOS = pasos, linterna, voces",
        fill=GRAY, font=f_foot, anchor="mm",
    )
    d.text(
        (W // 2, int(H * 0.925)),
        "Enter = Continuar  ·  L = Luces  ·  M = Admiracion  ·  R = Reiniciar  ·  Esc = Continuar",
        fill=(90, 85, 75), font=f_foot, anchor="mm",
    )
    d.text(
        (W // 2, int(H * 0.955)),
        "EPN  ·  Sistemas  ·  Grupo 7",
        fill=(55, 50, 44), font=f_foot, anchor="mm",
    )

    img = grain(img, 11)
    img.save(path, quality=95)
    print("wrote", path)


make_pause(os.path.join(out_dir, "menu_pause.png"), "APAGAR LUCES", "todavia hay luz... por ahora")
make_pause(
    os.path.join(out_dir, "menu_pause_lights_off.png"),
    "ENCENDER LUCES",
    "oscuridad total  ·  usa la linterna (F)",
)
print("done")
print("BTN_YS", BTN_YS)
print("SLIDER_YS", SLIDER_YS, "TRACK", TRACK_X0, TRACK_X1)
