"""Kit para "En este mundo, reírse cuesta dinero": Don Serio (sombrero altísimo con un frasco de risas adentro, monóculo),
Doña Cuenta (cajera del Banco de la Risa), la maestra, ricos grises con monóculo, Vale con pompones, monedas,
lluvia de monedas, confeti, pato con peluca, tableros con números, Banco de la Risa (interior y fachada) y la plaza
del Concurso de Seriedad. Reutilizable para la serie «En este mundo…»."""
import math
import random

import bpy

from isla_lib import *  # noqa
import isla_look as L
import isla_city as C
import isla_rbx2 as R2
import isla_mascota as M
import isla_feria as FE

U, W = R2.U, R2.W
GOLD = "#f2b81c"
JARS = {}  # nombre del frasco -> dict(tapa=obj, burbujas=[obj])


# ================================================================ accesorios
def _monocle(av):
    gold = L.plastic("#e8b923", 0.2)
    torus(av.name + "_monoculo", 0.085, 0.014, (0.11, -0.335, 0.06), gold, av.head, rot=(math.pi / 2, 0, 0), major=20, minor=6)
    sphere(av.name + "_monoculo_vidrio", 0.078, (0.11, -0.338, 0.06), "#dff1ff", av.head, scale=(1, 0.12, 1), emit=0.5, seg=12)
    for k in range(6):
        sphere(av.name + "_monoculo_cadena", 0.012, (0.19 + k * 0.012, -0.31 + k * 0.012, -0.0 - k * 0.06), gold, av.head, seg=6)


def _gray_mustache(av):
    import isla_pelo
    isla_pelo.bigote(av, "#9a9a9a", ancho=0.15, grueso=0.034)


def _short_tophat(av):
    m = L.plastic("#1b1c21", 0.5)
    cyl(av.name + "_ala", 0.42, 0.03, (0, 0, 0.32), m, av.head, verts=24)
    cyl(av.name + "_copa", 0.28, 0.42, (0, 0, 0.53), m, av.head, verts=20)
    cyl(av.name + "_cinta", 0.285, 0.07, (0, 0, 0.38), L.plastic("#5a5f6b", 0.5), av.head, verts=20)


def _tall_tophat(av):
    """El sombrero altísimo de Don Serio: un grupo aparte (av.hat) para poder hacerlo caer.
    Adentro, sobre la cabeza, está el frasco de risas (av.jar), que solo se ve cuando cae el sombrero."""
    m = L.plastic("#1b1c21", 0.45)
    av.hat = empty(av.name + "_sombrero", (0, 0, 0.31), av.head)
    cyl(av.name + "_ala", 0.46, 0.035, (0, 0, 0.0), m, av.hat, verts=28)
    cyl(av.name + "_copa", 0.3, 1.3, (0, 0, 0.66), m, av.hat, verts=24)
    cyl(av.name + "_tapa", 0.305, 0.03, (0, 0, 1.31), L.plastic("#2a2b31", 0.4), av.hat, verts=24)
    cyl(av.name + "_cinta", 0.305, 0.1, (0, 0, 0.09), L.plastic("#8e1c2b", 0.5), av.hat, verts=24)
    # el brillo de vidrio que se asoma por una rendija (la pista)
    box(av.name + "_rendija", (0.1, 0.02, 0.05), (0.0, -0.3, 0.2), C.glow("#fff3a0", 3.0), av.hat)
    av.jar = frasco(av.name + "_frasco", (0, 0, 0.31), av.head, scale=0.95)


R2.OUTFITS.update({
    # Don Serio: traje gris carbón, alto y flaco, sombrero altísimo, monóculo, bigote canoso
    "serio": dict(skin="#d8c8b8", shirt=("jacket", "#3a3d44", "#ffffff", "#8e1c2b"), sleeve=("plain", "#3a3d44"),
                  pants=("formal", "#2b2d33"), shoe="#141418", sole="#141418", hair=("buzz", "#9a9a9a"),
                  extras=[_gray_mustache, _monocle, _tall_tophat]),
    # Doña Cuenta: chaleco verde billete, visera verde, moño y gafas
    "cajera": dict(skin="#c98b5a", shirt=("vest", "#1f8a4c", "#f4f1e6", "#ffd23f"), sleeve=("cuff", "#f4f1e6"),
                   pants=("formal", "#2b2b33"), shoe="#1e1e1e", sole="#1e1e1e", hair=("recogido", "#2a1a12"),
                   extras=[M._topbun, M._round_glasses, lambda av: _visor(av)]),
    # la maestra: vestido coral, pelo largo
    "maestra": dict(skin="#f3c48c", shirt=("dress", "#e85d75", "#ffffff", "#ffd23f"), sleeve=("plain", "#e85d75"),
                    pants=("formal", "#3a3a46"), shoe="#7a3b2a", sole="#7a3b2a", hair=("long", "#7a4b2a")),
    # Vale con pompones de animadora (vuelve al elenco)
    "vale_pom": dict(R2.OUTFITS["vale"], extras=[lambda av: _pompones(av)]),
})


