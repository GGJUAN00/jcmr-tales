"""Isla Guacamaya: el mundo completo, con detalle.

Mapa (metros, Z arriba):
  playa          x -80..54, y -80..24   (el cofre empieza en 0,0)
  mar            y > 24 (al norte de la playa), con islas lejanas
  camino         x 6..27 sobre la arena
  mercado        calle de lajas x 27..65, y -2.8..2.8; puestos al norte (y 4.8); casas pastel detrás (y 12)
  río            x 66..74, corre de norte a sur, con puente en y -16
  selva          x > 62: pasto, árboles, helechos, flores, colinas; la Abuela Ceiba en (84, 8)
Los objetos repetidos son instancias de colección (rápidos de renderizar).
"""
import bpy, math, random
from mathutils import Vector
from isla_lib import (box, sphere, cyl, torus, empty, key, link, scene, F, ceiba as _old_ceiba, Avatar, sombrero_vueltiao,
                      apron, suit_details)
import isla_look as L

R = random.Random(11)
POST = True
ANIM_END = 1300


# ---------------------------------------------------------------- instancias
def proto(name, build):
    """Construye un objeto (con sus piezas) una vez y lo guarda como colección para instanciarlo."""
    before = set(bpy.data.objects)
    build()
    new = [o for o in bpy.data.objects if o not in before]
    coll = bpy.data.collections.new("P_" + name)
    for o in new:
        coll.objects.link(o)
        for c in o.users_collection:
            if c != coll:
                c.objects.unlink(o)
    try:
        scene().collection.objects.unlink  # noqa
    except Exception:
        pass
    return coll


def inst(coll, loc, rot_z=0.0, s=1.0, name=None):
    e = bpy.data.objects.new(name or ("I_" + coll.name), None)
    e.instance_type = "COLLECTION"
    e.instance_collection = coll
    e.location = loc
    e.rotation_euler = (0, 0, rot_z)
    e.scale = (s, s, s)
    link(e)
    return e


def sway(obj, f0, f1, amp=0.04, period=90, axis=0, phase=0.0):
    f = f0
    while f <= f1:
        key(obj, "rotation_euler", f, amp * math.sin(phase + 2 * math.pi * (f - f0) / period), index=axis, interp="BEZIER")
        f += period // 4


# ---------------------------------------------------------------- piezas
def _palm(seed, h, lean):
    """Palma con tronco curvo continuo y hojas arqueadas (cada hoja en V, de 7 tramos)."""
    rr = random.Random(seed)
    r = empty("palm")
    segs = 12
    pts = [Vector((lean * h * (i / segs) ** 2, 0, h * i / segs)) for i in range(segs + 1)]
    for i in range(segs):
        a, b = pts[i], pts[i + 1]
        mid, d = (a + b) / 2, (b - a)
        cyl("trunk", 0.26 - i * 0.008, d.length * 1.08, mid, L.bark("#a5835a", "#715538"), r, verts=12, smooth=True,
            rot=(0, math.atan2(d.x, d.z), 0))
        torus("ring", 0.25 - i * 0.008, 0.03, a, L.bark("#7a5c3c", "#56402a"), r, major=12, minor=4, rot=(0, math.atan2(d.x, d.z), 0))
    top = pts[-1]
    crown = empty("crown", top, r)
    sphere("crownball", 0.36, (0, 0, 0.05), L.leaf("#5a8f2e", "#3f6f22"), crown, seg=12)
    for k in range(10):
        yaw = k * 2 * math.pi / 10 + rr.uniform(-0.12, 0.12)
        fr = empty("frond", (0, 0, 0.1), crown)
        fr.rotation_euler = (0, 0, yaw)
        p, pitch, w = Vector((0, 0, 0)), rr.uniform(0.45, 0.75), 0.62
        for j in range(7):
            ln = 0.62
            d = Vector((0, -math.cos(pitch), math.sin(pitch)))
            c = p + d * ln / 2
            for sx in (-1, 1):
                box("leaf", (w / 2, ln * 1.08, 0.035), (c.x + sx * w / 4 * math.cos(0.32), c.y, c.z - w / 4 * math.sin(0.32)),
                    L.leaf("#58c444" if sx > 0 else "#43a838", "#2f8f2e"), fr, rot=(-pitch, -sx * 0.32, 0))
            p = p + d * ln
            pitch -= 0.26
            w *= 0.86
    for k in range(4):
        sphere("coco", 0.16, (0.2 * math.cos(k * 1.6), 0.2 * math.sin(k * 1.6), -0.25), "#5a3d1f", crown, rough=0.6)
    sway(crown, 1, ANIM_END, 0.04, 110, 0, seed)
    sway(crown, 1, ANIM_END, 0.03, 140, 1, seed * 2)

