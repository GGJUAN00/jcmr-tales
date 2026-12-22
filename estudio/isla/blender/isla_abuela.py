"""Kit para "Las 3 reglas de la casa de mi abuela": Tomi, la abuela, la silueta de afuera, pantuflas de conejo
animadas, reloj de pared, tocadiscos, cama alta y los cuatro escenarios de la casa (sala, pasillo, cuarto de las
pantuflas, dormitorio) más el "debajo de la cama". Reutilizable en otras historias de casas."""
import math
import random

import bpy

from isla_lib import *  # noqa
import isla_look as L
import isla_city as C
import isla_rbx2 as R2
import isla_mascota as M
from isla_vida import _noise, rebote, mecer

U, W = R2.U, R2.W


# ================================================================ personajes
def _keys_necklace(av):
    """La pista: llaves doradas colgadas del cuello de la abuela."""
    gold = L.plastic("#e8b923", 0.18)
    for k in range(11):
        a = math.pi * (0.12 + 0.76 * k / 10)
        sphere(av.name + "_cordon", 0.022, (0.24 * math.cos(a), -0.225, 0.42 - 0.3 * math.sin(a)), gold, av.torso, seg=8)
    g = empty(av.name + "_llaves", (0, -0.235, 0.08), av.torso)
    av.llaves = g
    for k, (dx, rz) in enumerate(((-0.06, 0.25), (0.0, 0.0), (0.06, -0.25))):
        kk = empty(av.name + "_llave", (dx, 0, 0), g)
        kk.rotation_euler = (0, rz, 0)
        torus(av.name + "_ojo", 0.035, 0.01, (0, 0, 0.02), "#e8b923", kk, rot=(math.pi / 2, 0, 0), major=12, minor=5)
        box(av.name + "_cana", (0.018, 0.012, 0.12), (0, 0, -0.06), gold, kk)
        box(av.name + "_diente", (0.035, 0.012, 0.02), (0.02, 0, -0.1), gold, kk)


def _white_bun(av):
    M._topbun(av, "#f1f1f1")


def _linterna(av):
    """Linterna amarilla en la mano derecha con su luz (energía animable con linterna_on)."""
    sh = av.shoulders[1]
    g = empty(av.name + "_linterna", (0, 0, -W + 0.02), sh)
    cyl(av.name + "_lint_cuerpo", 0.055, 0.32, (0, 0, -0.05), L.plastic("#ffd23f", 0.4), g, verts=16)
    cyl(av.name + "_lint_cabeza", 0.08, 0.1, (0, 0, -0.24), L.plastic("#3b3b46", 0.4), g, verts=16)
    lens = cyl(av.name + "_lint_vidrio", 0.07, 0.01, (0, 0, -0.295), C.glow("#fff4c2", 6.0), g, verts=16)
    ld = bpy.data.lights.new(av.name + "_lint_luz", "SPOT")
    ld.energy = 0.0
    ld.color = (1.0, 0.95, 0.78)
    ld.spot_size = 0.7
    ld.spot_blend = 0.5
    ld.shadow_soft_size = 0.05
    lo = link(bpy.data.objects.new(av.name + "_lint_luz", ld))
    lo.parent = g
    lo.location = (0, 0, -0.32)  # el foco apunta a -Z local: hacia delante de la linterna
    av.linterna, av.linterna_luz, av.linterna_vidrio = g, ld, lens


def linterna_on(av, f, on=True, energy=60):
    av.linterna_luz.energy = energy if on else 0.0
    av.linterna_luz.keyframe_insert("energy", frame=f)
    s = 1.0 if on else 0.0001
    key(av.linterna_vidrio, "scale", f, (1, 1, 1) if on else (s, s, s), interp="CONSTANT")


R2.OUTFITS.update({
    "tomi": dict(skin="#e8b07a", shirt=("stripes", "#7ec8f0", "#ffffff"), sleeve=("stripes", "#7ec8f0", "#ffffff"),
                 pants=("joggers", "#7ec8f0", "#ffffff"), shoe="#f4f4f4", sole="#dcdcdc", hair=("messy", "#5a3a22"),
                 extras=[_linterna]),
    "abuela": dict(skin="#e0a77e", shirt=("vest", "#b79ad8", "#f6eefc", "#e8b923"), sleeve=("plain", "#b79ad8"),
                   pants=("formal", "#6d5a80"), shoe="#5a3a2a", sole="#5a3a2a", hair=("recogido", "#ececec"),
                   extras=[_white_bun, M._round_glasses, _keys_necklace]),
})


