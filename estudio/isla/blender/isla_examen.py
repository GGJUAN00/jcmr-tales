"""Kit para "En esta escuela, el examen te busca": el Examen (criatura de papel con dientes de clip, ojos, cejas, brazos de tira),
el disfraz de planta de JC, la mochila gigante de Martín, el avión de papel, la nota "3", el timbre y el pasillo de casilleros."""
import math
import random

import bpy

from isla_lib import *  # noqa
import isla_look as L
import isla_city as C
import isla_rbx2 as R2
import isla_mascota as M

U, W = R2.U, R2.W


def tri_mesh(name, verts, faces, color, parent=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = link(bpy.data.objects.new(name, me))
    o.data.materials.append(color if not isinstance(color, str) else mat(color, 0.7))
    o.parent = parent
    o.location = loc
    return o


# ================================================================ el Examen
class Examen:
    """Hoja de examen viva. Frente hacia -Y. Alto ~2.1 (escala 1). Partes animables: cuerpo (squash), mandíbula, cejas,
    ojos (parpadeo/feliz), pupilas, brazos (tiras de papel), piernas (tiras)."""

    def __init__(self, name, titulo="MATEMÁTICAS", papel="#fbfbf4", tinta="#2f6fdc", loc=(0, 0, 0), yaw=0.0, scale=1.0):
        self.name = name
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (scale,) * 3
        self.base_scale = scale
        r = self.root
        self.body = empty(name + "_cuerpo", (0, 0, 0.55), r)
        b = self.body
        pm = mat(papel, 0.85)
        box(name + "_hoja", (1.45, 0.05, 1.9), (0, 0, 0.95), pm, b, bevel=0.01)
        # esquina doblada
        tri_mesh(name + "_dobles", [(0.725, -0.03, 1.9), (0.725, -0.03, 1.62), (0.445, -0.03, 1.9)], [(0, 1, 2)], mat("#e6e3d2", 0.8), b)
        box(name + "_esquina_tapa", (0.26, 0.052, 0.26), (0.6, 0.0, 1.78), mat("#f0eee2", 0.8), b).rotation_euler = (0, math.pi / 4, 0)
        lm = mat("#a9c8ee", 0.7)
        for k in range(9):
            box(name + "_renglon", (1.3, 0.008, 0.012), (0.02, -0.028, 0.25 + k * 0.13), lm, b)
        box(name + "_margen", (0.014, 0.008, 1.8), (-0.55, -0.029, 0.95), mat("#e8322e", 0.6), b)
        C.text(name + "_titulo", titulo, (0.0, -0.035, 1.68), 0.15 if len(titulo) > 9 else 0.18, tinta, b, emit=0.15)
        C.text(name + "_p1", "1)  7 × 8 = ___", (-0.18, -0.035, 0.42), 0.085, "#3a3d44", b)
        C.text(name + "_p2", "2)  ¿?  ÷  ¿?", (-0.2, -0.035, 0.28), 0.085, "#3a3d44", b)
        # ojos
        self.eyes, self.pupils = [], []
        for sx in (-1, 1):
            e = empty(name + "_ojo", (0.3 * sx, -0.03, 1.32), b)
            sphere(name + "_ojo_blanco", 0.17, (0, 0, 0), "#ffffff", e, scale=(1, 0.35, 1.1), seg=20)
            p = sphere(name + "_pupila", 0.075, (0.0, -0.06, -0.02), "#14141b", e, scale=(1, 0.5, 1), seg=14)
            sphere(name + "_brillo", 0.022, (0.03, -0.1, 0.03), mat("#ffffff", 0.3, emit=1.0), p, seg=8)
            self.eyes.append(e)
            self.pupils.append(p)
        self.brows = []
        for sx in (-1, 1):
            br = box(name + "_ceja", (0.3, 0.04, 0.06), (0.3 * sx, -0.05, 1.56), "#2a2a33", b, bevel=0.02)
            self.brows.append(br)
        # boca con dientes de clip
        self.mouth = empty(name + "_boca", (0, -0.03, 0.88), b)
        box(name + "_boca_fondo", (0.78, 0.02, 0.36), (0, 0.0, -0.02), mat("#4a1212", 0.7), self.mouth, bevel=0.06)
        cm = mat("#c9ced6", 0.22, metal=0.9)
        for k in range(5):
            x = -0.3 + k * 0.15
            torus(name + "_clip_sup", 0.05, 0.012, (x, -0.025, 0.1), "#c9ced6", self.mouth, rot=(math.pi / 2, 0, 0), major=14, minor=5).scale = (0.7, 1.4, 1)
        self.jaw = empty(name + "_mandibula", (0, -0.03, -0.08), self.mouth)
        for k in range(5):
            x = -0.3 + k * 0.15
            t = torus(name + "_clip_inf", 0.05, 0.012, (x, 0.0, 0.0), "#c9ced6", self.jaw, rot=(math.pi / 2, 0, 0), major=14, minor=5)
            t.scale = (0.7, 1.4, 1)
        for o in self.mouth.children:
            if "_clip" in o.name:
                o.data.materials.clear()
                o.data.materials.append(cm)
        # brazos (tiras de papel) y piernas
        self.arms_ = []
        for sx in (-1, 1):
            a = empty(name + "_brazo", (0.74 * sx, 0, 1.1), b)
            box(name + "_brazo_tira", (0.12, 0.03, 0.7), (0.06 * sx, 0, -0.33), pm, a, bevel=0.01)
            box(name + "_mano", (0.2, 0.04, 0.16), (0.06 * sx, 0, -0.72), pm, a, bevel=0.03)
            a.rotation_euler = (0, -0.35 * sx, 0)
            self.arms_.append(a)
        self.legs = []
        for sx in (-1, 1):
            lg = empty(name + "_pierna", (0.3 * sx, 0, 0.05), b)
            box(name + "_pierna_tira", (0.14, 0.03, 0.55), (0, 0, -0.27), pm, lg, bevel=0.01)
            box(name + "_pie", (0.26, 0.2, 0.06), (0, -0.06, -0.55), pm, lg, bevel=0.02)
            self.legs.append(lg)
        self.mood(1, "malo")

    # ---- control
    def place(self, f, loc, yaw=None):
        key(self.root, "location", f, loc, interp="CONSTANT")
        if yaw is not None:
            key(self.root, "rotation_euler", f, yaw, index=2, interp="CONSTANT")

    def show(self, f, on=True):
        s = self.base_scale if on else 0.0
        key(self.root, "scale", f, (s, s, s), interp="CONSTANT")

    def mood(self, f, m, dur=3):
        """malo (cejas en V, pupilas pequeñas), triste (cejas caídas hacia fuera), feliz (ojos media luna), sorpresa."""
        for i, br in enumerate(self.brows):
            sx = -1 if i == 0 else 1
            rot = {"malo": -0.45 * sx, "triste": 0.45 * sx, "feliz": 0.15 * sx, "sorpresa": 0.0, "neutral": 0.0}[m]
            z = {"malo": 1.53, "triste": 1.55, "feliz": 1.6, "sorpresa": 1.66, "neutral": 1.57}[m]
            key(br, "rotation_euler", f, (0, rot, 0))
            key(br, "location", f, (0.3 * sx, -0.05, z))
        for e in self.eyes:
            key(e, "scale", f, {"malo": (1, 1, 0.75), "triste": (1, 1, 0.9), "feliz": (1, 1, 0.35), "sorpresa": (1.15, 1, 1.2), "neutral": (1, 1, 1)}[m])
        for p in self.pupils:
            key(p, "scale", f, {"malo": (0.8, 0.8, 0.8), "triste": (1.2, 1.2, 1.2), "feliz": (1, 1, 1), "sorpresa": (0.7, 0.7, 0.7), "neutral": (1, 1, 1)}[m])
        key(self.jaw, "location", f, (0, -0.03, {"malo": -0.08, "triste": -0.0, "feliz": -0.14, "sorpresa": -0.2, "neutral": -0.04}[m]))
        key(self.mouth, "scale", f, {"malo": (1, 1, 1), "triste": (0.6, 1, 0.45), "feliz": (1.1, 1, 1.15), "sorpresa": (0.7, 1, 1.2), "neutral": (0.8, 1, 0.6)}[m])

    def chomp(self, f0, f1, step=5, amp=0.16):
        f, k = f0, 0
        while f < f1:
            key(self.jaw, "location", f, (0, -0.03, -0.04 - (amp if k % 2 else 0.0)))
            f += step
            k += 1

    def talk(self, f0, f1):
        self.chomp(f0, f1, step=3, amp=0.09)

    def sigh(self, f, dur=24):
        """Suspiro: el papel se infla y se desinfla, brazos caen."""
        key(self.body, "scale", f, (1, 1, 1))
        key(self.body, "scale", f + dur * 0.4, (1.05, 1, 1.06))
        key(self.body, "scale", f + dur, (0.98, 1, 0.9))
        key(self.body, "rotation_euler", f, (0, 0, 0))
        key(self.body, "rotation_euler", f + dur, (0.15, 0, 0))
        for i, a in enumerate(self.arms_):
            sx = -1 if i == 0 else 1
            key(a, "rotation_euler", f + dur * 0.4, (0, -0.5 * sx, 0))
            key(a, "rotation_euler", f + dur, (0, -0.08 * sx, 0))

    def arms(self, f, pose, dur=4):
        for i, a in enumerate(self.arms_):
            sx = -1 if i == 0 else 1
            r = {"rest": (0, -0.35 * sx, 0), "up": (0, -2.6 * sx, 0), "grab": (-1.3, -0.2 * sx, 0), "down": (0, -0.08 * sx, 0),
                 "out": (0, -1.4 * sx, 0)}[pose]
            key(a, "rotation_euler", f, r)
            if dur:
                pass

    def wave(self, f0, f1, side=1):
        a = self.arms_[side]
        sx = -1 if side == 0 else 1
        f, k = f0, 0
        while f < f1:
            key(a, "rotation_euler", f, (0, (-2.4 if k % 2 else -2.9) * sx, 0))
            f += 6
            k += 1
        key(a, "rotation_euler", f1, (0, -0.35 * sx, 0))

    def hop(self, f0, f1, p0, p1, step=10, h=0.35, yaw=None):
        """Avanza a saltitos (cuerpo rebota, piernas se abren)."""
        if yaw is not None:
            key(self.root, "rotation_euler", f0, yaw, index=2, interp="CONSTANT")
        n = max(1, round((f1 - f0) / step))
        for k in range(n + 1):
            t = k / n
            f = f0 + (f1 - f0) * t
            p = tuple(p0[i] + (p1[i] - p0[i]) * t for i in range(3))
            key(self.root, "location", f, p, interp="LINEAR")
            if k < n:
                fm = f + (f1 - f0) / n / 2
                pm = tuple(p0[i] + (p1[i] - p0[i]) * (t + 0.5 / n) for i in range(3))
                key(self.root, "location", fm, (pm[0], pm[1], pm[2] + h))
                for i, lg in enumerate(self.legs):
                    key(lg, "rotation_euler", f, (0, 0, 0))
                    key(lg, "rotation_euler", fm, ((0.5 if i else -0.5), 0, 0))
                key(self.body, "scale", f, (1.05, 1, 0.94))
                key(self.body, "scale", fm, (0.96, 1, 1.06))
        key(self.body, "scale", f1, (1, 1, 1))
        for lg in self.legs:
            key(lg, "rotation_euler", f1, (0, 0, 0))

    def lunge(self, f0, f1, p0, p1):
        """Salto hacia delante con la boca abierta (gancho)."""
        key(self.root, "location", f0, p0)
        mid = tuple((p0[i] + p1[i]) / 2 for i in range(3))
        key(self.root, "location", (f0 + f1) / 2, (mid[0], mid[1], mid[2] + 0.6))
        key(self.root, "location", f1, p1)
        key(self.body, "rotation_euler", f0, (0, 0, 0))
        key(self.body, "rotation_euler", (f0 + f1) / 2, (0.35, 0, 0))
        key(self.jaw, "location", f0, (0, -0.03, -0.25))
        self.arms(f0, "grab")

    def idle(self, f0, f1, amp=0.03, period=26):
        f, k = f0, 0
        while f < f1:
            key(self.body, "location", f, (0, 0, 0.55 + (amp if k % 2 else 0)))
            f += period / 2
            k += 1

    def look(self, f, dx=0.0, dz=0.0):
        for p in self.pupils:
            key(p, "location", f, (dx, -0.06, -0.02 + dz))

    def blinks(self, f0, f1, seed=3):
        rr = random.Random(seed)
        f = f0 + rr.randint(20, 60)
        while f < f1 - 8:
            for e in self.eyes:
                sc = e.scale.copy()
                key(e, "scale", f, tuple(sc), interp="LINEAR")
            f += rr.randint(70, 140)


def lagrima(name, parent, f0, f1, side=1):
    """Gota azul que cae del ojo del examen."""
    t = sphere(name, 0.05, (0.3 * side, -0.07, 1.2), mat("#6cc4ff", 0.1, emit=0.4), parent, scale=(1, 0.6, 1.4), seg=10)
    key(t, "scale", 1, (0, 0, 0), interp="CONSTANT")
    key(t, "scale", f0, (1, 0.6, 1.4), interp="CONSTANT")
    key(t, "location", f0, (0.3 * side, -0.07, 1.18))
    key(t, "location", f1 - 1, (0.32 * side, -0.07, 0.55))
    key(t, "scale", f1, (0, 0, 0), interp="CONSTANT")
    return t


# ================================================================ disfraz y utilería
def disfraz_planta(av):
    """Maceta de barro alrededor de las piernas + hojas en la cabeza. Devuelve objetos para mostrar/ocultar."""
    objs = []
    pg = empty(av.name + "_maceta", (0, 0, 0.45), av.root)
    cyl(av.name + "_maceta_cuerpo", 0.62, 0.95, (0, 0, 0.0), L.plastic("#c8693a", 0.75), pg, verts=20)
    cyl(av.name + "_maceta_borde", 0.7, 0.16, (0, 0, 0.5), L.plastic("#b45a2e", 0.75), pg, verts=20)
    cyl(av.name + "_tierra", 0.6, 0.05, (0, 0, 0.56), L.dirt(), pg, verts=20)
    objs.append(pg)
    hg = empty(av.name + "_hojas", (0, 0, 0.3), av.head)
    rr = random.Random(7)
    for k in range(9):
        a = k / 9 * math.tau
        lf = sphere(av.name + "_hoja", 0.22, (0.22 * math.cos(a), 0.22 * math.sin(a), 0.08 + rr.uniform(0, 0.15)), L.leaf(), hg,
                    scale=(1.6, 0.6, 0.25), seg=10)
        lf.rotation_euler = (rr.uniform(-0.4, 0.4), -0.6, a)
    for k in range(3):
        sphere(av.name + "_hoja_alta", 0.2, (rr.uniform(-0.1, 0.1), rr.uniform(-0.1, 0.1), 0.35 + k * 0.12), L.leaf(), hg, scale=(0.5, 1.4, 0.3), seg=10)
    objs.append(hg)
    for o in objs:
        key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
    return objs


def mochila_gigante(av, color="#ff7b1c"):
    """Mochila enorme en la espalda de Martín (con cremallera abierta/cerrada). Devuelve (grupo, tapa)."""
    g = empty(av.name + "_mochila_g", (0, 0.62, 1.55), av.root)
    m = L.plastic(color, 0.5)
    box(av.name + "_mg_cuerpo", (1.1, 0.75, 1.35), (0, 0, 0), m, g, bevel=0.18)
    box(av.name + "_mg_bolsillo", (0.8, 0.12, 0.5), (0, 0.42, -0.3), L.plastic("#d65f0a", 0.5), g, bevel=0.06)
    tapa = empty(av.name + "_mg_tapa_piv", (0, -0.3, 0.68), g)
    box(av.name + "_mg_tapa", (1.1, 0.8, 0.16), (0, 0.38, 0.0), m, tapa, bevel=0.06)
    box(av.name + "_mg_cierre", (1.0, 0.04, 0.04), (0, 0.0, 0.66), mat("#ffd23f", 0.3), g)
    for sx in (-1, 1):
        box(av.name + "_mg_correa", (0.12, 0.06, 1.0), (0.3 * sx, -0.4, 0.1), L.plastic("#3a3d44", 0.5), g)
    return g, tapa


def avion(name, loc=(0, 0, 0), papel="#fbfbf4"):
    """Avión de papel (punta hacia -Y)."""
    g = empty(name, loc)
    pm = mat(papel, 0.8)
    v = [(0, -0.9, 0), (0, 0.7, 0), (-0.55, 0.7, 0.12), (0.55, 0.7, 0.12), (0, 0.7, -0.22), (0, -0.9, -0.02)]
    tri_mesh(name + "_ala_i", [v[0], v[1], v[2]], [(0, 1, 2)], pm, g)
    tri_mesh(name + "_ala_d", [v[0], v[3], v[1]], [(0, 1, 2)], pm, g)
    tri_mesh(name + "_quilla", [v[5], v[4], v[1]], [(0, 1, 2)], mat("#e6e3d2", 0.8), g)
    C.text(name + "_t", "MAT", (0.25, 0.25, 0.07), 0.09, "#2f6fdc", g, rot=(0, 0, math.pi / 2 + 0.2))
    for o in g.children:
        if o.type == "MESH":
            sol = o.modifiers.new("grosor", "SOLIDIFY")
            sol.thickness = 0.015
    return g


def nota(name, parent, loc=(0, -0.2, -W + 0.15), valor="3"):
    """Hoja con la nota en rojo, en la mano de alguien."""
    g = empty(name, loc, parent)
    box(name + "_hoja", (0.55, 0.02, 0.72), (0, 0, 0.3), mat("#fbfbf4", 0.85), g)
    for k in range(5):
        box(name + "_x", (0.3, 0.006, 0.01), (0.05, -0.012, 0.1 + k * 0.08), mat("#a9c8ee", 0.7), g)
    C.text(name + "_valor", valor, (0.0, -0.015, 0.46), 0.3, "#e8322e", g, emit=0.2)
    torus(name + "_circulo", 0.17, 0.012, (0.0, -0.015, 0.5), "#e8322e", g, rot=(math.pi / 2, 0, 0), major=24, minor=5)
    key(g, "scale", 1, (0, 0, 0), interp="CONSTANT")
    return g


def lapiz(name, parent, loc=(0, -0.15, -W + 0.1)):
    g = empty(name, loc, parent)
    cyl(name + "_madera", 0.035, 0.5, (0, 0, 0.0), L.plastic("#ffd23f", 0.4), g, verts=6)
    cyl(name + "_punta", 0.035, 0.08, (0, 0, -0.29), mat("#e9c49a", 0.6), g, verts=6)
    cyl(name + "_goma", 0.037, 0.07, (0, 0, 0.28), L.plastic("#ff7eb6", 0.5), g, verts=12)
    g.rotation_euler = (math.pi, 0, 0)
    key(g, "scale", 1, (0, 0, 0), interp="CONSTANT")
    return g


def timbre(name, loc, parent=None):
    g = empty(name, loc, parent)
    cyl(name + "_campana", 0.32, 0.18, (0, -0.1, 0), mat("#e8322e", 0.3, metal=0.4), g, rot=(math.pi / 2, 0, 0), verts=24)
    sphere(name + "_centro", 0.07, (0, -0.21, 0), mat("#c9ced6", 0.2, metal=0.9), g, seg=10)
    box(name + "_base", (0.2, 0.08, 0.2), (0, 0.0, 0), "#3a3d44", g)
    return g


def sacudir(obj, f0, f1, amp=0.05, step=2):
    base = tuple(obj.location)
    f, k = f0, 0
    while f < f1:
        key(obj, "location", f, (base[0] + (amp if k % 2 else -amp), base[1], base[2]))
        f += step
        k += 1
    key(obj, "location", f1, base)


# ================================================================ el pasillo de casilleros
def casillero(name, loc, yaw, color, num, parent=None):
    """Casillero metálico (frente hacia -Y local). Devuelve el pivote de la puerta (bisagra a la izquierda)."""
    g = empty(name, loc, parent)
    g.rotation_euler = (0, 0, yaw)
    mm = mat(color, 0.35, metal=0.35)
    box(name + "_caja", (0.9, 0.7, 2.5), (0, 0.35, 1.25), mat("#3a3d44", 0.5), g)
    piv = empty(name + "_bisagra", (-0.44, -0.01, 0), g)
    box(name + "_puerta", (0.87, 0.04, 2.46), (0.44, 0, 1.24), mm, piv, bevel=0.01)
    for k in range(4):
        box(name + "_rejilla", (0.46, 0.045, 0.03), (0.44, -0.002, 2.2 - k * 0.07), mat("#1e2025", 0.5), piv)
    box(name + "_manija", (0.05, 0.06, 0.18), (0.8, -0.04, 1.2), mat("#c9ced6", 0.2, metal=0.9), piv)
    C.text(name + "_num", str(num), (0.44, -0.025, 1.8), 0.13, "#ffffff", piv, emit=0.2)
    return piv


def pasillo(name, origin):
    """Pasillo del colegio a lo largo de Y (de y=-12 a y=26), ancho 6, casilleros en ambos lados, puertas de salón,
    afiches, ventana al fondo, timbre y la pancarta de SEMANA DE EXÁMENES. Devuelve dict con el casillero de JC y el timbre."""
    ox, oy, oz = origin
    g = C.room(name, (ox, oy + 7, oz), (6.4, 38, 3.6), wall="#f4e6c6", floor=C.floor_tiles("#efe8dc", "#c9d6e8", 1.2), wainscot="#4f86c6",
               open_side="-Y")
    cols = ["#2f6fdc", "#e8322e", "#ffd23f", "#2eae5a"]
    jc_door = None
    n = 100
    for side, x, yaw in ((-1, -2.5, math.pi / 2), (1, 2.5, -math.pi / 2)):
        for k in range(30):
            y = -9.5 + k * 0.95
            if 3.6 < y < 6.2 or 13.6 < y < 16.2:  # huecos para las puertas de salón
                continue
            n += 1
            piv = casillero(f"{name}_cas{side}_{k}", (x, y, 0), yaw, cols[(k // 3 + (side > 0)) % 4], n, g)
            if side < 0 and k == 10:
                jc_door = (piv, (ox + x, oy + y, oz))
    for side, x in ((-1, -3.15), (1, 3.15)):
        for y in (4.9, 14.9):
            box(f"{name}_puerta_salon", (0.08, 1.5, 2.4), (x - 0.02 * side, y, 1.2), L.wood("#a8653a", "#7a4524", 2.0), g)
            box(f"{name}_ventanita", (0.1, 0.5, 0.6), (x - 0.03 * side, y, 1.75), C.glow("#d8f0ff", 1.2), g)
            C.text(f"{name}_salon_txt", ("5°A", "5°B", "6°A", "6°B")[int(y > 10) + 2 * (side > 0)], (x - 0.1 * side, y, 2.65), 0.2, "#ffffff", g,
                   rot=(math.pi / 2, 0, -side * math.pi / 2), emit=0.3)
    # ventana grande al fondo
    box(name + "_ventanal", (4.0, 0.08, 2.2), (0, 25.85, 1.8), C.glow("#cfeeff", 2.6), g)
    for x in (-1.0, 0, 1.0):
        box(name + "_ventanal_marco", (0.08, 0.1, 2.2), (x, 25.8, 1.8), "#ffffff", g)
    # pancarta
    box(name + "_pancarta", (4.6, 0.05, 0.6), (0, 18.0, 3.05), L.plastic("#ffd23f", 0.5), g)
    C.text(name + "_pancarta_txt", "¡SEMANA DE EXÁMENES!", (0, 17.96, 3.05), 0.28, "#e8322e", g, emit=0.2)
    # afiches
    rr = random.Random(5)
    for k in range(6):
        side = -1 if k % 2 else 1
        y = -6 + k * 5
        box(f"{name}_afiche", (0.04, 0.7, 0.9), (3.14 * side - 0.0, y + 2.4, 2.55), L.stripes(rr.choice(cols), "#ffffff", 4.0, "Z"), g)
    # más luz a lo largo del pasillo
    for y in (-6, 2, 10, 18):
        box(f"{name}_lampara", (1.2, 0.5, 0.05), (0, y, 3.56), C.glow("#fff6e0", 5.0), g)
        C.area_light(f"{name}_luz", (ox, oy + y, oz + 3.4), 2.0, 120)
    tb = timbre(name + "_timbre", (0.0, 25.7, 3.0), g)
    return dict(g=g, jc_door=jc_door, timbre=tb)
