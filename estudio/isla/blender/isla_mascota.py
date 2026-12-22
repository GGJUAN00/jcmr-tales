"""Kit para "Mi mascota crece con cada mentira": Leo, mamá, la señora de la tienda, dragones animados,
tienda de las 3:33, salón, patio del colegio y casa. Reutilizable en otras historias."""
import math
import random

import bpy

from isla_lib import *  # noqa
import isla_look as L
import isla_city as C
import isla_rbx2 as R2
from isla_vida import _noise, rebote


# ================================================================ personajes
def _spikes(av, color="#2a1a12"):
    """Pelo en picos altos (Leo): la silueta más alta del salón."""
    import isla_pelo
    isla_pelo.picos(av, color)


def _team10(av):
    """Chaqueta de equipo: número 10 en la espalda y cadena dorada."""
    C.text(av.name + "_10", "10", (0, 0.29, 0.12), 0.34, "#ffffff", av.torso, rot=(math.pi / 2, 0, math.pi), depth=0.03)
    gold = L.plastic("#e8b923", 0.2)
    for k in range(9):
        a = math.pi * (0.15 + 0.7 * k / 8)
        sphere(av.name + "_cadena", 0.03, (0.26 * math.cos(a), -0.225, 0.41 - 0.2 * math.sin(a)), gold, av.torso, seg=8)


def _topbun(av, color="#3b2414"):
    import isla_pelo
    isla_pelo.monyo(av, color)


def _earrings(av, color="#ffd23f"):
    for sx in (-1, 1):
        sphere(av.name + "_arete", 0.035, (0.33 * sx, -0.02, -0.08), L.plastic(color, 0.2), av.head, seg=10)


def _kerchief(av, color="#7b3fa0"):
    """Pañoleta morada en pico (señora de la tienda)."""
    m = L.plastic(color, 0.7)
    sphere(av.name + "_panoleta", 0.375, (0, 0.03, 0.19), m, av.head, scale=(1.0, 1.02, 0.70), seg=36)
    box(av.name + "_nudo", (0.2, 0.2, 0.2), (0, 0.33, 0.05), m, av.head, bevel=0.06, rot=(0.7, 0, 0.78))
    box(av.name + "_punta", (0.16, 0.16, 0.36), (0, 0.42, -0.12), m, av.head, bevel=0.05, rot=(0.35, 0, 0.78))
    box(av.name + "_chal", (0.96, 0.62, 0.42), (0, 0.0, 0.3), m, av.torso, bevel=0.12)


def _round_glasses(av, color="#c9a227"):
    for sx in (-1, 1):
        torus(av.name + "_lente", 0.095, 0.010, (0.115 * sx, -0.352, 0.045), color, av.head, rot=(math.pi / 2, 0, 0.12 * sx), major=32, minor=8)
        box(av.name + "_patilla", (0.012, 0.30, 0.014), (0.324 * sx, -0.06, 0.055), color, av.head)
        box(av.name + "_bisagra", (0.185, 0.012, 0.014), (0.266 * sx, -0.277, 0.055), color, av.head, rot=(0, 0, 0.92 * sx))
    box(av.name + "_puente", (0.05, 0.015, 0.014), (0, -0.362, 0.055), color, av.head)


R2.OUTFITS.update({
    "leo": dict(skin="#c98b5a", shirt=("jacket", "#d62828", "#ffffff", "#ffd23f"), sleeve=("stripes2", "#d62828", "#ffffff"),
                pants=("joggers", "#22223b", "#ffffff"), shoe="#ffffff", sole="#d62828", hair=("buzz", "#2a1a12"),
                extras=[_spikes, _team10]),
    "mama": dict(skin="#e8b07a", shirt=("dress", "#ff7f6e", "#ffffff", "#ffd23f"), sleeve=("plain", "#ff7f6e"),
                 pants=("formal", "#ff7f6e"), shoe="#7a3b2e", sole="#7a3b2e", hair=("recogido", "#3b2414"),
                 extras=[_topbun, _earrings]),
    "senora": dict(skin="#d9a47a", shirt=("vest", "#4b2a63", "#7b3fa0", "#ffd23f"), sleeve=("plain", "#4b2a63"),
                   pants=("formal", "#2b1f33"), shoe="#1e1e1e", sole="#1e1e1e", mujer=True, hair=("gorra", "#d8d8d8"),
                   extras=[_kerchief, _round_glasses]),
})


