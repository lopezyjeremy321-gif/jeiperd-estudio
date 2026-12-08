"""Cuñas de audio y clips de podcast de las 10 marcas de demostración, a partir de las voces de voces.py.
  cuna  -> música sintetizada (sin pistas ajenas) que baja sola bajo la voz, mezcla a −14 LUFS; cuna.mp3 y cuna.mp4 (1:1 con onda)
  clip  -> clip vertical 9:16 de un podcast de la marca: subtítulos palabra por palabra y anillo en quien habla; clip-9x16.mp4
Uso: .venv de n02 + PLAYWRIGHT_BROWSERS_PATH;  python voz_video.py [cuna|clip|todo] [id ...]"""
import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright

from guiones import CLIPS, CUNAS
from kit import AJUSTE, SAL, css_base, icono, roles
from marcas import MARCAS
from piezas import legible

SR = 44100
FPS = 30
NOMBRES = {"A": "Laura", "B": "Manuel"}  # anfitriones inventados del podcast de demostración
# estilo de la música por marca: (bpm, tónica MIDI, menor, batería 0-2, timbre)
ESTILO = {"grano-alto": (84, 57, False, 1, "marimba"), "marea": (100, 55, False, 1, "marimba"), "dental-brisa": (76, 60, False, 0, "pad"),
          "el-tornillo": (104, 52, False, 2, "pluck"), "cacao-samana": (80, 53, True, 1, "pluck"), "larimar-azul": (72, 58, False, 0, "pad"),
          "ritmo-gym": (124, 50, True, 2, "pluck"), "bloque-uno": (90, 55, False, 1, "pad"), "flor-de-bayahibe": (78, 60, False, 0, "marimba"),
          "saona-tours": (108, 57, False, 2, "marimba")}


# ---------- audio ----------
def leer_wav(ruta):
    with wave.open(str(ruta)) as w:
        return w.getnframes() / w.getframerate()


def escribir_wav(ruta, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.repeat(x[:, None], 2, axis=1) * 32767).astype(np.int16).tobytes())


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def nota(f, dur, timbre):
    t = np.arange(int(dur * SR)) / SR
    if timbre == "marimba":
        s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 18)
        env = np.exp(-t * 5)
    elif timbre == "pluck":
        s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.4 for k in range(1, 6))
        env = np.exp(-t * 7)
    else:  # pad
        s = sum(np.sin(2 * np.pi * f * k * t + k) / k ** 2 for k in range(1, 5))
        env = np.minimum(1, t / 0.4) * np.exp(-t * 0.6)
    return s * env * np.minimum(1, (dur - t) / 0.05)


