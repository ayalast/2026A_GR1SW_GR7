"""Menu de pausa Backrooms V2C: panel card centrado + doble columna (acciones | volumen).

Layout (1920x1080, ny top-origin) — debe coincidir con main.cpp:

  PANEL: x 0.16..0.84, y 0.12..0.90

  Botones (cx=0.30, gap a la linea central):
    CONTINUAR 0.34 | LUCES 0.42 | ADMIRACION 0.50 | REINICIAR 0.58 | SALIR 0.66

  Sliders track x 0.58..0.82 (nada toca x=0.50):
    MASTER 0.38 | MUSICA 0.50 | EFECTOS 0.62

  Footer dentro del panel ~0.80 / 0.84
"""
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
PANEL_BG = (14, 12, 10)
BTN_GOLD_BG = (48, 42, 22)
BTN_DARK_BG = (22, 20, 18)
BTN_EDGE = (180, 150, 70)
RED_EDGE = (196, 48, 48)
RED_DIM = (120, 32, 32)
BTN_ADM_BG = (32, 14, 14)
TRACK_BG = (22, 20, 16)

# === Layout constants (export to main.cpp) ===
# Gap claro a la linea vertical x=0.5 (nada la toca)
BTN_CX = 0.30
BTN_YS = [0.34, 0.42, 0.50, 0.58, 0.66]
BTN_HW = 0.080   # ~300px / 1920 / 2
BTN_HH = 0.025
BTN_W_PX = 300
TRACK_X0, TRACK_X1 = 0.58, 0.82
SLIDER_YS = [0.38, 0.50, 0.62]
PANEL = (0.14, 0.10, 0.86, 0.92)  # x0,y0,x1,y1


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


def grain(img, amount=11):
    rnd = Image.new("RGB", img.size)
    px = rnd.load()
    random.seed(11)
    for y in range(0, img.size[1], 2):
        for x in range(0, img.size[0], 2):
            v = random.randint(0, amount)
            for dx in (0, 1):
                for dy in (0, 1):
                    if x + dx < img.size[0] and y + dy < img.size[1]:
                        px[x + dx, y + dy] = (v, v, v)
    return Image.blend(img.convert("RGB"), rnd, 0.05)


def ny(f):
    return int(H * f)


def nx(f):
    return int(W * f)


def draw_corner_frame(d, m=56, L=64):
    """Marco exterior solo esquinas (no corta el footer del panel)."""
    pts = [
        [(m, m), (m + L, m)], [(m, m), (m, m + L)],
        [(W - m, m), (W - m - L, m)], [(W - m, m), (W - m, m + L)],
        [(m, H - m), (m + L, H - m)], [(m, H - m), (m, H - m - L)],
        [(W - m, H - m), (W - m - L, H - m)], [(W - m, H - m), (W - m, H - m - L)],
    ]
    for a, b in pts:
        d.line([a, b], fill=GOLD, width=2)


def draw_panel(d):
    x0, y0, x1, y1 = nx(PANEL[0]), ny(PANEL[1]), nx(PANEL[2]), ny(PANEL[3])
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=PANEL_BG, outline=GOLD_DIM, width=1)
    d.rounded_rectangle([x0 + 8, y0 + 8, x1 - 8, y1 - 8], radius=10, outline=(48, 42, 30), width=1)
    # Esquinas del panel
    L = 36
    for ax, ay, sx, sy in [
        (x0 + 8, y0 + 8, 1, 1),
        (x1 - 8, y0 + 8, -1, 1),
        (x0 + 8, y1 - 8, 1, -1),
        (x1 - 8, y1 - 8, -1, -1),
    ]:
        d.line([(ax, ay), (ax + sx * L, ay)], fill=GOLD, width=2)
        d.line([(ax, ay), (ax, ay + sy * L)], fill=GOLD, width=2)
    return x0, y0, x1, y1


def draw_button(d, cx_f, cy_f, text, font, kind="gold", bw=BTN_W_PX, bh=44):
    cx, cy = nx(cx_f), ny(cy_f)
    x0 = cx - bw // 2
    y0 = cy - bh // 2
    if kind == "admiracion":
        d.rounded_rectangle([x0 - 3, y0 - 3, x0 + bw + 3, y0 + bh + 3], radius=5, outline=RED_EDGE, width=3)
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=3, fill=BTN_ADM_BG, outline=RED_DIM, width=1)
        d.text((cx, cy), text, fill=(230, 180, 180), font=font, anchor="mm")
    elif kind == "gold":
        d.rounded_rectangle([x0 - 2, y0 - 2, x0 + bw + 2, y0 + bh + 2], radius=4, outline=BTN_EDGE, width=2)
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=3, fill=BTN_GOLD_BG, outline=GOLD_DIM, width=1)
        d.text((cx, cy), text, fill=GOLD, font=font, anchor="mm")
    else:
        d.rounded_rectangle([x0 - 2, y0 - 2, x0 + bw + 2, y0 + bh + 2], radius=4, outline=BTN_EDGE, width=2)
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=3, fill=BTN_DARK_BG, outline=GOLD_DIM, width=1)
        d.text((cx, cy), text, fill=CREAM, font=font, anchor="mm")


