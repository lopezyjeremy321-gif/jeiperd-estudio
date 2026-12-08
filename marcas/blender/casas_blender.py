"""Una casa caribeña distinta por marca de demostración, al atardecer, para la serie «casas 3D» de la web.
Paredes de repello con el color de la marca, tejas o zinc, galería, ventanas con luz cálida, palmas,
piscina en algunas y el mar detrás. Texturas e iluminación de Poly Haven (CC0).
Uso: blender -b --factory-startup -P casas_blender.py -- [id ...]      (PRUEBA=40 para vistas rápidas)"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import os
from mathutils import Vector

AQUI = Path(__file__).resolve().parent
# reutiliza los ayudantes de productos_blender.py (sin ejecutar su main)
_src = (AQUI / "productos_blender.py").read_text(encoding="utf-8").rsplit("\nmain()", 1)[0]
_ns = {"__file__": str(AQUI / "productos_blender.py"), "__name__": "productos"}
exec(compile(_src, "productos_blender.py", "exec"), _ns)
hexrgb, roles, principled, objeto, render_cfg, MARCAS, SAL, ASSETS = (_ns[k] for k in ("hexrgb", "roles", "principled", "objeto", "render_cfg", "MARCAS", "SAL", "ASSETS"))

# una variante por marca, en el orden de MARCAS
VARIANTES = [
    dict(pisos=1, W=13, D=8, techo="cuatro", tejado="tejas", piscina=True, palmas=3),
    dict(pisos=2, W=10, D=8, techo="dos", tejado="zinc", piscina=False, palmas=2),
    dict(pisos=1, W=11, D=7.5, techo="dos", tejado="tejas", piscina=False, palmas=2),
    dict(pisos=2, W=12, D=8.5, techo="cuatro", tejado="zinc", piscina=True, palmas=2),
    dict(pisos=1, W=12, D=8, techo="cuatro", tejado="zinc", piscina=False, palmas=3),
    dict(pisos=2, W=11, D=9, techo="cuatro", tejado="tejas", piscina=True, palmas=3),
    dict(pisos=1, W=14, D=8, techo="dos", tejado="zinc", piscina=True, palmas=2),
    dict(pisos=2, W=13, D=9, techo="dos", tejado="tejas", piscina=True, palmas=3),
    dict(pisos=1, W=10, D=7.5, techo="cuatro", tejado="tejas", piscina=False, palmas=2),
    dict(pisos=2, W=10.5, D=8, techo="cuatro", tejado="zinc", piscina=True, palmas=3),
]
PISO = 3.1   # altura de cada nivel
GAL = 2.6    # fondo de la galería


def lin(h):
    return hexrgb(h)[:3]


def mezcla(a, b, t):
    return tuple(x * (1 - t) + y * t for x, y in zip(a, b))


def lum3(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def sat3(c):
    return max(c) - min(c)


# ---------- materiales ----------
def mat_liso(nombre, color, rough=0.5, metal=0.0, emis=None, fuerza=0.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    p = principled(m)
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emis:
        p.inputs["Emission Color"].default_value = (*emis, 1)
        p.inputs["Emission Strength"].default_value = fuerza
    return m


def coords_caja(nt, escala):
    """Coordenadas de objeto (las mallas están en coordenadas del mundo) con proyección de caja."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (escala,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def imagen(nt, vec, ruta, color=True):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(ruta), check_existing=True)
    if not color:
        t.image.colorspace_settings.name = "Non-Color"
    t.projection = "BOX"
    t.projection_blend = 0.3
    nt.links.new(vec, t.inputs["Vector"])
    return t


