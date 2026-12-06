"""Kit de marca de las 10 marcas de demostración: logo (SVG), tablero de identidad, 6 posts 4:5 y tarjetas.
Uso: .venv de n02 + PLAYWRIGHT_BROWSERS_PATH;  python kit.py [id ...]"""
import colorsys
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from marcas import MARCAS, icono

AQUI = Path(__file__).resolve().parent
SAL = AQUI / "salida"
FUENTES = (AQUI / "fuentes" / "fuentes.css").as_uri()


def lum(h: str) -> float:
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def sat(h: str) -> float:
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hls(r, g, b)[2]


def roles(m: dict) -> dict:
    cols = [v for _, v in m["colores"]]
    oscuro = min(cols, key=lum)
    claro = max(cols, key=lum)
    resto = [c for c in cols if c not in (oscuro, claro)]
    acento = max(resto, key=sat)
    otro = [c for c in resto if c != acento]
    return {"oscuro": oscuro, "claro": claro, "acento": acento, "extra": otro[0] if otro else acento, "extra2": otro[-1] if otro else acento}


def tinta_sobre(fondo: str, r: dict) -> str:
    return r["oscuro"] if lum(fondo) > 0.3 else r["claro"]


def css_base(m: dict, r: dict) -> str:
    t = m["titulo"]
    tt = "uppercase" if m["mayus"] else "none"
    return f"""@import url("{FUENTES}");
*{{box-sizing:border-box;margin:0}} body{{font-family:"{m['texto']}",sans-serif;-webkit-font-smoothing:antialiased}}
.t{{font-family:"{t}",serif;font-weight:{m['titulo_peso']};text-transform:{tt};letter-spacing:{'0.02em' if m['mayus'] else '-0.02em'};line-height:.95}}
.eti{{font:700 13px/1 "{m['texto']}";letter-spacing:.18em;text-transform:uppercase}}
body[data-post] .eti{{font-size:26px}}"""


def patron(m: dict, color_fondo: str) -> str:
    """Fondo con el icono repetido, como data-URI."""
    from urllib.parse import quote
    svg = icono(m, 60)
    return f"background-color:{color_fondo};background-image:url('data:image/svg+xml,{quote(svg)}');background-size:84px 84px;background-position:0 0"


def logo_horizontal(m: dict, r: dict, color: str, tam: int = 120) -> str:
    return (f'<div style="display:flex;align-items:center;gap:{tam//5}px">{icono(m, tam)}'
            f'<div class="t" style="font-size:{int(tam*0.62)}px;color:{color}">{m["nombre"]}</div></div>')


AJUSTE = """async () => { await document.fonts.ready; document.querySelectorAll('.t').forEach(el => { let f = parseFloat(getComputedStyle(el).fontSize), n = 0;
  while (el.scrollWidth > el.clientWidth + 1 && n < 60) { f *= 0.95; el.style.fontSize = f + 'px'; n++; } }); }"""


def tablero(m: dict, r: dict) -> str:
    sw = "".join(f'<div style="flex:1;background:{v};color:{tinta_sobre(v, r)};padding:22px;display:flex;flex-direction:column;justify-content:flex-end">'
                 f'<b style="font-size:20px">{n}</b><span style="font-size:15px;opacity:.85">{v}</span></div>' for n, v in m["colores"])
    return f"""<html><head><style>{css_base(m, r)}
body{{width:1920px;height:1200px;background:{r['claro']};padding:36px;display:grid;grid-template-columns:repeat(12,1fr);grid-template-rows:1fr 1fr 1fr;gap:20px}}
.c{{border-radius:26px;overflow:hidden;position:relative}}
</style></head><body>
<div class="c" style="grid-column:1/7;grid-row:1/3;background:{r['oscuro']};color:{r['claro']};padding:56px;display:flex;flex-direction:column;justify-content:space-between">
 <p class="eti" style="color:{r['acento']}">{m['rubro']} en {m['lugar']}</p>
 {logo_horizontal(m, r, r['claro'], 170)}
 <p style="font-size:30px;max-width:22ch;opacity:.9">{m['lema']}</p></div>
<div class="c" style="grid-column:7/10;grid-row:1;background:{r['acento']};display:grid;place-items:center">{icono(m, 210)}</div>
<div class="c" style="grid-column:10/13;grid-row:1;background:#fff;display:grid;place-items:center;padding:20px;border:2px solid {r['oscuro']}22">
 <div style="text-align:center">{icono(m, 90)}<div class="t" style="font-size:44px;color:{r['oscuro']};margin-top:14px">{m['nombre']}</div></div></div>
<div class="c" style="grid-column:7/13;grid-row:2;display:flex">{sw}</div>
<div class="c" style="grid-column:1/5;grid-row:3;background:{r['extra']};color:{tinta_sobre(r['extra'], r)};padding:34px;display:flex;flex-direction:column;justify-content:space-between">
 <div class="t" style="font-size:150px;text-transform:none">Aa</div>
 <div><b style="font-size:22px">{m['titulo']}</b><br><span style="font-size:17px">Títulos. Texto en {m['texto']}.</span></div></div>
<div class="c" style="grid-column:5/9;grid-row:3;{patron(m, r['claro'])};border:2px solid {r['oscuro']}18"></div>
<div class="c" style="grid-column:9/13;grid-row:3;background:{r['extra2']};display:grid;place-items:center;perspective:900px">
 <div style="width:330px;height:190px;border-radius:12px;background:{r['claro']};box-shadow:0 30px 50px -20px #0008;transform:rotateX(18deg) rotateZ(-8deg);padding:22px;display:flex;flex-direction:column;justify-content:space-between">
  {logo_horizontal(m, r, r['oscuro'], 46)}
  <div style="font-size:13px;color:{r['oscuro']};line-height:1.5"><b>Laura Méndez</b><br>+1 809 000 0000<br>{m['lugar']}, República Dominicana</div></div></div>
</body></html>"""