def pan(name, loc, parent=None):
    """Bolsa de papel con una baguette asomando."""
    g = empty(name, loc, parent)
    box(name + "_bolsa", (0.3, 0.2, 0.42), (0, 0, 0.21), L.plastic("#d9b98a", 0.9), g, bevel=0.03)
    b = sphere(name + "_baguette", 0.07, (0.04, 0, 0.52), L.plastic("#c98a3e", 0.6), g, scale=(1, 1, 4.2), seg=12)
    b.rotation_euler = (0, 0.18, 0)
    for k in range(3):
        box(name + "_corte", (0.1, 0.02, 0.018), (0.07, -0.06, 0.55 + k * 0.08), "#f0d3a0", g, rot=(0, 0.6, 0))
    return g


# ================================================================ la silueta de afuera
def silueta(name, loc, parent=None):
    """Silueta oscura de 'la abuela' pegada al vidrio esmerilado: un poco demasiado alta y con el moño torcido."""
    g = empty(name, loc, parent)
    m = mat("#151022", 0.9)
    box(name + "_hombros", (0.95, 0.02, 0.5), (0, 0, 0.25), m, g, bevel=0.15)
    sphere(name + "_cabeza", 0.27, (0, 0, 0.78), m, g, scale=(1, 0.06, 1.25), seg=16)
    sphere(name + "_mono", 0.13, (0.08, 0, 1.17), m, g, scale=(1, 0.06, 1), seg=12)
    arm = empty(name + "_brazo", (0.36, 0, 0.42), g)
    box(name + "_antebrazo", (0.16, 0.02, 0.5), (0, 0, 0.22), m, arm, bevel=0.06)
    sphere(name + "_puno", 0.1, (0, 0, 0.5), m, arm, scale=(1, 0.08, 1), seg=10)
    return g, arm


