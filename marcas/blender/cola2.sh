#!/bin/bash
# Segunda cola: rehace las fotos de las botellas (etiqueta de frente) y hace los giros 360° con un Blender por marca
# (un solo proceso para las 10 se quedó sin memoria con la PC cargada).
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd "$(dirname "$0")"
for modo in foto blanco; do
  "$B" -b --factory-startup -P productos_blender.py -- $modo marea ritmo-gym saona-tours el-tornillo 2>&1 | grep -E "LISTO|Error|Traceback"
done
for id in grano-alto marea dental-brisa el-tornillo cacao-samana larimar-azul ritmo-gym bloque-uno flor-de-bayahibe saona-tours; do
  "$B" -b --factory-startup -P productos_blender.py -- giro $id 2>&1 | grep -E "LISTO|Error|Traceback"
done
echo FIN
