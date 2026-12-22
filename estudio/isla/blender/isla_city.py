"""Kit de escenarios de ciudad para JCMR Tales: calles, edificios, interiores y la Bodega de lo Perdido.

Todo con código y materiales procedurales. Los objetos repetidos (ventanas, medias, peluches) son copias enlazadas
del mismo mesh para que la escena siga siendo liviana de renderizar."""
import bpy, math, random
from mathutils import Vector
from isla_lib import box, cyl, sphere, torus, empty, link, rgb, mat, scene
import isla_look as L


def _nz(*a):
    return L._noise(*a).outputs["Fac"]

FONT = None


def font():
    global FONT
    if FONT is None:
        try:
            FONT = bpy.data.fonts.load("C:/Windows/Fonts/ARLRDBD.TTF")
        except Exception:
            FONT = bpy.data.fonts.get("Bfont") or None
    return FONT


def text(name, s, loc, size, color, parent=None, rot=(math.pi / 2, 0, 0), emit=0.0, align="CENTER", depth=0.02):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = s
    cu.size = size
    cu.extrude = depth
    cu.align_x = align
    cu.align_y = "CENTER"
    if font():
        cu.font = font()
    o = link(bpy.data.objects.new(name, cu))
    o.data.materials.append(mat(color, 0.4, emit))
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


def _joined(name, parts):
    """Une varias piezas en un solo objeto (para copiarlo enlazado)."""
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        for md in list(p.modifiers):
            bpy.context.view_layer.objects.active = p
            bpy.ops.object.modifier_apply(modifier=md.name)
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    o.location = (0, 0, -200)
    return o


def inst(src, name, loc, rot=(0, 0, 0), scale=(1, 1, 1), parent=None):
    """Copia enlazada (comparte mesh y material)."""
    o = src.copy()
    o.name = name
    link(o)
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    o.scale = scale
    return o