def draw_volume_row(d, cy_f, label, font_label):
    cy = ny(cy_f)
    # Label a la izquierda del track, sin cruzar la linea media (x=0.5)
    label_x = nx(TRACK_X0) - 16
    track_x0 = nx(TRACK_X0)
    track_x1 = nx(TRACK_X1)
    th = 18  # mas grueso (estilo ref)
    y0 = cy - th // 2
    d.text((label_x, cy), label, fill=GOLD, font=font_label, anchor="rm")
    # Track vacio: el juego pinta fill brillante + knob
    d.rounded_rectangle(
        [track_x0 - 2, y0 - 2, track_x1 + 2, y0 + th + 2],
        radius=5, outline=BTN_EDGE, width=2,
    )
    d.rounded_rectangle(
        [track_x0, y0, track_x1, y0 + th],
        radius=4, fill=(28, 24, 18), outline=GOLD_DIM, width=1,
    )


def make_pause(path, light_label, subtitle):
    img = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(img)

    # Viñeta
    for i in range(0, 420, 5):
        a = int(6 + i * 0.03)
        c = (a, max(0, a - 1), max(0, a - 3))
        d.ellipse(
            [W // 2 - 720 - i, H // 2 - 420 - i, W // 2 + 720 + i, H // 2 + 420 + i],
            outline=c,
        )

    draw_corner_frame(d)
    draw_panel(d)

    reg, bold = try_fonts()
    f_title = load_font(bold or reg, 56)
    f_sub = load_font(reg, 18)
    f_hint = load_font(reg, 15)
    f_sec = load_font(reg, 14)
    f_btn = load_font(bold or reg, 20)
    f_vol = load_font(bold or reg, 16)
    f_foot = load_font(reg, 13)

    # Titulo dentro del panel
    d.text((W // 2, ny(0.18)), "BACKROOMS", fill=GOLD, font=f_title, anchor="mm")
    d.text((W // 2, ny(0.225)), "PAUSA", fill=GRAY, font=f_sub, anchor="mm")
    d.line([(W // 2 - 22, ny(0.242)), (W // 2 + 22, ny(0.242))], fill=GOLD_DIM, width=1)
    d.text((W // 2, ny(0.265)), subtitle, fill=GRAY, font=f_hint, anchor="mm")

    # Divisor vertical (nada lo toca: botones max ~0.30+0.08=0.38; tracks desde 0.58)
    mid_x = W // 2
    d.line([(mid_x, ny(0.30)), (mid_x, ny(0.70))], fill=(55, 48, 32), width=1)
    d.text((nx(BTN_CX), ny(0.305)), "JUEGO", fill=GOLD_DIM, font=f_sec, anchor="mm")
    d.text((nx(0.70), ny(0.305)), "AUDIO / VOLUMEN", fill=GOLD_DIM, font=f_sec, anchor="mm")

    # Botones columna izquierda
    buttons = [
        (BTN_YS[0], "CONTINUAR", "gold"),
        (BTN_YS[1], light_label, "gold"),
        (BTN_YS[2], "MODO ADMIRACION", "admiracion"),
        (BTN_YS[3], "REINICIAR", "dark"),
        (BTN_YS[4], "SALIR", "dark"),
    ]
    for cyf, label, kind in buttons:
        draw_button(d, BTN_CX, cyf, label, f_btn, kind)

    # Sliders columna derecha (relleno+knob en runtime)
    for cyf, lab in zip(SLIDER_YS, ("MASTER", "MUSICA", "EFECTOS")):
        draw_volume_row(d, cyf, lab, f_vol)

    # Footer DENTRO del panel (margen claro respecto al borde inferior del card)
    d.line([(nx(0.22), ny(0.75)), (nx(0.78), ny(0.75))], fill=GOLD_DIM, width=1)
    d.text(
        (W // 2, ny(0.785)),
        "MASTER = todo   ·   MUSICA = BGM   ·   EFECTOS = pasos, linterna, voces",
        fill=GRAY, font=f_foot, anchor="mm",
    )
    d.text(
        (W // 2, ny(0.825)),
        "Enter = Continuar  ·  L = Luces  ·  M = Admiracion  ·  R = Reiniciar  ·  Esc = Continuar",
        fill=(90, 85, 75), font=f_foot, anchor="mm",
    )
    d.text(
        (W // 2, ny(0.86)),
        "EPN  ·  Sistemas  ·  Grupo 7",
        fill=(55, 50, 44), font=f_foot, anchor="mm",
    )

    img = grain(img, 10)
    img.save(path, quality=95)
    print("wrote", path)


make_pause(os.path.join(out_dir, "menu_pause.png"), "APAGAR LUCES", "todavia hay luz... por ahora")
make_pause(
    os.path.join(out_dir, "menu_pause_lights_off.png"),
    "ENCENDER LUCES",
    "oscuridad total  ·  usa la linterna (F)",
)
print("done V2C dual-column panel")
print("BTN_CX", BTN_CX, "BTN_YS", BTN_YS, "BTN_HW", BTN_HW, "BTN_HH", BTN_HH)
print("SLIDER_YS", SLIDER_YS, "TRACK", TRACK_X0, TRACK_X1)
print("PANEL", PANEL)
