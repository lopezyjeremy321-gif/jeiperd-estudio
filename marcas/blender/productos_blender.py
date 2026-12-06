"""Producto 3D de cada marca de demostración, en Blender por código, con su etiqueta, y sus renders:
  foto    -> foto de ambiente 4:5 (mesa de madera de MaterialCraft, pared del color de la marca, luz de HDRI de Poly Haven)
  blanco  -> foto de catálogo 1:1 en fondo blanco
  giro    -> 48 fotogramas de un giro de 360° (luego FFmpeg los une) y el GLB para el visor de la web
Cycles en CPU con quitarruido: la GPU de 4 GB suele estar ocupada por otros renders.
Uso: blender -b --factory-startup -P productos_blender.py -- MODO [id ...]"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

AQUI = Path(__file__).resolve().parent
MARCAS_DIR = AQUI.parent
sys.path.insert(0, str(MARCAS_DIR))
from marcas import MARCAS  # noqa: E402
from productos import PRODUCTOS  # noqa: E402

SAL = MARCAS_DIR / "salida"
ASSETS = AQUI / "assets"


def hexrgb(h, a=1.0):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)


def lum(h):
    r, g, b = hexrgb(h)[:3]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def roles(m):
    cols = [v for _, v in m["colores"]]
    oscuro, claro = min(cols, key=lum), max(cols, key=lum)
    resto = [c for c in cols if c not in (oscuro, claro)]
    import colorsys
    acento = max(resto, key=lambda h: colorsys.rgb_to_hls(*[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])[2])
    otro = [c for c in resto if c != acento]
    return {"oscuro": oscuro, "claro": claro, "acento": acento, "extra": otro[0] if otro else acento, "extra2": otro[-1] if otro else acento}


# ---------- materiales ----------
def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def mat_color(nombre, hexa, rough=0.45, metal=0.0, coat=0.0, trans=0.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    p = principled(m)
    p.inputs["Base Color"].default_value = hexrgb(hexa) if isinstance(hexa, str) else hexa
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Transmission Weight"].default_value = trans
    return m


def mat_imagen(nombre, ruta, rough=0.35, coat=0.3):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    p = principled(m)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(ruta))
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    p.inputs["Coat Weight"].default_value = coat
    return m


def mat_madera():
    m = bpy.data.materials.new("madera")
    m.use_nodes = True
    nt = m.node_tree
    p = principled(m)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapa = nt.nodes.new("ShaderNodeMapping")
    mapa.inputs["Scale"].default_value = (3, 3, 3)
    nt.links.new(coord.outputs["UV"], mapa.inputs["Vector"])
    d = ASSETS / "tablones"  # brown_planks_05 de Poly Haven (CC0)
    for archivo, entrada in (("brown_planks_05_diff.jpg", "Base Color"), ("brown_planks_05_rough.jpg", "Roughness")):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(d / archivo))
        if entrada != "Base Color":
            t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mapa.outputs["Vector"], t.inputs["Vector"])
        nt.links.new(t.outputs["Color"], p.inputs[entrada])
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = bpy.data.images.load(str(d / "brown_planks_05_nor.jpg"))
    tn.image.colorspace_settings.name = "Non-Color"
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.6
    nt.links.new(mapa.outputs["Vector"], tn.inputs["Vector"])
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    return m


# ---------- geometría ----------
def objeto(nombre, malla, mat, padre=None, suave=True):
    ob = bpy.data.objects.new(nombre, malla)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    if suave:
        for f in ob.data.polygons:
            f.use_smooth = True
    if padre:
        ob.parent = padre
    return ob


def torno(nombre, perfil, mat, padre, seg=96, tapas=True):
    """Sólido de revolución desde un perfil [(radio, z), ...] de abajo arriba."""
    bm = bmesh.new()
    anillos = []
    for r, z in perfil:
        anillos.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for a, b in zip(anillos, anillos[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    if tapas:
        bm.faces.new(list(reversed(anillos[0])))
        bm.faces.new(anillos[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    return objeto(nombre, me, mat, padre)


def centro_panel(p):
    """Centro del primer panel de la etiqueta, con el mismo reparto que etiquetas.py."""
    ancho = 2 * math.pi * p["r"] / p["banda"]  # ancho / alto de la etiqueta
    if p["forma"] in ("lata", "termo", "botella") and min(4.0, ancho) > 1.4:
        n = 2 if ancho < 3 else 3
        return (1 - 0.1 * n) / n / 2
    if p["forma"] == "frasco":
        return 1 / 6
    return 0.5


def banda(nombre, r, z0, z1, mat, padre, seg=128, u0=0.5):
    """Etiqueta envolvente: cilindro abierto con UV u = ángulo, v = altura. El punto u0 (centro del primer panel) mira a la cámara (-Y)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    abajo, arriba = [], []
    for i in range(seg + 1):
        a = -math.pi / 2 + 2 * math.pi * (i / seg - u0)
        x, y = r * math.cos(a), r * math.sin(a)
        abajo.append(bm.verts.new((x, y, z0)))
        arriba.append(bm.verts.new((x, y, z1)))
    for i in range(seg):
        f = bm.faces.new((abajo[i], abajo[i + 1], arriba[i + 1], arriba[i]))
        for lp, (u, v) in zip(f.loops, ((i / seg, 0), ((i + 1) / seg, 0), ((i + 1) / seg, 1), (i / seg, 1))):
            lp[uv].uv = (u, v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    return objeto(nombre, me, mat, padre)


def caja(nombre, w, d, h, mat, padre, z=0.0, bisel=0.002, x=0.0, y=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + h / 2))
    ob = bpy.context.active_object
    ob.name = nombre
    ob.scale = (w, d, h)
    bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(mat)
    if bisel:
        mod = ob.modifiers.new("bisel", "BEVEL")
        mod.width = bisel
        mod.segments = 3
    ob.parent = padre
    return ob


