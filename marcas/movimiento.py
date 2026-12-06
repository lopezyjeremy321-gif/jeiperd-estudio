"""Piezas en movimiento de las 10 marcas de demostración: logo animado (16:9 y 9:16, 4 s) y anuncio vertical de 8 s
en 3 escenas (gancho, producto con precio, llamada a la acción), con sonido sintetizado y audio a -14 LUFS.
Los fotogramas salen de HTML con animaciones CSS que se mueven a mano (Web Animations API), así que el resultado es exacto.
Uso: .venv de n02 + PLAYWRIGHT_BROWSERS_PATH;  python movimiento.py [logo|anuncio|todo] [id ...]"""
import subprocess
import sys

from playwright.sync_api import sync_playwright

from kit import AJUSTE, SAL, css_base, icono, roles, tinta_sobre
from marcas import MARCAS

FPS = 30
# el nombre del logo se achica hasta que el bloque logo + nombre cabe en el cuadro (las tipografías anchas no se pueden estimar)
ENCAJA = """async () => { await document.fonts.ready; const c = document.querySelector('.c'), n = document.querySelector('.nom');
  if (!c || !n) return; let f = parseFloat(getComputedStyle(n).fontSize), k = 0;
  while ((c.scrollWidth > c.clientWidth + 1 || n.scrollWidth > c.clientWidth * 0.84) && k < 60) { f *= 0.96; n.style.fontSize = f + 'px'; k++; } }"""

LETRAS = lambda txt: "".join(f'<span class="l" style="animation-delay:{0.9 + i * 0.04:.2f}s">{c if c != " " else "&nbsp;"}</span>' for i, c in enumerate(txt))


def logo_html(m: dict, r: dict, w: int, h: int) -> str:
    v = h > w
    tam = int(min(w, h) * (0.34 if v else 0.42))
    fs = int(w * (0.11 if v else 0.1))
    return f"""<html><head><style>{css_base(m, r)}
body{{width:{w}px;height:{h}px;overflow:hidden;background:{r['claro']};position:relative}}
.ola{{position:absolute;left:50%;top:50%;width:{max(w, h) * 2.4}px;height:{max(w, h) * 2.4}px;margin:-{max(w, h) * 1.2}px;border-radius:50%;background:{r['oscuro']};
  animation:ola .9s cubic-bezier(.7,0,.2,1) both}}
.ola2{{background:{r['acento']};animation-duration:.7s;animation-delay:.1s}}
.ola3{{background:{r['oscuro']};animation-duration:.7s;animation-delay:.3s}}
@keyframes ola{{from{{transform:scale(0)}}to{{transform:scale(1)}}}}
.c{{position:absolute;inset:0;padding:0 7%;display:flex;flex-direction:{'column' if v else 'row'};align-items:center;justify-content:center;gap:{int(tam * 0.22)}px;color:{r['claro']}}}
.ico{{animation:ico .9s cubic-bezier(.3,1.6,.5,1) .55s both}}
@keyframes ico{{from{{transform:scale(0) rotate(-120deg)}}to{{transform:none}}}}
.nom{{font-size:{fs}px;white-space:nowrap;display:flex}}
.l{{display:inline-block;animation:l .5s cubic-bezier(.2,1.4,.4,1) both}}
@keyframes l{{from{{transform:translateY(60%);opacity:0}}to{{transform:none;opacity:1}}}}
.lema{{position:absolute;left:0;right:0;bottom:{int(h * 0.12)}px;text-align:center;font-size:{int(fs * 0.3)}px;color:{r['claro']};animation:sube .6s ease-out 1.9s both}}
@keyframes sube{{from{{transform:translateY(30px);opacity:0}}to{{transform:none;opacity:.9}}}}
.brillo{{position:absolute;inset:0;background:linear-gradient(110deg,#0000 40%,#fff3 50%,#0000 60%);background-size:300% 100%;animation:brillo 1s ease-in-out 2.6s both}}
@keyframes brillo{{from{{background-position:100% 0}}to{{background-position:-50% 0}}}}
</style></head><body>
<div class="ola"></div><div class="ola ola2"></div><div class="ola ola3"></div>
<div class="c"><div class="ico">{icono(m, tam)}</div><div class="t nom">{LETRAS(m['nombre'])}</div></div>
<p class="lema">{m['lema']}</p><div class="brillo"></div></body></html>"""


