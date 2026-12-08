"""Graba en video real cada landing de /muestras/{id}/ bajando sola (como el recorrido de Grano Alto en la portada).
Se sirve site/ con un servidor local temporal (no se toca durante un build) y se graba con Playwright a 1280x800.
Salida: salida/{id}/web-recorrido.mp4
Uso: .venv de n02 + PLAYWRIGHT_BROWSERS_PATH;  python grabar_webs.py [id ...]"""
import functools
import http.server
import shutil
import socketserver
import subprocess
import sys
import threading

from playwright.sync_api import sync_playwright

from kit import SAL
from marcas import MARCAS

SITE = SAL.parent.parent / "site"
W, H, DUR = 1280, 800, 14


class Silencio(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(sel):
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 8772), functools.partial(Silencio, directory=str(SITE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(channel="msedge")
            for m in MARCAS:
                if (sel and m["id"] not in sel) or not (SITE / "muestras" / m["id"] / "index.html").exists():
                    continue
                tmp = SAL / m["id"] / "_grab"
                shutil.rmtree(tmp, ignore_errors=True)
                ctx = b.new_context(viewport={"width": W, "height": H}, record_video_dir=str(tmp), record_video_size={"width": W, "height": H})
                pg = ctx.new_page()
                pg.goto(f"http://127.0.0.1:8772/muestras/{m['id']}/")
                pg.wait_for_timeout(2200)  # se ve la portada entera antes de bajar
                pg.evaluate(f"""() => new Promise(ok => {{
                    const total = document.documentElement.scrollHeight - innerHeight, t0 = performance.now(), d = {(DUR - 4) * 1000};
                    const paso = t => {{ const x = Math.min(1, (t - t0) / d), s = x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
                        scrollTo({{top: total * s, behavior: "instant"}}); x < 1 ? requestAnimationFrame(paso) : ok(); }};
                    requestAnimationFrame(paso); }})""")
                pg.wait_for_timeout(1800)
                video = pg.video.path()
                ctx.close()
                # se quita el primer medio segundo (página en blanco mientras carga) y se pasa a MP4 liviano
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.6", "-i", video, "-vf", "fps=30,format=yuv420p", "-c:v", "libx264",
                                "-crf", "24", "-preset", "slow", "-an", "-movflags", "+faststart", str(SAL / m["id"] / "web-recorrido.mp4")], check=True)
                shutil.rmtree(tmp, ignore_errors=True)
                print("web", m["id"], flush=True)
            b.close()
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main(sys.argv[1:])
