"""Kit para "En este mundo, los abuelos son los más rápidos": Doña Rosa (91, sudadera morada, moño blanco, tenis neón),
abuelos corredores con bastón, el locutor con megáfono, el bebé que gatea, disfraz de abuelo de JC, estela de velocidad,
Zzz, pesas de bloques, medalla, y la pista de la Gran Carrera (con meta, gradas, torre del reloj y el cartel de la siesta)."""
import math
import random

import bpy

from isla_lib import *  # noqa
import isla_look as L
import isla_city as C
import isla_rbx2 as R2
import isla_mascota as M
import isla_feria as FE
import isla_risa as RI  # registra a Vale con pompones y _casita

U, W = R2.U, R2.W


def _white_bun(av):
    M._topbun(av, "#f2f2f2")


def _rosa_glasses(av):
    M._round_glasses(av, "#7b3fa0")


def _cane(av, color="#7a4b2a"):
    hand = av.shoulders[0]
    g = empty(av.name + "_baston", (0, -0.05, -W + 0.05), hand)
    box(av.name + "_baston_palo", (0.06, 0.06, 1.0), (0, 0, -0.45), L.wood(color, "#4a2814", 2.0), g)
    box(av.name + "_baston_mango", (0.25, 0.06, 0.06), (0.1, 0, 0.05), L.wood(color, "#4a2814", 2.0), g)
    av.cane = g


def _megafono(av):
    hand = av.shoulders[1]
    g = empty(av.name + "_megafono", (0, -0.12, -W + 0.1), hand)
    g.rotation_euler = (-1.4, 0, 0)
    cyl(av.name + "_mega_cono", 0.17, 0.4, (0, 0, 0.25), L.plastic("#e8322e", 0.3), g, verts=16)
    cyl(av.name + "_mega_boca", 0.22, 0.06, (0, 0, 0.47), L.plastic("#f4f4f4", 0.3), g, verts=16)
    box(av.name + "_mega_mango", (0.08, 0.08, 0.2), (0, 0.08, 0.05), L.plastic("#1e1e1e", 0.4), g)


def _pacifier(av):
    cyl(av.name + "_chupete", 0.09, 0.03, (0, -0.33, -0.1), L.plastic("#7fd1ff", 0.3), av.head, rot=(math.pi / 2, 0, 0), verts=14)
    torus(av.name + "_chupete_aro", 0.06, 0.015, (0, -0.36, -0.13), "#ff7eb6", av.head, rot=(math.pi / 2, 0, 0), major=12, minor=6)


R2.OUTFITS.update({
    # Doña Rosa: sudadera morada con franjas blancas, moño blanco alto, gafas, tenis verde neón
    "rosa": dict(skin="#e8b07a", shirt=("jacket", "#7b3fa0", "#ffffff", "#ffffff"), sleeve=("stripes2", "#7b3fa0", "#ffffff"),
                 pants=("joggers", "#7b3fa0", "#ffffff"), shoe="#7CFF4F", sole="#ffffff", hair=("recogido", "#f2f2f2"),
                 extras=[_white_bun, _rosa_glasses]),
    # el locutor: chaleco amarillo, gorra y megáfono
    "locutor": dict(skin="#c98b5a", shirt=("vest", "#ffd23f", "#ffffff", "#1d3a8a"), sleeve=("cuff", "#ffffff"),
                    pants=("jeans", "#33507f"), shoe="#1e1e1e", hair=("gorra", "#2a1a12"),
                    extras=[lambda av: R2._flat_cap(av, "#1d3a8a"), _megafono]),
    # el bebé: pañal blanco, camiseta celeste, chupete
    "bebe": dict(skin="#f3c48c", shirt=("tee", "#a8d8ff", "#ffffff", "#ffffff"), sleeve=("plain", "#a8d8ff"), short_sleeve=True,
                 pants=("shorts", "#ffffff"), shoe="#f3c48c", sole="#f3c48c", hair=("buzz", "#c9a227"), extras=[_pacifier]),
})


