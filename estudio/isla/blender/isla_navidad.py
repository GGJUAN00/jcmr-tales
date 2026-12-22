"""Kit para "Si pones cara fea a tu regalo, se escapa": el Suéter navideño vivo (reno bordado, ojos saltones, patitas,
bolsillo que se mueve), el suéter puesto sobre JC, los regalos rechazados con patas (calcetines, colonia, libro de
matemáticas, corbata), la consola de bloques, la nota de la abuela, cajas de regalo, el árbol de Navidad, la sala
navideña, la calle nevada y el Bosque de los Regalos Rechazados."""
import math
import random

import bpy

from isla_lib import *  # noqa
import isla_look as L
import isla_city as C
import isla_rbx2 as R2
import isla_mascota as M
import isla_risa as RI
import isla_abuela as AB  # registra el atuendo "abuela"

U, W = R2.U, R2.W
ROJO, VERDE, CREMA = "#c8202e", "#1f7a3d", "#f4ead2"


def tejido(c1=ROJO, c2=VERDE):
    return L.stripes(c1, c2, 7.0, "Z", rough=0.95)


def _ojo(name, loc, parent, r=0.1):
    e = empty(name, loc, parent)
    sphere(name + "_blanco", r, (0, 0, 0), "#ffffff", e, scale=(1, 0.45, 1), seg=16)
    p = sphere(name + "_pupila", r * 0.45, (0, -r * 0.4, 0), "#14141b", e, scale=(1, 0.5, 1), seg=12)
    sphere(name + "_brillo", r * 0.13, (r * 0.15, -r * 0.6, r * 0.15), mat("#ffffff", 0.3, emit=1.0), e, seg=8)
    return e, p


class Criatura:
    """Base para objetos vivos con patitas: root, body, legs, eyes, pupils, brows."""

    def setup_base(self, name, loc, yaw, scale):
        self.name = name
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (scale,) * 3
        self.base_scale = scale
        self.legs, self.eyes, self.pupils, self.brows = [], [], [], []

    def place(self, f, loc, yaw=None):
        key(self.root, "location", f, loc, interp="CONSTANT")
        if yaw is not None:
            key(self.root, "rotation_euler", f, yaw, index=2, interp="CONSTANT")

    def show(self, f, on=True):
        s = self.base_scale if on else 0.0
        key(self.root, "scale", f, (s, s, s), interp="CONSTANT")

    def legs_on(self, f, on=True, dur=6):
        for lg in self.legs:
            key(lg, "scale", f, (0, 0, 0) if on else (1, 1, 1))
            key(lg, "scale", f + dur, (1, 1, 1) if on else (0, 0, 0))

    def run(self, f0, f1, p0, p1, step=6, h=0.12, yaw=None):
        if yaw is None:
            yaw = math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
        key(self.root, "rotation_euler", f0, yaw, index=2, interp="CONSTANT")
        key(self.root, "location", f0, p0, interp="LINEAR")
        key(self.root, "location", f1 - 1, p1, interp="CONSTANT")
        f, k = f0, 0
        while f < f1:
            key(self.body, "location", f, (0, 0, self.body_z + (h if k % 2 else 0.0)))
            for i, lg in enumerate(self.legs):
                key(lg, "rotation_euler", f, ((0.7 if (k + i) % 2 else -0.7), 0, 0))
            f += step
            k += 1
        key(self.body, "location", f1 - 1, (0, 0, self.body_z))
        for lg in self.legs:
            key(lg, "rotation_euler", f1 - 1, (0, 0, 0))

    def jitter(self, f0, f1, amp=0.03, step=3):
        """Quieto pero temblando (aguanta la risa / disfrazado)."""
        f, k = f0, 0
        while f < f1:
            key(self.body, "rotation_euler", f, (0, (amp if k % 2 else -amp), 0))
            f += step
            k += 1
        key(self.body, "rotation_euler", f1, (0, 0, 0))

    def look(self, f, dx=0.0, dz=0.0):
        for p in self.pupils:
            r = p.location
            key(p, "location", f, (dx, r[1], dz))

    def mood(self, f, m):
        """neutral, sospecha (ojos entrecerrados), feliz, susto, triste."""
        sc = {"cerrado": (1, 1, 0.06), "neutral": (1, 1, 1), "sospecha": (1, 1, 0.45), "feliz": (1, 1, 0.4), "susto": (1.2, 1, 1.25), "triste": (1, 1, 0.8)}[m]
        for e in self.eyes:
            key(e, "scale", f, sc)
        for i, b in enumerate(self.brows):
            sx = -1 if i == 0 else 1
            rot = {"cerrado": 0.0, "neutral": 0.0, "sospecha": -0.35 * sx, "feliz": 0.2 * sx, "susto": 0.0, "triste": 0.4 * sx}[m]
            key(b, "rotation_euler", f, (0, rot, 0))


