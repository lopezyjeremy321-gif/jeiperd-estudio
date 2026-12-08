"""Pasa las piezas de las 10 marcas de demostración a la web: WebP/MP4/PDF en web/media/galeria/, medidas en medidas.json
y la lista por servicio en web/galeria.json (la lee scripts/build_site.py).
Uso: .venv de n02;  python publicar.py"""
import json
import os
import shutil
import subprocess

from PIL import Image

from kit import SAL
from marcas import MARCAS

WEB = SAL.parent.parent / "web"
DEST = WEB / "media" / "galeria"

# servicio -> (archivo de salida, tipo, ancho máximo de la WebP)
PIEZAS = {
    "marca": [("tablero.png", "img", 1600), ("logo-9x16.mp4", "video", 0)],
    "anuncios": [("anuncio-9x16.mp4", "video", 0), ("anuncios.png", "img", 1600)],
    "reels": [("reel-9x16.mp4", "video", 0), ("reels-calendario.png", "img", 1600)],
    "impresos": [("menu.png", "img", 900)],
    "webs": [("web-recorrido.mp4", "vivo", 0)],
    "fotos": [("foto-escena.png", "img", 1080), ("foto-blanco.png", "img", 1080)],
    "360": [("producto.glb", "glb", 0), ("giro.mp4", "vivo", 0)],
    "casas": [("casa.glb", "glb", 0), ("recorrido.mp4", "vivo", 0), ("casa.png", "img", 1600)],  # el recorrido amueblado va al lado de la casa en 3D
    "audio": [("cuna.mp4", "video", 0)],
    "clips": [("clip-9x16.mp4", "video", 0)],
}


def giro_mp4(d):
    """Une los 36 fotogramas del giro de Blender en un video de unos 6 s (tres vueltas a 18 fps)."""
    cuadros = sorted((d / "giro").glob("*.png")) if (d / "giro").exists() else []
    destino = d / "giro.mp4"
    if len(cuadros) < 36 or (destino.exists() and destino.stat().st_mtime > max(c.stat().st_mtime for c in cuadros)):
        return
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "2", "-framerate", "18", "-i", str(d / "giro" / "%03d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", str(destino)], check=True)


def medida_video(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(ruta)],
                       capture_output=True, text=True, check=True)
    w, h = r.stdout.strip().split(",")[:2]
    return [int(w), int(h)]


def webp(origen, destino, ancho):
    im = Image.open(origen).convert("RGB")
    if origen.name == "landing-d.png":  # solo la primera pantalla de la landing
        im = im.crop((0, 0, im.width, round(im.width * 10 / 16)))
    if im.width > ancho:
        im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    im.save(destino, "WEBP", quality=80, method=6)
    return im.size


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    medidas = json.loads((WEB / "medidas.json").read_text(encoding="utf-8"))
    galeria = {}
    for m in MARCAS:
        giro_mp4(SAL / m["id"])
    omitir = set(os.environ.get("OMITIR", "").split(","))  # p. ej. OMITIR=casas mientras se renderizan
    for servicio, piezas in PIEZAS.items():
        if servicio in omitir:
            continue
        for archivo, tipo, ancho in piezas:
            lista = []
            for m in MARCAS:
                o = SAL / m["id"] / archivo
                if not o.exists():
                    continue
                base = f"{servicio}-{o.stem}-{m['id']}"
                if tipo == "img":
                    medidas[f"galeria/{base}"] = list(webp(o, DEST / f"{base}.webp", ancho))
                elif tipo == "glb":  # el producto para girar con el dedo (model-viewer)
                    sub = "casas" if servicio == "casas" else "productos"  # la casa para girar va aparte del producto
                    (WEB / "3d" / sub).mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(o, WEB / "3d" / sub / f"{m['id']}.glb")
                    base = f"{sub}/{m['id']}"
                else:
                    shutil.copyfile(o, DEST / f"{base}.mp4")
                    # póster: un fotograma del final, con la pieza ya armada (el giro: el primero)
                    donde = {"giro.mp4": ["-ss", "0"], "recorrido.mp4": ["-ss", "0.5"], "web-recorrido.mp4": ["-ss", "0"], "clip-9x16.mp4": ["-ss", "3"], "cuna.mp4": ["-ss", "6"], "reel-9x16.mp4": ["-ss", "1.5"]}.get(archivo, ["-sseof", "-0.6"])  # un fotograma que muestre la pieza
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-threads", "1", *donde, "-i", str(o), "-frames:v", "1", "-c:v", "libwebp", "-quality", "78",
                                    str(DEST / f"{base}.webp")], check=True)
                    medidas[f"galeria/{base}"] = medida_video(o)
                item = {"id": m["id"], "tipo": tipo, "archivo": base if tipo == "glb" else f"galeria/{base}", "marca": m["nombre"], "rubro": m["rubro"], "lugar": m["lugar"]}
                pdf = SAL / m["id"] / "menu-imprenta.pdf"
                if servicio == "impresos" and pdf.exists():
                    shutil.copyfile(pdf, DEST / f"menu-imprenta-{m['id']}.pdf")
                    item["pdf"] = f"galeria/menu-imprenta-{m['id']}.pdf"
                if servicio == "webs":
                    item["enlace"] = f"/muestras/{m['id']}/"
                lista.append(item)
            if len(lista) == len(MARCAS):  # solo se publica una serie completa de 10
                galeria.setdefault(servicio, []).append({"tipo": tipo, "piezas": lista})
            else:
                print(f"aviso: {servicio}/{archivo} tiene {len(lista)} de {len(MARCAS)}, no se publica")
    (WEB / "medidas.json").write_text(json.dumps(medidas, ensure_ascii=False, indent=1), encoding="utf-8")
    (WEB / "galeria.json").write_text(json.dumps(galeria, ensure_ascii=False, indent=1), encoding="utf-8")
    print({k: [len(s["piezas"]) for s in v] for k, v in galeria.items()})


if __name__ == "__main__":
    main()