def _round_tree(seed, h, c1, c2):
    rr = random.Random(seed)
    r = empty("tree")
    cyl("trunk", 0.28, h, (0, 0, h / 2), L.bark(), r, verts=10)
    for k in range(5):
        a = rr.uniform(0, 6.28)
        d = rr.uniform(0.2, 1.3)
        sphere("crown", rr.uniform(1.3, 2.0), (math.cos(a) * d, math.sin(a) * d, h + rr.uniform(0, 1.4)), L.leaf(c1, c2), r,
               scale=(1, 1, 0.85), seg=14)


def _pine(seed, h):
    r = empty("pine")
    cyl("trunk", 0.2, h * 0.3, (0, 0, h * 0.15), L.bark(), r, verts=8)
    for i in range(4):
        z = h * 0.25 + i * h * 0.2
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=1.6 - i * 0.32, depth=h * 0.32, location=(0, 0, z + h * 0.12))
        o = bpy.context.active_object
        o.data.materials.append(L.leaf("#2f8f4e", "#1f6b3a"))
        o.parent = r


def _bush(seed, flowers):
    rr = random.Random(seed)
    r = empty("bush")
    for k in range(4):
        sphere("b", rr.uniform(0.45, 0.7), (rr.uniform(-0.5, 0.5), rr.uniform(-0.4, 0.4), 0.45), L.leaf("#47ad3a", "#2c7f2a"), r,
               scale=(1, 1, 0.8), seg=12)
    for k in range(10 if flowers else 0):
        a = rr.uniform(0, 6.28)
        sphere("fl", 0.09, (math.cos(a) * 0.65, math.sin(a) * 0.55, rr.uniform(0.4, 1.0)), flowers[k % len(flowers)], r, rough=0.4, seg=8,
               emit=0.15)


def _fern():
    r = empty("fern")
    for k in range(8):
        piv = empty("f", (0, 0, 0.05), r)
        piv.rotation_euler = (0, 0, k * math.pi / 4)
        box("frond", (0.22, 1.1, 0.03), (0, -0.55, 0.35), L.leaf("#3caa48", "#24803a"), piv, rot=(-0.6, 0, 0))


def _tuft():
    r = empty("tuft")
    rr = random.Random(5)
    for k in range(7):
        a = k * 0.9
        box("blade", (0.05, 0.02, rr.uniform(0.25, 0.45)), (math.cos(a) * 0.06, math.sin(a) * 0.06, 0.15), L.leaf("#6fcf4a", "#3f9a32"), r,
            rot=(rr.uniform(-0.35, 0.35), rr.uniform(-0.35, 0.35), a))


def _rock(seed, s=1.0):
    rr = random.Random(seed)
    r = empty("rock")
    for k in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rr.uniform(0.35, 0.6) * s,
                                              location=(rr.uniform(-0.4, 0.4) * s, rr.uniform(-0.3, 0.3) * s, 0.15 * s))
        o = bpy.context.active_object
        o.scale = (1, rr.uniform(0.7, 1), rr.uniform(0.5, 0.8))
        o.data.materials.append(L.rock())
        o.parent = r


def _starfish(color):
    r = empty("star")
    for k in range(5):
        box("arm", (0.07, 0.2, 0.03), (math.sin(k * 1.2566) * 0.09, -math.cos(k * 1.2566) * 0.09, 0.015), color, r, rot=(0, 0, k * 1.2566))


def _lamp():
    r = empty("lamp")
    cyl("post", 0.07, 3.6, (0, 0, 1.8), "#2e3440", r, verts=10, rough=0.4)
    cyl("base", 0.16, 0.25, (0, 0, 0.12), "#2e3440", r, verts=10)
    box("arm", (0.06, 0.6, 0.06), (0, -0.28, 3.55), "#2e3440", r)
    box("lampbox", (0.3, 0.3, 0.4), (0, -0.55, 3.35), "#2e3440", r, bevel=0.03)
    box("glass", (0.24, 0.24, 0.3), (0, -0.55, 3.33), "#fff1b8", r, emit=1.5)


