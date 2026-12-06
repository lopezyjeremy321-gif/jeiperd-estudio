"""Landing navegable para cada marca de demostración (menos Grano Alto, que ya tiene la suya hecha a mano), en web/muestras/{id}/.
Sin estilos ni scripts en línea (la CSP del sitio no los permite): cada marca lleva su hoja, su icono y sus fuentes.
Uso: .venv de n02;  python landing.py [id ...]"""
import html
import re
import shutil
import sys

from kit import AQUI, SAL, lum, roles, tinta_sobre
from marcas import MARCAS, icono
from piezas import legible

WEB = SAL.parent.parent / "web" / "muestras"
E = html.escape
HORARIO = "Lunes a sábado, 8:00 a. m. a 7:00 p. m."


def fuentes(m: dict) -> tuple[str, list[str]]:
    """Las @font-face de fuentes.css que usa la marca, con la ruta de la landing."""
    css = (AQUI / "fuentes" / "fuentes.css").read_text(encoding="utf-8")
    bloques = re.findall(r"@font-face \{.*?\}", css, flags=re.S)
    usar = {m["titulo"], m["texto"]}
    elegidos = [b for b in bloques if re.search(r"font-family: '([^']+)'", b).group(1) in usar]
    archivos = sorted({re.search(r"url\(([^)]+)\)", b).group(1) for b in elegidos})
    salida = "\n".join(re.sub(r"url\(([^)]+)\)", rf'url("/muestras/{m["id"]}/fuentes/\1")', b) for b in elegidos)
    return salida, archivos


def contraste(x: str, y: str) -> float:
    a, b = sorted((lum(x), lum(y)))
    return (b + 0.05) / (a + 0.05)


def tinta_mejor(fondo: str, r: dict) -> str:
    """La tinta de la marca que pasa 4,5:1 sobre el fondo; si ninguna pasa, blanco o casi negro, la que más contraste."""
    for c in sorted((r["oscuro"], r["claro"]), key=lambda c: -contraste(c, fondo)):
        if contraste(c, fondo) >= 4.5:
            return c
    return max(("#ffffff", "#111111"), key=lambda c: contraste(c, fondo))


