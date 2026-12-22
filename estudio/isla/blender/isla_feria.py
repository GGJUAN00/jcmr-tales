"""Kit para "Mi superpoder es rebobinar 3 segundos": Mateo (pulsera de rebobinar), Dani (gorra al revés), Sofi (capa y
gafas de vuelo), vaso de jugo, control remoto, rueda gigante con canastas, puestos de feria, globos, guirnaldas de luces
y tres escenarios: la casa (cocina + sala), la calle de los poderes y la feria al atardecer. Reutilizable."""
import math
import random

import bpy

from isla_lib import *  # noqa
import isla_look as L
import isla_city as C
import isla_rbx2 as R2
from isla_vida import _noise

U, W = R2.U, R2.W


# ================================================================ personajes
def _rewind_band(av):
    """La firma de Mateo: una pulsera azul que brilla cuando rebobina."""
    sh = av.shoulders[1]
    g = empty(av.name + "_pulsera", (0, 0, -W + 0.2), sh)
    box(av.name + "_pulsera_b", (U + 0.05, U + 0.05, 0.09), (0, 0, 0), L.plastic("#1d3a8a", 0.3), g, bevel=0.02)
    luz = box(av.name + "_pulsera_luz", (U + 0.07, U + 0.07, 0.035), (0, 0, 0), C.glow("#4fd1ff", 4.0), g)
    for k in range(2):  # el símbolo ⏪ en la cara de la pulsera
        cyl(av.name + "_flecha", 0.035, 0.012, (-0.03 + k * 0.05, -(U / 2 + 0.035), 0), C.glow("#ffffff", 3.0), g,
            rot=(math.pi / 2, 0, math.pi / 2), verts=3)
    av.pulsera = luz


def pulsera_brilla(av, f, dur=14):
    """Destello de la pulsera al rebobinar."""
    o = av.pulsera
    key(o, "scale", f - 1, (1, 1, 1))
    key(o, "scale", f + 3, (1.5, 1.5, 3.2))
    key(o, "scale", f + dur, (1, 1, 1))


def _cap_back(av, color="#e8322e"):
    m = L.plastic(color, 0.55)
    sphere(av.name + "_gorra", 0.352, (0, 0.0, 0.255), m, av.head, scale=(1.0, 1.04, 0.48), seg=32)
    box(av.name + "_visera", (0.4, 0.22, 0.04), (0, 0.36, 0.22), m, av.head, bevel=0.03, rot=(-0.12, 0, 0))
    box(av.name + "_gorra_logo", (0.12, 0.02, 0.1), (0, -0.33, 0.33), C.glow("#ffd23f", 0.8), av.head, rot=(0.25, 0, 0))


def _cape(av, color="#c86bff"):
    """Capa de Sofi: cuelga de los hombros; av.capa se mece (rotación X) al volar."""
    piv = empty(av.name + "_capa_piv", (0, U / 2 + 0.03, W / 2 - 0.02), av.torso)
    box(av.name + "_capa", (W * 1.02, 0.04, W * 1.35), (0, 0.0, -W * 0.67), L.plastic(color, 0.6), piv, bevel=0.015)
    box(av.name + "_capa_borde", (W * 1.04, 0.045, 0.06), (0, 0.0, -W * 1.33), L.plastic("#ffd23f", 0.4), piv)
    box(av.name + "_capa_estrella", (0.2, 0.05, 0.2), (0, 0.025, -W * 0.5), C.glow("#ffd23f", 1.2), piv, rot=(0, 0.785, 0))
    av.capa = piv


def _goggles(av):
    m = L.plastic("#3b2a20", 0.5)
    box(av.name + "_correa", (0.66, 0.66, 0.07), (0, 0, 0.2), m, av.head, bevel=0.03)
    for sx in (-1, 1):
        cyl(av.name + "_gafa", 0.085, 0.07, (0.13 * sx, -0.33, 0.21), L.plastic("#ffd23f", 0.3), av.head, rot=(math.pi / 2, 0, 0), verts=16)
        sphere(av.name + "_gafa_v", 0.07, (0.13 * sx, -0.365, 0.21), "#9fe3ff", av.head, scale=(1, 0.3, 1), emit=0.4, seg=12)


