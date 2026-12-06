"""Etiqueta de cada producto (PNG) para envolver el modelo 3D en Blender. Las bandas anchas repiten el diseño
para que se vea la marca desde cualquier lado del giro de 360°.
Uso: .venv de n02 + PLAYWRIGHT_BROWSERS_PATH;  python etiquetas.py [id ...]"""
import sys

from playwright.sync_api import sync_playwright

from kit import AJUSTE, SAL, css_base, icono, patron, roles, tinta_sobre
from marcas import MARCAS
from piezas import legible
from productos import PRODUCTOS, proporcion

ALTO = 1024


def panel(m, r, p, fondo, tinta, ancho):
    return (f'<div class="panel" style="width:{ancho}px;background:{fondo};color:{tinta}">'
            f'{icono(m, int(ALTO * 0.22))}<div class="t nom">{m["nombre"]}</div>'
            f'<div class="t prod" style="color:{legible(r["acento"], fondo, r)}">{p["nombre"]}</div>'
            f'<p class="det">{p["detalle"]}</p></div>')


def etiqueta(m: dict, p: dict) -> tuple[str, int]:
    r = roles(m)
    ancho = min(4096, round(ALTO * proporcion(p)))
    fondo, tinta = r["claro"], r["oscuro"]
    if p["forma"] in ("lata", "termo", "botella") and ancho > ALTO * 1.4:
        # banda: dos frentes iguales separados por una franja con el patrón de la marca
        n = 2 if ancho < ALTO * 3 else 3
        franja = int(ancho * 0.1)
        w = (ancho - franja * n) // n
        partes = "".join(panel(m, r, p, fondo, tinta, w) + f'<div style="width:{franja}px;{patron(m, r["acento"])};background-size:110px 110px"></div>' for _ in range(n))
    elif p["forma"] == "frasco":
        partes = "".join(panel(m, r, p, fondo, tinta, ancho // 3) for _ in range(3))
    elif p["forma"] == "maqueta":
        partes = (f'<div class="panel placa" style="width:{ancho}px;background:{r["oscuro"]};color:{r["claro"]}">'
                  f'{icono(m, int(ALTO * 0.5))}<div class="t nom">{m["nombre"]}</div><p class="det">{p["detalle"]}</p></div>')
    elif p["forma"] == "caja":
        partes = panel(m, r, p, fondo, tinta, ancho).replace('class="panel"', 'class="panel ancha"', 1).replace(f'<div class="t nom">', '<div><div class="t nom">', 1) + ""
        partes = partes.replace('</p></div>', '</p></div></div>', 1)
    else:
        partes = panel(m, r, p, fondo, tinta, ancho)
    vertical = ancho < ALTO
    return (f"""<html><head><style>{css_base(m, r)}
body{{width:{ancho}px;height:{ALTO}px;display:flex;overflow:hidden;background:{fondo}}}
.panel{{height:{ALTO}px;flex:none;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:{int(ALTO * 0.025)}px;padding:0 {int(ALTO * 0.05)}px;
  border-top:{int(ALTO * 0.05)}px solid {r['acento']};border-bottom:{int(ALTO * 0.05)}px solid {r['acento']}}}
.nom{{font-size:{int(ALTO * (0.1 if vertical else 0.13))}px;max-width:100%;white-space:nowrap}}
.prod{{font-size:{int(ALTO * (0.075 if vertical else 0.085))}px;max-width:100%}}
.det{{font-size:{int(ALTO * 0.04)}px;opacity:.8;max-width:100%}}
.placa{{flex-direction:row;gap:{int(ALTO * 0.15)}px;border:0}} .placa .nom{{font-size:{int(ALTO * 0.34)}px}} .placa .det{{font-size:{int(ALTO * 0.16)}px;white-space:nowrap}}
.ancha{{flex-direction:row;gap:{int(ALTO * 0.12)}px}} .ancha .nom{{font-size:{int(ALTO * 0.2)}px}} .ancha .prod{{font-size:{int(ALTO * 0.13)}px}} .ancha .det{{font-size:{int(ALTO * 0.07)}px}}
</style></head><body>{partes}</body></html>""", ancho)


def main(sel):
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge")
        for m in MARCAS:
            if sel and m["id"] not in sel:
                continue
            p = PRODUCTOS[m["id"]]
            html, ancho = etiqueta(m, p)
            d = SAL / m["id"]
            f = d / "_etiqueta.html"
            f.write_text(html, encoding="utf-8")
            pg = b.new_page(viewport={"width": ancho, "height": ALTO})
            pg.goto(f.as_uri())
            pg.evaluate(AJUSTE)
            pg.wait_for_timeout(200)
            pg.screenshot(path=str(d / "etiqueta.png"))
            pg.close()
            f.unlink()
            print("listo", m["id"], ancho)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1:])
