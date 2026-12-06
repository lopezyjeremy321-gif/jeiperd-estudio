"""Pasa las piezas de las 10 marcas de demostración a la web: WebP/MP4/PDF en web/media/galeria/, medidas en medidas.json
y la lista por servicio en web/galeria.json (la lee scripts/build_site.py).
Uso: .venv de n02;  python publicar.py"""
import json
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
    "reels": [("reels-calendario.png", "img", 1600)],
    "impresos": [("menu.png", "img", 900)],
    "webs": [("landing-d.png", "img", 1200)],
}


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
    for servicio, piezas in PIEZAS.items():
        for archivo, tipo, ancho in piezas:
            lista = []
            for m in MARCAS:
                o = SAL / m["id"] / archivo
                if not o.exists():
                    continue
                base = f"{servicio}-{o.stem}-{m['id']}"
                if tipo == "img":
                    medidas[f"galeria/{base}"] = list(webp(o, DEST / f"{base}.webp", ancho))
                else:
                    shutil.copyfile(o, DEST / f"{base}.mp4")
                    # póster: un fotograma del final, con la pieza ya armada
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.6", "-i", str(o), "-frames:v", "1", "-c:v", "libwebp", "-quality", "78",
                                    str(DEST / f"{base}.webp")], check=True)
                    medidas[f"galeria/{base}"] = [720, 1280]
                item = {"tipo": tipo, "archivo": f"galeria/{base}", "marca": m["nombre"], "rubro": m["rubro"], "lugar": m["lugar"]}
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
