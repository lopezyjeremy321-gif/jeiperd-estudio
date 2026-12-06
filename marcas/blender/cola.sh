#!/bin/bash
# Cola de renders de los productos: fotos, catálogo en blanco y giro de 360°. Un modo a la vez para no ahogar la PC.
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd "$(dirname "$0")"
for modo in foto blanco giro; do
  "$B" -b --factory-startup -P productos_blender.py -- $modo "$@" 2>&1 | grep -E "LISTO|Error|Traceback"
done
echo FIN
