"""Kit para "Mi sombra se fue de vacaciones": Nico, Pili (6 años), la directora, sombras con maletas, gafas de sol,
sombrero y flotador de patito, perro del vecino, nota, huellas de sombra, autobús de vacaciones con ventanas abiertas,
tablero de la estación, parque con río y puente, techos del pueblo y la estación al atardecer. Reutilizable."""
import math
import random

import bpy

from isla_lib import *  # noqa
import isla_look as L
import isla_city as C
import isla_rbx2 as R2
import isla_mascota as M

U, W = R2.U, R2.W
SOMBRA = "#1b1726"
SOMBRA2 = "#272136"


# ================================================================ elenco
def _hairclips(av):
    for sx in (-1, 1):
        box(av.name + "_gancho", (0.1, 0.05, 0.06), (0.2 * sx, -0.27, 0.3), L.plastic("#ffd23f", 0.3), av.head, bevel=0.02, rot=(0, 0, 0.4 * sx))


def _whistle_lanyard(av):
    for k in range(7):
        a = math.pi * (0.1 + 0.8 * k / 6)
        sphere(av.name + "_cordon", 0.022, (0.24 * math.cos(a), -0.225, 0.4 - 0.24 * math.sin(a)), "#e8322e", av.torso, seg=6)
    cyl(av.name + "_pito", 0.04, 0.1, (0, -0.25, 0.12), L.plastic("#c3c8cf", 0.2), av.torso, rot=(0, math.pi / 2, 0), verts=10)


R2.OUTFITS.update({
    # Nico: camiseta de rayas naranja (color firma), short azul, rulos castaños
    "nico": dict(R2.OUTFITS["nico"]),
    # Pili: vestido morado de puntos, coletas con ganchos amarillos (silueta: dos moños), tenis amarillos
    "pili": dict(skin="#f3c48c", shirt=("dress", "#8b5cf6", "#ffffff", "#ffd23f"), sleeve=("plain", "#8b5cf6"), short_sleeve=True,
                 pants=("shorts", "#5b3fc4"), shoe="#ffd23f", sole="#ffffff", hair=("buns", "#7a4b2a"), extras=[_hairclips]),
    # el profe: suéter verde y pito
    "profe": dict(skin="#c98b5a", shirt=("polo", "#2e8b57", "#ffffff", "#ffd23f"), sleeve=("plain", "#2e8b57"),
                  pants=("formal", "#3a3a46"), shoe="#1e1e1e", sole="#1e1e1e", hair=("messy", "#2a1a12"), extras=[_whistle_lanyard]),
    # la directora: chaqueta vinotinto, gafas redondas, moño
    "directora": dict(skin="#a86b45", shirt=("jacket", "#8e244d", "#ffffff", "#ffd23f"), sleeve=("plain", "#8e244d"),
                      pants=("formal", "#2b2b33"), shoe="#1e1e1e", sole="#1e1e1e", hair=("buzz", "#1c1209"),
                      extras=[M._topbun, M._round_glasses]),
})


# ================================================================ sombras
def _sunglasses(av):
    m = mat("#0b0a10", 0.12, metal=0.3)
    for sx in (-1, 1):
        box(av.name + "_lente_sol", (0.17, 0.04, 0.11), (0.115 * sx, -0.335, 0.07), m, av.head, bevel=0.03)
        box(av.name + "_brillo", (0.05, 0.01, 0.025), (0.115 * sx - 0.035, -0.358, 0.1), C.glow("#ffffff", 1.2), av.head)
    box(av.name + "_puente_sol", (0.09, 0.03, 0.025), (0, -0.335, 0.09), m, av.head)
    for sx in (-1, 1):
        box(av.name + "_patilla", (0.02, 0.3, 0.025), (0.3 * sx, -0.2, 0.09), m, av.head)


def _beach_hat(av):
    m = L.plastic("#2d263d", 0.8)
    cyl(av.name + "_ala", 0.5, 0.03, (0, 0, 0.3), m, av.head, verts=24)
    cyl(av.name + "_copa", 0.28, 0.2, (0, 0, 0.41), m, av.head, verts=20)
    cyl(av.name + "_cinta", 0.285, 0.05, (0, 0, 0.35), L.plastic("#ff7b1c", 0.5), av.head, verts=20)


