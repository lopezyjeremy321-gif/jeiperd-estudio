"""Piezas ligeras de las 10 marcas de demostración: menú/catálogo impreso (PDF de imprenta con sangrado y marcas,
vista previa), hoja de anuncios en 3 formatos con ganchos distintos, y calendario mensual de reels.
Uso: .venv de n02 + PLAYWRIGHT_BROWSERS_PATH;  python piezas.py [menu|anuncios|reels] [id ...]"""
import sys

import segno
from playwright.sync_api import sync_playwright

from kit import AJUSTE, SAL, lum, css_base, icono, logo_horizontal, patron, roles, tinta_sobre
from marcas import MARCAS

CAJA = """async () => { await document.fonts.ready; document.querySelectorAll('[data-caja]').forEach(c => { let n = 0;
  const ts = c.matches('.t') ? [c] : [...c.querySelectorAll('.t')];
  while (c.scrollHeight > c.clientHeight + 1 && n < 25) { ts.forEach(t => t.style.fontSize = parseFloat(getComputedStyle(t).fontSize) * 0.95 + 'px'); n++; } }); }"""
def legible(color: str, fondo: str, r: dict, minimo: float = 3) -> str:
    """El color si contrasta al menos 3:1 con el fondo; si no, la tinta oscura de la marca."""
    a, b = sorted((lum(color), lum(fondo)))
    return color if (b + 0.05) / (a + 0.05) >= minimo else tinta_sobre(fondo, r)


URL = "https://jeiperd-estudio.vercel.app/muestras/{}/"

# temas de reel que sirven para cualquier negocio; {s} = un producto o servicio de la marca
TEMAS = ["3 cosas que no sabías de {s}", "Así se prepara {s}", "Detrás del mostrador", "Antes y después", "¿Cuánto cuesta {s}?",
         "Un día con el equipo", "Lo más pedido del mes", "Pregunta de un cliente", "{s} en 15 segundos", "Error común al elegir {s}",
         "Lo nuevo de la semana", "Tour por el local", "Mito o verdad", "Así empacamos tu pedido", "Por qué {s}",
         "La historia de la marca", "Respuesta rápida: horario", "Promo del jueves", "Paso a paso", "Lo que nadie te dice",
         "3 formas de usar {s}", "El favorito del equipo", "Llegó tu pedido", "Cierre del mes"]

DESCRIP = {  # una línea de descripción por puesto de la carta, igual para todas: el producto la completa
    0: "La estrella de la casa, hecha al momento.", 1: "Para cuando quieres algo distinto.",
    2: "Pídelo para llevar o en el local.", 3: "Ideal para regalar o compartir.",
}


def qr(url: str, color: str, fondo: str) -> str:
    return segno.make(url, error="m").svg_inline(scale=6, dark=color, light=fondo, border=2)


def menu(m: dict, r: dict) -> str:
    """Carta / catálogo A4 con 3 mm de sangrado (216 x 303 mm) y marcas de corte en el PDF."""
    s, p = m["servicios"], m["precios"]
    ac = legible(r["acento"], r["claro"], r)
    filas = "".join(
        f'<div class="fila"><div class="punto">{icono(m, 54)}</div><div><h3 class="t" style="font-size:32px">{a}</h3>'
        f'<p style="font-size:17px;opacity:.75;margin-top:6px">{m["descrip"][i]}</p></div>'
        f'<span class="t" style="font-size:32px;color:{ac};white-space:nowrap;display:block;max-width:250px;overflow:hidden;text-align:right">{b}</span></div>'
        for i, (a, b) in enumerate(zip(s, p)))
    return f"""<html><head><style>{css_base(m, r)}
@page{{size:216mm 303mm;margin:0}}
body{{width:816px;height:1145px;position:relative;overflow:hidden;background:{r['claro']};color:{r['oscuro']}}}
.cab{{position:absolute;left:0;right:0;top:0;height:340px;background:{r['oscuro']};color:{r['claro']};padding:54px 70px}}
.cab::after{{content:"";position:absolute;inset:auto 0 0 0;height:44px;{patron(m, r['acento'])};background-size:44px 44px}}
.lista{{position:absolute;left:70px;right:70px;top:385px;bottom:250px;overflow:hidden}}
.fila{{display:grid;grid-template-columns:54px minmax(0,1fr) auto;gap:22px;align-items:center;padding:18px 0;border-bottom:2px solid {r['oscuro']}22}}
.pie{{position:absolute;left:70px;right:70px;bottom:50px;display:flex;justify-content:space-between;align-items:flex-end;gap:30px}}
.qr svg{{width:130px;height:130px;display:block}}
.corte{{position:absolute;width:30px;height:30px;border-color:#000;border-style:solid;border-width:0}}
</style></head><body>
<div class="cab"><p class="eti" style="color:{r['acento']}">{m['rubro']} en {m['lugar']}</p>
<div style="margin-top:30px">{logo_horizontal(m, r, r['claro'], 96)}</div>
<p style="font-size:21px;margin-top:22px;max-width:34ch;opacity:.9">{m['lema']}</p></div>
<div class="lista" data-caja><p class="eti" style="color:{legible(r['acento'], r['claro'], r)};margin-bottom:10px">Carta</p>{filas}</div>
<div class="pie"><div><p class="eti" style="color:{legible(r['acento'], r['claro'], r)}">Esta semana</p>
<p class="t" style="font-size:30px;margin-top:10px;max-width:20ch">{m['oferta']}</p>
<p style="font-size:17px;margin-top:16px;opacity:.75">Lunes a sábado, 8:00 a. m. a 7:00 p. m. · {m['lugar']}, RD</p></div>
<div class="qr" style="text-align:center">{qr(URL.format(m['id']), r['oscuro'], r['claro'])}<p style="font-size:14px;margin-top:6px">Pide en línea</p></div></div>
</body></html>"""