def area_light(name, loc, size, energy, color="#fff1d6", rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.size = size
    ld.energy = energy
    ld.color = rgb(color)
    o = link(bpy.data.objects.new(name, ld))
    o.location = loc
    o.rotation_euler = rot
    return o


def point_light(name, loc, energy, color="#ffd59a", radius=0.2):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = energy
    ld.color = rgb(color)
    ld.shadow_soft_size = radius
    o = link(bpy.data.objects.new(name, ld))
    o.location = loc
    return o


# ---------------------------------------------------------------- materiales
@L.cached
def asphalt():
    m, nt, b = L._new("asfalto")
    v = L._coord(nt, 1.0)
    n = _nz(nt, v, 6.0, 6, 0.6)
    col = L._ramp(nt, n, [(0.35, "#2b2d31"), (0.65, "#3d4046")])
    nt.links.new(col, b.inputs["Base Color"])
    L._bump(nt, b, n, 0.25, 0.02)
    L._set(b, 0.85, 0.3)
    m.diffuse_color = (*rgb("#34363b"), 1)
    return m


@L.cached
def concrete(c="#c9c6bf"):
    m, nt, b = L._new("concreto")
    v = L._coord(nt, 1.0)
    n = _nz(nt, v, 3.0, 5, 0.55)
    col = L._ramp(nt, n, [(0.3, c), (0.7, "#b4b0a8")])
    nt.links.new(col, b.inputs["Base Color"])
    L._set(b, 0.8, 0.35)
    m.diffuse_color = (*rgb(c), 1)
    return m


def _grid(nt, vec, sx, sz):
    """máscara de cuadrícula: devuelve (fx, fz) = fracciones dentro de cada celda."""
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs[0])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(sep.outputs["X"], add.inputs[0])
    nt.links.new(sep.outputs["Y"], add.inputs[1])
    out = []
    for src, s in ((add.outputs[0], sx), (sep.outputs["Z"], sz)):
        mu = nt.nodes.new("ShaderNodeMath")
        mu.operation = "DIVIDE"
        mu.inputs[1].default_value = s
        nt.links.new(src, mu.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath")
        fr.operation = "FRACT"
        nt.links.new(mu.outputs[0], fr.inputs[0])
        out.append(fr.outputs[0])
    return out


def _band(nt, x, a, b_):
    g = nt.nodes.new("ShaderNodeMath")
    g.operation = "GREATER_THAN"
    g.inputs[1].default_value = a
    nt.links.new(x, g.inputs[0])
    l_ = nt.nodes.new("ShaderNodeMath")
    l_.operation = "LESS_THAN"
    l_.inputs[1].default_value = b_
    nt.links.new(x, l_.inputs[0])
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = "MULTIPLY"
    nt.links.new(g.outputs[0], m.inputs[0])
    nt.links.new(l_.outputs[0], m.inputs[1])
    return m.outputs[0]


@L.cached
def tower_facade(wall="#d9cbb5", glass="#7fb6e6", frame="#f4f1ea", lit=0.0, cell=(2.0, 3.0)):
    """Fachada con cuadrícula de ventanas (para edificios lejanos y pisos altos). lit>0 = ventanas encendidas de noche."""
    m, nt, b = L._new("fachada")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    fx, fz = _grid(nt, tc.outputs["Object"], *cell)
    win = nt.nodes.new("ShaderNodeMath")
    win.operation = "MULTIPLY"
    nt.links.new(_band(nt, fx, 0.18, 0.82), win.inputs[0])
    nt.links.new(_band(nt, fz, 0.22, 0.82), win.inputs[1])
    frm = nt.nodes.new("ShaderNodeMath")
    frm.operation = "MULTIPLY"
    nt.links.new(_band(nt, fx, 0.13, 0.87), frm.inputs[0])
    nt.links.new(_band(nt, fz, 0.17, 0.87), frm.inputs[1])
    n = _nz(nt, tc.outputs["Object"], 0.35, 1, 0.5)
    gcol = L._ramp(nt, n, [(0.3, glass), (0.7, "#cfe6ff")])
    mix1 = nt.nodes.new("ShaderNodeMix")
    mix1.data_type = "RGBA"
    mix1.inputs[6].default_value = (*rgb(wall), 1)
    mix1.inputs[7].default_value = (*rgb(frame), 1)
    nt.links.new(frm.outputs[0], mix1.inputs[0])
    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    nt.links.new(win.outputs[0], mix2.inputs[0])
    nt.links.new(mix1.outputs[2], mix2.inputs[6])
    nt.links.new(gcol, mix2.inputs[7])
    nt.links.new(mix2.outputs[2], b.inputs["Base Color"])
    rough = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(win.outputs[0], rough.inputs[0])
    rough.inputs[3].default_value = 0.8
    rough.inputs[4].default_value = 0.08
    nt.links.new(rough.outputs[0], b.inputs["Roughness"])
    if lit:
        em = nt.nodes.new("ShaderNodeMath")
        em.operation = "MULTIPLY"
        n2 = _nz(nt, tc.outputs["Object"], 1.3, 0, 0.5)
        th = nt.nodes.new("ShaderNodeMath")
        th.operation = "GREATER_THAN"
        th.inputs[1].default_value = 0.52
        nt.links.new(n2, th.inputs[0])
        nt.links.new(win.outputs[0], em.inputs[0])
        nt.links.new(th.outputs[0], em.inputs[1])
        b.inputs["Emission Color"].default_value = (*rgb("#ffd08a"), 1)
        sc_ = nt.nodes.new("ShaderNodeMath")
        sc_.operation = "MULTIPLY"
        sc_.inputs[1].default_value = lit
        nt.links.new(em.outputs[0], sc_.inputs[0])
        nt.links.new(sc_.outputs[0], b.inputs["Emission Strength"])
    m.diffuse_color = (*rgb(wall), 1)
    return m


@L.cached
def brick(c1="#b5553c", c2="#8f3f2c", mortar="#d8cfc2"):
    m, nt, b = L._new("ladrillo")
    v = L._coord(nt, 1.0)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 3.2
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Color1"].default_value = (*rgb(c1), 1)
    br.inputs["Color2"].default_value = (*rgb(c2), 1)
    br.inputs["Mortar"].default_value = (*rgb(mortar), 1)
    nt.links.new(v, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    L._bump(nt, b, br.outputs["Fac"], 0.35, 0.02)
    L._set(b, 0.85, 0.3)
    m.diffuse_color = (*rgb(c1), 1)
    return m


@L.cached
def floor_tiles(c1="#efe8dc", c2="#2f3b52", scale=1.0):
    return L.checker(c1, c2, 4.0 * scale, 0.55)


@L.cached
def metal(c="#c3c8cf", rough=0.28):
    m, nt, b = L._new("metal")
    v = L._coord(nt, 1.0, (1, 1, 40))
    n = _nz(nt, v, 4.0, 3, 0.5)
    col = L._ramp(nt, n, [(0.3, c), (0.7, "#e6e9ee")])
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.85
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb(c), 1)
    return m


def glow(c, s=3.0):
    return mat(c, 0.4, s)


# ---------------------------------------------------------------- utilería de calle
def tree(name, loc, h=3.2, s=1.0, seed=0):
    rr = random.Random(seed)
    g = empty(name, loc)
    box(name + "_tronco", (0.32 * s, 0.32 * s, h), (0, 0, h / 2), L.bark(), g, bevel=0.04)
    lv = L.leaf(["#4cb84a", "#3fa848", "#5cc65a"][seed % 3], "#2b8a2a")
    for k in range(5):
        sz = rr.uniform(1.2, 1.7) * s
        box(name + "_hojas", (sz, sz, sz * 0.85), (rr.uniform(-0.5, 0.5) * s, rr.uniform(-0.5, 0.5) * s, h + rr.uniform(-0.1, 1.0) * s),
            lv, g, bevel=0.12 * s, rot=(0, 0, rr.uniform(0, 1)))
    return g


def street_lamp(name, loc, yaw=0.0, on=0.0):
    g = empty(name, loc)
    g.rotation_euler = (0, 0, yaw)
    m = mat("#2c3036", 0.4, metal=0.6)
    cyl(name + "_poste", 0.08, 5.0, (0, 0, 2.5), m, g, verts=12)
    box(name + "_brazo", (0.1, 1.2, 0.1), (0, -0.55, 4.95), m, g)
    box(name + "_lampara", (0.45, 0.6, 0.18), (0, -1.1, 4.85), m, g, bevel=0.04)
    box(name + "_luz", (0.36, 0.5, 0.04), (0, -1.1, 4.75), glow("#ffe2a8", 6.0 if on else 0.6), g)
    if on:
        point_light(name + "_pl", (loc[0], loc[1] - 1.1, loc[2] + 4.5), 220 * on, "#ffcf8a", 0.3)
    return g


def bench(name, loc, yaw=0.0):
    g = empty(name, loc)
    g.rotation_euler = (0, 0, yaw)
    w = L.wood("#b5793f", "#8a5a2c", 3.0)
    m = mat("#2c3036", 0.4, metal=0.6)
    for k in range(3):
        box(name + "_tabla", (1.8, 0.14, 0.06), (0, -0.2 + k * 0.17, 0.48), w, g, bevel=0.015)
    for k in range(2):
        box(name + "_resp", (1.8, 0.05, 0.13), (0, 0.24, 0.68 + k * 0.17), w, g, bevel=0.015)
    for sx in (-1, 1):
        box(name + "_pata", (0.07, 0.5, 0.48), (0.8 * sx, 0, 0.24), m, g)
    return g


def hydrant(name, loc):
    g = empty(name, loc)
    r = mat("#d63a2f", 0.35)
    cyl(name + "_c", 0.14, 0.6, (0, 0, 0.3), r, g, verts=16, smooth=True)
    sphere(name + "_t", 0.15, (0, 0, 0.6), r, g, seg=12)
    cyl(name + "_s", 0.06, 0.42, (0, 0, 0.42), r, g, rot=(0, math.pi / 2, 0), verts=10)
    return g


def trash_can(name, loc):
    g = empty(name, loc)
    cyl(name + "_c", 0.28, 0.8, (0, 0, 0.4), mat("#2f7d4a", 0.4), g, verts=16, smooth=True)
    cyl(name + "_t", 0.3, 0.06, (0, 0, 0.82), mat("#245f39", 0.4), g, verts=16)
    return g


def car(name, loc, yaw=0.0, color="#e8322e", seed=0):
    g = empty(name, loc)
    g.rotation_euler = (0, 0, yaw)
    body = L.plastic(color, 0.22)
    glass_m = mat("#9ac7e8", 0.05, metal=0.2)
    box(name + "_chasis", (1.9, 4.2, 0.7), (0, 0, 0.65), body, g, bevel=0.12)
    box(name + "_cabina", (1.7, 2.2, 0.7), (0, 0.2, 1.3), body, g, bevel=0.12)
    box(name + "_vidrio", (1.72, 2.0, 0.5), (0, 0.2, 1.32), glass_m, g, bevel=0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(name + "_rueda", 0.38, 0.3, (0.88 * sx, 1.35 * sy, 0.38), mat("#1e1e1e", 0.7), g, rot=(0, math.pi / 2, 0), verts=20, smooth=True)
            cyl(name + "_rin", 0.2, 0.32, (0.88 * sx, 1.35 * sy, 0.38), mat("#c3c8cf", 0.3, metal=0.8), g, rot=(0, math.pi / 2, 0), verts=12)
        box(name + "_faro", (0.4, 0.05, 0.18), (0.6 * sx, -2.1, 0.75), glow("#fff6d8", 1.5), g)
        box(name + "_stop", (0.35, 0.05, 0.15), (0.6 * sx, 2.1, 0.8), glow("#ff3030", 1.0), g)
    return g


def traffic_light(name, loc, yaw=0.0):
    g = empty(name, loc)
    g.rotation_euler = (0, 0, yaw)
    m = mat("#2c3036", 0.4, metal=0.6)
    cyl(name + "_poste", 0.07, 3.4, (0, 0, 1.7), m, g)
    box(name + "_caja", (0.36, 0.3, 1.0), (0, -0.1, 3.6), mat("#ffcf33", 0.4), g, bevel=0.04)
    for k, c in enumerate(("#ff3b30", "#ffcc00", "#34c759")):
        cyl(name + "_luz", 0.11, 0.06, (0, -0.26, 3.9 - k * 0.3), glow(c, 4.0 if k == 2 else 0.3), g, rot=(math.pi / 2, 0, 0), verts=16)
    return g


def street(name, origin, length=80, width=8.0, side=4.5):
    """Calle de dos carriles a lo largo de Y con andenes, bordillos, líneas y cebra."""
    ox, oy, oz = origin
    g = empty(name, origin)
    box(name + "_asfalto", (width, length, 0.1), (0, 0, -0.05), asphalt(), g)
    for k in range(int(length / 4)):
        box(name + "_linea", (0.15, 2.0, 0.012), (0, -length / 2 + 2 + k * 4, 0.005), mat("#f6d23c", 0.5), g)
    for sx in (-1, 1):
        box(name + "_borde", (0.3, length, 0.22), (sx * (width / 2 + 0.15), 0, 0.06), concrete("#d8d4cc"), g, bevel=0.03)
        box(name + "_anden", (side, length, 0.18), (sx * (width / 2 + 0.3 + side / 2), 0, 0.04), L.tiles(), g)
        box(name + "_lineab", (0.12, length, 0.012), (sx * (width / 2 - 0.4), 0, 0.005), mat("#f4f4f4", 0.5), g)
    for k in range(8):  # cebra
        box(name + "_cebra", (0.55, 2.6, 0.013), (-width / 2 + 0.6 + k * 1.0, -length / 2 + 6, 0.006), mat("#f4f4f4", 0.5), g)
    return g


# ---------------------------------------------------------------- edificios
def apartment_building(name, loc, floors=14, w=14.0, d=10.0, wall="#e8d9bd", accent="#b5553c", detailed_floors=4, yaw=0.0, lit=0.0):
    """Edificio de apartamentos: primer piso con portería de vidrio y toldo, pisos bajos con ventanas 3D,
    balcones, materas y aires acondicionados; pisos altos con fachada procedural."""
    g = empty(name, loc)
    g.rotation_euler = (0, 0, yaw)
    fh = 3.0
    H = floors * fh
    # pisos altos
    hb = H - (1 + detailed_floors) * fh
    box(name + "_alto", (w, d, hb), (0, 0, H - hb / 2), tower_facade(wall, "#86b8e0", "#f7f2e8", lit), g)
    box(name + "_cornisa", (w + 0.5, d + 0.5, 0.5), (0, 0, H + 0.25), concrete("#cfc6b5"), g, bevel=0.05)
    box(name + "_tanque", (3, 3, 2), (w / 4, d / 5, H + 1.5), concrete("#a9a49a"), g, bevel=0.1)
    # pisos bajos detallados (muro de ladrillo + ventanas reales)
    zlow = fh * (1 + detailed_floors)
    box(name + "_bajo", (w, d, zlow - fh), (0, 0, fh + (zlow - fh) / 2), brick(accent, "#8f3f2c"), g)
    frame_m = mat("#f4f1ea", 0.45)
    glass_m = mat("#9cc7ea", 0.06, 0.6 if lit else 0.0)
    win_src = box(name + "_vsrc", (1.6, 0.12, 1.7), (0, 0, -100), glass_m, None)
    frm_src = box(name + "_msrc", (1.85, 0.2, 1.95), (0, 0, -100), frame_m, None, bevel=0.02)
    sill_src = box(name + "_asrc", (2.1, 0.4, 0.12), (0, 0, -100), concrete("#d8d4cc"), None)
    ac_src = box(name + "_acsrc", (0.8, 0.5, 0.55), (0, 0, -100), mat("#e6e6e6", 0.5), None, bevel=0.03)
    rr = random.Random(len(name))
    ncol = int(w // 3.2)
    for fl in range(1, 1 + detailed_floors):
        z = fl * fh + 1.5
        for c in range(ncol):
            x = -w / 2 + (c + 0.5) * w / ncol
            y = -d / 2
            inst(frm_src, name + "_marco", (x, y - 0.02, z), parent=g)
            inst(win_src, name + "_vent", (x, y - 0.08, z), parent=g)
            inst(sill_src, name + "_alf", (x, y - 0.2, z - 1.0), parent=g)
            if rr.random() < 0.35:
                inst(ac_src, name + "_ac", (x + 0.5, y - 0.35, z - 0.65), parent=g)
            if fl % 2 == 0 and c % 2 == 1:  # balcón con baranda y matera
                box(name + "_balcon", (2.6, 1.1, 0.15), (x, y - 0.55, z - 1.1), concrete("#d8d4cc"), g)
                for k in range(7):
                    box(name + "_baranda", (0.05, 0.05, 0.9), (x - 1.2 + k * 0.4, y - 1.05, z - 0.6), mat("#2c3036", 0.4), g)
                box(name + "_pasam", (2.6, 0.08, 0.08), (x, y - 1.05, z - 0.15), mat("#2c3036", 0.4), g)
                box(name + "_matera", (0.6, 0.3, 0.3), (x + 0.8, y - 0.8, z - 0.88), mat("#c46a3a", 0.6), g, bevel=0.03)
                sphere(name + "_planta", 0.32, (x + 0.8, y - 0.8, z - 0.55), L.leaf(), g, seg=10)
    for o in (win_src, frm_src, sill_src, ac_src):
        bpy.data.objects.remove(o)
    # primer piso: portería de vidrio + toldo + letrero
    box(name + "_base", (w, d, fh), (0, 0.15, fh / 2), concrete("#cfc6b5"), g)
    box(name + "_vitrina", (w * 0.5, 0.1, 2.4), (0, -d / 2 - 0.02, 1.3), mat("#bfe0f5", 0.05, 0.3), g)
    for k in range(5):
        box(name + "_mullion", (0.1, 0.16, 2.5), (-w * 0.25 + k * w * 0.125, -d / 2 - 0.05, 1.3), mat("#2c3036", 0.4, metal=0.6), g)
    box(name + "_toldo", (w * 0.56, 1.6, 0.18), (0, -d / 2 - 0.8, 2.85), L.stripes(accent, "#f4f1ea", 4.0, "X"), g, bevel=0.03)
    text(name + "_letrero", "EDIFICIO LAS ACACIAS", (0, -d / 2 - 1.62, 2.86), 0.32, "#ffffff", g)
    box(name + "_escalon", (w * 0.4, 1.2, 0.18), (0, -d / 2 - 0.6, 0.09), concrete("#d8d4cc"), g)
    for sx in (-1, 1):
        box(name + "_matera_p", (0.8, 0.8, 0.6), (sx * w * 0.32, -d / 2 - 0.6, 0.3), mat("#c46a3a", 0.6), g, bevel=0.04)
        sphere(name + "_arbusto", 0.6, (sx * w * 0.32, -d / 2 - 0.6, 0.95), L.leaf(), g, seg=12)
    return g


def skyline(name, center, radius=70, n=16, seed=3, lit=0.0):
    """Edificios de fondo alrededor (fachada procedural, varias alturas y colores)."""
    rr = random.Random(seed)
    g = empty(name, center)
    walls = ["#e8d9bd", "#cfe0ea", "#f0e3d0", "#d6d0e8", "#e9d0c4", "#c8d6c2"]
    for k in range(n):
        a = rr.uniform(0, 2 * math.pi)
        r = radius * rr.uniform(0.85, 1.25)
        w, d, h = rr.uniform(8, 16), rr.uniform(8, 16), rr.uniform(20, 70)
        box(name + "_edif", (w, d, h), (r * math.cos(a), r * math.sin(a), h / 2),
            tower_facade(rr.choice(walls), "#86b8e0", "#f7f2e8", lit), g, rot=(0, 0, a))
    return g


# ---------------------------------------------------------------- interiores
def room(name, origin, size=(10, 8, 3.4), wall="#f1e6cf", floor=None, wainscot="#3b6e8f", open_side="-Y"):
    """Caja de cuarto sin la pared del lado de cámara."""
    g = empty(name, origin)
    W_, D_, H_ = size
    box(name + "_piso", (W_, D_, 0.1), (0, 0, -0.05), floor or floor_tiles(), g)
    box(name + "_techo", (W_, D_, 0.1), (0, 0, H_ + 0.05), mat("#f7f4ee", 0.8), g)
    walls = {"+Y": ((W_, 0.2, H_), (0, D_ / 2, H_ / 2)), "-Y": ((W_, 0.2, H_), (0, -D_ / 2, H_ / 2)),
             "+X": ((0.2, D_, H_), (W_ / 2, 0, H_ / 2)), "-X": ((0.2, D_, H_), (-W_ / 2, 0, H_ / 2))}
    for k, (sz, lc) in walls.items():
        if k == open_side:
            continue
        box(name + "_pared" + k, sz, lc, L.stucco(wall), g)
        # zócalo de madera / color
        zs = (sz[0] if sz[0] > 1 else 0.24, sz[1] if sz[1] > 1 else 0.24, 1.0)
        zl = (lc[0] - (0.03 if k == "+X" else -0.03 if k == "-X" else 0), lc[1] - (0.03 if k == "+Y" else -0.03 if k == "-Y" else 0), 0.5)
        box(name + "_zocalo" + k, zs, zl, mat(wainscot, 0.5), g)
        box(name + "_moldura" + k, (zs[0], zs[1] + 0.02, 0.08), (zl[0], zl[1], 1.02), mat("#f7f4ee", 0.5), g)
    for k in range(2):  # lámparas de techo
        box(name + "_lamp", (1.6, 0.5, 0.06), (-W_ / 4 + k * W_ / 2, 0, H_ - 0.03), glow("#fff6e0", 5.0), g)
        area_light(name + "_luz", (origin[0] - W_ / 4 + k * W_ / 2, origin[1], origin[2] + H_ - 0.15), 2.0, 130)
    return g


def elevator_doors(name, loc, parent=None, label="13½"):
    """Puertas de ascensor metálicas con marco, indicador de piso y panel de botones al lado."""
    g = empty(name, loc)
    g.parent = parent
    box(name + "_marco", (2.4, 0.3, 2.9), (0, 0, 1.45), metal("#8d939c", 0.35), g)
    for sx in (-1, 1):
        box(name + "_hoja", (0.95, 0.06, 2.4), (0.48 * sx, -0.17, 1.2), metal("#d4d8de", 0.18), g)
    box(name + "_indicador", (0.9, 0.06, 0.32), (0, -0.17, 2.68), mat("#111111", 0.3), g)
    text(name + "_piso", "13", (0, -0.21, 2.68), 0.2, "#ff5a36", g, emit=4.0)
    pan = box(name + "_panel", (0.34, 0.05, 0.7), (1.45, -0.03, 1.35), metal("#b9bec6", 0.3), g)
    for k, lab in enumerate(("▲", "▼")):
        cyl(name + "_btn", 0.06, 0.03, (1.45, -0.07, 1.5 - k * 0.3), glow("#fff3c4", 2.5 if k == 0 else 0.2), g, rot=(math.pi / 2, 0, 0), verts=16)
    return g


def button_panel(name, loc, parent=None, special="13½", glow_special=1.3):
    """Panel de botones del ascensor por dentro (con el botón especial)."""
    g = empty(name, loc)
    g.parent = parent
    box(name + "_placa", (0.42, 0.04, 0.98), (0, 0, 0), mat("#2b2f36", 0.35, metal=0.5), g, bevel=0.02)
    labels = ["15", "14", special, "13", "12", "11", "10", "9", "8", "7", "6", "5", "4", "3", "2", "1"]
    for i, lab in enumerate(labels):
        col, row = i % 2, i // 2
        x, z = -0.1 + col * 0.2, 0.4 - row * 0.11
        sp = lab == special
        cyl(name + "_b", 0.042, 0.025, (x, -0.03, z), metal("#e8eaee", 0.2), g, rot=(math.pi / 2, 0, 0), verts=20)
        if sp:  # el botón especial: aro de luz alrededor y número oscuro bien legible
            aro = torus(name + "_aro", 0.046, 0.007, (x, -0.044, z), "#ffb52e", g, rot=(math.pi / 2, 0, 0), major=24, minor=6)
            aro.material_slots[0].material = glow("#ffb52e", 3.0 * glow_special)
        text(name + "_t", lab, (x, -0.046, z), 0.03 if sp else 0.036, "#3a1500" if sp else "#333333", g, depth=0.003)
    if glow_special:
        pl = point_light(name + "_brillo", (0, 0, 0), 0.8 * glow_special, "#ffb52e", 0.05)
        pl.parent = g
        pl.location = (-0.1, -0.12, 0.4 - 0.11)
    return g


def elevator_interior(name, origin):
    g = empty(name, origin)
    W_, D_, H_ = 2.2, 2.0, 2.7
    box(name + "_piso", (W_, D_, 0.08), (0, 0, -0.04), L.checker("#3a3f47", "#2c3036", 6.0, 0.4), g)
    box(name + "_techo", (W_, D_, 0.08), (0, 0, H_), metal("#b9bec6", 0.3), g)
    box(name + "_panel_luz", (1.6, 1.2, 0.03), (0, 0, H_ - 0.05), glow("#fff3d6", 2.2), g)
    area_light(name + "_luz", (origin[0], origin[1], origin[2] + H_ - 0.2), 1.4, 45, "#fff1d6")
    box(name + "_fondo", (W_, 0.08, H_), (0, D_ / 2, H_ / 2), metal("#cfd3da", 0.22), g)
    box(name + "_espejo", (1.4, 0.03, 1.4), (0, D_ / 2 - 0.06, 1.45), mat("#dfe9f2", 0.02, metal=1.0), g)
    for sx in (-1, 1):
        box(name + "_lado", (0.08, D_, H_), (sx * W_ / 2, 0, H_ / 2), metal("#cfd3da", 0.22), g)
    box(name + "_pasam", (W_ * 0.8, 0.05, 0.05), (0, D_ / 2 - 0.12, 0.95), metal("#e6c66b", 0.2), g)
    bp = button_panel(name + "_botones", (W_ / 2 - 0.06, -0.55, 1.3), g)
    bp.rotation_euler = (0, 0, -math.pi / 2)
    return g


def lobby(name, origin):
    """Portería del edificio: piso de baldosa, buzones, escritorio del portero con lámpara y radio, matas y ascensor."""
    g = room(name, origin, (12, 9, 3.6), wall="#ecd3a8", floor=floor_tiles("#f3ead9", "#7a3b2e"), wainscot="#6b4126")
    ox, oy, oz = origin
    elevator_doors(name + "_asc", (2.5, 4.35, 0), g)
    # buzones
    bz = empty(name + "_buzones", (-4.5, 4.35, 1.0), g)
    for r in range(4):
        for c in range(6):
            box(name + "_buzon", (0.36, 0.1, 0.28), (-1.0 + c * 0.4, -0.06, r * 0.32), metal("#c7a65a", 0.3), bz)
            box(name + "_ranura", (0.2, 0.02, 0.03), (-1.0 + c * 0.4, -0.12, r * 0.32 + 0.06), mat("#2c2c2c", 0.5), bz)
    # escritorio del portero
    w = L.wood("#7a4b2a", "#5a3418", 3.0)
    box(name + "_escritorio", (2.6, 0.9, 1.1), (-2.5, -0.8, 0.55), w, g, bevel=0.03)
    box(name + "_cubierta", (2.8, 1.0, 0.07), (-2.5, -0.8, 1.13), mat("#2b2b2b", 0.3), g, bevel=0.02)
    cyl(name + "_lamp_base", 0.12, 0.05, (-3.4, -0.7, 1.19), mat("#2e7d5a", 0.3), g, verts=16)
    cyl(name + "_lamp_brazo", 0.025, 0.45, (-3.4, -0.7, 1.42), mat("#2e7d5a", 0.3), g)
    box(name + "_lamp_pantalla", (0.4, 0.22, 0.14), (-3.3, -0.75, 1.65), mat("#2e7d5a", 0.3), g, bevel=0.04)
    point_light(name + "_lamp_luz", (ox - 3.3, oy - 0.75, oz + 1.5), 40, "#ffd59a", 0.1)
    box(name + "_radio", (0.5, 0.2, 0.28), (-1.9, -0.7, 1.3), mat("#a8452f", 0.4), g, bevel=0.04)
    cyl(name + "_parlante", 0.08, 0.02, (-2.0, -0.81, 1.3), mat("#222222", 0.6), g, rot=(math.pi / 2, 0, 0), verts=16)
    box(name + "_libreta", (0.4, 0.3, 0.03), (-2.6, -0.85, 1.18), mat("#f7f1dc", 0.7), g)
    box(name + "_silla", (0.6, 0.6, 0.5), (-2.5, 0.2, 0.5), mat("#2b2b2b", 0.5), g, bevel=0.05)
    # matas, cuadro, tapete
    for x in (-5.4, 5.4):
        box(name + "_mat_p", (0.6, 0.6, 0.7), (x, 3.9, 0.35), mat("#c46a3a", 0.6), g, bevel=0.05)
        for k in range(3):
            sphere(name + "_mata", 0.45 - k * 0.08, (x, 3.9, 1.0 + k * 0.35), L.leaf(), g, seg=10)
    box(name + "_cuadro", (1.6, 0.05, 1.0), (5.9, 0.5, 2.1), mat("#c7a65a", 0.4), g, rot=(0, 0, math.pi / 2))
    box(name + "_lienzo", (1.4, 0.04, 0.8), (5.86, 0.5, 2.1), L.stripes("#86b8e0", "#f6d23c", 3.0, "Z"), g, rot=(0, 0, math.pi / 2))
    box(name + "_tapete", (3.0, 4.0, 0.02), (2.5, 1.5, 0.01), L.stripes("#8c2f39", "#b8483e", 6.0, "Y"), g)
    return g


# ---------------------------------------------------------------- la Bodega de lo Perdido
def lost_warehouse(name, origin, seed=11):
    """Bodega gigante con montañas de cosas perdidas, estanterías infinitas, reloj gigante y luz cálida de catedral."""
    rr = random.Random(seed)
    g = empty(name, origin)
    ox, oy, oz = origin
    L_, Wd, H_ = 90, 50, 26
    box(name + "_piso", (Wd, L_, 0.2), (0, L_ / 2 - 6, -0.1), concrete("#bfb3a0"), g)
    box(name + "_techo", (Wd, L_, 0.4), (0, L_ / 2 - 6, H_ + 0.35), mat("#5a4a3c", 0.8), g)
    for sx in (-1, 1):
        box(name + "_muro", (0.5, L_, H_), (sx * Wd / 2, L_ / 2 - 6, H_ / 2), brick("#9b5b44", "#7d4634", "#c9bba8"), g)
    box(name + "_fondo", (Wd, 0.5, H_), (0, L_ - 6, H_ / 2), brick("#9b5b44", "#7d4634", "#c9bba8"), g)
    # cerchas del techo y claraboyas con rayos de luz
    for k in range(9):
        y = k * 10
        box(name + "_cercha", (Wd, 0.4, 0.6), (0, y, H_ - 0.3), mat("#3a3f47", 0.5, metal=0.5), g)
        box(name + "_clarab", (8, 3, 0.1), (0, y + 5, H_), glow("#fff1cf", 6.0), g)
    sun = bpy.data.lights.new(name + "_rayos", "SPOT")
    sun.energy = 90000
    sun.spot_size = math.radians(70)
    sun.color = rgb("#ffe2b0")
    so = link(bpy.data.objects.new(name + "_rayos", sun))
    so.location = (ox, oy + 20, oz + H_ - 1)
    so.rotation_euler = (math.radians(25), 0, 0)
    area_light(name + "_amb", (ox, oy + 30, oz + H_ - 2), 40, 9000, "#ffe9c8")
    # estanterías con cajas a los lados
    cajas = ["#c9a46a", "#b58a52", "#d8b57c"]
    for sx in (-1, 1):
        for k in range(8):
            sy = 2 + k * 10
            sh = empty(name + "_estante", (sx * (Wd / 2 - 3), sy, 0), g)
            for lv in range(5):
                box(name + "_tabla", (3.2, 7.5, 0.12), (0, 0, 1 + lv * 2.6), mat("#3a6ea5", 0.5), sh)
                for c in range(5):
                    if rr.random() < 0.8:
                        s = rr.uniform(0.8, 1.3)
                        box(name + "_caja", (s * 1.4, s * 1.2, s), (rr.uniform(-0.4, 0.4), -3 + c * 1.5, 1 + lv * 2.6 + s / 2 + 0.06),
                            mat(rr.choice(cajas), 0.8), sh, bevel=0.03)
            for c in (-3.7, 3.7):
                box(name + "_paral", (3.2, 0.15, 13), (0, c, 6.5), mat("#e0782d", 0.5), sh)
    # piezas para las montañas (copias enlazadas)
    sock_cols = ["#e8322e", "#2f6fdc", "#ffd23f", "#2eae5a", "#c86bff", "#ff7eb6", "#ffffff", "#ff7b1c", "#4fd1ff"]
    srcs = []
    for c in sock_cols:  # medias: bota con pie
        m_ = L.stripes(c, "#ffffff", 7.0, "Z")
        s = _joined(name + "_media_src", [box("p", (0.28, 0.28, 0.75), (0, 0, 0.2), m_, None, bevel=0.07),
                                          box("p", (0.28, 0.45, 0.24), (0, -0.12, -0.12), m_, None, bevel=0.08)])
        srcs.append(("media", s))
    for c in ("#2b2b2b", "#4a4a4a", "#d0d0d0"):  # controles remotos
        srcs.append(("control", box(name + "_ctrl_src", (0.22, 0.6, 0.08), (0, 0, -200), mat(c, 0.4), None, bevel=0.03)))
    srcs.append(("llave", box(name + "_llave_src", (0.08, 0.35, 0.03), (0, 0, -200), mat("#d9b44a", 0.25, metal=0.9), None)))
    for c in ("#e8322e", "#2f6fdc", "#2eae5a", "#ffd23f"):  # sombrillas cerradas
        srcs.append(("sombrilla", cyl(name + "_somb_src", 0.12, 1.1, (0, 0, -200), mat(c, 0.4), None, verts=8)))
    for c in ("#b5793f", "#f4e1c1", "#ff9ec4", "#9fd8ff", "#ffe066", "#b5f0a0"):  # peluches (cuerpo)
        pm, dk = mat(c, 0.95), mat("#2b2b2b", 0.4)
        parts = [sphere("p", 0.42, (0, 0, 0), pm, None, seg=12), sphere("p", 0.3, (0, 0, 0.55), pm, None, seg=12),
                 sphere("p", 0.11, (-0.2, 0, 0.8), pm, None, seg=8), sphere("p", 0.11, (0.2, 0, 0.8), pm, None, seg=8),
                 sphere("p", 0.11, (0, -0.27, 0.5), mat("#f4e1c1", 0.9), None, seg=8),
                 sphere("p", 0.04, (-0.1, -0.27, 0.62), dk, None, seg=6), sphere("p", 0.04, (0.1, -0.27, 0.62), dk, None, seg=6)]
        srcs.append(("peluche", _joined(name + "_pel_src", parts)))

    def mountain(cx, cy, r, h, kinds, n):
        pool = [s for k, s in srcs if k in kinds]
        for i in range(n):
            a = rr.uniform(0, 2 * math.pi)
            d = r * math.sqrt(rr.random())
            z = h * (1 - (d / r) ** 1.6) * rr.uniform(0.85, 1.0)
            k = rr.uniform(1.5, 2.1)
            inst(rr.choice(pool), name + "_cosa", (cx + d * math.cos(a), cy + d * math.sin(a), max(0.1, z)),
                 rot=(rr.uniform(0, 3.1), rr.uniform(0, 3.1), rr.uniform(0, 3.1)), scale=(k, k, k), parent=g)
        # relleno sólido debajo para que no se vea hueca
        sphere(name + "_relleno", 1.0, (cx, cy, 0), mat("#d996b4" if "peluche" in kinds else "#7f8fc9", 0.95), g,
               scale=(r * 0.85, r * 0.85, h * 0.72), seg=16)

    mountain(-9, 14, 6.0, 5.0, ("media",), 520)
    mountain(10, 20, 5.0, 3.2, ("control", "llave"), 380)
    mountain(-7, 32, 4.0, 2.6, ("sombrilla",), 160)
    mountain(4, 40, 7.0, 9.0, ("peluche",), 420)  # la montaña de Coco
    mountain(16, 46, 5.0, 4.0, ("media", "control", "sombrilla"), 300)
    for _, s in srcs:
        bpy.data.objects.remove(s)
    # río de controles remotos en el piso
    ctrl = box(name + "_rio_src", (0.22, 0.6, 0.08), (0, 0, -200), mat("#2b2b2b", 0.4), None, bevel=0.03)
    for i in range(160):
        t = i / 160
        inst(ctrl, name + "_rio", (-2 + 6 * math.sin(t * 6), 4 + t * 44, 0.05), rot=(0, 0, rr.uniform(0, 3)), parent=g)
    bpy.data.objects.remove(ctrl)
    # reloj gigante en el muro del fondo
    clk = empty(name + "_reloj", (0, L_ - 6.4, 15), g)
    cyl(name + "_reloj_aro", 5.2, 0.5, (0, 0, 0), mat("#c7a65a", 0.3, metal=0.8), clk, rot=(math.pi / 2, 0, 0), verts=48)
    cyl(name + "_reloj_cara", 4.8, 0.55, (0, -0.02, 0), mat("#fdf6e3", 0.5, 0.6), clk, rot=(math.pi / 2, 0, 0), verts=48)
    num = text(name + "_reloj_num", "60", (0, -0.35, 0), 3.6, "#d63a2f", clk, emit=1.5, depth=0.1)
    # letrero
    box(name + "_letrero_f", (16, 0.3, 2.2), (0, L_ - 6.6, 22), mat("#2b2b2b", 0.4), g)
    text(name + "_letrero", "OBJETOS PERDIDOS", (0, L_ - 6.8, 22), 1.4, "#ffd23f", g, emit=2.0)
    return g, num


def coco(name, loc, parent=None):
    """Conejo de peluche con una oreja mocha."""
    g = empty(name, loc)
    g.parent = parent
    m = mat("#f4e1c1", 0.95)
    pink = mat("#ffb3c7", 0.9)
    sphere(name + "_cuerpo", 0.32, (0, 0, 0.32), m, g, scale=(1, 0.9, 1.05), seg=16)
    sphere(name + "_cabeza", 0.26, (0, -0.02, 0.78), m, g, seg=16)
    box(name + "_oreja", (0.12, 0.06, 0.5), (-0.1, 0, 1.18), m, g, bevel=0.05, rot=(0, -0.15, 0))
    box(name + "_oreja_in", (0.06, 0.02, 0.36), (-0.1, -0.035, 1.18), pink, g, rot=(0, -0.15, 0))
    box(name + "_mocha", (0.12, 0.06, 0.22), (0.11, 0, 1.03), m, g, bevel=0.05, rot=(0, 0.6, 0))
    for sx in (-1, 1):
        sphere(name + "_ojo", 0.035, (0.09 * sx, -0.25, 0.82), mat("#1a1a1a", 0.3), g, seg=8)
        sphere(name + "_pata", 0.1, (0.18 * sx, -0.22, 0.08), m, g, seg=10)
    sphere(name + "_nariz", 0.03, (0, -0.27, 0.74), pink, g, seg=8)
    box(name + "_bolsillo", (0.2, 0.02, 0.14), (0, -0.3, 0.32), mat("#ffd23f", 0.8), g, bevel=0.02)
    return g


# ---------------------------------------------------------------- utilería de casa (episodio 2)
def bed(name, loc, yaw=0.0, sheet="#7fb6e6", blanket="#ff9ec4", parent=None):
    g = empty(name, loc, parent)
    g.rotation_euler = (0, 0, yaw)
    w = L.wood("#b5793f", "#8a5a2c", 3.0)
    box(name + "_base", (1.2, 2.1, 0.4), (0, 0, 0.2), w, g, bevel=0.03)
    box(name + "_colchon", (1.1, 2.0, 0.22), (0, 0, 0.5), mat("#f4f1ea", 0.8), g, bevel=0.06)
    box(name + "_cobija", (1.14, 1.3, 0.12), (0, -0.32, 0.62), L.checker(blanket, "#ffffff", 6.0, 0.8), g, bevel=0.05)
    box(name + "_almohada", (0.8, 0.4, 0.16), (0, 0.75, 0.68), mat(sheet, 0.8), g, bevel=0.07)
    box(name + "_cabecera", (1.2, 0.1, 1.1), (0, 1.02, 0.55), w, g, bevel=0.03)
    return g


def nightstand_lamp(name, loc, parent=None, on=1.0):
    g = empty(name, loc, parent)
    box(name + "_mesa", (0.5, 0.45, 0.55), (0, 0, 0.275), L.wood("#c99a62", "#9c7043", 3.0), g, bevel=0.03)
    cyl(name + "_pie", 0.05, 0.3, (0, 0, 0.7), mat("#e8e2d4", 0.4), g, verts=12)
    cyl(name + "_pantalla", 0.18, 0.22, (0, 0, 0.92), glow("#ffd59a", 1.5 * on), g, verts=20)
    if on:
        pl = point_light(name + "_luz", (0, 0, 0), 25 * on, "#ffcf8a", 0.15)
        pl.parent = g
        pl.location = (0, 0, 0.95)
    return g


def washer(name, loc, yaw=0.0, parent=None):
    g = empty(name, loc, parent)
    g.rotation_euler = (0, 0, yaw)
    box(name + "_cuerpo", (0.7, 0.7, 0.9), (0, 0, 0.45), mat("#f2f2f2", 0.3), g, bevel=0.04)
    cyl(name + "_aro", 0.26, 0.04, (0, -0.36, 0.42), mat("#c3c8cf", 0.3, metal=0.7), g, rot=(math.pi / 2, 0, 0), verts=32)
    cyl(name + "_vidrio", 0.21, 0.05, (0, -0.36, 0.42), mat("#5a7fa8", 0.05), g, rot=(math.pi / 2, 0, 0), verts=32)
    box(name + "_panel", (0.6, 0.04, 0.12), (0, -0.36, 0.8), mat("#2b2f36", 0.4), g)
    return g


def fridge(name, loc, yaw=0.0, parent=None, open_=0.0):
    g = empty(name, loc, parent)
    g.rotation_euler = (0, 0, yaw)
    box(name + "_cuerpo", (0.8, 0.75, 1.9), (0, 0, 0.95), mat("#e9ecef", 0.25), g, bevel=0.04)
    hinge = empty(name + "_bisagra", (0.4, -0.38, 0), g)
    hinge.rotation_euler = (0, 0, -open_ * 1.8)
    box(name + "_puerta", (0.8, 0.06, 1.25), (-0.4, 0, 1.25), mat("#dde1e6", 0.25), hinge, bevel=0.03)
    box(name + "_manija", (0.04, 0.06, 0.4), (-0.72, -0.07, 1.15), mat("#9aa0a8", 0.3, metal=0.7), hinge)
    if open_:
        point_light(name + "_luz", (loc[0], loc[1] - 0.1, loc[2] + 1.4), 30, "#e6f2ff", 0.2)
    return g


def photo_frame(name, loc, parent=None, rot=(0, 0, 0), image=None):
    """Portarretrato de escritorio. image = ruta de una imagen (si no, un sepia liso)."""
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    box(name + "_marco", (0.32, 0.03, 0.24), (0, 0, 0.12), L.wood("#6b4126", "#4a2c18", 4.0), g, bevel=0.01)
    if image:
        m, nt, b = L._new(name + "_foto")
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(image)
        hs = nt.nodes.new("ShaderNodeHueSaturation")  # foto vieja: casi sin color y con tono sepia
        hs.inputs["Saturation"].default_value = 0.2
        nt.links.new(tx.outputs["Color"], hs.inputs["Color"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        mx.inputs[7].default_value = (0.72, 0.56, 0.4, 1)
        nt.links.new(hs.outputs["Color"], mx.inputs[6])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        L._set(b, 0.6, 0.3)
        me = bpy.data.meshes.new(name + "_img")
        me.from_pydata([(-0.13, 0, 0), (0.13, 0, 0), (0.13, 0, 0.2), (-0.13, 0, 0.2)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UVMap")
        for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[i].uv = c
        me.materials.append(m)
        o = link(bpy.data.objects.new(name + "_img", me))
        o.parent = g
        o.location = (0, -0.017, 0.02)
    else:
        box(name + "_sepia", (0.26, 0.01, 0.18), (0, -0.017, 0.12), mat("#b89a6e", 0.7), g)
    return g


def stopwatch(name, loc, parent=None):
    g = empty(name, loc, parent)
    cyl(name + "_caja", 0.09, 0.035, (0, 0, 0), mat("#c3c8cf", 0.25, metal=0.8), g, rot=(math.pi / 2, 0, 0), verts=24)
    cyl(name + "_cara", 0.075, 0.04, (0, -0.002, 0), mat("#fdf6e3", 0.4), g, rot=(math.pi / 2, 0, 0), verts=24)
    cyl(name + "_boton", 0.02, 0.04, (0, 0, 0.11), mat("#c3c8cf", 0.25, metal=0.8), g, verts=10)
    box(name + "_aguja", (0.008, 0.005, 0.06), (0.0, -0.025, 0.02), mat("#d63a2f", 0.4), g)
    return g


def breakfast(name, loc, parent=None):
    g = empty(name, loc, parent)
    for k, x in enumerate((-0.35, 0.35)):
        cyl(name + "_taza", 0.06, 0.1, (x, 0, 0.05), mat(["#ffffff", "#ffd23f"][k], 0.3), g, verts=16)
        cyl(name + "_plato", 0.14, 0.015, (x, -0.22, 0.008), mat("#f4f1ea", 0.3), g, verts=24)
        box(name + "_pan", (0.14, 0.1, 0.05), (x, -0.22, 0.04), mat("#d9a25e", 0.7), g, bevel=0.02)
    return g


def bedroom(name, origin, wall="#cfe3f5"):
    """Cuarto de los hermanos: dos camas, mesa de noche con lámpara, ventana de noche con ciudad, afiches y juguetes."""
    g = room(name, origin, (7, 6, 3.0), wall=wall, floor=L.wood("#c99a62", "#9c7043", 2.0), wainscot="#ffffff")
    bed(name + "_cama_lina", (-1.8, 1.2, 0), 0.0, blanket="#ff9ec4", parent=g)
    bed(name + "_cama_sami", (1.8, 1.2, 0), 0.0, blanket="#7fb6e6", parent=g)
    nightstand_lamp(name + "_mesita", (0, 2.4, 0), g)
    # ventana con ciudad nocturna
    box(name + "_ventana_marco", (1.6, 0.12, 1.3), (0, 2.95, 1.8), mat("#ffffff", 0.4), g, bevel=0.02)
    box(name + "_ventana_vidrio", (1.4, 0.05, 1.1), (0, 2.92, 1.8), tower_facade("#1d2742", "#ffd08a", "#2a3658", 3.0, (0.35, 0.5)), g)
    for k, (x, c) in enumerate(((-3.4, "#ff7b1c"), (3.4, "#2eae5a"))):
        box(name + "_afiche", (0.04, 0.7, 0.9), (x, 0.5, 1.9), L.stripes(c, "#ffffff", 5.0, "Z"), g)
    box(name + "_tapete", (2.2, 1.4, 0.02), (0, -0.6, 0.01), L.checker("#ffd23f", "#ff9ec4", 5.0, 0.8), g)
    box(name + "_caja_juguetes", (0.8, 0.5, 0.45), (-3.0, -1.6, 0.225), mat("#2f6fdc", 0.5), g, bevel=0.04)
    return g


def kitchen_corner(name, origin):
    """Lavandería + cocina para el montaje de búsqueda."""
    g = room(name, origin, (6, 5, 3.0), wall="#f3e9d2", floor=floor_tiles("#f4f1ea", "#9aa0a8"), wainscot="#c9b28a")
    washer(name + "_lavadora", (-1.8, 2.0, 0), parent=g)
    fridge(name + "_nevera", (1.6, 2.0, 0), parent=g, open_=0.7)
    box(name + "_meson", (1.6, 0.6, 0.9), (0, 2.1, 0.45), L.wood("#e8e2d4", "#d6cfbf", 3.0), g, bevel=0.03)
    return g


def elevator_cabin_outside(name, loc, parent=None):
    """Cabina del ascensor vista desde afuera (para el plano en que se va de lado)."""
    g = empty(name, loc, parent)
    box(name + "_caja", (2.4, 2.2, 2.9), (0, 0, 1.45), metal("#b9bec6", 0.3), g, bevel=0.06)
    box(name + "_techo", (2.5, 2.3, 0.15), (0, 0, 2.95), mat("#2b2f36", 0.4), g)
    for sx in (-1, 1):
        box(name + "_luz", (0.15, 0.15, 0.15), (sx * 1.05, -1.12, 2.7), glow("#ffb52e", 5.0), g)
    cyl(name + "_cable", 0.04, 30, (0, 0, 18), mat("#2b2f36", 0.4, metal=0.6), g)
    return g