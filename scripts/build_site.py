"""Genera site/ (HTML estático, sin JS) a partir de scripts/contenido.py y web/.
Español en / y en las rutas en español; inglés en /en/. Una página por servicio (nota 123).
Uso: python scripts/build_site.py   (después corre scripts/seo.py: og, JSON-LD, FAQ, llms.txt, 404, privacidad y términos)"""
from __future__ import annotations

import html
import json
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from contenido import EMAIL, PRODUCTOS, SERVICIOS, VIRALCLIP, WHATSAPP  # noqa: E402

WEB = ROOT / "web"
SITE = ROOT / "site"
HOST = "https://jeiperd-estudio.vercel.app"
CAL = "https://cal.com/viralclip-studio/15min"
E = html.escape
MEDIDAS = json.loads((WEB / "medidas.json").read_text(encoding="utf-8"))

T = {
    "es": {
        "marca": "Estudio Jeiperd", "lang": "es", "otro": "en", "otro_nombre": "English",
        "nav_serv": "Servicios", "nav_trab": "Trabajo", "nav_prod": "Productos", "contacto": "Escríbenos",
        "wa": "Escríbenos por WhatsApp", "wa_msg": "Hola, quiero información de Estudio Jeiperd",
        "wa_srv": "Hola, me interesa: {}", "ver_trab": "Ver el trabajo", "ver_precios": "Ver precios",
        "desde": "desde", "precios_h": "Precios", "pasos_h": "Cómo trabajamos", "muestra_h": "La muestra",
        "pago": "Antes de empezar te mandamos precio y plazo por escrito. Pagas con un enlace seguro de Creem: la mitad al empezar y la mitad a la entrega; los planes mensuales, al inicio de cada mes.",
        "paquete": "Paquete", "incluye": "Incluye", "precio": "Precio",
        "otros_h": "Otros servicios", "cierre_h": "¿Lo hablamos?",
        "cierre_p": "Respondemos por WhatsApp o por correo, en español o en inglés.",
        "tel": "WhatsApp +1 809 405 8523", "agenda": "Reservar 15 minutos",
        "pdf": "Descargar", "demo": "Grano Alto, marca de demostración",
        "pie": ("Estudio Jeiperd es el estudio creativo de Jeiperd Solutions, de Jeremy López, en República Dominicana. "
                "Grano Alto es una marca inventada para mostrar el trabajo: las fotos de café son de dominio público (Wikimedia Commons, CC0) "
                "y la música es de HoliznaCC0 (CC0). Los pagos los procesa Creem."),
        "priv": "Privacidad", "term": "Términos",
        "home_title": "Estudio creativo: reels, anuncios, 3D y webs | Estudio Jeiperd",
        "home_desc": "Estudio creativo en República Dominicana: reels mensuales, clips, kits de marca, anuncios, fotos de producto, 3D, webs, impresos y audio, con precio publicado.",
        "h1": "Todo lo que tu marca publica",
        "lead": "Reels, anuncios, fotos, 3D y webs desde República Dominicana, con precio publicado.",
        "serv_h": "Lo que hacemos y cuánto cuesta",
        "trab_h": "El trabajo",
        "trab_p": "Cada muestra es para la misma marca inventada, Grano Alto, un café de Jarabacoa, para que compares los servicios sobre un mismo producto.",
        "caso_h": "Grano Alto, de cero a la vitrina",
        "caso_p": "Lo que salió para una sola marca, en orden.",
        "caso": [("Logo", "SVG, AI, EPS y PDF; versión clara, oscura, horizontal e icono"),
                 ("Posts", "3 posts desde una plantilla PSD con la foto y el texto en capas"),
                 ("Carta", "2 páginas en PDF/X-4 para imprenta y una versión EPUB"),
                 ("Reel", "28 segundos en 1080 × 1920, con voz y subtítulos"),
                 ("Anuncios", "3 variantes de 6 segundos desde una misma plantilla"),
                 ("Audio", "Anuncio de radio mezclado a −14,6 LUFS y un jingle de 5 segundos"),
                 ("Vaso", "Modelo 3D de 8 y 12 oz, imprimible"),
                 ("Local", "Plano acotado en DWG, DXF y PDF")],
        "prod_h": "Para descargar",
        "prod_p": "Lo que hacemos para clientes, empaquetado: plantillas, overlays, LUTs, modelos 3D y más. Están en preparación.",
        "prod_link": "Ver los productos digitales",
        "vc": "¿Haces directos o podcast? ViralClip Pro, nuestra herramienta para creadores, corta los clips por ti.",
        "vc_link": "Conocer ViralClip Pro",
        "prod_title": "Productos digitales: plantillas, overlays y LUTs | Estudio Jeiperd",
        "prod_desc": "Plantillas PSD, overlays animados para directos, LUTs, kits de logos, modelos 3D y assets para Godot de Estudio Jeiperd. En preparación: pide aviso.",
        "prod_h1": "Productos digitales",
        "prod_lead": "Lo que hacemos para clientes, en paquetes para descargar.",
        "prev": "Precio previsto", "estado": "En preparación", "aviso": "Avísame cuando salga",
        "overlay": "Overlay animado con fondo transparente, sobre el fondo de esta página.",
    },
    "en": {
        "marca": "Estudio Jeiperd", "lang": "en", "otro": "es", "otro_nombre": "Español",
        "nav_serv": "Services", "nav_trab": "Work", "nav_prod": "Products", "contacto": "Contact",
        "wa": "Message us on WhatsApp", "wa_msg": "Hi, I'd like information about Estudio Jeiperd",
        "wa_srv": "Hi, I'm interested in: {}", "ver_trab": "See the work", "ver_precios": "See prices",
        "desde": "from", "precios_h": "Prices", "pasos_h": "How we work", "muestra_h": "The sample",
        "pago": "Before we start, you get the price and timeline in writing. You pay through a secure Creem link: half to start and half on delivery; monthly plans at the start of each month.",
        "paquete": "Package", "incluye": "Includes", "precio": "Price",
        "otros_h": "Other services", "cierre_h": "Shall we talk?",
        "cierre_p": "We reply on WhatsApp or by email, in Spanish or English.",
        "tel": "WhatsApp +1 809 405 8523", "agenda": "Book 15 minutes",
        "pdf": "Download", "demo": "Grano Alto, demo brand",
        "pie": ("Estudio Jeiperd is the creative studio of Jeiperd Solutions, run by Jeremy López in the Dominican Republic. "
                "Grano Alto is a brand invented to show the work: the coffee photos are public domain (Wikimedia Commons, CC0) "
                "and the music is by HoliznaCC0 (CC0). Payments are processed by Creem."),
        "priv": "Privacy", "term": "Terms",
        "home_title": "Creative studio: reels, ads, 3D and websites | Estudio Jeiperd",
        "home_desc": "Creative studio in the Dominican Republic: monthly reels, clips, brand kits, ads, product photos, 3D, websites, print and audio, with published prices.",
        "h1": "Everything your brand publishes",
        "lead": "Reels, ads, photos, 3D and websites from Santo Domingo, with prices shown.",
        "serv_h": "What we do and what it costs",
        "trab_h": "The work",
        "trab_p": "Every sample is for the same invented brand, Grano Alto, a coffee from Jarabacoa, so you can compare the services on one product.",
        "caso_h": "Grano Alto, from scratch to the shop window",
        "caso_p": "What came out for a single brand, in order.",
        "caso": [("Logo", "SVG, AI, EPS and PDF; light, dark, horizontal and icon versions"),
                 ("Posts", "3 posts from one PSD template with photo and text in layers"),
                 ("Menu", "2 pages in PDF/X-4 for print and an EPUB version"),
                 ("Reel", "28 seconds at 1080 × 1920, with voice-over and captions"),
                 ("Ads", "3 six-second variants from one template"),
                 ("Audio", "A radio ad mixed at −14.6 LUFS and a 5-second jingle"),
                 ("Cup", "3D model in 8 and 12 oz, printable"),
                 ("Shop", "Dimensioned floor plan in DWG, DXF and PDF")],
        "prod_h": "To download",
        "prod_p": "What we make for clients, packaged: templates, overlays, LUTs, 3D models and more. They are in preparation.",
        "prod_link": "See the digital products",
        "vc": "Do you stream or podcast? ViralClip Pro, our tool for creators, cuts the clips for you.",
        "vc_link": "Discover ViralClip Pro",
        "prod_title": "Digital products: templates, overlays and LUTs | Estudio Jeiperd",
        "prod_desc": "PSD templates, animated stream overlays, LUTs, logo kits, 3D models and Godot assets from Estudio Jeiperd. In preparation: ask to be notified.",
        "prod_h1": "Digital products",
        "prod_lead": "What we make for clients, packaged to download.",
        "prev": "Planned price", "estado": "In preparation", "aviso": "Notify me",
        "overlay": "Animated overlay with a transparent background, over this page's background.",
    },
}

