"""Isla Guacamaya: librería de Blender para escenas de bloques.

Se usa desde el scene.py de cada proyecto:
    blender -b -P isla/blender/render.py -- --project isla/projects/piloto [--preview] [--frames 1-90]

Todo es original: personajes de bloques, escenarios y props se construyen aquí con código.
Convenciones: Z arriba, los personajes miran hacia -Y cuando yaw = 0, 1 unidad ~ 1 metro, 30 fps.
"""
import bpy, bmesh, math, random
from mathutils import Vector

FPS = 30
_rng = random.Random(7)


def F(t):
    """segundos -> frame de Blender (empieza en 1)"""
    return int(round(t * FPS)) + 1


# ---------------------------------------------------------------- escena
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


def scene():
    return bpy.context.scene


def link(o):
    scene().collection.objects.link(o)
    return o


def set_interp(kind):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = kind


def _fcurves(idblock):
    ad = getattr(idblock, "animation_data", None)
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        from bpy_extras.anim_utils import action_get_channelbag_for_slot
        cb = action_get_channelbag_for_slot(act, ad.action_slot)
        if cb is not None:
            return list(cb.fcurves)
    except Exception:
        pass
    try:
        return list(act.fcurves)
    except Exception:
        return []


def _set_interp_at(idblock, path, index, frame, interp):
    for fc in _fcurves(idblock):
        if fc.data_path != path or (index >= 0 and fc.array_index != index):
            continue
        kps = fc.keyframe_points
        for i in range(len(kps) - 1, -1, -1):
            kp = kps[i]
            if kp.co.x < frame - 0.01:
                break
            if abs(kp.co.x - frame) < 0.01:
                kp.interpolation = interp
                if interp == "BEZIER":
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        fc.update()


def key(obj, path, frame, value=None, interp="BEZIER", index=-1):
    """Clave en obj.path. interp = BEZIER (suave), LINEAR o CONSTANT (salto/corte)."""
    set_interp(interp)
    if value is None:
        # valor animado en ese frame, leído de las curvas del objeto (frame_set recalcula toda la escena)
        for fc in _fcurves(obj):
            if fc.data_path == path:
                v = getattr(obj, path)
                if hasattr(v, "__len__"):
                    v[fc.array_index] = fc.evaluate(frame)
                else:
                    setattr(obj, path, fc.evaluate(frame))
    else:
        if index >= 0:
            getattr(obj, path)[index] = value
        else:
            setattr(obj, path, value)
    obj.keyframe_insert(data_path=path, frame=frame, index=index)
    _set_interp_at(obj, path, index, frame, interp)


# ---------------------------------------------------------------- materiales
_mats = {}


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(hexcol):
    h = hexcol.lstrip("#")
    return tuple(_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))


def mat(hexcol, rough=0.6, emit=0.0, metal=0.0):
    k = (hexcol, rough, emit, metal)
    if k in _mats:
        return _mats[k]
    m = bpy.data.materials.new(f"m{len(_mats)}_{hexcol}")
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")
    c = rgb(hexcol)
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if rough < 0.5 and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 0.2
        b.inputs["Coat Roughness"].default_value = 0.2
    if emit:
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*c, 1)
    _mats[k] = m
    return m


# ---------------------------------------------------------------- primitivas
def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None))
    o.empty_display_size = 0.3
    o.parent = parent
    o.location = loc
    return o


def box(name, size, loc, color, parent=None, bevel=0.0, rough=0.6, emit=0.0, rot=(0, 0, 0), metal=0.0, m=None):
    if not isinstance(color, str):
        m, color = color, "#ffffff"
    sx, sy, sz = size
    x, y, z = sx / 2, sy / 2, sz / 2
    me = bpy.data.meshes.new(name)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f)
    me.update()
    me.materials.append(m or mat(color, rough, emit, metal))
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new("bev", "BEVEL")
        b.width = bevel
        b.segments = 3
        b.limit_method = "NONE"
    return o


_prims, _ultimo = {}, [None]


def _prim(k, crea, smooth=False):
    """Primitiva con la malla guardada: los operadores de Blender se vuelven lentos con cada objeto; copiar la malla no."""
    k = k + (smooth,)
    me = _prims.get(k)
    try:
        me = me and (me.name and me)
    except ReferenceError:            # reset() vació el archivo
        me = None
    if me is None and k[0] in "sc":      # lo mismo que hace el operador, sin recalcular la escena
        bm = bmesh.new()
        bm.loops.layers.uv.new("UVMap")
        if k[0] == "s":
            bmesh.ops.create_uvsphere(bm, u_segments=k[1], v_segments=max(6, k[1] // 2), radius=k[2], calc_uvs=True)
        else:
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=k[1], radius1=k[2], radius2=k[2], depth=k[3], calc_uvs=True)
        me = bpy.data.meshes.new("prim")
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth() if smooth else me.shade_flat()
        me.use_fake_user = True
        _prims[k] = me
    if me is None:
        crea()
        t = bpy.context.active_object
        if smooth:
            bpy.ops.object.shade_smooth()
        me = t.data.copy()
        me.use_fake_user = True
        _prims[k] = me
        t.select_set(False)
        bpy.data.objects.remove(t, do_unlink=True)
    o = link(bpy.data.objects.new("prim", me.copy()))
    o.data.use_fake_user = False
    try:
        if _ultimo[0]:
            _ultimo[0].select_set(False)
    except (ReferenceError, RuntimeError):
        pass
    o.select_set(True)
    _ultimo[0] = o
    bpy.context.view_layer.objects.active = o


def _from_op(name, color, parent, loc, rough, emit, rot, m=None):
    if not isinstance(color, str):
        m, color = color, "#ffffff"
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m or mat(color, rough, emit))
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