class Sueter(Criatura):
    """El suéter feo de la abuela: rojo con franjas verdes, reno bordado, ojos saltones en el cuello, mangas que se mueven,
    patitas que aparecen y un bolsillo con un bulto que se mueve (la pista). Frente hacia -Y. Alto ~1.3 (escala 1)."""

    def __init__(self, name, loc=(0, 0, 0), yaw=0.0, scale=1.0):
        self.setup_base(name, loc, yaw, scale)
        self.body_z = 0.42
        self.body = empty(name + "_cuerpo", (0, 0, self.body_z), self.root)
        b = self.body
        tm = tejido()
        box(name + "_torso", (1.0, 0.32, 0.95), (0, 0, 0.48), tm, b, bevel=0.08)
        box(name + "_puno", (1.02, 0.34, 0.12), (0, 0, 0.04), mat(VERDE, 0.95), b, bevel=0.04)
        torus(name + "_cuello", 0.2, 0.06, (0, 0, 0.95), VERDE, b, major=20, minor=8)
        # reno bordado
        rg = empty(name + "_reno", (0, -0.17, 0.5), b)
        box(name + "_reno_cara", (0.32, 0.03, 0.36), (0, 0, 0), mat("#8a5a33", 0.9), rg, bevel=0.06)
        sphere(name + "_reno_nariz", 0.07, (0, -0.03, -0.1), mat("#ff2a2a", 0.4, emit=0.6), rg, seg=12)
        for sx in (-1, 1):
            sphere(name + "_reno_ojo", 0.03, (0.08 * sx, -0.025, 0.06), "#14141b", rg, seg=8)
            box(name + "_cuerno", (0.04, 0.02, 0.22), (0.12 * sx, 0, 0.26), mat("#f2c14e", 0.8), rg).rotation_euler = (0, 0.4 * sx, 0)
            box(name + "_cuerno2", (0.12, 0.02, 0.04), (0.17 * sx, 0, 0.3), mat("#f2c14e", 0.8), rg)
        for k in range(7):  # copitos bordados
            box(name + "_copo", (0.05, 0.02, 0.05), (-0.42 + k * 0.14, -0.165, 0.84), mat("#ffffff", 0.9), b, rot=(0, 0.785, 0))
        # bolsillo con bulto
        box(name + "_bolsillo", (0.28, 0.04, 0.22), (0.28, -0.17, 0.2), mat(VERDE, 0.95), b, bevel=0.03)
        self.bulto = sphere(name + "_bulto", 0.1, (0.28, -0.2, 0.22), mat(VERDE, 0.95), b, scale=(1, 0.4, 0.8), seg=12)
        # ojos saltones en el cuello
        for sx in (-1, 1):
            e, p = _ojo(name + "_ojo", (0.13 * sx, -0.12, 1.06), b, r=0.11)
            self.eyes.append(e)
            self.pupils.append(p)
            self.brows.append(box(name + "_ceja", (0.16, 0.03, 0.035), (0.13 * sx, -0.14, 1.2), "#3a2a1a", b, bevel=0.012))
        # mangas
        self.arms_ = []
        for sx in (-1, 1):
            a = empty(name + "_manga", (0.5 * sx, 0, 0.85), b)
            box(name + "_manga_tela", (0.22, 0.24, 0.75), (0.06 * sx, 0, -0.35), tm, a, bevel=0.06)
            box(name + "_manga_puno", (0.24, 0.26, 0.1), (0.06 * sx, 0, -0.73), mat(VERDE, 0.95), a, bevel=0.03)
            a.rotation_euler = (0, -0.25 * sx, 0)
            self.arms_.append(a)
        for sx in (-1, 1):  # patitas (aparecen al cobrar vida)
            lg = empty(name + "_pata", (0.25 * sx, 0, 0.0), b)
            box(name + "_pata_tela", (0.12, 0.12, 0.32), (0, 0, -0.17), mat(CREMA, 0.9), lg, bevel=0.03)
            box(name + "_zapato", (0.17, 0.24, 0.09), (0, -0.05, -0.34), L.plastic("#2a1a12", 0.5), lg, bevel=0.03)
            key(lg, "scale", 1, (0, 0, 0), interp="CONSTANT")
            self.legs.append(lg)

    def arms(self, f, pose):
        for i, a in enumerate(self.arms_):
            sx = -1 if i == 0 else 1
            r = {"rest": (0, -0.25 * sx, 0), "up": (0, -2.6 * sx, 0), "out": (0, -1.4 * sx, 0), "abrazo": (-1.4, 0.5 * sx, 0),
                 "colgado": (0, -0.05 * sx, 0)}[pose]
            key(a, "rotation_euler", f, r)

    def wave_arms(self, f0, f1, step=5):
        f, k = f0, 0
        while f < f1:
            for i, a in enumerate(self.arms_):
                sx = -1 if i == 0 else 1
                key(a, "rotation_euler", f, ((0.6 if (k + i) % 2 else -0.6), -0.9 * sx, 0))
            f += step
            k += 1

    def bulto_mueve(self, f0, f1, step=4):
        """La pista: el bulto del bolsillo se mueve."""
        f, k = f0, 0
        while f < f1:
            key(self.bulto, "location", f, (0.28 + (0.04 if k % 2 else -0.03), -0.2 - (0.03 if k % 3 == 0 else 0), 0.22 + (0.03 if k % 2 else 0)))
            f += step
            k += 1
        key(self.bulto, "location", f1, (0.28, -0.2, 0.22))