# muestra principal del índice de trabajo (por servicio)
INDICE = {"reels": ("reel", "Reel"), "marca": ("logos", None), "anuncios": ("anuncio-espresso", None), "fotos": ("fotos-antes-despues", None),
          "360": ("vaso", None), "casas": ("casa-aerea", None), "impresos": ("carta", None), "audio": ("audio-onda", None)}


def ruta(lang: str, slug: str = "") -> str:
    base = "/" if lang == "es" else "/en/"
    return base + (slug + "/" if slug else "")


def wa(texto: str) -> str:
    return f"https://wa.me/{WHATSAPP}?text={quote(texto)}"


def img(nombre: str, alt: str, eager: bool = False) -> str:
    w, h = MEDIDAS[nombre]
    carga = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img src="/media/{nombre}.webp" width="{w}" height="{h}" alt="{E(alt)}" {carga}>'


def media(m: tuple, lang: str) -> str:
    tipo, archivo, alt_es, alt_en = m
    alt = alt_es if lang == "es" else alt_en
    if tipo == "img":
        return f'<figure class="pieza">{img(archivo, alt)}<figcaption>{E(alt)}</figcaption></figure>'
    if tipo == "video":
        return (f'<figure class="pieza pieza--vertical"><video controls preload="none" playsinline width="720" height="1280" poster="/media/{archivo}.webp" '
                f'aria-label="{E(alt)}"><source src="/media/{archivo}.mp4" type="video/mp4"></video><figcaption>{E(alt)}</figcaption></figure>')
    if tipo == "audio":
        return f'<figure class="pieza pieza--audio"><figcaption>{E(alt)}</figcaption><audio controls preload="none" src="/media/{archivo}"></audio></figure>'
    if tipo == "pdf":
        return f'<p class="descarga"><a class="btn btn--secondary" href="/media/{archivo}" download>{E(alt)}</a></p>'
    return ""


