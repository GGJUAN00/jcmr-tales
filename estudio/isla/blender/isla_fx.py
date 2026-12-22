"""Isla Guacamaya: Don Bruma y efectos (gris que se expande, ventilador, confeti, niebla, mango, cáscara)."""
import bpy, math, random
from mathutils import Vector
from isla_lib import box, sphere, cyl, torus, empty, key, link, scene, F, dmouth, _rng
import isla_look as L


# ---------------------------------------------------------------- el gris que se expande
class GraySpread:
    """Los colores se apagan dentro de un círculo que crece desde `center` (R1) y vuelven en una onda (R2).
    Los objetos protegidos (protagonistas) conservan su color: sus materiales se duplican antes."""

    def __init__(self, center, protect_prefixes):
        self.center = empty("centro_gris", center)
        ng = bpy.data.node_groups.new("isla_gris", "ShaderNodeTree")
        ng.interface.new_socket("Sat", in_out="OUTPUT", socket_type="NodeSocketFloat")
        ng.interface.new_socket("Val", in_out="OUTPUT", socket_type="NodeSocketFloat")
        N, Lk = ng.nodes, ng.links
        out = N.new("NodeGroupOutput")
        tc = N.new("ShaderNodeTexCoord")
        tc.object = self.center
        ln = N.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        Lk.new(tc.outputs["Object"], ln.inputs[0])
        self.r1 = N.new("ShaderNodeValue")
        self.r2 = N.new("ShaderNodeValue")
        self.r1.outputs[0].default_value = -5.0
        self.r2.outputs[0].default_value = -5.0
        self.wd = N.new("ShaderNodeValue")  # ancho del borde del gris (4 m = onda grande; 0.3 m = solo un objeto)
        self.wd.outputs[0].default_value = 4.0

        def math(op, a, b, clamp=False):
            m = N.new("ShaderNodeMath")
            m.operation = op
            m.use_clamp = clamp
            for i, x in enumerate((a, b)):
                if isinstance(x, (int, float)):
                    m.inputs[i].default_value = x
                else:
                    Lk.new(x, m.inputs[i])
            return m.outputs[0]

        d = ln.outputs["Value"]
        w = self.wd.outputs[0]
        f1 = math("DIVIDE", math("ADD", math("SUBTRACT", d, self.r1.outputs[0]), w), w, clamp=True)
        f2 = math("DIVIDE", math("SUBTRACT", self.r2.outputs[0], d), w, clamp=True)
        mx = math("MAXIMUM", f1, f2)
        sat = math("ADD", math("MULTIPLY", mx, 0.9), 0.08)
        val = math("ADD", math("MULTIPLY", mx, 0.22), 0.78)
        Lk.new(sat, out.inputs["Sat"])
        Lk.new(val, out.inputs["Val"])
        self.group = ng
        self.protect_prefixes = protect_prefixes
        self.world_hsv = None
        self._interp = []

    def _protect(self):
        for o in bpy.data.objects:
            if (any(o.name.startswith(p) for p in self.protect_prefixes) or o.get("keep")) and o.type == "MESH":
                for s in o.material_slots:
                    if s.material and not s.material.get("keep"):
                        c = s.material.copy()
                        c["keep"] = 1
                        s.material = c

    def _insert(self, m):
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)
        if not bsdf:
            return
        g = nt.nodes.new("ShaderNodeGroup")
        g.node_tree = self.group
        for sock_name in ("Base Color", "Emission Color"):
            sock = bsdf.inputs[sock_name]
            if sock_name == "Emission Color" and bsdf.inputs["Emission Strength"].default_value == 0:
                continue
            hsv = nt.nodes.new("ShaderNodeHueSaturation")
            if sock.is_linked:
                src = sock.links[0].from_socket
                nt.links.remove(sock.links[0])
                nt.links.new(src, hsv.inputs["Color"])
            else:
                hsv.inputs["Color"].default_value = sock.default_value
            nt.links.new(g.outputs["Sat"], hsv.inputs["Saturation"])
            nt.links.new(g.outputs["Val"], hsv.inputs["Value"])
            nt.links.new(hsv.outputs["Color"], sock)

    def apply(self, sky=None):
        self._protect()
        for m in list(bpy.data.materials):
            if m.get("keep") or not m.node_tree:
                continue
            self._insert(m)
        if sky is not None:  # el cielo también pierde color (de forma pareja)
            nt = scene().world.node_tree
            ramp = sky.ramp
            link_ = ramp.outputs["Color"].links[0]
            dst = link_.to_socket
            nt.links.remove(link_)
            hsv = nt.nodes.new("ShaderNodeHueSaturation")
            nt.links.new(ramp.outputs["Color"], hsv.inputs["Color"])
            nt.links.new(hsv.outputs["Color"], dst)
            self.world_hsv = hsv

    def state(self, f, center=None, r1=None, r2=None, sky=None, interp="CONSTANT", wd=None):
        """Estado del gris en el frame f (en un corte: CONSTANT; para que crezca dentro del plano: BEZIER)."""
        if center is not None:
            key(self.center, "location", f, center, interp="CONSTANT")  # el centro salta en los cortes; nunca se desliza
        for node, v in ((self.r1, r1), (self.r2, r2), (self.wd, wd)):
            if v is not None:
                s = node.outputs[0]
                s.default_value = v
                s.keyframe_insert("default_value", frame=f)
        if sky is not None and self.world_hsv:
            s = self.world_hsv.inputs["Saturation"]
            s.default_value = sky
            s.keyframe_insert("default_value", frame=f)
        self._interp.append((f, interp))

    def finish(self):
        """Pone la interpolación de cada clave del gris (CONSTANT en cortes, BEZIER en crecimientos)."""
        import isla_lib
        # la forma de un tramo la define su clave inicial: suave si la clave SIGUIENTE se marcó como "llegar suave"
        modes = dict(self._interp)
        for idb in (self.group, scene().world.node_tree):
            for fc in isla_lib._fcurves(idb):
                if idb is not self.group and "Hue" not in fc.data_path:
                    continue  # en el mundo, solo la saturación es del gris; el resto son las luces por plano
                kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
                for i, kp in enumerate(kps):
                    nxt = modes.get(int(round(kps[i + 1].co.x)), "CONSTANT") if i + 1 < len(kps) else "CONSTANT"
                    kp.interpolation = "BEZIER" if nxt != "CONSTANT" else "CONSTANT"

    def _key(self, node, f, v, interp="BEZIER"):
        s = node.outputs[0]
        s.default_value = v
        s.keyframe_insert("default_value", frame=f)

    def grow(self, f0, f1, r_end=70.0):
        self._key(self.r1, f0, -5.0)
        self._key(self.r1, f1, r_end)
        if self.world_hsv:
            s = self.world_hsv.inputs["Saturation"]
            s.default_value = 1.0
            s.keyframe_insert("default_value", frame=f0)
            s.default_value = 0.25
            s.keyframe_insert("default_value", frame=f1)

    def restore(self, f0, f1, r_end=90.0):
        self._key(self.r2, f0, -5.0)
        self._key(self.r2, f1, r_end)
        if self.world_hsv:
            s = self.world_hsv.inputs["Saturation"]
            s.default_value = 0.25
            s.keyframe_insert("default_value", frame=f0)
            s.default_value = 1.0
            s.keyframe_insert("default_value", frame=f1)