def make_abuelo(i, loc=(0, 0, 0), yaw=0.0):
    """Abuelos corredores: canas, gafas, sudaderas de colores, algunos con bastón."""
    rr = random.Random(500 + i)
    c1 = rr.choice(["#e8322e", "#2f6fdc", "#2eae5a", "#ff7b1c", "#06d6a0", "#ff4f7b", "#c9a227"])
    o = dict(skin=rr.choice(["#f3c48c", "#e8b07a", "#c98b5a", "#a86b45", "#8d5a3b"]),
             shirt=(rr.choice(["jacket", "hoodie", "polo"]), c1, "#ffffff", "#ffffff"), sleeve=("plain", c1),
             pants=("joggers", rr.choice(["#22223b", "#3a3a46", c1]), "#ffffff"), shoe=rr.choice(["#f2f2f2", "#7CFF4F", "#ffd23f"]),
             hair=(rr.choice(["buzz", "short", "swoop"]), rr.choice(["#f2f2f2", "#d8d8d8", "#b8b8b8"])),
             extras=[lambda av: M._round_glasses(av, "#c9a227")] + ([R2._mustache] if i % 2 == 0 else []) + ([_cane] if i % 3 == 0 else []))
    return R2.RobloxAvatar2(f"abuelo{i}", o, loc=loc, yaw=yaw, scale=rr.uniform(0.86, 0.98))


# ================================================================ disfraz y efectos
def disfraz_abuelo(av):
    """Bastón + lentes + bigote blanco para JC. Devuelve la lista de objetos (para mostrar/ocultar con escala)."""
    objs = []
    g = empty(av.name + "_disfraz_baston", (0, -0.05, -W + 0.05), av.shoulders[0])
    box(av.name + "_d_palo", (0.06, 0.06, 1.0), (0, 0, -0.45), L.wood("#7a4b2a", "#4a2814", 2.0), g)
    box(av.name + "_d_mango", (0.25, 0.06, 0.06), (0.1, 0, 0.05), L.wood("#7a4b2a", "#4a2814", 2.0), g)
    objs.append(g)
    lg = empty(av.name + "_disfraz_lentes", (0, 0, 0), av.head)
    for sx in (-1, 1):
        torus(av.name + "_d_lente", 0.085, 0.015, (0.11 * sx, -0.335, 0.06), "#1e1e1e", lg, rot=(math.pi / 2, 0, 0), major=18, minor=6)
    box(av.name + "_d_puente", (0.08, 0.015, 0.015), (0, -0.335, 0.07), "#1e1e1e", lg)
    box(av.name + "_d_bigote", (0.3, 0.04, 0.07), (0, -0.33, -0.075), L.plastic("#f2f2f2", 0.6), lg, bevel=0.025)
    objs.append(lg)
    return objs


def mostrar_objs(objs, f, on):
    for o in objs:
        key(o, "scale", f, (1, 1, 1) if on else (0, 0, 0), interp="CONSTANT")


def estela(name, av, f0, f1, color="#c86bff", n=5):
    """Líneas de velocidad detrás de alguien que corre como un rayo (pegadas al cuerpo)."""
    out = []
    m = mat(color, 0.4, emit=2.5)
    rr = random.Random(len(name))
    for k in range(n):
        o = box(f"{name}{k}", (0.05, 1.6 + rr.uniform(0, 1.2), 0.05), (rr.uniform(-0.35, 0.35), 1.2 + rr.uniform(0, 0.8), 0.4 + k * 0.38), m, av.root)
        key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
        key(o, "scale", f0, (1, 1, 1), interp="CONSTANT")
        key(o, "scale", f1, (0, 0, 0), interp="CONSTANT")
        out.append(o)
    return out


def zzz(name, parent, f0, f1, loc=(0.25, -0.1, 0.55)):
    """Zzz que sale de la cabeza de alguien dormido."""
    g = empty(name, loc, parent)
    for k, s in enumerate((0.13, 0.17, 0.22)):
        t = C.text(f"{name}_{k}", "Z", (0.12 * k, 0, 0.18 * k), s, "#ffffff", g, emit=1.5, depth=0.02)
        key(t, "scale", 1, (0, 0, 0), interp="CONSTANT")
        key(t, "scale", f0 + k * 6, (1, 1, 1), interp="CONSTANT")
        key(t, "scale", f1, (0, 0, 0), interp="CONSTANT")
        key(t, "location", f0 + k * 6, (0.12 * k, 0, 0.18 * k))
        key(t, "location", f1, (0.12 * k + 0.25, 0, 0.18 * k + 0.5))
    return g


def pesa(name, loc, parent=None):
    g = empty(name, loc, parent)
    box(name + "_barra", (1.3, 0.08, 0.08), (0, 0, 0), L.plastic("#c3c8cf", 0.2), g)
    for sx in (-1, 1):
        box(name + "_disco", (0.12, 0.42, 0.42), (0.55 * sx, 0, 0), L.plastic("#1e1e1e", 0.5), g, bevel=0.03)
    return g


