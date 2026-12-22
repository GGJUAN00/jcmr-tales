"""Efectos y utilería del episodio largo: luces por plano, antorchas, lluvia, notas, ondas de sonido, gotas de color,
bandada, letrero de silencio, mecedora, olla, mesa con objetos, batuta."""
import bpy, math, random
import numpy as np
from mathutils import Vector
from isla_lib import box, sphere, cyl, torus, empty, key, link, scene, rgb, _fcurves
import isla_look as L

# ---------------------------------------------------------------- luces por plano (cambian en el corte)
LOOKS = {
    "day":     dict(sun=4.2, sc="#fff1d6", rot=(48, 12, 35), amb="#a8d8ff", ab=0.75, hor="#d4f1ff", zen="#2f86ea"),
    "gray":    dict(sun=1.7, sc="#e2e8ee", rot=(50, 12, 35), amb="#b7c0c9", ab=0.95, hor="#cfd5db", zen="#8c97a3"),
    "gray_am": dict(sun=1.5, sc="#f3dfcc", rot=(78, 0, 110), amb="#b9c0c8", ab=0.9, hor="#d9d5cf", zen="#929ca8"),
    "gray_pm": dict(sun=1.3, sc="#f2c9a6", rot=(80, 0, 260), amb="#b4b3b8", ab=0.85, hor="#d8c8bb", zen="#7f8896"),
    "night":   dict(sun=0.7, sc="#a9c1ff", rot=(55, 0, 200), amb="#2c4486", ab=0.62, hor="#2a3c78", zen="#0b1434"),
    "sunset":  dict(sun=3.4, sc="#ffc58a", rot=(77, 10, 25), amb="#ffd6bd", ab=0.8, hor="#ffcf9a", zen="#6f8fe0"),
}


class Looks:
    def __init__(self, sky):
        self.sky = sky

    def at(self, f, name):
        lk = LOOKS[name]
        s = self.sky.sun
        key(s.data, "energy", f, lk["sun"], interp="CONSTANT")
        key(s.data, "color", f, rgb(lk["sc"]), interp="CONSTANT")
        key(s, "rotation_euler", f, tuple(math.radians(v) for v in lk["rot"]), interp="CONSTANT")
        a = self.sky.amb.inputs
        a["Color"].default_value = (*rgb(lk["amb"]), 1)
        a["Color"].keyframe_insert("default_value", frame=f)
        a["Strength"].default_value = lk["ab"]
        a["Strength"].keyframe_insert("default_value", frame=f)
        els = self.sky.ramp.color_ramp.elements
        els[0].color = (*rgb(lk["hor"]), 1)
        els[0].keyframe_insert("color", frame=f)
        els[1].color = (*rgb(lk["zen"]), 1)
        els[1].keyframe_insert("color", frame=f)

    def finish(self):
        for fc in _fcurves(scene().world.node_tree):
            if "Hue" in fc.data_path:
                continue
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