def sueter_puesto(av):
    """El suéter sobre JC (torso + mangas). Devuelve objetos para mostrar con escala."""
    tm = tejido()
    objs = []
    t = box(av.name + "_sp_torso", (W + 0.06, U + 0.06, W * 0.98), (0, 0, W + U), tm, av.root, bevel=0.03)
    rg = empty(av.name + "_sp_reno", (0, -(U / 2 + 0.04), W + U + 0.02), av.root)
    box(av.name + "_sp_reno_cara", (0.26, 0.02, 0.3), (0, 0, 0), mat("#8a5a33", 0.9), rg, bevel=0.05)
    sphere(av.name + "_sp_nariz", 0.06, (0, -0.02, -0.08), mat("#ff2a2a", 0.4, emit=0.8), rg, seg=12)
    for sx in (-1, 1):
        box(av.name + "_sp_cuerno", (0.035, 0.02, 0.18), (0.1 * sx, 0, 0.22), mat("#f2c14e", 0.8), rg).rotation_euler = (0, 0.4 * sx, 0)
    objs += [t, rg]
    for i, sh in enumerate(av.shoulders):
        m = box(av.name + "_sp_manga", (U + 0.05, U + 0.05, W - 0.15), (0, 0, -(W - 0.2) / 2 + 0.06), tm, sh, bevel=0.03)
        objs.append(m)
    for o in objs:
        key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
    return objs


def mostrar(objs, f, on):
    for o in objs:
        key(o, "scale", f, (1, 1, 1) if on else (0, 0, 0), interp="CONSTANT")


