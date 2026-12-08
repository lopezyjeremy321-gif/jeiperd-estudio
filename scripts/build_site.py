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
GALERIA = json.loads((WEB / "galeria.json").read_text(encoding="utf-8")) if (WEB / "galeria.json").exists() else {}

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
                "Grano Alto y las demás marcas de las muestras (Marea, Dental Brisa, El Tornillo y otras) son inventadas para mostrar el trabajo: las fotos de café son de dominio público (Wikimedia Commons, CC0) "
                "y la música es de HoliznaCC0 (CC0). Los pagos los procesa Creem."),
        "priv": "Privacidad", "term": "Términos",
        "home_title": "Estudio creativo: reels, anuncios, 3D y webs | Estudio Jeiperd",
        "home_desc": "Estudio creativo en República Dominicana: reels mensuales, clips, kits de marca, anuncios, fotos de producto, 3D, webs, impresos y audio, con precio publicado.",
        "h1": "Todo lo que tu marca <em>publica</em>",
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
                "Grano Alto and the other sample brands (Marea, Dental Brisa, El Tornillo and more) are invented to show the work: the coffee photos are public domain (Wikimedia Commons, CC0) "
                "and the music is by HoliznaCC0 (CC0). Payments are processed by Creem."),
        "priv": "Privacy", "term": "Terms",
        "home_title": "Creative studio: reels, ads, 3D and websites | Estudio Jeiperd",
        "home_desc": "Creative studio in the Dominican Republic: monthly reels, clips, brand kits, ads, product photos, 3D, websites, print and audio, with published prices.",
        "h1": "Everything your brand <em>publishes</em>",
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


def mini(nombre: str) -> str:
    w, h = MEDIDAS[f"mini-{nombre}"]
    return f'<img src="/media/mini-{nombre}.webp" width="{w}" height="{h}" alt="" decoding="async">'


def vid(nombre: str, clase: str = "", auto: bool = True, poster: str = "") -> str:
    """Video mudo en bucle que site.js reproduce solo a la vista (sin JS o con movimiento reducido queda el póster)."""
    return (f'<video class="{clase}" muted loop playsinline preload="none" {"data-auto" if auto else ""} width="360" height="640" '
            f'poster="/media/{poster or "mini-" + nombre.replace("muro-", "")}.webp" aria-hidden="true" tabindex="-1">'
            f'<source src="/media/{nombre}.mp4" type="video/mp4"></video>')


MURO = [  # columnas del muro del héroe: piezas reales de la demo, decorativas (todas aparecen más abajo con su texto)
    ["v:muro-reel", "logos", "post-1", "v:muro-anuncio-espresso", "casa-aerea"],
    ["carta", "v:muro-anuncio-capuchino", "vaso", "landing", "v:muro-intro-logo"],
    ["foto-4x5-3", "tarjetas", "v:muro-anuncio-cold-brew", "post-2", "casa-maqueta"],
]


def muro() -> str:
    cols = []
    for n, col in enumerate(MURO):
        tiles = "".join(f'<div class="muro__pieza">{vid(p[2:]) if p.startswith("v:") else mini(p)}</div>' for p in col)
        # la columna se repite una vez para que el bucle no tenga salto; la copia va oculta a lectores
        cols.append(f'<div class="muro__col muro__col--{n}"><div class="muro__pista">{tiles}{tiles}</div></div>')
    return f'<div class="muro" aria-hidden="true"><div class="muro__plano">{"".join(cols)}</div></div>'


def cinta(lang: str, inversa: bool = False) -> str:
    nombres = "".join(f'<li>{E(s[lang]["nombre"])}</li>' for s in SERVICIOS)
    return (f'<div class="cinta{" cinta--inversa" if inversa else ""}" aria-hidden="true"><ul class="cinta__pista">{nombres}{nombres}</ul></div>')


def visor(modelo: str, alt: str, poster: str) -> str:
    return (f'<model-viewer class="visor" src="/3d/{modelo}.glb" alt="{E(alt)}" camera-controls disable-zoom auto-rotate auto-rotate-delay="0" field-of-view="22deg" '
            f'rotation-per-second="18deg" interaction-prompt="none" shadow-intensity="1" exposure="1.05" touch-action="pan-y" '
            f'loading="lazy" data-poster="{poster}"></model-viewer>')


def navegador(lang: str, heroe: bool = False, mid: str = "") -> str:
    """Ventana de navegador con el recorrido grabado de una landing de muestra y un enlace para abrirla de verdad.
    Sin mid: la de Grano Alto (granoalto.do); con mid: la grabación de esa marca de la galería."""
    n = f"galeria/webs-web-recorrido-{mid}" if mid else "landing-vivo"
    w, h = MEDIDAS[n]
    abrir = "Ábrela y tócala" if lang == "es" else "Open it and try it"
    barra = f"/muestras/{mid}/" if mid else "granoalto.do"
    return (f'<figure class="navegador{" navegador--heroe" if heroe else ""}" data-inclina>'
            f'<div class="navegador__barra" aria-hidden="true"><span></span><span></span><span></span><p>{barra}</p></div>'
            f'<video class="navegador__video" muted loop playsinline preload="none" data-auto width="{w}" height="{h}" poster="/media/{n}.webp" '
            f'aria-hidden="true" tabindex="-1"><source src="/media/{n}.mp4" type="video/mp4"></video>'
            f'<figcaption><a class="btn btn--secondary" href="/muestras/{mid or "grano-alto"}/">{abrir} <span aria-hidden="true">↗</span></a></figcaption></figure>')


