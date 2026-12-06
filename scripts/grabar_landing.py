"""Graba la landing de muestra de Grano Alto (/muestras/grano-alto/) para la página de Webs y landings:
- landing-vivo.mp4 y landing-vivo.webp: recorrido en video a 1280x800 y su póster
- landing.webp y landing-movil.webp: capturas completas en escritorio y móvil (con movimiento reducido, para que salga entera)
- mini-landing.webp, y actualiza medidas.json
Uso (requiere site/ construido): .venv de n02 + PLAYWRIGHT_BROWSERS_PATH, igual que verify_site.py"""
import functools
import json
import shutil
import subprocess
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from verify_site import Q, ROOT, SITE

MEDIA = ROOT / "web" / "media"
URL = "/muestras/grano-alto/"

RECORRIDO = """async () => {
  const total = document.documentElement.scrollHeight - innerHeight, dur = 15000, t0 = performance.now();
  const suave = (k) => k < .5 ? 4*k*k*k : 1 - Math.pow(-2*k + 2, 3) / 2;
  await new Promise((fin) => { const paso = (t) => { const k = Math.min(1, (t - t0) / dur);
    scrollTo(0, total * suave(k)); k < 1 ? requestAnimationFrame(paso) : fin(); }; requestAnimationFrame(paso); });
}"""


def webp(png: Path, destino: Path, ancho: int | None = None, calidad: int = 80, alto_max: int | None = None):
    im = Image.open(png).convert("RGB")
    if ancho and im.width != ancho:
        im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    if alto_max and im.height > alto_max:  # la muestra enseña la parte de arriba, como un pantallazo largo
        im = im.crop((0, 0, im.width, alto_max))
    im.save(destino, "WEBP", quality=calidad, method=6)
    return im.size


def main():
    s = ThreadingHTTPServer(("127.0.0.1", 4511), functools.partial(Q, directory=str(SITE)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:4511" + URL
    tmp = Path(tempfile.mkdtemp())
    medidas = json.loads((ROOT / "web" / "medidas.json").read_text(encoding="utf-8"))
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge", args=["--enable-gpu", "--use-angle=d3d11"])
        # 1. recorrido en video
        ctx = b.new_context(viewport={"width": 1280, "height": 800}, record_video_dir=str(tmp), record_video_size={"width": 1280, "height": 800})
        pg = ctx.new_page()
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(1200)
        pg.screenshot(path=str(tmp / "poster.png"))
        pg.wait_for_timeout(1300)
        pg.evaluate(RECORRIDO)
        pg.wait_for_timeout(800)
        video = Path(pg.video.path())
        ctx.close()
        # 2. capturas completas, quietas
        for nombre, vp, movil in (("landing", {"width": 1440, "height": 900}, False), ("landing-movil", {"width": 390, "height": 844}, True)):
            c = b.new_context(viewport=vp, is_mobile=movil, reduced_motion="reduce", device_scale_factor=2 if movil else 1)
            q = c.new_page()
            q.goto(base, wait_until="networkidle")
            q.evaluate("(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } scrollTo(0, 0); })()")
            q.wait_for_timeout(2500)
            q.screenshot(path=str(tmp / f"{nombre}.png"), full_page=True)
            c.close()
        b.close()
    s.shutdown()
    # el video empieza en blanco mientras carga: se corta el primer segundo y medio
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.6", "-i", str(video), "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "27",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-r", "30", str(MEDIA / "landing-vivo.mp4")], check=True)
    medidas["landing-vivo"] = list(webp(tmp / "poster.png", MEDIA / "landing-vivo.webp"))
    medidas["landing"] = list(webp(tmp / "landing.png", MEDIA / "landing.webp", 1400, 78, 3950))
    medidas["landing-movil"] = list(webp(tmp / "landing-movil.png", MEDIA / "landing-movil.webp", 780, 78, 4600))
    medidas["mini-landing"] = list(webp(tmp / "landing.png", MEDIA / "mini-landing.webp", 360, 80, 1015))
    (ROOT / "web" / "medidas.json").write_text(json.dumps(medidas, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    for n in ("landing-vivo.mp4", "landing-vivo.webp", "landing.webp", "landing-movil.webp"):
        print(n, (MEDIA / n).stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