# ================================================================ regalos rechazados con patas
class RegaloVivo(Criatura):
    def __init__(self, name, tipo, loc=(0, 0, 0), yaw=0.0, scale=1.0):
        self.setup_base(name, loc, yaw, scale)
        self.body_z = 0.3
        self.body = empty(name + "_cuerpo", (0, 0, self.body_z), self.root)
        b = self.body
        top = 0.6
        if tipo == "calcetines":
            for sx in (-1, 1):
                box(name + "_media", (0.2, 0.16, 0.55), (0.13 * sx, 0, 0.3), L.stripes("#ff7b1c", "#2f6fdc", 9.0, "Z"), b, bevel=0.05)
                box(name + "_talon", (0.2, 0.3, 0.16), (0.13 * sx, -0.1, 0.06), mat("#ff7b1c", 0.9), b, bevel=0.05)
            top = 0.6
        elif tipo == "colonia":
            box(name + "_frasco", (0.34, 0.2, 0.46), (0, 0, 0.25), RI._glass(name + "_vidrio"), b, bevel=0.05)
            box(name + "_liquido", (0.3, 0.16, 0.3), (0, 0, 0.18), mat("#9b5de5", 0.2, emit=0.3), b, bevel=0.04)
            cyl(name + "_tapa", 0.08, 0.14, (0, 0, 0.55), mat("#e8b923", 0.2, metal=0.8), b, verts=12)
            top = 0.5
        elif tipo == "libro":
            box(name + "_tapas", (0.5, 0.16, 0.62), (0, 0, 0.32), L.plastic("#2f6fdc", 0.5), b, bevel=0.02)
            box(name + "_hojas", (0.46, 0.17, 0.58), (0.02, 0, 0.32), mat("#fbfbf4", 0.8), b)
            C.text(name + "_titulo", "MATE", (0, -0.09, 0.42), 0.12, "#ffd23f", b, emit=0.2)
            top = 0.62
        elif tipo == "corbata":
            box(name + "_nudo", (0.14, 0.08, 0.12), (0, 0, 0.62), L.plastic("#e8322e", 0.5), b, bevel=0.03)
            box(name + "_tela", (0.24, 0.06, 0.6), (0, 0, 0.28), L.stripes("#e8322e", "#ffd23f", 10.0, "Z"), b, bevel=0.03)
            top = 0.6
        else:  # caja de regalo genérica
            box(name + "_caja", (0.55, 0.5, 0.45), (0, 0, 0.22), L.plastic(tipo, 0.5), b, bevel=0.03)
            box(name + "_cinta1", (0.57, 0.1, 0.47), (0, 0, 0.22), L.plastic("#ffd23f", 0.4), b)
            box(name + "_cinta2", (0.1, 0.52, 0.47), (0, 0, 0.22), L.plastic("#ffd23f", 0.4), b)
            top = 0.42
        for sx in (-1, 1):
            e, p = _ojo(name + "_ojo", (0.09 * sx, -0.12, top - 0.12), b, r=0.075)
            self.eyes.append(e)
            self.pupils.append(p)
            self.brows.append(box(name + "_ceja", (0.1, 0.02, 0.025), (0.09 * sx, -0.14, top - 0.02), "#2a1a12", b))
        for sx in (-1, 1):
            lg = empty(name + "_pata", (0.1 * sx, 0, 0.0), b)
            box(name + "_pata_l", (0.05, 0.05, 0.26), (0, 0, -0.13), "#2a1a12", lg)
            box(name + "_pie", (0.1, 0.14, 0.05), (0, -0.03, -0.27), "#2a1a12", lg)
            self.legs.append(lg)


def caja_regalo(name, loc, size=(0.6, 0.6, 0.5), color="#2f6fdc", cinta="#ffd23f", parent=None, rot=0.0):
    g = empty(name, loc, parent)
    g.rotation_euler = (0, 0, rot)
    sx, sy, sz = size
    box(name + "_caja", (sx, sy, sz), (0, 0, sz / 2), L.plastic(color, 0.5), g, bevel=0.02)
    box(name + "_c1", (sx + 0.02, 0.09, sz + 0.02), (0, 0, sz / 2), L.plastic(cinta, 0.35), g)
    box(name + "_c2", (0.09, sy + 0.02, sz + 0.02), (0, 0, sz / 2), L.plastic(cinta, 0.35), g)
    for sx_ in (-1, 1):
        sphere(name + "_lazo", 0.09, (0.08 * sx_, 0, sz + 0.06), L.plastic(cinta, 0.35), g, scale=(1.3, 0.6, 0.8), seg=10)
    return g


def caja_abierta(name, loc, parent=None, color="#e8322e"):
    """La caja del regalo de la abuela, abierta, con papel de seda."""
    g = empty(name, loc, parent)
    box(name + "_fondo", (0.9, 0.6, 0.35), (0, 0, 0.17), L.plastic(color, 0.5), g, bevel=0.02)
    tapa = box(name + "_tapa", (0.94, 0.64, 0.08), (0, 0.45, 0.05), L.plastic(color, 0.5), g, bevel=0.02)
    for k in range(5):
        sphere(name + "_seda", 0.18, (-0.3 + k * 0.15, 0, 0.36), mat("#ffffff", 0.9), g, scale=(1, 1.3, 0.4), seg=8)
    return g


