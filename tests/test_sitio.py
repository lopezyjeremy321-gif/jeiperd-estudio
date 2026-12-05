"""Pruebas del Estudio Jeiperd: contraste de los tokens, palabras prohibidas, datos privados, marcas que no se nombran,
una página por servicio con título, descripción y h1 propios, enlaces internos que existen y precios iguales a contenido.py."""
import math
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
sys.path.insert(0, str(ROOT / "scripts"))
from contenido import SERVICIOS  # noqa: E402


def oklch_a_srgb(l, c, h):
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    l_, m_, s_ = (l + 0.3963377774 * a + 0.2158037573 * b) ** 3, (l - 0.1055613458 * a - 0.0638541728 * b) ** 3, (l - 0.0894841775 * a - 1.2914855480 * b) ** 3
    lin = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_, -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
           -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)
    return [min(1, max(0, x)) for x in lin]


def luminancia(rgb):
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def tokens():
    css = (ROOT / "web" / "tokens.css").read_text(encoding="utf-8")
    return {k: oklch_a_srgb(float(l) / 100, float(c), float(h)) for k, l, c, h in re.findall(r"--color-([\w-]+):\s*oklch\(([\d.]+)%\s+([\d.]+)\s+([\d.]+)\)", css)}


def ratio(a, b):
    la, lb = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


PARES = [("ink", "paper"), ("ink", "paper-2"), ("ink", "paper-3"), ("ink-2", "paper"), ("ink-2", "paper-2"), ("muted", "paper"),
         ("muted", "paper-2"), ("muted", "paper-3"), ("accent", "paper"), ("accent-ink", "accent"), ("accent-ink", "focus")]
PROHIBIDAS = re.compile(r"\b(certificad[oa]s?|garantizad[oa]s?|certified|guaranteed|hecho con ia|made with ai|silencios[oa])\b", re.I)
PRIVADOS = ("luisfeliz073", "lopezyjeremy321@gmail", "@gmail.com")
MARCAS = re.compile(r"artcraft|photocraft|vectorcraft|designcraft|filmcraft|soundcraft|lightcraft|solidcraft|cadcraft|anicraft|effectcraft|figcraft", re.I)


def html_paginas():
    return [p for p in SITE.rglob("*.html") if p.name != "google894f9d2bb0749bda.html"]


def visible(doc):
    doc = re.sub(r"<(script|style)\b.*?</\1>", " ", doc, flags=re.S | re.I)
    return re.sub(r"<[^>]+>", " ", doc)


class Contraste(unittest.TestCase):
    def test_pares_aa(self):
        t = tokens()
        malos = {f"{a} sobre {b}": round(ratio(t[a], t[b]), 2) for a, b in PARES if ratio(t[a], t[b]) < 4.5}
        self.assertFalse(malos, malos)

    def test_foco_3_a_1(self):
        t = tokens()
        for fondo in ("paper", "paper-2", "paper-3"):
            self.assertGreaterEqual(ratio(t["focus"], t[fondo]), 3)


class Textos(unittest.TestCase):
    def test_sin_palabras_prohibidas_ni_datos_privados(self):
        for p in list(html_paginas()) + list(SITE.glob("*.md")) + list(SITE.glob("*.txt")):
            t = p.read_text(encoding="utf-8")
            self.assertIsNone(PROHIBIDAS.search(visible(t)), p)
            for x in PRIVADOS:
                self.assertNotIn(x, t, p)

    def test_no_se_nombran_las_apps(self):
        for p in [*SITE.rglob("*.html"), *SITE.rglob("*.md"), *SITE.rglob("*.txt"), *SITE.rglob("*.json")]:
            self.assertIsNone(MARCAS.search(p.read_text(encoding="utf-8", errors="ignore")), p)

    def test_sin_puntos_medios_en_texto_visible(self):
        for p in html_paginas():
            cuerpo = re.search(r"<body.*</body>", p.read_text(encoding="utf-8"), re.S).group(0)
            self.assertNotIn(" · ", visible(cuerpo), p)


class Paginas(unittest.TestCase):
    def test_una_pagina_por_servicio_con_metas_unicas(self):
        titulos, descs, h1s = set(), set(), set()
        for s in SERVICIOS:
            for lang, pre in (("es", ""), ("en", "en/")):
                doc = (SITE / f"{pre}{s[lang]['slug']}" / "index.html").read_text(encoding="utf-8")
                t = re.search(r"<title>(.*?)</title>", doc).group(1)
                d = re.search(r'<meta name="description" content="([^"]+)"', doc).group(1)
                h = re.findall(r"<h1[^>]*>(.*?)</h1>", doc, re.S)
                self.assertEqual(len(h), 1, s[lang]["slug"])
                self.assertNotIn(t, titulos)
                self.assertNotIn(d, descs)
                self.assertNotIn(h[0], h1s)
                titulos.add(t), descs.add(d), h1s.add(h[0])
                self.assertIn('rel="canonical"', doc)
                self.assertIn('hreflang="', doc)

    def test_precios_publicados_coinciden(self):
        for s in SERVICIOS:
            for lang, pre in (("es", ""), ("en", "en/")):
                doc = (SITE / f"{pre}{s[lang]['slug']}" / "index.html").read_text(encoding="utf-8")
                self.assertIn(s[lang]["precio"][0], doc)
                for _, _, precio in s[lang]["paquetes"]:
                    self.assertIn(precio.replace("$", "$"), doc, (s[lang]["slug"], precio))

    def test_enlaces_internos_existen(self):
        rotos = []
        for p in html_paginas():
            for u in re.findall(r'(?:href|src|poster)="(/[^"#?]*)', p.read_text(encoding="utf-8")):
                if u.startswith("/_vercel/"):
                    continue
                f = SITE / u.lstrip("/")
                if not (f.is_file() or (f / "index.html").is_file()):
                    rotos.append((p.relative_to(SITE).as_posix(), u))
        self.assertFalse(rotos, rotos[:10])

    def test_robots_y_sitemap(self):
        self.assertIn("Allow: /", (SITE / "robots.txt").read_text(encoding="utf-8"))
        self.assertGreaterEqual((SITE / "sitemap.xml").read_text(encoding="utf-8").count("<loc>"), 24)

    def test_sin_scripts_ni_estilos_en_linea(self):
        """La CSP de vercel.json no permite nada en línea."""
        for p in html_paginas():
            doc = p.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"<script(?![^>]*\bsrc=)(?![^>]*application/ld\+json)[^>]*>", doc), p)
            self.assertNotIn("<style", doc, p)
            self.assertIsNone(re.search(r'\sstyle="', doc), p)


if __name__ == "__main__":
    unittest.main()