def plano(nombre, w, h, mat, padre, loc, rot):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.name = nombre
    ob.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(mat)
    ob.parent = padre
    return ob


def construir(m, p, r):
    """Devuelve el objeto raíz (vacío) del producto, apoyado en z = 0 y centrado."""
    raiz = bpy.data.objects.new("producto", None)
    bpy.context.collection.objects.link(raiz)
    et = mat_imagen("etiqueta", SAL / m["id"] / "etiqueta.png")
    f = p["forma"]
    if f in ("botella", "termo", "lata", "frasco"):
        R, H, B = p["r"], p["h"], p["banda"]
        if f == "botella":
            cuerpo_h = H * 0.68
            perfil = [(0.0, 0), (R * 0.92, 0), (R, 0.006), (R, cuerpo_h), (R * 0.9, cuerpo_h + H * 0.06), (R * 0.45, cuerpo_h + H * 0.15), (R * 0.36, cuerpo_h + H * 0.2),
                      (R * 0.36, H * 0.9)]
            cuerpo = mat_color("vidrio", r["oscuro"] if m["id"] == "marea" else r["oscuro"], rough=0.12, coat=1.0)
            torno("cuerpo", perfil, cuerpo, raiz)
            torno("tapa", [(R * 0.4, H * 0.88), (R * 0.4, H), (0.0, H)], mat_color("tapa", r["acento"], rough=0.35), raiz)
            z0 = (cuerpo_h - B) / 2 + 0.004
        elif f == "termo":
            perfil = [(0.0, 0), (R * 0.95, 0), (R, 0.004), (R, H * 0.8), (R * 0.92, H * 0.84), (R * 0.92, H * 0.86)]
            torno("cuerpo", perfil, mat_color("acero", r["oscuro"], rough=0.28, metal=0.6), raiz)
            torno("tapa", [(R * 0.94, H * 0.86), (R * 0.96, H * 0.98), (R * 0.85, H), (0.0, H)], mat_color("tapa", r["acento"], rough=0.4), raiz)
            z0 = H * 0.12
        elif f == "lata":
            perfil = [(0.0, 0.003), (R * 0.97, 0), (R * 1.02, 0.008), (R, 0.012), (R, H - 0.012), (R * 1.02, H - 0.006), (R * 0.97, H), (0.0, H - 0.003)]
            torno("cuerpo", perfil, mat_color("metal", (0.75, 0.75, 0.76, 1), rough=0.25, metal=1.0), raiz)
            bpy.ops.mesh.primitive_torus_add(major_radius=R * 0.95, minor_radius=0.0025, location=(0, 0, H + 0.002), rotation=(math.pi / 2, 0, 0))
            asa = bpy.context.active_object
            asa.data.materials.append(mat_color("asa", (0.6, 0.6, 0.62, 1), rough=0.3, metal=1.0))
            asa.scale = (1, 0.55, 1)
            asa.parent = raiz
            z0 = (H - B) / 2
        else:  # frasco
            perfil = [(0.0, 0), (R * 0.95, 0), (R, 0.005), (R, H * 0.78), (R * 0.9, H * 0.8)]
            torno("cuerpo", perfil, mat_color("vidrio", r["claro"], rough=0.15, coat=1.0), raiz)
            torno("tapa", [(R * 1.02, H * 0.76), (R * 1.03, H * 1.0), (R * 0.98, H * 1.04), (0.0, H * 1.04)], mat_color("tapa", r["acento"], rough=0.3, metal=0.4), raiz)
            z0 = 0.006
        banda("etiqueta", R * 1.004, z0, z0 + B, et, raiz, u0=centro_panel(p))
    elif f in ("caja", "barra", "bolsa"):
        w, h, d = p["w"], p["h"], p["d"]
        fondo = mat_color("carton", r["claro"], rough=0.55, coat=0.2)
        if f == "bolsa":
            ob = caja("cuerpo", w, d, h * 1.18, mat_color("bolsa", r["oscuro"], rough=0.45, coat=0.4), raiz, bisel=0.006)
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            for v in bm.verts:
                if v.co.z > h * 1.18 - 0.001:
                    v.co.y *= 0.08
                    v.co.x *= 1.02
            bm.to_mesh(ob.data)
            bm.free()
            # la cara frontal se inclina al cerrar arriba: la etiqueta solo cubre la parte recta
            caja("sello", w * 1.02, 0.006, 0.02, mat_color("sello", r["acento"], rough=0.4), raiz, z=h * 1.18 - 0.02)
        else:
            caja("cuerpo", w, d, h, fondo, raiz, bisel=0.0015 if f == "barra" else 0.002)
        plano("etiqueta", w * 0.995, h * (0.82 if f == "bolsa" else 0.995), et, raiz, (0, -d / 2 - 0.0006, h * (0.43 if f == "bolsa" else 0.5)), (math.pi / 2, 0, 0))
    elif f == "estuche":
        w, h, d = p["w"], p["h"], p["d"]
        caja("cuerpo", w, d, h * 0.62, mat_color("estuche", r["oscuro"], rough=0.6), raiz, bisel=0.003)
        caja("tapa", w * 1.01, d * 1.01, h * 0.4, mat_color("tapa", r["claro"], rough=0.5, coat=0.3), raiz, z=h * 0.6, bisel=0.003)
        plano("etiqueta", w * 0.9, d * 0.9, et, raiz, (0, 0, h + 0.0006), (0, 0, 0))
        piedra = mat_color("larimar", (0.35, 0.72, 0.9, 1), rough=0.08, trans=0.35, coat=1.0)
        plata = mat_color("plata", (0.92, 0.92, 0.94, 1), rough=0.15, metal=1.0)
        for i, x in enumerate((-0.022, 0.022)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.011, location=(x, -d / 2 - 0.03, 0.009))
            g = bpy.context.active_object
            g.scale = (1, 0.6, 1.4)
            g.rotation_euler = (math.radians(70), 0, math.radians(-15 + 30 * i))
            g.data.materials.append(piedra)
            bpy.ops.object.shade_smooth()
            g.parent = raiz
            bpy.ops.mesh.primitive_torus_add(major_radius=0.004, minor_radius=0.0009, location=(x, -d / 2 - 0.03 + 0.012, 0.004))
            a = bpy.context.active_object
            a.data.materials.append(plata)
            a.parent = raiz
    else:  # maqueta de casa
        w, hb, d = p["w"], p["h"], p["d"]
        caja("base", w, d, hb, mat_color("base", r["oscuro"], rough=0.5), raiz, bisel=0.002)
        plano("etiqueta", w * 0.995, hb * 0.99, et, raiz, (0, -d / 2 - 0.0006, hb / 2), (math.pi / 2, 0, 0))
        caja("cesped", w * 0.96, d * 0.96, 0.003, mat_color("cesped", r["extra"], rough=0.9), raiz, z=hb, bisel=0)
        pared = mat_color("pared", r["claro"], rough=0.7)
        acento = mat_color("acento", r["acento"], rough=0.6)
        vidrio = mat_color("vidrio", (0.02, 0.04, 0.05, 1), rough=0.05, coat=1.0)
        z = hb + 0.003
        caja("planta1", 0.12, 0.08, 0.035, pared, raiz, z=z, x=-0.025, bisel=0.0008)
        caja("planta2", 0.08, 0.07, 0.032, pared, raiz, z=z + 0.035, x=-0.04, y=0.005, bisel=0.0008)
        caja("losa1", 0.13, 0.09, 0.004, acento, raiz, z=z + 0.035, x=-0.025, bisel=0.0005)
        caja("losa2", 0.09, 0.08, 0.004, acento, raiz, z=z + 0.067, x=-0.04, y=0.005, bisel=0.0005)
        caja("ventanal", 0.07, 0.002, 0.024, vidrio, raiz, z=z + 0.004, x=-0.01, y=-0.041, bisel=0)
        caja("ventana2", 0.05, 0.002, 0.02, vidrio, raiz, z=z + 0.044, x=-0.045, y=-0.0305, bisel=0)
        caja("piscina", 0.07, 0.045, 0.002, mat_color("agua", (0.1, 0.55, 0.7, 1), rough=0.05, coat=1.0), raiz, z=z, x=0.075, y=-0.035, bisel=0)
        hoja = mat_color("arbol", r["extra"], rough=0.8)
        for (x, y, s) in ((0.1, 0.05, 0.016), (0.075, 0.065, 0.012), (-0.1, -0.06, 0.013)):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=s, location=(x, y, z + s * 1.4))
            t = bpy.context.active_object
            t.data.materials.append(hoja)
            bpy.ops.object.shade_smooth()
            t.parent = raiz
    return raiz