def cabeza(lang: str, title: str, desc: str, ruta_es: str, ruta_en: str) -> str:
    propia = ruta_es if lang == "es" else ruta_en
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{HOST}{propia}">
<link rel="alternate" hreflang="es" href="{HOST}{ruta_es}">
<link rel="alternate" hreflang="en" href="{HOST}{ruta_en}">
<link rel="alternate" hreflang="x-default" href="{HOST}{ruta_es}">
<meta name="theme-color" content="#0b1026">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/mona-sans-latin-wdth.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site.css">
</head>
"""


def nav(lang: str, ruta_otro: str) -> str:
    t = T[lang]
    return f"""<body>
<a class="saltar" href="#main">{"Saltar al contenido" if lang == "es" else "Skip to content"}</a>
<header class="masthead">
<div class="container masthead__bar">
<nav class="masthead__links" aria-label="{"Secciones" if lang == "es" else "Sections"}"><a href="{ruta(lang)}#servicios">{t["nav_serv"]}</a><a href="{ruta(lang)}#trabajo">{t["nav_trab"]}</a><a href="{ruta(lang, "productos-digitales" if lang == "es" else "digital-products")}">{t["nav_prod"]}</a></nav>
<a class="masthead__marca" href="{ruta(lang)}">{t["marca"]}</a>
<div class="masthead__acciones"><a href="{ruta_otro}" hreflang="{t["otro"]}" lang="{t["otro"]}">{t["otro_nombre"]}</a><a href="#contacto">{t["contacto"]}</a></div>
</div>
</header>
"""


def pie(lang: str) -> str:
    t = T[lang]
    return f"""<footer class="pie">
