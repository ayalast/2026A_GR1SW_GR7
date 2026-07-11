from PIL import Image, ImageDraw, ImageFont
import os

out_dir = os.path.join(os.path.dirname(__file__), "..", "textures")
os.makedirs(out_dir, exist_ok=True)


def make_pause(path, light_btn_label):
    W, H = 1920, 1080
    img = Image.new("RGBA", (W, H), (8, 6, 4, 255))
    d = ImageDraw.Draw(img)
    for i in range(40):
        d.rectangle([i, i, W - 1 - i, H - 1 - i], outline=(40 + i // 2, 30, 15, 255))
    try:
        font_title = ImageFont.truetype("arial.ttf", 72)
        font_btn = ImageFont.truetype("arialbd.ttf", 34)
        font_sub = ImageFont.truetype("arial.ttf", 22)
    except Exception:
        font_title = ImageFont.load_default()
        font_btn = font_title
        font_sub = font_title
    d.text((W // 2, 200), "PAUSA", fill=(220, 190, 120, 255), font=font_title, anchor="mm")
    d.text((W // 2, 265), "Backrooms", fill=(160, 140, 100, 255), font=font_sub, anchor="mm")

    labels = [
        (0.48, "CONTINUAR", (40, 90, 50)),
        (0.56, light_btn_label, (90, 55, 25)),
        (0.64, "REINICIAR", (50, 50, 90)),
        (0.72, "SALIR", (90, 30, 30)),
    ]
    bw, bh = int(W * 0.28), int(H * 0.068)
    for cyf, text, col in labels:
        cy = int(H * cyf)
        x0, y0 = W // 2 - bw // 2, cy - bh // 2
        d.rounded_rectangle([x0 - 3, y0 - 3, x0 + bw + 3, y0 + bh + 3], radius=10, fill=(120, 95, 40, 255))
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=8, fill=(*col, 255))
        d.text((W // 2, cy), text, fill=(235, 220, 180, 255), font=font_btn, anchor="mm")
    img.save(path)
    print("wrote", path)


make_pause(os.path.join(out_dir, "menu_pause.png"), "APAGAR LUCES")
make_pause(os.path.join(out_dir, "menu_pause_lights_off.png"), "ENCENDER LUCES")
print("done")