# ---------------------------------------------------------------- antorchas
class Torch:
    def __init__(self, name, loc):
        self.root = empty(name, loc)
        r = self.root
        cyl(name + "_palo", 0.06, 2.0, (0, 0, 1.0), L.wood("#8a5630", "#6b4022"), r, verts=8)
        cyl(name + "_copa", 0.16, 0.25, (0, 0, 2.05), "#3b2a20", r, verts=10)
        self.flame = empty(name + "_llama", (0, 0, 2.2), r)
        for k, (c, rad, z) in enumerate((("#ff7b1c", 0.2, 0.12), ("#ffb43a", 0.15, 0.3), ("#fff1a8", 0.09, 0.44))):
            o = sphere(name + "_fuego", rad, (0, 0, z), c, self.flame, emit=6.0, rough=1, seg=10, scale=(1, 1, 1.5))
            o["keep"] = 1
        ld = bpy.data.lights.new(name + "_luz", "POINT")
        ld.energy = 0
        ld.color = rgb("#ff9a3c")
        ld.shadow_soft_size = 0.3
        self.light = link(bpy.data.objects.new(name + "_luz", ld))
        self.light.parent = self.flame
        self.light.location = (0, 0, 0.4)
        self.flame.scale = (0, 0, 0)

    def ignite(self, f, power=180):
        key(self.flame, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        key(self.flame, "scale", f, (0.3, 0.3, 0.3))
        key(self.flame, "scale", f + 6, (1, 1, 1))
        key(self.light.data, "energy", f - 1, 0, interp="CONSTANT")
        key(self.light.data, "energy", f + 6, power)

    def flicker(self, f0, f1, rr):
        f = f0
        while f < f1:
            s = rr.uniform(0.85, 1.15)
            key(self.flame, "scale", f, (s, s, rr.uniform(0.9, 1.25)), interp="BEZIER")
            f += 3

    def die(self, f0, f1):
        key(self.flame, "scale", f0, (1, 1, 1))
        key(self.flame, "scale", f1, (0, 0, 0), interp="CONSTANT")
        key(self.light.data, "energy", f0)
        key(self.light.data, "energy", f1, 0, interp="CONSTANT")


# ---------------------------------------------------------------- lluvia
def rain(name, center, size, height, f0, f1, n=260, seed=1):
    rr = random.Random(seed)
    m = L.plastic("#cfe8ff", 0.2)
    c = Vector(center)
    for i in range(n):
        p = c + Vector((rr.uniform(-size[0] / 2, size[0] / 2), rr.uniform(-size[1] / 2, size[1] / 2), 0))
        o = box(f"{name}{i}", (0.018, 0.018, 0.55), (p.x, p.y, c.z + height), "#cfe8ff", m=m)
        o["keep"] = 1
        key(o, "scale", f0 - 1, (0, 0, 0), interp="CONSTANT")
        key(o, "scale", f0, (1, 1, 1), interp="CONSTANT")
        key(o, "scale", f1, (0, 0, 0), interp="CONSTANT")
        per = rr.randint(16, 24)
        f = f0 - rr.randint(0, per)
        while f < f1:
            key(o, "location", f, (p.x, p.y, c.z + height), interp="LINEAR")
            key(o, "location", f + per - 1, (p.x, p.y, c.z), interp="CONSTANT")
            f += per


# ---------------------------------------------------------------- notas musicales
def notes(name, origin, f0, f1, n=10, color="#ffffff", drift=(0, -1.0, 2.6), size=1.0, seed=2):
    rr = random.Random(seed)
    o0 = Vector(origin)
    m = L.plastic(color, 0.3)
    for i in range(n):
        r = empty(f"{name}{i}", o0)
        h = sphere(f"{name}{i}_c", 0.13 * size, (0, 0, 0), color, r, scale=(1.25, 0.6, 1), seg=10, emit=1.2)
        st = box(f"{name}{i}_p", (0.035 * size, 0.035 * size, 0.42 * size), (0.13 * size, 0, 0.21 * size), color, r)
        if i % 2:
            box(f"{name}{i}_f", (0.16 * size, 0.035 * size, 0.06 * size), (0.2 * size, 0, 0.4 * size), color, r, rot=(0, 0.4, 0))
        for o in (h, st):
            o["keep"] = 1
        fs = f0 + int((f1 - f0 - 20) * i / max(1, n))
        p0 = o0 + Vector((rr.uniform(-0.4, 0.4), rr.uniform(-0.2, 0.2), rr.uniform(-0.1, 0.2)))
        p1 = p0 + Vector((drift[0] + rr.uniform(-1.2, 1.2), drift[1], drift[2] + rr.uniform(-0.4, 0.6)))
        key(r, "scale", fs - 1, (0, 0, 0), interp="CONSTANT")
        key(r, "scale", fs, (0.2, 0.2, 0.2))
        key(r, "scale", fs + 6, (1, 1, 1))
        key(r, "location", fs, p0, interp="BEZIER")
        key(r, "location", fs + 36, p1, interp="BEZIER")
        key(r, "rotation_euler", fs, (0, rr.uniform(-0.3, 0.3), 0))
        key(r, "rotation_euler", fs + 36, (0, rr.uniform(-0.6, 0.6), 0))
        key(r, "scale", fs + 30, (1, 1, 1))
        key(r, "scale", fs + 38, (0, 0, 0), interp="CONSTANT")


# ---------------------------------------------------------------- ondas de sonido
def rings(name, loc, f, n=3, color="#ffffff", rot=(math.pi / 2, 0, 0), big=3.0):
    for i in range(n):
        o = torus(f"{name}{i}", 0.35, 0.035, loc, color, rot=rot, major=32, minor=6)
        o.data.materials[0] = L.plastic(color, 0.3)
        o["keep"] = 1
        fs = f + i * 4
        key(o, "scale", fs - 1, (0, 0, 0), interp="CONSTANT")
        key(o, "scale", fs, (0.4, 0.4, 0.4))
        key(o, "scale", fs + 14, (big, big, big))
        key(o, "scale", fs + 15, (0, 0, 0), interp="CONSTANT")


# ---------------------------------------------------------------- gotas de color que vuelven
def color_drops(name, center, size, height, f0, f1, n=90, seed=5):
    rr = random.Random(seed)
    cols = ["#e8322e", "#ffd23f", "#2eae5a", "#1f6fd1", "#ff7b1c", "#ff4f7b", "#c86bff"]
    mats = [L.plastic(c, 0.25) for c in cols]
    c = Vector((center[0], center[1], 0.0))
    for i in range(n):
        p = c + Vector((rr.uniform(-size[0] / 2, size[0] / 2), rr.uniform(-size[1] / 2, size[1] / 2), 0))
        o = sphere(f"{name}{i}", rr.uniform(0.09, 0.16), (p.x, p.y, height), cols[i % 7], m=mats[i % 7], scale=(1, 1, 1.4), seg=10, emit=0.4)
        o["keep"] = 1
        fs = f0 + int((f1 - f0) * rr.random() * 0.8)
        dur = rr.randint(22, 34)
        key(o, "scale", fs - 1, (0, 0, 0), interp="CONSTANT")
        key(o, "scale", fs, (1, 1, 1))
        key(o, "location", fs, (p.x, p.y, height), interp="LINEAR")
        key(o, "location", fs + dur, (p.x, p.y, 0.05), interp="CONSTANT")
        key(o, "scale", fs + dur, (1.6, 1.6, 0.15), interp="LINEAR")
        key(o, "scale", fs + dur + 6, (0, 0, 0), interp="CONSTANT")


# ---------------------------------------------------------------- bandada de guacamayas
def flock(Macaw, name, center, radius, height, n, f0, f1, turns=1.5, seed=3):
    rr = random.Random(seed)
    birds = []
    for i in range(n):
        b = Macaw(f"{name}{i}", (0, 0, 0), scale=rr.uniform(0.9, 1.2))
        ph = i * 2 * math.pi / n
        r = radius * rr.uniform(0.8, 1.15)
        z = height + rr.uniform(-1.5, 1.5)
        steps = 12
        for k in range(steps + 1):
            t = k / steps
            a = ph + t * turns * 2 * math.pi
            key(b.root, "location", int(f0 + (f1 - f0) * t), (center[0] + math.cos(a) * r, center[1] + math.sin(a) * r, z + 0.6 * math.sin(a * 2)), interp="BEZIER")
            key(b.root, "rotation_euler", int(f0 + (f1 - f0) * t), (0, 0.35, a + math.pi), interp="BEZIER")
        b.flap(f0, f1, speed=4, amp=1.0)
        birds.append(b)
    return birds


# ---------------------------------------------------------------- letrero de "silencio" (dibujado)
def _shh_image():
    n = 256
    y, x = np.mgrid[0:n, 0:n] / n
    img = np.ones((n, n, 4), dtype=np.float32)
    img[..., :3] = (1.0, 0.97, 0.88)
    d = np.hypot(x - 0.5, y - 0.5)
    ring = (d < 0.42) & (d > 0.35)
    sl = (np.abs((x - 0.5) + (y - 0.5)) < 0.05) & (d < 0.38)
    spk = ((x > 0.3) & (x < 0.42) & (y > 0.42) & (y < 0.58)) | ((x >= 0.42) & (x < 0.56) & (np.abs(y - 0.5) < (x - 0.42) * 1.1 + 0.08))
    waves = ((np.abs(np.hypot(x - 0.5, y - 0.5) - 0.2) < 0.015) | (np.abs(np.hypot(x - 0.5, y - 0.5) - 0.27) < 0.015)) & (x > 0.6)
    img[spk | waves, :3] = (0.12, 0.12, 0.14)
    img[ring | sl, :3] = (0.9, 0.15, 0.15)
    im = bpy.data.images.new("letrero_silencio", n, n, alpha=True)
    im.pixels.foreach_set(img[::-1].ravel())
    im.pack()
    return im


def silence_sign(name, loc, yaw=0.0):
    r = empty(name, loc)
    r.rotation_euler = (0, 0, yaw)
    cyl(name + "_poste", 0.08, 2.6, (0, 0, 1.3), L.wood("#8a5630", "#6b4022"), r, verts=8)
    box(name + "_tabla", (1.5, 0.1, 1.5), (0, 0, 2.6), L.wood("#c08a52", "#8a5630"), r, bevel=0.04)
    m = bpy.data.materials.new(name + "_icono")
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = _shh_image()
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    me = bpy.data.meshes.new(name + "_icono")
    me.from_pydata([(-0.62, 0, -0.62), (0.62, 0, -0.62), (0.62, 0, 0.62), (-0.62, 0, 0.62)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for li, (u, v) in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[li].uv = (u, v)
    me.materials.append(m)
    o = link(bpy.data.objects.new(name + "_icono", me))
    o.parent = r
    o.location = (0, -0.06, 2.6)
    return r


# ---------------------------------------------------------------- utilería
def rocking_chair(name, loc, yaw=0.0):
    r = empty(name, loc)
    r.rotation_euler = (0, 0, yaw)
    w = L.wood("#9b5a2b", "#6b3a1b")
    box(name + "_asiento", (0.9, 0.8, 0.1), (0, 0, 0.55), w, r, bevel=0.02)
    box(name + "_espaldar", (0.9, 0.1, 1.0), (0, 0.4, 1.05), w, r, bevel=0.02)
    for sx in (-1, 1):
        box(name + "_brazo", (0.08, 0.8, 0.08), (0.45 * sx, 0, 0.85), w, r)
        torus(name + "_balancin", 0.9, 0.04, (0.42 * sx, 0, 0.95), w, r, rot=(0, math.pi / 2, 0), major=40, minor=4)
    return r


def stove_pot(name, loc):
    r = empty(name, loc)
    box(name + "_fogon", (0.8, 0.8, 0.7), (0, 0, 0.35), L.stucco("#b5562f"), r, bevel=0.04)
    pot = cyl(name + "_olla", 0.32, 0.42, (0, 0, 0.92), "#3a3a42", r, verts=24, rough=0.3)
    lid = empty(name + "_tapa", (0, 0, 1.15), r)
    cyl(name + "_tapadisco", 0.34, 0.04, (0, 0, 0), "#9aa0aa", lid, verts=24, rough=0.25)
    sphere(name + "_tapaboton", 0.06, (0, 0, 0.05), "#2b2b2b", lid, seg=10)
    return r, lid


def rattle(lid, f0, f1, rr):
    f = f0
    while f < f1:
        key(lid, "location", f, (0, 0, 1.15 + rr.uniform(0.03, 0.09)), interp="LINEAR")
        key(lid, "rotation_euler", f, (rr.uniform(-0.12, 0.12), rr.uniform(-0.12, 0.12), 0), interp="LINEAR")
        key(lid, "location", f + 2, (0, 0, 1.15), interp="LINEAR")
        f += 4


def bells(name, parent=None, loc=(0, 0, 0)):
    r = empty(name, loc, parent)
    for k in range(3):
        sphere(name + "_b", 0.09, (-0.2 + k * 0.2, 0, 0), "#f2c14e", r, rough=0.2, seg=14)
        box(name + "_cinta", (0.03, 0.03, 0.12), (-0.2 + k * 0.2, 0, 0.1), "#e8322e", r)
    return r


def pot_lid(name, parent=None, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0)):
    r = empty(name, loc, parent)
    r.rotation_euler = rot
    cyl(name + "_disco", 0.3, 0.035, (0, 0, 0), "#b8bec8", r, verts=28, rough=0.2)
    torus(name + "_borde", 0.3, 0.02, (0, 0, 0), "#9aa0aa", r, major=28, minor=4)
    box(name + "_asa", (0.16, 0.05, 0.06), (0, 0, 0.05), "#2b2b2b", r, bevel=0.01)
    return r


def whistle(name, parent=None, loc=(0, 0, 0)):
    r = empty(name, loc, parent)
    cyl(name + "_cuerpo", 0.07, 0.14, (0, 0, 0), "#e8322e", r, rot=(0, math.pi / 2, 0), verts=16, smooth=True)
    box(name + "_boquilla", (0.14, 0.06, 0.05), (-0.12, 0, 0.02), "#e8322e", r)
    cyl(name + "_cordon", 0.012, 0.3, (0.05, 0, -0.12), "#ffd23f", r, verts=6)
    return r


def harmonica(name, parent=None, loc=(0, 0, 0)):
    r = empty(name, loc, parent)
    box(name + "_cuerpo", (0.42, 0.12, 0.1), (0, 0, 0), "#c9ced6", r, bevel=0.01, metal=0.8, rough=0.25)
    box(name + "_madera", (0.4, 0.1, 0.04), (0, 0, 0), "#e8322e", r)
    for k in range(8):
        box(name + "_hueco", (0.025, 0.02, 0.02), (-0.16 + k * 0.045, -0.06, 0), "#2b2b2b", r)
    return r


def baton(name, parent=None, loc=(0, 0, 0)):
    r = empty(name, loc, parent)
    cyl(name + "_vara", 0.015, 0.5, (0, 0, 0.25), "#ffffff", r, verts=6)
    sphere(name + "_punta", 0.03, (0, 0, 0.0), "#e8322e", r, seg=8)
    return r


def prop_table(name, loc):
    r = empty(name, loc)
    box(name + "_mesa", (2.2, 1.3, 0.1), (0, 0, 0.95), L.wood("#c08a52", "#8a5630"), r, bevel=0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(name + "_pata", (0.1, 0.1, 0.9), (1.0 * sx, 0.55 * sy, 0.45), L.wood("#8a5630", "#6b4022"), r)
    return r


def pop_in(obj, f, s=1.0):
    key(obj, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
    key(obj, "scale", f, (0.2 * s, 0.2 * s, 0.2 * s))
    key(obj, "scale", f + 4, (1.2 * s, 1.2 * s, 1.2 * s))
    key(obj, "scale", f + 7, (s, s, s))
