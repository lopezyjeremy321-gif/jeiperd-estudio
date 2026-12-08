"""Reel de producto 9:16 en 4K a 60 fps (2160x3840) con la receta «reel de producto» de estudio-cardboard/GUIA-CARDBOARD.md:
  1 gancho (producto héroe, empuje 110->100)   2 ráfaga de primeros planos, un corte por beat, fondos que alternan
  3 producto en escena (foto con empuje y etiquetas que entran por beat)   4 giro 360 con la palabra gigante detrás
  5 oferta con barrida de luz y alejamiento   6 cierre con logo que rebota
El producto es el .glb hecho en Blender, dibujado en vivo a 4K con model-viewer (no se estiran fotos de 1080).
Cortes en el beat de la música de la cuña; whoosh, clics, riser e impacto sintetizados aquí (sin sonidos ajenos).
Sale: salida/{id}/reel-4k60.mp4 (máster) y reel-9x16.mp4 (1080x1920 a 60 fps, el que va a la web).
Uso: .venv de n02 + PLAYWRIGHT_BROWSERS_PATH;  python reel4k.py [--prueba] [id ...]"""
import functools
import http.server
import json
import re
import socketserver
import subprocess
import sys
import threading
import unicodedata

import numpy as np

from kit import AJUSTE, FUENTES, SAL, css_base, icono, roles
from marcas import MARCAS
from piezas import legible
from productos import PRODUCTOS
from voz_video import ESTILO, SR, escribir_wav, leer_wav, lufs

RAIZ = SAL.parent.parent  # jeiperd-estudio: sirve /marcas/... y /site/js/model-viewer.min.js
PUERTO = 8774


class Silencio(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def norm(p):
    p = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in p if unicodedata.category(c) != "Mn"))


def secciones(T, beat):
    """Tiempos de las 6 secciones, cada corte en un beat."""
    s = lambda t: round(t / beat) * beat
    a1 = max(beat * 2, s(1.5))
    a2 = max(a1 + beat * 4, s(4.0))
    a4_fin = s(T - 3.2)
    a3 = s(min(T * 0.45, a4_fin - 4.0 - 2.4))
    a4 = s(a3 + 4.0)
    a5 = max(a4 + beat * 3, a4_fin)
    return [0, a1, a2, a3, a4, a5, T]


def grupos(pal, claves):
    """Subtítulos de 1 a 3 palabras; corta en puntuación o en pausas."""
    out, g = [], []
    for i, (p, a, b) in enumerate(pal):
        g.append([p, a, b, norm(p) in claves])
        sig = pal[i + 1][1] if i + 1 < len(pal) else b + 600
        if len(g) == 3 or p[-1] in ".?!," or sig - b > 260 or i == len(pal) - 1:
            out.append([g[0][1], min(sig, b + 500), g])
            g = []
    return out


# ---------- sonido ----------
def sfx(T, cortes, s, beat):
    n = int((T + 1) * SR)
    x = np.zeros(n)
    rng = np.random.default_rng(7)

    def pon(y, t0, g):
        i = max(0, int(t0 * SR))
        y = y[: max(0, n - i)]
        x[i:i + len(y)] += y * g

    def whoosh(d=0.42):
        t = np.arange(int(d * SR)) / SR
        ruido = rng.standard_normal(len(t))
        # paso banda que sube y baja: suma de dos medias móviles de distinto ancho
        k1, k2 = 6, 40
        a = np.convolve(ruido, np.ones(k1) / k1, "same") - np.convolve(ruido, np.ones(k2) / k2, "same")
        env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
        return a * env * 1.6

    def clic():
        t = np.arange(int(0.05 * SR)) / SR
        return (np.sin(2 * np.pi * 1700 * t) + 0.5 * np.sin(2 * np.pi * 2600 * t)) * np.exp(-t * 90)

    def riser(d=1.4):
        t = np.arange(int(d * SR)) / SR
        f = 200 + 1400 * (t / d) ** 2
        ruido = np.convolve(rng.standard_normal(len(t)), np.ones(8) / 8, "same")
        return (0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.6 * ruido) * (t / d) ** 2

    def impacto():
        t = np.arange(int(0.9 * SR)) / SR
        bajo = np.sin(2 * np.pi * (38 * t + 70 / 9 * (1 - np.exp(-t * 9)))) * np.exp(-t * 4.5)
        golpe = np.convolve(rng.standard_normal(len(t)), np.ones(4) / 4, "same") * np.exp(-t * 28)
        return bajo + 0.5 * golpe

    pon(impacto() * 0.6, 0.02, 0.5)  # golpe en el primer beat
    for t0 in (s[1], s[2], s[5]):  # whoosh entre secciones, centrado en el corte
        pon(whoosh(), t0 - 0.21, 0.32)
    for t0 in cortes:  # clic en cada primer plano y en cada etiqueta
        pon(clic(), t0, 0.18)
    pon(riser(), s[3] - 1.4, 0.16)
    pon(impacto(), s[5], 0.55)
    return x[: int(T * SR)]