def _duck_float(av):
    """Flotador de patito amarillo en la cintura (la sombrita de Pili)."""
    y = L.plastic("#ffd23f", 0.25)
    torus(av.name + "_flotador", 0.5, 0.13, (0, 0, 0.12), y, av.torso, major=28, minor=10)
    sphere(av.name + "_pato_cabeza", 0.14, (0, -0.58, 0.32), y, av.torso, seg=14)
    box(av.name + "_pato_pico", (0.12, 0.1, 0.05), (0, -0.7, 0.3), L.plastic("#ff7b1c", 0.3), av.torso, bevel=0.02)
    for sx in (-1, 1):
        sphere(av.name + "_pato_ojo", 0.022, (0.06 * sx, -0.7, 0.37), "#14141b", av.torso, seg=8)


def maleta(name, av, color="#3a3350", sticker="#ffd23f"):
    """Maleta en la mano derecha."""
    hand = av.shoulders[1]
    g = empty(name, (0, 0.0, -W + 0.02), hand)
    box(name + "_cuerpo", (0.18, 0.62, 0.5), (0, 0, -0.32), L.plastic(color, 0.6), g, bevel=0.04)
    box(name + "_asa", (0.05, 0.18, 0.06), (0, 0, -0.04), "#14141b", g)
    sphere(name + "_sol", 0.07, (0.095, 0.08, -0.28), C.glow(sticker, 0.6), g, scale=(0.3, 1, 1), seg=10)
    box(name + "_banda", (0.19, 0.04, 0.5), (0, -0.18, -0.32), L.plastic("#ff7b1c", 0.5), g)
    return g


def _dark(o):
    """Toda la ropa en tonos de sombra (los ojos siguen blancos para que se lean las caras)."""
    d = dict(o)
    d["skin"] = SOMBRA
    st = o.get("shirt", ("tee", SOMBRA))
    d["shirt"] = (st[0], SOMBRA2, SOMBRA, SOMBRA2)
    sl = o.get("sleeve", ("plain", SOMBRA2))
    d["sleeve"] = (sl[0], SOMBRA2, SOMBRA)
    pt = o.get("pants", ("jeans", SOMBRA))
    d["pants"] = (pt[0], SOMBRA, SOMBRA2)
    d["shoe"], d["sole"] = SOMBRA, SOMBRA2
    if "hair" in o:
        d["hair"] = (o["hair"][0], "#100d18")
    d["extras"] = []
    return d


def make_sombra(base, name, scale=1.0, glasses=True, hat=False, duck=False, suitcase=True, seed=0):
    """Una sombra con forma de `base` (clave de OUTFITS o un dict), lista para irse de vacaciones."""
    o = _dark(R2.OUTFITS[base] if isinstance(base, str) else base)
    ex = []
    if glasses:
        ex.append(_sunglasses)
    if hat:
        ex.append(_beach_hat)
    if duck:
        ex.append(_duck_float)
    o["extras"] = ex
    av = R2.RobloxAvatar2(name, o, scale=scale)
    av.maleta = maleta(name + "_maleta", av, color=("#3a3350", "#2f2a44", "#433a5c")[seed % 3]) if suitcase else None
    for ob in objects_of(av):
        ob.visible_shadow = False  # una sombra no tiene sombra
    return av


def sombra_extra(i, scale=None):
    rr = random.Random(300 + i)
    hair = rr.choice(["messy", "swoop", "curly", "ponytail", "long", "buzz", "buns"])
    o = dict(skin=SOMBRA, shirt=(rr.choice(["tee", "hoodie", "jacket", "dress", "polo"]), SOMBRA2), sleeve=("plain", SOMBRA2),
             short_sleeve=rr.random() < 0.5, pants=(rr.choice(["jeans", "shorts", "formal", "joggers"]), SOMBRA), hair=(hair, "#100d18"))
    return make_sombra(o, f"sombra{i}", scale=scale or rr.uniform(0.75, 1.1), glasses=rr.random() < 0.8, hat=rr.random() < 0.35, seed=i)