# ================================================================ dragones
def puff(name, f, loc, size=1.0, n=10, color="#f4f4f4", seed=0):
    """Nube de ¡POP! o de humo: bolitas que salen, crecen y desaparecen."""
    rr = random.Random(seed)
    for i in range(n):
        a, e = rr.uniform(0, 2 * math.pi), rr.uniform(-0.3, 1.0)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * size * rr.uniform(0.6, 1.2)
        o = sphere(f"{name}_{i}", 0.5 * size * rr.uniform(0.5, 1.0), loc, color, rough=0.9, seg=10)
        key(o, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        key(o, "scale", f, (0.3, 0.3, 0.3), interp="BEZIER")
        key(o, "location", f, Vector(loc), interp="BEZIER")
        key(o, "scale", f + 8, (1, 1, 1), interp="BEZIER")
        key(o, "location", f + 14, Vector(loc) + d, interp="CONSTANT")
        key(o, "scale", f + 16, (0, 0, 0), interp="CONSTANT")


class Dragon:
    """Dragón chibi de bloques, sentado y de frente (-Y). Altura ~2.1 a escala 1.
    grow/shrink con rebote, flap, wag, blinks, sneeze, sad, tremble."""

    def __init__(self, name, body="#ff7b1c", belly="#ffd08a", horn="#ffd23f", loc=(0, 0, 0), yaw=0.0, scale=1.0):
        self.name = name
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (scale,) * 3
        r = self.root
        m, bm, hm = L.plastic(body, 0.4), L.plastic(belly, 0.45), L.plastic(horn, 0.3)
        dark = L.plastic("#1b1b22", 0.3)
        self.body = empty(name + "_cuerpo", (0, 0, 0), r)
        b = self.body
        for sx in (-1, 1):
            box(name + "_pie", (0.3, 0.4, 0.22), (0.24 * sx, -0.08, 0.11), m, b, bevel=0.08)
            for k in (-1, 0, 1):
                box(name + "_una", (0.06, 0.06, 0.06), (0.24 * sx + 0.08 * k, -0.3, 0.06), hm, b, bevel=0.02)
        box(name + "_torso", (0.84, 0.7, 0.9), (0, 0, 0.66), m, b, bevel=0.22)
        box(name + "_panza", (0.58, 0.06, 0.66), (0, -0.35, 0.62), bm, b, bevel=0.1)
        for k in range(3):
            box(name + "_raya", (0.5 - k * 0.06, 0.02, 0.03), (0, -0.385, 0.45 + k * 0.17), L.plastic(horn, 0.5), b)
        for sx in (-1, 1):
            box(name + "_brazo", (0.18, 0.2, 0.34), (0.48 * sx, -0.14, 0.72), m, b, bevel=0.07, rot=(0.4, 0, 0.25 * sx))
        for k in range(3):  # cresta
            box(name + "_cresta", (0.13, 0.13, 0.13), (0, 0.36, 0.55 + k * 0.2), hm, b, bevel=0.02, rot=(math.pi / 4, 0, 0))
        # cabeza
        self.head = empty(name + "_cabeza", (0, -0.02, 1.08), b)
        h = self.head
        box(name + "_craneo", (1.0, 0.86, 0.76), (0, 0, 0.32), m, h, bevel=0.24)
        box(name + "_hocico", (0.62, 0.4, 0.34), (0, -0.52, 0.2), bm, h, bevel=0.14)
        for sx in (-1, 1):
            sphere(name + "_nariz", 0.045, (0.13 * sx, -0.72, 0.3), dark, h, seg=10)
        self.mouth = box(name + "_boca", (0.34, 0.03, 0.04), (0, -0.725, 0.11), dark, h, bevel=0.012)
        self.eyes = []
        for sx in (-1, 1):
            e = empty(name + "_ojo", (0.24 * sx, -0.4, 0.44), h)
            sphere(name + "_blanco", 0.15, (0, 0, 0), "#ffffff", e, scale=(1, 0.45, 1.1), seg=16)
            sphere(name + "_pupila", 0.085, (0, -0.06, -0.01), dark, e, scale=(1, 0.4, 1.15), seg=14)
            sphere(name + "_brillo", 0.03, (0.03, -0.1, 0.05), "#ffffff", e, emit=2.0, seg=8)
            self.eyes.append(e)
        for sx in (-1, 1):
            sphere(name + "_cuerno", 0.08, (0.28 * sx, 0.14, 0.76), hm, h, scale=(1, 1, 2.6), seg=12).rotation_euler = (0.3, 0.35 * sx, 0)
            box(name + "_oreja", (0.08, 0.2, 0.22), (0.5 * sx, 0.05, 0.42), m, h, bevel=0.04, rot=(0, 0.5 * sx, 0))
        self.nostril = empty(name + "_fosa", (0, -0.76, 0.3), h)
        # alas
        self.wings = []
        for sx in (-1, 1):
            w = empty(name + "_ala", (0.26 * sx, 0.3, 1.0), b)
            box(name + "_hueso", (0.56, 0.08, 0.08), (0.3 * sx, 0.02, 0.16), m, w, bevel=0.03, rot=(0, -0.5 * sx, 0))
            box(name + "_membrana", (0.6, 0.04, 0.46), (0.32 * sx, 0.04, -0.04), bm, w, bevel=0.06, rot=(0, -0.3 * sx, 0))
            w.rotation_euler = (0, 0, 0.5 * sx)
            self.wings.append(w)
        # cola
        self.tail = []
        parent, pos = b, (0, 0.38, 0.25)
        for k, (sz, ln) in enumerate(((0.34, 0.46), (0.26, 0.4), (0.18, 0.34))):
            t = empty(name + f"_cola{k}", pos, parent)
            box(name + "_colaseg", (sz, ln, sz), (0, ln / 2, 0), m, t, bevel=sz * 0.35)
            self.tail.append(t)
            parent, pos = t, (0, ln * 0.92, 0.04)
        box(name + "_punta", (0.24, 0.24, 0.06), (0, 0.42, 0.04), hm, self.tail[-1], bevel=0.02, rot=(0, 0, math.pi / 4))

    # -------------------------------------------------------- vida
    def vida(self, energy=1.0):
        e = energy
        _noise(self.body, "location", 2, 0.05 * e, 22)
        _noise(self.head, "rotation_euler", 2, 0.35 * e, 60)
        _noise(self.head, "rotation_euler", 0, 0.15 * e, 45)
        for i, w in enumerate(self.wings):
            _noise(w, "rotation_euler", 1, 0.5 * e, 16, phase=3.0)  # mismas fases: aletean juntas
        for t in self.tail:
            _noise(t, "rotation_euler", 2, 0.45 * e, 30)

    def blinks(self, f0, f1, seed=0):
        rr = random.Random(seed)
        for e in self.eyes:
            key(e, "scale", f0, (1, 1, 1), interp="CONSTANT")
        f = f0 + rr.randint(20, 60)
        while f < f1 - 6:
            for e in self.eyes:
                key(e, "scale", f, (1, 1, 1), interp="LINEAR")
                key(e, "scale", f + 2, (1, 1, 0.08), interp="LINEAR")
                key(e, "scale", f + 4, (1, 1, 1), interp="CONSTANT")
            f += rr.randint(55, 110)

    def place(self, f, loc, yaw=None, scale=None):
        key(self.root, "location", f, Vector(loc), interp="CONSTANT")
        if yaw is not None:
            key(self.root, "rotation_euler", f, yaw, index=2, interp="CONSTANT")
        if scale is not None:
            key(self.root, "scale", f, (scale,) * 3, interp="CONSTANT")

    def grow(self, f, s, dur=10, smoke=True):
        """¡POP!: crece con rebote (se estira, se pasa y se asienta)."""
        key(self.root, "scale", f, None, interp="BEZIER")
        key(self.root, "scale", f + int(dur * 0.45), (s * 1.12, s * 1.12, s * 1.3), interp="BEZIER")
        key(self.root, "scale", f + int(dur * 0.75), (s * 1.05, s * 1.05, s * 0.88), interp="BEZIER")
        key(self.root, "scale", f + dur, (s, s, s), interp="CONSTANT")
        if smoke:
            scene().frame_set(f)
            p = self.root.matrix_world.translation
            puff(self.name + f"_pop{f}", f, (p.x, p.y, p.z + 1.0 * s), size=0.6 * max(s, 0.3), n=12, seed=f)

    def shrink(self, f, s, dur=10):
        """Fsss: se desinfla y se encoge."""
        key(self.root, "scale", f, None, interp="BEZIER")
        key(self.root, "scale", f + int(dur * 0.4), None, interp="BEZIER")
        key(self.root, "scale", f + int(dur * 0.85), (s * 0.9, s * 0.9, s * 0.8), interp="BEZIER")
        key(self.root, "scale", f + dur, (s, s, s), interp="CONSTANT")

    def flap(self, f0, f1, speed=6, amp=0.9):
        """Aleteo fuerte (vuela, se emociona)."""
        for i, w in enumerate(self.wings):
            sx = -1 if i == 0 else 1
            f = f0
            up = True
            while f < f1:
                key(w, "rotation_euler", f, (0, (amp if up else -amp * 0.4) * sx * -1, 0.5 * sx), interp="BEZIER")
                up = not up
                f += speed
            key(w, "rotation_euler", f1, (0, 0, 0.5 * sx), interp="BEZIER")

    def sneeze(self, f):
        """Estornudo: echa la cabeza atrás y suelta una nube de humo por la nariz."""
        key(self.head, "rotation_euler", f - 10, (0, 0, 0), index=-1, interp="BEZIER")
        key(self.head, "rotation_euler", f - 2, (-0.45, 0, 0), interp="BEZIER")
        key(self.head, "rotation_euler", f + 2, (0.35, 0, 0), interp="BEZIER")
        key(self.head, "rotation_euler", f + 12, (0, 0, 0), interp="BEZIER")
        scene().frame_set(f)
        p = self.nostril.matrix_world.translation
        s = self.root.matrix_world.to_scale().x
        puff(self.name + f"_humo{f}", f, (p.x, p.y - 0.2 * s, p.z), size=0.5 * s, n=9, color="#9a9a9a", seed=f + 1)

    def sad(self, f, dur=10):
        """Triste: cabeza abajo y se tapa la cara con un ala."""
        key(self.head, "rotation_euler", f, None, interp="BEZIER")
        key(self.head, "rotation_euler", f + dur, (0.45, 0, 0), interp="BEZIER")
        w = self.wings[1]
        key(w, "rotation_euler", f, None, interp="BEZIER")
        key(w, "rotation_euler", f + dur, (-1.1, 0.2, -0.9), interp="BEZIER")

    def calm(self, f, dur=8):
        key(self.head, "rotation_euler", f, None, interp="BEZIER")
        key(self.head, "rotation_euler", f + dur, (0, 0, 0), interp="BEZIER")
        for i, w in enumerate(self.wings):
            key(w, "rotation_euler", f, None, interp="BEZIER")
            key(w, "rotation_euler", f + dur, (0, 0, 0.5 * (-1 if i == 0 else 1)), interp="BEZIER")

    def tremble(self, f0, f1, amp=0.05):
        _noise(self.root, "location", 0, amp, 2, f0, f1, blend=3)
        _noise(self.body, "rotation_euler", 1, amp * 0.8, 2, f0, f1, blend=3)


# ================================================================ accesorios
def bolso(name, loc, color="#c2185b", parent=None):
    """El bolso de mamá: siempre cerrado (la pista)."""
    g = empty(name, loc, parent)
    m = L.plastic(color, 0.45)
    box(name + "_cuerpo", (0.5, 0.22, 0.36), (0, 0, 0.18), m, g, bevel=0.07)
    box(name + "_tapa", (0.52, 0.24, 0.14), (0, -0.01, 0.33), L.plastic("#9c1248", 0.45), g, bevel=0.05)
    box(name + "_broche", (0.08, 0.04, 0.08), (0, -0.135, 0.29), L.plastic("#e8b923", 0.2), g, bevel=0.015)
    torus(name + "_asa", 0.17, 0.025, (0, 0, 0.42), "#9c1248", g, rot=(math.pi / 2, 0, 0), major=24, minor=6)
    return g


def mochila(name, loc, color="#ffd23f", parent=None, open_=False):
    g = empty(name, loc, parent)
    m = L.plastic(color, 0.5)
    box(name + "_cuerpo", (0.5, 0.3, 0.6), (0, 0, 0.3), m, g, bevel=0.08)
    box(name + "_bolsillo", (0.36, 0.08, 0.24), (0, -0.17, 0.2), L.plastic("#e0a800", 0.5), g, bevel=0.04)
    tap = box(name + "_tapa", (0.5, 0.3, 0.08), (0, 0, 0.62), m, g, bevel=0.03)
    if open_:
        tap.location = (0, 0.22, 0.7)
        tap.rotation_euler = (-1.2, 0, 0)
    return g


def borrador(name, loc, parent=None):
    g = empty(name, loc, parent)
    box(name + "_madera", (0.3, 0.12, 0.06), (0, 0, 0.09), L.wood("#c99a62", "#9c7043", 3.0), g, bevel=0.015)
    box(name + "_felpa", (0.3, 0.12, 0.06), (0, 0, 0.03), "#3b3b46", g, bevel=0.01)
    return g


def llavero(name, loc, parent=None):
    g = empty(name, loc, parent)
    torus(name + "_aro", 0.06, 0.008, (0, 0, 0.08), "#d0d4da", g, rot=(math.pi / 2, 0, 0), major=16, minor=5)
    return g


def letrero_digital(name, loc, values, parent=None, size=1.0, rot=(math.pi / 2, 0, 0)):
    """Tablero 'RECREO 04:00'. Devuelve {valor: objeto} para mostrar uno a la vez (escala 0/1)."""
    g = empty(name, loc, parent)
    box(name + "_marco", (3.2 * size, 0.2, 1.2 * size), (0, 0.12, 0), "#14141b", g, bevel=0.04)
    C.text(name + "_titulo", "RECREO", (0, -0.0, 0.3 * size), 0.34 * size, "#ffd23f", g, emit=2.5)
    out = {}
    for v in values:
        t = C.text(f"{name}_{v.replace(':', '')}", v, (0, -0.0, -0.22 * size), 0.6 * size, "#ff4040", g, emit=3.0)
        t.scale = (0, 0, 0)
        out[v] = t
    return g, out


# ================================================================ escenarios
def tienda_exterior(name, origin):
    """Callejón con la tienda que solo abre a las 3:33."""
    g = empty(name, origin)
    box(name + "_suelo", (14, 26, 0.1), (0, 4, -0.05), L.cobble(), g)
    for sx in (-1, 1):
        box(name + "_muro", (0.6, 26, 8), (4.2 * sx, 4, 4), C.brick(), g)
        for k in range(4):
            box(name + "_ventanita", (0.08, 1.2, 1.4), (3.88 * sx, -4 + k * 5, 3.6), C.tower_facade("#1d2742", "#ffd08a", "#2a3658", 0.4, (0.6, 0.7)), g)
    fx, fy = 0, 10.0
    box(name + "_fachada", (8, 0.5, 8), (fx, fy + 0.5, 4), L.stucco("#3b2350"), g)
    box(name + "_puerta", (1.6, 0.2, 2.6), (fx, fy + 0.2, 1.3), C.glow("#b36bff", 2.5), g)
    box(name + "_marco", (2.0, 0.3, 3.0), (fx, fy + 0.26, 1.5), L.wood("#5a3a22", "#3b2414", 2.0), g)
    for sx in (-1, 1):
        box(name + "_vitrina", (1.8, 0.15, 1.6), (fx + 2.4 * sx, fy + 0.2, 1.6), C.glow("#2ed1c4", 1.2), g)
    C.text(name + "_neon", "MASCOTAS QUE NO EXISTEN", (fx, fy, 3.55), 0.42, "#ff5ec4", g, emit=6.0)
    C.text(name + "_hora", "Abierto solo a las 3:33", (fx, fy, 3.1), 0.24, "#7ff7ff", g, emit=4.0)
    lamp = empty(name + "_farol", (fx + 1.6, fy - 0.6, 3.9), g)
    cyl(name + "_cadena", 0.02, 0.6, (0, 0, 0.3), "#3b3b46", lamp)
    box(name + "_farolito", (0.32, 0.32, 0.42), (0, 0, -0.1), C.glow("#ffcf6b", 4.0), lamp, bevel=0.05)
    C.point_light(name + "_luzfarol", (origin[0] + fx + 1.6, origin[1] + fy - 0.8, origin[2] + 3.6), 260, "#ffb347", 0.3)
    C.point_light(name + "_luzneon", (origin[0] + fx, origin[1] + fy - 1.5, origin[2] + 3.4), 420, "#ff5ec4", 0.5)
    for k in range(3):
        C.trash_can(name + f"_caneca{k}", (origin[0] - 3.3 + k * 0.6, origin[1] + 2 + k * 2.3, origin[2]))
    return g, lamp


def tienda_interior(name, origin, seed=3):
    g = C.room(name, origin, (8, 6, 3.4), wall="#3a2552", floor=L.wood("#5a3a22", "#3b2414", 2.0), wainscot="#2a183b")
    rr = random.Random(seed)
    jars = []
    cols = ["#2ed1c4", "#ff5ec4", "#ffd23f", "#7b5cff", "#4fd1ff", "#9bff6b"]
    for row in range(3):
        box(name + "_estante", (7.2, 0.5, 0.08), (0, 2.65, 0.8 + row * 0.8), L.wood("#6b4628", "#4a2e19", 2.0), g)
        for k in range(9):
            c = rr.choice(cols)
            j = sphere(name + "_frasco", 0.16, (-3.2 + k * 0.8, 2.6, 1.0 + row * 0.8), c, g, scale=(1, 1, 1.3), emit=rr.uniform(1.2, 3.0), seg=14)
            box(name + "_tapa", (0.2, 0.2, 0.06), (j.location.x, 2.6, j.location.z + 0.23), "#c9a227", g)
            jars.append(j)
    for sx in (-1, 1):  # jaulas
        cx = 3.0 * sx
        for k in range(4):
            box(name + "_barrote", (0.03, 0.03, 0.9), (cx - 0.3 + k * 0.2, -0.5, 1.4), "#c9a227", g)
        box(name + "_jaula_base", (0.8, 0.6, 0.06), (cx, -0.5, 0.95), "#c9a227", g)
        box(name + "_jaula_techo", (0.8, 0.6, 0.06), (cx, -0.5, 1.85), "#c9a227", g)
        box(name + "_mesita", (1.0, 0.8, 0.95), (cx, -0.5, 0.47), L.wood("#5a3a22", "#3b2414", 2.0), g, bevel=0.03)
    box(name + "_mostrador", (3.2, 0.9, 1.05), (0, 1.2, 0.52), L.wood("#7a4b2a", "#4a2e19", 2.0), g, bevel=0.04)
    box(name + "_mostrador_tope", (3.4, 1.0, 0.08), (0, 1.2, 1.08), L.plastic("#2a183b", 0.3), g)
    clk = empty(name + "_reloj", (2.6, 2.88, 2.75), g)
    cyl(name + "_reloj_cara", 0.42, 0.08, (0, 0, 0), "#f4ecd8", clk, rot=(math.pi / 2, 0, 0), verts=28)
    C.text(name + "_reloj_333", "3:33", (0, -0.06, -0.08), 0.26, "#d63a2f", clk, emit=1.5)
    C.point_light(name + "_luz1", (origin[0] - 2, origin[1] + 0.5, origin[2] + 2.8), 220, "#b36bff", 0.6)
    C.point_light(name + "_luz2", (origin[0] + 2, origin[1] + 0.5, origin[2] + 2.8), 160, "#2ed1c4", 0.6)
    caja = empty(name + "_caja", (0, 1.0, 1.12), g)
    box(name + "_caja_c", (0.36, 0.36, 0.26), (0, 0, 0.13), L.plastic("#7b3fa0", 0.4), caja, bevel=0.03)
    box(name + "_caja_lazo", (0.38, 0.06, 0.28), (0, 0, 0.14), "#ffd23f", caja)
    tapa = box(name + "_caja_tapa", (0.4, 0.4, 0.08), (0, 0, 0.3), L.plastic("#9b5fc0", 0.4), caja, bevel=0.02)
    return g, jars, caja, tapa


def salon(name, origin, seed=5):
    """Salón de clase: pupitres, tablero, ventanas, reloj y escritorio de la profe con su borrador."""
    g = C.room(name, origin, (11, 10, 3.4), wall="#e8f0dc", floor=L.wood("#c99a62", "#9c7043", 2.0), wainscot="#5b8c5a")
    box(name + "_tablero_marco", (5.4, 0.1, 2.0), (0, 4.88, 1.9), L.wood("#7a4b2a", "#4a2e19", 2.0), g)
    box(name + "_tablero", (5.1, 0.06, 1.7), (0, 4.84, 1.9), L.plastic("#2f5d46", 0.8), g)
    C.text(name + "_tiza", "Ciencias: los dragones", (0, 4.8, 2.3), 0.22, "#f4f4f4", g, emit=0.3)
    C.text(name + "_tiza2", "¿existen? :)", (0, 4.8, 1.9), 0.2, "#f4f4f4", g, emit=0.3)
    box(name + "_escritorio", (1.8, 0.8, 0.78), (2.6, 3.6, 0.39), L.wood("#7a4b2a", "#4a2e19", 2.0), g, bevel=0.03)
    bor = borrador(name + "_borrador", (2.2, 3.5, 0.78), g)
    desks = []
    for row in range(3):
        for col in range(4):
            x, y = -3.6 + col * 2.4, 1.8 - row * 2.0
            box(name + "_pupitre", (1.1, 0.6, 0.06), (x, y, 0.76), L.wood("#e0b884", "#c99a62", 3.0), g)
            for sx in (-1, 1):
                box(name + "_pata", (0.05, 0.5, 0.74), (x + 0.5 * sx, y, 0.37), "#5b6b7a", g)
            box(name + "_silla", (0.5, 0.45, 0.06), (x, y - 0.55, 0.45), L.plastic("#2f6fdc", 0.5), g)
            box(name + "_espaldar", (0.5, 0.05, 0.4), (x, y - 0.78, 0.68), L.plastic("#2f6fdc", 0.5), g)
            desks.append((x, y))
    for k in range(3):  # ventanas con cielo
        box(name + "_ventana", (0.06, 1.6, 1.4), (-5.43, -3 + k * 3, 2.0), C.glow("#bfe6ff", 2.2), g)
        box(name + "_ventana_marco", (0.1, 1.8, 1.6), (-5.46, -3 + k * 3, 2.0), "#ffffff", g)
    C.area_light(name + "_sol", (origin[0] - 4.8, origin[1], origin[2] + 2.2), 4.0, 260, "#eaf6ff", rot=(0, -math.pi / 2, 0))
    clk = empty(name + "_reloj", (-2.6, 4.85, 2.85), g)
    cyl(name + "_reloj_cara", 0.3, 0.06, (0, 0, 0), "#ffffff", clk, rot=(math.pi / 2, 0, 0), verts=24)
    for k, c in enumerate(("#ffd23f", "#ff7b1c", "#4fd1ff")):
        box(name + "_afiche", (0.9, 0.04, 1.2), (5.45 - 0.0, -2.5 + k * 2.2, 2.0), L.stripes(c, "#ffffff", 5.0, "Z"), g).rotation_euler = (0, 0, math.pi / 2)
    return g, bor, desks


def patio(name, origin, seed=9):
    """Patio del colegio con cancha, edificio de tres pisos, tablero del recreo, árboles, bancas y bandera."""
    ox, oy, oz = origin
    g = empty(name, origin)
    box(name + "_piso", (90, 90, 0.1), (0, 10, -0.06), C.concrete("#cfc8bb"), g)
    box(name + "_cancha", (16, 26, 0.02), (0, 8, 0.0), L.plastic("#3f8f5a", 0.7), g)
    for x, y, sx_, sy_ in ((0, 8, 16, 0.12), (0, -5, 16, 0.12), (0, 21, 16, 0.12), (-8, 8, 0.12, 26), (8, 8, 0.12, 26)):
        box(name + "_linea", (sx_, sy_, 0.02), (x, y, 0.02), "#ffffff", g)
    torus(name + "_circulo", 2.0, 0.06, (0, 8, 0.02), "#ffffff", g, major=40, minor=4)
    for y in (-5, 21):
        for sx in (-1, 1):
            cyl(name + "_poste", 0.08, 2.2, (1.6 * sx, y, 1.1), "#ffffff", g)
        cyl(name + "_travesano", 0.08, 3.2, (0, y, 2.2), "#ffffff", g, rot=(0, math.pi / 2, 0))
    C.apartment_building(name + "_colegio", (ox, oy + 34, oz), floors=3, w=40, d=10, wall="#f2d8a7", accent="#d9534f", detailed_floors=3)
    C.text(name + "_nombre", "COLEGIO", (0, 28.7, 10.4), 1.3, "#d9534f", g, emit=0.2)
    tab, nums = letrero_digital(name + "_tablero", (8.5, 28.6, 7.6), ["04:00", "03:00", "01:00", "00:00"], g, size=1.6)
    rr = random.Random(seed)
    for k in range(8):
        C.tree(name + f"_arbol{k}", (ox + (-20 if k % 2 else 20) + rr.uniform(-2, 2), oy - 6 + k * 4.5, oz), h=4.0, seed=k)
    benches = []
    for k, (x, y, yaw) in enumerate(((-11, 0, math.pi / 2), (-11, 8, math.pi / 2), (11, 4, -math.pi / 2), (11, 12, -math.pi / 2))):
        C.bench(name + f"_banca{k}", (ox + x, oy + y, oz), yaw=yaw)
        benches.append((ox + x, oy + y))
    pole = empty(name + "_asta", (-14, 24, 0), g)
    cyl(name + "_asta_palo", 0.07, 9, (0, 0, 4.5), "#d0d4da", pole)
    flag = box(name + "_bandera", (2.0, 0.04, 1.2), (1.0, 0, 8.2), L.stripes("#2f6fdc", "#ffd23f", 3.0, "Z"), pole)
    for k in range(5):
        C.trash_can(name + f"_caneca{k}", (ox - 18 + k * 9, oy + 27, oz))
    return g, nums, flag, benches


def casa(name, origin):
    """Comedor de la casa: mesa, sillas, ventana y el bolso de mamá."""
    g = C.room(name, origin, (8, 6, 3.0), wall="#f6e3c9", floor=L.wood("#c99a62", "#9c7043", 2.0), wainscot="#c98b5a")
    box(name + "_mesa", (2.4, 1.3, 0.08), (0, 0.6, 0.78), L.wood("#8a5a33", "#5e3b20", 2.0), g, bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(name + "_pata", (0.08, 0.08, 0.78), (1.1 * sx, 0.6 + 0.55 * sy, 0.39), L.wood("#8a5a33", "#5e3b20", 2.0), g)
    box(name + "_mantel", (1.4, 1.36, 0.01), (0, 0.6, 0.83), L.checker("#ff7f6e", "#ffffff", 6.0, 0.8), g)
    box(name + "_ventana", (2.0, 0.06, 1.4), (-1.5, 2.9, 1.8), C.glow("#ffd9a8", 1.6), g)
    box(name + "_ventana_marco", (2.2, 0.1, 1.6), (-1.5, 2.93, 1.8), "#ffffff", g)
    lamp = empty(name + "_lampara", (0, 0.6, 2.5), g)
    cyl(name + "_cable", 0.015, 0.5, (0, 0, 0.25), "#3b3b46", lamp)
    sphere(name + "_bombillo", 0.22, (0, 0, -0.1), C.glow("#ffe2a8", 4.0), lamp, scale=(1, 1, 0.7), seg=16)
    C.point_light(name + "_luz", (origin[0], origin[1] + 0.6, origin[2] + 2.2), 180, "#ffcf8a", 0.4)
    box(name + "_mueble", (2.0, 0.5, 1.0), (2.6, 2.7, 0.5), L.wood("#7a4b2a", "#4a2e19", 2.0), g, bevel=0.03)
    for k, c in enumerate(("#ff7f6e", "#4fd1ff", "#ffd23f")):
        box(name + "_foto", (0.4, 0.04, 0.5), (2.0 + k * 0.5, 2.88, 1.9), c, g, bevel=0.01)
    return g, lamp