def marcas_corte(html: str) -> str:
    """Añade marcas de corte en el sangrado (3 mm = 11.3 px a 96 ppp) para el PDF de imprenta."""
    b = 11.3
    marcas = "".join(
        f'<div style="position:absolute;{lado}:{pos}px;{eje}:0;width:{w}px;height:{h}px;background:#000"></div>'
        for lado, eje, pos, w, h in [
            ("left", "top", b, 0.6, b * 0.8), ("left", "bottom", b, 0.6, b * 0.8), ("right", "top", b, 0.6, b * 0.8), ("right", "bottom", b, 0.6, b * 0.8),
            ("top", "left", b, b * 0.8, 0.6), ("bottom", "left", b, b * 0.8, 0.6), ("top", "right", b, b * 0.8, 0.6), ("bottom", "right", b, b * 0.8, 0.6)])
    return html.replace("</body>", marcas + "</body>")


GANCHOS = [("A", "9:16", "15 s", 540, 960), ("B", "4:5", "6 s", 600, 750), ("C", "1:1", "30 s", 620, 620)]


def anuncio(m: dict, r: dict, g: int, w: int, h: int) -> str:
    s, p = m["servicios"], m["precios"]
    k = w / 600
    if g == 0:  # gancho: la oferta
        fondo, tinta = r["acento"], tinta_sobre(r["acento"], r)
        cuerpo = (f'<p class="eti" style="font-size:{18*k}px">Solo esta semana</p><h1 class="t" style="font-size:{96*k}px;margin-top:{24*k}px">{m["oferta"]}</h1>')
    elif g == 1:  # gancho: el producto y el precio
        fondo, tinta = r["oscuro"], r["claro"]
        cuerpo = (f'<p class="eti" style="font-size:{18*k}px;color:{r["acento"]}">¿Ya probaste?</p><h1 class="t" style="font-size:{92*k}px;margin-top:{24*k}px">{s[1]}</h1>'
                  f'<p class="t" style="font-size:{70*k}px;color:{r["acento"]};margin-top:{20*k}px">{p[1]}</p>')
    else:  # gancho: la promesa de la marca
        fondo, tinta = r["claro"], r["oscuro"]
        cuerpo = (f'<p class="eti" style="font-size:{18*k}px;color:{r["acento"]}">{m["rubro"]} en {m["lugar"]}</p><h1 class="t" style="font-size:{78*k}px;margin-top:{24*k}px">{m["lema"]}</h1>')
    return (f'<div class="ad" style="width:{w}px;height:{h}px;background:{fondo};color:{tinta}">'
            f'<div style="position:absolute;right:{-w*0.18}px;top:{-w*0.18}px;opacity:.18">{icono(m, int(w*0.75))}</div>'
            f'<div data-caja style="position:absolute;left:{44*k}px;right:{44*k}px;top:{h*0.2}px;bottom:{150*k}px;overflow:hidden">{cuerpo}</div>'
            f'<div style="position:absolute;left:{44*k}px;right:{44*k}px;bottom:{44*k}px;display:flex;justify-content:space-between;align-items:center;gap:{16*k}px">'
            f'{logo_horizontal(m, r, tinta, int(56*k))}'
            f'<span style="padding:{14*k}px {26*k}px;border-radius:999px;background:{tinta};color:{fondo};font:800 {20*k}px \'{m["texto"]}\';white-space:nowrap">Pide por WhatsApp</span></div></div>')