def objects_of(av):
    out = []

    def walk(o):
        out.append(o)
        for c in o.children:
            walk(c)
    walk(av.root)
    return [o for o in out if o.type == "MESH"]


def sin_sombra(avs, f, on=False):
    """Apaga (o vuelve a prender) la sombra proyectada de personajes enteros desde el fotograma f."""
    for av in avs:
        for ob in objects_of(av):
            ob.visible_shadow = on
            ob.keyframe_insert("visible_shadow", frame=f)
            for fc in _fc_list(ob):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def _fc_list(ob):
    import isla_lib
    return isla_lib._fcurves(ob)


# ================================================================ animación
def bailar(av, f0, f1, feo=True, seed=0, yaw=0.0):
    """Baile: brazos arriba/afuera, caderas, giros. feo=True: torpe, a destiempo y con brazos de molino."""
    rr = random.Random(seed)
    L_, R_ = av.shoulders
    step = 7 if feo else 6
    f = f0
    k = 0
    while f < f1:
        if feo:
            a = (rr.uniform(-2.8, 0.4), rr.uniform(-0.3, 2.6), 0)
            b = (rr.uniform(-2.8, 0.4), rr.uniform(-2.6, 0.3), 0)
        else:
            a = (0, 2.4 if k % 2 else 0.9, 0)
            b = (0, -0.9 if k % 2 else -2.4, 0)
        key(L_, "rotation_euler", f, a)
        key(R_, "rotation_euler", f, b)
        for i, hp in enumerate(av.hips):
            key(hp, "rotation_euler", f, ((0.5 if (k + i) % 2 else -0.3) * (1.3 if feo else 0.7), 0, 0))
        key(av.root, "rotation_euler", f, (0, (0.18 if k % 2 else -0.18) * (1.6 if feo else 1.0), yaw + (0.45 if k % 2 else -0.45)))
        key(av.neck, "rotation_euler", f, (0, (0.25 if k % 2 else -0.25), 0))
        f += step + (rr.randint(-2, 3) if feo else 0)
        k += 1
    for o in (L_, R_, av.neck, *av.hips):
        key(o, "rotation_euler", f1 + 4, (0, 0, 0))
    key(av.root, "rotation_euler", f1 + 4, (0, 0, yaw))


def saludar(av, f0, f1):
    """Mueve la mano derecha arriba (adiós)."""
    R_ = av.shoulders[1]
    f = f0
    k = 0
    while f < f1:
        key(R_, "rotation_euler", f, (0, -2.5 - (0.35 if k % 2 else -0.15), 0))
        f += 6
        k += 1
    key(R_, "rotation_euler", f1 + 5, (0, 0, 0))


# ================================================================ objetos
def nota(name, loc, parent=None, rot=(0, 0, 0)):
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    box(name + "_papel", (0.42, 0.3, 0.005), (0, 0, 0.003), mat("#fffaf0", 0.85), g)
    for k, (s, sz) in enumerate((("IR SIEMPRE DETRÁS", 0.045), ("DE TI ES ABURRIDO", 0.045), ("— tu sombra 😎", 0.035))):
        C.text(name + f"_t{k}", s.replace("😎", ""), (0, 0.07 - k * 0.07, 0.008), sz, "#2b2d42" if k < 2 else "#6b5bd6", g, rot=(0, 0, 0))
    return g