def post(m: dict, r: dict, n: int) -> str:
    base = f"<html><head><style>{css_base(m, r)} body{{width:1080px;height:1350px;overflow:hidden;position:relative}} .t{{overflow-wrap:normal}}</style></head><body data-post"
    wa = f'<div style="position:absolute;left:70px;bottom:70px;display:flex;align-items:center;gap:16px;padding:10px 28px 10px 10px;border-radius:999px;background:{r["claro"]};color:{r["oscuro"]};font:700 30px \'{m["texto"]}\'">{icono(m, 70)}<span>@{m["id"].replace("-", "")}</span></div>'
    s, p = m["servicios"], m["precios"]
    if n == 1:  # producto con precio
        return (base + f' style="background:{r["claro"]};color:{r["oscuro"]}">'
                f'<div style="position:absolute;inset:0;{patron(m, r["claro"])};opacity:.07"></div>'
                f'<div style="position:absolute;left:80px;top:90px;right:80px"><p class="eti" style="color:{r["acento"]}">Favorito de la casa</p>'
                f'<h1 class="t" style="font-size:150px;margin-top:30px">{s[0]}</h1></div>'
                f'<div style="position:absolute;right:70px;bottom:200px;width:330px;height:330px;border-radius:50%;background:{r["acento"]};color:{tinta_sobre(r["acento"], r)};display:grid;place-items:center;transform:rotate(-10deg)">'
                f'<div style="text-align:center"><div style="font-size:26px;font-weight:700">solo</div><div class="t" style="font-size:90px;max-width:270px">{p[0]}</div></div></div>{wa}</body></html>')
    if n == 2:  # oferta
        return (base + f' style="background:{r["acento"]};color:{tinta_sobre(r["acento"], r)}">'
                f'<div style="position:absolute;left:80px;right:80px;top:110px"><p class="eti">Esta semana</p>'
                f'<h1 class="t" style="font-size:132px;margin-top:40px">{m["oferta"]}</h1></div>'
                f'<div style="position:absolute;left:80px;bottom:200px;padding:30px 48px;border-radius:999px;background:{r["oscuro"]};color:{r["claro"]};font:800 34px \'{m["texto"]}\'">Escríbenos por WhatsApp →</div>{wa}</body></html>')
    if n == 3:  # lista con precios
        filas = "".join(f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:30px;padding:42px 0;border-bottom:3px solid {r["acento"]}">'
                        f'<span style="font-size:50px;font-weight:700">{a}</span><span class="t" style="font-size:58px;color:{r["acento"]};white-space:nowrap">{b}</span></div>'
                        for a, b in zip(s, p))
        return (base + f' style="background:{r["oscuro"]};color:{r["claro"]}">'
                f'<div style="position:absolute;left:80px;right:80px;top:100px"><h1 class="t" style="font-size:120px">Lo nuestro</h1>'
                f'<div style="margin-top:50px">{filas}</div></div>{wa}</body></html>')
    if n == 4:  # lema
        return (base + f' style="{patron(m, r["extra"])};color:{tinta_sobre(r["extra"], r)}">'
                f'<div style="position:absolute;inset:110px 80px 220px;border-radius:40px;background:{r["claro"]};color:{r["oscuro"]};padding:70px;display:flex;flex-direction:column;justify-content:space-between">'
                f'<div class="t" style="font-size:190px;line-height:.6;color:{r["acento"]}">“</div>'
                f'<h1 class="t" style="font-size:104px">{m["lema"]}</h1><p class="eti" style="color:{r["acento"]}">{m["nombre"]}</p></div>{wa}</body></html>')
    if n == 5:  # dónde estamos
        return (base + f' style="background:{r["claro"]};color:{r["oscuro"]}">'
                f'<svg style="position:absolute;inset:0" width="1080" height="1350"><g stroke="{r["oscuro"]}" stroke-opacity=".12" stroke-width="18" fill="none">'
                f'<path d="M-50 300 C300 260 500 520 1130 420"/><path d="M200 -50 C260 400 160 800 320 1400"/><path d="M-50 900 C400 860 700 1000 1130 880"/><path d="M760 -50 C700 500 880 900 820 1400"/></g></svg>'
                f'<div style="position:absolute;left:520px;top:470px;transform:translate(-50%,-100%)">'
                f'<svg width="150" height="190" viewBox="0 0 150 190"><path d="M75 185 C30 120 5 95 5 65 A70 70 0 0 1 145 65 C145 95 120 120 75 185Z" fill="{r["acento"]}"/>'
                f'<circle cx="75" cy="66" r="34" fill="{r["claro"]}"/></svg></div>'
                f'<div style="position:absolute;left:80px;right:80px;bottom:200px;background:{r["oscuro"]};color:{r["claro"]};border-radius:34px;padding:50px">'
                f'<p class="eti" style="color:{r["acento"]}">Te esperamos</p><h1 class="t" style="font-size:100px;margin:20px 0">{m["lugar"]}</h1>'
                f'<p style="font-size:32px">Lunes a sábado, 8:00 a. m. a 7:00 p. m.</p></div>{wa}</body></html>')
    # 6: novedad
    return (base + f' style="background:{r["oscuro"]};color:{r["claro"]}">'
            f'<div style="position:absolute;right:-180px;top:-180px;opacity:.95">{icono(m, 820)}</div>'
            f'<div style="position:absolute;left:80px;top:90px;padding:16px 30px;border-radius:999px;background:{r["acento"]};color:{tinta_sobre(r["acento"], r)};font:800 30px \'{m["texto"]}\'">Nuevo</div>'
            f'<div style="position:absolute;left:80px;right:80px;bottom:220px"><h1 class="t" style="font-size:140px">{s[3]}</h1>'
            f'<p style="font-size:40px;margin-top:30px;color:{r["acento"]};font-weight:700">{p[3]}</p></div>{wa}</body></html>')


