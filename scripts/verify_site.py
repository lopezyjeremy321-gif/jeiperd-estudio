"""Verificación en navegador real (Edge vía Playwright): axe WCAG 2.2 AA + buenas prácticas en las 24 páginas, móvil sin scroll
horizontal, héroe visible a 1280x800, cada archivo de /media que enlaza el sitio responde, sin errores de JavaScript, y capturas.
Salida: verificacion/sitio.json. Uso (entorno con playwright y axe):
  D:\\ClaudeBrain\\proyectos\\n02-accesibilidad-ecommerce\\.venv\\Scripts\\python.exe scripts\\verify_site.py"""
import functools
import io
import json
import re
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]


CSP = next(h["value"] for h in json.loads((ROOT / "web" / "vercel.json").read_text(encoding="utf-8"))["headers"][0]["headers"] if h["key"] == "Content-Security-Policy")


class Q(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):  # la misma CSP que en Vercel, para que un bloqueo salga aquí y no en producción
        self.send_header("Content-Security-Policy", CSP)
        super().end_headers()

    def guess_type(self, path):
        return "model/gltf-binary" if str(path).endswith(".glb") else super().guess_type(path)

    def send_head(self):  # rangos para que los videos carguen como en Vercel
        rng = self.headers.get("Range")
        path = Path(self.translate_path(self.path))
        if not rng or not path.is_file():
            return super().send_head()
        datos = path.read_bytes()
        a, _, b = rng.replace("bytes=", "").partition("-")
        a, b = int(a or 0), int(b) if b else len(datos) - 1
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {a}-{b}/{len(datos)}")
        self.send_header("Content-Length", str(b - a + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        return io.BytesIO(datos[a:b + 1])


def paginas() -> list[str]:
    xml = (SITE / "sitemap.xml").read_text(encoding="utf-8")
    return [re.sub(r"^https://[^/]+", "", u) for u in re.findall(r"<loc>([^<]+)</loc>", xml)]


def main():
    s = ThreadingHTTPServer(("127.0.0.1", 4510), functools.partial(Q, directory=str(SITE)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:4510"
    rutas = paginas() + ["/muestras/grano-alto/"]  # la landing de muestra no va en el sitemap (noindex) pero se revisa igual
    out = {"axe": {}, "movil_scroll_horizontal": [], "errores_js": [], "media_rota": []}
    axe = Axe()
    shots = ROOT / "docs" / "capturas"
    shots.mkdir(parents=True, exist_ok=True)
    media = set()
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        ctx = b.new_context(viewport={"width": 1280, "height": 800})
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: out["errores_js"].append(str(e)))
        # el script de analítica de Vercel solo existe en Vercel: su 404 local no cuenta
        pg.on("console", lambda m: out["errores_js"].append(m.text) if m.type == "error" and "_vercel" not in m.text and "404" not in m.text else None)
        for r in rutas:
            pg.goto(base + r, wait_until="load")
            v = axe.run(pg, options={"runOnly": {"type": "tag", "values": TAGS}}).response["violations"]
            if v:
                out["axe"][r] = [{"id": x["id"], "n": len(x["nodes"]), "target": x["nodes"][0]["target"]} for x in v]
            media |= set(pg.evaluate("""[...document.querySelectorAll('[src],[href],[poster]')].flatMap(e => ['src','href','poster'].map(a => e.getAttribute(a)))
                .filter(u => u && u.startsWith('/media/'))"""))
        cargar = ("(async () => { for (let y = 0; y < document.body.scrollHeight; y += 400) { scrollTo(0, y); await new Promise(r => setTimeout(r, 80)); }"
                  " scrollTo(0, 0); await Promise.all([...document.images].map(i => Promise.race([i.decode().catch(() => 0), new Promise(r => setTimeout(r, 3000))]))); })()")  # las de pestañas ocultas del muestrario no cargan hasta abrirlas
        pg.goto(base + "/")
        out["heroe_a_1280x800"] = pg.evaluate("""(() => { const h = document.querySelector('h1').getBoundingClientRect();
            const a = document.querySelector('.hero .btn').getBoundingClientRect(); return h.top >= 0 && a.bottom <= innerHeight; })()""")
        pg.screenshot(path=str(shots / "portada-1280.png"))
        pg.evaluate(cargar, )
        pg.screenshot(path=str(shots / "portada-completa.png"), full_page=True)
        pg.goto(base + "/recorridos-3d-casas/")
        pg.evaluate(cargar, )
        pg.screenshot(path=str(shots / "servicio-completo.png"), full_page=True)
        for u in sorted(media):
            if pg.request.head(base + u).status != 200:
                out["media_rota"].append(u)
        ctx.close()
        m = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True)
        pg = m.new_page()
        for r in rutas:
            pg.goto(base + r)
            if not pg.evaluate("document.documentElement.scrollWidth <= innerWidth"):
                out["movil_scroll_horizontal"].append(r)
        pg.goto(base + "/")
        pg.evaluate(cargar, )
        pg.screenshot(path=str(shots / "movil.png"), full_page=True)
        b.close()
    s.shutdown()
    pruebas = subprocess.run([sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"], cwd=ROOT, capture_output=True, text=True)
    n = re.search(r"Ran (\d+) tests", pruebas.stderr)
    out["paginas"] = len(rutas)
    out["archivos_media_revisados"] = len(media)
    out["pruebas"] = {"ejecutadas": int(n.group(1)) if n else 0, "ok": pruebas.returncode == 0}
    out["criterios"] = {"axe_0": not out["axe"], "movil_ok": not out["movil_scroll_horizontal"], "heroe_visible": out["heroe_a_1280x800"],
                        "media_ok": not out["media_rota"], "sin_errores_js": not out["errores_js"], "pruebas_ok": out["pruebas"]["ok"]}
    (ROOT / "verificacion").mkdir(exist_ok=True)
    (ROOT / "verificacion" / "sitio.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["criterios"], indent=1))
    if not pruebas.returncode == 0:
        print(pruebas.stderr[-3000:])
    for k in ("axe", "movil_scroll_horizontal", "media_rota", "errores_js"):
        if out[k]:
            print(k, json.dumps(out[k], ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main()