def anuncio_html(m: dict, r: dict) -> str:
    """9:16 a 720 x 1280, 8 s: 0-2.6 gancho · 2.6-5.4 producto · 5.4-8 llamada."""
    s, p = m["servicios"], m["precios"]
    palabras = "".join(f'<span class="w" style="animation-delay:{0.15 + i * 0.16:.2f}s">{x}</span> ' for i, x in enumerate(m["oferta"].split()))
    t1, t2 = tinta_sobre(r["acento"], r), r["claro"]
    return f"""<html><head><style>{css_base(m, r)}
body{{width:720px;height:1280px;overflow:hidden;position:relative;background:{r['acento']}}}
.esc{{position:absolute;inset:0;padding:90px 60px;display:flex;flex-direction:column;justify-content:center}}
.e1{{color:{t1};animation:fuera .35s ease-in 2.6s both}}
.e2{{background:{r['oscuro']};color:{t2};clip-path:circle(0% at 50% 50%);animation:entra .6s cubic-bezier(.7,0,.2,1) 2.5s both, fuera .35s ease-in 5.4s both}}
.e3{{background:{r['claro']};color:{r['oscuro']};clip-path:circle(0% at 50% 100%);align-items:center;text-align:center;animation:entra3 .6s cubic-bezier(.7,0,.2,1) 5.3s both}}
@keyframes entra{{to{{clip-path:circle(150% at 50% 50%)}}}}
@keyframes entra3{{to{{clip-path:circle(160% at 50% 100%)}}}}
@keyframes fuera{{to{{transform:scale(1.08);opacity:0}}}}
.w{{display:inline-block;animation:golpe .35s cubic-bezier(.2,1.6,.4,1) both}}
@keyframes golpe{{from{{transform:scale(2.2);opacity:0}}to{{transform:none;opacity:1}}}}
.fondo-ico{{position:absolute;right:-160px;top:-120px;opacity:.16;animation:gira 8s linear both}}
@keyframes gira{{to{{transform:rotate(40deg)}}}}
.prod{{font-size:96px;animation:desde-izq .6s cubic-bezier(.2,1.2,.4,1) 2.9s both}}
@keyframes desde-izq{{from{{transform:translateX(-120%)}}to{{transform:none}}}}
.sello{{margin-top:60px;align-self:flex-end;width:330px;height:330px;border-radius:50%;background:{r['acento']};color:{t1};display:grid;place-items:center;text-align:center;
  animation:sello .7s cubic-bezier(.2,1.8,.4,1) 3.5s both}}
@keyframes sello{{from{{transform:scale(0) rotate(-200deg)}}to{{transform:rotate(-10deg)}}}}
.ico3{{animation:ico .8s cubic-bezier(.3,1.6,.5,1) 5.7s both}}
@keyframes ico{{from{{transform:scale(0) rotate(-90deg)}}to{{transform:none}}}}
.nom3{{font-size:84px;margin-top:30px;animation:sube .5s ease-out 6s both}}
.cta{{margin-top:60px;padding:30px 54px;border-radius:999px;background:{r['oscuro']};color:{r['claro']};font:800 36px '{m['texto']}';animation:sube .5s ease-out 6.3s both, late .6s ease-in-out 7s 2}}
@keyframes sube{{from{{transform:translateY(40px);opacity:0}}to{{transform:none;opacity:1}}}}
@keyframes late{{50%{{transform:scale(1.08)}}}}
.zona{{font-size:26px;margin-top:26px;opacity:.75;animation:sube .5s ease-out 6.5s both}}
</style></head><body>
<div class="esc e1"><div class="fondo-ico">{icono(m, 620)}</div><p class="eti">Solo esta semana</p><h1 class="t" style="font-size:104px;margin-top:30px">{palabras}</h1></div>
<div class="esc e2"><p class="eti" style="color:{r['acento']}">¿Ya probaste?</p><h2 class="t prod" style="margin-top:24px">{s[0]}</h2>
<div class="sello"><div><div style="font-size:30px;font-weight:700">solo</div><div class="t" style="font-size:84px;max-width:280px">{p[0]}</div></div></div></div>
<div class="esc e3"><div class="ico3">{icono(m, 260)}</div><div class="t nom3">{m['nombre']}</div>
<div class="cta">Pide por WhatsApp</div><p class="zona">{m['lugar']}, RD</p></div>
</body></html>"""