R2.OUTFITS.update({
    "mateo": dict(skin="#c98b5a", shirt=("hoodie", "#ff7b1c", "#ffffff", "#4fd1ff"), sleeve=("cuff", "#ff7b1c"),
                  pants=("joggers", "#3d405b", "#ffffff"), shoe="#4fd1ff", sole="#ffffff", hair=("curly", "#2a1a12"),
                  extras=[_rewind_band]),
    "dani": dict(skin="#e8b07a", shirt=("logo", "#2eae5a", "#ffffff", "#ffd23f"), sleeve=("plain", "#2eae5a"), short_sleeve=True,
                 pants=("shorts", "#2f6fdc"), shoe="#ffffff", sole="#e8322e", hair=("gorra", "#7a4b2a"),
                 extras=[_cap_back]),
    "sofi": dict(skin="#8d5a3b", shirt=("jacket", "#ff4f7b", "#ffffff", "#ffd23f"), sleeve=("stripes2", "#ff4f7b", "#ffffff"),
                 pants=("joggers", "#5a2d82", "#ffffff"), shoe="#ffd23f", sole="#ffffff", hair=("ponytail", "#1c1209"),
                 extras=[_cape, _goggles]),
})


def capa_vuela(av, f0, f1, amp=0.9):
    """La capa se levanta hacia atrás mientras vuela y ondea."""
    c = av.capa
    key(c, "rotation_euler", f0, (0, 0, 0))
    key(c, "rotation_euler", f0 + 6, (amp, 0, 0))
    f = f0 + 6
    while f < f1 - 6:
        key(c, "rotation_euler", f, (amp + 0.12 * math.sin(f * 0.9), 0, 0))
        f += 3
    key(c, "rotation_euler", f1, (0, 0, 0))


# ================================================================ objetos
def vaso(name, loc, parent=None):
    """Vaso de jugo. Devuelve (pivote, charco). El pivote gira en Y desde el borde de la base para volcarse."""
    piv = empty(name, loc, parent)
    g = empty(name + "_vaso", (-0.06, 0, 0), piv)
    cyl(name + "_vidrio", 0.07, 0.19, (0, 0, 0.095), mat("#dff4ff", 0.05, emit=0.05), g, verts=18, smooth=True)
    cyl(name + "_jugo", 0.064, 0.15, (0, 0, 0.08), L.plastic("#ff9f1c", 0.2), g, verts=18, smooth=True)
    cyl(name + "_pitillo", 0.009, 0.28, (0.02, 0, 0.2), "#ff4f7b", g, rot=(0, 0.25, 0), verts=8)
    charco = cyl(name + "_charco", 0.25, 0.006, (0.32, 0, 0.004), L.plastic("#ff9f1c", 0.15), piv, verts=24, smooth=True)
    charco.scale = (0.001, 0.001, 1)
    return piv, charco