<div class="container pie__grid">
<p class="pie__marca">{t["marca"]}</p>
<p class="pie__texto">{E(t["pie"])}</p>
<p class="pie__links"><a href="/privacidad/">{t["priv"]}</a> <a href="/terminos/">{t["term"]}</a> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div>
</footer>
</body>
</html>
"""


def contacto(lang: str, texto_wa: str) -> str:
    t = T[lang]
    return f"""<section class="cierre container" id="contacto" aria-labelledby="h-contacto">
<h2 id="h-contacto">{t["cierre_h"]}</h2>
<p class="lead">{t["cierre_p"]}</p>
<ul class="cierre__datos">
<li><a class="btn btn--primary" href="{wa(texto_wa)}" rel="noopener">{t["wa"]}</a></li>
<li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li><a href="{CAL}" rel="noopener">{t["agenda"]}</a></li>
<li>{t["tel"]}</li>
</ul>
</section>
"""


def precio_txt(s: dict, lang: str) -> str:
    num, unidad = s[lang]["precio"]
    return f'{T[lang]["desde"]} US${num} {unidad}'


def portada(lang: str) -> str:
    t = T[lang]
    filas = "".join(
        f'<li><a class="fila" href="{ruta(lang, s[lang]["slug"])}"><span class="fila__nombre">{E(s[lang]["nombre"])}</span>'
        f'<span class="fila__corto">{E(s[lang]["corto"])}</span><span class="fila__precio">{E(precio_txt(s, lang))}</span></a></li>'
        for s in SERVICIOS)
    piezas = []
    for s in SERVICIOS:
        if s["id"] not in INDICE:
            continue
        nombre_img = INDICE[s["id"]][0]
        alt = next((m[2] if lang == "es" else m[3] for m in s["muestras"] if m[1] == nombre_img), s[lang]["nombre"])
        piezas.append(f'<li><a class="indice__item" href="{ruta(lang, s[lang]["slug"])}">'
                      f'<span class="indice__img">{img(nombre_img, alt)}</span>'
                      f'<span class="indice__nombre">{E(s[lang]["nombre"])}</span><span class="indice__meta">{E(t["demo"])}, 2026</span></a></li>')
    caso = "".join(f'<li><span class="log__que">{E(a)}</span><span class="log__como">{E(b)}</span></li>' for a, b in t["caso"])
    reel = SERVICIOS[0]["muestras"][0]
    return (cabeza(lang, t["home_title"], t["home_desc"], "/", "/en/") + nav(lang, ruta(t["otro"])) + f"""<main id="main">