def perro(name, loc, yaw=0.0, color="#c98b5a", spot="#ffffff"):
    """Perro de bloques con cola que se mueve. Devuelve objeto con .root, .tail, .head, .legs"""
    class Dog:
        pass
    d = Dog()
    d.root = empty(name, loc)
    d.root.rotation_euler = (0, 0, yaw)
    b = L.plastic(color, 0.6)
    box(name + "_cuerpo", (0.42, 0.85, 0.4), (0, 0, 0.52), b, d.root, bevel=0.06)
    box(name + "_mancha", (0.43, 0.3, 0.25), (0, 0.15, 0.6), L.plastic(spot, 0.6), d.root, bevel=0.05)
    d.head = empty(name + "_cuello", (0, -0.42, 0.72), d.root)
    box(name + "_cabeza", (0.38, 0.38, 0.36), (0, -0.12, 0.08), b, d.head, bevel=0.07)
    box(name + "_hocico", (0.2, 0.2, 0.15), (0, -0.36, 0.0), L.plastic(spot, 0.6), d.head, bevel=0.04)
    sphere(name + "_nariz", 0.05, (0, -0.47, 0.05), "#14141b", d.head, seg=10)
    for sx in (-1, 1):
        sphere(name + "_ojo", 0.035, (0.1 * sx, -0.31, 0.15), "#14141b", d.head, seg=10)
        box(name + "_oreja", (0.1, 0.06, 0.22), (0.18 * sx, -0.05, 0.22), L.plastic("#7a4b2a", 0.6), d.head, bevel=0.03, rot=(0, 0.35 * sx, 0))
    box(name + "_lengua", (0.08, 0.06, 0.02), (0, -0.44, -0.09), "#ff6b8b", d.head)
    d.tail = empty(name + "_cola_piv", (0, 0.42, 0.66), d.root)
    box(name + "_cola", (0.08, 0.08, 0.32), (0, 0.04, 0.15), b, d.tail, rot=(-0.5, 0, 0), bevel=0.03)
    d.legs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = empty(name + "_pata_piv", (0.13 * sx, 0.3 * sy, 0.36), d.root)
            box(name + "_pata", (0.12, 0.12, 0.36), (0, 0, -0.18), b, p, bevel=0.02)
            d.legs.append(p)

    def wag(f0, f1, speed=3):
        f = f0
        k = 0
        while f < f1:
            key(d.tail, "rotation_euler", f, (0, 0, 0.6 if k % 2 else -0.6))
            f += speed
            k += 1

    def trot(f0, f1, speed=4):
        f = f0
        k = 0
        while f < f1:
            for i, p in enumerate(d.legs):
                key(p, "rotation_euler", f, (0.45 if (k + i) % 2 else -0.45, 0, 0))
            f += speed
            k += 1
        for p in d.legs:
            key(p, "rotation_euler", f1 + 2, (0, 0, 0))

    d.wag, d.trot = wag, trot
    return d


def huellas(name, p0, p1, n=10, parent=None, size=0.22):
    """Huellas de sombra en el piso de p0 a p1 (pies alternados). Devuelve la lista para hacerlas aparecer."""
    out = []
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    yaw = math.atan2(dy, dx) - math.pi / 2
    nx, ny = -math.sin(yaw + math.pi / 2), math.cos(yaw + math.pi / 2)
    m = mat("#120f1c", 0.95)
    for k in range(n):
        t = k / max(1, n - 1)
        side = 0.13 if k % 2 else -0.13
        x = p0[0] + dx * t + nx * side
        y = p0[1] + dy * t + ny * side
        g = empty(name + "_h", (x, y, p0[2] + 0.012), parent)
        g.rotation_euler = (0, 0, yaw)
        box(name + "_planta", (size * 0.55, size, 0.006), (0, 0, 0), m, g, bevel=0.0)
        box(name + "_talon", (size * 0.45, size * 0.4, 0.006), (0, size * 0.72, 0), m, g)
        for o in g.children:
            o.visible_shadow = False
        out.append(g)
    return out


def aparecer(objs, f0, every=3):
    for k, o in enumerate(objs):
        key(o, "scale", 1, (0.001, 0.001, 0.001), interp="CONSTANT")
        key(o, "scale", f0 + k * every, (0.001, 0.001, 0.001))
        key(o, "scale", f0 + k * every + 4, (1, 1, 1))


