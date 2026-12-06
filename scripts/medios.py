"""Prepara las muestras del portafolio para la web: copia y comprime piezas de la demo Grano Alto
(D:\\ClaudeBrain\\proyectos\\artcraft-demo) en web/media/. Imágenes a WebP con su tamaño real de uso,
videos a H.264 720x1280 con faststart y un póster WebP. Idempotente: no rehace lo que ya existe.

Uso (Pillow está en el entorno de contenido):
  D:\\ClaudeBrain\\apps\\python-contenido\\Scripts\\python.exe scripts\\medios.py
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from PIL import Image

DEMO = Path(r"D:\ClaudeBrain\proyectos\artcraft-demo")
OUT = Path(__file__).resolve().parents[1] / "web" / "media"

# nombre de salida -> (origen, ancho máximo)
IMAGENES = {
    "logos": ("01-vectorcraft/hoja.jpg", 1400),
    "post-1": ("02-photocraft/post_1.png", 900),
    "post-2": ("02-photocraft/post_2.png", 900),
    "post-3": ("02-photocraft/post_3.png", 900),
    "carta": ("03-designcraft/carta_p1.png", 1000),
    "carta-2": ("03-designcraft/carta_p2.png", 1000),
    "tarjetas": ("03-designcraft/tarjetas_png/page-001.png", 1000),
    "landing": ("06-figcraft/landing_escritorio.png", 1400),
    "reel-portada": ("09-filmcraft/portada_granoalto.png", 720),
    "fotos-antes-despues": ("11-lightcraft/antes_despues/antes_despues_granos.jpg", 1400),
    "foto-4x5-1": ("11-lightcraft/4x5/granoalto_minimal_4x5.jpg", 800),
    "foto-4x5-2": ("11-lightcraft/4x5/granoalto_granos_4x5.jpg", 800),
    "foto-4x5-3": ("11-lightcraft/4x5/granoalto_taza_mesa_4x5.jpg", 800),
    "vaso": ("12-solidcraft/render_vaso_12oz_heroe.png", 1000),
    "vaso-corte": ("12-solidcraft/snap_corte_XZ.png", 1000),
    "plano-local": ("13-cadcraft/plano_grano_alto_pantalla.png", 1400),
    "casa-aerea": ("15-casa-3d/vistas/01_aerea_desde_piscina.png", 1400),
    "casa-sin-techo": ("15-casa-3d/vistas/07_sin_techo_planta_baja.png", 1400),
    "casa-planta-baja": ("15-casa-3d/planos/planta_baja.png", 1400),
    "casa-maqueta": ("15-casa-3d/vistas/09_maqueta_1a100.png", 1000),
    "audio-onda": ("10-soundcraft/anuncio_granoalto_mezcla_onda_espectro.png", 1400),
}

# nombre de salida -> origen (todos verticales 1080x1920)
VIDEOS = {
    "reel": "09-filmcraft/reel_granoalto.mp4",
    "anuncio-espresso": "05-effectcraft/anuncio_espresso_volcan.mp4",
    "anuncio-capuchino": "05-effectcraft/anuncio_capuchino_nube.mp4",
    "anuncio-cold-brew": "05-effectcraft/anuncio_cold_brew_cumbre.mp4",
    "intro-logo": "04-anicraft/intro_1080x1920.mp4",
}

COPIAS = {
    "jingle.mp3": "10-soundcraft/jingle_granoalto.mp3",
    "anuncio-mezcla.mp3": "10-soundcraft/anuncio_granoalto_mezcla.mp3",
    "carta-grano-alto.pdf": "03-designcraft/carta_x4.pdf",
    "overlay-siguenos.webm": "05-effectcraft/overlay_siguenos_alpha.webm",
}


def imagen(nombre: str, origen: str, ancho: int) -> tuple[int, int]:
    dst = OUT / f"{nombre}.webp"
    im = Image.open(DEMO / origen)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
    if nombre == "fotos-antes-despues":  # la etiqueta de arriba nombra la app: se recorta (en la web no se nombran las apps)
        im = im.crop((0, round(im.height * 0.08), im.width, im.height))
    if im.width > ancho:
        im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    if not dst.exists():
        im.save(dst, "WEBP", quality=80, method=6)
    return im.width, im.height


def video(nombre: str, origen: str) -> None:
    dst = OUT / f"{nombre}.mp4"
    if not dst.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(DEMO / origen), "-vf", "scale=720:1280:flags=lanczos",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "25", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        "-c:a", "aac", "-b:a", "128k", str(dst)], check=True)
    poster = OUT / f"{nombre}.webp"
    if not poster.exists():
        tmp = OUT / f"_{nombre}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", str(DEMO / origen), "-frames:v", "1",
                        "-vf", "scale=720:1280", str(tmp)], check=True)
        Image.open(tmp).save(poster, "WEBP", quality=78, method=6)
        tmp.unlink()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    medidas = {}
    for n, (o, w) in IMAGENES.items():
        medidas[n] = imagen(n, o, w)
    for n, o in VIDEOS.items():
        video(n, o)
        medidas[n] = (720, 1280)
    for n, o in COPIAS.items():
        if not (OUT / n).exists():
            shutil.copy(DEMO / o, OUT / n)
    import json
    (OUT.parent / "medidas.json").write_text(json.dumps(medidas, indent=1), encoding="utf-8")
    total = sum(f.stat().st_size for f in OUT.iterdir()) / 1e6
    print(f"web/media: {len(list(OUT.iterdir()))} archivos, {total:.1f} MB")


if __name__ == "__main__" and "--extra" not in __import__("sys").argv:
    main()


# --- piezas para la portada animada (2026-12-05) ---
MURO = {"reel": 8, "anuncio-espresso": 6, "anuncio-capuchino": 6, "anuncio-cold-brew": 6, "intro-logo": 4}


def muro() -> None:
    """Versiones mudas y ligeras (360x640, sin audio) para el muro de videos del héroe."""
    for n, seg in MURO.items():
        dst = OUT / f"muro-{n}.mp4"
        if not dst.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", str(seg), "-i", str(OUT / f"{n}.mp4"), "-vf", "scale=360:640:flags=lanczos,fps=24",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(dst)], check=True)


def antes_despues() -> dict:
    """Parte la comparación en dos fotos (antes / después) para el comparador deslizable; quita las etiquetas de arriba."""
    medidas = {}
    for n in ("granos", "sonrisa"):
        im = Image.open(DEMO / f"11-lightcraft/antes_despues/antes_despues_{n}.jpg").convert("RGB")
        mitad = im.width // 2
        for lado, caja in (("antes", (0, 0, mitad, im.height)), ("despues", (im.width - mitad, 0, im.width, im.height))):
            p = im.crop(caja)
            p = p.crop((0, round(p.height * 0.09), p.width, p.height))
            p = p.resize((1000, round(p.height * 1000 / p.width)), Image.LANCZOS)
            p.save(OUT / f"{lado}-{n}.webp", "WEBP", quality=82, method=6)
            medidas[f"{lado}-{n}"] = p.size
    return medidas


if __name__ == "__main__" and "--extra" in __import__("sys").argv:
    muro()
    import json
    m = json.loads((OUT.parent / "medidas.json").read_text(encoding="utf-8"))
    m.update(antes_despues())
    (OUT.parent / "medidas.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
    print("extra listo")
