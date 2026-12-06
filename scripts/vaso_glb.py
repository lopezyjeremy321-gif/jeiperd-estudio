"""Convierte el vaso 12 oz de la demo (OBJ + MTL) a web/3d/vaso-12oz.glb para el visor 3D.
Uso: blender -b --factory-startup -P scripts/vaso-12oz.glb.py"""
import bpy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=r"D:\ClaudeBrain\proyectos\artcraft-demo\12-solidcraft\vaso_12oz.obj", forward_axis="NEGATIVE_Z", up_axis="Y")
for o in bpy.context.scene.objects:
    if o.type == "MESH":
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        tris = sum(len(f.vertices) - 2 for f in o.data.polygons)
        if tris > 20000:  # el STL sale muy denso: se reduce para la web sin cambiar la forma
            m = o.modifiers.new("reducir", "DECIMATE"); m.ratio = 20000 / tris
            bpy.ops.object.modifier_apply(modifier=m.name)
        print("malla", o.name, tris, "->", sum(len(f.vertices) - 2 for f in o.data.polygons))
        bpy.ops.object.shade_smooth_by_angle()
# de pie: el eje más largo (la altura) pasa a Z y la tapa queda arriba
import math
from mathutils import Matrix, Vector
mallas = [o for o in bpy.context.scene.objects if o.type == "MESH"]
def caja():
    pts = [o.matrix_world @ Vector(c) for o in mallas for c in o.bound_box]
    return [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
eje = max(range(3), key=lambda i: caja()[i])
giro = {0: Matrix.Rotation(math.radians(90), 4, "Y"), 1: Matrix.Rotation(math.radians(-90), 4, "X"), 2: Matrix.Identity(4)}[eje]
for o in mallas:
    o.matrix_world = giro @ o.matrix_world
bpy.context.view_layer.update()
centro = lambda o: sum(((o.matrix_world @ Vector(c)).z for c in o.bound_box)) / 8
tapa = next(o for o in mallas if o.name.startswith("Tapa")); vaso = next(o for o in mallas if o.name.startswith("Vaso"))
if centro(tapa) < centro(vaso):
    for o in mallas:
        o.matrix_world = Matrix.Rotation(math.pi, 4, "X") @ o.matrix_world
print("eje alto", eje, "caja", caja())
bpy.ops.export_scene.gltf(filepath=str(ROOT / "web" / "3d" / "vaso-12oz.glb"), export_format="GLB", export_draco_mesh_compression_enable=False, export_yup=True)