<section class="hero container" aria-labelledby="h-hero">
<h1 id="h-hero" class="settle">{t["h1"]}</h1>
<p class="lead">{t["lead"]}</p>
<p class="acciones"><a class="btn btn--primary" href="{wa(t["wa_msg"])}" rel="noopener">{t["wa"]}</a><a class="btn btn--secondary" href="#trabajo">{t["ver_trab"]}</a></p>
</section>
<section class="banda" id="servicios" aria-labelledby="h-serv">
<div class="container">
<h2 id="h-serv">{t["serv_h"]}</h2>
<ul class="filas">{filas}</ul>
</div>
</section>
<section class="container seccion" id="trabajo" aria-labelledby="h-trab">
<h2 id="h-trab">{t["trab_h"]}</h2>
<p class="lead">{t["trab_p"]}</p>
<ul class="indice">{"".join(piezas)}</ul>
</section>
<section class="container seccion caso" aria-labelledby="h-caso">
<div class="caso__texto">
<h2 id="h-caso">{t["caso_h"]}</h2>
<p class="lead">{t["caso_p"]}</p>
<ol class="log">{caso}</ol>
</div>
{media(reel, lang)}
</section>
<section class="container seccion prod" aria-labelledby="h-prod">
<h2 id="h-prod">{t["prod_h"]}</h2>
<p>{t["prod_p"]} <a href="{ruta(lang, "productos-digitales" if lang == "es" else "digital-products")}">{t["prod_link"]}</a></p>
<p>{t["vc"]} <a href="{VIRALCLIP}" rel="noopener">{t["vc_link"]}</a></p>
</section>
{contacto(lang, t["wa_msg"])}</main>
""" + pie(lang))


def servicio(s: dict, lang: str) -> str:
    t, c = T[lang], s[lang]
    otro = s["en" if lang == "es" else "es"]
    num, unidad = c["precio"]
    filas = "".join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td><td class="num">{E(p)}</td></tr>' for a, b, p in c["paquetes"])
    pasos = "".join(f"<li>{E(p)}</li>" for p in c["pasos"])
    muestras = "".join(media(m, lang) for m in s["muestras"])
    otros = "".join(f'<li><a href="{ruta(lang, o[lang]["slug"])}">{E(o[lang]["nombre"])}</a></li>' for o in SERVICIOS if o is not s)
    re_es = ruta("es", s["es"]["slug"])
    re_en = ruta("en", s["en"]["slug"])
    return (cabeza(lang, c["title"], c["desc"], re_es, re_en) + nav(lang, ruta(t["otro"], otro["slug"])) + f"""<main id="main">
<section class="hero hero--servicio container" aria-labelledby="h-hero">
<p class="miga"><a href="{ruta(lang)}#servicios">{t["nav_serv"]}</a></p>
<h1 id="h-hero" class="settle">{E(c["h1"])}</h1>
<p class="lead">{E(c["lead"])}</p>
<p class="acciones"><a class="btn btn--primary" href="{wa(t["wa_srv"].format(c["nombre"]))}" rel="noopener">{t["wa"]}</a><a class="btn btn--secondary" href="#precios">{t["ver_precios"]}</a></p>
</section>
<section class="container seccion muestra" aria-labelledby="h-muestra">
<h2 id="h-muestra">{t["muestra_h"]}</h2>
<p class="lead">{E(c["muestra_txt"])}</p>
<div class="muestra__piezas">{muestras}</div>
</section>
<section class="banda" id="precios" aria-labelledby="h-precios">
<div class="container precios">
<h2 id="h-precios" class="visually-hidden">{t["precios_h"]}</h2>
<p class="cifra"><span class="cifra__num">US${E(num)}</span><span class="cifra__unidad">{E(unidad)}</span></p>
<table class="tabla">
<caption class="visually-hidden">{t["precios_h"]}: {E(c["nombre"])}</caption>
<thead><tr><th scope="col">{t["paquete"]}</th><th scope="col">{t["incluye"]}</th><th scope="col">{t["precio"]}</th></tr></thead>
<tbody>{filas}</tbody>
</table>
<p class="nota">{t["pago"]}</p>
</div>
</section>
<section class="container seccion" aria-labelledby="h-pasos">
<h2 id="h-pasos">{t["pasos_h"]}</h2>
<ol class="pasos">{pasos}</ol>
</section>
{contacto(lang, t["wa_srv"].format(c["nombre"]))}<nav class="container otros" aria-labelledby="h-otros"><h2 id="h-otros">{t["otros_h"]}</h2><ul>{otros}</ul></nav>
</main>
""" + pie(lang))


def productos(lang: str) -> str:
    t = T[lang]
    filas = "".join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td><td class="num">{E(p)}</td><td>{t["estado"]}</td></tr>' for a, b, p in PRODUCTOS[lang])
    return (cabeza(lang, t["prod_title"], t["prod_desc"], "/productos-digitales/", "/en/digital-products/")
            + nav(lang, ruta(t["otro"], "digital-products" if lang == "es" else "productos-digitales")) + f"""<main id="main">