def audio(mid, T, cortes, s, beat, destino):
    tmp = destino.with_name("_sfx.wav")
    escribir_wav(tmp, sfx(T, cortes, s, beat))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(SAL / mid / "cuna.wav"), "-i", str(tmp), "-filter_complex",
                    "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), str(destino)], check=True)
    tmp.unlink()


# ---------- imagen ----------
def html(m, r, p, T, pal, s, beat):
    mid = m["id"]
    fondo, claro, ac = r["oscuro"], r["claro"], r["acento"]
    ac_osc = legible(ac, fondo, r, 3)  # acento que se lee sobre el oscuro
    claves = {norm(w) for w in (m["nombre"] + " " + p["nombre"]).split()} | {"gratis", "hoy", "dos", "uno", "jueves"}
    subs = grupos(pal, claves)
    # primeros planos de la sección 2: (theta, phi, fov) del producto y fondo; un corte por beat
    n2 = max(3, round((s[2] - s[1]) / beat))
    planos = [(0, 84, 13), (40, 38, 15), (-55, 96, 12), (160, 78, 16), (95, 66, 13), (-130, 60, 15), (20, 100, 14)]
    fondos2 = ["#ffffff", "#111111", ac, claro, fondo, "#ffffff", ac]
    paso2 = (s[2] - s[1]) / n2
    detalle = [d.strip() for d in re.split(r",", p["detalle"]) if d.strip()][:3] + [m["lugar"]]
    etiquetas = [(round(s[2] + beat * (k + 1), 4), d) for k, d in enumerate(detalle[:4])]
    etiquetas = [e for e in etiquetas if e[0] < s[3] - beat * 0.5]
    clics = [s[1] + paso2 * k for k in range(n2)] + [t for t, _ in etiquetas]
    palabra = max(p["nombre"].split(), key=len)
    datos = json.dumps({"s": s, "beat": beat, "T": T, "subs": subs, "n2": n2, "planos": planos, "fondos2": fondos2,
                        "etiquetas": [t for t, _ in etiquetas]}, ensure_ascii=False)
    css = css_base(m, r).replace(FUENTES, "/marcas/fuentes/fuentes.css")
    pills = "".join(f'<div class="pill" id="pill{k}">{d}</div>' for k, (_, d) in enumerate(etiquetas))
    return clics, f"""<!doctype html><html><head><meta charset="utf-8"><style>{css}
html,body{{width:1080px;height:1920px;overflow:hidden;background:{claro}}}
#todo{{position:absolute;inset:0;overflow:hidden;background:{claro}}}
.capa{{position:absolute;inset:0;visibility:hidden;overflow:hidden}}
#mv{{position:absolute;left:0;top:-280px;width:1080px;height:1920px;--poster-color:transparent;background:transparent}}
#esc img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform-origin:50% 45%}}
#esc .velo{{position:absolute;inset:0;background:linear-gradient(180deg,{fondo}00 55%,{fondo}aa 100%)}}
.pill{{position:absolute;left:70px;padding:22px 38px;border-radius:999px;background:{claro};color:{fondo};font:800 44px/1 "{m['texto']}";
  box-shadow:0 14px 40px #0004;opacity:0;transform-origin:left center}}
#gigante{{position:absolute;left:0;right:0;top:500px;text-align:center;font-size:330px;line-height:1;color:{ac_osc};opacity:.92;white-space:nowrap;
  padding:0 30px}}
#ofe{{position:absolute;left:70px;right:70px;top:170px;font-size:104px;line-height:1.02;color:{legible(fondo, ac, r, 4.5)};text-align:left}}
#barrida{{position:absolute;top:-10%;bottom:-10%;width:340px;left:-400px;background:linear-gradient(90deg,#fff0,#ffffff2e,#fff0);
  transform:skewX(-14deg);mix-blend-mode:screen;visibility:hidden}}
#cierre{{background:{claro};color:{fondo};text-align:center}}
#logo{{position:absolute;left:50%;top:330px;width:360px;height:360px;margin-left:-180px}} #logo svg{{width:100%;height:100%}}
#nom{{position:absolute;left:60px;right:60px;top:740px;font-size:132px}}
#lema{{position:absolute;left:90px;right:90px;top:900px;font-size:46px;line-height:1.25;opacity:.9}}
#cta{{position:absolute;left:50%;top:1500px;transform:translateX(-50%);padding:28px 56px;border-radius:999px;background:{fondo};color:{claro};
  font:800 46px/1 "{m['texto']}";white-space:nowrap}}
#subs{{position:absolute;left:50px;right:50px;top:1390px;height:200px}} #subs.bajo{{top:1580px}}
.sub{{position:absolute;left:0;right:0;top:0;text-align:center;font:900 76px/1.08 "{m['texto']}";color:#fff;opacity:0;
  -webkit-text-stroke:12px {fondo};paint-order:stroke fill;text-shadow:0 8px 24px #0006}}
.sub .k{{color:{legible(ac, fondo, r, 3) if ac != fondo else claro}}}
#subs.grande{{top:120px}} #subs.grande .sub{{font-size:118px}}
#flash{{position:absolute;inset:0;background:#fff;opacity:0}}
#aviso{{position:absolute;bottom:30px;left:50%;transform:translateX(-50%);padding:10px 22px;border-radius:999px;background:#000a;
  font:600 24px/1 "{m['texto']}";color:#fff;white-space:nowrap}}
</style><script type="module" src="/site/js/model-viewer.min.js"></script></head><body>
<div id="todo">
 <div class="capa" id="c3d"><div id="gigante" class="t">{palabra}</div>
  <model-viewer id="mv" src="/marcas/salida/{mid}/producto.glb" environment-image="neutral" shadow-intensity="1" exposure="1.05"
   interaction-prompt="none" disable-zoom min-field-of-view="4deg" max-field-of-view="60deg" min-camera-orbit="auto 0deg 1%"
   max-camera-orbit="auto 180deg 400%" interpolation-decay="1" alt=""></model-viewer>
  <div id="ofe" class="t">{m['oferta']}</div><div id="barrida"></div></div>
 <div class="capa" id="esc"><img id="foto" src="/marcas/salida/{mid}/foto-escena.png" alt=""><div class="velo"></div>{pills}</div>
 <div class="capa" id="cierre"><div id="logo">{icono(m, 360)}</div><div id="nom" class="t">{m['nombre']}</div>
  <div id="lema">{m['lema']}.</div><div id="cta">Visítanos en {m['lugar']}</div></div>
 <div id="subs"></div>
 <div id="flash"></div>
</div>
<div id="aviso">Marca de demostración inventada</div>
<script>
const D = {datos}, S = D.s, B = D.beat;
const $ = id => document.getElementById(id), mv = $('mv');
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const eo = x => 1 - Math.pow(1 - cl(x), 3), back = x => {{ x = cl(x); const c = 1.70158; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); }};
const subs = $('subs');
D.subs.forEach(([a, b, ws]) => {{ const d = document.createElement('div'); d.className = 'sub';
  d.innerHTML = ws.map(([p, , , k]) => k ? `<span class="k">${{p}}</span>` : p).join(' '); d.dataset.a = a; d.dataset.b = b; subs.appendChild(d); }});
const subEls = [...subs.children];
function capa(id) {{ ['c3d', 'esc', 'cierre'].forEach(c => $(c).style.visibility = c == id ? 'visible' : 'hidden'); }}
function cam(theta, phi, rad, fov, bg) {{
  mv.cameraOrbit = `${{theta}}deg ${{phi}}deg ${{rad}}%`; mv.fieldOfView = `${{fov * 1.65}}deg`; mv.jumpCameraToGoal(); $('c3d').style.background = bg; }}
window.pinta = async (ms) => {{
  const t = ms / 1000; let usa3d = false;
  const sec = S.findIndex((x, i) => i < 6 && t >= x && t < S[i + 1]);
  $('gigante').style.visibility = 'hidden'; $('ofe').style.visibility = 'hidden'; $('barrida').style.visibility = 'hidden';
  mv.style.top = '-280px';
  if (sec <= 0) {{  // 1 gancho: héroe sobre fondo liso, empuje 110 -> 100
    capa('c3d'); usa3d = true; const k = eo(t / S[1]);
    cam(18 + 14 * k, 80, 175, 30 * (1.10 - 0.10 * k), '{claro}');
  }} else if (sec == 1) {{  // 2 ráfaga de primeros planos
    capa('c3d'); usa3d = true; const paso = (S[2] - S[1]) / D.n2, i = Math.min(D.n2 - 1, Math.floor((t - S[1]) / paso));
    const [th, ph, fv] = D.planos[i % D.planos.length], u = (t - S[1] - i * paso) / paso;
    cam(th + 6 * u, ph, 100, fv * (1 - 0.05 * u), D.fondos2[i % D.fondos2.length]); mv.style.top = '-140px';
  }} else if (sec == 2) {{  // 3 producto en escena, dos planos
    capa('esc'); const mitad = (S[2] + S[3]) / 2, f = $('foto');
    if (t < mitad) {{ const u = (t - S[2]) / (mitad - S[2]); f.style.transform = `scale(${{1 + 0.06 * u}})`; f.style.objectPosition = '50% 50%'; }}
    else {{ const u = (t - mitad) / (S[3] - mitad); f.style.transform = `scale(${{1.16 - 0.07 * u}}) translateX(${{-2 + 4 * u}}%)`; f.style.objectPosition = '50% 30%'; }}
    D.etiquetas.forEach((a, k) => {{ const el = $('pill' + k), u = (t - a) / 0.1;
      el.style.top = (330 + k * 140) + 'px'; el.style.opacity = cl(u); el.style.transform = `scale(${{0.9 + 0.1 * eo(u)}})`; }});
  }} else if (sec == 3) {{  // 4 giro 360 con la palabra detrás
    capa('c3d'); usa3d = true; $('gigante').style.visibility = 'visible'; const u = (t - S[3]) / (S[4] - S[3]);
    cam(-20 + 360 * u, 78, 175 - 14 * u, 30, '{fondo}');
    const sw = (u - 0.35) / 0.3; if (sw > 0 && sw < 1) {{ const b = $('barrida'); b.style.visibility = 'visible'; b.style.left = (-400 + 1700 * sw) + 'px'; }}
  }} else if (sec == 4) {{  // 5 oferta: barrida de luz y alejamiento
    capa('c3d'); usa3d = true; $('ofe').style.visibility = 'visible'; const u = (t - S[4]) / (S[5] - S[4]);
    cam(-30 + 40 * u, 82, 160 + 25 * u, 30, '{ac}'); mv.style.top = '-20px';
    const sw = (t - S[4]) / Math.max(B * 2, 0.8); if (sw < 1) {{ const b = $('barrida'); b.style.visibility = 'visible'; b.style.left = (-400 + 1700 * sw) + 'px'; }}
  }} else {{  // 6 cierre
    capa('cierre'); const u = (t - S[5]) / 0.55; $('logo').style.transform = `scale(${{0.8 + 0.2 * back(u)}})`;
    $('nom').style.opacity = cl((t - S[5] - 0.15) / 0.2); $('lema').style.opacity = 0.9 * cl((t - S[5] - 0.3) / 0.2);
    $('cta').style.opacity = cl((t - S[5] - B) / 0.15);
  }}
  // transiciones: desenfoque de zoom en 1->2, 2->3 y 5->6; destello blanco de 2 cuadros antes del giro
  let bl = 0; [S[1], S[2], S[5]].forEach(c => {{ const d = Math.abs(t - c); if (d < 0.067) bl = Math.max(bl, 1 - d / 0.067); }});
  $('todo').style.filter = bl ? `blur(${{(bl * 18).toFixed(1)}}px)` : 'none'; $('todo').style.transform = bl ? `scale(${{1 + 0.08 * bl}})` : 'none';
  $('flash').style.opacity = (t >= S[3] - 0.001 && t < S[3] + 0.034) ? 1 : 0;
  subs.className = sec <= 0 ? 'grande' : sec == 2 ? 'bajo' : '';
  subEls.forEach(el => {{ const a = el.dataset.a / 1000, b = el.dataset.b / 1000, u = (t - a) / 0.067;
    el.style.opacity = t >= a && t < b ? cl(u) : 0; el.style.transform = `scale(${{0.92 + 0.08 * eo(u)}})`; }});
  if (usa3d) {{ await mv.updateComplete; await new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(ok))); }}
}};
</script></body></html>"""