def hoja(m: dict, r: dict, ff: str) -> str:
    t_ac = tinta_mejor(r["acento"], r)
    of_fondo, of_tinta = (r["acento"], t_ac) if contraste(t_ac, r["acento"]) >= 4.5 else (r["oscuro"], r["claro"])
    ac_claro = legible(r["acento"], r["claro"], r, 4.5)
    ac_oscuro = legible(r["acento"], r["oscuro"], r, 4.5)
    return f"""/* {m['nombre']}: landing de muestra de Estudio Jeiperd. Marca inventada para la demo. */
{ff}
:root {{ --oscuro: {r['oscuro']}; --claro: {r['claro']}; --acento: {r['acento']}; --extra: {r['extra']}; --tinta-acento: {t_ac}; --oferta-fondo: {of_fondo}; --oferta-tinta: {of_tinta};
  --acento-sobre-claro: {ac_claro}; --acento-sobre-oscuro: {ac_oscuro};
  --titulo: "{m['titulo']}", Georgia, serif; --texto: "{m['texto']}", system-ui, sans-serif; --peso: {m['titulo_peso']};
  --mayus: {'uppercase' if m['mayus'] else 'none'}; --tracking: {'0.01em' if m['mayus'] else '-0.025em'}; --curva: cubic-bezier(.2,.8,.2,1);
  --h1: {'clamp(2.4rem, 5vw, 4.4rem)' if m['mayus'] else 'clamp(2.8rem, 7vw, 6rem)'}; --h3: {'1.2rem' if m['mayus'] else '1.6rem'}; --sello: {'1.2rem' if m['mayus'] else '1.7rem'}; }}
*, *::before, *::after {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{ margin: 0; background: var(--claro); color: var(--oscuro); font: 400 1.0625rem/1.6 var(--texto); -webkit-font-smoothing: antialiased; overflow-x: clip; }}
img, svg {{ display: block; max-width: 100%; }}
a {{ color: inherit; }}
.t {{ font-family: var(--titulo); font-weight: var(--peso); text-transform: var(--mayus); letter-spacing: var(--tracking); line-height: .98; margin: 0; text-wrap: balance; }}
.eti {{ font: 700 .8rem/1 var(--texto); letter-spacing: .16em; text-transform: uppercase; margin: 0; }}
.cont {{ width: min(1180px, 100% - 2.5rem); margin-inline: auto; }}
.saltar {{ position: absolute; left: -999px; }} .saltar:focus {{ left: 1rem; top: 1rem; z-index: 9; background: var(--claro); padding: .5rem 1rem; }}
.aviso {{ background: var(--oscuro); color: var(--claro); font-size: .85rem; text-align: center; padding: .55rem 1rem; }}
.aviso a {{ color: var(--acento-sobre-oscuro); font-weight: 700; }}
.cab {{ position: sticky; top: 0; z-index: 5; background: color-mix(in oklab, var(--claro) 88%, transparent); backdrop-filter: blur(10px); border-bottom: 1px solid color-mix(in oklab, var(--oscuro) 12%, transparent); }}
.cab .cont {{ display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding-block: .8rem; }}
.logo {{ display: flex; align-items: center; gap: .6rem; text-decoration: none; font: var(--peso) 1.35rem/1 var(--titulo); text-transform: var(--mayus); }}
.cab nav {{ display: flex; gap: 1.4rem; font-weight: 600; font-size: .95rem; }} .cab nav a {{ text-decoration: none; }} .cab nav a:hover {{ text-decoration: underline; }}
.btn {{ display: inline-flex; align-items: center; gap: .5rem; padding: .95rem 1.6rem; border-radius: 999px; font-weight: 800; text-decoration: none; transition: transform .25s var(--curva); }}
.btn:hover {{ transform: translateY(-2px); }}
.btn--lleno {{ background: var(--oscuro); color: var(--claro); }} .btn--borde {{ border: 2px solid currentColor; }}
.heroe {{ padding-block: clamp(3rem, 8vw, 7rem); }}
.heroe .cont {{ display: grid; grid-template-columns: 1.15fr .85fr; gap: clamp(2rem, 5vw, 5rem); align-items: center; }}
.heroe .eti {{ color: var(--acento-sobre-claro); }}
.heroe h1 {{ font-size: var(--h1); margin-block: 1.2rem; }}
.heroe .lead {{ font-size: 1.2rem; max-width: 40ch; margin: 0 0 2rem; }}
.acciones {{ display: flex; flex-wrap: wrap; gap: .8rem; margin: 0; }}
.arte {{ position: relative; aspect-ratio: 4 / 5; border-radius: 32px; overflow: hidden; background: var(--extra) url("/muestras/{m['id']}/icono.svg") 0 0 / 90px 90px; display: grid; place-items: center; }}
.arte::before {{ content: ""; position: absolute; inset: 0; background: linear-gradient(160deg, transparent 30%, color-mix(in oklab, var(--oscuro) 55%, transparent)); }}
.arte svg {{ position: relative; width: 62%; height: auto; filter: drop-shadow(0 30px 40px rgb(0 0 0 / .35)); }}
.sello {{ position: absolute; right: 6%; bottom: 6%; width: 9rem; height: 9rem; border-radius: 50%; background: var(--acento); color: var(--tinta-acento); display: grid; place-items: center; text-align: center; transform: rotate(-10deg); font-weight: 800; line-height: 1.1; padding: 1rem; }}
.sello b {{ display: block; font: var(--peso) var(--sello)/1 var(--titulo); text-transform: var(--mayus); }}
.sello.largo b {{ font-size: calc(var(--sello) * .7); }}
.cinta {{ background: var(--oscuro); color: var(--claro); overflow: hidden; padding-block: 1.1rem; }}
.cinta ul {{ display: flex; gap: 3rem; list-style: none; margin: 0; padding: 0; width: max-content; font: var(--peso) 1.6rem/1 var(--titulo); text-transform: var(--mayus); }}
.cinta li::after {{ content: "✦"; margin-left: 3rem; color: var(--acento-sobre-oscuro); }}
.sec {{ padding-block: clamp(4rem, 9vw, 8rem); }}
.sec h2 {{ font-size: clamp(2.2rem, 5vw, 4rem); margin-bottom: 2.5rem; }}
.carta {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.2rem; list-style: none; margin: 0; padding: 0; }}
.carta li {{ border-radius: 24px; padding: 1.6rem; background: color-mix(in oklab, var(--oscuro) 5%, var(--claro)); border: 1px solid color-mix(in oklab, var(--oscuro) 12%, transparent);
  display: grid; gap: .8rem; align-content: start; transition: transform .3s var(--curva), box-shadow .3s; }}
.carta li:hover {{ transform: translateY(-6px); box-shadow: 0 24px 40px -24px rgb(0 0 0 / .4); }}
.carta h3 {{ font-size: var(--h3); }} .carta p {{ margin: 0; }}
.precio {{ font: var(--peso) 1.5rem/1 var(--titulo); color: var(--acento-sobre-claro); }}
.oferta {{ background: var(--oferta-fondo); color: var(--oferta-tinta); }}
.oferta .cont {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 2rem; }}
.oferta p.t {{ font-size: clamp(2rem, 5vw, 4.2rem); max-width: 18ch; }}
.oferta .btn {{ background: var(--oferta-tinta); color: var(--oferta-fondo); }}
.visita .cont {{ display: grid; grid-template-columns: 1fr 1fr; gap: 3rem; align-items: center; }}
.mapa {{ border-radius: 28px; background: color-mix(in oklab, var(--oscuro) 6%, var(--claro)); aspect-ratio: 4 / 3; }}
.mapa path.calle {{ stroke: color-mix(in oklab, var(--oscuro) 16%, transparent); }}
.mapa .pin {{ fill: var(--acento); }}
.datos {{ display: grid; gap: 1.2rem; font-size: 1.1rem; }} .datos dt {{ font-weight: 800; }} .datos dd {{ margin: 0; }}
.pie {{ background: var(--oscuro); color: var(--claro); padding-block: 3rem; font-size: .9rem; }}
.pie .cont {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: 1rem; align-items: center; }}
.pie a {{ color: var(--acento-sobre-oscuro); }}
:focus-visible {{ outline: 3px solid var(--acento-sobre-claro); outline-offset: 3px; }}
@media (prefers-reduced-motion: no-preference) {{
  .cinta ul {{ animation: corre 28s linear infinite; }}
  @keyframes corre {{ to {{ transform: translateX(-50%); }} }}
  .heroe h1, .heroe .lead, .acciones, .arte {{ animation: entra .9s var(--curva) both; }}
  .heroe .lead {{ animation-delay: .1s; }} .acciones {{ animation-delay: .2s; }} .arte {{ animation-delay: .15s; }}
  @keyframes entra {{ from {{ opacity: 0; transform: translateY(24px); }} }}
  .arte svg {{ animation: flota 6s ease-in-out infinite; }}
  @keyframes flota {{ 50% {{ transform: translateY(-14px) rotate(3deg); }} }}
  .sello {{ animation: late 3s ease-in-out infinite; }}
  @keyframes late {{ 50% {{ transform: rotate(-4deg) scale(1.05); }} }}
}}
@media (max-width: 900px) {{
  .heroe .cont, .visita .cont {{ grid-template-columns: 1fr; }}
  .carta {{ grid-template-columns: 1fr 1fr; }}
  .cab nav {{ display: none; }}
}}
@media (max-width: 520px) {{ .carta {{ grid-template-columns: 1fr; }} .cab .btn {{ padding: .7rem 1.1rem; font-size: .9rem; }} }}
"""