def compara(n: str, lang: str) -> str:
    et = ("Antes", "Después", "Mueve para comparar antes y después") if lang == "es" else ("Before", "After", "Slide to compare before and after")
    wa_, ha_ = MEDIDAS[f"antes-{n}"]
    return (f'<figure class="compara">'
            f'<img class="compara__antes" src="/media/antes-{n}.webp" width="{wa_}" height="{ha_}" alt="{et[0]}" loading="lazy" decoding="async">'
            f'<img class="compara__despues" src="/media/despues-{n}.webp" width="{wa_}" height="{ha_}" alt="{et[1]}" loading="lazy" decoding="async">'
            f'<span class="compara__et compara__et--a" aria-hidden="true">{et[0]}</span><span class="compara__et compara__et--d" aria-hidden="true">{et[1]}</span>'
            f'<input type="range" min="0" max="100" value="50" aria-label="{et[2]}"></figure>')


def _huella(p: str) -> str:
    import hashlib
    return hashlib.sha256((Path(__file__).resolve().parent.parent / "web" / p).read_bytes()).hexdigest()[:10]


# huella del contenido en la URL: el navegador guarda site.css y site.js una semana; si cambian, la URL cambia y se baja la nueva
VERSION = {"css": _huella("site.css"), "js": _huella("js/site.js")}


def cabeza(lang: str, title: str, desc: str, ruta_es: str, ruta_en: str, tres: bool = False) -> str:
    propia = ruta_es if lang == "es" else ruta_en
    modulo = '<script type="module" src="/js/model-viewer.min.js"></script>\n' if tres else ""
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
<meta name="theme-color" content="#f6f1e7">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/mona-sans-latin-wdth.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site.css?v={VERSION["css"]}">
<script src="/js/site.js?v={VERSION["js"]}" defer></script>
{modulo}</head>
"""


def nav(lang: str, ruta_otro: str) -> str:
    t = T[lang]
    return f"""<body>
<a class="saltar" href="#main">{"Saltar al contenido" if lang == "es" else "Skip to content"}</a>
<div class="progreso" aria-hidden="true"></div>
<div class="grano" aria-hidden="true"></div>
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
    return f"""<div class="cierre-caja tono--flamboyan"><section class="cierre container" id="contacto" aria-labelledby="h-contacto">
<h2 id="h-contacto">{t["cierre_h"]}</h2>
<p class="lead">{t["cierre_p"]}</p>
<ul class="cierre__datos">
<li><a class="btn btn--primary" href="{wa(texto_wa)}" rel="noopener">{t["wa"]}</a></li>
<li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li><a href="{CAL}" rel="noopener">{t["agenda"]}</a></li>
<li>{t["tel"]}</li>
</ul>
</section></div>
"""


def precio_txt(s: dict, lang: str) -> str:
    num, unidad = s[lang]["precio"]
    return f'{T[lang]["desde"]} US${num} {unidad}'


VISTA = {"reels": "reel", "clips": "reel", "marca": "logos", "anuncios": "anuncio-espresso", "fotos": "foto-4x5-3", "360": "vaso",
         "casas": "casa-aerea", "webs": "landing", "impresos": "carta", "audio": "audio-onda"}

CIFRAS = {
    "es": [("28", 0, "s", "dura el reel de la demo, con voz y subtítulos"), ("-14.6", 1, "LUFS", "el volumen del anuncio de radio, listo para redes"),
           ("240", 0, "m²", "construidos en la casa 3D que puedes girar aquí"), ("10", 0, "servicios", "cada uno con su página y su precio")],
    "en": [("28", 0, "s", "the demo reel's length, with voice-over and captions"), ("-14.6", 1, "LUFS", "the radio ad's loudness, ready for social"),
           ("240", 0, "m²", "built area of the 3D house you can spin here"), ("10", 0, "services", "each with its own page and price")],
}

TXT = {
    "es": {"tres_h": "Gírala tú", "tres_p": "La casa de la demo en 3D, en tu navegador. Arrástrala para girarla y verla desde cualquier lado.",
           "tres_link": "Recorridos 3D de casas", "cifras_h": "Medido, no prometido", "trab_mas": "Abrir",
           "compara_h": "Arrastra la línea", "compara_p": "La misma foto antes y después del ajuste de color de la marca."},
    "en": {"tres_h": "Spin it yourself", "tres_p": "The demo house in 3D, in your browser. Drag it to turn it and see it from any side.",
           "tres_link": "3D house walkthroughs", "cifras_h": "Measured, not promised", "trab_mas": "Open",
           "compara_h": "Drag the line", "compara_p": "The same photo before and after the brand's colour grade."},
}


def cifras(lang: str) -> str:
    items = []
    for num, dec, unidad, txt in CIFRAS[lang]:
        mostrado = (num.replace("-", "−").replace(".", "," if lang == "es" else "."))
        items.append(f'<li class="cifras__item"><p class="cifras__num"><span data-contar="{num}" data-dec="{dec}">{mostrado}</span>'
                     f'<span class="cifras__unidad">{E(unidad)}</span></p><p class="cifras__txt">{E(txt)}</p></li>')
    return "".join(items)