def medalla(name, parent, loc=(0, -0.24, 0.05)):
    g = empty(name, loc, parent)
    for k in range(9):
        a = math.pi * (0.15 + 0.7 * k / 8)
        sphere(name + "_cinta", 0.025, (0.25 * math.cos(a), 0.0, 0.4 - 0.32 * math.sin(a)), "#e8322e", g, seg=6)
    RI.moneda(name + "_oro", (0, -0.02, 0.0), g, r=0.13)
    key(g, "scale", 1, (0, 0, 0), interp="CONSTANT")
    return g


# ================================================================ la pista
def torre_reloj(name, loc, values):
    import isla_sombra as S
    g = empty(name, loc)
    box(name + "_torre", (2.4, 2.4, 9.0), (0, 0, 4.5), L.stucco("#e8d9bd"), g)
    box(name + "_cornisa", (2.8, 2.8, 0.3), (0, 0, 9.1), L.stucco("#f7efdc"), g)
    box(name + "_techo", (2.6, 2.6, 1.4), (0, 0, 9.9), L.plastic("#c0392b", 0.6), g, bevel=0.2)
    rel, vals = S.reloj(name + "_reloj", (loc[0], loc[1] - 1.25, 7.4), values, title="HORA", size=0.85)
    return g, vals


def cartel_siesta(name, loc, yaw=0.0):
    g = empty(name, loc)
    g.rotation_euler = (0, 0, yaw)
    for sx in (-1, 1):
        box(name + "_poste", (0.15, 0.15, 3.2), (1.6 * sx, 0, 1.6), L.wood("#6b3e22", "#4a2814", 2.0), g)
    box(name + "_tabla", (3.6, 0.12, 1.9), (0, -0.05, 2.35), L.plastic("#1d3a8a", 0.5), g, bevel=0.04)
    box(name + "_borde", (3.75, 0.08, 2.05), (0, 0.0, 2.35), L.plastic("#ffd23f", 0.4), g)
    C.text(name + "_t1", "A LAS 3:00", (0, -0.13, 2.9), 0.36, "#ffd23f", g, emit=0.6)
    C.text(name + "_t2", "SIESTA OBLIGATORIA", (0, -0.13, 2.38), 0.26, "#ffffff", g, emit=0.4)
    C.text(name + "_t3", "PARA MAYORES DE 80", (0, -0.13, 1.98), 0.24, "#ffffff", g, emit=0.4)
    C.text(name + "_zzz", "Zzz", (1.35, -0.13, 1.55), 0.22, "#a8d8ff", g, emit=0.6)
    return g