def _house(w, h, color, trim, shutter, seed):
    rr = random.Random(seed)
    r = empty("house")
    d = 5.0
    box("walls", (w, d, h), (0, 0, h / 2), L.stucco(color), r)
    box("base", (w + 0.06, d + 0.06, 0.5), (0, 0, 0.25), trim, r)
    box("cornice", (w + 0.25, d + 0.25, 0.22), (0, 0, h), "#ffffff", r, bevel=0.03)
    # techo a dos aguas de tejas
    for sy in (-1, 1):
        box("roof", (w + 0.6, d / 2 / math.cos(0.5) + 0.4, 0.18), (0, sy * d / 4, h + 0.75), L.tiles(), r, rot=(sy * 0.5, 0, 0))
    fy = -d / 2 - 0.03
    # puerta con marco y escalón
    box("doorframe", (1.3, 0.12, 2.45), (0, fy, 1.22), "#ffffff", r)
    box("door", (1.05, 0.1, 2.2), (0, fy - 0.03, 1.1), L.wood("#7b4a2a", "#5b341c"), r)
    sphere("knob", 0.05, (0.35, fy - 0.1, 1.1), "#e0b040", r, rough=0.3)
    box("step", (1.6, 0.5, 0.15), (0, fy - 0.25, 0.075), "#d8d2c6", r)
    # ventanas con postigos, en dos pisos
    floors = [1.5] if h < 4.5 else [1.5, 4.2]
    for z in floors:
        for x in ((-w / 2 + 1.1, w / 2 - 1.1) if z == 1.5 else (-w / 2 + 1.1, 0, w / 2 - 1.1)):
            if z == 1.5 and abs(x) < 1.0:
                continue
            box("winframe", (1.05, 0.1, 1.25), (x, fy, z), "#ffffff", r)
            box("glass", (0.85, 0.08, 1.05), (x, fy - 0.02, z), "#9fd4ee", r, rough=0.05, emit=0.05)
            box("mullion", (0.06, 0.1, 1.05), (x, fy - 0.04, z), "#ffffff", r)
            box("mullionh", (0.85, 0.1, 0.06), (x, fy - 0.04, z), "#ffffff", r)
            for sx in (-1, 1):
                box("shutter", (0.42, 0.06, 1.15), (x + sx * 0.75, fy - 0.03, z), shutter, r, bevel=0.01)
            box("sill", (1.2, 0.25, 0.08), (x, fy - 0.12, z - 0.66), "#ffffff", r)
            if rr.random() < 0.7:  # matera con flores
                box("pot", (0.9, 0.25, 0.22), (x, fy - 0.2, z - 0.52), "#b5562f", r)
                for k in range(5):
                    sphere("fl", 0.08, (x - 0.36 + k * 0.18, fy - 0.2, z - 0.36), ["#ff4f7b", "#ffd23f", "#ff7b1c", "#ffffff"][k % 4], r, seg=8)
                    sphere("lv", 0.09, (x - 0.3 + k * 0.15, fy - 0.17, z - 0.42), "#3faa3a", r, seg=8)
        if z > 3 and rr.random() < 0.6:  # balcón de madera
            box("balcony", (w * 0.6, 0.9, 0.12), (0, fy - 0.45, z - 0.75), L.wood(), r)
            for k in range(9):
                box("baluster", (0.06, 0.06, 0.8), (-w * 0.3 + k * w * 0.6 / 8, fy - 0.85, z - 0.3), "#ffffff", r)
            box("rail", (w * 0.6, 0.1, 0.08), (0, fy - 0.85, z + 0.1), "#ffffff", r)


