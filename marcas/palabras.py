"""Tiempos palabra por palabra de las voces (cuña y clip) con faster-whisper en CPU, alineados al texto del guion:
se muestran las palabras del guion (bien escritas) con los tiempos que oyó Whisper.
Salida: salida/{id}/voz/cuna.json y clip.json -> [[palabra, ini_ms, fin_ms], ...]
Uso: D:\\ClaudeBrain\\apps\\python-contenido\\Scripts\\python.exe palabras.py [id ...]"""
import difflib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from guiones import CLIPS, CUNAS  # noqa: E402


def norm(p):
    p = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in p if unicodedata.category(c) != "Mn"))


def alinear(texto, oidas):
    """oidas: [(palabra, ini, fin)] de Whisper. Devuelve las palabras del guion con tiempos; las que no casan se reparten entre vecinas."""
    guion = texto.split()
    a, b = [norm(p) for p in guion], [norm(p) for p, _, _ in oidas]
    t = [None] * len(guion)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            t[blk.a + k] = oidas[blk.b + k][1:]
    # rellena huecos interpolando entre la palabra anterior y la siguiente con tiempo
    i = 0
    while i < len(t):
        if t[i] is None:
            j = i
            while j < len(t) and t[j] is None:
                j += 1
            ini = t[i - 1][1] if i else (oidas[0][1] if oidas else 0)
            fin = t[j][0] if j < len(t) else (oidas[-1][2] if oidas else ini + 0.4 * (j - i))
            paso = max(0.05, (fin - ini) / (j - i))
            for k in range(i, j):
                t[k] = (ini + paso * (k - i), ini + paso * (k - i + 1))
            i = j
        i += 1
    return [[p, round(s * 1000), round(e * 1000)] for p, (s, e) in zip(guion, t)]


def main(sel):
    m = WhisperModel("small", device="cpu", compute_type="int8")
    for mid in CUNAS:
        if sel and mid not in sel:
            continue
        d = AQUI / "salida" / mid / "voz"
        for nombre, texto in (("cuna", CUNAS[mid][1]), ("clip", " ".join(t for _, t in CLIPS[mid][1]))):
            wav = d / f"{nombre}.wav"
            if not wav.exists():
                continue
            crudo = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
            segs, _ = m.transcribe(np.frombuffer(crudo, np.float32), language="es", word_timestamps=True, beam_size=5)
            oidas = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
            res = alinear(texto, oidas)
            (d / f"{nombre}.json").write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
            casan = sum(1 for p in texto.split() if norm(p) in {norm(o[0]) for o in oidas})
            print(mid, nombre, f"{casan}/{len(texto.split())} palabras oídas", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
