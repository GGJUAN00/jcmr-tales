"""Kit para "En este pueblo, Santa sale por sorteo": traje de Santa gigante para JC (gorro que le tapa los ojos,
barba, mangas colgando), traje de Santa de la abuela, cuernos de cartón para el perro, trineo con saco de regalos,
tómbola con papelitos "JC", botas rojas con nieve, tarima del sorteo con foco, tejado nocturno con chimenea y luna."""
import math
import random

import bpy

from isla_lib import *  # noqa
import isla_look as L
import isla_city as C
import isla_rbx2 as R2
import isla_navidad as NV

U, W = R2.U, R2.W
ROJO = "#c8202e"


def traje_gigante(av):
    """Traje de Santa enorme sobre JC. Devuelve lista de objetos (mostrar/ocultar con escala)."""
    objs = []
    rm = L.plastic(ROJO, 0.85)
    wm = mat("#f7f7f2", 0.95)
    t = empty(av.name + "_tg", (0, 0, 0), av.root)
    box(av.name + "_tg_cuerpo", (W + 0.5, U + 0.45, 1.45), (0, 0, W + 0.55), rm, t, bevel=0.15)
    box(av.name + "_tg_ruedo", (W + 0.55, U + 0.5, 0.2), (0, 0, W - 0.15), wm, t, bevel=0.08)
    box(av.name + "_tg_cinturon", (W + 0.53, U + 0.48, 0.14), (0, 0, W + 0.35), mat("#1e1e1e", 0.4), t)
    box(av.name + "_tg_hebilla", (0.24, 0.05, 0.18), (0, -(U + 0.48) / 2 - 0.01, W + 0.35), mat("#e8b923", 0.25, metal=0.8), t)
    objs.append(t)
    for sh in av.shoulders:
        m = empty(av.name + "_tg_manga", (0, 0, 0), sh)
        box(av.name + "_tg_manga_t", (U + 0.25, U + 0.25, W + 0.25), (0, 0, -(W + 0.25) / 2 + 0.1), rm, m, bevel=0.1)
        box(av.name + "_tg_puno", (U + 0.3, U + 0.3, 0.14), (0, 0, -W - 0.1), wm, m, bevel=0.05)
        objs.append(m)
    hg = empty(av.name + "_tg_gorro", (0, 0, 0.05), av.head)
    cyl(av.name + "_tg_gorro_borde", 0.42, 0.18, (0, 0, 0.2), wm, hg, verts=20)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.4, depth=0.9, location=(0, 0, 0))
    c = bpy.context.active_object
    c.name = av.name + "_tg_gorro_cono"
    c.parent = hg
    c.location = (0.0, 0.1, 0.65)
    c.rotation_euler = (0.5, 0, 0)
    c.data.materials.append(rm)
    sphere(av.name + "_tg_pompon", 0.12, (0, 0.38, 1.0), wm, hg, seg=12)
    objs.append(hg)
    bg = empty(av.name + "_tg_barba", (0, -0.3, -0.15), av.head)
    for k in range(7):
        a = k / 6 * math.pi
        sphere(av.name + "_tg_barba_b", 0.13, (0.22 * math.cos(a), 0, -0.05 - 0.12 * math.sin(a)), wm, bg, scale=(1, 0.6, 1), seg=10)
    objs.append(bg)
    for o in objs:
        key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
    return objs


def gorro_tapa(av, f, tapa=True):
    """El gorro se le baja y le tapa los ojos (o vuelve)."""
    hg = bpy.data.objects[av.name + "_tg_gorro"]
    key(hg, "location", f, (0, 0, -0.25) if tapa else (0, 0, 0.05))


def traje_abuela(av):
    """Gorro de Santa y abrigo rojo para la abuela (la verdadera Santa)."""
    objs = []
    rm = L.plastic(ROJO, 0.85)
    wm = mat("#f7f7f2", 0.95)
    hg = empty(av.name + "_sa_gorro", (0, 0, 0.32), av.head)
    cyl(av.name + "_sa_borde", 0.36, 0.14, (0, 0, 0.0), wm, hg, verts=20)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.33, depth=0.6, location=(0, 0, 0))
    c = bpy.context.active_object
    c.name = av.name + "_sa_cono"
    c.parent = hg
    c.location = (0.0, 0.08, 0.32)
    c.rotation_euler = (0.45, 0, 0)
    c.data.materials.append(rm)
    sphere(av.name + "_sa_pompon", 0.09, (0, 0.24, 0.58), wm, hg, seg=12)
    objs.append(hg)
    ab = box(av.name + "_sa_abrigo", (W + 0.1, U + 0.1, W + 0.1), (0, 0, W + U), rm, av.root, bevel=0.04)
    box(av.name + "_sa_franja", (0.16, U + 0.12, W + 0.1), (0, 0, 0), wm, ab)
    objs.append(ab)
    for o in objs:
        key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
    return objs