def musica(mid, dur):
    """Progresión I-V-vi-IV (o i-VI-III-VII en menor) con bajo, arpegio o colchón y batería suave según la marca."""
    bpm, raiz, menor, bat, timbre = ESTILO[mid]
    beat = 60 / bpm
    n = int(dur * SR)
    x = np.zeros(n + SR * 2)
    grados = [(0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12)] if not menor else [(0, 3, 7), (8, 12, 15), (3, 7, 10), (10, 14, 17)]
    def pon(s, t0, g=1.0):
        i = int(t0 * SR)
        x[i:i + len(s)] += s[: max(0, len(x) - i)] * g
    compas = 4 * beat
    k = 0
    while k * compas < dur + compas:
        acorde = grados[k % 4]
        t0 = k * compas
        tb_ = np.arange(int(compas * SR)) / SR
        pon(np.sin(2 * np.pi * hz(raiz - 24 + acorde[0]) * tb_) * np.exp(-tb_ * 1.2) * np.minimum(1, (compas - tb_) / 0.05), t0, 0.32)  # bajo
        if timbre == "pad":
            for g in acorde:
                pon(nota(hz(raiz + g), compas * 1.05, "pad"), t0, 0.12)
            for j in range(8):  # campanitas suaves
                pon(nota(hz(raiz + 12 + acorde[j % 3]), beat, "marimba"), t0 + j * beat / 2, 0.05)
        else:
            patron = [0, 1, 2, 1, 2, 0, 1, 2]
            for j in range(8):
                pon(nota(hz(raiz + 12 * (j // 4 == 1) + acorde[patron[j]]), beat * 0.9, timbre), t0 + j * beat / 2, 0.16)
        for b in range(4):
            tb = t0 + b * beat
            tt = np.arange(int(0.35 * SR)) / SR
            if bat >= 1 and (b % 2 == 0 or bat == 2):  # bombo
                pon(np.sin(2 * np.pi * (45 * tt + 90 / 30 * (1 - np.exp(-tt * 30)))) * np.exp(-tt * 9), tb, 0.45)
            if bat >= 1:  # platillo cerrado en las corcheas
                for off in (0.5,) if bat == 1 else (0.0, 0.5):
                    ruido = np.random.default_rng(int(tb * 100)).standard_normal(int(0.05 * SR))
                    ruido = np.diff(ruido, prepend=0)
                    pon(ruido * np.exp(-np.arange(len(ruido)) / SR * 70), tb + off * beat, 0.05)
            if bat == 2 and b in (1, 3):  # palmada
                ruido = np.random.default_rng(int(tb * 37)).standard_normal(int(0.12 * SR))
                pon(ruido * np.exp(-np.arange(len(ruido)) / SR * 25), tb, 0.08)
        k += 1
    x = x[:n]
    x *= np.minimum(1, np.arange(n) / (0.3 * SR)) * np.minimum(1, (n - np.arange(n)) / (1.2 * SR))
    return x / (np.abs(x).max() + 1e-9) * 0.8


def mezcla(voz, mid, destino, entra=1.0, cola=1.6, nivel_musica=0.55):
    """Voz encima de la música; la música se agacha cuando hay voz (sidechain) y todo sale a −14 LUFS."""
    dv = leer_wav(voz)
    dur = entra + dv + cola
    m = destino.with_name("_musica.wav")
    escribir_wav(m, musica(mid, dur))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(m), "-i", str(voz), "-filter_complex",
                    f"[1:a]aresample={SR},aformat=channel_layouts=stereo,adelay={int(entra * 1000)}|{int(entra * 1000)},apad[v];"
                    f"[v]asplit[v1][v2];[0:a]volume={nivel_musica},aecho=0.8:0.6:60|110:0.2|0.12[mu];"
                    "[mu][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];"
                    f"[duck][v2]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={dur - 1.0}:d=1.0,loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(SR), str(destino)], check=True)
    m.unlink()
    return dur


def lufs(ruta):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(ruta), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    v = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(v[-1]) if v else None


# ---------- imagen ----------
def tarjeta_cuna(m, r):
    fondo, tinta = r["oscuro"], r["claro"]
    return f"""<html><head><style>{css_base(m, r)}
body{{width:720px;height:720px;margin:0;background:{fondo};color:{tinta};display:flex;flex-direction:column;align-items:center;justify-content:flex-start;padding-top:92px;box-sizing:border-box;text-align:center}}
.nom{{font-size:64px;margin:26px 0 8px;max-width:620px;white-space:nowrap}}
.lema{{font-size:24px;opacity:.85;max-width:560px}}
.et{{position:absolute;top:34px;left:40px;font-size:18px;letter-spacing:.12em;text-transform:uppercase;color:{legible(r['acento'], fondo, r, 4.5)}}}
.dur{{position:absolute;top:34px;right:40px;font-size:18px;opacity:.75}}
.pie{{position:absolute;bottom:34px;left:0;right:0;font-size:16px;opacity:.6}}
</style></head><body><div class="et">Cuña de audio</div><div class="dur">radio y redes</div>
{icono(m, 150)}<div class="t nom">{m['nombre']}</div><div class="lema">{m['lema']}.</div>
<div class="pie">Marca de demostración inventada</div></body></html>"""


def clip_html(m, r, prog, cortes, palabras, turnos, T):
    """cortes: [(ini, fin, [(palabra, ini, fin)])]; turnos: [(quien, ini, fin)]."""
    fondo, tinta, ac = r["oscuro"], r["claro"], legible(r["acento"], r["oscuro"], r, 4.5)
    datos = json.dumps({"cortes": cortes, "turnos": turnos, "T": T * 1000}, ensure_ascii=False)
    return f"""<html><head><style>{css_base(m, r)}
body{{width:720px;height:1280px;margin:0;background:{fondo};color:{tinta};overflow:hidden;position:relative}}
.top{{position:absolute;top:70px;left:0;right:0;text-align:center}}
.top .et{{font-size:20px;letter-spacing:.14em;text-transform:uppercase;color:{ac}}}
.top .prog{{font-size:46px;margin-top:14px;padding:0 50px}}
.top .de{{font-size:20px;opacity:.75;margin-top:8px}}
.voces{{position:absolute;top:330px;left:0;right:0;display:flex;justify-content:center;gap:90px}}
.voz{{display:flex;flex-direction:column;align-items:center;gap:14px;font-size:22px}}
.av{{width:170px;height:170px;border-radius:50%;background:{r['extra'] if r['extra'] != fondo else r['acento']};display:flex;align-items:center;justify-content:center;
  font-size:78px;color:{fondo};box-shadow:0 0 0 0 {ac};opacity:.45}}
.subs{{position:absolute;top:720px;left:50px;right:50px;height:300px;display:flex;align-items:center;justify-content:center;text-align:center}}
.corte{{position:absolute;left:0;right:0;font-size:62px;line-height:1.15;opacity:0;font-weight:800}}
.w{{color:{tinta}}}
.marca{{position:absolute;bottom:70px;left:0;right:0;display:flex;align-items:center;justify-content:center;gap:16px;font-size:26px}}
.aviso{{position:absolute;bottom:34px;left:0;right:0;text-align:center;font-size:15px;opacity:.55}}
.barras{{position:absolute;top:620px;left:0;right:0;display:flex;justify-content:center;gap:8px;height:60px;align-items:center}}
.barras i{{display:block;width:10px;height:12px;border-radius:5px;background:{ac}}}
</style></head><body>
<div class="top"><div class="et">Podcast</div><div class="t prog">{prog}</div><div class="de">de {m['nombre']}</div></div>
<div class="voces"><div class="voz"><div class="av" id="vA">{NOMBRES['A'][0]}</div>{NOMBRES['A']}</div><div class="voz"><div class="av" id="vB">{NOMBRES['B'][0]}</div>{NOMBRES['B']}</div></div>
<div class="barras">{''.join('<i></i>' for _ in range(17))}</div>
<div class="subs" id="subs"></div>
<div class="marca">{icono(m, 54)}<span>{m['nombre']}</span></div>
<div class="aviso">Marca y podcast de demostración, inventados</div>
<script>
const D = {datos}, T = D.T, ac = "{ac}", tinta = "{tinta}";
const o = x => Math.min(1, Math.max(0, x / T)), e = 1 / T;
function ventana(ini, fin, fuera, dentro) {{ // keyframes: valor 'dentro' entre ini y fin, 'fuera' el resto
  return [{{...fuera, offset: 0}}, {{...fuera, offset: o(ini)}}, {{...dentro, offset: Math.min(1, o(ini) + e)}},
          {{...dentro, offset: Math.max(o(ini) + e, o(fin))}}, {{...fuera, offset: Math.min(1, Math.max(o(ini) + 2 * e, o(fin) + e))}}, {{...fuera, offset: 1}}];
}}
const subs = document.getElementById('subs');
D.cortes.forEach(([ini, fin, ws]) => {{
  const c = document.createElement('div'); c.className = 'corte';
  ws.forEach(([p, a, b], i) => {{ const s = document.createElement('span'); s.className = 'w'; s.textContent = p + (i < ws.length - 1 ? ' ' : '');
    c.appendChild(s); s.animate(ventana(a, fin, {{color: tinta}}, {{color: ac}}), {{duration: T, fill: 'both'}}); }});
  subs.appendChild(c);
  c.animate(ventana(ini, fin, {{opacity: 0, transform: 'translateY(14px)'}}, {{opacity: 1, transform: 'translateY(0)'}}), {{duration: T, fill: 'both'}});
}});
D.turnos.forEach(([q, a, b]) => {{
  document.getElementById('v' + q).animate(ventana(a, b, {{opacity: .45, boxShadow: '0 0 0 0 ' + ac}}, {{opacity: 1, boxShadow: '0 0 0 10px ' + ac}}), {{duration: T, fill: 'both', composite: 'add'}});
}});
document.querySelectorAll('.barras i').forEach((b, i) => {{ // barras que se mueven mientras alguien habla
  const k = []; const n = Math.ceil(T / 120);
  for (let j = 0; j <= n; j++) {{ const t = j * 120; const habla = D.turnos.some(([q, a, f]) => t >= a && t <= f);
    k.push({{height: (habla ? 14 + 46 * Math.abs(Math.sin(j * 1.7 + i * 0.9) * Math.cos(j * 0.6 + i)) : 10) + 'px', offset: Math.min(1, t / T)}}); }}
  k[k.length - 1].offset = 1; b.animate(k, {{duration: T, fill: 'both'}});
}});
</script></body></html>"""


def reel_html(m, r, p, T, pal):
    """Reel 9:16 de unos 20 s sobre la cuña: foto con zoom, producto girando, oferta y cierre; subtítulos palabra por palabra."""
    fondo, tinta, ac = r["oscuro"], r["claro"], legible(r["acento"], r["oscuro"], r, 4.5)
    claro_ac = legible(r["acento"], r["claro"], r, 3)
    cortes = trozos(pal)
    giro = sorted((SAL / m["id"] / "giro").glob("*.png"))
    imgs = "".join(f'<img class="g" src="giro/{g.name}" alt="">' for g in giro)
    datos = json.dumps({"cortes": cortes, "T": T * 1000, "n": len(giro)}, ensure_ascii=False)
    q = [0, T * 0.26, T * 0.52, T * 0.76, T]  # cuatro escenas
    return f"""<html><head><style>{css_base(m, r)}
body{{width:720px;height:1280px;margin:0;background:{fondo};color:{tinta};overflow:hidden;position:relative}}
.esc{{position:absolute;inset:0;opacity:0}}
.foto{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.velo{{position:absolute;inset:0;background:linear-gradient(180deg,{fondo}cc 0%,{fondo}00 38%,{fondo}00 60%,{fondo}ee 100%)}}
.gancho{{position:absolute;top:90px;left:48px;right:48px;font-size:58px;line-height:1.05;text-align:center}}
.giro{{position:absolute;top:250px;left:110px;width:500px;height:500px;border-radius:50%;background:{tinta}}}
.giro .g{{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;opacity:0;border-radius:50%}}
.prod{{position:absolute;top:110px;left:40px;right:40px;text-align:center;font-size:52px}}
.det{{position:absolute;top:790px;left:60px;right:60px;text-align:center;font-size:26px;opacity:.85}}
.e3{{background:{tinta};color:{fondo}}}
.blanco{{position:absolute;top:150px;left:60px;width:600px;height:600px;object-fit:contain}}
.oferta{{position:absolute;top:780px;left:50px;right:50px;text-align:center;font-size:50px;line-height:1.1;color:{claro_ac}}}
.cierre{{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:26px;text-align:center;padding:0 60px;padding-bottom:240px;box-sizing:border-box}}
.cierre .nom{{font-size:80px}} .cierre .lema{{font-size:30px;opacity:.9}}
.subs{{position:absolute;left:40px;right:40px;bottom:170px;height:170px}}
.corte{{position:absolute;left:0;right:0;bottom:0;text-align:center;font-size:54px;line-height:1.12;font-weight:800;opacity:0;
  text-shadow:0 3px 0 {fondo},0 -3px 0 {fondo},3px 0 0 {fondo},-3px 0 0 {fondo},0 6px 18px {fondo}}}
.aviso{{position:absolute;bottom:30px;left:0;right:0;text-align:center;font-size:16px;opacity:.6}}
</style></head><body>
<div class="esc" id="e1"><img class="foto" id="zoom" src="foto-escena.png" alt=""><div class="velo"></div><div class="t gancho">{CUNAS[m['id']][1].split('?')[0].split('.')[0]}{'?' if '?' in CUNAS[m['id']][1].split('.')[0] else ''}</div></div>
<div class="esc" id="e2"><div class="t prod">{p['nombre']}</div><div class="giro">{imgs}</div><div class="det">{p['detalle']}</div></div>
<div class="esc e3" id="e3"><img class="blanco" src="foto-blanco.png" alt=""><div class="t oferta">{m['oferta']}</div></div>
<div class="esc cierre" id="e4">{icono(m, 190)}<div class="t nom">{m['nombre']}</div><div class="lema">{m['lema']}.</div></div>
<div class="subs" id="subs"></div>
<div class="aviso">Marca de demostración inventada</div>
<script>
const D = {datos}, T = D.T, tinta = "{tinta}", ac = "{ac}";
const o = x => Math.min(1, Math.max(0, x / T)), e = 1 / T;
function ventana(ini, fin, fuera, dentro) {{
  return [{{...fuera, offset: 0}}, {{...fuera, offset: o(ini)}}, {{...dentro, offset: Math.min(1, o(ini) + e)}},
          {{...dentro, offset: Math.max(o(ini) + e, o(fin))}}, {{...fuera, offset: Math.min(1, Math.max(o(ini) + 2 * e, o(fin) + e))}}, {{...fuera, offset: 1}}];
}}
const q = {json.dumps([x * 1000 for x in q])};
["e1", "e2", "e3", "e4"].forEach((id, i) => {{ const el = document.getElementById(id);
  const a = Math.max(0, q[i] - 250), b = i == 3 ? T : q[i + 1] + 250;
  el.animate([{{opacity: 0, offset: 0}}, {{opacity: i ? 0 : 1, offset: o(a)}}, {{opacity: 1, offset: Math.min(1, o(a + 300))}},
              {{opacity: 1, offset: Math.max(o(a + 300), o(b - 300))}}, {{opacity: i == 3 ? 1 : 0, offset: o(b)}}, {{opacity: i == 3 ? 1 : 0, offset: 1}}], {{duration: T, fill: 'both'}}); }});
document.getElementById('zoom').animate([{{transform: 'scale(1)'}}, {{transform: 'scale(1.14)'}}], {{duration: q[1] + 300, fill: 'both', easing: 'ease-out'}});
const vuelta = 2400, gs = document.querySelectorAll('.g');
gs.forEach((g, i) => {{ const a = i / D.n, b = (i + 1) / D.n;
  g.animate([{{opacity: 0, offset: 0}}, {{opacity: 0, offset: a}}, {{opacity: 1, offset: Math.min(1, a + 0.0001)}}, {{opacity: 1, offset: b}},
             {{opacity: 0, offset: Math.min(1, b + 0.0001)}}, {{opacity: 0, offset: 1}}].filter((k, j, arr) => !j || k.offset >= arr[j - 1].offset),
            {{duration: vuelta, iterations: Math.ceil(T / vuelta), fill: 'both'}}); }});
const subs = document.getElementById('subs');
D.cortes.forEach(([ini, fin, ws]) => {{
  const c = document.createElement('div'); c.className = 'corte';
  ws.forEach(([p, a, b], i) => {{ const s = document.createElement('span'); s.textContent = p + (i < ws.length - 1 ? ' ' : '');
    c.appendChild(s); s.animate(ventana(a, fin, {{color: tinta}}, {{color: ac}}), {{duration: T, fill: 'both'}}); }});
  subs.appendChild(c);
  c.animate(ventana(ini, fin, {{opacity: 0, transform: 'scale(.92)'}}, {{opacity: 1, transform: 'scale(1)'}}), {{duration: T, fill: 'both'}});
}});
</script></body></html>"""


def grabar(b, html, w, h, dur, destino, audio, escala=1):
    f = destino.with_suffix(".html")
    f.write_text(html, encoding="utf-8")
    pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=escala)
    pg.goto(f.as_uri())
    pg.evaluate(AJUSTE)
    pg.wait_for_load_state("networkidle")
    pg.evaluate("() => document.getAnimations().forEach(a => a.pause())")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", str(audio),
                           "-c:v", "libx264", "-threads", "4", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                           "-movflags", "+faststart", str(destino)], stdin=subprocess.PIPE)
    for n in range(int(dur * FPS)):
        pg.evaluate(f"() => document.getAnimations().forEach(a => a.currentTime = {n * 1000 / FPS})")
        ff.stdin.write(pg.screenshot(type="jpeg", quality=90, timeout=180000))
    ff.stdin.close()
    ff.wait()
    pg.close()
    f.unlink()


# ---------- tiempos del clip ----------
def unidades(lineas):
    """Las mismas unidades que arma voz_qwen.py: una frase por línea del guion, unidas si la misma voz sigue (hasta 40 palabras)."""
    fr = [(v, f.strip()) for v, t in lineas for f in re.split(r"(?<=[.?!])\s+", t) if f.strip()]
    u = []
    for v, f in fr:
        if u and u[-1][0] == v and len(u[-1][1].split()) + len(f.split()) <= 40:
            u[-1] = (v, u[-1][1] + " " + f)
        else:
            u.append((v, f))
    return u


def trozos(pal, cortes_en=()):
    """[(palabra, ini, fin)] -> subtítulos de hasta 4 palabras; corta también donde cambia quien habla o hay punto."""
    cortes, g = [], []
    for i, w in enumerate(pal):
        g.append(w)
        if len(g) == 4 or i + 1 in cortes_en or w[0][-1] in ".?!" or i == len(pal) - 1:
            sig = pal[i + 1][1] if i + 1 < len(pal) else g[-1][2] + 400
            cortes.append((g[0][1], min(sig, g[-1][2] + 700), [list(x) for x in g]))
            g = []
    return cortes


def tiempos(mid, entra, pausa=0.28):
    d = SAL / mid / "voz"
    js = d / "clip.json"
    if js.exists():  # tiempos reales de Whisper, alineados al guion (palabras.py)
        pal = [(p, a + int(entra * 1000), b + int(entra * 1000)) for p, a, b in json.loads(js.read_text(encoding="utf-8"))]
        turnos, cambios, i = [], [], 0
        for v, texto in CLIPS[mid][1]:
            n = len(texto.split())
            turnos.append((v, pal[i][1], pal[i + n - 1][2]))
            i += n
            cambios.append(i)
        return trozos(pal, set(cambios)), turnos
    u = unidades(CLIPS[mid][1])
    tomas = sorted((d / "clip_frases").glob("*.wav"))
    assert len(tomas) == len(u), (mid, len(tomas), len(u))
    t = entra
    cortes, turnos = [], []
    for (v, texto), w in zip(u, tomas):
        dur = leer_wav(w)
        ps = texto.split()
        pesos = [len(re.sub(r"\W", "", p)) + 2 for p in ps]
        total = sum(pesos)
        a = t + 0.06
        util = dur - 0.2
        marcas = []
        for p, q in zip(ps, pesos):
            b = a + util * q / total
            marcas.append((p, round(a * 1000), round(b * 1000)))
            a = b
        for k in range(0, len(marcas), 4):  # trozos de hasta 4 palabras
            g = marcas[k:k + 4]
            fin = marcas[k + 4][1] if k + 4 < len(marcas) else round((t + dur) * 1000)
            cortes.append((g[0][1], fin, [list(x) for x in g]))
        turnos.append((v, round(t * 1000), round((t + dur) * 1000)))
        t += dur + pausa
    return cortes, turnos


def main(que, sel):
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge")
        for m in MARCAS:
            mid = m["id"]
            if sel and mid not in sel:
                continue
            r = roles(m)
            d = SAL / mid
            if que in ("cuna", "todo"):
                dest = d / "cuna.wav"
                dur = mezcla(d / "voz" / "cuna.wav", mid, dest)
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(dest), "-c:a", "libmp3lame", "-b:a", "192k", str(d / "cuna.mp3")], check=True)
                f = d / "_tarjeta.html"
                f.write_text(tarjeta_cuna(m, r), encoding="utf-8")
                pg = b.new_page(viewport={"width": 720, "height": 720})
                pg.goto(f.as_uri())
                pg.evaluate(AJUSTE)
                pg.wait_for_timeout(200)
                pg.screenshot(path=str(d / "_tarjeta.png"))
                pg.close()
                f.unlink()
                ac = legible(r["acento"], r["oscuro"], r, 4.5).lstrip("#")
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", str(d / "_tarjeta.png"), "-i", str(dest),
                                "-filter_complex", f"[1:a]showwaves=s=620x170:mode=cline:rate={FPS}:colors=0x{ac}:scale=sqrt:draw=full[w];[0:v][w]overlay=50:470:shortest=1,format=yuv420p[v]",
                                "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "22", "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
                                "-movflags", "+faststart", "-shortest", str(d / "cuna.mp4")], check=True)
                (d / "_tarjeta.png").unlink()
                print("cuna", mid, round(dur, 1), "s", lufs(dest), "LUFS", flush=True)
            if que == "reel-viejo" and (d / "cuna.wav").exists() and (d / "voz" / "cuna.json").exists():  # reemplazado por reel4k.py
                pal = [(p_, a_ + 1000, b_ + 1000) for p_, a_, b_ in json.loads((d / "voz" / "cuna.json").read_text(encoding="utf-8"))]  # la voz entra al segundo 1
                T = leer_wav(d / "cuna.wav")
                from productos import PRODUCTOS
                grabar(b, reel_html(m, r, PRODUCTOS[mid], T, pal), 720, 1280, T, d / "reel-9x16.mp4", d / "cuna.wav", escala=1.5)
                print("reel", mid, round(T, 1), "s", flush=True)
            if que in ("clip", "todo"):
                entra = 0.7
                audio = d / "_clip.wav"
                dur = mezcla(d / "voz" / "clip.wav", mid, audio, entra=entra, cola=1.2, nivel_musica=0.22)
                cortes, turnos = tiempos(mid, entra)
                grabar(b, clip_html(m, r, CLIPS[mid][0], cortes, None, turnos, dur), 720, 1280, dur, d / "clip-9x16.mp4", audio)
                audio.unlink()
                print("clip", mid, round(dur, 1), "s", flush=True)
        b.close()
    if que in ("reel", "todo"):  # los reels van al final: 4K a 60 fps, lo más lento (receta de estudio-cardboard)
        import reel4k
        reel4k.main(sel)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0] if a and a[0] in ("cuna", "reel", "reel-viejo", "clip", "todo") else "todo", [x for x in a if x not in ("cuna", "reel", "reel-viejo", "clip", "todo")])