def _visor(av):
    m = L.plastic("#2eae5a", 0.25)
    box(av.name + "_visera", (0.5, 0.26, 0.03), (0, -0.33, 0.22), m, av.head, bevel=0.02, rot=(0.25, 0, 0))
    box(av.name + "_visera_cinta", (0.64, 0.64, 0.06), (0, -0.02, 0.2), L.plastic("#1f6b3a", 0.4), av.head, bevel=0.03)


def _pompones(av):
    for i, hand in enumerate(av.shoulders):
        col = ("#1d3a8a", "#ffd23f")[i]
        for k in range(7):
            a = k * 2.4
            sphere(av.name + "_pompon", 0.11, (0.09 * math.cos(a), -0.02 + 0.09 * math.sin(a), -W - 0.02 + (k % 3) * 0.05),
                   L.plastic(col, 0.25), hand, seg=8)


def make_rico(i, loc=(0, 0, 0), yaw=0.0):
    """Ricos grises: trajes grises, monóculo, sombrero de copa normal, cara seria."""
    rr = random.Random(300 + i)
    g = rr.choice(["#5c6068", "#6b6f78", "#4a4d55", "#7a7d85"])
    o = dict(skin=rr.choice(["#d8c8b8", "#cdbba8", "#e2d4c4", "#b8a28c"]), shirt=("jacket", g, "#f4f4f4", "#3a3d44"),
             sleeve=("plain", g), pants=("formal", "#2b2d33"), shoe="#141418", sole="#141418",
             hair=(rr.choice(["buzz", "short", "swoop"]), rr.choice(["#9a9a9a", "#c8c8c8", "#5a5a5a"])),
             extras=[_monocle, _short_tophat] + ([_gray_mustache] if i % 2 == 0 else []))
    return R2.RobloxAvatar2(f"rico{i}", o, loc=loc, yaw=yaw, scale=rr.uniform(0.98, 1.08))


# ================================================================ objetos
def moneda(name, loc, parent=None, r=0.13, rot=(math.pi / 2, 0, 0)):
    m = mat(GOLD, 0.25, metal=0.85)
    o = cyl(name, r, 0.035, loc, m, parent, rot=rot, verts=18)
    cyl(name + "_borde", r * 0.72, 0.04, (0, 0, 0), mat("#ffd65a", 0.3, metal=0.8), o, verts=16)
    return o