def fog_material():
    m = bpy.data.materials.new("niebla")
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.55, 0.57, 0.62, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Alpha"].default_value = 0.35
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try:
            setattr(m, attr, val)
        except Exception:
            pass
    m["keep"] = 1
    return m


def fog_puffs(center, f_in0, f_in1, f_out0, f_out1, n=16, spread=9.0):
    rr = random.Random(4)
    fm = fog_material()
    c = Vector(center)
    for i in range(n):
        p = c + Vector((rr.uniform(-spread, spread), rr.uniform(-2, 6), rr.uniform(-1.5, 2.5)))
        o = sphere(f"bruma_puff{i}", rr.uniform(1.2, 2.4), p, "#8c9099", m=fm, seg=12)
        s = rr.uniform(0.8, 1.3)
        key(o, "scale", f_in0 + i * 3, (0, 0, 0))
        key(o, "scale", f_in1 + i * 3, (s, s, s * 0.7))
        key(o, "location", f_in0, p)
        key(o, "location", f_out0, p + Vector((rr.uniform(-2, 2), 0, rr.uniform(0, 1))))
        key(o, "scale", f_out0, (s, s, s * 0.7))
        key(o, "scale", f_out1, (0, 0, 0), interp="CONSTANT")


# ---------------------------------------------------------------- Don Bruma
class DonBruma:
    """Nube gris con cara de villano torpe. Mira hacia -Y."""

    def __init__(self, name="bruma", loc=(0, 0, 0)):
        self.name = name
        self.root = empty(name, loc)
        self.body = empty(name + "_body", (0, 0, 0), self.root)
        rr = random.Random(9)
        dark = L.plastic("#7f8592", 0.85)
        light = L.plastic("#a7adb8", 0.85)
        for k, (x, y, z, r) in enumerate([(0, 0, 0, 1.05), (-0.9, 0.1, -0.15, 0.8), (0.9, 0.1, -0.15, 0.8), (-0.45, 0.15, 0.55, 0.75),
                                          (0.5, 0.15, 0.6, 0.72), (0, 0.3, 0.85, 0.6), (-1.45, 0.2, -0.4, 0.5), (1.45, 0.2, -0.4, 0.5),
                                          (0, 0.2, -0.6, 0.8)]):
            sphere(name + "_puff", r, (x, y, z), light if k % 3 else dark, self.body, seg=18)
        f = empty(name + "_face", (0, -0.98, 0.05), self.body)
        self.face_e = f
        self.pupils = empty(name + "_pupils", (0, 0, 0), f)
        for sx in (-1, 1):
            w = sphere(name + "_eyewhite", 0.2, (0.3 * sx, 0, 0.18), "#ffffff", f, scale=(1, 0.45, 1.2), seg=14)
            p = sphere(name + "_pupil", 0.09, (0.3 * sx, -0.08, 0.16), "#151515", self.pupils, scale=(1, 0.5, 1.2), seg=12)
            box(name + "_glint", (0.04, 0.01, 0.04), (0.3 * sx + 0.03, -0.13, 0.22), "#ffffff", self.pupils, emit=0.6)
        self.brows = []
        for sx in (-1, 1):
            b = box(name + "_brow", (0.34, 0.06, 0.08), (0.3 * sx, -0.06, 0.48), "#3d4250", f, rot=(0, -0.45 * sx, 0), bevel=0.02)
            self.brows.append((b, sx))
        self.mouth = empty(name + "_mouth", (0, -0.05, -0.32), f)
        dmouth(name + "_mouthD", 0.36, 0.2, self.mouth, (0, 0, 0), color="#2b1d24")
        box(name + "_teeth", (0.5, 0.02, 0.05), (0, -0.016, -0.03), "#ffffff", self.mouth)
        box(name + "_tongue", (0.18, 0.02, 0.06), (0, -0.017, -0.13), "#e0566a", self.mouth)
        self.mouth.scale = (1, 1, 0.55)
        self.arms = []
        for sx in (-1, 1):
            a = empty(name + "_arm", (1.25 * sx, 0, 0.05), self.body)
            for k in range(3):
                sphere(name + "_wisp", 0.28 - k * 0.06, (0.32 * sx * (k + 1), 0, -0.1 * k), light, a, seg=12)
            self.arms.append((a, sx))
        for o in [self.root]:
            pass

    # expresiones
    FACES = {  # boca (x, z) y cejas (izquierda, derecha); z negativo = boca al revés (triste)
        "evil": ((1.0, 0.55), (-0.45, -0.45)), "laugh": ((1.1, 1.1), (-0.35, -0.35)), "happy": ((1.2, 0.9), (0.25, 0.25)),
        "wow": ((0.6, 1.4), (0.35, 0.35)), "chew": ((0.7, 0.3), (0.2, 0.2)), "sad": ((0.85, -0.5), (0.55, 0.55)),
        "hum": ((0.35, 0.45), (0.15, 0.15)), "confused": ((0.5, -0.25), (0.5, -0.3)), "sing": ((0.9, 1.25), (0.3, 0.3)),
        "angry": ((0.9, 0.35), (-0.6, -0.6)), "lost": ((0.4, -0.3), (0.5, 0.5)),
    }

    def face(self, f, expr):
        (mx, mz), (bl, br) = self.FACES[expr]
        key(self.mouth, "scale", f, (mx, 1, mz), interp="CONSTANT")
        for b, sx in self.brows:
            key(b, "rotation_euler", f, (bl if sx < 0 else br) * sx, index=1, interp="CONSTANT")

    def tear(self, f, side=1):
        t = sphere(self.name + "_lagrima", 0.07, (0.3 * side, -1.05, -0.05), "#6fc8ff", self.body, scale=(1, 0.6, 1.4), seg=10, emit=0.3)
        t["keep"] = 1
        key(t, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        key(t, "scale", f, (1, 0.6, 1.4))
        key(t, "location", f, (0.3 * side, -1.05, -0.05), interp="LINEAR")
        key(t, "location", f + 24, (0.34 * side, -1.08, -1.0), interp="LINEAR")
        key(t, "scale", f + 24, (0, 0, 0), interp="CONSTANT")

    def talk(self, f0, f1, after="evil", big=1.0):
        f = f0
        while f < f1:
            key(self.mouth, "scale", f, (1.05, 1, _rng.uniform(0.9, 1.4) * big), interp="LINEAR")
            key(self.mouth, "scale", f + 2, (1.0, 1, _rng.uniform(0.3, 0.55)), interp="LINEAR")
            f += _rng.choice((4, 5, 6))
        self.face(f1, after)

    def laugh(self, f0, f1, amp=0.07):
        f, s = f0, 1
        while f < f1:
            key(self.body, "scale", f, (1 + amp * s, 1 + amp * s, 1 - amp * s), interp="BEZIER")
            s = -s
            f += 4
        key(self.body, "scale", f1, (1, 1, 1))

    def bob(self, f0, f1, amp=0.18, period=40):
        f = f0
        while f <= f1:
            key(self.body, "location", f, (0, 0, amp * math.sin(2 * math.pi * (f - f0) / period)), interp="BEZIER")
            f += period // 4

    def wave_arms(self, f0, f1, period=12, amp=0.5):
        f, s = f0, 1
        while f < f1:
            for a, sx in self.arms:
                key(a, "rotation_euler", f, amp * s * sx, index=1, interp="BEZIER")
            s = -s
            f += period // 2
        for a, sx in self.arms:
            key(a, "rotation_euler", f1, 0.0, index=1)

    def look(self, f, dx=0.0, dz=0.0):
        key(self.pupils, "location", f, (dx, 0, dz), interp="BEZIER")

    def blinks(self, f0, f1):
        f = f0 + 30
        while f < f1:
            key(self.pupils, "scale", f, (1, 1, 1), interp="LINEAR")
            key(self.pupils, "scale", f + 2, (1, 1, 0.1), interp="LINEAR")
            key(self.pupils, "scale", f + 4, (1, 1, 1), interp="LINEAR")
            f += _rng.randint(70, 120)


# ---------------------------------------------------------------- ventilador de Mora
class Fan:
    def __init__(self, name="fan", loc=(0, 0, 0), yaw=0.0):
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        r = self.root
        box(name + "_base", (1.1, 0.9, 0.25), (0, 0, 0.18), L.plastic("#7d5fd6"), r, bevel=0.05)
        for sx in (-1, 1):
            for sy in (-1, 1):
                cyl(name + "_wheel", 0.12, 0.08, (0.45 * sx, 0.35 * sy, 0.1), "#2b2b2b", r, rot=(0, math.pi / 2, 0), verts=12)
        cyl(name + "_pole", 0.08, 1.5, (0, 0, 1.0), L.plastic("#b8bcc4", 0.3), r, verts=12)
        head = empty(name + "_head", (0, 0, 1.85), r)
        cyl(name + "_motor", 0.28, 0.5, (0, 0.25, 0), L.plastic("#ffd23f"), head, rot=(math.pi / 2, 0, 0), verts=20)
        torus(name + "_cage", 0.95, 0.04, (0, -0.1, 0), L.plastic("#7d5fd6"), head, rot=(math.pi / 2, 0, 0), major=32, minor=6)
        for k in range(6):
            box(name + "_spoke", (1.9, 0.03, 0.03), (0, -0.12, 0), L.plastic("#7d5fd6"), head, rot=(0, k * math.pi / 6, 0))
        self.hub = empty(name + "_hub", (0, -0.05, 0), head)
        cyl(name + "_cap", 0.14, 0.1, (0, -0.06, 0), L.plastic("#e8322e"), self.hub, rot=(math.pi / 2, 0, 0), verts=16)
        for k in range(4):
            b = box(name + "_blade", (0.32, 0.04, 0.8), (0, 0, 0.45), L.plastic("#4fd1ff", 0.3), self.hub, bevel=0.04)
            b.parent = None
            piv = empty(name + "_bp", (0, 0, 0), self.hub)
            piv.rotation_euler = (0, k * math.pi / 2, 0)
            b.parent = piv
            b.location = (0, 0, 0.45)
            b.rotation_euler = (0, 0.35, 0)
        cyl(name + "_switch", 0.06, 0.06, (0.4, -0.46, 0.3), "#e8322e", r, rot=(math.pi / 2, 0, 0), verts=10)

    def spin(self, f0, f1, turns_per_s=4.0):
        key(self.hub, "rotation_euler", f0, 0.0, index=1, interp="LINEAR")
        key(self.hub, "rotation_euler", f1, 2 * math.pi * turns_per_s * (f1 - f0) / 30.0, index=1, interp="LINEAR")


# ---------------------------------------------------------------- confeti y frutas
def confetti(name, f, center, n=160, power=1.0):
    rr = random.Random(f)
    c = Vector(center)
    cols = ["#e8322e", "#ffd23f", "#1f6fd1", "#2eae5a", "#ff7b1c", "#ff4f7b", "#c86bff", "#4fd1ff"]
    mats = [L.plastic(x, 0.4) for x in cols]
    for i in range(n):
        o = box(f"{name}{i}", (0.14, 0.02, 0.09), c, cols[i % len(cols)], m=mats[i % len(mats)])
        o["keep"] = 1
        o.scale = (0, 0, 0)
        key(o, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        key(o, "scale", f, (1, 1, 1), interp="LINEAR")
        th = rr.uniform(0, 2 * math.pi)
        ph = rr.uniform(-0.3, 1.2)
        sp = rr.uniform(4, 11) * power
        v = Vector((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph) - 0.5, math.sin(ph))) * sp
        for k, t in enumerate((0, 0.25, 0.5, 0.9, 1.4, 2.0)):
            p = c + v * t * (1 - 0.25 * t) + Vector((0, 0, -2.2 * t * t))
            p.z = max(p.z, 0.02)
            key(o, "location", f + int(t * 30), p, interp="BEZIER")
            key(o, "rotation_euler", f + int(t * 30), (rr.uniform(0, 6), rr.uniform(0, 6), rr.uniform(0, 6)), interp="BEZIER")
        key(o, "scale", f + 70, (1, 1, 1))
        key(o, "scale", f + 85, (0, 0, 0), interp="CONSTANT")


def mango(name, loc):
    o = sphere(name, 0.2, loc, "#ffa21f", scale=(1, 0.85, 0.85), seg=14, rough=0.35)
    leaf = box(name + "_hoja", (0.06, 0.16, 0.02), (0, 0.06, 0.2), "#3faa3a", o, rot=(0.6, 0, 0))
    return o


def peel(name, loc):
    r = empty(name, loc)
    for k in range(3):
        box(name + "_tira", (0.12, 0.42, 0.03), (0, 0, 0.015), "#ffc21f", r, rot=(0, 0, k * 2.1), bevel=0.01)
    return r