def cuernos_carton(perro):
    """Cuernos de cartón con cinta para el perro-reno."""
    g = empty("perro_cuernos", (0, -0.1, 0.32), perro.head)
    cm = L.plastic("#c8a46a", 0.9)
    for sx in (-1, 1):
        box("cuerno_palo", (0.05, 0.04, 0.4), (0.12 * sx, 0, 0.18), cm, g, rot=(0, 0.35 * sx, 0))
        box("cuerno_rama", (0.18, 0.04, 0.05), (0.2 * sx, 0, 0.3), cm, g)
        box("cuerno_rama2", (0.14, 0.04, 0.05), (0.17 * sx, 0, 0.16), cm, g)
    box("cuernos_cinta", (0.42, 0.06, 0.05), (0, 0, 0.0), L.plastic(ROJO, 0.5), g)
    sphere("perro_nariz_roja", 0.07, (0, -0.47, -0.27), mat("#ff2a2a", 0.3, emit=2.0), g, seg=10)
    return g


def trineo(name, loc=(0, 0, 0), yaw=0.0):
    """Trineo de madera con patines dorados y saco de regalos. Frente hacia -Y."""
    g = empty(name, loc)
    g.rotation_euler = (0, 0, yaw)
    wm = L.wood("#a33b3b", "#7a2424", 2.0)
    box(name + "_caja", (1.3, 2.0, 0.6), (0, 0.2, 0.55), wm, g, bevel=0.08)
    box(name + "_respaldo", (1.3, 0.2, 0.7), (0, 1.15, 0.95), wm, g, bevel=0.08)
    gm = mat("#e8b923", 0.25, metal=0.8)
    for sx in (-1, 1):
        box(name + "_patin", (0.08, 2.6, 0.08), (0.55 * sx, 0.1, 0.06), gm, g)
        box(name + "_patin_curva", (0.08, 0.08, 0.5), (0.55 * sx, -1.2, 0.3), gm, g)
        for y in (-0.4, 0.8):
            box(name + "_soporte", (0.06, 0.06, 0.3), (0.55 * sx, y, 0.22), gm, g)
    saco = sphere(name + "_saco", 0.5, (0, 0.6, 1.15), L.plastic("#8a5a33", 0.95), g, scale=(1, 0.9, 1.1), seg=14)
    for k, c in enumerate(("#2f6fdc", "#2eae5a", "#ffd23f")):
        NV.caja_regalo(f"{name}_r{k}", (-0.25 + k * 0.25, 0.55, 1.55), size=(0.3, 0.3, 0.25), color=c, parent=g, rot=0.3 * k)
    for sx in (-1, 1):
        box(name + "_cuerda", (0.03, 1.6, 0.03), (0.3 * sx, -1.9, 0.45), L.plastic("#e8b923", 0.6), g)
    return g


def tombola(name, loc, parent=None):
    """Urna de cristal en un soporte, llena de papelitos. Devuelve (grupo, tambor)."""
    g = empty(name, loc, parent)
    gm = mat("#e8b923", 0.25, metal=0.8)
    for sx in (-1, 1):
        box(name + "_pata", (0.08, 0.08, 1.2), (0.6 * sx, 0, 0.6), gm, g)
    tam = empty(name + "_tambor", (0, 0, 1.4), g)
    import isla_risa as RI
    cyl(name + "_vidrio", 0.55, 1.0, (0, 0, 0), RI._glass(name + "_cristal"), tam, rot=(0, math.pi / 2, 0), verts=8)
    rr = random.Random(2)
    for k in range(22):
        box(name + "_papel", (0.12, 0.08, 0.01), (rr.uniform(-0.4, 0.4), rr.uniform(-0.3, 0.3), rr.uniform(-0.35, 0.1)), mat("#fff8e6", 0.8), tam,
            rot=(rr.uniform(0, 3), rr.uniform(0, 3), 0))
    cyl(name + "_eje", 0.04, 1.4, (0, 0, 0), gm, tam, rot=(0, math.pi / 2, 0))
    return g, tam


def papelito(name, loc=(0, 0, 0), parent=None, texto="JC", size=1.0):
    g = empty(name, loc, parent)
    box(name + "_p", (0.5 * size, 0.012, 0.32 * size), (0, 0, 0), mat("#fff8e6", 0.8), g)
    C.text(name + "_t", texto, (0, -0.012, -0.02 * size), 0.2 * size, "#c8202e", g, emit=0.2)
    return g


