#!/bin/bash
# Recorridos amueblados de las 10 casas (EEVEE en la GPU), solo cuando la memoria está libre:
# espera a que la GPU tenga menos de 1,2 GB ocupados y queden más de 6 GB de RAM; revisa cada 5 minutos.
# Retoma donde quedó (Blender no pisa fotogramas hechos). Al terminar cada casa arma recorrido-1080.mp4 y recorrido.mp4 (720p, para la web).
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd "$(dirname "$0")"
SAL=../salida
LOG=$SAL/_recorridos.log
libre() {
  local gpu ram
  gpu=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1 | tr -d ' \r')
  ram=$(powershell -NoProfile -c "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d ' \r')
  [ -n "$gpu" ] && [ "$gpu" -lt 1200 ] && [ "$ram" -gt 6000 ]
}
echo "inicio $(date '+%F %H:%M')" >> "$LOG"
for id in cacao-samana grano-alto marea dental-brisa el-tornillo larimar-azul ritmo-gym bloque-uno flor-de-bayahibe saona-tours; do
  [ -f "$SAL/$id/recorrido.mp4" ] && continue
  until libre; do sleep 300; done
  echo "$(date '+%H:%M') renderizo $id" >> "$LOG"
  "$B" -b --factory-startup -P casas_blender.py -- recorrido "$id" 2>&1 | grep -E "LISTO|Error|Traceback" >> "$LOG"
  n=$(ls "$SAL/$id/recorrido_frames"/f*.jpg 2>/dev/null | wc -l)
  if [ "$n" -ge 450 ]; then
    ffmpeg -y -loglevel error -threads 4 -framerate 30 -i "$SAL/$id/recorrido_frames/f%04d.jpg" -c:v libx264 -preset slow -crf 20 \
      -pix_fmt yuv420p -movflags +faststart "$SAL/$id/recorrido-1080.mp4" &&
    ffmpeg -y -loglevel error -threads 4 -i "$SAL/$id/recorrido-1080.mp4" -vf scale=1280:-2 -c:v libx264 -preset slow -crf 25       -pix_fmt yuv420p -an -movflags +faststart "$SAL/$id/recorrido.mp4" && echo "$(date '+%H:%M') listo $id" >> "$LOG"
  else
    echo "$(date '+%H:%M') $id quedó con $n de 450 fotogramas; se retoma en la próxima vuelta" >> "$LOG"
  fi
done
echo "FIN $(date '+%F %H:%M')" >> "$LOG"