PANEL = {
    "es": {"lugar": "Santo Domingo, República Dominicana", "pregunta": "¿Qué quieres crear?",
           "ideas": ["reels para mi cafetería", "anuncios para Instagram", "la web de mi negocio", "fotos de mis productos", "un recorrido 3D de la casa"],
           "chips": [("reels", "Reels"), ("anuncios", "Anuncios"), ("fotos", "Fotos"), ("360", "Video 360°"), ("casas", "Casas 3D"), ("webs", "Webs"), ("marca", "Marca")],
           "datos": [("10", "servicios"), ("ES / EN", "idiomas"), ("US$", "precio a la vista")], "etiqueta": "Ir a un servicio"},
    "en": {"lugar": "Santo Domingo, Dominican Republic", "pregunta": "What do you want to make?",
           "ideas": ["reels for my coffee shop", "ads for Instagram", "my business website", "photos of my products", "a 3D tour of the house"],
           "chips": [("reels", "Reels"), ("anuncios", "Ads"), ("fotos", "Photos"), ("360", "360° video"), ("casas", "3D houses"), ("webs", "Websites"), ("marca", "Brand")],
           "datos": [("10", "services"), ("ES / EN", "languages"), ("US$", "prices shown")], "etiqueta": "Go to a service"},
}


def panel(lang: str) -> str:
    """Barra tipo app: "¿Qué quieres crear?" con un campo que escribe ideas, botón de WhatsApp y atajos a cada servicio."""
    t, p = T[lang], PANEL[lang]
    por_id = {s["id"]: s for s in SERVICIOS}
    chips = "".join(f'<li><a class="chip" href="{ruta(lang, por_id[i][lang]["slug"])}">{E(n)}</a></li>' for i, n in p["chips"])
    ideas = E("|".join(p["ideas"]))
    return (f'<div class="pedido">'
            f'<p class="pedido__pregunta">{E(p["pregunta"])}</p>'
            f'<div class="pedido__barra"><p class="pedido__campo" aria-hidden="true"><span data-escribe="{ideas}">{E(p["ideas"][0])}</span><span class="pedido__cursor"></span></p>'
            f'<a class="btn btn--primary pedido__btn" href="{wa(t["wa_msg"])}" rel="noopener"><span>{t["wa"]}</span></a></div>'
            f'<nav aria-label="{E(p["etiqueta"])}"><ul class="pedido__chips">{chips}</ul></nav></div>')


# Vitrina del héroe: piezas reales, enteras (sin recortar), con la misma altura y el mismo espacio entre ellas.
VITRINA = [("v", "reel", "reels", {"es": "Reel", "en": "Reel"}),
           ("web", "landing-vivo", "webs", {"es": "Web", "en": "Website"}),
           ("v", "anuncio-espresso", "anuncios", {"es": "Anuncio", "en": "Ad"}),
           ("i", "casa-aerea", "casas", {"es": "Casa 3D", "en": "3D house"}),
           ("i", "foto-4x5-3", "fotos", {"es": "Foto", "en": "Photo"}),
           ("v", "anuncio-capuchino", "anuncios", {"es": "Anuncio", "en": "Ad"}),
           ("i", "logos", "marca", {"es": "Marca", "en": "Brand"}),
           ("i", "vaso", "360", {"es": "Producto 360°", "en": "360° product"}),
           ("v", "intro-logo", "marca", {"es": "Logo animado", "en": "Animated logo"}),
           ("i", "carta", "impresos", {"es": "Impreso", "en": "Print"}),
           ("v", "anuncio-cold-brew", "anuncios", {"es": "Anuncio", "en": "Ad"})]


def vitrina(lang: str) -> str:
    por_id = {s["id"]: s for s in SERVICIOS}
    def tira(copia: bool) -> str:
        out = []
        for tipo, n, sid, tag in VITRINA:
            if tipo == "v":
                medio = (f'<video muted loop playsinline preload="none" data-auto width="360" height="640" poster="/media/{n}.webp" tabindex="-1">'
                         f'<source src="/media/muro-{n}.mp4" type="video/mp4"></video>')
            elif tipo == "web":
                w, h = MEDIDAS["landing-vivo"]
                medio = (f'<span class="vit__barra"><span></span><span></span><span></span></span>'
                         f'<video muted loop playsinline preload="none" data-auto width="{w}" height="{h}" poster="/media/landing-vivo.webp" tabindex="-1">'
                         f'<source src="/media/landing-vivo.mp4" type="video/mp4"></video>')
            else:
                w, h = MEDIDAS[n]
                medio = f'<img src="/media/{n}.webp" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">'
            enlace = f' tabindex="-1"' if copia else ""
            out.append(f'<li class="vit vit--{tipo}"><a href="{ruta(lang, por_id[sid][lang]["slug"])}"{enlace}>'
                       f'<span class="vit__medio">{medio}</span><span class="vit__tag">{E(tag[lang])}</span>'
                       f'<span class="visually-hidden">{E(por_id[sid][lang]["nombre"])}</span></a></li>')
        return "".join(out)
    return (f'<div class="vitrina"><ul class="vitrina__pista">{tira(False)}</ul>'
            f'<ul class="vitrina__pista" aria-hidden="true">{tira(True)}</ul></div>')