def hoja_anuncios(m: dict, r: dict) -> str:
    cols = "".join(f'<div><div class="marco">{anuncio(m, r, i, w, h)}</div>'
                   f'<p class="leyenda"><b>Gancho {g}</b> · {f} · {d}</p></div>' for i, (g, f, d, w, h) in enumerate(GANCHOS))
    return f"""<html><head><style>{css_base(m, r)}
body{{width:1920px;height:1200px;background:#ece9e2;color:#1b1b1b;padding:60px 70px;display:flex;flex-direction:column;gap:36px}}
.fila{{display:flex;gap:50px;align-items:flex-end;justify-content:center;flex:1}}
.marco{{box-shadow:0 40px 70px -40px #0008;border-radius:22px;overflow:hidden}}
.ad{{position:relative;overflow:hidden}} .leyenda{{font-size:22px;margin-top:18px}}
</style></head><body>
<div style="display:flex;justify-content:space-between;align-items:baseline"><p style="font:700 40px 'Archivo'">{m['nombre']}: 3 ganchos, 3 formatos</p>
<p style="font-size:22px;opacity:.7">Matriz A/B: cada gancho se exporta en 9:16, 4:5 y 1:1, y en 6, 15 y 30 s</p></div>
<div class="fila">{cols}</div></body></html>"""


def calendario(m: dict, r: dict) -> str:
    tonos = [r["oscuro"], r["acento"], r["claro"], r["extra"], r["extra2"]]
    celdas = []
    for i, tema in enumerate(TEMAS):
        fondo = tonos[i % len(tonos)]
        tinta = tinta_sobre(fondo, r)
        titulo = tema.format(s=m["servicios"][i % 4].lower() if not m["mayus"] else m["servicios"][i % 4])
        tam = (34 if len(titulo) <= 16 else 29 if len(titulo) <= 26 else 25) * (0.78 if m["mayus"] else 1)
        celdas.append(
            f'<div class="reel" style="background:{fondo};color:{tinta}">'
            f'<span class="dia" style="background:{tinta};color:{fondo}">{i + 1 + i // 6}</span>'
            f'<div class="ico">{icono(m, 46)}</div><p class="t tit" style="font-size:{tam}px">{titulo}</p>'
            f'<span class="play" style="border-left-color:{tinta}"></span></div>')
    return f"""<html><head><style>{css_base(m, r)}
body{{width:1920px;height:1480px;background:{r['claro']};color:{r['oscuro']};padding:50px 60px;display:flex;flex-direction:column;gap:28px}}
.grid{{display:grid;grid-template-columns:repeat(8,1fr);gap:18px}}
.reel{{position:relative;aspect-ratio:9/16;border-radius:16px;overflow:hidden;padding:14px;display:flex;flex-direction:column;justify-content:flex-end;box-shadow:0 18px 30px -22px #0009}}
.dia{{position:absolute;left:10px;top:10px;font:800 15px 'Archivo';padding:4px 9px;border-radius:999px}}
.ico{{position:absolute;right:8px;top:8px;opacity:.9}}
.tit{{line-height:1.02;letter-spacing:-0.01em;overflow-wrap:normal;overflow:hidden}}
.play{{position:absolute;left:50%;top:44%;transform:translate(-40%,-50%);border:13px solid transparent;border-left:20px solid;border-right:0;opacity:.55}}
</style></head><body>
<div style="display:flex;justify-content:space-between;align-items:flex-end">{logo_horizontal(m, r, r['oscuro'], 90)}
<div style="text-align:right"><p class="eti" style="color:{r['acento']};font-size:16px">Calendario de diciembre</p>
<p class="t" style="font-size:64px;margin-top:8px">24 reels al mes</p></div></div>
<div class="grid">{''.join(celdas)}</div></body></html>"""


def main(que: str, sel: list[str]):
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge")
        for m in MARCAS:
            if sel and m["id"] not in sel:
                continue
            r = roles(m)
            d = SAL / m["id"]
            d.mkdir(parents=True, exist_ok=True)
            trabajos = []
            if que in ("menu", "todo"):
                trabajos.append(("menu", menu(m, r), 816, 1145))
            if que in ("anuncios", "todo"):
                trabajos.append(("anuncios", hoja_anuncios(m, r), 1920, 1200))
            if que in ("reels", "todo"):
                trabajos.append(("reels-calendario", calendario(m, r), 1920, 1480))
            for nombre, html, w, h in trabajos:
                f = d / f"_{nombre}.html"
                f.write_text(html, encoding="utf-8")
                pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2 if nombre == "menu" else 1)
                pg.goto(f.as_uri())
                pg.evaluate(AJUSTE)
                pg.evaluate(CAJA)
                pg.wait_for_timeout(300)
                pg.screenshot(path=str(d / f"{nombre}.png"))
                if nombre == "menu":
                    f.write_text(marcas_corte(html), encoding="utf-8")
                    pg.goto(f.as_uri())
                    pg.evaluate(AJUSTE)
                    pg.evaluate(CAJA)
                    pg.pdf(path=str(d / "menu-imprenta.pdf"), width="216mm", height="303mm", print_background=True)
                pg.close()
                f.unlink()
            print("listo", m["id"], que)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "todo", sys.argv[2:])