def _glass(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.75, 0.9, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Alpha"].default_value = 0.28
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try:
            setattr(m, attr, val)
        except Exception:
            pass
    return m


def frasco(name, loc, parent=None, scale=1.0):
    """Frasco de vidrio lleno de risas (burbujas doradas que brillan). Devuelve el grupo."""
    g = empty(name, loc, parent)
    g.scale = (scale,) * 3
    vid = _glass(name + "_glass")
    cyl(name + "_vidrio", 0.25, 0.95, (0, 0, 0.5), vid, g, verts=24)
    cyl(name + "_fondo", 0.25, 0.04, (0, 0, 0.04), L.plastic("#b8860b", 0.3), g, verts=24)
    tapa = cyl(name + "_tapa", 0.27, 0.1, (0, 0, 1.02), L.plastic("#b8860b", 0.3), g, verts=24)
    box(name + "_etiqueta", (0.3, 0.02, 0.16), (0, -0.25, 0.32), L.plastic("#fff4d6", 0.6), g)
    C.text(name + "_txt", "RISAS", (0, -0.265, 0.29), 0.09, "#8e1c2b", g, depth=0.005)
    rr = random.Random(7)
    JARS[name] = dict(tapa=tapa, burbujas=[])
    for k in range(16):
        b = sphere(f"{name}_risa{k}", rr.uniform(0.05, 0.09), (rr.uniform(-0.15, 0.15), rr.uniform(-0.15, 0.15), rr.uniform(0.2, 0.9)),
                   "#ffe27a", g, emit=3.0, seg=8)
        JARS[name]["burbujas"].append(b)
    return g


def pato_peluca(name, loc, yaw=0.0):
    """Pato amarillo de bloques con peluca rizada morada."""
    class Pato:
        pass
    p = Pato()
    p.root = empty(name, loc)
    p.root.rotation_euler = (0, 0, yaw)
    y = L.plastic("#ffd23f", 0.3)
    box(name + "_cuerpo", (0.5, 0.7, 0.45), (0, 0, 0.35), y, p.root, bevel=0.12)
    p.head = empty(name + "_cuello", (0, -0.28, 0.62), p.root)
    box(name + "_cabeza", (0.36, 0.36, 0.36), (0, 0, 0.16), y, p.head, bevel=0.1)
    box(name + "_pico", (0.22, 0.18, 0.08), (0, -0.25, 0.1), L.plastic("#ff7b1c", 0.3), p.head, bevel=0.03)
    for sx in (-1, 1):
        sphere(name + "_ojo", 0.035, (0.09 * sx, -0.18, 0.22), "#14141b", p.head, seg=8)
        box(name + "_ala", (0.06, 0.4, 0.25), (0.27 * sx, 0.02, 0.38), y, p.root, bevel=0.05)
    pel = L.plastic("#b44fe0", 0.5)
    rr = random.Random(3)
    for k in range(14):
        sphere(name + "_rizo", 0.09, (rr.uniform(-0.2, 0.2), rr.uniform(-0.15, 0.2), 0.36 + rr.uniform(0, 0.12)), pel, p.head, seg=8)
    p.legs = []
    for sx in (-1, 1):
        lg = empty(name + "_pata_piv", (0.12 * sx, 0.05, 0.14), p.root)
        box(name + "_pata", (0.06, 0.06, 0.14), (0, 0, -0.07), L.plastic("#ff7b1c", 0.3), lg)
        box(name + "_pie", (0.16, 0.2, 0.03), (0, -0.06, -0.14), L.plastic("#ff7b1c", 0.3), lg)
        p.legs.append(lg)

    def waddle(f0, f1, p0, p1):
        key(p.root, "location", f0, p0, interp="LINEAR")
        key(p.root, "location", f1, p1, interp="LINEAR")
        f, k = f0, 0
        while f < f1:
            key(p.root, "rotation_euler", f, (0, 0.18 if k % 2 else -0.18, yaw))
            for i, lg in enumerate(p.legs):
                key(lg, "rotation_euler", f, (0.5 if (k + i) % 2 else -0.5, 0, 0))
            f += 5
            k += 1
        key(p.root, "rotation_euler", f1 + 2, (0, 0, yaw))

    p.waddle = waddle
    return p


def pluma(name, parent, loc=(0, 0, 0)):
    g = empty(name, loc, parent)
    box(name + "_tallo", (0.02, 0.02, 0.5), (0, 0, 0.25), "#f4f4f4", g)
    sphere(name + "_pluma", 0.12, (0, 0, 0.42), "#ff9fd0", g, scale=(0.45, 0.2, 1.5), seg=10)
    return g


def cascara(name, loc):
    g = empty(name, loc)
    m = L.plastic("#ffe14a", 0.4)
    for k in range(3):
        a = k * 2.1
        box(name + "_tira", (0.08, 0.28, 0.03), (0.1 * math.cos(a), 0.1 * math.sin(a), 0.02), m, g, rot=(0, 0, a + math.pi / 2), bevel=0.01)
    return g


def tablero(name, loc, title, values, parent=None, size=1.0, rot=(math.pi / 2, 0, 0), col="#ff4040"):
    """Tablero digital con título y números. Devuelve (grupo, {valor: objeto})."""
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    box(name + "_marco", (3.0 * size, 1.5 * size, 0.2), (0, 0, -0.12), "#14141b", g, bevel=0.04)
    box(name + "_borde", (3.15 * size, 1.65 * size, 0.12), (0, 0, -0.2), L.plastic(GOLD, 0.3), g, bevel=0.03)
    C.text(name + "_titulo", title, (0, 0.38 * size, 0.0), 0.32 * size, "#ffd23f", g, emit=2.5, rot=(0, 0, 0))
    out = {}
    for v in values:
        t = C.text(f"{name}_{v}", v, (0, -0.32 * size, 0.0), 0.62 * size, col, g, emit=3.0, rot=(0, 0, 0))
        t.scale = (0, 0, 0)
        out[v] = t
    return g, out


def mostrar(vals, f, which):
    for v, o in vals.items():
        key(o, "scale", f, (1, 1, 1) if v == which else (0, 0, 0), interp="CONSTANT")


def cartel_palo(name, parent, textos, loc=(0, -0.1, -W + 0.1)):
    """Cartel redondo en un palo (para la mano). Devuelve {texto: objeto}."""
    g = empty(name, loc, parent)
    g.rotation_euler = (-1.45, 0, 0)
    box(name + "_palo", (0.05, 0.05, 0.9), (0, 0, 0.3), L.wood("#b27440", "#7e4c27", 2.0), g)
    pal = cyl(name + "_disco", 0.36, 0.05, (0, 0, 0.9), L.plastic("#f4f1e6", 0.5), g, rot=(math.pi / 2, 0, 0), verts=24)
    out = {}
    for t in textos:
        o = C.text(f"{name}_{t}", t, (0, -0.04, 0.86), 0.16 if len(t) > 3 else 0.32, "#8e1c2b", g, depth=0.01)
        o.scale = (0, 0, 0)
        out[t] = o
    return out


def lluvia_monedas(name, center, size, f0, f1, n=140, height=9.0, seed=4, ground=0.02):
    """Monedas que caen girando y se quedan en el piso."""
    rr = random.Random(seed)
    m = mat(GOLD, 0.25, metal=0.85)
    for i in range(n):
        x = center[0] + rr.uniform(-size[0] / 2, size[0] / 2)
        y = center[1] + rr.uniform(-size[1] / 2, size[1] / 2)
        o = cyl(f"{name}{i}", 0.13, 0.035, (x, y, height), m, rot=(0, 0, 0), verts=14)
        fs = f0 + int((f1 - f0) * rr.random() * 0.85)
        dur = rr.randint(14, 26)
        key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
        key(o, "scale", fs, (1, 1, 1), interp="CONSTANT")
        key(o, "location", fs, (x, y, height + rr.uniform(-2, 2)), interp="LINEAR")
        key(o, "location", fs + dur, (x, y, ground + rr.uniform(0, 0.25)), interp="CONSTANT")
        key(o, "rotation_euler", fs, (rr.uniform(0, 3), rr.uniform(0, 3), 0), interp="LINEAR")
        key(o, "rotation_euler", fs + dur, (rr.uniform(8, 14), rr.uniform(4, 9), 0), interp="CONSTANT")
        key(o, "rotation_euler", fs + dur + 1, (rr.uniform(-0.2, 0.2), rr.uniform(-0.2, 0.2), rr.uniform(0, 6)), interp="CONSTANT")


def chorro_monedas(name, origin, direction, f0, f1, n=90, seed=9, spread=1.6, dist=7.0):
    """Monedas que salen disparadas en arco desde un punto (la puerta del banco, la cabeza de alguien)."""
    rr = random.Random(seed)
    m = mat(GOLD, 0.25, metal=0.85)
    dx, dy = direction
    for i in range(n):
        o = cyl(f"{name}{i}", 0.12, 0.035, origin, m, verts=14)
        fs = f0 + int((f1 - f0) * rr.random())
        d = rr.uniform(0.3, 1.0) * dist
        side = rr.uniform(-spread, spread)
        end = (origin[0] + dx * d - dy * side, origin[1] + dy * d + dx * side, 0.03 + rr.uniform(0, 0.2))
        mid = ((origin[0] + end[0]) / 2, (origin[1] + end[1]) / 2, origin[2] + rr.uniform(1.0, 2.6))
        dur = rr.randint(10, 18)
        key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
        key(o, "scale", fs, (1, 1, 1), interp="CONSTANT")
        key(o, "location", fs, origin, interp="LINEAR")
        key(o, "location", fs + dur // 2, mid, interp="LINEAR")
        key(o, "location", fs + dur, end, interp="CONSTANT")
        key(o, "rotation_euler", fs, (0, 0, 0), interp="LINEAR")
        key(o, "rotation_euler", fs + dur, (rr.uniform(6, 12), rr.uniform(3, 8), 0), interp="CONSTANT")
        key(o, "rotation_euler", fs + dur + 1, (0, 0, rr.uniform(0, 6)), interp="CONSTANT")


def moneda_pop(name, f, origin, up=1.3, keep=False):
    """La moneda del ¡cling!: salta desde 'origin', gira y desaparece."""
    o = moneda(name, origin, r=0.2)
    key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
    key(o, "scale", f, (0.2, 0.2, 0.2))
    key(o, "scale", f + 4, (1.25, 1.25, 1.25))
    key(o, "scale", f + 7, (1, 1, 1))
    key(o, "location", f, origin)
    key(o, "location", f + 10, (origin[0], origin[1], origin[2] + up))
    key(o, "rotation_euler", f, (math.pi / 2, 0, 0))
    key(o, "rotation_euler", f + 24, (math.pi / 2, 0, 4 * math.pi))
    if not keep:
        key(o, "scale", f + 26, (1, 1, 1))
        key(o, "scale", f + 30, (0, 0, 0))
    return o


def confeti(name, origin, f, n=70, seed=2, power=2.2):
    rr = random.Random(seed)
    cols = ["#e8322e", "#ffd23f", "#2eae5a", "#1f6fd1", "#ff7b1c", "#ff4f7b", "#c86bff"]
    mats = [L.plastic(c, 0.3) for c in cols]
    for i in range(n):
        o = box(f"{name}{i}", (0.07, 0.07, 0.012), origin, mats[i % 7])
        a = rr.uniform(0, 2 * math.pi)
        r = rr.uniform(0.4, 1.0) * power
        top = (origin[0] + math.cos(a) * r * 0.6, origin[1] + math.sin(a) * r * 0.6 - 0.6, origin[2] + rr.uniform(0.4, 1.2))
        end = (origin[0] + math.cos(a) * r, origin[1] + math.sin(a) * r - 0.8, rr.uniform(0.0, 0.2))
        key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
        key(o, "scale", f, (1, 1, 1), interp="CONSTANT")
        key(o, "location", f, origin, interp="LINEAR")
        key(o, "location", f + 6, top)
        key(o, "location", f + 6 + rr.randint(24, 40), end)
        key(o, "rotation_euler", f, (0, 0, 0))
        key(o, "rotation_euler", f + 40, (rr.uniform(4, 10), rr.uniform(4, 10), rr.uniform(0, 6)))


# ================================================================ escenarios
def _pila(name, loc, n, parent=None, seed=0):
    rr = random.Random(seed)
    m = mat(GOLD, 0.25, metal=0.85)
    for k in range(n):
        cyl(f"{name}{k}", 0.13, 0.035, (loc[0] + rr.uniform(-0.01, 0.01), loc[1] + rr.uniform(-0.01, 0.01), loc[2] + 0.02 + k * 0.036),
            m, parent, verts=14)


def _maceta(name, loc, parent=None, seed=0):
    g = empty(name, loc, parent)
    cyl(name + "_maceta", 0.28, 0.5, (0, 0, 0.25), L.plastic("#b5553c", 0.6), g, verts=14)
    rr = random.Random(seed)
    for k in range(5):
        sphere(name + "_hoja", rr.uniform(0.25, 0.35), (rr.uniform(-0.15, 0.15), rr.uniform(-0.15, 0.15), 0.75 + rr.uniform(0, 0.4)),
               L.leaf(), g, seg=10)
    return g


def banco_interior(name, origin):
    """Banco de la Risa por dentro: mostrador con 3 ventanillas, bóveda redonda, tablero de deuda, reloj, fila."""
    ox, oy, oz = origin
    g = C.room(name, origin, (14, 10, 4.4), wall="#efe3c4", floor=C.floor_tiles("#efe8dc", "#2f5d46", 1.2), wainscot="#2f5d46")
    wood = L.wood("#6b3e22", "#4a2814", 2.0)
    brass = mat("#d4a537", 0.25, metal=0.8)
    box(name + "_mostrador", (11, 0.8, 1.15), (0, 1.6, 0.575), wood, g, bevel=0.03)
    box(name + "_mostrador_tapa", (11.2, 0.95, 0.08), (0, 1.6, 1.19), L.plastic("#2f5d46", 0.3), g, bevel=0.02)
    for k, x in enumerate((-3.4, 0.0, 3.4)):
        for sx in (-1, 1):
            box(name + "_poste", (0.08, 0.08, 1.3), (x + 1.25 * sx, 1.45, 1.88), brass, g)
        box(name + "_arco", (2.6, 0.12, 0.12), (x, 1.45, 2.55), brass, g)
        for b in range(6):
            box(name + "_barrote", (0.025, 0.025, 1.3), (x - 1.0 + b * 0.4, 1.42, 1.88), brass, g)
        box(name + "_hueco", (0.8, 0.05, 0.35), (x, 1.43, 1.4), mat("#2a2a2a", 0.8), g)
        C.text(name + f"_vent{k}", ("DEPÓSITOS", "CAJA", "DEUDAS")[k], (x, 1.36, 2.72), 0.2, "#2f5d46", g, emit=0.0)
        _pila(name + f"_pila{k}", (x + 0.7, 1.2, 1.24), 9 + k * 3, g, seed=k)
    C.text(name + "_letrero", "BANCO DE LA RISA", (0, 4.86, 3.7), 0.55, "#d4a537", g, emit=0.6, depth=0.05)
    # bóveda redonda en la pared del fondo (a la derecha)
    vault = empty(name + "_boveda", (5.0, 4.88, 1.75), g)
    vault.rotation_euler = (math.pi / 2, 0, 0)
    cyl(name + "_boveda_aro", 1.55, 0.2, (0, 0, 0.0), mat("#8d9199", 0.3, metal=0.9), vault, verts=40)
    door = empty(name + "_boveda_puerta", (0, 0, -0.12), vault)
    cyl(name + "_boveda_disco", 1.35, 0.18, (0, 0, 0), mat("#a8acb4", 0.25, metal=0.9), door, verts=40)
    rueda = empty(name + "_boveda_rueda", (0, 0, -0.14), door)
    for k in range(4):
        box(name + "_rayo", (1.3, 0.08, 0.08), (0, 0, 0), brass, rueda, rot=(0, 0, k * math.pi / 4))
    cyl(name + "_centro", 0.16, 0.1, (0, 0, 0), brass, rueda, verts=16)
    # tablero de deuda en la pared del fondo (izquierda)
    tab, vals = tablero(name + "_tablero", (-4.6, 4.75, 3.0), "DEUDA DE JC", ["999", "1000", "0"], g, size=0.9)
    # reloj de pared
    import isla_abuela as A
    rel = A.reloj_pared(name + "_reloj", (-1.8, 4.86, 3.65), g, size=0.55)
    # fila con cordón de terciopelo
    for k in range(5):
        x = -5.6 + k * 1.3
        cyl(name + "_poste_fila", 0.05, 1.0, (x, -1.0, 0.5), brass, g, verts=10)
        sphere(name + "_bola_fila", 0.08, (x, -1.0, 1.02), brass, g, seg=10)
        if k < 4:
            box(name + "_cordon", (1.3, 0.06, 0.06), (x + 0.65, -1.0, 0.88), L.plastic("#8e1c2b", 0.4), g)
    for k, (x, y) in enumerate(((-6.4, 4.2), (6.4, 4.2), (-6.4, -3.6), (6.4, -3.6))):
        _maceta(name + f"_maceta{k}", (x, y, 0), g, seed=k)
    for x in (-6.0, 6.0):
        box(name + "_columna", (0.6, 0.6, 4.4), (x, 2.4, 2.2), L.stucco("#f7efdc"), g)
    # ventilador de techo
    fan = empty(name + "_ventilador", (0, -1.0, 4.15), g)
    for k in range(4):
        box(name + "_aspa", (1.4, 0.22, 0.03), (0.7 * math.cos(k * math.pi / 2), 0.7 * math.sin(k * math.pi / 2), 0), L.wood("#8a5a33", "#5e3a1f", 2.0),
            fan, rot=(0, 0, k * math.pi / 2))
    cyl(name + "_motor", 0.15, 0.18, (0, 0, 0.05), brass, fan, verts=14)
    return dict(g=g, tablero=vals, reloj=rel, ventilador=fan, puerta_boveda=door, rueda=rueda)


def _casita(name, loc, yaw, w, d, h, wall, roof, seed=0):
    g = empty(name, loc)
    g.rotation_euler = (0, 0, yaw)
    box(name + "_muro", (w, d, h), (0, 0, h / 2), L.stucco(wall), g)
    box(name + "_techo", (w + 0.4, d + 0.4, 0.35), (0, 0, h + 0.17), L.plastic(roof, 0.6), g, bevel=0.06)
    rr = random.Random(seed)
    box(name + "_puerta", (0.9, 0.08, 1.8), (rr.uniform(-w / 4, w / 4), -d / 2 - 0.02, 0.9), L.wood("#7a4b2a", "#5a3520", 2.0), g)
    for k in range(int(w // 1.6)):
        x = -w / 2 + 0.9 + k * 1.6
        for z in ([2.3] if h < 4 else [2.3, h - 1.0]):
            box(name + "_ventana", (0.8, 0.06, 0.8), (x, -d / 2 - 0.03, z), mat("#9fd4ff", 0.1, emit=0.15), g)
            box(name + "_maceta_v", (0.9, 0.2, 0.12), (x, -d / 2 - 0.1, z - 0.48), L.plastic(rr.choice(["#e8322e", "#ffd23f", "#ff7eb6"]), 0.5), g)
    return g


def plaza(name, origin):
    """Plaza del pueblo: tarima del Concurso de Seriedad, tablero de deuda, guirnaldas, casitas, fachada del banco."""
    ox, oy, oz = origin
    g = empty(name, origin)
    box(name + "_suelo", (70, 70, 0.1), (0, 0, -0.05), L.flagstone(), g)
    # tarima
    box(name + "_tarima", (8, 4, 0.7), (0, 6.0, 0.35), L.wood("#b27440", "#7e4c27", 3.0), g, bevel=0.03)
    box(name + "_tarima_frente", (8.05, 0.06, 0.6), (0, 3.98, 0.33), L.stripes("#e8322e", "#ffd23f", 6.0, axis="X"), g)
    for k in range(3):
        box(name + "_escalon", (1.4, 0.4, 0.23 * (k + 1)), (-3.2, 3.6 - (2 - k) * 0.4 + 0.4, 0.115 * (k + 1)), L.wood("#a8693a", "#7e4c27", 3.0), g)
    box(name + "_telon", (8, 0.2, 4.2), (0, 8.1, 2.8), L.stripes("#8e1c2b", "#6e1220", 10.0, axis="X"), g)
    for sx in (-1, 1):
        box(name + "_telon_poste", (0.3, 0.3, 5.0), (4.1 * sx, 8.0, 2.5), L.wood("#6b3e22", "#4a2814", 2.0), g)
    box(name + "_letrero_fondo", (6.6, 0.12, 1.1), (0, 7.95, 4.35), L.plastic("#14141b", 0.5), g, bevel=0.03)
    C.text(name + "_letrero1", "CONCURSO DE", (0, 7.86, 4.55), 0.36, "#ffd23f", g, emit=2.0)
    C.text(name + "_letrero2", "SERIEDAD", (0, 7.86, 4.08), 0.46, "#ffffff", g, emit=2.0)
    tab, vals = tablero(name + "_tablero", (4.6, 7.0, 2.6), "DEUDA DE JC", ["999", "1000", "0"], g, size=0.85)
    box(name + "_tablero_poste", (0.15, 0.15, 2.2), (4.6, 7.15, 1.1), "#14141b", g)
    # mesa del jurado
    box(name + "_jurado", (2.4, 0.9, 0.85), (6.6, 2.2, 0.42), L.plastic("#1d3a8a", 0.5), g, bevel=0.03)
    C.text(name + "_jurado_txt", "JURADO", (6.6, 1.73, 0.55), 0.24, "#ffffff", g, emit=0.5)
    # guirnaldas y globos
    FE.guirnalda(name + "_guir1", (ox - 4.1, oy + 8.0, oz + 5.0), (ox - 9, oy - 2, oz + 4.2), n=14, parent=None)
    FE.guirnalda(name + "_guir2", (ox + 4.1, oy + 8.0, oz + 5.0), (ox + 9, oy - 2, oz + 4.2), n=14, parent=None)
    for sx in (-1, 1):
        box(name + "_mastil", (0.15, 0.15, 4.4), (9 * sx, -2, 2.2), "#3a3d44", g)
    for k in range(6):
        FE.globo(name + f"_globo{k}", (ox + (-3.8 if k < 3 else 3.8) + (k % 3) * 0.3, oy + 4.2, oz + 0.7),
                 ("#ff4f7b", "#4fd1ff", "#ffd23f", "#06d6a0", "#c86bff", "#ff7b1c")[k], seed=k)
    # casitas alrededor
    casas = [(-14, 16, 0, 7, 5, 5.0, "#ffd9a0", "#c0392b"), (-6, 18, 0, 6, 5, 6.5, "#a8e0d0", "#2f5d46"), (8, 18, 0, 7, 5, 5.0, "#ffc4d6", "#7b3fa0"),
             (16, 15, 0, 6, 5, 7.0, "#fff1b0", "#1d3a8a"), (20, 4, math.pi / 2, 8, 5, 5.5, "#c9e6ff", "#c0392b"),
             (20, -8, math.pi / 2, 7, 5, 6.0, "#ffe0c2", "#2eae5a"), (-6, -20, math.pi, 8, 5, 5.0, "#e0d4ff", "#e8322e"),
             (8, -20, math.pi, 7, 5, 6.0, "#d0f0c0", "#1d3a8a")]
    for k, (x, y, yw, w, d, h, wc, rc) in enumerate(casas):
        _casita(name + f"_casa{k}", (ox + x, oy + y, 0), yw, w, d, h, wc, rc, seed=k)
    for k, (x, y) in enumerate(((-10, 10), (10, 10), (-11, -8), (12, -12), (-2, -14), (14, 0))):
        C.tree(name + f"_arbol{k}", (ox + x, oy + y, 0), h=3.6, seed=k)
    for k, (x, y) in enumerate(((-7, -6), (7, -6), (-7, 2), (7, 2))):
        C.street_lamp(name + f"_farol{k}", (ox + x, oy + y, 0), yaw=0.0)
    for k, (x, y, yw) in enumerate(((-9, -10, 0.0), (9, -10, 0.0))):
        C.bench(name + f"_banca{k}", (ox + x, oy + y, 0), yaw=yw)
    FE.puesto(name + "_puesto", (ox + 13, oy - 4, 0), math.pi / 2 + 0.3, "#ff4f7b", "#ffffff")
    # fachada del Banco de la Risa (lado oeste, mirando a +X)
    b = empty(name + "_banco", (ox - 13.0, oy - 2.0, 0))
    box(name + "_banco_muro", (0.8, 9, 7), (0, 0, 3.5), L.stucco("#efe3c4"), b)
    box(name + "_banco_frontón", (1.2, 9.6, 1.0), (0.2, 0, 7.3), L.stucco("#f7efdc"), b)
    for k in range(4):
        cyl(name + "_banco_col", 0.3, 5.4, (0.9, -3.6 + k * 2.4, 2.7), L.stucco("#f7efdc"), b, verts=16)
    box(name + "_banco_escalon", (2.4, 9, 0.3), (1.2, 0, 0.15), L.stucco("#e0d4bc"), b)
    puerta_i = empty(name + "_banco_puerta_i", (0.45, -1.1, 0), b)
    puerta_d = empty(name + "_banco_puerta_d", (0.45, 1.1, 0), b)
    box(name + "_puerta_i", (0.12, 1.1, 2.8), (0, 0.55, 1.4), L.wood("#6b3e22", "#4a2814", 2.0), puerta_i)
    box(name + "_puerta_d", (0.12, 1.1, 2.8), (0, -0.55, 1.4), L.wood("#6b3e22", "#4a2814", 2.0), puerta_d)
    box(name + "_banco_hueco", (0.1, 2.2, 2.8), (0.38, 0, 1.4), mat("#2a1d10", 0.9), b)
    C.text(name + "_banco_txt", "BANCO DE LA RISA", (0.62, 0, 6.0), 0.62, "#d4a537", b, rot=(math.pi / 2, 0, math.pi / 2), emit=0.6, depth=0.05)
    moneda(name + "_banco_moneda", (0.65, 0, 4.6), b, r=0.7, rot=(math.pi / 2, 0, math.pi / 2))
    for k, y in enumerate((-3.6, 3.6)):
        box(name + "_banco_vent", (0.06, 1.2, 1.6), (0.43, y * 0.65, 2.0), mat("#9fd4ff", 0.1, emit=0.15), b)
    return dict(g=g, tablero=vals, banco=b, puerta_i=puerta_i, puerta_d=puerta_d)


def letrero_pueblo(name, loc, yaw=0.0, txt1="PUEBLO", txt2="DE AL LADO"):
    g = empty(name, loc)
    g.rotation_euler = (0, 0, yaw)
    box(name + "_poste", (0.12, 0.12, 2.4), (0, 0, 1.2), L.wood("#b27440", "#7e4c27", 2.0), g)
    box(name + "_tabla", (2.2, 0.1, 0.9), (0, -0.06, 2.2), L.plastic("#2eae5a", 0.5), g, bevel=0.03)
    C.text(name + "_t1", txt1, (0, -0.12, 2.32), 0.26, "#ffffff", g, emit=0.3)
    C.text(name + "_t2", txt2, (0, -0.12, 1.98), 0.26, "#ffffff", g, emit=0.3)
    return g