class Autobus:
    """Autobús de vacaciones a lo largo de Y (frente hacia -Y). Ventanas abiertas: las sombras se ven adentro.
    Asientos en .seats (puntos locales). Se mueve con .root."""

    def __init__(self, name, loc, yaw=0.0, color="#ff7b1c", stripe="#ffd23f"):
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        r = self.root
        body = L.plastic(color, 0.3)
        wh = L.plastic("#f4f1ea", 0.4)
        Lb, Wb = 10.0, 2.7
        box(name + "_bajo", (Wb, Lb, 1.25), (0, 0, 1.05), body, r, bevel=0.1)
        box(name + "_franja", (Wb + 0.02, Lb - 0.4, 0.22), (0, 0, 1.35), L.plastic(stripe, 0.3), r)
        box(name + "_techo", (Wb, Lb, 0.35), (0, 0, 3.05), wh, r, bevel=0.1)
        box(name + "_piso_int", (Wb - 0.2, Lb - 0.2, 0.05), (0, 0, 1.66), "#3a3a46", r)
        for k in range(7):  # pilares entre ventanas
            y = -Lb / 2 + 0.15 + k * (Lb - 0.3) / 6
            for sx in (-1, 1):
                box(name + "_pilar", (0.12, 0.22, 1.2), (sx * (Wb / 2 - 0.06), y, 2.28), body, r)
        box(name + "_frente", (Wb, 0.18, 1.2), (0, -Lb / 2 + 0.09, 2.28), mat("#9ac7e8", 0.05, metal=0.2), r)
        box(name + "_atras", (Wb, 0.18, 1.2), (0, Lb / 2 - 0.09, 2.28), body, r)
        box(name + "_letrero", (2.0, 0.08, 0.36), (0, -Lb / 2 - 0.02, 3.0), "#14141b", r, bevel=0.03)
        C.text(name + "_destino", "VACACIONES", (0, -Lb / 2 - 0.07, 2.93), 0.22, "#ffd23f", r, emit=2.5)
        for sx in (-1, 1):
            C.text(name + "_lado", "VACACIONES", (sx * (Wb / 2 + 0.02), 0.5, 1.02), 0.42, "#ffffff", r,
                   rot=(math.pi / 2, 0, -sx * math.pi / 2), emit=0.2)
            sphere(name + "_sol_lado", 0.28, (sx * (Wb / 2 + 0.02), -2.8, 1.05), C.glow("#ffd23f", 0.8), r, scale=(0.2, 1, 1), seg=14)
            for sy in (-1, 1):
                cyl(name + "_rueda", 0.5, 0.36, (sx * 1.2, sy * 3.2, 0.5), mat("#1e1e1e", 0.7), r, rot=(0, math.pi / 2, 0), verts=20, smooth=True)
                cyl(name + "_rin", 0.25, 0.38, (sx * 1.2, sy * 3.2, 0.5), mat("#c3c8cf", 0.3, metal=0.8), r, rot=(0, math.pi / 2, 0), verts=12)
            box(name + "_faro", (0.45, 0.06, 0.22), (sx * 0.9, -Lb / 2 - 0.01, 0.9), C.glow("#fff6d8", 2.0), r)
        self.door = box(name + "_puerta", (0.06, 1.0, 2.2), (-Wb / 2 - 0.02, -Lb / 2 + 1.0, 1.55), mat("#9ac7e8", 0.05, metal=0.2), r)
        self.seats = [(sx * 0.65, -3.6 + k * 1.45, 1.68) for k in range(6) for sx in (-1, 1)]
        self.L = Lb


def reloj(name, loc, values, parent=None, title="SALIDA", size=1.0, rot=(math.pi / 2, 0, 0)):
    """Tablero de la estación ('SALIDA 5:40'). Devuelve (grupo, {valor: objeto}) para mostrar uno a la vez."""
    g = empty(name, loc, parent)
    g.rotation_euler = (0, 0, 0)
    cyl(name + "_poste", 0.08, 2.6 * size, (0, 0.1, -1.6 * size), mat("#2c3036", 0.4, metal=0.6), g, verts=10)
    box(name + "_marco", (2.4 * size, 0.2, 1.3 * size), (0, 0.12, 0), "#14141b", g, bevel=0.05)
    C.text(name + "_titulo", title, (0, 0.0, 0.33 * size), 0.3 * size, "#ffd23f", g, emit=2.5)
    out = {}
    for v in values:
        t = C.text(f"{name}_{v.replace(':', '')}", v, (0, 0.0, -0.25 * size), 0.68 * size, "#ff4040", g, emit=3.5)
        t.scale = (0, 0, 0)
        out[v] = t
    return g, out


def mostrar(vals, f, which):
    for k, t in vals.items():
        key(t, "scale", f, (1, 1, 1) if k == which else (0, 0, 0), interp="CONSTANT")


