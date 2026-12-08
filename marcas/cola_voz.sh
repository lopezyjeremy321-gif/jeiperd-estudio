#!/bin/bash
# Cadena completa de voz: voces (Qwen3-TTS) -> tiempos por palabra (Whisper) -> cuñas, reels y clips. Retoma lo hecho.
cd "$(dirname "$0")"
export PLAYWRIGHT_BROWSERS_PATH=D:/ClaudeBrain/cache/ms-playwright
export CUDA_VISIBLE_DEVICES=""  # la GPU (4 GB) la ocupan otros renders: Qwen y Whisper van en CPU
echo "inicio $(date +%H:%M)"
python -X utf8 voces.py todo
/d/ClaudeBrain/apps/python-contenido/Scripts/python.exe -X utf8 palabras.py
/d/ClaudeBrain/proyectos/n02-accesibilidad-ecommerce/.venv/Scripts/python.exe -X utf8 voz_video.py todo
echo "FIN $(date +%H:%M)"