def pista(name, origin):
    """La Gran Carrera: pista roja recta (eje Y), salida en y=-14, meta en y=+18, gradas en +X, torre del reloj y casitas."""
    ox, oy, oz = origin
    g = empty(name, origin)
    box(name + "_pasto", (90, 90, 0.1), (0, 0, -0.06), L.grass("#7ccf4a", "#4fae3a"), g)
    box(name + "_pista", (5.0, 52, 0.06), (0, 4, 0.0), L.plastic("#c2452f", 0.8), g)
    for x in (-2.5, -0.85, 0.85, 2.5):
        box(name + "_carril", (0.08, 52, 0.07), (x, 4, 0.005), mat("#f4f4f4", 0.7), g)
    box(name + "_salida", (5.0, 0.3, 0.075), (0, -14, 0.008), mat("#f4f4f4", 0.7), g)
    C.text(name + "_salida_txt", "SALIDA", (0, -15.0, 0.05), 0.6, "#f4f4f4", g, rot=(0, 0, 0))
    # meta: arco con cinta
    for sx in (-1, 1):
        box(name + "_meta_poste", (0.35, 0.35, 4.2), (3.0 * sx, 18, 2.1), L.stripes("#14141b", "#f4f4f4", 8.0), g)
    box(name + "_meta_banda", (6.4, 0.3, 0.9), (0, 18, 4.0), L.checker("#14141b", "#f4f4f4", 10.0), g)
    C.text(name + "_meta_txt", "META", (0, 17.82, 3.75), 0.6, "#ffd23f", g, emit=1.2)
    cinta = box(name + "_cinta", (5.6, 0.05, 0.12), (0, 18, 1.1), L.plastic("#e8322e", 0.4), g)
    # gradas en +X
    for k in range(4):
        box(name + "_grada", (1.0, 18, 0.5 * (k + 1)), (5.2 + k * 1.0, 2.0, 0.25 * (k + 1)), L.wood("#b27440", "#7e4c27", 3.0), g)
    box(name + "_grada_toldo", (5.0, 18.6, 0.15), (6.8, 2.0, 4.0), L.stripes("#ffd23f", "#e8322e", 8.0, axis="Y"), g)
    for y in (-7, 11):
        box(name + "_grada_poste", (0.15, 0.15, 4.0), (8.8, y, 2.0), "#3a3d44", g)
    # cabina del locutor (-X)
    box(name + "_cabina", (1.6, 1.6, 1.3), (-4.6, 0, 0.65), L.plastic("#1d3a8a", 0.5), g, bevel=0.04)
    C.text(name + "_cabina_txt", "LOCUTOR", (-3.78, 0, 0.8), 0.22, "#ffffff", g, rot=(math.pi / 2, 0, math.pi / 2), emit=0.4)
    # cono de la vuelta al fondo
    cyl(name + "_cono", 0.4, 0.9, (0, 27.5, 0.45), L.plastic("#ff7b1c", 0.4), g, verts=12)
    # guirnaldas y banderines sobre la pista
    for k in range(3):
        y = -8 + k * 9
        FE.guirnalda(name + f"_guir{k}", (ox - 4.5, oy + y, oz + 5.0), (ox + 4.5, oy + y, oz + 5.0), n=12, sag=0.8)
        for sx in (-1, 1):
            box(name + f"_mastil{k}", (0.15, 0.15, 5.0), (4.5 * sx, y, 2.5), "#3a3d44", g)
    # casitas y árboles alrededor
    casas = [(-14, 24, 0, 7, 5, 5.0, "#ffd9a0", "#c0392b"), (-6, 32, 0, 6, 5, 6.5, "#a8e0d0", "#2f5d46"), (8, 32, 0, 7, 5, 5.0, "#ffc4d6", "#7b3fa0"),
             (16, 24, 0, 6, 5, 7.0, "#fff1b0", "#1d3a8a"), (-16, 6, -math.pi / 2, 8, 5, 5.5, "#c9e6ff", "#c0392b"),
             (-16, -10, -math.pi / 2, 7, 5, 6.0, "#ffe0c2", "#2eae5a"), (18, -6, math.pi / 2, 8, 5, 5.0, "#e0d4ff", "#e8322e"),
             (-6, -26, math.pi, 8, 5, 5.0, "#d0f0c0", "#1d3a8a"), (8, -26, math.pi, 7, 5, 6.0, "#ffd9a0", "#7b3fa0")]
    for k, (x, y, yw, w, d, h, wc, rc) in enumerate(casas):
        RI._casita(name + f"_casa{k}", (ox + x, oy + y, 0), yw, w, d, h, wc, rc, seed=k + 20)
    for k, (x, y) in enumerate(((-9, 18), (10, 20), (-10, -6), (-9, -18), (12, -16), (-11, 28), (13, 28))):
        C.tree(name + f"_arbol{k}", (ox + x, oy + y, 0), h=3.8, seed=k + 3)
    # podio de Doña Rosa con trofeos
    for k, (x, h) in enumerate(((-1.0, 0.6), (0.0, 1.0), (1.0, 0.4))):
        box(name + f"_podio{k}", (1.0, 1.0, h), (6.0 + x, -12.0, h / 2), L.plastic(("#c3c8cf", "#f2b81c", "#c98b5a")[k], 0.4), g, bevel=0.03)
    C.text(name + "_podio_1", "1", (6.0, -12.52, 0.55), 0.4, "#ffffff", g, emit=0.3)
    rr = random.Random(4)
    for k in range(14):
        tx, ty = 4.2 + (k % 7) * 0.62, -13.6 - (k // 7) * 0.6
        hh = rr.uniform(0.5, 1.1)
        t = empty(name + f"_trofeo{k}", (ox + tx, oy + ty, 0))
        cyl(name + f"_trofeo_base{k}", 0.16, 0.12, (0, 0, 0.06), L.plastic("#3b2414", 0.5), t, verts=10)
        cyl(name + f"_trofeo_pie{k}", 0.05, hh, (0, 0, 0.12 + hh / 2), mat("#f2b81c", 0.25, metal=0.85), t, verts=8)
        cyl(name + f"_trofeo_copa{k}", 0.18, 0.28, (0, 0, 0.26 + hh), mat("#f2b81c", 0.25, metal=0.85), t, verts=12)
    return dict(g=g, cinta=cinta)
