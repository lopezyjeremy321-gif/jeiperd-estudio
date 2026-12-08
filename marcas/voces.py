"""Voces de las cuñas y los clips con la herramienta estándar de ClaudeBrain (apps/python-qwen/herramientas/voz_qwen.py):
Qwen3-TTS local, por párrafos de hasta 40 palabras, cada frase verificada con Whisper (recorta silencios y repite tomas malas).
Voz A = locutora OpenSLR mujer_cof_07508 (CC BY-SA 4.0); voz B = locutor documental diseñado con Qwen (voz sintética propia).
Salida: salida/{id}/voz/cuna.wav y clip.wav (+ carpetas *_frases con una toma por frase, para saber quién habla y cuándo).
Uso: python voces.py [cunas|clips|todo] [id ...]   (cualquier Python: llama al de python-qwen)"""
import json
import re
import subprocess
import sys
from pathlib import Path

from guiones import CLIPS, CUNAS

AQUI = Path(__file__).resolve().parent
SAL = AQUI / "salida"
PY = r"D:\ClaudeBrain\apps\python-qwen\Scripts\python.exe"
TOOL = r"D:\ClaudeBrain\apps\python-qwen\herramientas\voz_qwen.py"
REFS = Path(r"D:\ClaudeBrain\recursos\voces-referencia")
VOCES = {
    "a": {"ref": str(REFS / "finas" / "mujer_cof_07508.wav"), "ref_texto": (REFS / "finas" / "mujer_cof_07508.txt").read_text(encoding="utf-8").strip()},
    "b": {"ref": str(REFS / "qwen" / "locutor_documental_hombre.wav"), "ref_texto": (REFS / "qwen" / "locutor_documental_hombre.txt").read_text(encoding="utf-8").strip()},
}


def frases(texto):
    return [f.strip() for f in re.split(r"(?<=[.?!])\s+", texto) if f.strip()]


def hablar(lineas, destino, pausa):
    """lineas: [(voz, texto)]; una frase por línea del guion."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    guion = destino.with_suffix(".txt")
    guion.write_text("\n".join(f"[{v.lower()}] {f}" for v, t in lineas for f in frases(t)) + "\n", encoding="utf-8")
    voces = destino.parent / "voces.json"
    voces.write_text(json.dumps(VOCES, ensure_ascii=False, indent=1), encoding="utf-8")
    if destino.exists():  # ya hecha
        return
    for intento in range(3):  # la GPU la comparten otros renders: a veces el proceso se cae sin traza
        r = subprocess.run([PY, "-X", "utf8", TOOL, str(guion), str(destino), "--voces", str(voces), "--verificar", "--parrafo", "40", "--pausa", str(pausa)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 0 and destino.exists():
            break
        print("reintento", destino, intento + 1, flush=True)
    for l in r.stdout.splitlines():
        if "REVISAR" in l or "verificación" in l or "frases," in l:
            print(destino.parent.parent.name, destino.name, l.strip(), flush=True)
    if r.returncode:
        print(r.stderr[-1500:])
        print(f"FALLÓ la voz de {destino}", flush=True)


def main():
    args = sys.argv[1:]
    modo = args[0] if args and args[0] in ("cunas", "clips", "todo") else "todo"
    sel = [a for a in args if a not in ("cunas", "clips", "todo")]
    for mid in CUNAS:
        if sel and mid not in sel:
            continue
        d = SAL / mid / "voz"
        if modo in ("cunas", "todo"):
            hablar([CUNAS[mid]], d / "cuna.wav", 0.3)
        if modo in ("clips", "todo"):
            hablar(CLIPS[mid][1], d / "clip.wav", 0.28)


if __name__ == "__main__":
    main()