def _stall(roof1, roof2, goods, seed):
    rr = random.Random(seed)
    r = empty("stall")
    box("counter", (3.0, 1.3, 1.05), (0, 0, 0.52), L.wood("#b67a44", "#8a5630"), r, bevel=0.03)
    box("countertop", (3.15, 1.45, 0.1), (0, 0, 1.08), L.wood("#d29a5e", "#a8723d"), r, bevel=0.02)
    for x in (-1.45, 1.45):
        for y in (-0.6, 0.6):
            box("post", (0.12, 0.12, 2.9), (x, y, 1.45), L.wood("#8a5630", "#6b4022"), r)
    box("awning", (3.4, 2.1, 0.06), (0, -0.25, 2.95), L.stripes(roof1, roof2, 1.6, "X"), r, rot=(0.22, 0, 0))
    for k in range(9):  # festón ondulado del toldo
        sphere("scallop", 0.2, (-1.6 + k * 0.4, -1.3, 2.68), roof1 if k % 2 else roof2, r, scale=(1, 0.3, 0.7), seg=10)
    box("sign", (1.6, 0.08, 0.45), (0, -0.66, 2.35), "#fff6dc", r, bevel=0.02)
    box("signtext", (1.2, 0.02, 0.12), (0, -0.71, 2.35), roof1, r)
    # mercancía en canastos y cajas
    for i in range(3):
        x = -1.0 + i
        cyl("basket", 0.38, 0.22, (x, -0.15, 1.24), L.wood("#c49a5c", "#9c743f", 6), r, verts=16)
        g = goods[i % len(goods)]
        for k in range(7):
            a = k * 0.9
            p = (x + 0.18 * math.cos(a) * (k % 3) / 2, -0.15 + 0.18 * math.sin(a) * (k % 3) / 2, 1.4 + (k // 4) * 0.12)
            if g == "mango":
                sphere("mango", 0.13, p, "#ffa21f", r, scale=(1, 0.85, 0.85), seg=10, rough=0.35)
            elif g == "lulo":
                sphere("lulo", 0.12, p, "#f6c22b", r, seg=10, rough=0.4)
            elif g == "uva":
                sphere("uva", 0.08, p, "#7b2fa8", r, seg=8, rough=0.3)
            elif g == "sandia":
                sphere("sandia", 0.2, p, "#2e9e3e", r, scale=(1.2, 1, 1), seg=12, rough=0.35)
            elif g == "arepa":
                cyl("arepa", 0.17, 0.06, p, "#f4d58a", r, verts=16)
    for k in range(3):  # cajas a los lados
        box("crate", (0.7, 0.6, 0.5), (rr.choice((-1.9, 1.9)), rr.uniform(-0.6, 0.6), 0.25 + 0.5 * (k == 2)), L.wood("#b27440", "#7e4c27"), r,
            bevel=0.02, rot=(0, 0, rr.uniform(-0.2, 0.2)))


def _flag_string(p0, p1, n, colors, name="flags"):
    """Cuerda con banderines triangulares entre dos puntos, con caída."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    yaw = math.atan2(d.y, d.x)
    pts = []
    for i in range(n + 1):
        t = i / n
        p = p0.lerp(p1, t)
        p.z -= math.sin(math.pi * t) * d.length * 0.06
        pts.append(p)
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        mid = (a + b) / 2
        seg = (b - a)
        o = cyl(name + "_rope", 0.012, seg.length, mid, "#f5f0e6", rot=(0, math.pi / 2, 0), verts=6)
        o.rotation_euler = (0, math.pi / 2 - math.atan2(seg.z, math.hypot(seg.x, seg.y)), yaw)
        me = bpy.data.meshes.new("flag")
        w = seg.length * 0.42
        me.from_pydata([(-w, 0, 0), (w, 0, 0), (0, 0, -0.42)], [], [(0, 1, 2)])
        me.materials.append(L.plastic(colors[i % len(colors)], 0.6))
        f = link(bpy.data.objects.new(name, me))
        f.location = mid
        f.rotation_euler = (0, 0, yaw)


def _lantern(loc, color):
    r = empty("lantern", loc)
    sphere("paper", 0.3, (0, 0, 0), color, r, scale=(1, 1, 1.2), seg=14, emit=0.5, rough=0.8)
    cyl("cap", 0.13, 0.06, (0, 0, 0.38), "#2e2e2e", r, verts=10)
    cyl("bottom", 0.13, 0.06, (0, 0, -0.38), "#2e2e2e", r, verts=10)
    cyl("cord", 0.01, 0.5, (0, 0, 0.66), "#f5f0e6", r, verts=4)
    return r


def _cloud(seed):
    rr = random.Random(seed)
    r = empty("cloud")
    for k in range(rr.randint(5, 8)):
        sphere("c", rr.uniform(3, 6), (rr.uniform(-9, 9), rr.uniform(-3, 3), rr.uniform(0, 2.5)), L.cloud(), r, scale=(1, 0.8, 0.7), seg=14)
    box("flat", (16, 6, 0.4), (0, 0, -0.5), L.cloud(), r)


def _bird():
    r = empty("bird")
    box("body", (0.18, 0.5, 0.14), (0, 0, 0), "#2b2b2b", r)
    wings = []
    for sx in (-1, 1):
        w = empty("wing", (0.08 * sx, 0, 0), r)
        box("w", (0.6, 0.25, 0.03), (0.3 * sx, 0, 0), "#2b2b2b", w)
        wings.append(w)
    for i, w in enumerate(wings):
        f, s = 1, 1
        while f < ANIM_END:
            key(w, "rotation_euler", f, 0.6 * s * (1 if i == 0 else -1), index=1, interp="BEZIER")
            s, f = -s, f + 7


def _butterfly(c):
    r = empty("butterfly")
    box("body", (0.03, 0.14, 0.03), (0, 0, 0), "#222222", r)
    for sx in (-1, 1):
        w = empty("wing", (0, 0, 0), r)
        box("w", (0.14, 0.16, 0.01), (0.08 * sx, 0, 0), c, w, emit=0.2)
        f, s = 1, 1
        while f < ANIM_END:
            key(w, "rotation_euler", f, 0.9 * s * sx, index=1, interp="LINEAR")
            s, f = -s, f + 3


# ---------------------------------------------------------------- el mundo
def build_island(end_frame=1300):
    global ANIM_END
    ANIM_END = end_frame
    sky = L.Sky()
    W = {"sky": sky}

    # suelo
    box("arena", (146, 104, 0.2), (-7, -28, -0.1), L.sand())
    box("arena_humeda", (134, 4, 0.02), (-13, 23, 0.004), L.sand(wet=True))
    box("arena_norte", (10, 280, 0.2), (59, 160, -0.1), L.sand())
    box("mar", (420, 400, 0.1), (-156, 224, -0.12), L.water())
    box("pasto", (200, 400, 0.2), (164, 110, -0.09), L.grass())
    box("rio", (8, 400, 0.05), (70, 100, 0.03), L.water("#0f8fbf", "#3fd0e0", 1.6))
    box("camino", (22, 4.2, 0.02), (16.5, 0, 0.006), L.dirt())
    box("calle", (39.5, 12.5, 0.03), (46.5, -3.3, 0.012), L.flagstone())
    box("acera", (38.5, 6.5, 0.03), (46, 8.2, 0.012), L.flagstone(1.4))
    box("sendero", (10, 3.5, 0.03), (79, 3, 0.02), L.dirt())

    # espuma de la orilla, que va y viene
    for i in range(6):
        o = box("espuma", (22, 0.5, 0.03), (-70 + i * 22, 24.3, 0.01), "#f4fbff", rough=0.4, emit=0.15)
        for f in range(1, end_frame + 60, 45):
            key(o, "location", f, (-70 + i * 22, 24.3 + 0.6 * math.sin(f / 45 * 2.1 + i), 0.01), index=-1, interp="BEZIER")

    # protos
    palms = [proto(f"palm{k}", lambda k=k: _palm(k + 1, 6.0 + k * 0.8, 0.35 + 0.12 * k)) for k in range(3)]
    trees = [proto(f"tree{k}", lambda k=k: _round_tree(k + 5, 3.2 + k * 0.6, ["#4cbc46", "#5fc94a", "#3aa245"][k], "#2a7d2a")) for k in range(3)]
    pine = proto("pine", lambda: _pine(1, 7))
    bushes = [proto(f"bush{k}", lambda k=k: _bush(k, [["#ff4f7b", "#ffd23f"], ["#ffffff", "#ff7b1c"], ["#c86bff", "#ff4f7b"], []][k])) for k in range(4)]
    fern = proto("fern", _fern)
    rocks = [proto(f"rock{k}", lambda k=k: _rock(k, 1.0 + k * 0.4)) for k in range(3)]
    stars = [proto(f"star{k}", lambda c=c: _starfish(c)) for k, c in enumerate(["#ff7b1c", "#ff4f7b"])]
    lamp = proto("lamp", _lamp)
    clouds = [proto(f"cloud{k}", lambda k=k: _cloud(k)) for k in range(4)]
    bird = proto("bird", _bird)

    # playa: palmas, rocas, estrellas, arbustos con flores
    for i, (x, y) in enumerate([(-7, 7), (5, 10), (11, 6), (-14, 0), (20, 9), (-20, 12), (-3, 16), (28, -9), (-11, -12), (14, -14),
                                (34, 14), (48, 18), (-28, 4), (-34, 16), (40, -10), (56, 30), (58, 60)]):
        inst(palms[i % 3], (x, y, 0), R.uniform(0, 6.28), R.uniform(0.9, 1.15))
    for i, (x, y) in enumerate([(-9, 8), (7, 11), (-15, 2), (22, 10), (-18, -6), (9, -9), (30, 11), (-5, 18)]):
        inst(bushes[i % 3], (x, y, 0), R.uniform(0, 6.28), R.uniform(0.8, 1.2))
    for i in range(16):
        inst(rocks[i % 3], (R.uniform(-40, 52), R.uniform(15, 22), 0), R.uniform(0, 6.28), R.uniform(0.5, 1.2))
    for i in range(14):
        inst(stars[i % 2], (R.uniform(-20, 25), R.uniform(-15, 20), 0.01), R.uniform(0, 6.28), R.uniform(0.8, 1.3))
    for i in range(10):
        sphere("concha", 0.1, (R.uniform(-15, 25), R.uniform(-10, 20), 0.03), ["#ffe0e6", "#fff3d6", "#ffd1b3"][i % 3], scale=(1, 0.8, 0.4), seg=8)

    # canoa en la arena y muelle
    canoa = empty("canoa", (-10, 19, 0.25))
    sphere("casco", 1.0, (0, 0, 0), L.wood("#c0392b", "#962d22"), canoa, scale=(2.6, 0.75, 0.42), seg=20)
    box("borda", (4.6, 1.2, 0.08), (0, 0, 0.25), L.wood(), canoa)
    canoa.rotation_euler = (0, 0, 0.3)
    for k in range(10):
        box("tabla", (2.2, 0.75, 0.12), (-24, 22 + k * 0.85, 0.75), L.wood("#b27440", "#8a5630"), bevel=0.02)
    for k in range(4):
        for sx in (-1, 1):
            cyl("pilote", 0.12, 2.0, (-24 + sx * 1.0, 22.3 + k * 2.6, 0.0), L.wood("#6b4022", "#4e2f18"), verts=8)

    # mar: islas lejanas y un velero
    for i, (x, y, s) in enumerate([(-60, 170, 26), (20, 210, 34), (-130, 240, 40), (90, 260, 30)]):
        sphere("isla_lejana", s, (x, y, -s * 0.55), L.leaf("#5aa860", "#3d8a50"), scale=(1.6, 1, 0.75), seg=20)
    velero = empty("velero", (-30, 80, 0))
    sphere("casco", 1.0, (0, 0, 0.2), "#ffffff", velero, scale=(2.2, 0.7, 0.5), seg=16)
    me = bpy.data.meshes.new("vela")
    me.from_pydata([(0, 0, 0.5), (0, 0, 5), (2.2, 0, 0.6)], [], [(0, 1, 2)])
    me.materials.append(L.plastic("#fff6e8", 0.7))
    v = link(bpy.data.objects.new("vela", me))
    v.parent = velero
    key(velero, "location", 1, (-30, 80, 0), interp="LINEAR")
    key(velero, "location", end_frame, (-12, 80, 0), interp="LINEAR")

    # mercado: puestos, vendedores, casas, faroles, banderines
    roofs = [("#e8322e", "#ffffff"), ("#1f6fd1", "#ffffff"), ("#ffd23f", "#e8322e"), ("#2eae5a", "#ffffff"), ("#ff7b1c", "#ffffff")]
    goods = [["mango", "lulo", "sandia"], ["arepa", "arepa", "mango"], ["uva", "lulo", "mango"], ["sandia", "mango", "uva"], ["lulo", "arepa", "uva"]]
    stalls = [proto(f"stall{k}", lambda k=k: _stall(*roofs[k], goods[k], k)) for k in range(5)]
    for i in range(5):
        inst(stalls[i], (31.5 + i * 7, 4.6, 0))
    W["vendors"] = []
    looks = [("#2a9d8f", "#264653", "#c98b5a"), ("#e76f51", "#3d405b", "#8d5a3b"), ("#8338ec", "#22223b", "#f3c48c"), ("#f4a261", "#1d3557", "#a86b45"),
             ("#06d6a0", "#073b4c", "#e8b07a")]
    import isla_roblox as RB
    for i in range(5):
        W["vendors"].append(RB.make_vendor(i, (31.5 + i * 7, 5.9, 0)))
    houses = [("#ffd166", "#c9a227", "#1f6fd1"), ("#ff8fab", "#c95c7a", "#2eae5a"), ("#7ee0c3", "#3fa58a", "#e8322e"), ("#8ecbff", "#4a8fd1", "#ffd23f"),
              ("#ffb37a", "#d07a3e", "#1f6fd1"), ("#fff4e0", "#c9b99a", "#2eae5a"), ("#c9a7ff", "#8a6cc9", "#ff7b1c")]
    x = 26.5
    for i, (c, trim, sh) in enumerate(houses):
        w = [6.0, 5.0, 6.5, 5.5, 6.0, 5.0, 6.0][i]
        hp = proto(f"house{i}", lambda c=c, trim=trim, sh=sh, w=w, i=i: _house(w, 7.0 if i % 2 == 0 else 4.2, c, trim, sh, i))
        inst(hp, (x + w / 2, 14.0, 0))
        x += w + 0.1
    for i in range(6):
        inst(lamp, (28 + i * 7, 3.35, 0), 0.0)
    for i in range(6):
        x0 = 29 + i * 7
        _flag_string((x0, -3.0, 4.4), (x0 + 2.5, 3.8, 3.2), 7, ["#ffd23f", "#1f6fd1", "#e8322e", "#ff4f7b", "#2eae5a"], f"flags{i}")
        if i < 5:
            _flag_string((x0, -3.0, 4.4), (x0 + 7, -3.0, 4.4), 10, ["#e8322e", "#ffd23f", "#1f6fd1", "#ffffff"], f"flagsx{i}")
            _lantern((x0 + 3.5, -0.6, 3.4), ["#ff4f7b", "#ffd23f", "#ff7b1c", "#c86bff", "#4fd1ff"][i])
    for i in range(8):
        inst(bushes[i % 4], (27 + i * 5, 10.6, 0), R.uniform(0, 6.28), 0.7)

    # río: rocas, juncos y puente
    for i in range(24):
        side = -1 if i % 2 else 1
        inst(rocks[i % 3], (70 + side * R.uniform(4.0, 4.6), R.uniform(-40, 60), 0), R.uniform(0, 6.28), R.uniform(0.4, 0.8))
    for i in range(40):
        side = -1 if i % 2 else 1
        cyl("junco", 0.03, R.uniform(0.8, 1.4), (70 + side * R.uniform(3.6, 4.3), R.uniform(-40, 60), 0.5), "#5a9a3a", verts=5,
            rot=(R.uniform(-0.15, 0.15), R.uniform(-0.15, 0.15), 0))
    for k in range(10):
        box("puente", (1.0, 3.0, 0.15), (65.5 + k * 1.0, -16, 1.0 + 0.6 * math.sin(math.pi * k / 9)), L.wood(), bevel=0.02)
    for sy in (-1, 1):
        for k in range(5):
            cyl("baranda", 0.06, 1.1, (65.5 + k * 2.2, -16 + sy * 1.4, 1.5 + 0.5 * math.sin(math.pi * k / 4)), L.wood("#6b4022", "#4e2f18"), verts=6)

    # selva: árboles, pinos al fondo, helechos, flores, colinas
    for i in range(70):
        x, y = R.uniform(76, 200), R.uniform(-60, 160)
        if abs(x - 84) < 9 and abs(y - 8) < 9:
            continue
        if abs(y - 3) < 3 and x < 92:
            continue
        if x < 100 and -40 < y < -3:
            continue
        inst(trees[i % 3], (x, y, 0), R.uniform(0, 6.28), R.uniform(0.9, 1.5))
    for i in range(40):
        inst(pine, (R.uniform(90, 220), R.uniform(30, 200), 0), R.uniform(0, 6.28), R.uniform(1.0, 1.8))
    for i in range(50):
        x, y = R.uniform(75, 110), R.uniform(-20, 30)
        if abs(x - 84) < 4 and abs(y - 8) < 4:
            continue
        inst(fern if i % 3 else bushes[i % 4], (x, y, 0), R.uniform(0, 6.28), R.uniform(0.7, 1.3))
    for i in range(80):
        sphere("flor", 0.08, (R.uniform(74, 100), R.uniform(-15, 25), 0.12), ["#ff4f7b", "#ffd23f", "#ffffff", "#c86bff"][i % 4], seg=6, emit=0.1)
    for i, (x, y, s) in enumerate([(120, 120, 40), (180, 90, 55), (230, 160, 70), (90, 200, 60), (40, 260, 50)]):
        sphere("colina", s, (x, y, -s * 0.6), L.grass("#6cc04a", "#4f9a3a"), scale=(1.4, 1, 0.8), seg=24)

    # cielo: nubes que avanzan, pájaros, mariposas
    for i in range(16):
        a = R.uniform(-0.3, 3.4)
        d = R.uniform(120, 230)
        x0, y0, z0 = 40 + math.cos(a) * d, math.sin(a) * d + 40, R.uniform(38, 70)
        c = inst(clouds[i % 4], (x0, y0, z0), R.uniform(0, 6.28), R.uniform(0.9, 1.6))
        key(c, "location", 1, (x0, y0, z0), interp="LINEAR")
        key(c, "location", end_frame, (x0 + 12, y0, z0), interp="LINEAR")
    for g in range(4):
        x0, y0, z0 = R.uniform(-40, 40), R.uniform(40, 110), R.uniform(18, 30)
        for k in range(4):
            b = inst(bird, (x0 + k * 1.5, y0 - abs(k - 1.5) * 1.2, z0), math.pi / 2, 1.2)
            key(b, "location", 1, (x0 + k * 1.5, y0 - abs(k - 1.5) * 1.2, z0), interp="LINEAR")
            key(b, "location", end_frame, (x0 + k * 1.5 + 140, y0 - abs(k - 1.5) * 1.2, z0 + 4), interp="LINEAR")
    for i in range(10):
        c = ["#ffd23f", "#ff7b1c", "#4fd1ff", "#ff4f7b", "#c86bff"][i % 5]
        bf = empty("mariposa")
        _butterfly_into(bf, c)
        cx, cy = ((-6, 9), (8, 10), (84, 0), (80, -2), (88, -1), (-2, 2), (30, 8), (44, 8), (66, -3), (82, -4))[i]
        f = 1
        while f < end_frame:
            key(bf, "location", f, (cx + R.uniform(-1.5, 1.5), cy + R.uniform(-1.2, 1.2), R.uniform(0.8, 2.4)), interp="BEZIER")
            f += R.randint(25, 45)

    # matas de pasto: en la selva, las orillas del río y el borde de la arena
    tuft = proto("tuft", _tuft)
    for i in range(420):
        if i < 260:
            x, y = R.uniform(74, 104), R.uniform(-22, 30)
            if abs(x - 84) < 2.2 and abs(y - 8) < 2.2:
                continue
        elif i < 360:
            x, y = 70 + (-1 if i % 2 else 1) * R.uniform(4.3, 6.5), R.uniform(-30, 40)
        else:
            x, y = R.uniform(-20, 60), R.uniform(-30, -8)
        inst(tuft, (x, y, 0), R.uniform(0, 6.28), R.uniform(0.7, 1.3))
    for i in range(60):
        sphere("piedrita", R.uniform(0.05, 0.12), (R.uniform(4, 27), R.uniform(-2.6, 2.6), 0.02), ["#c9b79a", "#a89a86", "#e2d6c0"][i % 3],
               scale=(1, 0.8, 0.5), seg=6, rough=0.9)

    W["ceiba"], W["nest"] = ceiba_pretty((84, 8, 0))
    W["crate"] = box("caja_mangos", (1.3, 1.3, 0.8), (45.6, -0.1, 0.4), L.wood("#b27440", "#7e4c27"), bevel=0.04)
    W["mangoes"] = [sphere(f"cm{i}", 0.2, (45.3 + (i % 3) * 0.3, -0.3 + (i // 3) * 0.5, 0.98), "#ffa21f", scale=(1, 1, 0.85), rough=0.35) for i in range(6)]
    if POST:
        L.post(0.3)
    return W


def _butterfly_into(root, c):
    for sx in (-1, 1):
        w = empty("ala", (0, 0, 0), root)
        box("w", (0.16, 0.18, 0.01), (0.09 * sx, 0, 0), c, w, emit=0.25)
        f, s = 1, 1
        while f < ANIM_END:
            key(w, "rotation_euler", f, 0.9 * s * sx, index=1, interp="LINEAR")
            s, f = -s, f + 3
    box("cuerpo", (0.03, 0.15, 0.03), (0, 0, 0), "#222222", root)


def ceiba_pretty(loc):
    """La Abuela Ceiba con corteza, raíces tabulares, copa con flores rosadas, lianas, cara amable y nido."""
    r = empty("ceiba", loc)
    cyl("tronco", 1.6, 10.5, (0, 0, 5.25), L.bark("#9a7550", "#6a4b30"), r, verts=16, smooth=True)
    for k in range(6):
        a = k * 2 * math.pi / 6 + 0.3
        box("raiz", (0.6, 2.8, 1.6), (math.sin(a) * 1.9, -math.cos(a) * 1.9, 0.7), L.bark("#8c6a48", "#5e432c"), r, rot=(0, 0, a), bevel=0.25)
    face = empty("cara", (0, -1.62, 4.0), r)
    for sx in (-1, 1):
        e = cyl("ojo", 0.2, 0.06, (0.55 * sx, 0, 0.35), "#3b2614", face, rot=(math.pi / 2, 0, 0), verts=16)
        e.scale = (1.3, 0.55, 1)
        cyl("mejilla", 0.22, 0.03, (0.85 * sx, -0.02, -0.05), "#d88a6a", face, rot=(math.pi / 2, 0, 0), verts=16)
    sm = empty("sonrisa", (0, -0.02, -0.25), face)
    from isla_lib import dmouth
    dmouth("boca", 0.42, 0.25, sm, (0, 0, 0), color="#3b2614")
    greens = [("#4cbc46", "#2f8f2e"), ("#5fc94a", "#3aa245"), ("#3aa245", "#2a7d2a")]
    rr = random.Random(3)
    for k in range(16):
        a = rr.uniform(0, 2 * math.pi)
        d = rr.uniform(0.5, 6.0)
        sphere("copa", rr.uniform(2.4, 3.6), (math.sin(a) * d, -math.cos(a) * d * 0.7 + 0.8, 11 + rr.uniform(-0.8, 2.0)),
               L.leaf(*greens[k % 3]), r, scale=(1, 1, 0.65), seg=16)
    for k in range(40):
        a = rr.uniform(0, 2 * math.pi)
        d = rr.uniform(2.5, 7.0)
        sphere("flor_ceiba", 0.22, (math.sin(a) * d, -math.cos(a) * d * 0.7 + 0.8, rr.uniform(10, 13.5)), "#ff8fc0", r, seg=8, emit=0.2)
    for k in range(9):
        a = rr.uniform(0, 2 * math.pi)
        d = rr.uniform(2, 5)
        h = rr.uniform(2.5, 4.5)
        cyl("liana", 0.05, h, (math.sin(a) * d, -math.cos(a) * d * 0.7 - 0.5, 9.0 - h / 2), "#3f8f2e", r, verts=6)
    box("rama", (0.55, 4.4, 0.55), (0, -3.0, 8.6), L.bark("#9a7550", "#6a4b30"), r, rot=(0.25, 0, 0), bevel=0.08)
    nest = empty("nido", (0, -4.6, 9.3), r)
    torus("nido_aro", 0.78, 0.3, (0, 0, 0), L.wood("#a07a45", "#6e5130", 8), nest, major=20, minor=8)
    cyl("nido_fondo", 0.72, 0.2, (0, 0, -0.15), L.wood("#8a6738", "#5e4425", 8), nest, verts=16)
    for k in range(12):
        a = k * 0.52
        box("ramita", (0.05, 0.6, 0.05), (math.cos(a) * 0.85, math.sin(a) * 0.85, 0.1), "#7a5a30", nest, rot=(0.3, 0.4, a))
    return r, nest