def grabar(b, pagina, T, destino, son, fps, escala):
    pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=escala)
    pg.goto(pagina)
    pg.evaluate(AJUSTE)
    pg.wait_for_function("() => document.getElementById('mv').loaded === true", timeout=120000)
    pg.wait_for_timeout(500)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-", "-i", str(son),
                           "-c:v", "libx264", "-threads", "4", "-preset", "medium", "-crf", "16" if escala > 1 else "21", "-profile:v", "high",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(destino)], stdin=subprocess.PIPE)
    for n in range(int(T * fps)):
        pg.evaluate(f"pinta({n * 1000 / fps})")
        ff.stdin.write(pg.screenshot(type="jpeg", quality=92, timeout=180000))
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError(f"ffmpeg falló en {destino}")
    pg.close()


def main(sel, prueba=False):
    from playwright.sync_api import sync_playwright
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", PUERTO), functools.partial(Silencio, directory=str(RAIZ)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(channel="msedge", args=["--enable-gpu-rasterization", "--ignore-gpu-blocklist"])
            for m in MARCAS:
                mid = m["id"]
                d = SAL / mid
                if (sel and mid not in sel) or not (d / "cuna.wav").exists() or not (d / "voz" / "cuna.json").exists():
                    continue
                hecho = d / "reel-4k60.mp4"
                if not prueba and hecho.exists() and hecho.stat().st_mtime > (d / "cuna.wav").stat().st_mtime:
                    continue  # ya renderizado con esta cuña
                r = roles(m)
                T = leer_wav(d / "cuna.wav")
                beat = 60 / ESTILO[mid][0]
                s = secciones(T, beat)
                pal = [(p_, a_ + 1000, b_ + 1000) for p_, a_, b_ in json.loads((d / "voz" / "cuna.json").read_text(encoding="utf-8"))]  # la voz entra al segundo 1
                clics, pagina = html(m, r, PRODUCTOS[mid], T, pal, s, beat)
                (d / "_reel4k.html").write_text(pagina, encoding="utf-8")
                son = d / "_reel.wav"
                audio(mid, T, clics, s, beat, son)
                url = f"http://127.0.0.1:{PUERTO}/marcas/salida/{mid}/_reel4k.html"
                if prueba:  # 1080x1920 a 30 fps, rápido, para revisar
                    grabar(b, url, T, d / "reel-prueba.mp4", son, 30, 1)
                    print("prueba", mid, [round(x, 2) for x in s], flush=True)
                else:
                    maestro = d / "reel-4k60.mp4"
                    grabar(b, url, T, maestro, son, 60, 2)
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-threads", "4", "-i", str(maestro), "-vf", "scale=1080:1920:flags=lanczos",
                                    "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
                                    str(d / "reel-9x16.mp4")], check=True)
                    print("reel 4k60", mid, round(T, 1), "s", lufs(son), "LUFS", flush=True)
                son.unlink()
                (d / "_reel4k.html").unlink()
            b.close()
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    a = sys.argv[1:]
    main([x for x in a if not x.startswith("--")], "--prueba" in a)