def medidas(raiz):
    pts = []
    for ob in raiz.children_recursive:
        if ob.type == "MESH":
            pts += [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


# ---------- escena ----------
def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mundo(hdri, fuerza=1.0, rot=0.0):
    w = bpy.data.worlds.new("mundo")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(ASSETS / hdri))
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapa = nt.nodes.new("ShaderNodeMapping")
    mapa.inputs["Rotation"].default_value = (0, 0, rot)
    nt.links.new(coord.outputs["Generated"], mapa.inputs["Vector"])
    nt.links.new(mapa.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = fuerza


def luz_area(nombre, loc, energia, tam, color=(1, 1, 1), mira=(0, 0, 0.08)):
    l = bpy.data.lights.new(nombre, "AREA")
    l.energy = energia
    l.size = tam
    l.color = color
    ob = bpy.data.objects.new(nombre, l)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    d = Vector(mira) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def camara(objetivo, dist, alto, lente=70, angulo=0.0, dof=None):
    c = bpy.data.cameras.new("cam")
    c.lens = lente
    ob = bpy.data.objects.new("cam", c)
    bpy.context.collection.objects.link(ob)
    ob.location = (dist * math.sin(angulo), -dist * math.cos(angulo), alto)
    d = Vector(objetivo) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = ob
    if dof:
        c.dof.use_dof = True
        c.dof.focus_distance = d.length
        c.dof.aperture_fstop = dof
    return ob


def render_cfg(w, h, muestras):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = muestras
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.render.resolution_x, s.render.resolution_y = w, h
    import os
    s.render.resolution_percentage = int(os.environ.get("PRUEBA", "100"))
    if os.environ.get("PRUEBA"):
        s.cycles.samples = 16
    s.render.film_transparent = False
    s.render.threads_mode = "FIXED"
    s.render.threads = 8  # deja núcleos libres para los otros renders de la PC
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Punchy"  # AgX cuida las luces altas; Punchy devuelve la saturación de la marca
    s.render.image_settings.file_format = "PNG"


def encuadre(raiz, aspecto, lente, margen=1.7, elev=0.32):
    mn, mx = medidas(raiz)
    alto, ancho = mx.z - mn.z, max(mx.x - mn.x, mx.y - mn.y)
    fov_v = 2 * math.atan(18 / lente)  # sensor de 36 mm: en vertical cuenta el lado menor según el aspecto
    if aspecto >= 1:
        fov_v = 2 * math.atan(18 / aspecto / lente) if False else 2 * math.atan((36 / aspecto) / 2 / lente)
        fov_h = 2 * math.atan(18 / lente)
    else:
        fov_h = 2 * math.atan(18 * aspecto / lente)
        fov_v = 2 * math.atan(18 / lente)
    dist = max(alto * margen / 2 / math.tan(fov_v / 2), ancho * margen / 2 / math.tan(fov_h / 2))
    centro = (0, 0, mn.z + alto * 0.48)
    return dist, centro, alto


def escena_foto(m, p, r):
    limpiar()
    mundo("photo_studio_loft_hall_2k.hdr", 0.35, rot=1.2)
    raiz = construir(m, p, r)
    unico = p["forma"] in ("maqueta", "estuche")
    if not unico:  # un segundo producto detrás, girado, como en una foto de tienda
        mn, mx = medidas(raiz)
        segundo = construir(m, p, r)
        segundo.location = (-(mx.x - mn.x) * 0.9, (mx.y - mn.y) * 1.2 + 0.03, 0)
        segundo.rotation_euler = (0, 0, math.radians(28))
    bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0.3, 0))
    mesa = bpy.context.active_object
    mesa.data.materials.append(mat_madera())
    bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0.55, 1.2), rotation=(math.pi / 2, 0, 0))
    pared = bpy.context.active_object
    pared.data.materials.append(mat_color("pared", r["extra"] if lum(r["extra"]) > 0.03 else r["acento"], rough=0.9))
    luz_area("clave", (-0.45, -0.35, 0.45), 9, 0.5, (1, 0.9, 0.8))
    luz_area("contra", (0.4, 0.35, 0.4), 7, 0.4, (0.85, 0.92, 1))
    render_cfg(1080, 1350, 96)
    dist, centro, alto = encuadre(raiz, 0.8, 70, margen=1.45 if unico else 1.9)
    camara((centro[0] - 0.02, centro[1] + 0.02, centro[2]), dist, centro[2] + dist * (0.5 if unico else 0.28), 70, angulo=math.radians(14), dof=2.8 if alto > 0.15 else 5.6)
    bpy.context.scene.render.filepath = str(SAL / m["id"] / "foto-escena.png")
    bpy.ops.render.render(write_still=True)


