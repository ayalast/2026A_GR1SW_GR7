"""Menu de pausa Backrooms: botones + seccion volumen etiquetada (tracks vacios; el fill se dibuja en el juego)."""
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
TRACK_BG = (28, 26, 22)
TRACK_EDGE = (100, 85, 50)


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


def grain(img, amount=14):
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
    return Image.blend(img.convert("RGB"), rnd, 0.07)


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


def draw_button(d, cy, text, primary, font):
    bw, bh = 440, 58
    x0 = W // 2 - bw // 2
    y0 = cy - bh // 2
    bg = BTN_GOLD_BG if primary else BTN_DARK_BG
    d.rounded_rectangle([x0 - 2, y0 - 2, x0 + bw + 2, y0 + bh + 2], radius=4, outline=BTN_EDGE, width=2)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=3, fill=bg, outline=GOLD_DIM, width=1)
    d.text((W // 2, cy), text, fill=GOLD if primary else CREAM, font=font, anchor="mm")


def draw_volume_row(d, cy, label, font_label, font_hint):
    """Etiqueta a la izquierda + pista vacia (el fill lo pinta el juego)."""
    # Layout en fracciones de pantalla (deben coincidir con main.cpp)
    # track: x 0.38 .. 0.72  | label ends ~0.36
    label_x = int(W * 0.34)
    track_x0 = int(W * 0.38)
    track_x1 = int(W * 0.72)
    th = 14
    y0 = cy - th // 2
    d.text((label_x, cy), label, fill=GOLD, font=font_label, anchor="rm")
    d.rounded_rectangle(
        [track_x0 - 1, y0 - 1, track_x1 + 1, y0 + th + 1],
        radius=3, outline=TRACK_EDGE, width=1,
    )
    d.rounded_rectangle([track_x0, y0, track_x1, y0 + th], radius=2, fill=TRACK_BG)


def make_pause(path, light_label, subtitle):
    img = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(img)

    for i in range(0, 400, 4):
        a = int(8 + i * 0.04)
        c = (a, max(0, a - 1), max(0, a - 3))
        d.ellipse(
            [W // 2 - 700 - i, H // 2 - 420 - i, W // 2 + 700 + i, H // 2 + 420 + i],
            outline=c,
        )

    draw_frame(d)

    reg, bold = try_fonts()
    f_title = load_font(bold or reg, 84)
    f_sub = load_font(reg, 26)
    f_btn = load_font(bold or reg, 28)
    f_hint = load_font(reg, 18)
    f_vol = load_font(bold or reg, 20)
    f_foot = load_font(reg, 16)
    f_sec = load_font(reg, 18)

    # Header (mas compacto)
    d.text((W // 2, 160), "BACKROOMS", fill=GOLD, font=f_title, anchor="mm")
    d.text((W // 2, 220), "PAUSA", fill=GRAY, font=f_sub, anchor="mm")
    d.line([(W // 2 - 36, 242), (W // 2 + 36, 242)], fill=GOLD_DIM, width=1)
    d.text((W // 2, 268), subtitle, fill=GRAY, font=f_hint, anchor="mm")

    # Botones mas arriba: 0.32, 0.40, 0.48, 0.56 (hitboxes en main.cpp)
    buttons = [
        (0.32, "CONTINUAR", True),
        (0.40, light_label, True),
        (0.48, "REINICIAR", False),
        (0.56, "SALIR", False),
    ]
    for cyf, label, primary in buttons:
        draw_button(d, int(H * cyf), label, primary, f_btn)

    # Seccion volumen
    d.line([(W // 2 - 320, int(H * 0.62)), (W // 2 + 320, int(H * 0.62))], fill=GOLD_DIM, width=1)
    d.text((W // 2, int(H * 0.65)), "VOLUMEN", fill=GOLD, font=f_sec, anchor="mm")

    # Filas: 0.71 MASTER, 0.77 MUSICA, 0.83 EFECTOS
    rows = [
        (0.71, "MASTER"),
        (0.77, "MUSICA"),
        (0.83, "EFECTOS"),
    ]
    for cyf, lab in rows:
        draw_volume_row(d, int(H * cyf), lab, f_vol, f_hint)

    d.text(
        (W // 2, int(H * 0.88)),
        "MASTER = todo   ·   MUSICA = BGM   ·   EFECTOS = pasos, linterna, voces",
        fill=GRAY, font=f_foot, anchor="mm",
    )
    d.text(
        (W // 2, int(H * 0.925)),
        "Enter = Continuar  ·  L = Luces  ·  R = Reiniciar  ·  Esc = Continuar",
        fill=(90, 85, 75), font=f_foot, anchor="mm",
    )
    d.text(
        (W // 2, int(H * 0.955)),
        "EPN  ·  Sistemas  ·  Grupo 7",
        fill=(60, 55, 48), font=f_foot, anchor="mm",
    )

    img = grain(img, 12)
    img.save(path, quality=95)
    print("wrote", path)


make_pause(
    os.path.join(out_dir, "menu_pause.png"),
    "APAGAR LUCES",
    "todavia hay luz... por ahora",
)
make_pause(
    os.path.join(out_dir, "menu_pause_lights_off.png"),
    "ENCENDER LUCES",
    "oscuridad total  ·  usa la linterna (F)",
)
print("done")