def consola(name, parent, loc=(0, -0.25, -W + 0.12)):
    """Consola portátil de bloques (en la mano)."""
    g = empty(name, loc, parent)
    box(name + "_cuerpo", (0.5, 0.06, 0.3), (0, 0, 0), L.plastic("#3a3d44", 0.4), g, bevel=0.04)
    box(name + "_pantalla", (0.24, 0.02, 0.18), (0, -0.035, 0.0), C.glow("#4fd1ff", 2.5), g)
    box(name + "_cruz1", (0.08, 0.02, 0.025), (-0.17, -0.035, 0.0), "#14141b", g)
    box(name + "_cruz2", (0.025, 0.02, 0.08), (-0.17, -0.035, 0.0), "#14141b", g)
    for k, c in enumerate(("#e8322e", "#ffd23f")):
        sphere(name + "_boton", 0.022, (0.15 + k * 0.05, -0.035, 0.02 - k * 0.04), c, g, seg=8)
    g.rotation_euler = (-math.pi / 2, 0, 0)
    key(g, "scale", 1, (0, 0, 0), interp="CONSTANT")
    return g


def nota(name, parent, loc=(0, -0.22, -W + 0.15)):
    g = empty(name, loc, parent)
    box(name + "_papel", (0.5, 0.015, 0.36), (0, 0, 0.18), mat("#fff8e6", 0.85), g)
    C.text(name + "_t1", "Solo para", (0, -0.012, 0.25), 0.06, "#7b3fa0", g)
    C.text(name + "_t2", "quien se lo ponga :)", (0, -0.012, 0.15), 0.05, "#7b3fa0", g)
    g.rotation_euler = (-math.pi / 2, 0, 0)
    key(g, "scale", 1, (0, 0, 0), interp="CONSTANT")
    return g


# ================================================================ sets
def arbol_navidad(name, loc, h=3.0, parent=None, seed=1):
    g = empty(name, loc, parent)
    rr = random.Random(seed)
    lm = L.leaf("#2e8b3d", "#1d5e2a")
    cyl(name + "_tronco", 0.15, 0.4, (0, 0, 0.2), L.bark(), g)
    levels = 4
    for k in range(levels):
        r = (1.25 - k * 0.26) * h / 3
        z = 0.35 + k * h * 0.2
        bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=r, depth=h * 0.33, location=(0, 0, 0))
        o = bpy.context.active_object
        o.name = name + "_capa"
        o.parent = g
        o.location = (0, 0, z + h * 0.16)
        o.data.materials.append(lm)
    lights = []
    cols = ("#ffd23f", "#e8322e", "#4fd1ff", "#ff7eb6", "#7CFF4F")
    for k in range(40):
        t = rr.random()
        z = 0.5 + t * h * 0.78
        r = (1.2 * h / 3) * (1 - t * 0.85) + 0.02
        a = rr.uniform(0, math.tau)
        o = sphere(name + "_luz", 0.05, (r * math.cos(a), r * math.sin(a), z), mat(cols[k % 5], 0.3, emit=4.0), g, seg=8)
        lights.append(o)
    for k in range(12):
        t = rr.random()
        z = 0.55 + t * h * 0.7
        r = (1.2 * h / 3) * (1 - t * 0.85) + 0.05
        a = rr.uniform(0, math.tau)
        sphere(name + "_bola", 0.1, (r * math.cos(a), r * math.sin(a), z), mat(rr.choice(("#e8322e", "#e8b923", "#2f6fdc")), 0.2, metal=0.6), g, seg=12)
    estrella = empty(name + "_estrella", (0, 0, h * 0.98 + 0.4), g)
    for k in range(5):
        a = k / 5 * math.tau
        box(name + "_punta", (0.08, 0.06, 0.32), (0.12 * math.sin(a), 0, 0.12 * math.cos(a)), mat("#ffd23f", 0.2, emit=3.0), estrella,
            rot=(0, a, 0))
    return g, estrella