def sonido(dur: float, tipo: str, destino):
    """Sonido sintetizado con FFmpeg (sin muestras ajenas): barrido + acorde para el logo, ritmo a 120 BPM para el anuncio."""
    if tipo == "logo":
        expr = ("0.5*sin(2*PI*t*(80+900*t*t))*exp(-3*t)*lt(t,0.9)"
                "+0.25*(sin(2*PI*523.25*t)+sin(2*PI*659.25*t)+sin(2*PI*783.99*t)+0.5*sin(2*PI*1046.5*t))*gte(t,0.55)*exp(-1.3*(t-0.55))")
    else:
        b = "mod(t,0.5)"
        expr = (f"0.9*sin(2*PI*t*(45+120*exp(-{b}*35)))*exp(-{b}*9)"
                f"+0.18*(sin(2*PI*220*t)+sin(2*PI*277.18*t)+sin(2*PI*329.63*t))*(0.6+0.4*sin(2*PI*0.5*t))"
                f"+0.3*sin(2*PI*t*(300+1500*(t-2.5)))*exp(-8*abs(t-2.5))+0.3*sin(2*PI*t*(300+1500*(t-5.4)))*exp(-8*abs(t-5.4))"
                f"+0.08*(random(0)-0.5)*exp(-mod(t+0.25,0.5)*40)")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d={dur}",
                    "-af", f"afade=t=out:st={dur - 0.5}:d=0.5,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(destino)], check=True)


def grabar(b, html: str, w: int, h: int, dur: float, destino, audio):
    f = destino.with_suffix(".html")
    f.write_text(html, encoding="utf-8")
    pg = b.new_page(viewport={"width": w, "height": h})
    pg.goto(f.as_uri())
    pg.evaluate(AJUSTE)
    pg.evaluate(ENCAJA)
    pg.evaluate("() => document.getAnimations().forEach(a => a.pause())")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", str(audio),
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(destino)],
                          stdin=subprocess.PIPE)
    for n in range(int(dur * FPS)):
        pg.evaluate(f"() => document.getAnimations().forEach(a => a.currentTime = {n * 1000 / FPS})")
        ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
    ff.stdin.close()
    ff.wait()
    pg.close()
    f.unlink()


def main(que: str, sel: list[str]):
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge")
        for m in MARCAS:
            if sel and m["id"] not in sel:
                continue
            r = roles(m)
            d = SAL / m["id"]
            if que in ("logo", "todo"):
                a = d / "_logo.m4a"
                sonido(4, "logo", a)
                grabar(b, logo_html(m, r, 1280, 720), 1280, 720, 4, d / "logo-16x9.mp4", a)
                grabar(b, logo_html(m, r, 720, 1280), 720, 1280, 4, d / "logo-9x16.mp4", a)
                a.unlink()
            if que in ("anuncio", "todo"):
                a = d / "_anuncio.m4a"
                sonido(8, "anuncio", a)
                grabar(b, anuncio_html(m, r), 720, 1280, 8, d / "anuncio-9x16.mp4", a)
                a.unlink()
            print("listo", m["id"], que, flush=True)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "todo", sys.argv[2:])