def sphere(name, r, loc, color, parent=None, rough=0.5, emit=0.0, scale=(1, 1, 1), seg=16, m=None, smooth=True):
    _prim(("s", seg, r), lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(6, seg // 2), radius=r), smooth)
    o = _from_op(name, color, parent, loc, rough, emit, (0, 0, 0), m)
    o.scale = scale
    return o


def cyl(name, r, h, loc, color, parent=None, rough=0.6, rot=(0, 0, 0), verts=12, emit=0.0, m=None, smooth=False):
    _prim(("c", verts, r, h), lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h), smooth)
    return _from_op(name, color, parent, loc, rough, emit, rot, m)


def torus(name, R, r, loc, color, parent=None, rot=(0, 0, 0), major=24, minor=8, rough=0.7):
    _prim(("t", major, minor, R, r), lambda: bpy.ops.mesh.primitive_torus_add(major_segments=major, minor_segments=minor, major_radius=R, minor_radius=r))
    return _from_op(name, color, parent, loc, rough, 0.0, rot)


def plane(name, size, loc, color, rough=0.8):
    return box(name, (size[0], size[1], 0.02), loc, color, rough=rough)


# ---------------------------------------------------------------- personajes
SKIN = "#f3c48c"


def dmouth(name, w, h, parent, loc, color="#4a1212"):
    """Boca en forma de D (sonrisa): línea arriba y media luna abajo. Escalar Z la abre."""
    n = 14
    front, back = [], []
    pts = [(-w, 0.0), (w, 0.0)] + [(w * math.cos(math.pi * (1 + i / n) - math.pi), -h * math.sin(math.pi * i / n)) for i in range(1, n)]
    pts = [(-w, 0.0)] + [(-w * math.cos(math.pi * i / n), -h * math.sin(math.pi * i / n)) for i in range(1, n)] + [(w, 0.0)]
    verts = [(x, -0.015, z) for x, z in pts] + [(x, 0.015, z) for x, z in pts]
    k = len(pts)
    faces = [tuple(range(k))[::-1], tuple(range(k, 2 * k))]
    for i in range(k):
        j = (i + 1) % k
        faces.append((i, j, j + k, i + k))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(mat(color, 0.4))
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    o.location = loc
    return o


class Avatar:
    """Personaje de bloques estilo juguete: cabeza, torso, brazos y piernas con pivotes;
    ojos ovalados con brillo, mejillas, cejas y boca en D que sonríe y habla.
    shirt/pants pueden ser un color "#rrggbb" o un material (rayas, cuadros...)."""

    def __init__(self, name, shirt, pants, skin=SKIN, shoes="#3b2a20", loc=(0, 0, 0), yaw=0.0, scale=1.0,
                 sleeves=None, shorts=False, cheeks=True, brow="#3a2618"):
        self.name = name
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (scale, scale, scale)
        r = self.root
        self.torso = box(name + "_torso", (0.82, 0.44, 0.8), (0, 0, 1.3), shirt, r, bevel=0.025)
        self.neck = empty(name + "_neck", (0, 0, 1.7), r)
        self.head = box(name + "_head", (0.68, 0.66, 0.64), (0, 0, 0.34), skin, self.neck, bevel=0.1, rough=0.5)
        fy = -0.335
        self.eyes = empty(name + "_eyes", (0, fy, 0.06), self.head)
        for sx in (-1, 1):
            e = cyl(name + "_eye", 0.062, 0.03, (0.14 * sx, 0, 0), "#121212", self.eyes, rot=(math.pi / 2, 0, 0), verts=20)
            e.scale = (1, 1.45, 1)
            box(name + "_shine", (0.035, 0.012, 0.035), (0.022 * sx + 0.012, -0.018, 0.035), "#ffffff", e, emit=0.6)
        self.brows = empty(name + "_brows", (0, fy, 0.2), self.head)
        for sx in (-1, 1):
            box(name + "_brow", (0.13, 0.02, 0.03), (0.14 * sx, 0, 0), brow, self.brows, bevel=0.008)
        if cheeks:
            for sx in (-1, 1):
                c = cyl(name + "_cheek", 0.05, 0.01, (0.23 * sx, fy - 0.002, -0.06), "#ff9aa8", self.head, rot=(math.pi / 2, 0, 0), verts=16)
                c.scale = (1.3, 0.8, 1)
        self.mouth = empty(name + "_mouth", (0, fy - 0.005, -0.1), self.head)
        dmouth(name + "_mouthD", 0.12, 0.075, self.mouth, (0, 0, 0))
        box(name + "_teeth", (0.17, 0.02, 0.025), (0, -0.012, -0.012), "#ffffff", self.mouth)
        box(name + "_tongue", (0.09, 0.02, 0.03), (0, -0.012, -0.06), "#e0566a", self.mouth)
        self.mouth.scale = (1, 1, 0.45)
        self.hips, self.legs, self.shoulders = [], [], []
        for sx in (-1, 1):
            hp = empty(name + "_hip", (0.205 * sx, 0, 0.9), r)
            if shorts:
                box(name + "_leg", (0.39, 0.42, 0.34), (0, 0, -0.17), pants, hp, bevel=0.02)
                box(name + "_shin", (0.37, 0.4, 0.46), (0, 0, -0.56), skin, hp, bevel=0.02)
            else:
                box(name + "_leg", (0.39, 0.42, 0.8), (0, 0, -0.4), pants, hp, bevel=0.02)
            box(name + "_shoe", (0.41, 0.5, 0.13), (0, -0.04, -0.84), shoes, hp, bevel=0.03)
            box(name + "_sole", (0.42, 0.51, 0.04), (0, -0.04, -0.9), "#f2f2f2", hp)
            self.hips.append(hp)
            sh = empty(name + "_shoulder", (0.6 * sx, 0, 1.64), r)
            if sleeves is None:
                box(name + "_arm", (0.36, 0.4, 0.62), (0, 0, -0.29), shirt, sh, bevel=0.02)
            else:
                box(name + "_sleeve", (0.37, 0.41, 0.3), (0, 0, -0.13), shirt, sh, bevel=0.02)
                box(name + "_arm", (0.34, 0.38, 0.34), (0, 0, -0.44), sleeves, sh, bevel=0.02)
            box(name + "_hand", (0.34, 0.38, 0.2), (0, 0, -0.7), skin, sh, bevel=0.04)
            self.shoulders.append(sh)

    # --- movimiento -------------------------------------------------------
    def place(self, f, loc, yaw=None):
        """Teletransporta al personaje en el frame f (para empezar un plano nuevo)."""
        key(self.root, "location", f - 1, interp="CONSTANT")
        key(self.root, "location", f, Vector(loc), interp="CONSTANT")
        if yaw is not None:
            key(self.root, "rotation_euler", f - 1, interp="CONSTANT", index=2)
            key(self.root, "rotation_euler", f, yaw, interp="CONSTANT", index=2)

    def move(self, f0, f1, p0, p1, gait="walk", face=True, interp="LINEAR"):
        p0, p1 = Vector(p0), Vector(p1)
        key(self.root, "location", f0, p0, interp=interp)
        key(self.root, "location", f1 - 1, p1, interp="CONSTANT")
        d = p1 - p0
        if face and d.length > 0.01:
            yaw = math.atan2(d.x, -d.y)
            key(self.root, "rotation_euler", f0, yaw, interp="CONSTANT", index=2)
        if gait:
            self.cycle(f0, f1, run=(gait == "run"))

    def turn(self, f0, f1, yaw):
        key(self.root, "rotation_euler", f0, interp="BEZIER", index=2)
        key(self.root, "rotation_euler", f1, yaw, interp="BEZIER", index=2)

    def cycle(self, f0, f1, run=False):
        period = 10 if run else 16
        amp = 0.95 if run else 0.55
        lean = 0.18 if run else 0.0
        key(self.root, "rotation_euler", f0, lean, index=0)
        key(self.root, "rotation_euler", f1, 0.0, index=0)
        f, s = f0, 1
        while f < f1:
            for i, hp in enumerate(self.hips):
                key(hp, "rotation_euler", f, amp * s * (1 if i == 0 else -1), index=0)
            for i, sh in enumerate(self.shoulders):
                key(sh, "rotation_euler", f, -amp * s * (1 if i == 0 else -1) * 0.9, index=0)
            s = -s
            f += period // 2
        for hp in self.hips:
            key(hp, "rotation_euler", f1, 0.0, index=0)
        for sh in self.shoulders:
            key(sh, "rotation_euler", f1, 0.0, index=0)

    def jump(self, f, height=1.2, dur=14):
        key(self.root, "location", f, index=2)
        z0 = self.root.location.z
        key(self.root, "location", f + dur // 2, z0 + height, index=2)
        key(self.root, "location", f + dur, z0, index=2)

    # --- gestos -----------------------------------------------------------
    def arms(self, f, pose, dur=6):
        """pose: rest, up (celebrar), reach (hacia delante), point (derecho arriba), out (abiertos)"""
        L, R = self.shoulders
        poses = {
            "rest": ((0, 0, 0), (0, 0, 0)),
            "up": ((0, 2.7, 0), (0, -2.7, 0)),
            "out": ((0, 1.3, 0), (0, -1.3, 0)),
            "reach": ((-1.45, 0, 0), (-1.45, 0, 0)),
            "point": ((0, 0, 0), (-2.6, -0.2, 0)),
            "stop": ((-1.6, 0.3, 0), (-1.6, -0.3, 0)),
        }
        a, b = poses[pose]
        for sh, val in ((L, a), (R, b)):
            key(sh, "rotation_euler", f)
            key(sh, "rotation_euler", f + dur, val)

    def cheer(self, f0, f1):
        f, up = f0, True
        while f < f1:
            self.arms(f, "up" if up else "out", dur=5)
            up = not up
            f += 8
        self.arms(f1, "up", dur=4)

    def look(self, f, yaw=0.0, pitch=0.0, dur=6):
        key(self.neck, "rotation_euler", f)
        key(self.neck, "rotation_euler", f + dur, (pitch, 0, yaw))

    # --- cara -------------------------------------------------------------
    MOUTH = {"neutral": (1.0, 0.45), "happy": (1.2, 0.8), "wow": (0.7, 1.35), "worried": (0.75, 0.22), "determined": (0.95, 0.3)}
    BROW = {"neutral": (0, 0), "happy": (0.02, 0), "wow": (0.06, 0), "worried": (0.035, 0.3), "determined": (-0.025, -0.3)}

    def face(self, f, expr):
        """neutral, happy, wow (sorpresa), worried, determined"""
        mx, mz = self.MOUTH[expr]
        by, br = self.BROW[expr]
        self._expr = expr
        key(self.mouth, "scale", f, (mx, 1, mz), interp="CONSTANT")
        key(self.brows, "location", f, (0, -0.335, 0.2 + by), interp="CONSTANT")
        for i, b in enumerate(self.brows.children):
            key(b, "rotation_euler", f, br * (1 if i == 0 else -1), interp="CONSTANT", index=1)

    def talk(self, f0, f1, expr_after="neutral"):
        f = f0
        while f < f1:
            key(self.mouth, "scale", f, (1.05, 1, _rng.uniform(0.95, 1.4)), interp="LINEAR")
            key(self.mouth, "scale", f + 2, (1.0, 1, _rng.uniform(0.25, 0.5)), interp="LINEAR")
            f += _rng.choice((4, 5, 6))
        self.face(f1, expr_after)

    def blinks(self, f0, f1):
        f = f0 + _rng.randint(10, 50)
        while f < f1:
            key(self.eyes, "scale", f, (1, 1, 1), interp="LINEAR")
            key(self.eyes, "scale", f + 2, (1, 1, 0.12), interp="LINEAR")
            key(self.eyes, "scale", f + 4, (1, 1, 1), interp="LINEAR")
            f += _rng.randint(60, 130)


# ---------------------------------------------------------------- accesorios y ropa
def cap(av, color, backwards=True):
    h = av.head
    box(av.name + "_cap", (0.72, 0.7, 0.2), (0, 0, 0.38), color, h, bevel=0.06)
    box(av.name + "_capband", (0.73, 0.71, 0.05), (0, 0, 0.29), "#ffffff", h, bevel=0.01)
    box(av.name + "_visor", (0.58, 0.34, 0.05), (0, 0.48 if backwards else -0.48, 0.3), color, h, bevel=0.02)
    for sx in (-1, 1):
        box(av.name + "_tuft", (0.08, 0.22, 0.14), (0.35 * sx, 0.12, 0.18), "#4a2c17", h, bevel=0.02)


def backpack(av, color):
    box(av.name + "_bag", (0.62, 0.3, 0.68), (0, 0.37, 0.0), color, av.torso, bevel=0.07)
    box(av.name + "_bagpocket", (0.44, 0.1, 0.28), (0, 0.55, -0.14), "#ffb347", av.torso, bevel=0.04)
    for sx in (-1, 1):
        box(av.name + "_strap", (0.08, 0.46, 0.06), (0.22 * sx, 0.0, 0.36), "#d9611a", av.torso)
        box(av.name + "_strapfront", (0.08, 0.04, 0.5), (0.22 * sx, -0.235, 0.1), "#d9611a", av.torso)


def tshirt_star(av, color="#ffd23f"):
    """Raya ancha y estrella en el pecho (camiseta de Tico)."""
    box(av.name + "_band", (0.83, 0.45, 0.12), (0, 0, 0.12), color, av.torso)
    for k in range(5):
        a = k * 2 * math.pi / 5
        box(av.name + "_star", (0.05, 0.02, 0.12), (0.18 + math.sin(a) * 0.05, -0.226, -0.12 + math.cos(a) * 0.05), "#ffffff", av.torso, rot=(0, a, 0))


def overalls(av, color, button="#ffd23f"):
    """Peto de jardinero sobre la camiseta (Mora)."""
    box(av.name + "_bib", (0.5, 0.46, 0.42), (0, 0, -0.18), color, av.torso, bevel=0.02)
    for sx in (-1, 1):
        box(av.name + "_ostrap", (0.1, 0.46, 0.4), (0.2 * sx, 0, 0.2), color, av.torso)
        cyl(av.name + "_button", 0.035, 0.02, (0.2 * sx, -0.235, 0.02), button, av.torso, rot=(math.pi / 2, 0, 0), verts=12)
    box(av.name + "_opocket", (0.26, 0.02, 0.16), (0, -0.236, -0.2), color, av.torso, bevel=0.01)


def suit_details(av, tie="#c0392b"):
    box(av.name + "_collar", (0.3, 0.02, 0.26), (0, -0.226, 0.26), "#ffffff", av.torso, rot=(0, 0, 0))
    box(av.name + "_tie", (0.08, 0.02, 0.34), (0, -0.232, 0.16), tie, av.torso)
    box(av.name + "_pocket", (0.18, 0.02, 0.12), (0.22, -0.226, 0.12), "#ffffff", av.torso)


def apron(av, cloth):
    box(av.name + "_apron", (0.62, 0.02, 0.9), (0, -0.236, -0.3), cloth, av.torso)
    box(av.name + "_apronneck", (0.5, 0.02, 0.12), (0, -0.236, 0.26), cloth, av.torso)


def sombrero_vueltiao(av):
    """Sombrero vueltiao (sombrero típico colombiano), con franjas negras."""
    from isla_look import stripes
    h = av.head
    cyl(av.name + "_brim", 0.68, 0.04, (0, 0, 0.36), stripes("#f3e6c4", "#1e1e1e", 7.0, "X"), h, verts=32)
    cyl(av.name + "_crown", 0.36, 0.34, (0, 0, 0.53), stripes("#f3e6c4", "#1e1e1e", 9.0, "Z"), h, verts=24)


def glasses(av, color="#2b2b2b"):
    for sx in (-1, 1):
        torus(av.name + "_lens", 0.11, 0.022, (0.14 * sx, -0.352, 0.06), color, av.head, rot=(math.pi / 2, 0, 0), major=20, minor=6)
    box(av.name + "_bridge", (0.07, 0.02, 0.025), (0, -0.352, 0.08), color, av.head)


def hair_bob(av, color):
    h = av.head
    box(av.name + "_hairtop", (0.74, 0.72, 0.16), (0, 0.02, 0.36), color, h, bevel=0.05)
    box(av.name + "_hairfringe", (0.7, 0.1, 0.12), (0, -0.32, 0.27), color, h, bevel=0.03)
    box(av.name + "_hairback", (0.74, 0.18, 0.6), (0, 0.31, 0.04), color, h, bevel=0.05)
    for sx in (-1, 1):
        box(av.name + "_hairside", (0.09, 0.5, 0.5), (0.36 * sx, 0.08, 0.1), color, h, bevel=0.03)
        sphere(av.name + "_puff", 0.17, (0.42 * sx, 0.22, 0.34), color, h)
        cyl(av.name + "_scrunchie", 0.09, 0.05, (0.34 * sx, 0.2, 0.3), "#ff6fa8", h, rot=(0, math.pi / 2, 0), verts=16)


def toolbelt(av, color="#7a4b2a"):
    box(av.name + "_belt", (0.84, 0.48, 0.1), (0, 0, -0.36), color, av.torso)
    box(av.name + "_buckle", (0.12, 0.02, 0.08), (0, -0.25, -0.36), "#e0b040", av.torso, metal=0.7, rough=0.3)
    box(av.name + "_tool", (0.1, 0.08, 0.22), (0.3, -0.27, -0.44), "#b8bcc4", av.torso, metal=0.8, rough=0.3)
    box(av.name + "_toolh", (0.06, 0.06, 0.12), (0.3, -0.27, -0.6), "#e8322e", av.torso)


class Capybara:
    """Chigüi: chigüiro de bloques con pañoleta amarilla. Mira hacia -Y."""

    def __init__(self, name, loc=(0, 0, 0), yaw=0.0, scale=1.0):
        self.name = name
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (scale,) * 3
        r = self.root
        brown, dark = "#8b5a2b", "#5c3a1c"
        self.body = box(name + "_body", (1.0, 1.6, 0.85), (0, 0, 0.75), brown, r, bevel=0.12, rough=0.9)
        self.head = box(name + "_head", (0.78, 0.85, 0.68), (0, -1.0, 0.98), brown, r, bevel=0.1, rough=0.9)
        box(name + "_snout", (0.66, 0.38, 0.46), (0, -0.52, -0.1), dark, self.head, bevel=0.08)
        box(name + "_nose", (0.3, 0.05, 0.1), (0, -0.72, 0.03), "#1a1a1a", self.head)
        self.eyes = empty(name + "_eyes", (0, -0.43, 0.14), self.head)
        for sx in (-1, 1):
            e = box(name + "_eye", (0.1, 0.03, 0.12), (0.22 * sx, 0, 0), "#141414", self.eyes)
            box(name + "_shine", (0.03, 0.01, 0.04), (0.02, -0.02, 0.03), "#ffffff", e, emit=0.4)
            box(name + "_ear", (0.16, 0.1, 0.14), (0.3 * sx, 0.25, 0.38), dark, self.head, bevel=0.03)
        for sx in (-1, 1):
            for sy in (-0.55, 0.55):
                box(name + "_leg", (0.25, 0.25, 0.45), (0.33 * sx, sy, 0.22), dark, r, bevel=0.04)
        box(name + "_scarf", (1.06, 0.32, 0.95), (0, -0.66, 0.85), "#ffd23f", r, bevel=0.05)
        box(name + "_scarftip", (0.3, 0.06, 0.35), (0, -0.84, 0.45), "#ffd23f", r, bevel=0.03, rot=(0.2, 0, 0))

    def move(self, f0, f1, p0, p1, interp="LINEAR", bob=True):
        key(self.root, "location", f0, Vector(p0), interp=interp)
        key(self.root, "location", f1 - 1, Vector(p1), interp="CONSTANT")
        if bob:
            f, s = f0, 1
            while f < f1:
                key(self.head, "rotation_euler", f, 0.08 * s, index=0)
                s = -s
                f += 9

    def place(self, f, loc, yaw=None):
        key(self.root, "location", f - 1, interp="CONSTANT")
        key(self.root, "location", f, Vector(loc), interp="CONSTANT")
        if yaw is not None:
            key(self.root, "rotation_euler", f - 1, interp="CONSTANT", index=2)
            key(self.root, "rotation_euler", f, yaw, interp="CONSTANT", index=2)

    def blinks(self, f0, f1):
        f = f0 + _rng.randint(20, 60)
        while f < f1:
            key(self.eyes, "scale", f, (1, 1, 1), interp="LINEAR")
            key(self.eyes, "scale", f + 2, (1, 1, 0.12), interp="LINEAR")
            key(self.eyes, "scale", f + 4, (1, 1, 1), interp="LINEAR")
            f += _rng.randint(70, 140)


class Macaw:
    """Guacamaya de bloques (roja, amarilla y azul). Mira hacia -Y."""

    def __init__(self, name, loc=(0, 0, 0), yaw=0.0, scale=1.0):
        self.name = name
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (scale,) * 3
        r = self.root
        box(name + "_body", (0.36, 0.4, 0.46), (0, 0, 0.3), "#e8322e", r, bevel=0.06)
        self.head = box(name + "_head", (0.32, 0.32, 0.3), (0, -0.08, 0.66), "#e8322e", r, bevel=0.06)
        box(name + "_face", (0.24, 0.05, 0.16), (0, -0.165, 0.0), "#ffffff", self.head)
        box(name + "_beak", (0.12, 0.14, 0.14), (0, -0.22, -0.06), "#2a2a2a", self.head, bevel=0.02)
        for sx in (-1, 1):
            box(name + "_eye", (0.05, 0.02, 0.06), (0.08 * sx, -0.2, 0.04), "#111111", self.head)
        self.wings = []
        for sx in (-1, 1):
            w = empty(name + "_wingpivot", (0.19 * sx, 0, 0.45), r)
            box(name + "_wing", (0.07, 0.36, 0.36), (0, 0.02, -0.16), "#1f6fd1", w, bevel=0.02)
            box(name + "_wingband", (0.075, 0.3, 0.1), (0, 0.02, -0.02), "#ffd23f", w)
            self.wings.append(w)
        box(name + "_tail", (0.12, 0.1, 0.42), (0, 0.24, 0.12), "#1f6fd1", r, rot=(0.5, 0, 0))

    def flap(self, f0, f1, speed=4, amp=1.1):
        f, s = f0, 1
        while f < f1:
            for i, w in enumerate(self.wings):
                key(w, "rotation_euler", f, amp * s * (1 if i == 0 else -1), index=1, interp="LINEAR")
            s = -s
            f += speed
        for w in self.wings:
            key(w, "rotation_euler", f1, 0.0, index=1)

    def place(self, f, loc, yaw=None):
        key(self.root, "location", f - 1, interp="CONSTANT")
        key(self.root, "location", f, Vector(loc), interp="CONSTANT")
        if yaw is not None:
            key(self.root, "rotation_euler", f, yaw, interp="CONSTANT", index=2)


# ---------------------------------------------------------------- props
class Chest:
    """Cofre con tapa de bisagra. Raíz en el centro del cofre (z = 0.45 sobre el suelo)."""

    def __init__(self, name, loc=(0, 0, 0.45)):
        self.root = empty(name, loc)
        r = self.root
        import isla_look as LK
        wood, band, dark = LK.wood("#b8743c", "#86501f", 3.0), LK.plastic("#f2c14e", 0.25), "#4a2a12"
        box(name + "_base", (1.4, 0.9, 0.7), (0, 0, -0.1), wood, r, bevel=0.03, rough=0.8)
        box(name + "_inside", (1.28, 0.78, 0.05), (0, 0, 0.22), dark, r)
        for x in (-0.55, 0.55):
            box(name + "_band", (0.08, 0.94, 0.72), (x, 0, -0.1), band, r)
        self.hinge = empty(name + "_hinge", (0, 0.45, 0.25), r)
        self.lid = box(name + "_lid", (1.44, 0.94, 0.28), (0, -0.45, 0.14), wood, self.hinge, bevel=0.04, rough=0.8)
        for x in (-0.55, 0.55):
            box(name + "_lidband", (0.08, 0.98, 0.3), (x, -0.45, 0.14), band, self.hinge)
        box(name + "_lock", (0.2, 0.06, 0.24), (0, -0.93, 0.02), band, self.hinge, bevel=0.02)

    def hop(self, f, height=0.6, dur=10, tilt=0.25):
        key(self.root, "location", f, index=2, interp="BEZIER")
        z0 = self.root.location.z
        key(self.root, "location", f + dur // 2, z0 + height, index=2)
        key(self.root, "location", f + dur, z0, index=2)
        key(self.root, "rotation_euler", f, 0.0, index=0)
        key(self.root, "rotation_euler", f + dur // 2, tilt, index=0)
        key(self.root, "rotation_euler", f + dur, 0.0, index=0)
        key(self.hinge, "rotation_euler", f, 0.0, index=0)
        key(self.hinge, "rotation_euler", f + dur // 2, -0.25, index=0)
        key(self.hinge, "rotation_euler", f + dur, 0.0, index=0)

    def bounce_along(self, f0, f1, p0, p1, hops=4, height=0.7):
        """Avanza a saltos y dando tumbos de p0 a p1."""
        p0, p1 = Vector(p0), Vector(p1)
        n = hops
        for i in range(n + 1):
            t = i / n
            f = int(f0 + (f1 - f0) * t)
            p = p0.lerp(p1, t)
            key(self.root, "location", f, (p.x, p.y, p.z), interp="BEZIER")
            if i < n:
                fm = int(f0 + (f1 - f0) * (t + 0.5 / n))
                pm = p0.lerp(p1, t + 0.5 / n)
                key(self.root, "location", fm, (pm.x, pm.y, pm.z + height), interp="BEZIER")
        d = (p1 - p0).length
        key(self.root, "rotation_euler", f0, interp="LINEAR", index=1)
        key(self.root, "rotation_euler", f1, self.root.rotation_euler[1] + d / 0.9, interp="CONSTANT", index=1)

    def open(self, f0, f1, angle=-1.9):
        key(self.hinge, "rotation_euler", f0, 0.0, index=0, interp="BEZIER")
        key(self.hinge, "rotation_euler", f1, angle, index=0)

    def place(self, f, loc, rot=(0, 0, 0)):
        key(self.root, "location", f - 1, interp="CONSTANT")
        key(self.root, "location", f, Vector(loc), interp="CONSTANT")
        key(self.root, "rotation_euler", f - 1, interp="CONSTANT")
        key(self.root, "rotation_euler", f, rot, interp="CONSTANT")


def palm(name, loc, h=6.0, lean=0.15, seed=0):
    rr = random.Random(seed)
    r = empty(name, loc)
    segs = 6
    for i in range(segs):
        z = h * (i + 0.5) / segs
        box(name + "_trunk", (0.5 - i * 0.03, 0.5 - i * 0.03, h / segs * 0.95), (lean * z * 0.4, 0, z),
            "#8a6a43" if i % 2 else "#7a5a36", r, bevel=0.03, rough=0.9)
    top = (lean * h * 0.4, 0, h)
    for k in range(7):
        a = k * 2 * math.pi / 7 + rr.uniform(-0.2, 0.2)
        box(name + "_leaf", (0.7, 3.2, 0.08), (top[0] + math.sin(a) * 1.3, top[1] - math.cos(a) * 1.3, top[2] - 0.35),
            "#3faa3a" if k % 2 else "#2f8f2e", r, rot=(-0.45, 0, a), rough=0.7)
    for k in range(3):
        sphere(name + "_coco", 0.2, (top[0] + 0.25 * math.cos(k * 2.1), top[1] + 0.25 * math.sin(k * 2.1), top[2] - 0.35), "#5a3d1f", r)
    return r


def stall(name, loc, yaw, roof, goods):
    r = empty(name, loc)
    r.rotation_euler = (0, 0, yaw)
    wood = "#a06a3a"
    box(name + "_counter", (3.0, 1.4, 1.1), (0, 0, 0.55), wood, r, bevel=0.03, rough=0.85)
    for x in (-1.4, 1.4):
        for y in (-0.6, 0.6):
            box(name + "_post", (0.12, 0.12, 2.9), (x, y, 1.45), "#7d4f2a", r)
    for i in range(5):
        box(name + "_roof", (0.62, 2.0, 0.14), (-1.25 + i * 0.62, 0, 2.95), roof[i % len(roof)], r, rot=(0.12, 0, 0))
    for i in range(7):
        g = goods[i % len(goods)]
        if g == "mango":
            sphere(name + "_mango", 0.17, (-1.15 + i * 0.38, -0.2 + (i % 2) * 0.3, 1.25), "#ffa21f", r, scale=(1, 1, 0.85))
        elif g == "arepa":
            cyl(name + "_arepa", 0.2, 0.08, (-1.15 + i * 0.38, -0.1, 1.15), "#f4d58a", r, verts=16)
        elif g == "lulo":
            sphere(name + "_lulo", 0.16, (-1.15 + i * 0.38, 0.1, 1.24), "#f6c22b", r)
        elif g == "banano":
            box(name + "_banano", (0.4, 0.12, 0.1), (-1.15 + i * 0.38, -0.1, 1.17), "#ffe14d", r, rot=(0, 0, 0.3))
    return r


def ceiba(name, loc):
    r = empty(name, loc)
    cyl(name + "_trunk", 1.6, 10, (0, 0, 5), "#7b5a3c", r, verts=10, rough=0.95)
    for k in range(5):
        a = k * 2 * math.pi / 5
        box(name + "_root", (0.7, 2.6, 0.9), (math.sin(a) * 1.7, -math.cos(a) * 1.7, 0.4), "#6e4f33", r, rot=(0, 0, a), bevel=0.1)
    # cara de la Abuela Ceiba
    face = empty(name + "_face", (0, -1.55, 4.2), r)
    for sx in (-1, 1):
        box(name + "_eye", (0.32, 0.06, 0.12), (0.45 * sx, 0, 0.3), "#2b1c10", face)
    box(name + "_smile", (0.7, 0.06, 0.1), (0, 0, -0.35), "#2b1c10", face)
    for sx in (-1, 1):
        box(name + "_smilecorner", (0.18, 0.06, 0.1), (0.42 * sx, 0, -0.27), "#2b1c10", face, rot=(0, 0.6 * sx, 0))
    greens = ["#2f8f2e", "#3faa3a", "#4cbc46", "#2a7d2a"]
    rr = random.Random(3)
    for k in range(11):
        a = rr.uniform(0, 2 * math.pi)
        d = rr.uniform(0.5, 5.5)
        sphere(name + "_leaves", rr.uniform(2.4, 3.6), (math.sin(a) * d, -math.cos(a) * d * 0.6 + 0.5, 11 + rr.uniform(-0.8, 1.8)),
               greens[k % 4], r, scale=(1, 1, 0.6), seg=12, rough=0.8)
    box(name + "_branch", (0.5, 4.2, 0.5), (0, -3.0, 8.6), "#7b5a3c", r, rot=(0.25, 0, 0), bevel=0.06)
    nest = empty(name + "_nest", (0, -4.6, 9.3), r)
    torus(name + "_nestring", 0.75, 0.28, (0, 0, 0), "#8a6738", nest, rough=1.0)
    cyl(name + "_nestfloor", 0.7, 0.2, (0, 0, -0.15), "#6e5130", nest)
    return r, nest


# ---------------------------------------------------------------- efectos
def splash(name, f, center, n=14, power=1.0):
    c = Vector(center)
    rr = random.Random(f)
    for i in range(n):
        a = rr.uniform(0, 2 * math.pi)
        sp = rr.uniform(0.8, 1.6) * power
        o = sphere(f"{name}{i}", rr.uniform(0.1, 0.22), c, "#e8f6ff", rough=0.1, seg=8)
        o.scale = (0, 0, 0)
        key(o, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        key(o, "scale", f, (1, 1, 1), interp="LINEAR")
        key(o, "location", f, c, interp="LINEAR")
        mid = c + Vector((math.cos(a) * sp, math.sin(a) * sp, 1.8 * sp))
        end = c + Vector((math.cos(a) * sp * 1.8, math.sin(a) * sp * 1.8, 0))
        key(o, "location", f + 8, mid, interp="LINEAR")
        key(o, "location", f + 18, end, interp="LINEAR")
        key(o, "scale", f + 14, (1, 1, 1), interp="LINEAR")
        key(o, "scale", f + 18, (0, 0, 0), interp="CONSTANT")


def sparkle(name, f0, f1, obj, n=8):
    """Destellos alrededor de un objeto (pluma dorada)."""
    rr = random.Random(f0)
    for i in range(n):
        o = box(f"{name}{i}", (0.06, 0.06, 0.06), (0, 0, 0), "#fff3a0", parent=obj, emit=6.0, rot=(0.6, 0.6, 0))
        o.scale = (0, 0, 0)
        key(o, "scale", f0 - 1, (0, 0, 0), interp="CONSTANT")
        f = f0 + i * 3
        while f < f1:
            p = (rr.uniform(-0.4, 0.4), rr.uniform(-0.3, 0.3), rr.uniform(-0.4, 0.4))
            key(o, "location", f, p, interp="CONSTANT")
            key(o, "scale", f, (1, 1, 1), interp="LINEAR")
            key(o, "scale", f + 6, (0, 0, 0), interp="CONSTANT")
            f += 12


# ---------------------------------------------------------------- cámara y luz
class Cam:
    def __init__(self, lens=35):
        cd = bpy.data.cameras.new("cam")
        cd.lens = lens
        cd.clip_end = 600
        self.shaker = empty("cam_shaker")
        self.cam = link(bpy.data.objects.new("cam", cd))
        self.cam.parent = self.shaker
        self.target = empty("cam_target")
        c = self.cam.constraints.new("TRACK_TO")
        c.target = self.target
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"
        scene().camera = self.cam

    def shot(self, f0, f1, pos0, tgt0, pos1=None, tgt1=None, lens0=None, lens1=None, ease="BEZIER"):
        """Un plano de f0 a f1 (incluido f0, termina en f1-1). Corte seco al empezar."""
        pos1 = pos1 or pos0
        tgt1 = tgt1 or tgt0
        key(self.cam, "location", f0, Vector(pos0), interp=ease)
        key(self.cam, "location", f1 - 1, Vector(pos1), interp="CONSTANT")
        key(self.target, "location", f0, Vector(tgt0), interp=ease)
        key(self.target, "location", f1 - 1, Vector(tgt1), interp="CONSTANT")
        d = self.cam.data
        if lens0:
            key(d, "lens", f0, lens0, interp=ease)
            key(d, "lens", f1 - 1, lens1 or lens0, interp="CONSTANT")

    def follow(self, f0, f1, obj_path, offset, look_offset=(0, 0, 1.4), step=6):
        """Cámara que sigue a un objeto ya animado (tracking): muestrea su posición."""
        sc = scene()
        f = f0
        while True:
            sc.frame_set(f)
            p = obj_path.matrix_world.translation.copy()
            interp = "CONSTANT" if f >= f1 - 1 else "LINEAR"
            key(self.cam, "location", f, p + Vector(offset), interp=interp)
            key(self.target, "location", f, p + Vector(look_offset), interp=interp)
            if f >= f1 - 1:
                break
            f = min(f + step, f1 - 1)

    def shake(self, f0, f1, amp=0.08, every=2):
        rr = random.Random(f0)
        key(self.shaker, "location", f0 - 1, (0, 0, 0), interp="LINEAR")
        f = f0
        while f < f1:
            key(self.shaker, "location", f, (rr.uniform(-amp, amp), 0, rr.uniform(-amp, amp)), interp="LINEAR")
            f += every
        key(self.shaker, "location", f1, (0, 0, 0), interp="LINEAR")


class Light:
    def __init__(self):
        ld = bpy.data.lights.new("sun", "SUN")
        ld.energy = 4.0
        ld.angle = math.radians(4)
        self.sun = link(bpy.data.objects.new("sun", ld))
        self.sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(30))
        w = bpy.data.worlds.new("world")
        scene().world = w
        try:
            w.use_nodes = True
        except Exception:
            pass
        self.bg = w.node_tree.nodes.get("Background")
        self.bg.inputs["Color"].default_value = (*rgb("#6cc4ff"), 1)
        self.bg.inputs["Strength"].default_value = 0.9
        ld.color = rgb("#fff4e0")

    def sunset(self, f0, f1):
        ld = self.sun.data
        key(ld, "color", f0)
        key(ld, "color", f1, rgb("#ffd2a6"))
        key(ld, "energy", f0)
        key(ld, "energy", f1, 3.2)
        sock = self.bg.inputs["Color"]
        sock.keyframe_insert("default_value", frame=f0)
        sock.default_value = (*rgb("#ffc9a0"), 1)
        sock.keyframe_insert("default_value", frame=f1)


# ---------------------------------------------------------------- render
def setup_render(out_dir, frame_end, preview=False, frame_start=1):
    sc = scene()
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = eng
            break
        except Exception:
            continue
    sc.render.fps = FPS
    sc.frame_start = frame_start
    sc.frame_end = frame_end
    sc.render.resolution_x = 540 if preview else 1080
    sc.render.resolution_y = 960 if preview else 1920
    sc.render.resolution_percentage = 100
    try:
        sc.eevee.taa_render_samples = 12 if preview else 16
    except Exception:
        pass
    for attr, val in (("use_shadows", True), ("use_gtao", True), ("use_raytracing", True), ("volumetric_end", 260.0),
                      ("volumetric_tile_size", "8"), ("shadow_ray_count", 1 if preview else 2), ("shadow_step_count", 4 if preview else 6), ("shadow_resolution_scale", 0.5 if preview else 1.0), ("use_shadow_jitter_viewport", False),
                      ("use_fast_gi", True), ("fast_gi_distance", 3.0), ("fast_gi_resolution", "4"), ("fast_gi_step_count", 4)):
        try:
            setattr(sc.eevee, attr, val)
        except Exception:
            pass
    try:
        sc.render.use_motion_blur = True
        sc.render.motion_blur_shutter = 0.4
    except Exception:
        pass
    vs = sc.view_settings
    try:
        vs.view_transform = "Standard"
        vs.look = "None"
        vs.exposure = 0.15
    except Exception:
        pass
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 90
    sc.render.filepath = out_dir.rstrip("/\\") + "/"
    sc.render.use_file_extension = True