def chimenea(name, loc, parent=None):
    g = empty(name, loc, parent)
    box(name + "_ladrillo", (2.2, 0.6, 1.8), (0, 0, 0.9), C.brick(), g)
    box(name + "_boca", (1.2, 0.62, 0.9), (0, -0.02, 0.5), mat("#1a1210", 0.9), g)
    box(name + "_repisa", (2.5, 0.75, 0.14), (0, -0.05, 1.85), L.wood("#7a4b2a", "#4a2814", 2.0), g)
    fuego = sphere(name + "_fuego", 0.32, (0, -0.1, 0.35), C.glow("#ff9a2e", 6.0), g, scale=(1.4, 0.6, 1.0), seg=12)
    C.point_light(name + "_luz", (loc[0], loc[1] - 0.8, 0.7), 140, "#ff9a3c", 0.4)
    for k, c in enumerate(("#e8322e", "#1f7a3d", "#2f6fdc")):
        m = empty(name + "_media", (-0.7 + k * 0.7, -0.45, 1.75), g)
        box(name + "_media_t", (0.24, 0.1, 0.45), (0, 0, -0.25), L.stripes(c, "#ffffff", 8.0, "Z"), m, bevel=0.04)
        box(name + "_media_p", (0.36, 0.1, 0.15), (0.06, 0, -0.45), mat(c, 0.9), m, bevel=0.04)
    return g, fuego


def sala_navidad(name, origin, noche=False, wall="#f6e2c4"):
    """Sala de la abuela en la mañana de Navidad. Open side -Y. Árbol a la derecha del fondo, chimenea al centro,
    ventana nevada a la izquierda (por donde escapa el suéter), sofá, regalos."""
    ox, oy, oz = origin
    g = C.room(name, origin, (10, 8, 3.4), wall=wall, floor=L.wood("#b88452", "#8a5a33", 2.0), wainscot="#a33b3b")
    arbol, estrella = arbol_navidad(name + "_arbol", (3.0, 2.3, 0), h=2.9, parent=g)
    chim, fuego = chimenea(name + "_chimenea", (0.0, 3.6, 0), g)
    # ventana nevada (pared -X)
    box(name + "_ventana", (0.06, 1.8, 1.5), (-4.93, 0.8, 1.7), C.glow("#1d2b5a" if noche else "#e8f6ff", 0.9 if noche else 2.4), g)
    box(name + "_ventana_marco", (0.1, 2.0, 1.7), (-4.96, 0.8, 1.7), "#ffffff", g)
    box(name + "_ventana_cruz", (0.12, 0.08, 1.5), (-4.9, 0.8, 1.7), "#ffffff", g)
    box(name + "_alfeizar", (0.4, 2.1, 0.1), (-4.8, 0.8, 0.92), "#ffffff", g)
    C.area_light(name + "_sol", (ox - 4.4, oy + 0.8, oz + 1.8), 2.0, 40 if noche else 220, "#9fb8ff" if noche else "#eaf6ff", rot=(0, -math.pi / 2, 0))
    # sofá
    soft = L.plastic("#3f6fb5", 0.85)
    box(name + "_sofa", (2.6, 0.9, 0.45), (-2.6, 2.6, 0.42), soft, g, bevel=0.1)
    box(name + "_respaldo", (2.6, 0.3, 0.75), (-2.6, 3.05, 0.8), soft, g, bevel=0.1)
    for sx in (-1, 1):
        box(name + "_brazo_sofa", (0.3, 0.9, 0.6), (-2.6 + 1.3 * sx, 2.6, 0.6), soft, g, bevel=0.1)
    box(name + "_alfombra", (4.0, 3.0, 0.02), (0.0, 0.6, 0.01), L.checker("#a33b3b", "#f4ead2", 3.0, 0.9), g)
    # regalos al pie del árbol
    rr = random.Random(3)
    for k in range(7):
        a = k / 7 * math.pi * 1.2 + 2.6
        caja_regalo(f"{name}_regalo{k}", (3.0 + 1.25 * math.cos(a), 2.3 + 0.9 * math.sin(a), 0),
                    size=(rr.uniform(0.35, 0.6), rr.uniform(0.35, 0.6), rr.uniform(0.25, 0.5)),
                    color=rr.choice(("#2f6fdc", "#e8322e", "#2eae5a", "#9b5de5", "#ffd23f")),
                    cinta=rr.choice(("#ffd23f", "#ffffff", "#e8322e")), parent=g, rot=rr.uniform(-0.4, 0.4))
    # guirnaldas en la pared del fondo
    for k in range(3):
        y = 3.85
        import isla_feria as FE
        FE.guirnalda(f"{name}_guir{k}", (ox - 4.5 + k * 3, oy + y, oz + 3.1), (ox - 1.5 + k * 3, oy + y, oz + 3.1), n=10, sag=0.4,
                     colors=("#e8322e", "#1f7a3d", "#ffd23f", "#ffffff"))
    # mesa de centro con chocolate
    box(name + "_mesa", (1.4, 0.8, 0.4), (-2.4, 1.2, 0.2), L.wood("#7a4b2a", "#4a2814", 2.0), g, bevel=0.03)
    for k in range(2):
        cyl(f"{name}_taza{k}", 0.08, 0.16, (-2.7 + k * 0.5, 1.2, 0.48), L.plastic("#ffffff", 0.3), g, verts=14)
    return dict(g=g, arbol=(ox + 3.0, oy + 2.3), estrella=estrella, fuego=fuego)


