"""Baja muebles CC0 de Poly Haven (glTF, texturas 1k) a assets/muebles/{id}/ para el interior de las casas."""
import json
import sys
import urllib.request
from pathlib import Path

IDS = ["sofa_03", "modern_arm_chair_01", "modern_coffee_table_01", "dining_table", "dining_chair_02", "modern_wooden_cabinet",
       "side_table_01", "bar_chair_round_01", "old_bed_frame", "painted_wooden_nightstand", "potted_plant_01", "potted_plant_04",
       "throw_pillows_01", "Television_01", "modern_ceiling_lamp_01", "hanging_picture_frame_02", "ceramic_vase_03"]
DEST = Path(__file__).resolve().parent / "assets" / "muebles"
UA = {"User-Agent": "estudio-demo/1.0"}


def bajar(url, ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if not ruta.exists():
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
            ruta.write_bytes(r.read())


for i in (sys.argv[1:] or IDS):
    info = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{i}", headers=UA), timeout=60))
    g = info["gltf"]["1k"]["gltf"]
    bajar(g["url"], DEST / i / f"{i}.gltf")
    for rel, f in g.get("include", {}).items():
        bajar(f["url"], DEST / i / rel)
    print("ok", i, flush=True)