<section class="hero hero--servicio container" aria-labelledby="h-hero">
<h1 id="h-hero" class="settle">{t["prod_h1"]}</h1>
<p class="lead">{t["prod_lead"]}</p>
<p class="acciones"><a class="btn btn--primary" href="{wa(t["aviso"] + ": " + t["prod_h1"])}" rel="noopener">{t["aviso"]}</a></p>
</section>
<section class="banda" aria-labelledby="h-lista">
<div class="container">
<h2 id="h-lista" class="visually-hidden">{"Catálogo previsto" if lang == "es" else "Planned catalogue"}</h2>
<table class="tabla">
<thead><tr><th scope="col">{t["paquete"]}</th><th scope="col">{t["incluye"]}</th><th scope="col">{t["prev"]}</th><th scope="col">{"Estado" if lang == "es" else "Status"}</th></tr></thead>
<tbody>{filas}</tbody>
</table>
</div>
</section>
<section class="container seccion muestra" aria-labelledby="h-overlay">
<h2 id="h-overlay">{"Un overlay de muestra" if lang == "es" else "A sample overlay"}</h2>
<p class="lead">{t["overlay"]}</p>
<figure class="pieza pieza--vertical"><video controls preload="none" playsinline width="720" height="1280" poster="/media/overlay-siguenos.webp" aria-label="Overlay"><source src="/media/overlay-siguenos.webm" type="video/webm"></video></figure>
</section>
<section class="container seccion prod" aria-labelledby="h-vc">
<h2 id="h-vc">ViralClip Pro</h2>
<p>{t["vc"]} <a href="{VIRALCLIP}" rel="noopener">{t["vc_link"]}</a></p>
</section>
{contacto(lang, t["aviso"] + ": " + t["prod_h1"])}</main>
""" + pie(lang))


def main() -> None:
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    shutil.copytree(WEB / "fonts", SITE / "fonts")
    shutil.copytree(WEB / "media", SITE / "media")
    # una sola hoja: las @import de tokens.css y base.css se incrustan (menos peticiones en cadena)
    css = (WEB / "site.css").read_text(encoding="utf-8")
    for f in ("tokens.css", "base.css"):
        css = css.replace(f'@import url("./{f}");', (WEB / f).read_text(encoding="utf-8").strip())
    (SITE / "site.css").write_text(css, encoding="utf-8")
    for f in ("favicon.svg", "vercel.json", "og.png"):
        if (WEB / f).exists():
            shutil.copy(WEB / f, SITE / f)
    paginas = {"/": portada("es"), "/en/": portada("en"),
               "/productos-digitales/": productos("es"), "/en/digital-products/": productos("en")}
    for s in SERVICIOS:
        paginas[ruta("es", s["es"]["slug"])] = servicio(s, "es")
        paginas[ruta("en", s["en"]["slug"])] = servicio(s, "en")
    for r, doc in paginas.items():
        d = SITE / r.strip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(doc, encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {HOST}/sitemap.xml\n", encoding="utf-8")
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"<url><loc>{HOST}{r}</loc></url>\n" for r in paginas) + "</urlset>\n", encoding="utf-8")
    faq = {ruta(l, s[l]["slug"]): [{"q": q, "a": a} for q, a in s[l]["faq"]] for s in SERVICIOS for l in ("es", "en")}
    (ROOT / "seo").mkdir(exist_ok=True)
    (ROOT / "seo" / "faq.json").write_text(json.dumps(faq, ensure_ascii=False, indent=1), encoding="utf-8")
    print("site/ listo:", len(paginas), "páginas")


if __name__ == "__main__":
    main()
    import seo  # og, twitter, JSON-LD, FAQ, llms.txt, 404, privacidad, términos, IndexNow, Markdown para agentes
    print("SEO completado en", seo.completar(ROOT), "páginas")