def pagina(m: dict, r: dict) -> str:
    i = m["id"]
    s, p, d = m["servicios"], m["precios"], m["descrip"]
    carta = "".join(f'<li>{icono(m, 48)}<h3 class="t">{E(a)}</h3><p>{E(c)}</p><p class="precio">{E(b)}</p></li>' for a, b, c in zip(s, p, d))
    etiqueta = "desde" if p[0].startswith("desde") else "solo"
    precio = p[0].removeprefix("desde ").strip()
    cinta = "".join(f"<li>{E(x)}</li>" for x in s) * 2
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(m['nombre'])}, {E(m['rubro'].lower())} en {E(m['lugar'])} (landing de muestra) | Estudio Jeiperd</title>
<meta name="description" content="Landing de muestra hecha por Estudio Jeiperd para {E(m['nombre'])}, una marca inventada para la demo.">
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="https://jeiperd-estudio.vercel.app/muestras/{i}/">
<meta name="theme-color" content="{r['oscuro']}">
<link rel="icon" href="/muestras/{i}/icono.svg" type="image/svg+xml">
<link rel="stylesheet" href="/muestras/{i}/estilo.css">
</head>
<body>
<a class="saltar" href="#inicio">Saltar al contenido</a>
<aside class="aviso" aria-label="Aviso">Landing de muestra hecha por <a href="/webs-y-landings/">Estudio Jeiperd</a>. {E(m['nombre'])} es una marca inventada para la demo.</aside>
<header class="cab"><div class="cont">
<a class="logo" href="#inicio">{icono(m, 38)}<span>{E(m['nombre'])}</span></a>
<nav aria-label="Secciones"><a href="#lo-nuestro">Lo nuestro</a><a href="#oferta">Oferta</a><a href="#visitanos">Visítanos</a></nav>
<a class="btn btn--lleno" href="#visitanos">Escríbenos</a>
</div></header>
<main id="inicio">
<section class="heroe"><div class="cont">
<div><p class="eti">{E(m['rubro'])} en {E(m['lugar'])}</p>
<h1 class="t">{E(m['lema'])}</h1>
<p class="lead">{E(s[0])} {"" if p[0].startswith("desde") else "desde "}{E(p[0])}. {E(m['oferta'])}.</p>
<p class="acciones"><a class="btn btn--lleno" href="#lo-nuestro">Ver lo nuestro</a><a class="btn btn--borde" href="#visitanos">Cómo llegar</a></p></div>
<div class="arte" role="img" aria-label="Logo de {E(m['nombre'])}">{icono(m, 400)}<p class="sello{" largo" if len(precio) > 7 else ""}">{etiqueta}<b>{E(precio)}</b></p></div>
</div></section>
<div class="cinta" aria-hidden="true"><ul>{cinta}</ul></div>
<section class="sec" id="lo-nuestro" aria-labelledby="h-nuestro"><div class="cont">
<h2 class="t" id="h-nuestro">Lo nuestro</h2>
<ul class="carta" role="list">{carta}</ul>
</div></section>
<section class="sec oferta" id="oferta" aria-labelledby="h-oferta"><div class="cont">
<div><p class="eti">Esta semana</p><p class="t" id="h-oferta">{E(m['oferta'])}</p></div>
<a class="btn" href="#visitanos">La quiero</a>
</div></section>
<section class="sec visita" id="visitanos" aria-labelledby="h-visita"><div class="cont">
<svg class="mapa" viewBox="0 0 400 300" role="img" aria-label="Mapa de ejemplo de {E(m['lugar'])}">
<g fill="none" stroke-width="14" stroke-linecap="round"><path class="calle" d="M-10 90 C120 70 220 170 410 130"/><path class="calle" d="M80 -10 C100 120 60 220 110 310"/><path class="calle" d="M-10 240 C150 220 260 260 410 220"/><path class="calle" d="M290 -10 C270 120 330 210 300 310"/></g>
<path class="pin" d="M200 170 C180 140 168 128 168 112 A32 32 0 0 1 232 112 C232 128 220 140 200 170Z"/><circle cx="200" cy="112" r="12" fill="#fff"/></svg>
<div><h2 class="t" id="h-visita">Visítanos en {E(m['lugar'])}</h2>
<dl class="datos"><div><dt>Horario</dt><dd>{HORARIO}</dd></div><div><dt>Dónde</dt><dd>{E(m['lugar'])}, República Dominicana</dd></div>
<div><dt>Contacto</dt><dd>Esta marca es inventada: aquí iría tu WhatsApp, tu mapa de Google y tus redes.</dd></div></dl>
<p class="acciones"><a class="btn btn--lleno" href="/webs-y-landings/">Quiero una web así</a></p></div>
</div></section>
</main>
<footer class="pie"><div class="cont"><p>{E(m['nombre'])}. {E(m['lema'])}.</p><p>Muestra de <a href="/webs-y-landings/">Estudio Jeiperd</a>, Santo Domingo.</p></div></footer>
</body>
</html>
"""


def main(sel: list[str]):
    for m in MARCAS:
        if m["id"] == "grano-alto" or (sel and m["id"] not in sel):
            continue
        r = roles(m)
        d = WEB / m["id"]
        (d / "fuentes").mkdir(parents=True, exist_ok=True)
        ff, archivos = fuentes(m)
        for a in archivos:
            shutil.copyfile(AQUI / "fuentes" / a, d / "fuentes" / a)
        shutil.copyfile(AQUI / "fuentes" / "LICENCIA.txt", d / "fuentes" / "LICENCIA.txt")
        (d / "icono.svg").write_text(icono(m, 120), encoding="utf-8")
        (d / "estilo.css").write_text(hoja(m, r, ff), encoding="utf-8")
        (d / "index.html").write_text(pagina(m, r), encoding="utf-8")
        print("listo", m["id"])


if __name__ == "__main__":
    main(sys.argv[1:])