def control_remoto(name, loc, parent=None):
    g = empty(name, loc, parent)
    box(name + "_cuerpo", (0.07, 0.24, 0.035), (0, 0, 0.0175), L.plastic("#2b2d42", 0.35), g, bevel=0.012)
    box(name + "_rojo", (0.025, 0.025, 0.01), (0, -0.08, 0.037), C.glow("#ff3b30", 1.0), g)
    for k in range(6):
        box(name + "_tecla", (0.018, 0.018, 0.008), (-0.017 + (k % 2) * 0.034, -0.03 + (k // 2) * 0.04, 0.036), "#c3c8cf", g)
    return g


def globo(name, loc, color, parent=None, seed=0):
    g = empty(name, loc, parent)
    sphere(name + "_g", 0.28, (0, 0, 1.6), L.plastic(color, 0.15), g, scale=(1, 1, 1.18), seg=20)
    cyl(name + "_nudo", 0.04, 0.06, (0, 0, 1.25), color, g, verts=8)
    cyl(name + "_hilo", 0.006, 1.25, (0, 0, 0.62), "#f4f4f4", g, verts=6)
    return g


def guirnalda(name, p0, p1, n=14, sag=0.6, colors=("#ffd23f", "#ff4f7b", "#4fd1ff", "#06d6a0"), parent=None, bulbs=True):
    """Cuerda con focos (o banderines) entre dos puntos, colgando en curva."""
    out = []
    for k in range(n + 1):
        t = k / n
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - sag * 4 * t * (1 - t)
        c = colors[k % len(colors)]
        if bulbs:
            out.append(sphere(name + "_foco", 0.07, (x, y, z - 0.08), C.glow(c, 5.0), parent, seg=8))
        else:
            out.append(box(name + "_banderin", (0.25, 0.02, 0.3), (x, y, z - 0.16), c, parent, rot=(0, 0, 0)))
    return out


def puesto(name, loc, yaw, c1, c2, tipo="palomitas"):
    """Puesto de feria con toldo de rayas y letrero."""
    g = empty(name, loc)
    g.rotation_euler = (0, 0, yaw)
    w = L.wood("#e8c39a", "#c99f72", 3.0)
    box(name + "_mostrador", (2.6, 1.2, 1.05), (0, 0, 0.525), L.plastic(c1, 0.4), g, bevel=0.04)
    box(name + "_tapa", (2.7, 1.3, 0.08), (0, 0, 1.08), w, g, bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(name + "_poste", 0.06, 2.8, (1.25 * sx, 0.55 * sy, 1.4), "#f4f4f4", g, verts=10)
    roof = L.stripes(c1, c2, scale=7.0, axis="X")
    box(name + "_toldo", (2.9, 1.7, 0.12), (0, -0.1, 2.85), roof, g, rot=(0.18, 0, 0), bevel=0.03)
    for k in range(7):  # flecos
        sphere(name + "_fleco", 0.11, (-1.35 + k * 0.45, -0.95, 2.66), c2 if k % 2 else c1, g, scale=(1, 0.5, 1), seg=10)
    box(name + "_letrero", (1.5, 0.08, 0.42), (0, -0.62, 2.25), "#fff4d6", g, bevel=0.03)
    C.text(name + "_txt", {"palomitas": "PALOMITAS", "algodon": "ALGODÓN", "globos": "GLOBOS", "juegos": "JUEGOS"}[tipo],
           (0, -0.67, 2.17), 0.2, c1, g)
    rr = random.Random(len(name))
    if tipo == "palomitas":
        for k in range(5):
            cyl(name + "_caja", 0.12, 0.28, (-0.9 + k * 0.45, -0.2, 1.26), L.stripes("#e8322e", "#ffffff", 14, "Z"), g, verts=12)
            sphere(name + "_pop", 0.13, (-0.9 + k * 0.45, -0.2, 1.44), "#fff6d8", g, scale=(1, 1, 0.6), seg=10)
    elif tipo == "algodon":
        for k in range(4):
            cyl(name + "_palo", 0.015, 0.5, (-0.8 + k * 0.53, -0.2, 1.35), "#f4f4f4", g, verts=6)
            sphere(name + "_nube", 0.2, (-0.8 + k * 0.53, -0.2, 1.68), ("#ffb3d1", "#bfe3ff", "#e2ccff")[k % 3], g, seg=12)
    elif tipo == "globos":
        for k in range(6):
            globo(name + "_globo", (-1.0 + k * 0.4, 0.2, 0.9), ("#ff4f7b", "#4fd1ff", "#ffd23f", "#06d6a0", "#c86bff")[k % 5], g)
    else:
        for k in range(6):
            box(name + "_premio", (0.25, 0.25, 0.25), (-1.0 + k * 0.4, 0.3, 1.25 + (k % 2) * 0.3),
                L.plastic(rr.choice(("#ff4f7b", "#4fd1ff", "#ffd23f", "#06d6a0")), 0.3), g, bevel=0.06)
    return g


class Noria:
    """Rueda gigante en el plano XZ (de frente a -Y). Gira en Y. Las canastas siguen derechas (driver).
    La canasta 0 (la de Dani) va suelta: se anima aparte con la posición de su asiento (seat_pos)."""

    def __init__(self, name, loc, R=7.5, n=12):
        self.name, self.R, self.n = name, R, n
        ox, oy, oz = loc
        self.hub_z = R + 1.6
        self.loc = loc
        self.root = empty(name, loc)
        steel = C.metal("#f4f4f4", 0.3)
        red = L.plastic("#e8322e", 0.35)
        for sx in (-1, 1):  # patas en A
            for sy in (-1, 1):
                ang = -math.atan2(R * 0.55, self.hub_z) * sx
                box(name + "_pata", (0.28, 0.28, self.hub_z / math.cos(ang) + 0.3), (R * 0.27 * sx, 0.55 * sy, self.hub_z / 2), red,
                    self.root, rot=(0, ang, 0), bevel=0.04)
        box(name + "_base", (R * 1.3, 2.2, 0.35), (0, 0, 0.17), C.concrete("#d8d4cc"), self.root, bevel=0.05)
        box(name + "_cabina", (1.6, 1.4, 1.6), (R * 0.55, -1.6, 0.8), L.plastic("#ffd23f", 0.4), self.root, bevel=0.06)
        self.wheel = empty(name + "_rueda", (0, 0, self.hub_z), self.root)
        cyl(name + "_eje", 0.55, 1.6, (0, 0, 0), C.metal("#c3c8cf"), self.wheel, rot=(math.pi / 2, 0, 0), verts=20, smooth=True)
        for side in (-0.45, 0.45):
            torus(name + "_aro", R, 0.11, (0, side, 0), "#f4f4f4", self.wheel, rot=(math.pi / 2, 0, 0), major=64, minor=8)
            torus(name + "_aro2", R * 0.62, 0.07, (0, side, 0), "#ff4f7b", self.wheel, rot=(math.pi / 2, 0, 0), major=48, minor=6)
        self.lights = []
        for k in range(n * 2):
            a = 2 * math.pi * k / (n * 2)
            sx, sz = math.sin(a), math.cos(a)
            box(name + "_rayo", (0.09, 0.09, R), (sx * R / 2, 0, sz * R / 2), steel, self.wheel, rot=(0, a, 0))
            for side in (-0.5, 0.5):
                self.lights.append(sphere(name + "_luz", 0.09, (sx * (R + 0.12), side, sz * (R + 0.12)),
                                          C.glow(("#ffd23f", "#4fd1ff", "#ff4f7b")[k % 3], 6.0), self.wheel, seg=8))
        self.seats = []
        self.gondolas = []
        cols = ("#ff4f7b", "#4fd1ff", "#ffd23f", "#06d6a0", "#c86bff", "#ff7b1c")
        for k in range(n):
            a = 2 * math.pi * k / n
            seat = empty(name + "_asiento", (math.sin(a) * R, -0.95, math.cos(a) * R), self.wheel)
            self.seats.append(seat)
            if k == 0:
                self.gondolas.append(None)
                continue
            gd = self._gondola(name + f"_canasta{k}", cols[k % len(cols)], seat)
            d = gd.driver_add("rotation_euler", 1).driver
            d.type = "SCRIPTED"
            v = d.variables.new()
            v.name = "r"
            v.targets[0].id = self.wheel
            v.targets[0].data_path = "rotation_euler[1]"
            d.expression = "-r"
            self.gondolas.append(gd)
        # la canasta de Dani, suelta
        self.hero = self._gondola(name + "_canasta_dani", "#e8322e", None)

    def _gondola(self, name, color, parent):
        g = empty(name, (0, 0, 0), parent)
        m = L.plastic(color, 0.35)
        cyl(name + "_barra", 0.05, 0.9, (0, 0, -0.45), C.metal("#c3c8cf"), g, verts=8)
        box(name + "_techo", (1.5, 1.3, 0.14), (0, 0, -0.1), m, g, bevel=0.05)
        box(name + "_cesta", (1.3, 1.1, 0.75), (0, 0, -1.35), m, g, bevel=0.07)
        box(name + "_borde", (1.38, 1.18, 0.08), (0, 0, -0.98), "#f4f4f4", g, bevel=0.02)
        for sx in (-1, 1):
            cyl(name + "_poste", 0.035, 0.85, (0.62 * sx, -0.5, -0.55), "#f4f4f4", g, verts=8)
        return g

    def seat_world(self, k, angle):
        """Posición del asiento k (mundo) con la rueda girada `angle` (rad)."""
        a = 2 * math.pi * k / self.n + angle
        ox, oy, oz = self.loc
        return (ox + math.sin(a) * self.R, oy - 0.95, oz + self.hub_z + math.cos(a) * self.R)

    def spin(self, f0, f1, a0, a1):
        """Gira la rueda de a0 a a1 (rad) entre f0 y f1 (lineal) y lleva la canasta de Dani en su asiento."""
        key(self.wheel, "rotation_euler", f0, (0, a0, 0), interp="LINEAR")
        key(self.wheel, "rotation_euler", f1, (0, a1, 0), interp="LINEAR")
        f = f0
        while f <= f1:
            a = a0 + (a1 - a0) * (f - f0) / max(1, f1 - f0)
            key(self.hero, "location", f, self.seat_world(0, a), interp="LINEAR")
            key(self.hero, "rotation_euler", f, (0, 0, 0), interp="LINEAR")
            f += 2


# ================================================================ escenarios
def casa(name, origin):
    """Cocina + sala de Mateo, de día. Devuelve dict con mesa (z del tablero), sofá, ventana."""
    ox, oy, oz = origin
    g = C.room(name, origin, (10, 7, 3.0), wall="#ffe9c7", floor=L.wood("#d9a066", "#b97f45", 4.0), wainscot="#ff9f6b")
    w = L.wood("#e8c39a", "#c99f72", 3.0)
    # cocina a la izquierda
    C.fridge(name + "_nevera", (-4.3, 3.0, 0), parent=g)
    box(name + "_meson", (2.6, 0.7, 0.92), (-2.6, 3.1, 0.46), L.plastic("#4fa3d1", 0.4), g, bevel=0.03)
    box(name + "_meson_t", (2.7, 0.75, 0.06), (-2.6, 3.1, 0.95), "#f4f1ea", g, bevel=0.02)
    for k in range(3):
        box(name + "_alacena", (0.8, 0.4, 0.7), (-3.5 + k * 0.85, 3.25, 2.1), L.plastic("#ffd23f", 0.4), g, bevel=0.03)
    for k, c in enumerate(("#ff4f7b", "#06d6a0", "#4fd1ff")):
        cyl(name + "_frasco", 0.09, 0.22, (-3.4 + k * 0.3, 3.1, 1.09), L.plastic(c, 0.2), g, verts=12)
    # mesa del desayuno
    box(name + "_mesa", (1.6, 1.0, 0.06), (-1.0, 0.6, 0.78), w, g, bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(name + "_pata", (0.07, 0.07, 0.75), (-1.0 + 0.7 * sx, 0.6 + 0.42 * sy, 0.375), w, g)
    box(name + "_mantel", (1.0, 0.7, 0.012), (-1.0, 0.6, 0.815), L.checker("#ff7b7b", "#ffffff", 5.0, 0.8), g)
    sphere(name + "_frutero", 0.2, (-0.6, 0.75, 0.86), "#ffffff", g, scale=(1, 1, 0.4), seg=14)
    for k, c in enumerate(("#ff3b30", "#ffd23f", "#06d6a0")):
        sphere(name + "_fruta", 0.07, (-0.66 + k * 0.07, 0.75, 0.93), c, g, seg=10)
    # sala a la derecha
    sofa = empty(name + "_sofa", (2.6, 2.4, 0), g)
    box(name + "_sofa_base", (2.6, 0.95, 0.45), (0, 0, 0.3), L.plastic("#2f6fdc", 0.7), sofa, bevel=0.08)
    box(name + "_sofa_resp", (2.6, 0.3, 0.6), (0, 0.38, 0.75), L.plastic("#2f6fdc", 0.7), sofa, bevel=0.08)
    for sx in (-1, 1):
        box(name + "_sofa_brazo", (0.28, 0.95, 0.42), (1.2 * sx, 0, 0.62), L.plastic("#2a5fc2", 0.7), sofa, bevel=0.08)
    for k, c in enumerate(("#ffd23f", "#ff4f7b")):
        box(name + "_cojin", (0.45, 0.15, 0.4), (-0.6 + k * 1.2, 0.22, 0.72), L.plastic(c, 0.8), sofa, bevel=0.07, rot=(-0.2, 0, 0.1))
    box(name + "_alfombra", (3.2, 2.2, 0.015), (2.6, 1.0, 0.008), L.checker("#bfe3ff", "#ffffff", 3.0, 0.9), g)
    box(name + "_tv_mueble", (1.8, 0.45, 0.5), (4.2, 0.2, 0.25), w, g, bevel=0.03)
    box(name + "_tv", (1.4, 0.08, 0.85), (4.2, 0.25, 0.95), "#1e1e1e", g, bevel=0.02)
    box(name + "_tv_pantalla", (1.3, 0.02, 0.75), (4.2, 0.2, 0.95), C.glow("#4fd1ff", 1.2), g)
    # ventana con sol
    box(name + "_ventana", (2.2, 0.06, 1.3), (0.6, 3.42, 1.8), C.glow("#dff6ff", 2.5), g)
    box(name + "_ventana_marco", (2.35, 0.1, 0.08), (0.6, 3.4, 1.8), "#ffffff", g)
    box(name + "_ventana_marco2", (0.08, 0.1, 1.4), (0.6, 3.4, 1.8), "#ffffff", g)
    for sx in (-1, 1):
        box(name + "_cortina", (0.5, 0.06, 1.6), (0.6 + 1.35 * sx, 3.35, 1.75), L.plastic("#ff9ec4", 0.85), g, bevel=0.03)
    for k in range(3):
        box(name + "_cuadro", (0.6, 0.04, 0.45), (3.0 + k * 0.8, 3.44, 2.0 - (k % 2) * 0.15), ("#ffd23f", "#06d6a0", "#c86bff")[k], g, bevel=0.02)
    cyl(name + "_maceta", 0.22, 0.4, (-0.5, 3.1, 0.2), L.plastic("#ff7b1c", 0.5), g, verts=14)
    sphere(name + "_planta", 0.4, (-0.5, 3.1, 0.7), L.leaf(), g, seg=12)
    C.area_light(name + "_sol", (ox + 0.6, oy + 2.5, oz + 2.2), 2.4, 160, "#fff1d6", rot=(math.radians(-70), 0, 0))
    return dict(g=g, mesa_z=0.82, sofa=sofa)


def calle_poderes(name, origin):
    """Calle de la ciudad con edificios, árboles, autos y faroles."""
    ox, oy, oz = origin
    g = C.street(name, origin, length=90, width=8.0, side=4.5)
    rr = random.Random(7)
    cols = (("#ffd6a5", "#ff7b1c"), ("#bde0fe", "#2f6fdc"), ("#ffc8dd", "#ff4f7b"), ("#caffbf", "#2eae5a"), ("#fdffb6", "#e8b923"))
    for side in (-1, 1):
        for k in range(7):
            wall, acc = cols[(k + (side > 0)) % len(cols)]
            C.apartment_building(name + f"_edif{side}{k}", (ox + side * 14.5, oy - 36 + k * 12.5, oz), floors=rr.randint(4, 7),
                                 w=11.5, d=9.0, wall=wall, accent=acc, detailed_floors=2, yaw=math.pi / 2 * -side)
        for k in range(9):
            y = oy - 34 + k * 9
            C.tree(name + "_arbol", (ox + side * 6.4, y, oz), h=2.6, s=0.9, seed=k + (side > 0) * 3)
            if k % 2:
                C.street_lamp(name + "_farol", (ox + side * 4.8, y + 4.5, oz), yaw=math.pi / 2 * side)
            if k % 3 == 1:
                C.bench(name + "_banca", (ox + side * 7.6, y + 2.0, oz), yaw=math.pi / 2 * side)
    for k, (x, y, c) in enumerate(((-2.2, -18, "#ffd23f"), (2.2, 14, "#2f6fdc"), (-2.2, 26, "#06d6a0"))):
        C.car(name + "_auto", (ox + x, oy + y, oz), yaw=0.0 if x < 0 else math.pi, color=c, seed=k)
    C.hydrant(name + "_hidrante", (ox + 5.0, oy - 3.0, oz))
    C.trash_can(name + "_caneca", (ox - 5.1, oy + 4.0, oz))
    return g


def feria(name, origin):
    """Feria al atardecer: rueda gigante, puestos, carpa, guirnaldas y globos. Devuelve dict con la noria."""
    ox, oy, oz = origin
    g = empty(name, origin)
    box(name + "_pasto", (90, 90, 0.1), (0, 0, -0.06), L.grass("#7ccf4a", "#4fae3a"), g)
    box(name + "_camino", (7.0, 60, 0.02), (0, -10, 0.0), L.cobble(), g)
    box(name + "_plaza", (22, 9, 0.02), (0, 5.5, 0.005), L.cobble(), g)
    noria = Noria(name + "_noria", (ox, oy + 9.5, oz), R=7.5, n=12)
    puestos = [puesto(name + "_p_palomitas", (ox - 7.0, oy - 1.0, oz), -math.pi / 2 + 0.3, "#e8322e", "#ffffff", "palomitas"),
               puesto(name + "_p_algodon", (ox + 7.0, oy - 1.5, oz), math.pi / 2 - 0.3, "#ff4f7b", "#ffffff", "algodon"),
               puesto(name + "_p_globos", (ox - 7.5, oy - 9.0, oz), -math.pi / 2, "#2f6fdc", "#ffffff", "globos"),
               puesto(name + "_p_juegos", (ox + 7.5, oy - 9.5, oz), math.pi / 2, "#2eae5a", "#ffd23f", "juegos")]
    # carpa grande al fondo izquierda
    carpa = empty(name + "_carpa", (ox - 16, oy + 14, oz))
    cyl(name + "_carpa_cuerpo", 5.0, 3.2, (0, 0, 1.6), L.stripes("#e8322e", "#ffffff", 16, "X"), carpa, verts=24)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=5.4, depth=3.2, location=(ox - 16, oy + 14, oz + 4.8))
    cono = bpy.context.active_object
    cono.name = name + "_carpa_techo"
    cono.data.materials.append(L.stripes("#ffd23f", "#e8322e", 16, "X"))
    cono.parent = carpa
    cono.location = (0, 0, 4.8)
    sphere(name + "_carpa_bola", 0.3, (0, 0, 6.5), C.glow("#ffd23f", 2.0), carpa, seg=12)
    box(name + "_carpa_bandera", (0.8, 0.04, 0.5), (0.4, 0, 7.0), "#4fd1ff", carpa)
    # postes y guirnaldas
    focos = []
    postes = [(-10, -14), (10, -14), (-10, -2), (10, -2), (-10, 8), (10, 8)]
    for (x, y) in postes:
        cyl(name + "_poste", 0.1, 4.6, (x, y, 2.3), "#2c3036", g, verts=10)
        sphere(name + "_poste_top", 0.16, (x, y, 4.65), "#ffd23f", g, seg=10)
    for (a, b) in (((-10, -14), (10, -14)), ((-10, -2), (10, -2)), ((-10, 8), (10, 8)), ((-10, -14), (-10, -2)), ((10, -14), (10, -2)),
                   ((-10, -2), (10, 8)), ((10, -2), (-10, 8))):
        focos += guirnalda(name + "_guir", (a[0], a[1], 4.5), (b[0], b[1], 4.5), n=16, sag=0.9, parent=g)
    for k in range(8):  # globos sueltos
        globo(name + "_globo", (ox + (-4 + k * 1.1), oy - 5.5 + (k % 3) * 0.6, oz), ("#ff4f7b", "#4fd1ff", "#ffd23f", "#06d6a0", "#c86bff")[k % 5])
    for k in range(10):  # árboles alrededor
        a = k * 0.62
        C.tree(name + "_arbol", (ox + 26 * math.cos(a), oy + 6 + 22 * math.sin(a), oz), h=3.2, s=1.2, seed=k)
    C.area_light(name + "_atardecer", (ox, oy - 12, oz + 9), 14, 900, "#ffb27a", rot=(math.radians(55), 0, 0))
    return dict(g=g, noria=noria, focos=focos, puestos=puestos)