# ================================================================ escenarios
def parque_puente(name, origin, seed=4):
    """Parque con camino, árboles, bancas, faroles y un río con puente de arco (el camino pasa por debajo)."""
    ox, oy, oz = origin
    g = empty(name, origin)
    box(name + "_pasto", (90, 90, 0.1), (0, 0, -0.06), L.grass("#7ccf4a", "#4fae3a"), g)
    box(name + "_camino", (2.6, 40, 0.02), (0, -6, 0.0), L.cobble(), g)
    # río a lo largo de X, en y = +8
    box(name + "_rio", (90, 5.0, 0.1), (0, 8, -0.04), L.water("#2a8fc4", "#4fd1e0", 0.6), g)
    for sy in (-1, 1):
        box(name + "_orilla", (90, 0.5, 0.3), (0, 8 + sy * 2.7, 0.05), L.rock("#b8b0a2"), g)
    # puente de arco a lo largo de Y sobre el río
    piv = empty(name + "_puente", (0, 8, 0), g)
    st = L.rock("#d9a066")
    for k in range(11):
        t = k / 10
        y = -4.2 + 8.4 * t
        z = 2.75 + 1.2 * math.sin(math.pi * t)
        box(name + "_tablero", (3.4, 0.9, 0.3), (0, y, z), st, piv, rot=(-0.35 * math.cos(math.pi * t), 0, 0), bevel=0.03)
        for sx in (-1, 1):
            box(name + "_baranda", (0.16, 0.9, 0.55), (1.6 * sx, y, z + 0.4), L.plastic("#e8322e", 0.4), piv)
    for sy in (-1, 1):
        box(name + "_estribo", (3.6, 1.2, 2.75), (0, 5.2 * sy, 1.375), L.rock("#b8b0a2"), piv, bevel=0.05)
    # camino que pasa por debajo, junto al agua
    box(name + "_sendero_rio", (14, 1.3, 0.03), (0, 4.35, 0.04), L.cobble(), g)
    rr = random.Random(seed)
    for k in range(10):
        side = -1 if k % 2 else 1
        C.tree(name + f"_arbol{k}", (ox + side * rr.uniform(5, 12), oy - 20 + k * 3.0, oz), h=rr.uniform(2.8, 3.8), seed=k)
    for k in range(3):
        C.bench(name + f"_banca{k}", (ox + 2.4, oy - 14 + k * 6, oz), yaw=-math.pi / 2)
        C.street_lamp(name + f"_farol{k}", (ox - 2.0, oy - 15 + k * 6, oz), yaw=math.pi / 2)
    for k in range(5):  # flores
        for j in range(6):
            sphere(name + "_flor", 0.09, (ox - 4 - k * 0.6 + rr.uniform(-0.2, 0.2), oy - 8 + j * 0.5, oz + 0.12),
                   ("#ff4f7b", "#ffd23f", "#c86bff", "#ffffff")[(k + j) % 4], seg=8)
    return g


def techos(name, origin, n=4):
    """Fila de techos planos de casas bajas, con chimeneas, antenas, tanques y ropa colgada."""
    ox, oy, oz = origin
    g = empty(name, origin)
    cols = ("#ffd6a5", "#bde0fe", "#ffc8dd", "#caffbf", "#fdffb6")
    rr = random.Random(11)
    tops = []
    for k in range(n):
        h = 5.5 + (k % 2) * 0.6
        x = k * 5.6
        box(name + "_casa", (5.0, 6.0, h), (x, 0, h / 2), L.stucco(cols[k % 5]), g, bevel=0.03)
        box(name + "_techo", (5.2, 6.2, 0.25), (x, 0, h + 0.12), C.concrete("#c9c6bf"), g)
        for sx in (-1, 1):
            box(name + "_parapeto", (0.2, 6.2, 0.45), (x + sx * 2.5, 0, h + 0.45), L.stucco(cols[k % 5]), g)
        box(name + "_chimenea", (0.6, 0.6, 1.0), (x + 1.4, 1.8, h + 0.6), L.plastic("#b5553c", 0.6), g, bevel=0.03)
        cyl(name + "_tanque", 0.5, 0.9, (x - 1.4, 2.0, h + 0.7), L.plastic("#2f6fdc", 0.4), g, verts=16, smooth=True)
        cyl(name + "_antena", 0.03, 1.6, (x - 0.5, -2.2, h + 1.0), "#c3c8cf", g, verts=6)
        for j in range(4):
            box(name + "_ventana", (0.9, 0.05, 1.0), (x - 1.5 + j * 1.0, -3.02, h * 0.6 + (j % 2) * 0.0), C.glow("#bfe3ff", 0.3), g)
        tops.append((ox + x, oy, oz + h + 0.25))
    for k in range(6):  # ropa colgada
        box(name + "_ropa", (0.4, 0.03, 0.5), (2.8 + k * 0.5, 2.8, 6.9), ("#ff4f7b", "#ffd23f", "#4fd1ff")[k % 3], g)
    cyl(name + "_cuerda", 0.01, 3.2, (4.0, 2.8, 7.15), "#f4f4f4", g, rot=(0, math.pi / 2, 0), verts=6)
    return g, tops


