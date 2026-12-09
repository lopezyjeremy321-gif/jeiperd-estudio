#!/bin/bash
# Recorridos amueblados de las 10 casas (EEVEE en la GPU, 1280x720, 12 s a 30 fps).
# Comparte la PC con las otras sesiones (D:/ClaudeBrain/cola-render/LEEME.md): toma el candado de la GPU
# solo cuando está libre, la GPU tiene sitio y quedan 3 GB de RAM; lo suelta después de cada casa.
# Retoma donde quedó (Blender no pisa fotogramas hechos). Da varias vueltas hasta que estén las 10.
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd "$(dirname "$0")"
SAL=../salida
LOG=$SAL/_recorridos.log
COLA=/d/ClaudeBrain/cola-render
SEG=12; FPS=30; N=$((SEG * FPS))
export SEG RES=1280x720
CASAS="cacao-samana grano-alto marea dental-brisa el-tornillo larimar-azul ritmo-gym bloque-uno flor-de-bayahibe saona-tours"
ram() { powershell -NoProfile -c "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d ' \r'; }
vram() { nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1 | tr -d ' \r'; }
tomar() {
  [ "$(ram)" -gt 3000 ] && [ "$(vram)" -lt 2200 ] || return 1
  mkdir "$COLA/gpu.lock" 2>/dev/null || return 1
  echo "jeiperd-estudio recorridos de casas ($1), $(date '+%F %H:%M')" > "$COLA/gpu.lock/quien.txt"
  echo "$(date '+%F %H:%M') TOMA jeiperd-estudio ($1)" >> "$COLA/registro.log"
}
soltar() {
  grep -q jeiperd-estudio "$COLA/gpu.lock/quien.txt" 2>/dev/null || return 0  # solo suelta el candado propio
  rm -rf "$COLA/gpu.lock"
  echo "$(date '+%F %H:%M') SUELTA jeiperd-estudio" >> "$COLA/registro.log"
}
trap soltar EXIT
echo "inicio $(date '+%F %H:%M')" >> "$LOG"
for vuelta in 1 2 3; do
  for id in $CASAS; do
    [ -f "$SAL/$id/recorrido.mp4" ] && continue
    until tomar "$id"; do sleep 120; done
    echo "$(date '+%H:%M') renderizo $id (vuelta $vuelta)" >> "$LOG"
    "$B" -b --factory-startup -P casas_blender.py -- recorrido "$id" 2>&1 | grep -E "LISTO|Error|Traceback" >> "$LOG"
    soltar
    n=$(find "$SAL/$id/recorrido_frames" -name "f*.jpg" -size +0 2>/dev/null | wc -l)
    if [ "$n" -ge "$N" ]; then
      ffmpeg -y -loglevel error -threads 4 -framerate $FPS -i "$SAL/$id/recorrido_frames/f%04d.jpg" -frames:v $N \
        -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p -an -movflags +faststart "$SAL/$id/recorrido.mp4" \
        && echo "$(date '+%H:%M') listo $id" >> "$LOG"
    else
      echo "$(date '+%H:%M') $id quedó con $n de $N fotogramas; se retoma" >> "$LOG"
    fi
  done
done
echo "FIN $(date '+%F %H:%M')" >> "$LOG"