def fondo_blanco():
    """Ciclorama blanco: suelo que sube en curva hasta la pared."""
    bm = bmesh.new()
    perfil = [(y, 0.0) for y in (-1.5, -0.5, 0.0, 0.2)] + [(0.2 + 0.25 * math.sin(a), 0.25 - 0.25 * math.cos(a)) for a in [i * math.pi / 2 / 8 for i in range(1, 9)]] + [(0.45, 1.5)]
    filas = [[bm.verts.new((x, y, z)) for x in (-2, 2)] for y, z in perfil]
    for a, b in zip(filas, filas[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    me = bpy.data.meshes.new("ciclorama")
    bm.to_mesh(me)
    bm.free()
    objeto("ciclorama", me, mat_color("blanco", (1, 1, 1, 1), rough=0.8))


def escena_blanco(m, p, r, giro=False):
    limpiar()
    mundo("photo_studio_loft_hall_2k.hdr", 0.25, rot=0.4)
    raiz = construir(m, p, r)
    fondo_blanco()
    bpy.context.scene.view_settings.exposure = 0.0
    luz_area("clave", (-0.5, -0.45, 0.6), 22, 0.8)
    luz_area("relleno", (0.55, -0.3, 0.3), 8, 0.8)
    luz_area("arriba", (0, 0.1, 0.9), 12, 0.6)
    lado = 540 if giro else 1080
    render_cfg(lado, lado, 20 if giro else 64)
    dist, centro, alto = encuadre(raiz, 1.0, 85, margen=1.45)
    camara(centro, dist, centro[2] + dist * 0.22, 85)
    d = SAL / m["id"]
    if not giro:
        bpy.context.scene.render.filepath = str(d / "foto-blanco.png")
        bpy.ops.render.render(write_still=True)
        return
    # GLB para el visor 3D de la web (con la etiqueta dentro)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in [raiz] + list(raiz.children_recursive):
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(d / "producto.glb"), use_selection=True, export_apply=True, export_format="GLB")
    (d / "giro").mkdir(exist_ok=True)
    n = 36
    for i in range(n):
        raiz.rotation_euler = (0, 0, 2 * math.pi * i / n)
        bpy.context.scene.render.filepath = str(d / "giro" / f"{i:03d}.png")
        bpy.ops.render.render(write_still=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    modo, sel = (args[0] if args else "foto"), args[1:]
    for m in MARCAS:
        if sel and m["id"] not in sel:
            continue
        p, r = PRODUCTOS[m["id"]], roles(m)
        if modo == "foto":
            escena_foto(m, p, r)
        elif modo == "blanco":
            escena_blanco(m, p, r)
        elif modo == "giro":
            escena_blanco(m, p, r, giro=True)
        print("LISTO", m["id"], modo, flush=True)


main()