def mat_textura(nombre, carpeta, prefijo, escala, tinte=None, fuerza_tinte=0.9, relieve=0.5):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    p = principled(m)
    d = ASSETS / carpeta
    vec = coords_caja(nt, escala)
    dif = imagen(nt, vec, d / f"{prefijo}_diff.jpg")
    if tinte:
        bc = nt.nodes.new("ShaderNodeBrightContrast")
        bc.inputs["Bright"].default_value = 0.25  # el repello es gris claro: se aclara para no apagar el color
        nt.links.new(dif.outputs["Color"], bc.inputs["Color"])
        tintado = nt.nodes.new("ShaderNodeMix")  # multiplica el tinte por la textura
        tintado.data_type = "RGBA"
        tintado.blend_type = "MULTIPLY"
        tintado.inputs[0].default_value = fuerza_tinte
        tintado.inputs[6].default_value = (*tinte, 1)   # A (color)
        nt.links.new(bc.outputs["Color"], tintado.inputs[7])  # B (color)
        nt.links.new(tintado.outputs[2], p.inputs["Base Color"])
    else:
        nt.links.new(dif.outputs["Color"], p.inputs["Base Color"])
    ru = imagen(nt, vec, d / f"{prefijo}_rough.jpg", color=False)
    nt.links.new(ru.outputs["Color"], p.inputs["Roughness"])
    no = imagen(nt, vec, d / f"{prefijo}_nor.jpg", color=False)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = relieve
    nt.links.new(no.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    return m


def mat_persiana(nombre, color):
    """Persiana de lamas: color liso con bandas en relieve."""
    m = mat_liso(nombre, color, rough=0.45)
    nt = m.node_tree
    p = principled(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 14.0
    nt.links.new(sep.outputs["Z"], mul.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    nt.links.new(mul.outputs[0], fr.inputs[0])
    bu = nt.nodes.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.6
    nt.links.new(fr.outputs[0], bu.inputs["Height"])
    nt.links.new(bu.outputs["Normal"], p.inputs["Normal"])
    return m


def mat_cesped():
    """Césped de Poly Haven (leafy_grass) con manchas grandes de color para que no se note la repetición."""
    m = mat_textura("cesped", "cesped", "leafy_grass", 0.4, relieve=0.9)
    nt = m.node_tree
    p = principled(m)
    enlace = next(l for l in nt.links if l.to_socket == p.inputs["Base Color"])
    dif = enlace.from_socket
    ru = nt.nodes.new("ShaderNodeTexNoise")
    ru.inputs["Scale"].default_value = 0.05
    ru.inputs["Detail"].default_value = 3
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.7, 1.05, 0.45, 1)
    ramp.color_ramp.elements[1].color = (0.95, 1.35, 0.6, 1)
    nt.links.new(ru.outputs["Fac"], ramp.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    nt.links.new(dif, mx.inputs[6])
    nt.links.new(ramp.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    return m


def mat_agua():
    m = bpy.data.materials.new("agua")
    m.use_nodes = True
    nt = m.node_tree
    p = principled(m)
    p.inputs["Base Color"].default_value = (0.04, 0.42, 0.48, 1)
    p.inputs["Roughness"].default_value = 0.03
    p.inputs["Transmission Weight"].default_value = 0.5
    p.inputs["IOR"].default_value = 1.33
    ola = nt.nodes.new("ShaderNodeTexNoise")
    ola.inputs["Scale"].default_value = 1.8
    bu = nt.nodes.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.08
    nt.links.new(ola.outputs["Fac"], bu.inputs["Height"])
    nt.links.new(bu.outputs["Normal"], p.inputs["Normal"])
    return m


def mat_hoja():
    """Hoja de palma: los folíolos salen de un recorte con transparencia sobre la tira de la hoja."""
    m = bpy.data.materials.new("hoja")
    m.use_nodes = True
    nt = m.node_tree
    p = principled(m)
    p.inputs["Base Color"].default_value = (0.05, 0.14, 0.03, 1)
    p.inputs["Roughness"].default_value = 0.55
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    uv = nt.nodes.new("ShaderNodeUVMap")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])
    centro = nt.nodes.new("ShaderNodeMath")
    centro.operation = "SUBTRACT"
    centro.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["X"], centro.inputs[0])
    absu = nt.nodes.new("ShaderNodeMath")
    absu.operation = "ABSOLUTE"
    nt.links.new(centro.outputs[0], absu.inputs[0])
    a = nt.nodes.new("ShaderNodeMath")
    a.operation = "MULTIPLY"
    a.inputs[1].default_value = 7.0
    nt.links.new(absu.outputs[0], a.inputs[0])
    b = nt.nodes.new("ShaderNodeMath")
    b.operation = "MULTIPLY_ADD"
    b.inputs[1].default_value = 30.0
    nt.links.new(sep.outputs["Y"], b.inputs[0])
    nt.links.new(a.outputs[0], b.inputs[2])
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    nt.links.new(b.outputs[0], fr.inputs[0])
    corte = nt.nodes.new("ShaderNodeMath")
    corte.operation = "GREATER_THAN"
    corte.inputs[1].default_value = 0.16
    nt.links.new(fr.outputs[0], corte.inputs[0])
    nervio = nt.nodes.new("ShaderNodeMath")  # el nervio central siempre se ve
    nervio.operation = "LESS_THAN"
    nervio.inputs[1].default_value = 0.035
    nt.links.new(absu.outputs[0], nervio.inputs[0])
    alfa = nt.nodes.new("ShaderNodeMath")
    alfa.operation = "MAXIMUM"
    nt.links.new(corte.outputs[0], alfa.inputs[0])
    nt.links.new(nervio.outputs[0], alfa.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(alfa.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(p.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def mat_tronco():
    m = mat_liso("tronco", (0.16, 0.11, 0.07), rough=0.85)
    nt = m.node_tree
    p = principled(m)
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "Z"
    w.inputs["Scale"].default_value = 9
    w.inputs["Distortion"].default_value = 2
    bu = nt.nodes.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.7
    nt.links.new(w.outputs["Fac"], bu.inputs["Height"])
    nt.links.new(bu.outputs["Normal"], p.inputs["Normal"])
    return m


# ---------- geometría ----------
def caja(nombre, c, s, mat):
    """Caja de centro c y tamaño s, con los vértices en coordenadas del mundo (para las texturas de caja)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((c[0] + v.co.x * s[0], c[1] + v.co.y * s[1], c[2] + v.co.z * s[2]))
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    return objeto(nombre, me, mat, suave=False)


def cilindro(nombre, c, r, h, mat, seg=24):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    for v in bm.verts:
        v.co += Vector(c) + Vector((0, 0, h / 2))
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    return objeto(nombre, me, mat)


def techo(tipo, W, D, z0, o, alto, mat, mat_pared):
    """Techo a cuatro aguas o a dos aguas, con alero o y grosor."""
    x, y = W / 2 + o, D / 2 + o
    bm = bmesh.new()
    b = [bm.verts.new(v) for v in ((-x, -y, z0), (x, -y, z0), (x, y, z0), (-x, y, z0))]
    if tipo == "cuatro":
        rx = max(0.0, x - y)
        r0, r1 = bm.verts.new((-rx, 0, z0 + alto)), bm.verts.new((rx, 0, z0 + alto))
        if rx > 0:
            bm.faces.new((b[0], b[1], r1, r0))
            bm.faces.new((b[2], b[3], r0, r1))
        else:
            bm.verts.remove(r1)
            r1 = r0
            bm.faces.new((b[0], b[1], r0))
            bm.faces.new((b[2], b[3], r0))
        bm.faces.new((b[1], b[2], r1))
        bm.faces.new((b[3], b[0], r0))
    else:
        r0, r1 = bm.verts.new((-x, 0, z0 + alto)), bm.verts.new((x, 0, z0 + alto))
        bm.faces.new((b[0], b[1], r1, r0))
        bm.faces.new((b[2], b[3], r0, r1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("techo")
    bm.to_mesh(me)
    bm.free()
    ob = objeto("techo", me, mat, suave=False)
    sol = ob.modifiers.new("grosor", "SOLIDIFY")
    sol.thickness = 0.14
    sol.offset = -1
    if tipo == "dos":  # los hastiales, en la pared
        for s in (-1, 1):
            bm = bmesh.new()
            xs = s * W / 2
            vs = [bm.verts.new(v) for v in ((xs, -D / 2, z0), (xs, D / 2, z0), (xs, 0, z0 + alto * (D / 2) / y))]
            bm.faces.new(vs)
            me = bpy.data.meshes.new("hastial")
            bm.to_mesh(me)
            bm.free()
            h = objeto("hastial", me, mat_pared, suave=False)
            h.modifiers.new("g", "SOLIDIFY").thickness = 0.2
    return ob


def ventana(c, normal, w, h, mats, persianas=True):
    """Ventana sobre la pared: vidrio con luz de dentro, marco y dos persianas abiertas. normal: 'y' (frente) o 'x' (lado)."""
    vidrio, marco, persiana = mats
    fx = normal == "y"
    def C(dx, dz, dn=0.0):
        return (c[0] + (dx if fx else -dn), c[1] + (-dn if fx else dx), c[2] + dz)
    def S(sw, sh, sd):
        return (sw, sd, sh) if fx else (sd, sw, sh)
    caja("vidrio", C(0, 0, 0.02), S(w, h, 0.04), vidrio)
    t = 0.09
    for dz in (-h / 2, h / 2):
        caja("marco", C(0, dz, 0.05), S(w + 2 * t, t, 0.1), marco)
    for dx in (-w / 2, w / 2):
        caja("marco", C(dx, 0, 0.05), S(t, h, 0.1), marco)
    caja("cruz", C(0, 0, 0.05), S(0.05, h, 0.06), marco)
    caja("alfeizar", C(0, -h / 2 - 0.08, 0.1), S(w + 0.35, 0.07, 0.2), marco)
    if persianas:
        for s in (-1, 1):
            caja("persiana", C(s * (w / 2 + t + w / 4 + 0.03), 0, 0.04), S(w / 2, h + 0.05, 0.05), persiana)


def palma(base, alto, inclin, giro, mats, n=11):
    tronco, hoja = mats
    cu = bpy.data.curves.new("tronco", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 4
    sp = cu.splines.new("POLY")
    pts = 10
    sp.points.add(pts - 1)
    dx, dy = math.cos(giro), math.sin(giro)
    for i in range(pts):
        t = i / (pts - 1)
        curva = inclin * alto * t ** 1.6
        sp.points[i].co = (base[0] + dx * curva, base[1] + dy * curva, base[2] + alto * t, 1)
        sp.points[i].radius = 0.2 - 0.08 * t
    ob = bpy.data.objects.new("tronco", cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(tronco)
    top = Vector((base[0] + dx * inclin * alto, base[1] + dy * inclin * alto, base[2] + alto))
    # copa: hojas en arco que caen
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    seg = 14
    for k in range(n):
        a = 2 * math.pi * k / n + 0.37 * math.sin(k * 2.3)
        L = 2.5 + 0.5 * math.sin(k * 1.7)
        sube = 0.5 + 0.35 * math.cos(k * 1.3)
        d = Vector((math.cos(a), math.sin(a), 0))
        lado = Vector((-math.sin(a), math.cos(a), 0))
        filas = []
        for j in range(seg + 1):
            t = j / seg
            eje = top + d * (L * t) + Vector((0, 0, sube * t * 2 - 1.9 * t * t))
            ancho = 0.55 * math.sin(math.pi * min(1, t * 1.15)) + 0.03
            filas.append([bm.verts.new(eje - lado * ancho + Vector((0, 0, -0.08 * ancho))),
                          bm.verts.new(eje + Vector((0, 0, 0.04))),
                          bm.verts.new(eje + lado * ancho + Vector((0, 0, -0.08 * ancho)))])
        for j in range(seg):
            for q in range(2):
                f = bm.faces.new((filas[j][q], filas[j][q + 1], filas[j + 1][q + 1], filas[j + 1][q]))
                for lp, (u, v) in zip(f.loops, ((q / 2, j / seg), ((q + 1) / 2, j / seg), ((q + 1) / 2, (j + 1) / seg), (q / 2, (j + 1) / seg))):
                    lp[uvl].uv = (u, v)
    me = bpy.data.meshes.new("copa")
    bm.to_mesh(me)
    bm.free()
    objeto("copa", me, hoja)


def arbusto(c, r, mat, semilla):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    for v in bm.verts:
        ruido = 1 + 0.18 * math.sin(v.co.x * 7 + semilla) * math.cos(v.co.y * 6 - semilla) + 0.1 * math.sin(v.co.z * 9 + semilla * 2)
        v.co = Vector((v.co.x * ruido, v.co.y * ruido, max(-r * 0.5, v.co.z * ruido * 0.8) + r * 0.5)) + Vector(c)
    me = bpy.data.meshes.new("arbusto")
    bm.to_mesh(me)
    bm.free()
    objeto("arbusto", me, mat)


# ---------- mundo ----------
def cielo():
    """La luz viene del HDRI de atardecer; la cámara y los reflejos ven un cielo degradado limpio (sin la ciudad del HDRI)."""
    w = bpy.data.worlds.new("cielo")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(ASSETS / "venice_sunset_2k.hdr"))
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.4
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.02
    mr.inputs["From Max"].default_value = 0.65
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (1.0, 0.42, 0.14, 1)
    el[1].position, el[1].color = 1.0, (0.05, 0.08, 0.24, 1)
    for pos, col in ((0.07, (0.95, 0.5, 0.32, 1)), (0.2, (0.62, 0.42, 0.55, 1)), (0.45, (0.18, 0.22, 0.48, 1))):
        e = el.new(pos)
        e.color = col
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeBackground")
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], ms.inputs["Fac"])
    nt.links.new(bg.outputs[0], ms.inputs[1])
    nt.links.new(em.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs["Surface"])


def sol():
    l = bpy.data.lights.new("sol", "SUN")
    l.energy = 5.0
    l.angle = math.radians(1.5)
    l.color = (1.0, 0.6, 0.35)
    ob = bpy.data.objects.new("sol", l)
    bpy.context.collection.objects.link(ob)
    hacia = Vector((-0.62, -0.72, 0.2)).normalized()  # el sol bajo, por delante a la izquierda
    ob.rotation_euler = (-hacia).to_track_quat("-Z", "Y").to_euler()


def foco(c, energia=40):
    l = bpy.data.lights.new("foco", "POINT")
    l.energy = energia
    l.color = (1.0, 0.68, 0.38)
    l.shadow_soft_size = 0.15
    ob = bpy.data.objects.new("foco", l)
    bpy.context.collection.objects.link(ob)
    ob.location = c


# ---------- la casa ----------
def casa(m, v):
    r = roles(m)
    cols = [lin(h) for _, h in m["colores"]]
    vivo = max(cols, key=sat3)
    blanco = (0.86, 0.83, 0.77)
    pared_c = mezcla(vivo, (1, 1, 1), 0.45) if lum3(vivo) < 0.5 else vivo
    persiana_c = lin(r["oscuro"]) if sat3(vivo) < 0.15 else vivo
    if lum3(persiana_c) > 0.35:
        persiana_c = lin(r["oscuro"])
    pared = mat_textura("repello", "repello", "plastered_wall_04", 0.45, tinte=pared_c, relieve=1.0)
    pared_base = mat_textura("zocalo", "repello", "plastered_wall_04", 0.45, tinte=mezcla(pared_c, (0, 0, 0), 0.35), relieve=0.35)
    blanco_m = mat_liso("blanco", blanco, rough=0.4)
    vidrio = mat_liso("vidrio", (0.02, 0.02, 0.02), rough=0.06, emis=(1.0, 0.48, 0.18), fuerza=0.9)
    persiana = mat_persiana("persiana", persiana_c)
    puerta_m = mat_persiana("puerta", lin(r["oscuro"]))
    piso_m = mat_liso("losetas", (0.42, 0.16, 0.07), rough=0.6)
    piedra = mat_liso("piedra", (0.62, 0.58, 0.5), rough=0.8)
    if v["tejado"] == "tejas":
        teja = mat_textura("tejas", "tejas", "roof_tiles_14", 0.5, relieve=0.8)
    else:
        teja = mat_liso("zinc", mezcla(lin(r["oscuro"]), (0.2, 0.2, 0.2), 0.3), rough=0.35, metal=0.6)
        nt = teja.node_tree
        w = nt.nodes.new("ShaderNodeTexWave")  # zinc ondulado
        w.bands_direction = "X"
        w.inputs["Scale"].default_value = 18
        bu = nt.nodes.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value = 0.5
        nt.links.new(w.outputs["Fac"], bu.inputs["Height"])
        nt.links.new(bu.outputs["Normal"], principled(teja).inputs["Normal"])

    W, D, n = v["W"], v["D"], v["pisos"]
    H = PISO * n + 0.3
    # cuerpo
    caja("muros", (0, 0, H / 2), (W, D, H), pared)
    caja("zocalo", (0, 0, 0.25), (W + 0.06, D + 0.06, 0.5), pared_base)
    caja("cornisa", (0, 0, H - 0.12), (W + 0.16, D + 0.16, 0.24), blanco_m)
    if n == 2:
        caja("faja", (0, 0, PISO + 0.1), (W + 0.1, D + 0.1, 0.18), blanco_m)
    for s in (-1, 1):  # esquinas marcadas
        for t in (-1, 1):
            caja("esquina", (s * (W / 2 - 0.12), t * (D / 2 - 0.12), H / 2), (0.3, 0.3, H), blanco_m)
    techo(v["techo"], W, D, H, 0.7, D * (0.42 if v["techo"] == "cuatro" else 0.36), teja, pared)

    # galería al frente
    yf = -D / 2
    caja("galeria", (0, yf - GAL / 2, 0.15), (W - 0.6, GAL, 0.3), piso_m)
    for k in range(3):
        caja("escalon", (0, yf - GAL - 0.2 - k * 0.3, 0.15 - k * 0.05), (2.4, 0.4, 0.3 - k * 0.1), piso_m)
    alto_gal = PISO if n == 2 else H - 0.45
    ncol = max(3, round((W - 0.6) / 2.6) + 1)
    xs = [-(W - 1.2) / 2 + i * (W - 1.2) / (ncol - 1) for i in range(ncol)]
    for x in xs:
        cilindro("columna", (x, yf - GAL + 0.25, 0.3), 0.13, alto_gal - 0.3, blanco_m)
        caja("capitel", (x, yf - GAL + 0.25, alto_gal - 0.05), (0.38, 0.38, 0.1), blanco_m)
    caja("losa", (0, yf - GAL / 2, alto_gal + 0.1), (W - 0.4, GAL + 0.2, 0.22), blanco_m)
    if n == 2:  # balcón con baranda
        caja("pasamanos", (0, yf - GAL + 0.15, alto_gal + 1.15), (W - 0.5, 0.08, 0.06), blanco_m)
        nb = int((W - 0.6) / 0.18)
        for i in range(nb):
            x = -(W - 0.6) / 2 + i * (W - 0.6) / (nb - 1)
            caja("balaustre", (x, yf - GAL + 0.15, alto_gal + 0.68), (0.04, 0.04, 0.9), blanco_m)
        for s in (-1, 1):
            caja("pasamanos", (s * (W / 2 - 0.25), yf - GAL / 2, alto_gal + 1.15), (0.08, GAL, 0.06), blanco_m)
    else:  # alero de la galería
        caja("fascia", (0, yf - GAL - 0.05, alto_gal + 0.22), (W - 0.3, 0.06, 0.26), blanco_m)

    # puerta principal
    caja("puerta", (0, yf - 0.03, 0.3 + 1.25), (1.3, 0.06, 2.5), puerta_m)
    caja("marco_puerta", (0, yf - 0.04, 0.3 + 2.62), (1.6, 0.08, 0.14), blanco_m)
    caja("montante", (0, yf - 0.02, 0.3 + 2.9), (1.2, 0.04, 0.35), vidrio)
    for s in (-1, 1):
        caja("marco_puerta", (s * 0.73, yf - 0.04, 0.3 + 1.4), (0.14, 0.08, 2.8), blanco_m)
        foco((s * 1.1, yf - 0.25, 0.3 + 2.4), 35)
        cilindro("farol", (s * 1.1, yf - 0.1, 0.3 + 2.3), 0.07, 0.24, mat_liso("farol", (0.9, 0.8, 0.6), emis=(1, 0.7, 0.4), fuerza=6))

    mats = (vidrio, blanco_m, persiana)
    # ventanas del frente
    vw, vh = 1.05, 1.55
    nfr = max(2, int((W - 1.0) / 2.5))
    for piso in range(n):
        z = 0.3 + piso * PISO + 0.95 + vh / 2
        pos = [-(W - 1.6) / 2 + i * (W - 1.6) / (nfr - 1) for i in range(nfr)]
        for x in pos:
            if piso == 0 and abs(x) < 1.6:
                continue
            ventana((x, yf, z), "y", vw if piso == 0 else vw, vh, mats)
        if piso == 1:  # puerta al balcón
            caja("puerta_balcon", (0, yf - 0.03, z - 0.2), (1.3, 0.05, 2.3), vidrio)
            caja("marco_puerta", (0, yf - 0.05, z + 0.98), (1.55, 0.1, 0.12), blanco_m)
    # ventanas del lado que ve la cámara (x negativo)
    nl = max(2, int((D - 1.5) / 2.6))
    for piso in range(n):
        z = 0.3 + piso * PISO + 0.95 + vh / 2
        for i in range(nl):
            y = -(D - 2.2) / 2 + i * (D - 2.2) / (nl - 1)
            ventana((-W / 2, y, z), "x", vw, vh, mats)
    return H, r


def entorno(m, v, H, r, i):
    W, D = v["W"], v["D"]
    cesped = mat_cesped()
    suelo = caja("suelo", (0, 60, -0.15), (400, 220, 0.3), cesped)
    piedra = mat_liso("piedra", (0.62, 0.58, 0.5), rough=0.8)
    yf = -D / 2 - GAL
    # camino de lajas
    for k in range(7):
        caja("laja", (0.15 * math.sin(k), yf - 1.0 - k * 1.0, 0.01), (1.1, 0.7, 0.04), piedra)
    if v["piscina"]:
        px, py, pw, pd = -W * 0.18, yf - 4.6, 7.0, 3.2
        hueco = caja("hueco", (px, py, -0.6), (pw, pd, 1.6), cesped)
        bo = suelo.modifiers.new("piscina", "BOOLEAN")
        bo.operation = "DIFFERENCE"
        bo.object = hueco
        bo.solver = "EXACT"
        hueco.hide_render = True
        caja("fondo", (px, py, -1.25), (pw, pd, 0.1), mat_liso("azulejo", (0.08, 0.5, 0.55), rough=0.3))
        for s in (-1, 1):
            caja("pared_pisc", (px + s * pw / 2, py, -0.65), (0.05, pd, 1.3), mat_liso("azulejo", (0.08, 0.5, 0.55), rough=0.3))
            caja("pared_pisc", (px, py + s * pd / 2, -0.65), (pw, 0.05, 1.3), mat_liso("azulejo", (0.08, 0.5, 0.55), rough=0.3))
        caja("agua", (px, py, -0.12), (pw, pd, 0.02), mat_agua())
        for s in (-1, 1):  # borde de piedra
            caja("borde", (px + s * (pw / 2 + 0.2), py, 0.03), (0.4, pd + 0.8, 0.06), piedra)
            caja("borde", (px, py + s * (pd / 2 + 0.2), 0.03), (pw, 0.4, 0.06), piedra)
        caja("terraza", (px, py + pd / 2 + 0.9, 0.03), (pw + 0.8, 1.4, 0.06), piedra)
        for k in (-1, 1):  # tumbonas
            tx = px + k * 1.4
            caja("tumbona", (tx, py + pd / 2 + 0.9, 0.3), (0.7, 1.4, 0.08), mat_liso("tela", lin(r["claro"]), rough=0.7))
            caja("respaldo", (tx, py + pd / 2 + 1.45, 0.5), (0.7, 0.1, 0.45), mat_liso("tela", lin(r["claro"]), rough=0.7))
    # plantas delante de la casa
    verde = mat_liso("verde", (0.03, 0.09, 0.02), rough=0.7)
    flor = mat_liso("buganvilla", (0.03, 0.09, 0.02), rough=0.7)  # verde salpicado de flores
    nt = flor.node_tree
    ru = nt.nodes.new("ShaderNodeTexNoise")
    ru.inputs["Scale"].default_value = 9
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.52, (0.03, 0.09, 0.02, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.56, (0.42, 0.02, 0.17, 1)
    nt.links.new(ru.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], principled(flor).inputs["Base Color"])
    for k in range(int(W / 1.4)):
        x = -W / 2 + 0.7 + k * 1.4
        if abs(x) < 1.6:
            continue
        arbusto((x, yf - 0.6, 0.0), 0.55, flor if (k + i) % 3 == 0 else verde, k + i)
    for k in range(int(D / 1.6)):
        arbusto((-W / 2 - 0.7, -D / 2 + 0.8 + k * 1.6, 0), 0.6, verde if k % 2 else flor, k * 3 + i)
    # muro bajo al frente con portón, del color de la casa
    ym = yf - (8.2 if v["piscina"] else 5.5)
    muro = mat_textura("muro", "repello", "plastered_wall_04", 0.45, tinte=mezcla(lin(r["claro"]), (0.9, 0.85, 0.75), 0.5), relieve=0.35)
    for s in (-1, 1):  # portón: dos pilares con farol; el resto del frente es seto
        caja("pilar", (s * 1.3, ym, 0.7), (0.45, 0.45, 1.4), muro)
        caja("remate", (s * 1.3, ym, 1.45), (0.55, 0.55, 0.1), mat_liso("blanco", (0.86, 0.83, 0.77), rough=0.4))
        cilindro("farol", (s * 1.3, ym, 1.5), 0.09, 0.28, mat_liso("farol", (0.9, 0.8, 0.6), emis=(1, 0.6, 0.3), fuerza=5))
        foco((s * 1.3, ym - 0.2, 1.7), 20)
    for k in range(int((W + 6) / 0.8)):  # seto bajo a lo largo del frente
        x = -(W / 2 + 3) + k * 0.8
        if abs(x) > 1.8:
            arbusto((x, ym, 0), 0.42, verde if k % 5 else flor, k * 7 + i)
    mats = (mat_tronco(), mat_hoja())
    sitios = [((-W / 2 - 2.2, yf - 0.8, 0), 7.5, 0.16, math.radians(200)),
              ((W / 2 + 1.6, -D / 2 + 1.0, 0), 9.0, 0.12, math.radians(-20)),
              ((W / 2 - 1.0, D / 2 + 2.6, 0), 10.5, 0.1, math.radians(60))]
    for base, alto, inc, gi in sitios[: v["palmas"]]:
        palma(base, alto, inc, gi + i * 0.3, mats)
    # fondo: una línea de palmas y monte bajo, para que el césped no llegue pelado al horizonte
    import random
    rnd = random.Random(i)
    monte = mat_liso("monte", (0.025, 0.06, 0.018), rough=0.8)
    for k in range(26):
        x = -55 + k * 4.4 + rnd.uniform(-1.5, 1.5)
        y = D / 2 + 14 + rnd.uniform(0, 14)
        palma((x, y, 0), rnd.uniform(8, 13), rnd.uniform(0.04, 0.14), rnd.uniform(0, 6.28), mats, n=9)
    for k in range(40):
        x = -70 + k * 3.6 + rnd.uniform(-1, 1)
        arbusto((x, D / 2 + 20 + rnd.uniform(-4, 8), -0.5), rnd.uniform(1.8, 3.2), monte, k + i * 40)
    for k in range(12):  # monte a los lados
        for s in (-1, 1):
            arbusto((s * (W / 2 + 12 + rnd.uniform(0, 8)), -D / 2 - 10 + k * 3.5, -0.4), rnd.uniform(1.4, 2.6), monte, k * 5 + s)


def camara_casa(v, H):
    W, D = v["W"], v["D"]
    c = bpy.data.cameras.new("cam")
    c.lens = 28
    ob = bpy.data.objects.new("cam", c)
    bpy.context.collection.objects.link(ob)
    dist = max(W, D) * 1.1 + 8 + (3 if v["piscina"] else 0)
    ang = math.radians(-34)
    ob.location = (dist * math.sin(ang), -dist * math.cos(ang) - D / 2, 5.2)
    objetivo = Vector((0.4, -D / 2 - (2.5 if v["piscina"] else 1.5), H * 0.22))
    ob.rotation_euler = (objetivo - ob.location).to_track_quat("-Z", "Y").to_euler()
    c.shift_y = 0.04
    bpy.context.scene.camera = ob


def color_medio(nt):
    """Color plano que resume la textura: promedio de la imagen _diff por el tinte, si lo hay."""
    import numpy as np
    col = np.ones(3)
    img = next((n.image for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and "_diff" in n.image.name), None)
    if img:
        px = np.empty(len(img.pixels), dtype=np.float32)
        img.pixels.foreach_get(px)
        col = px.reshape(-1, 4)[::97, :3].mean(axis=0)
        if any(n.type == "BRIGHTCONTRAST" for n in nt.nodes):
            col = np.clip(col * 1.25, 0, 1)
    for n in nt.nodes:
        if n.type == "MIX" and getattr(n, "data_type", "") == "RGBA" and not n.inputs[6].is_linked:
            col = col * np.array(n.inputs[6].default_value[:3])
        if n.type == "VALTORGB":
            col = col * np.array(n.color_ramp.elements[0].color[:3]) if img else np.array(n.color_ramp.elements[0].color[:3])
    return (*[float(c) for c in col], 1.0)


def para_web(radio):
    """Deja la escena lista para glTF: corta el fondo lejano, aplana los materiales y quita relieves que el visor web no entiende."""
    for ob in list(bpy.data.objects):
        if ob.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(ob)
            continue
        if ob.name != "suelo" and ob.type in ("MESH", "CURVE", "SURFACE", "META", "EMPTY"):
            c = sum((ob.matrix_world @ Vector(b) for b in ob.bound_box), Vector()) / 8
            if Vector((c.x, c.y)).length > radio:
                bpy.data.objects.remove(ob)
    suelo = bpy.data.objects.get("suelo")
    if suelo:  # el césped de 400 m se recorta a un círculo alrededor de la casa
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=radio, depth=4, location=(0, 0, 0))
        disco = bpy.context.active_object
        bo = suelo.modifiers.new("recorte", "BOOLEAN")
        bo.operation, bo.object, bo.solver = "INTERSECT", disco, "EXACT"
        bpy.context.view_layer.objects.active = suelo
        for mod in list(suelo.modifiers):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(disco)
    for ob in list(bpy.data.objects):  # objetos que solo servían de molde para booleanas
        if ob.hide_render:
            bpy.data.objects.remove(ob)
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        nt = mat.node_tree
        p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not p:
            continue
        base = p.inputs["Base Color"]
        plano = color_medio(nt) if base.is_linked else tuple(base.default_value)
        if mat.name.startswith("cesped"):  # el promedio del césped sale muy claro y amarillo
            plano = (0.075, 0.16, 0.035, 1.0)
        for l in list(nt.links):
            if l.to_node == p:
                nt.links.remove(l)
        base.default_value = plano
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        for l in list(nt.links):
            if l.to_node == out:
                nt.links.remove(l)
        nt.links.new(p.outputs[0], out.inputs["Surface"])  # la hoja de palma pierde el recorte y queda como hoja ancha


# ---------- interior amueblado y recorrido ----------
MUEBLES = ASSETS / "muebles"  # Poly Haven CC0 (bajar_muebles.py)


def mueble(pid, x, y, giro=0.0, z=0.3, escala=1.0):
    """Importa un mueble de Poly Haven, lo apoya en el piso (z) centrado en (x, y) y lo gira (grados) en Z."""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(MUEBLES / pid / f"{pid}.gltf"))
    nuevos = [o for o in bpy.data.objects if o not in antes]
    raiz = bpy.data.objects.new(pid, None)
    bpy.context.collection.objects.link(raiz)
    for o in nuevos:
        if o.parent is None:
            o.parent = raiz
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(b) for o in nuevos if o.type == "MESH" for b in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centro = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for o in nuevos:
        if o.parent is raiz:
            o.location -= centro
    raiz.scale = (escala,) * 3
    raiz.rotation_euler = (0, 0, math.radians(giro))
    raiz.location = (x, y, z)
    return raiz, (hi - lo) * escala


def luz_area(c, tam, energia, color=(1.0, 0.72, 0.45)):
    l = bpy.data.lights.new("techo", "AREA")
    l.size, l.energy, l.color = tam, energia, color
    ob = bpy.data.objects.new("techo", l)
    bpy.context.collection.objects.link(ob)
    ob.location = c  # mira hacia abajo por defecto
    return ob


def recortar(obj, cortadores, mat_nuevo=None):
    for k, cort in enumerate(cortadores):
        bo = obj.modifiers.new(f"hueco{k}", "BOOLEAN")
        bo.operation, bo.object, bo.solver = "DIFFERENCE", cort, "EXACT"
        if mat_nuevo:
            bo.material_mode = "TRANSFER"
    bpy.context.view_layer.objects.active = obj
    for mod in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=mod.name)


def interior(m, v, H, r, i):
    """Vacía la casa, abre puerta y ventanas y amuebla la planta baja: sala, comedor, cocina abierta y dormitorio."""
    W, D = v["W"], v["D"]
    z0, techo_z = 0.3, (0.3 + PISO - 0.15 if v["pisos"] == 2 else H - 0.24)
    yeso = mat_textura("yeso", "repello", "plastered_wall_04", 0.45, tinte=(0.93, 0.9, 0.84), relieve=0.25)
    cols = [lin(h) for _, h in m["colores"]]
    acento = max(cols, key=sat3)
    # moldes: el hueco interior (lleva el yeso a las caras nuevas), la puerta y cada ventana
    moldes = [caja("_hueco", (0, 0, (z0 + techo_z) / 2), (W - 0.4, D - 0.4, techo_z - z0), yeso),
              caja("_puerta", (0, -D / 2, z0 + 1.25), (1.25, 1.0, 2.5), yeso)]
    for ob in list(bpy.data.objects):
        if ob.name.startswith(("vidrio", "montante")) and ob.type == "MESH":
            d = ob.dimensions
            c = sum((ob.matrix_world @ Vector(b) for b in ob.bound_box), Vector()) / 8
            if c.z > techo_z:
                continue
            fx = d.y < d.x  # vidrio del frente (delgado en Y) o de lado (delgado en X)
            moldes.append(caja("_ventana", tuple(c), (d.x, 1.0, d.z) if fx else (1.0, d.y, d.z), yeso))
    recortar(bpy.data.objects["muros"], moldes, yeso)
    # el zócalo se vacía un poco más ancho: su cara queda escondida dentro del muro (si coinciden, sale negra)
    hueco_z = caja("_hueco_z", (0, 0, (z0 + techo_z) / 2), (W - 0.36, D - 0.36, techo_z - z0), yeso)
    recortar(bpy.data.objects["zocalo"], [hueco_z] + moldes[1:], yeso)
    bpy.data.objects.remove(hueco_z)
    for ob in moldes:
        bpy.data.objects.remove(ob)
    for ob in list(bpy.data.objects):
        if ob.name.startswith("puerta") and ob.type == "MESH" and not ob.name.startswith("puerta_balcon"):
            bpy.data.objects.remove(ob)  # la puerta queda abierta (se quita la hoja)
    vid = bpy.data.materials.get("vidrio")
    if vid:  # vidrio claro en vez del vidrio con luz falsa de dentro
        p = principled(vid)
        p.inputs["Emission Strength"].default_value = 0.0
        p.inputs["Base Color"].default_value = (0.8, 0.9, 0.95, 1)
        p.inputs["Alpha"].default_value = 0.12
        p.inputs["Roughness"].default_value = 0.02
        vid.surface_render_method = "BLENDED" if hasattr(vid, "surface_render_method") else None
    # piso de madera y techo de yeso
    caja("piso_int", (0, 0, z0 + 0.0), (W - 0.38, D - 0.38, 0.04), mat_textura("tablones_int", "tablones", next(p.stem.replace("_diff", "") for p in (ASSETS / "tablones").glob("*_diff.jpg")), 0.6, tinte=(1.0, 0.78, 0.55), fuerza_tinte=0.55, relieve=0.4))
    caja("cielo_raso", (0, 0, techo_z - 0.02), (W - 0.38, D - 0.38, 0.04), mat_liso("cielo_raso", (0.9, 0.88, 0.83), rough=0.9))
    # tabiques del dormitorio (atrás a la derecha) con su puerta
    yt = 0.35
    xt = max(0.6, W * 0.08)
    alto = techo_z - z0
    caja("tabique", (xt, (yt + D / 2) / 2, z0 + alto / 2), (0.12, D / 2 - yt, alto), yeso)
    xp = (xt + W / 2) / 2
    caja("tabique", ((xt + xp - 0.55) / 2, yt, z0 + alto / 2), (xp - 0.55 - xt, 0.12, alto), yeso)
    caja("tabique", ((xp + 0.55 + W / 2 - 0.2) / 2, yt, z0 + alto / 2), (W / 2 - 0.2 - xp - 0.55, 0.12, alto), yeso)
    caja("dintel", (xp, yt, techo_z - 0.3), (1.1, 0.12, 0.6), yeso)
    # sala (adelante a la izquierda)
    xs = -W / 2 + 0.2
    mueble("sofa_03", xs + 0.55, -D / 4, giro=-90)
    mueble("throw_pillows_01", xs + 0.55, -D / 4, giro=-90, z=0.75)
    mueble("modern_coffee_table_01", xs + 1.85, -D / 4)
    mueble("modern_arm_chair_01", xs + 3.2, -D / 4 - 0.4, giro=110)
    mueble("potted_plant_04", xs + 0.45, -D / 2 + 0.6)
    mueble("side_table_01", xs + 0.45, -D / 4 + 1.35)
    mueble("ceramic_vase_03", xs + 0.45, -D / 4 + 1.35, z=0.3 + 0.55)
    mueble("hanging_picture_frame_02", xs + 0.04, -D / 4, giro=-90, z=1.55)
    # comedor (adelante a la derecha)
    xc, yc = W / 4, -D / 4
    mueble("dining_table", xc, yc)
    for k, (dx, dy, g) in enumerate(((-0.55, -0.55, 0), (0.55, -0.55, 0), (-0.55, 0.55, 180), (0.55, 0.55, 180))):
        mueble("dining_chair_02", xc + dx, yc + dy, giro=g)
    mueble("potted_plant_01", W / 2 - 0.55, -D / 2 + 0.55)
    # cocina abierta (atrás a la izquierda): muebles bajos, encimera, alacenas e isla con banquetas
    madera_k = mat_liso("cocina", mezcla(acento, (0.15, 0.1, 0.07), 0.35), rough=0.5)
    encimera = mat_liso("encimera", (0.82, 0.8, 0.76), rough=0.25)
    x0k, x1k = -W / 2 + 0.2, xt - 0.06
    yk = D / 2 - 0.2 - 0.3
    caja("cocina_baja", ((x0k + x1k) / 2, yk, z0 + 0.43), (x1k - x0k, 0.6, 0.86), madera_k)
    caja("encimera", ((x0k + x1k) / 2, yk - 0.02, z0 + 0.88), (x1k - x0k, 0.64, 0.04), encimera)
    caja("alacena", ((x0k + x1k) / 2, D / 2 - 0.2 - 0.18, z0 + 1.95), (x1k - x0k, 0.36, 0.7), madera_k)
    xi = (x0k + x1k) / 2
    caja("isla", (xi, yk - 1.5, z0 + 0.45), (min(1.8, x1k - x0k - 0.6), 0.8, 0.9), madera_k)
    caja("isla_tope", (xi, yk - 1.5, z0 + 0.92), (min(1.8, x1k - x0k - 0.6) + 0.1, 0.9, 0.04), encimera)
    for dx in (-0.45, 0.45):
        mueble("bar_chair_round_01", xi + dx, yk - 2.25)
    # dormitorio (atrás a la derecha)
    xb = (xt + W / 2) / 2
    _, tam = mueble("old_bed_frame", xb, D / 2 - 0.2 - 1.1, giro=180)
    for s in (-1, 1):
        mueble("painted_wooden_nightstand", xb + s * (tam.x / 2 + 0.35), D / 2 - 0.45, giro=180)
    mueble("modern_wooden_cabinet", W / 2 - 0.45, yt + 0.9, giro=90)
    # televisor frente al sofá, sobre un mueble bajo contra el tabique de la cocina
    # luces cálidas de techo por zona (la hora es el atardecer de las fotos)
    for c, tam_l, e in (((-W / 4, -D / 4), 1.6, 160), ((W / 4, -D / 4), 1.4, 140), ((xi, yk - 0.8), 1.4, 130), ((xb, D / 4 + 0.6), 1.2, 90)):
        luz_area((c[0], c[1], techo_z - 0.62), tam_l, e * 3.5)  # bajo la pantalla de la lámpara
        arriba = luz_area((c[0], c[1], techo_z - 0.7), tam_l * 1.6, e * 0.9)
        arriba.rotation_euler = (math.pi, 0, 0)  # baña el cielo raso, como una lámpara colgante real
        mueble("modern_ceiling_lamp_01", c[0], c[1], z=techo_z - 0.55)


def camara_recorrido(v, segundos=15, fps=30):
    """Recorrido: llega por el jardín, entra por la puerta, mira la sala, la cocina, el comedor y se asoma al dormitorio."""
    W, D = v["W"], v["D"]
    yf = -D / 2
    c = bpy.data.cameras.new("recorrido")
    c.lens, c.sensor_width = 20, 36
    cam = bpy.data.objects.new("recorrido", c)
    bpy.context.collection.objects.link(cam)
    mira = bpy.data.objects.new("mira", None)
    bpy.context.collection.objects.link(mira)
    t = cam.constraints.new("TRACK_TO")
    t.target, t.track_axis, t.up_axis = mira, "TRACK_NEGATIVE_Z", "UP_Y"
    xt = max(0.6, W * 0.08)
    xb = (xt + W / 2) / 2
    # pasa entre dos columnas de la galería (si hay una al centro, se corre medio vano)
    ncol = max(3, round((W - 0.6) / 2.6) + 1)
    xpas = 0.0 if ncol % 2 == 0 else (W - 1.2) / (ncol - 1) / 2
    ym = yf - (8.2 if v["piscina"] else 5.5)
    claves = [  # (segundo en escala de 15 s, posición de la cámara, punto al que mira)
        (0.0, (0.0, min(ym - 2.5, yf - GAL - 7.5), 1.8), (0, yf, 1.6)),
        (1.2, ((-W * 0.18 + 3.5 + 0.9) if v["piscina"] else 0.0, yf - 4.6, 1.7), (0, yf, 1.6)),  # rodea la piscina
        (2.4, (xpas, yf - GAL - 0.6, 1.65), (0, yf, 1.5)),
        (3.6, (0.0, yf - 0.9, 1.6), (0, yf + 2, 1.4)),
        (5.4, (0.0, yf + 0.9, 1.6), (-W / 4, -D / 4 + 0.3, 0.9)),
        (8.2, (-0.6, -0.4, 1.6), (-W / 4, D / 2 - 0.5, 1.1)),
        (11.0, (0.4, -0.6, 1.6), (W / 4, -D / 4, 0.8)),
        (15.0, ((xt + W / 2) / 2, -0.2, 1.6), (xb, D / 2 - 1.0, 0.7)),
    ]
    s = bpy.context.scene
    s.frame_start, s.frame_end, s.render.fps = 1, int(segundos * fps), fps
    for seg, pos, obj in claves:
        f = 1 + round(seg / 15.0 * (int(segundos * fps) - 1))  # los tiempos están en una escala de 15 s
        cam.location, mira.location = pos, obj
        cam.keyframe_insert("location", frame=f)
        mira.keyframe_insert("location", frame=f)
    for ob in (cam, mira):
        for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, "fcurves") else []:
            for k in fc.keyframe_points:
                k.interpolation = "BEZIER"
                k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
    s.camera = cam


def eevee_cfg(w, h):
    s = bpy.context.scene
    for motor in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            s.render.engine = motor
            break
        except TypeError:
            continue
    s.render.resolution_x, s.render.resolution_y = w, h
    import os
    s.render.resolution_percentage = int(os.environ.get("PRUEBA", "100"))
    e = s.eevee
    for k, val in (("taa_render_samples", 48), ("use_raytracing", True), ("use_shadows", True), ("use_gtao", True)):
        if hasattr(e, k):
            setattr(e, k, val)
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Punchy"


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    web = "glb" in args
    reco = "recorrido" in args
    prueba_fotos = "fotos" in args  # recorrido: solo unos fotogramas sueltos para revisar
    args = [a for a in args if a not in ("glb", "recorrido", "fotos")]
    if reco:
        for i, m in enumerate(MARCAS):
            if args and m["id"] not in args:
                continue
            bpy.ops.wm.read_factory_settings(use_empty=True)
            v = VARIANTES[i % len(VARIANTES)]
            cielo()
            sol()
            H, r = casa(m, v)
            entorno(m, v, H, r, i)
            interior(m, v, H, r, i)
            camara_recorrido(v, segundos=float(os.environ.get("SEG", "12")))
            if os.environ.get("RAYO"):  # depuración: qué objeto tapa el piso y el techo
                dg = bpy.context.evaluated_depsgraph_get()
                for org, dr in (((-v["W"] / 4, -v["D"] / 4, 1.5), (0, 0, -1)), ((-v["W"] / 4, -v["D"] / 4, 1.5), (0, 0, 1))):
                    z = org
                    for _ in range(4):
                        ok, loc, nor, idx, ob, _m = bpy.context.scene.ray_cast(dg, Vector(z), Vector(dr))
                        if not ok:
                            break
                        mat = ob.material_slots[ob.data.polygons[idx].material_index].material.name if ob.type == "MESH" and ob.material_slots else "-"
                        print("RAYO", dr, ob.name, round(loc.z, 3), tuple(round(c, 2) for c in nor), mat, flush=True)
                        z = loc + Vector(dr) * 0.001
                return
            s = bpy.context.scene
            if prueba_fotos:  # Cycles en CPU con pocas muestras: no necesita la GPU
                render_cfg(1280, 720, 24)
                for f in [int(x) for x in os.environ.get("FOTOS", "1,100,170,250,330,450").split(",")]:
                    s.frame_set(f)
                    s.render.filepath = str(SAL / m["id"] / "recorrido_prueba" / f"f{f:03d}.png")
                    bpy.ops.render.render(write_still=True)
                print("LISTO", m["id"], "fotos del recorrido", flush=True)
            else:  # EEVEE en la GPU; retoma donde quedó (no pisa fotogramas hechos)
                eevee_cfg(*(int(x) for x in os.environ.get("RES", "1280x720").split("x")))
                s.render.filepath = str(SAL / m["id"] / "recorrido_frames" / "f")
                s.render.image_settings.file_format = "JPEG"
                s.render.image_settings.quality = 92
                s.render.use_overwrite, s.render.use_placeholder = False, True
                bpy.ops.render.render(animation=True)
                print("LISTO", m["id"], "recorrido", flush=True)
        return
    for i, m in enumerate(MARCAS):
        if args and m["id"] not in args:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        v = VARIANTES[i % len(VARIANTES)]
        if web:  # modelo para girar en la web (model-viewer): casa, jardín, piscina y palmas cercanas
            H, r = casa(m, v)
            entorno(m, v, H, r, i)
            para_web(max(v["W"], v["D"]) / 2 + 9)
            destino = SAL / m["id"] / "casa.glb"
            bpy.ops.export_scene.gltf(filepath=str(destino), export_format="GLB", export_apply=True, export_yup=True)
            print("LISTO", m["id"], "casa.glb", round(destino.stat().st_size / 1e6, 2), "MB", flush=True)
            continue
        cielo()
        sol()
        H, r = casa(m, v)
        entorno(m, v, H, r, i)
        camara_casa(v, H)
        render_cfg(1600, 1000, 128)
        bpy.context.scene.view_settings.exposure = 0.3
        bpy.context.scene.render.filepath = str(SAL / m["id"] / "casa.png")
        bpy.ops.render.render(write_still=True)
        print("LISTO", m["id"], "casa", flush=True)


main()