def botas_rojas(name, loc, parent=None, yaw=0.0):
    g = empty(name, loc, parent)
    g.rotation_euler = (0, 0, yaw)
    rm = L.plastic(ROJO, 0.6)
    for sx in (-1, 1):
        box(name + "_cana", (0.22, 0.24, 0.42), (0.17 * sx, 0, 0.27), rm, g, bevel=0.05)
        box(name + "_pie", (0.24, 0.4, 0.14), (0.17 * sx, -0.08, 0.07), rm, g, bevel=0.05)
        box(name + "_borde", (0.26, 0.28, 0.08), (0.17 * sx, 0, 0.48), mat("#f7f7f2", 0.95), g, bevel=0.03)
        for k in range(3):
            sphere(name + "_nieve", 0.06, (0.17 * sx + (k - 1) * 0.06, -0.12, 0.15), mat("#ffffff", 0.5, emit=0.3), g, seg=8)
    return g


def tarima_sorteo(name, loc):
    """Tarima del sorteo con telón, guirnaldas y foco."""
    g = empty(name, loc)
    box(name + "_tarima", (6, 3, 0.8), (0, 0, 0.4), L.wood("#b27440", "#7e4c27", 3.0), g, bevel=0.03)
    box(name + "_frente", (6.05, 0.06, 0.7), (0, -1.52, 0.38), L.stripes(ROJO, "#ffffff", 6.0, axis="X"), g)
    box(name + "_telon", (6, 0.2, 3.6), (0, 1.5, 2.6), L.stripes("#1f7a3d", "#185e2f", 10.0, axis="X"), g)
    box(name + "_letrero", (5.0, 0.12, 0.9), (0, 1.38, 3.9), L.plastic("#14141b", 0.5), g, bevel=0.03)
    C.text(name + "_t1", "GRAN SORTEO DE SANTA", (0, 1.3, 3.9), 0.36, "#ffd23f", g, emit=2.2)
    return g


def tejado(name, origin):
    """Tejado plano nevado con chimenea de ladrillo, otros tejados alrededor, luna y estrellas."""
    ox, oy, oz = origin
    g = empty(name, origin)
    box(name + "_techo", (8, 8, 0.4), (0, 0, 4.8), mat("#f2f7fc", 0.75), g)
    box(name + "_casa", (8, 8, 4.6), (0, 0, 2.3), L.stucco("#ffd9a0"), g)
    ch = empty(name + "_chimenea", (0.8, 1.2, 5.0), g)
    box(name + "_chim_ladrillo", (1.1, 1.1, 1.4), (0, 0, 0.7), C.brick(), ch)
    box(name + "_chim_borde", (1.3, 1.3, 0.2), (0, 0, 1.45), mat("#f2f7fc", 0.75), ch)
    box(name + "_chim_hueco", (0.8, 0.8, 0.05), (0, 0, 1.56), mat("#120c0a", 0.9), ch)
    rr = random.Random(3)
    for k in range(10):
        a = k / 10 * math.tau
        r = rr.uniform(11, 18)
        h = rr.uniform(3, 6)
        x, y = r * math.cos(a), r * math.sin(a)
        box(f"{name}_vecina{k}", (6, 6, h), (x, y, h / 2), L.stucco(rr.choice(("#ffc4d6", "#c9e6ff", "#d0f0c0", "#fff1b0"))), g)
        box(f"{name}_vecina_nieve{k}", (6.2, 6.2, 0.3), (x, y, h + 0.15), mat("#f2f7fc", 0.75), g)
        for wz in (1.2, 2.6):
            if wz < h - 0.5:
                box(f"{name}_ventanita{k}", (1.0, 0.06, 0.8), (x, y - 3.02, wz), C.glow("#ffcf8a", 2.0), g)
    sphere(name + "_luna", 3.0, (ox - 30, oy + 70, oz + 30), C.glow("#fff6d0", 4.0), None, seg=20)
    for k in range(80):
        sphere(f"{name}_estrella{k}", rr.uniform(0.08, 0.18), (ox + rr.uniform(-80, 80), oy + 90, oz + rr.uniform(12, 60)),
               C.glow("#ffffff", 5.0), None, seg=6, smooth=False)
    C.point_light(name + "_luz_luna", (ox - 6, oy - 4, oz + 10), 400, "#9fb8ff", 1.5)
    return dict(g=g, chimenea=(ox + 0.8, oy + 1.2, oz + 5.0))