# ================================================================ pantuflas de conejo
class Pantuflas:
    """Un par de pantuflas de conejo con orejas y ojos. Saltan, bailan, parpadean y se duermen."""

    def __init__(self, name, color="#ffd1e6", inner="#ffffff", loc=(0, 0, 0), yaw=0.0, scale=1.0, big_eyes=False):
        self.name = name
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (scale,) * 3
        fur = L.plastic(color, 0.95)
        self.feet, self.lids, self.ears = [], [], []
        er = 0.05 if big_eyes else 0.035
        for sx in (-1, 1):
            p = empty(name + "_pie", (0.14 * sx, 0, 0), self.root)
            box(name + "_suela", (0.17, 0.32, 0.05), (0, 0, 0.025), "#e9e2d6", p, bevel=0.02)
            sphere(name + "_cuerpo", 0.12, (0, 0.01, 0.09), fur, p, scale=(0.75, 1.35, 0.62), seg=14)
            sphere(name + "_abertura", 0.075, (0, 0.06, 0.135), inner, p, scale=(0.85, 1.2, 0.3), seg=10)
            for ex in (-1, 1):
                ear = empty(name + "_oreja", (0.035 * ex, -0.09, 0.15), p)
                box(name + "_oreja_m", (0.045, 0.03, 0.16), (0, 0, 0.07), fur, ear, bevel=0.02)
                box(name + "_oreja_i", (0.025, 0.012, 0.11), (0, -0.017, 0.07), L.plastic("#ff9ec4", 0.8), ear)
                ear.rotation_euler = (0.25, 0.25 * ex, 0)
                self.ears.append(ear)
                sphere(name + "_ojo", er, (0.045 * ex, -0.155, 0.11), "#ffffff", p, seg=10)
                sphere(name + "_pupila", er * 0.55, (0.045 * ex, -0.155 - er * 0.75, 0.11), "#1b1b22", p, seg=8)
                lid = sphere(name + "_parpado", er * 1.08, (0.045 * ex, -0.153, 0.11 + er * 0.2), color, p, scale=(1, 1, 0.08), seg=10)
                self.lids.append(lid)
            sphere(name + "_nariz", 0.018, (0, -0.17, 0.085), "#ff7aa8", p, seg=8)
            self.feet.append(p)

    # ---- básicos
    def place(self, f, loc, yaw=None):
        key(self.root, "location", f, Vector(loc), interp="CONSTANT")
        if yaw is not None:
            key(self.root, "rotation_euler", f, (0, 0, yaw), interp="CONSTANT")

    def eyes(self, f, open_=1.0, dur=3):
        """open_=1 ojos abiertos, 0 cerrados (párpado baja)."""
        for lid in self.lids:
            key(lid, "scale", f, None)
            key(lid, "scale", f + dur, (1, 1, 0.08 + (1 - open_) * 0.95))

    def blink(self, f):
        for lid in self.lids:
            key(lid, "scale", f, (1, 1, 0.08))
            key(lid, "scale", f + 2, (1, 1, 1.0))
            key(lid, "scale", f + 5, (1, 1, 0.08))

    def blinks(self, f0, f1, seed=0):
        rr = random.Random(seed)
        f = f0 + rr.randint(10, 60)
        while f < f1 - 6:
            self.blink(f)
            f += rr.randint(50, 110)

    def ears_wiggle(self, f0, f1, amp=0.3):
        for k, e in enumerate(self.ears):
            _noise(e, "rotation_euler", 0, amp, 7 + k % 3, f0, f1, blend=4)

    # ---- movimiento
    def hop_along(self, f0, f1, p0, p1, hops=6, height=0.18):
        """Saltitos de un punto a otro (los dos pies alternados)."""
        p0, p1 = Vector(p0), Vector(p1)
        n = max(1, hops)
        for i in range(n + 1):
            t = i / n
            f = int(f0 + (f1 - f0) * t)
            key(self.root, "location", f, p0.lerp(p1, t), interp="BEZIER")
            if i < n:
                fm = int(f0 + (f1 - f0) * (t + 0.5 / n))
                key(self.root, "location", fm, p0.lerp(p1, t + 0.5 / n) + Vector((0, 0, height)), interp="BEZIER")
        for k, p in enumerate(self.feet):
            for i in range(n):
                f = int(f0 + (f1 - f0) * (i + 0.5) / n)
                key(p, "rotation_euler", f - 2, (0, 0, 0))
                key(p, "rotation_euler", f, (-0.35 if (i + k) % 2 else 0.2, 0, 0))
                key(p, "rotation_euler", f + 3, (0, 0, 0))
        d = p1 - p0
        if d.length > 0.01:
            yaw = math.atan2(d.x, -d.y)
            key(self.root, "rotation_euler", f0, (0, 0, yaw), interp="CONSTANT")

    def dance(self, f0, f1, beat=8, height=0.12, seed=0):
        """Baile de conga en el sitio: rebote al ritmo, balanceo y pies que se alternan."""
        rr = random.Random(seed)
        base = None
        f = f0
        k = 0
        while f < f1:
            bpy.context.scene.frame_set(f)
            base = base or self.root.location.copy()
            key(self.root, "location", f, base, interp="BEZIER")
            key(self.root, "location", f + beat // 2, base + Vector((0, 0, height)), interp="BEZIER")
            key(self.root, "rotation_euler", f, (0, 0.22 * (1 if k % 2 else -1), self.root.rotation_euler.z), interp="BEZIER")
            p = self.feet[k % 2]
            key(p, "rotation_euler", f, (0, 0, 0))
            key(p, "rotation_euler", f + beat // 2, (-0.45, 0, 0))
            key(p, "rotation_euler", f + beat, (0, 0, 0))
            f += beat
            k += 1
        key(self.root, "location", f1, base, interp="BEZIER")
        key(self.root, "rotation_euler", f1, (0, 0, self.root.rotation_euler.z), interp="BEZIER")
        self.ears_wiggle(f0, f1, 0.4)

    def look(self, f, yaw, dur=6):
        key(self.root, "rotation_euler", f, None)
        key(self.root, "rotation_euler", f + dur, (0, 0, yaw))


# ================================================================ utilería
def reloj_pared(name, loc, parent=None, size=1.0, rot=(math.pi / 2, 0, 0)):
    """Reloj de pared con péndulo. Devuelve (grupo, aguja_hora, aguja_min, péndulo)."""
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    wood = L.wood("#7a4b2a", "#4a2e19", 2.0)
    cyl(name + "_marco", 0.36 * size, 0.08, (0, 0, -0.02), wood, g, verts=32)
    cyl(name + "_cara", 0.31 * size, 0.02, (0, 0, 0.035), "#fff8e8", g, verts=32)
    for k in range(12):
        a = k * math.pi / 6
        box(name + "_marca", (0.025 * size, (0.07 if k % 3 == 0 else 0.04) * size, 0.01),
            (0.26 * size * math.sin(a), 0.26 * size * math.cos(a), 0.05), "#2b2b33", g, rot=(0, 0, -a))
    hh = empty(name + "_hora", (0, 0, 0.06), g)
    box(name + "_hora_m", (0.03 * size, 0.17 * size, 0.012), (0, 0.075 * size, 0), "#1b1b22", hh)
    mm = empty(name + "_min", (0, 0, 0.07), g)
    box(name + "_min_m", (0.02 * size, 0.25 * size, 0.012), (0, 0.11 * size, 0), "#1b1b22", mm)
    sphere(name + "_eje", 0.025 * size, (0, 0, 0.08), "#c9a227", g, seg=8)
    pend = empty(name + "_pendulo", (0, -0.34 * size, 0.0), g)
    box(name + "_vara", (0.02, 0.5 * size, 0.01), (0, -0.25 * size, 0), "#c9a227", pend)
    cyl(name + "_disco", 0.07 * size, 0.02, (0, -0.52 * size, 0), "#e8b923", pend, verts=16)
    return g, hh, mm, pend


def reloj_hora(hh, mm, f, h, m):
    """Pone las agujas (rotación negativa en Z = sentido horario visto de frente)."""
    key(mm, "rotation_euler", f, (0, 0, -m / 60 * 2 * math.pi), interp="CONSTANT")
    key(hh, "rotation_euler", f, (0, 0, -((h % 12) + m / 60) / 12 * 2 * math.pi), interp="CONSTANT")


def pendulo(pend, f0, f1, amp=0.18, period=30):
    f = f0
    s = 1
    while f < f1:
        key(pend, "rotation_euler", f, (0, 0, amp * s), interp="BEZIER")
        f += period // 2
        s = -s


def tocadiscos(name, loc, parent=None):
    g = empty(name, loc, parent)
    wood = L.wood("#8a5a33", "#5e3b20", 2.0)
    box(name + "_base", (0.6, 0.5, 0.16), (0, 0, 0.08), wood, g, bevel=0.02)
    disco = cyl(name + "_disco", 0.2, 0.02, (0, 0, 0.17), "#141418", g, verts=32)
    cyl(name + "_etiqueta", 0.06, 0.025, (0, 0, 0.17), "#ff5d8f", disco, verts=16)
    box(name + "_brazo", (0.03, 0.26, 0.02), (0.2, 0.02, 0.21), "#c9a227", g, rot=(0, 0, 0.5))
    bocina = empty(name + "_bocina", (-0.18, 0.15, 0.2), g)
    cyl(name + "_tubo", 0.03, 0.35, (0, 0, 0.17), "#c9a227", bocina, verts=10)
    cone = sphere(name + "_campana", 0.22, (0, -0.1, 0.42), L.plastic("#e8b923", 0.25), bocina, scale=(1, 0.5, 1), seg=18)
    cone.rotation_euler = (1.2, 0, 0)
    return g, disco


def girar(obj, f0, f1, vueltas_por_seg=0.6):
    key(obj, "rotation_euler", f0, (0, 0, 0), interp="LINEAR")
    key(obj, "rotation_euler", f1, (0, 0, (f1 - f0) / FPS * vueltas_por_seg * 2 * math.pi), interp="LINEAR")


def cama(name, loc, parent=None, color="#5b8bd9", yaw=0.0):
    """Cama alta (se ve debajo) con colcha, almohada y cabecera."""
    g = empty(name, loc, parent)
    g.rotation_euler = (0, 0, yaw)
    wood = L.wood("#a8743f", "#7a4f2a", 2.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(name + "_pata", (0.1, 0.1, 0.62), (0.68 * sx, 1.05 * sy, 0.31), wood, g)
    box(name + "_marco", (1.46, 2.2, 0.14), (0, 0, 0.62), wood, g, bevel=0.02)
    box(name + "_colchon", (1.38, 2.1, 0.22), (0, 0, 0.8), "#f4f1ea", g, bevel=0.06)
    box(name + "_colcha", (1.5, 1.5, 0.08), (0, -0.32, 0.93), L.checker(color, "#ffffff", 5.0, 0.8), g, bevel=0.04)
    box(name + "_almohada", (0.9, 0.42, 0.18), (0, 0.78, 0.98), "#ffffff", g, bevel=0.08)
    box(name + "_cabecera", (1.5, 0.1, 1.2), (0, 1.12, 1.0), wood, g, bevel=0.04)
    for k in range(4):
        sphere(name + "_bolita", 0.06, (-0.6 + k * 0.4, 1.12, 1.62), "#ffd23f", g, seg=8)
    return g


# ================================================================ escenarios
def _wall_frames(name, g, xs, y, z, rr, tilt=0.0, along="x", x_wall=None):
    cols = ("#ff7f6e", "#4fd1ff", "#ffd23f", "#9b5de5", "#00bb7a", "#f4a261")
    for k, a in enumerate(xs):
        c = rr.choice(cols)
        w, h = rr.uniform(0.35, 0.6), rr.uniform(0.4, 0.65)
        if along == "x":
            box(name + "_cuadro", (w + 0.08, 0.05, h + 0.08), (a, y, z), "#6b4423", g, bevel=0.01, rot=(0, rr.uniform(-tilt, tilt), 0))
            box(name + "_lienzo", (w, 0.06, h), (a, y - 0.01 * (1 if y > 0 else -1), z), c, g)
        else:
            box(name + "_cuadro", (0.05, w + 0.08, h + 0.08), (x_wall, a, z), "#6b4423", g, bevel=0.01, rot=(rr.uniform(-tilt, tilt), 0, 0))
            box(name + "_lienzo", (0.06, w, h), (x_wall - 0.01 * (1 if x_wall > 0 else -1), a, z), c, g)


def sala(name, origin, seed=11):
    """Sala y entrada: puerta con vidrio esmerilado, perchero, reloj, sofá, lámpara de pie, ventana con luna."""
    rr = random.Random(seed)
    g = C.room(name, origin, (9, 7, 3.2), wall="#f3dcc0", floor=L.wood("#b88452", "#8a5a33", 2.0), wainscot="#9c6b43")
    ox, oy, oz = origin
    # puerta de entrada en la pared del fondo (+Y), a la derecha
    px = 2.4
    box(name + "_marco_puerta", (1.4, 0.24, 2.5), (px, 3.42, 1.25), "#6b4423", g, bevel=0.02)
    door = empty(name + "_puerta", (px, 3.3, 0), g)
    box(name + "_hoja", (1.2, 0.08, 2.35), (0, 0, 1.18), L.wood("#8a5a33", "#5e3b20", 2.0), door, bevel=0.02)
    vidrio = box(name + "_vidrio", (0.7, 0.04, 0.9), (0, -0.04, 1.55), C.glow("#ffcf8a", 1.6), door)
    for dz in (-0.25, 0.0, 0.25):  # barrotes del vidrio
        box(name + "_barrote", (0.72, 0.02, 0.025), (0, -0.07, 1.55 + dz), "#5e3b20", door)
    sphere(name + "_pomo", 0.05, (-0.48, -0.08, 1.05), "#e8b923", door, seg=10)
    sil, sil_arm = silueta(name + "_silueta", (0, -0.075, 0.98), door)
    # perchero con un abrigo y un gancho de llaves vacío
    box(name + "_perchero", (0.08, 0.08, 1.9), (px - 1.3, 3.2, 0.95), "#6b4423", g)
    sphere(name + "_abrigo", 0.3, (px - 1.3, 3.05, 1.45), L.plastic("#8e6fb8", 0.9), g, scale=(1, 0.6, 1.6), seg=14)
    # reloj de pared
    rel = reloj_pared(name + "_reloj", (-1.2, 3.36, 2.1), g)
    # sofá
    soft = L.plastic("#c96f4a", 0.85)
    box(name + "_sofa", (2.6, 0.9, 0.45), (-1.5, 1.6, 0.42), soft, g, bevel=0.1)
    box(name + "_respaldo", (2.6, 0.3, 0.75), (-1.5, 2.05, 0.8), soft, g, bevel=0.1)
    for sx in (-1, 1):
        box(name + "_brazo_sofa", (0.3, 0.9, 0.6), (-1.5 + 1.3 * sx, 1.6, 0.6), soft, g, bevel=0.1)
    for k, c in enumerate(("#ffd23f", "#7ec8f0", "#9b5de5")):
        box(name + "_cojin", (0.45, 0.18, 0.4), (-2.3 + k * 0.8, 1.85, 0.85), c, g, bevel=0.08, rot=(0.25, 0, 0.1 * (k - 1)))
    box(name + "_alfombra", (3.6, 2.4, 0.02), (-1.2, 0.3, 0.01), L.checker("#c0392b", "#f4d58d", 3.0, 0.9), g)
    # lámpara de pie que se mece un poquito
    lamp = empty(name + "_lampara", (-3.4, 2.2, 0), g)
    cyl(name + "_lamp_pie", 0.04, 1.6, (0, 0, 0.8), "#3b3b46", lamp)
    pant = sphere(name + "_lamp_pantalla", 0.32, (0, 0, 1.7), C.glow("#ffd9a0", 2.2), lamp, scale=(1, 1, 0.7), seg=16)
    C.point_light(name + "_luz_lampara", (ox - 3.4, oy + 2.2, oz + 1.6), 160, "#ffc77a", 0.3)
    C.point_light(name + "_luz_puerta", (ox + px, oy + 2.6, oz + 2.2), 70, "#ffb877", 0.3)
    # ventana con noche y luna
    box(name + "_ventana", (1.6, 0.05, 1.2), (-3.4 + 1.8, 3.44, 1.9), C.glow("#1d2b5a", 0.8), g)
    sphere(name + "_luna", 0.18, (-1.25, 3.4, 2.15), C.glow("#fff6d0", 3.0), g, seg=14)
    box(name + "_ventana_marco", (1.7, 0.08, 1.3), (-1.6, 3.47, 1.9), "#ffffff", g)
    _wall_frames(name, g, (0.4, 1.0), 3.38, 2.0, rr, tilt=0.12)
    plant = empty(name + "_planta", (3.8, 2.8, 0), g)
    cyl(name + "_maceta", 0.22, 0.4, (0, 0, 0.2), "#c0623a", plant)
    for k in range(6):
        a = k * math.pi / 3
        sphere(name + "_hoja", 0.2, (0.15 * math.cos(a), 0.15 * math.sin(a), 0.6 + 0.1 * (k % 2)), L.plastic("#3f9a32", 0.7), plant, scale=(1, 0.5, 1.6), seg=8)
    mecer(plant, 0.03, 80)
    return dict(g=g, puerta=door, vidrio=vidrio, silueta=sil, sil_brazo=sil_arm, reloj=rel, lampara=lamp)


def pasillo(name, origin, seed=12):
    """Pasillo largo: alfombra, cuadros torcidos, apliques y la puerta del final con luz de colores por debajo."""
    rr = random.Random(seed)
    g = C.room(name, origin, (3.2, 16, 3.0), wall="#e9d3b6", floor=L.wood("#a8743f", "#7a4f2a", 2.0), wainscot="#7a4f2a")
    ox, oy, oz = origin
    box(name + "_alfombra", (1.3, 12.5, 0.02), (0, 0, 0.01), L.checker("#7b2d3b", "#e0b04a", 10.0, 0.9), g)
    _wall_frames(name, g, (-4.5, -2.0, 0.6, 3.2), 0, 1.8, rr, tilt=0.2, along="y", x_wall=-1.52)
    _wall_frames(name, g, (-3.2, -0.6, 2.0), 0, 1.75, rr, tilt=0.2, along="y", x_wall=1.52)
    sconces = []
    for k, y in enumerate((-4.0, 0.0, 4.0)):
        sx = -1 if k % 2 == 0 else 1
        sphere(name + "_aplique", 0.12, (1.48 * sx, y, 2.2), C.glow("#ffd59a", 3.0), g, scale=(0.6, 1, 1), seg=12)
        sconces.append(C.point_light(name + "_luz_aplique", (ox + 1.2 * sx, oy + y, oz + 2.2), 40, "#ffc77a", 0.2))
    # puerta del dormitorio de Tomi (lado izquierdo, cerca de la cámara)
    box(name + "_puerta_tomi", (0.08, 1.1, 2.2), (-1.55, -4.8, 1.1), L.wood("#8a5a33", "#5e3b20", 2.0), g)
    box(name + "_letrero_tomi", (0.03, 0.5, 0.22), (-1.5, -4.8, 1.8), "#7ec8f0", g)
    # la puerta del final (+Y): bisagra a la izquierda, se abre hacia dentro del cuarto
    for sx in (-1, 1):  # tabique con el hueco de la puerta
        box(name + "_tabique", (0.9, 0.12, 3.0), (1.16 * sx, 6.98, 1.5), L.stucco("#e9d3b6"), g)
        box(name + "_tabique_zocalo", (0.9, 0.16, 1.0), (1.16 * sx, 6.96, 0.5), mat("#7a4f2a", 0.5), g)
    box(name + "_dintel", (1.5, 0.12, 0.55), (0, 6.98, 2.73), L.stucco("#e9d3b6"), g)
    for sx in (-1, 1):  # marco de verdad (dos jambas y el cabezal), no un bloque
        box(name + "_jamba", (0.12, 0.22, 2.45), (0.66 * sx, 6.92, 1.22), "#5e3b20", g, bevel=0.02)
    box(name + "_cabezal", (1.44, 0.22, 0.14), (0, 6.92, 2.38), "#5e3b20", g, bevel=0.02)
    hinge = empty(name + "_bisagra", (-0.58, 6.86, 0), g)
    box(name + "_hoja_final", (1.16, 0.08, 2.3), (0.58, 0, 1.16), L.wood("#6b4423", "#4a2e19", 2.0), hinge, bevel=0.02)
    sphere(name + "_pomo_final", 0.05, (1.0, -0.07, 1.05), "#e8b923", hinge, seg=10)
    box(name + "_cerradura", (0.06, 0.03, 0.1), (1.0, -0.06, 0.9), C.glow("#ff4fd8", 4.0), hinge)
    franja = box(name + "_luz_bajo_puerta", (1.1, 0.4, 0.015), (0, 6.6, 0.01), C.glow("#ff4fd8", 3.0), g)
    # lo que hay detrás: un cuarto lleno de color (se ve al abrir)
    box(name + "_fondo_cuarto", (3.0, 0.1, 3.0), (0, 7.85, 1.5), C.glow("#7a2cff", 1.4), g)
    for k in range(12):
        sphere(name + "_estrellita", 0.04, (-1.2 + k * 0.22, 7.78, 1.0 + (k * 37 % 10) / 7), C.glow("#fff3b0", 4.0), g, seg=6)
    luces = []
    for k, c in enumerate(("#ff4fd8", "#3fd0ff", "#ffd23f")):
        luces.append(C.point_light(name + "_luz_fiesta", (ox - 0.6 + k * 0.6, oy + 7.45, oz + 1.2), 0.0, c, 0.3))
    return dict(g=g, bisagra=hinge, franja=franja, luces_fiesta=luces, sconces=sconces)


def cuarto_pantuflas(name, origin, seed=13):
    """El cuarto prohibido: luces de colores que giran, tocadiscos, guirnaldas, repisas con cajas de zapatos."""
    rr = random.Random(seed)
    g = C.room(name, origin, (7, 6, 3.0), wall="#3b2a6b", floor=L.wood("#8a5a33", "#5e3b20", 2.0), wainscot="#241848")
    ox, oy, oz = origin
    for k in range(40):  # estrellitas en la pared
        x, z = rr.uniform(-3.3, 3.3), rr.uniform(1.2, 2.9)
        sphere(name + "_estrella", 0.03, (x, 2.88, z), C.glow("#fff3b0", 3.0), g, seg=6)
    for k in range(3):  # repisas con cajas de zapatos
        box(name + "_repisa", (2.4, 0.4, 0.05), (2.0, 2.75, 0.8 + k * 0.6), "#c98a4e", g)
        for j in range(3):
            box(name + "_caja", (0.55, 0.32, 0.3), (1.2 + j * 0.8, 2.72, 0.98 + k * 0.6), rr.choice(("#ff7f6e", "#4fd1ff", "#ffd23f", "#f4a1c8")), g, bevel=0.02)
    mesa = box(name + "_mesita", (0.9, 0.6, 0.7), (-2.4, 2.3, 0.35), L.wood("#a8743f", "#7a4f2a", 2.0), g, bevel=0.02)
    toca, disco = tocadiscos(name + "_toca", (-2.4, 2.3, 0.7), g)
    # guirnalda de bombillos
    bulbs = []
    for k in range(18):
        t = k / 17
        x = -3.3 + 6.6 * t
        z = 2.75 - 0.35 * math.sin(math.pi * t)
        bulbs.append(sphere(name + "_bombillo", 0.06, (x, 2.6, z), C.glow(("#ff4fd8", "#3fd0ff", "#ffd23f", "#7dff8a")[k % 4], 5.0), g, seg=8))
    # bola de disco
    bola = empty(name + "_bola", (0, 0.5, 2.6), g)
    cyl(name + "_cuerda", 0.01, 0.4, (0, 0, 0.2), "#cccccc", bola)
    sphere(name + "_espejos", 0.28, (0, 0, -0.1), C.metal("#e8eef5", 0.05), bola, seg=12, smooth=False)
    luces = []
    for k, c in enumerate(("#ff4fd8", "#3fd0ff", "#ffd23f")):
        luces.append(C.point_light(name + "_disco_luz", (ox - 2 + k * 2, oy - 0.5, oz + 2.3), 220, c, 0.4))
    C.point_light(name + "_relleno", (ox, oy - 2.5, oz + 2.0), 80, "#ffe7c4", 0.5)
    box(name + "_alfombra", (4.0, 3.0, 0.02), (0, 0.3, 0.01), L.checker("#ff7fbf", "#ffe2f1", 4.0, 0.9), g)
    return dict(g=g, disco=disco, bola=bola, luces=luces, bulbs=bulbs)


def dormitorio(name, origin, seed=14):
    """Cuarto de Tomi: cama alta, mesa de noche con lámpara y reloj, ventana (luna o sol), repisa de juguetes."""
    rr = random.Random(seed)
    g = C.room(name, origin, (7, 6, 3.0), wall="#cfe6f7", floor=L.wood("#c99a62", "#9c7043", 2.0), wainscot="#7ea6c9")
    ox, oy, oz = origin
    bed = cama(name + "_cama", (0.4, 1.6, 0), g)
    box(name + "_mesa_noche", (0.6, 0.5, 0.6), (-0.9, 2.5, 0.3), L.wood("#a8743f", "#7a4f2a", 2.0), g, bevel=0.02)
    lamp_shade = sphere(name + "_lamparita", 0.16, (-0.9, 2.5, 0.85), C.glow("#ffd9a0", 2.0), g, scale=(1, 1, 0.8), seg=12)
    rel = reloj_pared(name + "_reloj", (-0.75, 2.42, 0.68), g, size=0.32, rot=(math.pi / 2, 0, 0.25))
    win = box(name + "_ventana", (1.5, 0.05, 1.3), (2.4, 2.94, 1.9), C.glow("#1d2b5a", 0.8), g)
    box(name + "_ventana_marco", (1.6, 0.08, 1.4), (2.4, 2.97, 1.9), "#ffffff", g)
    luna = sphere(name + "_luna", 0.16, (2.7, 2.9, 2.2), C.glow("#fff6d0", 3.0), g, seg=12)
    for k in range(3):
        box(name + "_repisa", (1.4, 0.3, 0.05), (-2.6, 2.8, 1.0 + k * 0.55), "#ffffff", g)
        for j in range(3):
            box(name + "_juguete", (0.2, 0.2, 0.24), (-3.0 + j * 0.42, 2.8, 1.14 + k * 0.55), rr.choice(("#ff7f6e", "#ffd23f", "#00bb7a", "#9b5de5")), g, bevel=0.04)
    box(name + "_poster", (0.9, 0.04, 1.2), (1.2, 2.93, 2.0), "#ff7b1c", g)
    box(name + "_alfombra", (2.4, 1.6, 0.02), (0.4, -0.4, 0.01), L.checker("#7ec8f0", "#ffffff", 3.0, 0.9), g)
    lnoche = C.point_light(name + "_luz_noche", (ox - 0.9, oy + 2.3, oz + 1.0), 45, "#ffc77a", 0.2)
    return dict(g=g, cama=bed, reloj=rel, ventana=win, luna=luna, luz_noche=lnoche)


def bajo_cama(name, origin):
    """'Debajo de la cama' a escala de cámara: piso a la altura del pecho (z=1.45), tablas de la cama arriba,
    pelusas, una media perdida y al fondo la rendija que da al cuarto (por donde pasan las pantuflas)."""
    g = empty(name, origin)
    ox, oy, oz = origin
    F_ = 1.45
    box(name + "_piso", (6, 5, 0.1), (0, 0.5, F_ - 0.05), L.wood("#8a6a48", "#5e4630", 2.0), g)
    for k in range(9):  # tablas de la cama
        box(name + "_tabla", (6, 0.35, 0.08), (0, -1.4 + k * 0.45, F_ + 1.05), L.wood("#6b4a2c", "#4a321d", 2.0), g)
    box(name + "_bastidor", (6, 0.2, 0.25), (0, 2.6, F_ + 0.95), "#4a321d", g)
    box(name + "_bastidor2", (6, 0.2, 0.25), (0, -1.6, F_ + 0.95), "#4a321d", g)
    rr = random.Random(5)
    for k in range(14):  # pelusas
        sphere(name + "_pelusa", rr.uniform(0.04, 0.09), (rr.uniform(-2.5, 2.5), rr.uniform(-1, 2.2), F_ + 0.04), "#b9b2a8", g, rough=1.0, seg=8)
    box(name + "_media", (0.12, 0.38, 0.06), (-1.6, 1.3, F_ + 0.03), L.plastic("#ff7f6e", 0.9), g, rot=(0, 0, 0.6))
    box(name + "_caja", (0.7, 0.5, 0.35), (2.1, 1.6, F_ + 0.17), "#c98a4e", g, bevel=0.02)
    # la rendija del fondo: el cuarto iluminado (piso que sigue y pared lejana)
    box(name + "_cuarto_piso", (10, 6, 0.1), (0, 5.6, F_ - 0.05), L.wood("#c99a62", "#9c7043", 2.0), g)
    box(name + "_cuarto_pared", (10, 0.1, 3.0), (0, 8.5, F_ + 1.5), L.stucco("#cfe6f7"), g)
    luz = C.point_light(name + "_luz_cuarto", (ox, oy + 5.5, oz + F_ + 1.2), 380, "#ffd9a8", 0.5)
    C.point_light(name + "_relleno", (ox, oy - 2.2, oz + F_ + 0.8), 70, "#8fa6ff", 0.6)
    C.point_light(name + "_cara", (ox - 0.2, oy - 1.3, oz + F_ + 0.75), 130, "#ffd9b0", 0.8)  # luz cálida para las caras
    return dict(g=g, piso=F_, luz=luz)