PORQUE = {
    "es": {"h": "Lo que otras agencias esconden, aquí está <em>a la vista</em>",
           "items": [("El precio está en la página", "No hay que agendar una llamada para saber cuánto cuesta. Cada servicio tiene su precio publicado."),
                     ("Pagas por pieza, no por créditos", "Nada de saldos que vencen ni colas de pedidos. Pides un trabajo y sabes qué recibes."),
                     ("Una sola persona de principio a fin", "Hablas siempre con el mismo contacto, que conoce tu marca y no rota cada mes."),
                     ("Todo lo que publicas, en un lugar", "Reels, anuncios, fotos, 3D, webs, impresos y audio, con el mismo estilo de marca.")]},
    "en": {"h": "What other agencies hide is <em>right here</em>",
           "items": [("The price is on the page", "No call needed to find out what it costs. Every service has its price published."),
                     ("Pay per piece, not credits", "No balances that expire and no request queues. You order a piece and know what you get."),
                     ("One person from start to finish", "You always talk to the same contact, who knows your brand and does not rotate every month."),
                     ("Everything you publish, in one place", "Reels, ads, photos, 3D, websites, print and audio, in the same brand style.")]},
}
PASOS = {
    "es": {"h": "Cómo trabajamos", "items": [("Escríbenos", "Por WhatsApp o correo, con lo que necesitas."),
                                             ("Te mandamos la propuesta", "Precio, alcance y plazo por escrito, antes de empezar."),
                                             ("Pagas la mitad y arrancamos", "El pago va por un enlace seguro de Creem."),
                                             ("Entrega y la otra mitad", "Revisas, pides ajustes y recibes los archivos finales.")]},
    "en": {"h": "How we work", "items": [("Message us", "On WhatsApp or by email, with what you need."),
                                          ("We send the proposal", "Price, scope and timeline in writing, before we start."),
                                          ("Pay half and we start", "Payment goes through a secure Creem link."),
                                          ("Delivery and the other half", "You review, ask for tweaks and get the final files.")]},
}


def porque(lang: str) -> str:
    p = PORQUE[lang]
    items = "".join(f'<li class="porque__item" data-inclina><span class="porque__n" aria-hidden="true">0{i}</span><h3>{E(a)}</h3><p>{E(b)}</p></li>'
                    for i, (a, b) in enumerate(p["items"], 1))
    return (f'<section class="porque tono--tinta" aria-labelledby="h-porque"><div class="container"><h2 id="h-porque">{p["h"]}</h2>'
            f'<ul class="porque__lista">{items}</ul></div></section>')