def tarjetas(m: dict, r: dict) -> str:
    frente = (f'<div style="width:700px;height:400px;border-radius:18px;background:{r["oscuro"]};color:{r["claro"]};padding:50px;display:flex;flex-direction:column;justify-content:space-between;'
              f'box-shadow:0 60px 90px -40px #000a;transform:rotate(-9deg) translate(-120px,-40px);position:absolute">{logo_horizontal(m, r, r["claro"], 110)}'
              f'<p style="font-size:22px;opacity:.85">{m["lema"]}</p></div>')
    dorso = (f'<div style="width:700px;height:400px;border-radius:18px;background:{r["claro"]};color:{r["oscuro"]};padding:50px;display:flex;justify-content:space-between;align-items:flex-end;'
             f'box-shadow:0 60px 90px -40px #000a;transform:rotate(7deg) translate(220px,160px);position:absolute">'
             f'<div style="font-size:24px;line-height:1.6"><b style="font-size:32px">Laura Méndez</b><br>Gerente<br>+1 809 000 0000<br>{m["lugar"]}, RD</div>{icono(m, 120)}</div>')
    return (f"<html><head><style>{css_base(m, r)} body{{width:1600px;height:1100px;overflow:hidden;position:relative;{patron(m, r['extra'])}}}"
            f".mesa{{position:absolute;inset:0;background:linear-gradient(135deg,#0000 40%,#0004)}}</style></head><body><div class='mesa'></div>"
            f"<div style='position:absolute;left:50%;top:50%;transform:translate(-50%,-50%)'>{frente}{dorso}</div></body></html>")


def hoja_posts(ids: list[Path], destino: Path):
    from PIL import Image
    ims = [Image.open(p).convert("RGB").resize((540, 675)) for p in ids]
    h = Image.new("RGB", (540 * 3 + 40, 675 * 2 + 20), "#ffffff")
    for i, im in enumerate(ims):
        h.paste(im, ((i % 3) * 560, (i // 3) * 695))
    h.save(destino, quality=88)


def main(sel: list[str]):
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        for m in MARCAS:
            if sel and m["id"] not in sel:
                continue
            r = roles(m)
            d = SAL / m["id"]
            d.mkdir(parents=True, exist_ok=True)
            (d / "icono.svg").write_text(icono(m, 512), encoding="utf-8")
            trabajos = [("tablero", tablero(m, r), 1920, 1200), ("tarjetas", tarjetas(m, r), 1600, 1100)]
            trabajos += [(f"post-{n}", post(m, r, n), 1080, 1350) for n in range(1, 7)]
            for nombre, html, w, h in trabajos:
                f = d / f"_{nombre}.html"
                f.write_text(html, encoding="utf-8")
                pg = b.new_page(viewport={"width": w, "height": h})
                pg.goto(f.as_uri())
                pg.evaluate(AJUSTE)
                pg.wait_for_timeout(300)
                pg.screenshot(path=str(d / f"{nombre}.png"))
                pg.close()
                f.unlink()
            hoja_posts([d / f"post-{n}.png" for n in range(1, 7)], d / "posts.jpg")
            print("listo", m["id"])
        b.close()


if __name__ == "__main__":
    main(sys.argv[1:])