def estacion(name, origin):
    """Estación de buses al atardecer: andén con techo, bancas, tablero de salida, árboles y casas al fondo."""
    ox, oy, oz = origin
    g = empty(name, origin)
    box(name + "_piso", (90, 90, 0.1), (0, 0, -0.06), C.asphalt(), g)
    box(name + "_anden", (8.0, 26, 0.3), (-6.0, 2, 0.15), C.concrete("#d8d4cc"), g)
    box(name + "_borde", (0.3, 26, 0.32), (-1.9, 2, 0.16), L.plastic("#ffd23f", 0.5), g)
    for k in range(6):
        box(name + "_linea", (0.2, 2.0, 0.01), (2.0, -10 + k * 4.5, 0.01), "#ffffff", g)
    # techo del andén
    roof = L.plastic("#2f6fdc", 0.4)
    box(name + "_techo", (7.0, 22, 0.25), (-6.0, 2, 4.2), roof, g, bevel=0.05, rot=(0, -0.06, 0))
    for k in range(5):
        for sx in (-1, 1):
            cyl(name + "_columna", 0.12, 4.0, (-6.0 + sx * 3.0, -7 + k * 4.5, 2.2), mat("#f4f4f4", 0.4), g, verts=12)
    C.text(name + "_nombre", "ESTACIÓN", (-6.0, -9.05, 3.75), 0.55, "#ffffff", g, emit=0.6)
    box(name + "_nombre_fondo", (3.6, 0.1, 0.8), (-6.0, -9.0, 3.8), "#14141b", g, bevel=0.03)
    for k in range(4):
        C.bench(name + f"_banca{k}", (ox - 8.6, oy - 5 + k * 4.5, oz + 0.3), yaw=-math.pi / 2)
    C.trash_can(name + "_caneca", (ox - 8.8, oy + 13, oz + 0.3))
    # casas y árboles al fondo
    cols = (("#ffd6a5", "#ff7b1c"), ("#bde0fe", "#2f6fdc"), ("#ffc8dd", "#ff4f7b"), ("#caffbf", "#2eae5a"))
    for k in range(6):
        wall, acc = cols[k % 4]
        C.apartment_building(name + f"_casa{k}", (ox - 22, oy - 20 + k * 9.5, oz), floors=2 + k % 2, w=8.0, d=7.0, wall=wall,
                             accent=acc, detailed_floors=2, yaw=math.pi / 2)
        C.apartment_building(name + f"_casaB{k}", (ox + 16, oy - 20 + k * 9.5, oz), floors=2 + (k + 1) % 2, w=8.0, d=7.0,
                             wall=cols[(k + 2) % 4][0], accent=cols[(k + 2) % 4][1], detailed_floors=2, yaw=-math.pi / 2)
    for k in range(7):
        C.tree(name + f"_arbol{k}", (ox + 9.5, oy - 18 + k * 6, oz), h=3.2, seed=k)
        C.street_lamp(name + f"_farol{k}", (ox + 8.0, oy - 15 + k * 6, oz), yaw=-math.pi / 2, on=0.0)
    return g
