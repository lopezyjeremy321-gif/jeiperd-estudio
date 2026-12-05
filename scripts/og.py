"""Imagen para compartir (web/og.png, 1200x630): nombre del estudio y cuatro muestras reales del portafolio.
Uso: D:\\ClaudeBrain\\apps\\python-contenido\\Scripts\\python.exe scripts\\og.py"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WEB = Path(__file__).resolve().parents[1] / "web"
FONDO, TINTA, ACENTO = (11, 16, 32), (232, 236, 245), (124, 196, 236)


def fuente(tam: int) -> ImageFont.FreeTypeFont:
    for f in ("segoeuil.ttf", "segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, tam)
        except OSError:
            pass
    return ImageFont.load_default()


def main() -> None:
    im = Image.new("RGB", (1200, 630), FONDO)
    d = ImageDraw.Draw(im)
    piezas = ["reel", "logos", "foto-4x5-3", "casa-aerea"]
    w, h, x = 150, 266, 560
    for n in piezas:
        p = Image.open(WEB / "media" / f"{n}.webp").convert("RGB")
        r = max(w / p.width, h / p.height)
        p = p.resize((round(p.width * r), round(p.height * r)), Image.LANCZOS)
        l, t = (p.width - w) // 2, (p.height - h) // 2
        im.paste(p.crop((l, t, l + w, t + h)), (x, 182))
        x += w + 4
    d.text((64, 200), "Estudio Jeiperd", font=fuente(64), fill=TINTA)
    d.text((64, 290), "Reels, marca, anuncios, fotos,", font=fuente(30), fill=TINTA)
    d.text((64, 332), "3D, webs, impresos y audio", font=fuente(30), fill=TINTA)
    d.text((64, 400), "Con precio publicado", font=fuente(26), fill=ACENTO)
    d.rectangle((0, 622, 1200, 630), fill=ACENTO)
    im.save(WEB / "og.png", optimize=True)
    print("og.png", (WEB / "og.png").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