def pino(name, loc, h=4.0, parent=None, nieve=True):
    g = empty(name, loc, parent)
    cyl(name + "_tronco", 0.18, 0.6, (0, 0, 0.3), L.bark(), g)
    for k in range(3):
        r = (1.3 - k * 0.32) * h / 4
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=r, depth=h * 0.38, location=(0, 0, 0))
        o = bpy.context.active_object
        o.name = name + "_capa"
        o.parent = g
        o.location = (0, 0, 0.5 + k * h * 0.24 + h * 0.19)
        o.data.materials.append(L.leaf("#2a7a45", "#1a5a32"))
        if nieve:
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=r * 0.55, depth=h * 0.16, location=(0, 0, 0))
            s = bpy.context.active_object
            s.name = name + "_nieve"
            s.parent = g
            s.location = (0, 0, 0.5 + k * h * 0.24 + h * 0.31)
            s.data.materials.append(mat("#f7fbff", 0.7))
    return g


def nieve_suelo():
    return mat("#f2f7fc", 0.75)


def copos(name, center, size, f0, f1, n=160, seed=5, fall=4.0):
    """Nieve que cae: cada copo baja en bucle lento."""
    rr = random.Random(seed)
    m = mat("#ffffff", 0.4, emit=0.8)
    g = empty(name, center)
    for k in range(n):
        x, y = rr.uniform(-size[0] / 2, size[0] / 2), rr.uniform(-size[1] / 2, size[1] / 2)
        z0 = rr.uniform(0, size[2])
        o = sphere(f"{name}{k}", rr.uniform(0.02, 0.045), (x, y, z0), m, g, seg=6, smooth=False)
        period = rr.randint(90, 160)
        f = f0 - rr.randint(0, period)
        while f < f1:
            key(o, "location", f, (x, y, size[2]), interp="LINEAR")
            key(o, "location", f + period - 1, (x + rr.uniform(-0.4, 0.4), y, 0.0), interp="CONSTANT")
            f += period
    return g


def calle_nevada(name, origin):
    """Calle del pueblo con nieve: eje Y, casitas a los lados con techos nevados, faroles, muñeco de nieve."""
    ox, oy, oz = origin
    g = empty(name, origin)
    box(name + "_suelo", (90, 90, 0.1), (0, 0, -0.06), nieve_suelo(), g)
    box(name + "_camino", (5.0, 60, 0.05), (0, 5, 0.0), mat("#d9e4ef", 0.8), g)
    casas = [(-8, -4, math.pi / 2, "#ffd9a0", "#c0392b"), (-8, 6, math.pi / 2, "#c9e6ff", "#1f7a3d"), (-8, 16, math.pi / 2, "#ffc4d6", "#c0392b"),
             (8, -2, -math.pi / 2, "#e0d4ff", "#1f7a3d"), (8, 9, -math.pi / 2, "#fff1b0", "#c0392b"), (8, 20, -math.pi / 2, "#d0f0c0", "#2f6fdc")]
    for k, (x, y, yw, wc, rc) in enumerate(casas):
        RI._casita(name + f"_casa{k}", (ox + x, oy + y, 0), yw, 7, 5, 5.5, wc, rc, seed=k + 40)
        box(name + f"_techo_nieve{k}", (5.6, 7.4, 0.25), (x, y, 5.8), mat("#f7fbff", 0.7), g)
    for k, y in enumerate((-6, 4, 14, 24)):
        for sx in (-1, 1):
            C.street_lamp(name + f"_farol{k}", (ox + 3.4 * sx, oy + y, oz), yaw=(math.pi / 2 if sx < 0 else -math.pi / 2), on=1.0)
    # muñeco de nieve
    mn = empty(name + "_muneco", (-4.0, 2.0, 0), g)
    for k, r in enumerate((0.55, 0.42, 0.3)):
        sphere(name + "_bola", r, (0, 0, (0.5, 1.3, 1.95)[k]), mat("#ffffff", 0.6), mn, seg=16)
    cyl(name + "_nariz", 0.05, 0.3, (0, -0.35, 1.95), L.plastic("#ff7b1c", 0.5), mn, rot=(math.pi / 2, 0, 0), verts=8)
    box(name + "_bufanda", (0.7, 0.7, 0.12), (0, 0, 1.65), L.stripes("#e8322e", "#ffffff", 6.0, "X"), mn, bevel=0.05)
    for k in range(10):
        pino(name + f"_pino{k}", (ox + (-14 if k % 2 else 14) + random.Random(k).uniform(-2, 2), oy - 8 + k * 4, oz), h=4.5)
    import isla_feria as FE
    FE.guirnalda(name + "_guir", (ox - 4.5, oy + 10, oz + 5), (ox + 4.5, oy + 10, oz + 5), n=14, sag=0.7,
                 colors=("#e8322e", "#1f7a3d", "#ffd23f", "#ffffff"))
    return g