def pasos_home(lang: str) -> str:
    p = PASOS[lang]
    items = "".join(f'<li><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in p["items"])
    return (f'<section class="container seccion pasos-home" aria-labelledby="h-pasos-home"><h2 id="h-pasos-home" class="titular">{E(p["h"])}</h2>'
            f'<ol class="pasos-home__lista">{items}</ol></section>')


# Muro del héroe: cinco columnas escalonadas; cada pieza es de una de las 10 marcas de demostración y de un servicio distinto,
# para que se vea la variedad real (antes eran todas de Grano Alto). Tipos: gv video vertical, gw web grabada, gi imagen, g3 producto 3D.
MURO_HOME = [
    [("gv", "galeria/anuncios-anuncio-9x16-marea", "anuncios", {"es": "Anuncio", "en": "Ad"}, "Marea"),
     ("gi", "galeria/marca-tablero-larimar-azul", "marca", {"es": "Marca", "en": "Brand"}, "Larimar Azul")],
    [("gw", "galeria/webs-web-recorrido-ritmo-gym", "webs", {"es": "Web", "en": "Website"}, "Ritmo Gym"),
     ("gi", "galeria/fotos-foto-escena-cacao-samana", "fotos", {"es": "Foto de producto", "en": "Product photo"}, "Cacao Samaná")],
    [("g3", "dental-brisa", "360", {"es": "Producto 3D", "en": "3D product"}, "Dental Brisa"),
     ("gv", "galeria/marca-logo-9x16-saona-tours", "marca", {"es": "Logo animado", "en": "Animated logo"}, "Saona Tours")],
    [("gv", "galeria/anuncios-anuncio-9x16-flor-de-bayahibe", "anuncios", {"es": "Anuncio", "en": "Ad"}, "Flor de Bayahíbe"),
     ("gi", "galeria/impresos-menu-el-tornillo", "impresos", {"es": "Impreso", "en": "Print"}, "El Tornillo")],
    [("gi", "galeria/casas-casa-bloque-uno", "casas", {"es": "Casa 3D", "en": "3D house"}, "Bloque Uno"),
     ("gi", "galeria/reels-reels-calendario-grano-alto", "reels", {"es": "Contenido del mes", "en": "Monthly content"}, "Grano Alto")],
]


def muro_home(lang: str) -> str:
    por_id = {s["id"]: s for s in SERVICIOS}
    demo = "Marca inventada" if lang == "es" else "Made-up brand"
    cols = []
    for col in MURO_HOME:
        out = []
        for tipo, n, sid, tag, marca in col:
            if tipo in ("gv", "gw"):
                w, h = MEDIDAS[n]
                barra = '<span class="pz__barra" aria-hidden="true"><span></span><span></span><span></span></span>' if tipo == "gw" else ""
                medio = (f'{barra}<video muted loop playsinline preload="none" data-auto width="{w}" height="{h}" poster="/media/{n}.webp" tabindex="-1" aria-hidden="true">'
                         f'<source src="/media/{n}.mp4" type="video/mp4"></video>')
            elif tipo == "g3":
                medio = (f'<model-viewer class="pz__3d" src="/3d/productos/{n}.glb" alt="{E(tag[lang])}: {E(marca)}" tabindex="-1" auto-rotate auto-rotate-delay="0" '
                         f'camera-orbit="25deg 72deg auto" rotation-per-second="30deg" interaction-prompt="none" shadow-intensity="1" exposure="1.05" loading="lazy" '
                         f'poster="/media/galeria/360-giro-{n}.webp"></model-viewer>')
            else:
                w, h = MEDIDAS[n]
                medio = f'<img src="/media/{n}.webp" width="{w}" height="{h}" alt="" decoding="async">'
            clase = {"gv": "v", "gw": "web", "gi": "i", "g3": "3d"}[tipo]
            out.append(f'<li class="pz pz--{clase}"><a href="{ruta(lang, por_id[sid][lang]["slug"])}">{medio}'
                       f'<span class="pz__tag">{E(tag[lang])}<span class="pz__marca">{E(marca)}</span></span>'
                       f'<span class="visually-hidden">: {E(por_id[sid][lang]["nombre"])}. {demo}.</span></a></li>')
        cols.append(f'<ul class="muro__col">{"".join(out)}</ul>')
    return f'<div class="muro">{"".join(cols)}</div>'


def sello(lang: str) -> str:
    txt = "Precio a la vista en cada servicio" if lang == "es" else "Every price shown on the page"
    return ('<div class="sello" aria-hidden="true"><svg viewBox="0 0 120 120"><defs><path id="sello-c" d="M60 60m-46 0a46 46 0 1 1 92 0a46 46 0 1 1-92 0"/></defs>'
            f'<text><textPath href="#sello-c">{E(txt)} ✺ </textPath></text></svg><span class="sello__centro">US$</span></div>')


BLOQUES = {
    "es": [
        ("mar", "Video", "Reels y anuncios que <em>se mueven</em>",
         "Editamos y animamos video vertical con voz, música y subtítulos, listo para Instagram, TikTok y Reels. Dale play: son piezas de la demo.",
         ["reels", "clips", "anuncios", "audio"]),
        ("mango", "Diseño y marca", "Una marca que <em>se reconoce</em>",
         "Logo, colores, posts, cartas e impresos con un mismo estilo, y fotos de producto ajustadas a tu marca. Arrastra la línea de la foto.",
         ["marca", "impresos", "fotos"]),
        ("cielo", "3D", "Muéstralo en <em>3D</em> antes de hacerlo",
         "Productos que giran 360° y casas que se recorren antes de construirlas. Arrastra la casa para verla por todos lados.",
         ["360", "casas"]),
        ("flamboyan", "Web", "Webs que dan ganas de <em>tocar</em>",
         "Landings con animación y 3D, en español e inglés, rápidas y listas para vender por WhatsApp. Esta es una muestra de verdad: ábrela.",
         ["webs"]),
    ],
    "en": [
        ("mar", "Video", "Reels and ads that <em>move</em>",
         "We edit and animate vertical video with voice-over, music and captions, ready for Instagram, TikTok and Reels. Press play: these are demo pieces.",
         ["reels", "clips", "anuncios", "audio"]),
        ("mango", "Design and brand", "A brand people <em>recognise</em>",
         "Logo, colours, posts, menus and print in one style, plus product photos graded to your brand. Drag the line on the photo.",
         ["marca", "impresos", "fotos"]),
        ("cielo", "3D", "Show it in <em>3D</em> before you make it",
         "Products that spin 360° and houses you can walk around before they are built. Drag the house to see every side.",
         ["360", "casas"]),
        ("flamboyan", "Web", "Websites you want to <em>touch</em>",
         "Landing pages with motion and 3D, in Spanish and English, fast and ready to sell over WhatsApp. This is a real sample: open it.",
         ["webs"]),
    ],
}


def bp_video(n: str, cap: str) -> str:
    return (f'<figure class="bp" data-inclina><video muted loop playsinline preload="none" data-auto width="360" height="640" poster="/media/{n}.webp" aria-hidden="true" tabindex="-1">'
            f'<source src="/media/muro-{n}.mp4" type="video/mp4"></video><figcaption>{E(cap)}</figcaption></figure>')


def bp_gv(n: str, cap: str) -> str:
    """Video vertical de la galería de las 10 marcas."""
    w, h = MEDIDAS[n]
    return (f'<figure class="bp" data-inclina><video muted loop playsinline preload="none" data-auto width="{w}" height="{h}" poster="/media/{n}.webp" aria-hidden="true" tabindex="-1">'
            f'<source src="/media/{n}.mp4" type="video/mp4"></video><figcaption>{E(cap)}</figcaption></figure>')


def bp_img(n: str, alt: str) -> str:
    return f'<figure class="bp" data-inclina>{img(n, alt)}<figcaption>{E(alt)}</figcaption></figure>'


def bloques(lang: str) -> str:
    por_id = {s["id"]: s for s in SERVICIOS}
    es = lang == "es"
    piezas = {
        "mar": '<div class="bloque__piezas bloque__piezas--3">' + bp_gv("galeria/anuncios-anuncio-9x16-ritmo-gym", "Anuncio de Ritmo Gym" if es else "Ritmo Gym ad")
               + bp_gv("galeria/marca-logo-9x16-marea", "Logo animado de Marea" if es else "Marea animated logo")
               + bp_gv("galeria/anuncios-anuncio-9x16-cacao-samana", "Anuncio de Cacao Samaná" if es else "Cacao Samaná ad") + '</div>',
        "mango": '<div class="bloque__piezas bloque__piezas--marca">' + bp_img("galeria/marca-tablero-dental-brisa", "Identidad de Dental Brisa" if es else "Dental Brisa identity")
                 + bp_img("galeria/impresos-menu-marea", "Menú impreso de Marea" if es else "Marea printed menu")
                 + f'<div class="bp">{compara("sonrisa", lang)}<p class="visually-hidden">{"Foto antes y después" if es else "Photo before and after"}</p></div></div>',
        "cielo": '<div class="bloque__piezas bloque__piezas--tres">'
                 + visor("casa", "Modelo 3D de la casa de dos niveles con piscina" if es else "3D model of the two-storey house with pool", "casa-aerea")
                 + visor("productos/larimar-azul", "Estuche de aretes de Larimar Azul en 3D, para girar" if es else "Larimar Azul earring box in 3D, drag to turn", "galeria/360-giro-larimar-azul") + '</div>',
        "flamboyan": navegador(lang, mid="saona-tours"),
    }
    out = []
    for tono, eti, h, p, ids in BLOQUES[lang]:
        srv = "".join(f'<li><a href="{ruta(lang, por_id[i][lang]["slug"])}">{E(por_id[i][lang]["nombre"])}<span>{E(precio_txt(por_id[i], lang))}</span></a></li>' for i in ids)
        out.append(f'<section class="bloque tono--{tono}" aria-labelledby="h-b-{tono}"><div class="container bloque__grid">'
                   f'<div class="bloque__texto"><p class="eti">{E(eti)}</p><h2 id="h-b-{tono}">{h}</h2><p>{E(p)}</p><ul class="bloque__srv">{srv}</ul></div>'
                   f'{piezas[tono]}</div></section>')
    return f'<div class="bloques" id="trabajo">{"".join(out)}</div>'


TONO = {"reels": "mar", "clips": "mar", "anuncios": "mar", "audio": "mar", "marca": "mango", "impresos": "mango", "fotos": "mango",
        "360": "cielo", "casas": "cielo", "webs": "flamboyan"}


def portada(lang: str) -> str:
    t, x = T[lang], TXT[lang]
    filas = "".join(
        f'<li><a class="fila" href="{ruta(lang, s[lang]["slug"])}" data-vista="/media/mini-{VISTA.get(s["id"], "logos")}.webp">'
        f'<span class="fila__nombre">{E(s[lang]["nombre"])}</span>'
        f'<span class="fila__corto">{E(s[lang]["corto"])}</span><span class="fila__precio">{E(precio_txt(s, lang))}</span></a></li>'
        for s in SERVICIOS)
    caso = "".join(f'<li><span class="log__que">{E(a)}</span><span class="log__como">{E(b)}</span></li>' for a, b in t["caso"])
    return (cabeza(lang, t["home_title"], t["home_desc"], "/", "/en/", tres=True) + nav(lang, ruta(t["otro"])) + f"""<div class="flota" aria-hidden="true"><img src="/media/mini-logos.webp" width="360" height="228" alt=""></div>
<main id="main">
<section class="hero hero--centro" data-luz aria-labelledby="h-hero">
<div class="hero__aura" aria-hidden="true"></div>
{sello(lang)}
<div class="container hero__texto">
<p class="eti">{"Estudio creativo en Santo Domingo" if lang == "es" else "Creative studio in Santo Domingo"}</p>
<h1 id="h-hero" data-letras>{t["h1"]}</h1>
<p class="lead">{t["lead"]}</p>
{panel(lang)}
</div>
{muro_home(lang)}
</section>
{cinta(lang)}
<section class="banda" id="servicios" aria-labelledby="h-serv">
<div class="container">
<h2 id="h-serv" class="titular">{t["serv_h"]}</h2>
<ul class="filas">{filas}</ul>
</div>
</section>
{bloques(lang)}
{porque(lang)}
<section class="container seccion cifras" aria-labelledby="h-cifras">
<h2 id="h-cifras" class="titular">{x["cifras_h"]}</h2>
<ul class="cifras__lista">{cifras(lang)}</ul>
</section>
<section class="container seccion caso" aria-labelledby="h-caso">
<div class="caso__texto">
<h2 id="h-caso" class="titular">{t["caso_h"]}</h2>
<p class="lead">{t["caso_p"]}</p>
</div>
<ol class="log">{caso}</ol>
</section>
{pasos_home(lang)}
<section class="container seccion prod" aria-labelledby="h-prod">
<h2 id="h-prod">{t["prod_h"]}</h2>
<p>{t["prod_p"]} <a href="{ruta(lang, "productos-digitales" if lang == "es" else "digital-products")}">{t["prod_link"]}</a></p>
<p>{t["vc"]} <a href="{VIRALCLIP}" rel="noopener">{t["vc_link"]}</a></p>
</section>
{cinta(lang, inversa=True)}
{contacto(lang, t["wa_msg"])}</main>
""" + pie(lang))


def galeria(sid: str, lang: str) -> str:
    """Muestrario de la categoría: eliges una de las 10 marcas de demostración (todas inventadas) y ves su pieza funcionando:
    video con sonido, producto 3D que se gira, landing que se recorre sola o foto grande. Lo arma marcas/publicar.py."""
    series = GALERIA.get(sid)
    if not series:
        return ""
    es = lang == "es"
    n = len(series[0]["piezas"])
    tabs, paneles = [], []
    for k in range(n):
        piezas = [serie["piezas"][k] for serie in series]
        g0 = piezas[0]
        mid = g0.get("id", str(k))
        pid, tid = f"m-{sid}-{mid}", f"t-{sid}-{mid}"
        sel = k == 0
        fuera = "" if sel else ' tabindex="-1"'
        tabs.append(f'<button type="button" role="tab" id="{tid}" aria-controls="{pid}" aria-selected="{"true" if sel else "false"}"{fuera}>{E(g0["marca"])}</button>')
        celdas, enlaces = [], []
        for g in piezas:
            alt = (f'{g["marca"]}: muestra para una marca inventada' if es else f'{g["marca"]}: sample for an invented brand')
            if g["tipo"] == "glb":
                casa = g["archivo"].startswith("casas/")
                cuerpo = (f'<model-viewer class="muestrario__3d" src="/3d/{g["archivo"]}.glb" alt="{E(alt)}" camera-controls auto-rotate auto-rotate-delay="0" '
                          f'rotation-per-second="24deg" interaction-prompt="auto" shadow-intensity="1" exposure="1.05" touch-action="pan-y" loading="lazy" '
                          f'poster="/media/galeria/{"casas-casa" if casa else "360-giro"}-{mid}.webp"></model-viewer>'
                          f'<p class="muestrario__ayuda">{("Arrástrala para girarla" if casa else "Arrástralo para girarlo") if es else "Drag to turn it"}</p>')
                clase = "muestrario__pieza muestrario__pieza--3d"
            elif g["tipo"] in ("video", "vivo"):
                vw, vh = MEDIDAS.get(g["archivo"], [720, 1280])
                attrs = ' muted loop playsinline data-auto aria-hidden="true" tabindex="-1"' if g["tipo"] == "vivo" else f' controls playsinline aria-label="{E(alt)}"'
                cuerpo = (f'<video preload="none"{attrs} width="{vw}" height="{vh}" poster="/media/{g["archivo"]}.webp">'
                          f'<source src="/media/{g["archivo"]}.mp4" type="video/mp4"></video>')
                if g.get("enlace"):  # la landing de verdad, en una ventana de navegador
                    cuerpo = (f'<div class="navegador"><div class="navegador__barra" aria-hidden="true"><span></span><span></span><span></span>'
                              f'<p>{E(g["enlace"])}</p></div>{cuerpo}</div>')
                clase = f'muestrario__pieza muestrario__pieza--{"ancha" if vw > vh else "alta" if vh > vw else "cuadrada"}'
            else:
                w, h = MEDIDAS[g["archivo"]]
                cuerpo = img(g["archivo"], alt)
                clase = f'muestrario__pieza muestrario__pieza--{"ancha" if w > h else "alta" if h > w else "cuadrada"}'
            celdas.append(f'<figure class="{clase}">{cuerpo}</figure>')
            if g.get("pdf"):
                enlaces.append(f'<a href="/media/{g["pdf"]}" download>{"Descargar el PDF de imprenta" if es else "Download the print PDF"}</a>')
            if g.get("enlace"):
                enlaces.append(f'<a class="btn btn--secondary" href="{g["enlace"]}">{"Ábrela y tócala" if es else "Open it and try it"} <span aria-hidden="true">↗</span></a>')
        pie_ = (f'<b>{E(g0["marca"])}</b>, {E(g0["rubro"].lower())} en {E(g0["lugar"])}. Marca inventada para la demo.' if es
                else f'<b>{E(g0["marca"])}</b>, a demo brand from {E(g0["lugar"])}. The brand is invented.')
        paneles.append(f'<div class="muestrario__panel" role="tabpanel" id="{pid}" aria-labelledby="{tid}" tabindex="0"{"" if sel else " hidden"}>'
                       f'<div class="muestrario__escena">{"".join(celdas)}</div><p class="muestrario__pie">{pie_} {" ".join(enlaces)}</p></div>')
    titulo = "10 marcas, 10 muestras" if es else "10 brands, 10 samples"
    txt = ("Elige una marca y mira la pieza funcionando. Todas las marcas son inventadas: así ves el mismo servicio en rubros distintos."
           if es else "Pick a brand and see the piece working. Every brand is invented, so you can see the same service across different kinds of business.")
    return (f'<section class="container seccion muestrario" aria-labelledby="h-galeria" data-muestrario><h2 id="h-galeria" class="titular">{titulo}</h2>'
            f'<p class="lead">{txt}</p><div class="muestrario__marcas" role="tablist" aria-label="{"Elige una marca" if es else "Pick a brand"}">{"".join(tabs)}</div>'
            f'{"".join(paneles)}</section>')


def con_3d(sid: str) -> bool:
    return any(g["tipo"] == "glb" for serie in GALERIA.get(sid, []) for g in serie["piezas"])


def servicio(s: dict, lang: str) -> str:
    t, c, x = T[lang], s[lang], TXT[lang]
    otro = s["en" if lang == "es" else "es"]
    num, unidad = c["precio"]
    filas = "".join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td><td class="num">{E(p)}</td></tr>' for a, b, p in c["paquetes"])
    pasos = "".join(f"<li>{E(p)}</li>" for p in c["pasos"])
    principal = next((m for m in s["muestras"] if m[0] in ("video", "img")), None)
    resto = [m for m in s["muestras"] if m is not principal]
    muestras = "".join(f'<div class="muestra__celda" data-inclina>{media(m, lang)}</div>' if m[0] in ("img", "video") else media(m, lang) for m in resto)
    if principal and principal[0] == "video":
        heroe = (f'<div class="hero__pieza hero__pieza--vertical" data-inclina>{vid("muro-" + principal[1], "hero__video", poster=principal[1])}'
                 f'<span class="tarjeta__brillo" aria-hidden="true"></span></div>') if (WEB / "media" / f"muro-{principal[1]}.mp4").exists() \
            else f'<div class="hero__pieza" data-inclina>{img(principal[1], "", eager=True)}<span class="tarjeta__brillo" aria-hidden="true"></span></div>'
        muestras = f'<div class="muestra__celda" data-inclina>{media(principal, lang)}</div>' + muestras
    elif s["id"] == "webs":  # la muestra en vivo: video del recorrido dentro de una ventana de navegador
        heroe = navegador(lang, True)
        muestras = "".join(f'<div class="muestra__celda" data-inclina>{media(m, lang)}</div>' for m in s["muestras"])
    elif principal:
        heroe = f'<div class="hero__pieza" data-inclina>{img(principal[1], "", eager=True)}<span class="tarjeta__brillo" aria-hidden="true"></span></div>'
        muestras = f'<div class="muestra__celda" data-inclina>{media(principal, lang)}</div>' + muestras
    else:
        heroe = ""
    extra, tres = "", con_3d(s["id"])
    if s["id"] == "360":
        tres = True
        extra = (f'<section class="tres" aria-labelledby="h-tres"><div class="container tres__grid"><div class="tres__texto"><h2 id="h-tres" class="titular">{x["tres_h"]}</h2>'
                 f'<p class="lead">{"El vaso de 12 oz de la demo, el mismo modelo que se imprime en 3D. Arrástralo para girarlo." if lang == "es" else "The demo 12 oz cup, the same model that goes to the 3D printer. Drag to turn it."}</p></div>'
                 f'{visor("vaso-12oz", "Modelo 3D del vaso de 12 oz de Grano Alto" if lang == "es" else "3D model of the Grano Alto 12 oz cup", "vaso")}</div></section>')
    elif s["id"] == "casas":
        tres = True
        extra = (f'<section class="tres" aria-labelledby="h-tres"><div class="container tres__grid"><div class="tres__texto"><h2 id="h-tres" class="titular">{x["tres_h"]}</h2>'
                 f'<p class="lead">{x["tres_p"]}</p></div>{visor("casa", "Modelo 3D de la casa de dos niveles con piscina" if lang == "es" else "3D model of the two-storey house with pool", "casa-aerea")}</div></section>')
    elif s["id"] == "fotos":
        extra = (f'<section class="container seccion compara-sec" aria-labelledby="h-compara"><div><h2 id="h-compara" class="titular">{x["compara_h"]}</h2>'
                 f'<p class="lead">{x["compara_p"]}</p></div>{compara("granos", lang)}</section>')
    otros = "".join(f'<li><a href="{ruta(lang, o[lang]["slug"])}">{E(o[lang]["nombre"])}</a></li>' for o in SERVICIOS if o is not s)
    re_es = ruta("es", s["es"]["slug"])
    re_en = ruta("en", s["en"]["slug"])
    numero = num.replace(".", "").replace(",", "")
    return (cabeza(lang, c["title"], c["desc"], re_es, re_en, tres=tres) + nav(lang, ruta(t["otro"], otro["slug"])) + f"""<main id="main">
<section class="hero hero--servicio tono--{TONO.get(s["id"], "mango")}" data-luz aria-labelledby="h-hero">
<div class="hero__aura" aria-hidden="true"></div>
<div class="container hero__grid">
<div class="hero__texto">
<p class="miga"><a href="{ruta(lang)}#servicios">{t["nav_serv"]}</a></p>
<h1 id="h-hero" data-letras>{E(c["h1"])}</h1>
<p class="lead">{E(c["lead"])}</p>
<p class="acciones"><a class="btn btn--primary" href="{wa(t["wa_srv"].format(c["nombre"]))}" rel="noopener"><span>{t["wa"]}</span></a><a class="btn btn--secondary" href="#precios">{t["ver_precios"]}</a></p>
</div>
{heroe}
</div>
</section>
{cinta(lang)}
<section class="container seccion muestra" aria-labelledby="h-muestra">
<h2 id="h-muestra" class="titular">{t["muestra_h"]}</h2>
<p class="lead">{E(c["muestra_txt"])}</p>
<div class="muestra__piezas">{muestras}</div>
</section>
{galeria(s["id"], lang)}
{extra}
<section class="banda" id="precios" aria-labelledby="h-precios">
<div class="container precios">
<h2 id="h-precios" class="visually-hidden">{t["precios_h"]}</h2>
<p class="cifra"><span class="cifra__num">US$<span data-contar="{numero}">{E(num)}</span></span><span class="cifra__unidad">{E(unidad)}</span></p>
<table class="tabla">
<caption class="visually-hidden">{t["precios_h"]}: {E(c["nombre"])}</caption>
<thead><tr><th scope="col">{t["paquete"]}</th><th scope="col">{t["incluye"]}</th><th scope="col">{t["precio"]}</th></tr></thead>
<tbody>{filas}</tbody>
</table>
<p class="nota">{t["pago"]}</p>
</div>
</section>
<section class="container seccion" aria-labelledby="h-pasos">
<h2 id="h-pasos" class="titular">{t["pasos_h"]}</h2>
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
    shutil.copytree(WEB / "js", SITE / "js")
    shutil.copytree(WEB / "3d", SITE / "3d")
    shutil.copytree(WEB / "muestras", SITE / "muestras")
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