def bosque_rechazados(name, origin, seed=8):
    """Claro en el bosque nevado: cartel, decenas de regalos rechazados sentados en círculo, pinos alrededor."""
    ox, oy, oz = origin
    g = empty(name, origin)
    box(name + "_suelo", (90, 90, 0.1), (0, 0, -0.06), nieve_suelo(), g)
    rr = random.Random(seed)
    for k in range(26):
        a = k / 26 * math.tau + rr.uniform(-0.1, 0.1)
        r = rr.uniform(9, 16)
        if math.sin(a) < -0.6:
            continue
        pino(name + f"_pino{k}", (ox + r * math.cos(a), oy + r * math.sin(a), oz), h=rr.uniform(4, 6.5))
    # cartel
    c = empty(name + "_cartel", (2.8, -5.0, 0), g)
    c.rotation_euler = (0, 0, 0.25)
    for sx in (-1, 1):
        box(name + "_poste", (0.15, 0.15, 2.6), (1.5 * sx, 0, 1.3), L.wood("#6b3e22", "#4a2814", 2.0), c)
    box(name + "_tabla", (3.6, 0.12, 1.3), (0, 0, 2.1), L.wood("#a8653a", "#7a4524", 2.0), c, bevel=0.04)
    box(name + "_tabla_nieve", (3.7, 0.3, 0.12), (0, 0, 2.8), mat("#f7fbff", 0.7), c)
    C.text(name + "_t1", "BOSQUE DE LOS", (0, -0.08, 2.4), 0.26, "#fff6d0", c, emit=0.4)
    C.text(name + "_t2", "REGALOS RECHAZADOS", (0, -0.08, 1.95), 0.27, "#ffd23f", c, emit=0.5)
    C.text(name + "_t3", ":(", (0, -0.08, 1.6), 0.2, "#fff6d0", c, emit=0.3)
    # regalos tristes amontonados (cajas con ojitos)
    cajas = []
    for k in range(18):
        a = k / 18 * math.tau
        r = rr.uniform(3.0, 5.2)
        col = rr.choice(("#2f6fdc", "#e8322e", "#2eae5a", "#9b5de5", "#ffd23f", "#ff7b1c"))
        rv = RegaloVivo(f"{name}_triste{k}", col, (ox + r * math.cos(a), oy + 1.5 + r * math.sin(a), oz),
                        yaw=math.atan2(-math.cos(a), math.sin(a)) + math.pi, scale=rr.uniform(0.8, 1.2))
        rv.mood(1, "triste")
        cajas.append(rv)
    # fogata pequeña en el centro
    fog = empty(name + "_fogata", (0, 1.5, 0), g)
    for k in range(5):
        a = k / 5 * math.tau
        box(name + "_lena", (0.8, 0.12, 0.12), (0.2 * math.cos(a), 0.2 * math.sin(a), 0.08), L.wood("#6b3e22", "#4a2814", 2.0), fog, rot=(0, 0, a))
    sphere(name + "_llama", 0.3, (0, 0, 0.35), C.glow("#ff9a2e", 5.0), fog, scale=(1, 1, 1.5), seg=12)
    C.point_light(name + "_luz", (ox, oy + 1.5, oz + 0.8), 120, "#ff9a3c", 0.4)
    return dict(g=g, cajas=cajas)
