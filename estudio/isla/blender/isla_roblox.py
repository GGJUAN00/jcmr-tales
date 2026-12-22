"""Personajes estilo Roblox (R6): torso, brazos y piernas del mismo ancho, cabeza cilíndrica redondeada y cara plana
tipo calcomanía con expresiones. Misma interfaz de movimiento que Avatar (place, move, arms, cheer, look...)."""
import bpy, math, random
from isla_lib import Avatar, box, sphere, cyl, torus, empty, link, key, _rng, SKIN
import isla_faces as FACES
import isla_look as L

ALL = []  # todos los personajes creados (para hornear sus caras al final)


def _head_mesh(name, r, h, mat, parent, loc):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=h)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    o.parent = parent
    o.location = loc
    b = o.modifiers.new("bev", "BEVEL")
    b.width = 0.085
    b.segments = 5
    b.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth()
    return o


class RobloxAvatar(Avatar):
    W = 0.84      # ancho del torso (2 "studs")
    U = 0.42      # 1 stud

    def __init__(self, name, shirt, pants, skin=SKIN, shoes="#2b2b2b", loc=(0, 0, 0), yaw=0.0, scale=1.0,
                 tshirt=False, shorts=False, skirt=None):
        self.name = name
        U, W = self.U, self.W
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (scale,) * 3
        r = self.root
        skin_m = L.plastic(skin, 0.45)
        self.torso = box(name + "_torso", (W, U, W), (0, 0, W + U), shirt, r, bevel=0.02)
        self.neck = empty(name + "_neck", (0, 0, 2 * W), r)
        hr, hh = 0.31, 0.62
        self.head = _head_mesh(name + "_head", hr, hh, skin_m, self.neck, (0, 0, hh / 2 + 0.01))
        fm, mp = FACES.face_material(name + "_cara", skin)
        FACES.face_patch(name + "_face", hr + 0.004, 74, -0.215, 0.215, self.head, fm)
        self.track = FACES.FaceTrack(mp, fm)
        self.hips, self.shoulders = [], []
        for sx in (-1, 1):
            hp = empty(name + "_hip", (U / 2 * sx, 0, W), r)
            if skirt is not None:
                pass
            elif shorts:
                box(name + "_leg", (U, U, 0.34), (0, 0, -0.17), pants, hp, bevel=0.015)
                box(name + "_shin", (U * 0.995, U * 0.995, W - 0.34), (0, 0, -0.34 - (W - 0.34) / 2), skin_m, hp, bevel=0.015)
            else:
                box(name + "_leg", (U, U, W), (0, 0, -W / 2), pants, hp, bevel=0.015)
            box(name + "_shoe", (U + 0.01, U + 0.04, 0.12), (0, -0.02, -W + 0.06), shoes, hp, bevel=0.02)
            self.hips.append(hp)
            sh = empty(name + "_shoulder", ((W / 2 + U / 2) * sx, 0, 2 * W - 0.06), r)
            if tshirt:
                box(name + "_sleeve", (U, U, 0.32), (0, 0, -0.1), shirt, sh, bevel=0.015)
                box(name + "_arm", (U * 0.995, U * 0.995, W - 0.32), (0, 0, -0.26 - (W - 0.32) / 2), skin_m, sh, bevel=0.015)
            else:
                box(name + "_arm", (U, U, W), (0, 0, -W / 2 + 0.06), shirt, sh, bevel=0.015)
            self.shoulders.append(sh)
        if skirt is not None:
            box(name + "_skirt", (W + 0.06, U + 0.08, W * 0.9), (0, 0, W * 0.55), skirt, r, bevel=0.03)
            for sx in (-1, 1):
                box(name + "_leg", (U * 0.9, U * 0.9, 0.2), (0, 0, -W + 0.2), skin_m, self.hips[(sx + 1) // 2])
        self.mouth = None
        ALL.append(self)

    def place(self, f, loc, yaw=None):
        super().place(f, loc, yaw)
        if hasattr(self.track, "corte"):
            self.track.corte(f)

    def look(self, f, yaw=0.0, pitch=0.0, dur=6):
        super().look(f, yaw, pitch, dur)
        if hasattr(self.track, "mira"):
            self.track.mira(f, yaw, pitch, dur)

    # --- cara ---
    def face(self, f, expr=None, eyes=None, mouth=None):
        self.track.set(f, eyes=eyes, mouth=mouth, expr=expr)

    def talk(self, f0, f1, expr_after=None):
        self.track.talk(f0, f1)
        if expr_after:
            self.face(f1, expr_after)

    def blinks(self, f0, f1):
        self.track.blinks(f0, f1, _rng)

    def bake(self, end):
        self.track.bake(end, _rng)
        if hasattr(self.track, "corte"):
            import isla_cara
            isla_cara.suaviza_cuerpo(self, end, self.track.cortes)


def bake_all(end):
    for a in ALL:
        a.bake(end)


# ---------------------------------------------------------------- accesorios (cabeza: radio 0.31, alto 0.62)
def cap(av, color, backwards=True, hair="#3b2414"):
    h = av.head
    cyl(av.name + "_cap", 0.33, 0.2, (0, 0, 0.25), color, h, verts=32, smooth=True)
    sphere(av.name + "_capdome", 0.33, (0, 0, 0.33), color, h, scale=(1, 1, 0.42), seg=24)
    box(av.name + "_visor", (0.5, 0.36, 0.05), (0, 0.42 if backwards else -0.42, 0.2), color, h, bevel=0.02)
    cyl(av.name + "_capbutton", 0.04, 0.03, (0, 0, 0.47), "#ffffff", h, verts=10)
    for sx in (-1, 1):
        box(av.name + "_tuft", (0.07, 0.22, 0.14), (0.31 * sx, 0.06, 0.12), hair, h, bevel=0.02)


def hair(av, style, color):
    h = av.head
    n = av.name
    if style == "bob_buns":
        sphere(n + "_hairtop", 0.335, (0, 0.01, 0.2), color, h, scale=(1, 1, 0.55), seg=24)
        box(n + "_hairback", (0.66, 0.24, 0.5), (0, 0.2, 0.02), color, h, bevel=0.1)
        box(n + "_fringe", (0.6, 0.12, 0.12), (0, -0.26, 0.24), color, h, bevel=0.05)
        for sx in (-1, 1):
            sphere(n + "_bun", 0.16, (0.3 * sx, 0.12, 0.36), color, h, seg=16)
            cyl(n + "_scrunchie", 0.09, 0.05, (0.24 * sx, 0.12, 0.31), "#ff6fa8", h, rot=(0, math.pi / 2, 0), verts=16)
    elif style == "spiky":
        sphere(n + "_hairbase", 0.33, (0, 0.02, 0.2), color, h, scale=(1, 1, 0.5), seg=20)
        rr = random.Random(3)
        for k in range(9):
            a = k * 2 * math.pi / 9
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.12, depth=0.28,
                                            location=(0.18 * math.sin(a), 0.18 * math.cos(a) + 0.03, 0.38))
            o = bpy.context.active_object
            o.name = n + "_spike"
            o.data.materials.append(L.plastic(color, 0.5) if isinstance(color, str) else color)
            o.parent = h
            o.rotation_euler = (0.5 * math.cos(a), -0.5 * math.sin(a), rr.uniform(0, 1))
    elif style == "short":
        sphere(n + "_hairtop", 0.335, (0, 0.03, 0.19), color, h, scale=(1, 1, 0.5), seg=24)
        box(n + "_hairback", (0.6, 0.16, 0.3), (0, 0.22, 0.08), color, h, bevel=0.07)
    elif style == "granny":
        sphere(n + "_hairtop", 0.34, (0, 0.03, 0.18), color, h, scale=(1, 1, 0.55), seg=24)
        box(n + "_hairback", (0.64, 0.2, 0.4), (0, 0.2, 0.04), color, h, bevel=0.09)
        sphere(n + "_bun", 0.17, (0, 0.2, 0.46), color, h, seg=16)
    elif style == "long":
        sphere(n + "_hairtop", 0.335, (0, 0.01, 0.2), color, h, scale=(1, 1, 0.55), seg=24)
        box(n + "_hairback", (0.68, 0.22, 0.78), (0, 0.2, -0.12), color, h, bevel=0.1)
        box(n + "_fringe", (0.6, 0.1, 0.1), (0, -0.27, 0.25), color, h, bevel=0.04)


def glasses(av, color="#2b2b2b", round_=True):
    for sx in (-1, 1):
        torus(av.name + "_lens", 0.095, 0.018, (0.135 * sx, -0.325, 0.07), color, av.head, rot=(math.pi / 2, 0, 0),
              major=20 if round_ else 4, minor=6)
    box(av.name + "_bridge", (0.07, 0.02, 0.02), (0, -0.33, 0.085), color, av.head)


def backpack(av, color, pocket="#ffb347", strap="#d9611a"):
    t = av.torso
    box(av.name + "_bag", (0.66, 0.3, 0.7), (0, 0.36, 0.0), color, t, bevel=0.08)
    box(av.name + "_bagpocket", (0.46, 0.1, 0.28), (0, 0.54, -0.14), pocket, t, bevel=0.04)
    for sx in (-1, 1):
        box(av.name + "_strap", (0.08, 0.02, 0.62), (0.22 * sx, -0.215, 0.05), strap, t)
    for k in range(3):  # cascabeles colgando del morral
        sphere(av.name + "_bell", 0.055, (-0.22 + k * 0.22, 0.52, -0.36), "#f2c14e", t, rough=0.25, seg=12)


def shirt_star(av, band="#ffd23f"):
    t = av.torso
    box(av.name + "_band", (0.845, 0.425, 0.12), (0, 0, 0.1), band, t)
    for k in range(5):
        a = k * 2 * math.pi / 5
        box(av.name + "_star", (0.05, 0.02, 0.12), (0.2 + math.sin(a) * 0.05, -0.216, -0.16 + math.cos(a) * 0.05), "#ffffff", t, rot=(0, a, 0))


def overalls(av, color, button="#ffd23f"):
    t = av.torso
    box(av.name + "_bib", (0.52, 0.43, 0.42), (0, 0, -0.21), color, t)
    for sx in (-1, 1):
        box(av.name + "_ostrap", (0.1, 0.43, 0.44), (0.2 * sx, 0, 0.2), color, t)
        cyl(av.name + "_button", 0.035, 0.02, (0.2 * sx, -0.222, 0.0), button, t, rot=(math.pi / 2, 0, 0), verts=12)
    box(av.name + "_opocket", (0.26, 0.02, 0.16), (0, -0.222, -0.2), color, t, bevel=0.01)


def toolbelt(av):
    t = av.torso
    box(av.name + "_belt", (0.86, 0.44, 0.09), (0, 0, -0.38), "#7a4b2a", t)
    box(av.name + "_buckle", (0.12, 0.02, 0.08), (0, -0.225, -0.38), "#e0b040", t)
    box(av.name + "_tool", (0.08, 0.06, 0.2), (0.3, -0.25, -0.44), "#b8bcc4", t)


def tank(av, color):
    """Camiseta sin mangas (Pacho): hombros de piel."""
    t = av.torso
    box(av.name + "_tanknum", (0.3, 0.02, 0.3), (0, -0.216, 0.05), "#ffffff", t)
    box(av.name + "_tanknum2", (0.08, 0.025, 0.22), (0, -0.218, 0.05), color, t)


def shawl(av, color, fringe="#ffffff"):
    t = av.torso
    box(av.name + "_shawl", (0.9, 0.46, 0.3), (0, 0, 0.3), color, t, bevel=0.04)
    box(av.name + "_shawlfront", (0.5, 0.05, 0.36), (0, -0.23, 0.08), color, t, rot=(0, 0, 0))
    for k in range(7):
        box(av.name + "_fringe", (0.03, 0.02, 0.1), (-0.24 + k * 0.08, -0.25, -0.12), fringe, t)


def apron(av, cloth):
    box(av.name + "_apron", (0.6, 0.02, 0.8), (0, -0.222, -0.22), cloth, av.torso)


def sombrero(av):
    h = av.head
    cyl(av.name + "_brim", 0.6, 0.04, (0, 0, 0.29), L.stripes("#f3e6c4", "#1e1e1e", 7.0, "X"), h, verts=32)
    cyl(av.name + "_crown", 0.33, 0.3, (0, 0, 0.45), L.stripes("#f3e6c4", "#1e1e1e", 9.0, "Z"), h, verts=24)


def fisher_hat(av, color):
    h = av.head
    cyl(av.name + "_fhbrim", 0.46, 0.04, (0, 0, 0.28), color, h, verts=24)
    cyl(av.name + "_fhtop", 0.33, 0.22, (0, 0, 0.4), color, h, verts=24, smooth=True)


def mustache(av, color="#3b2414"):
    box(av.name + "_stache", (0.2, 0.03, 0.05), (0, -0.33, -0.06), color, av.head, bevel=0.015)


# ---------------------------------------------------------------- el elenco
def make_tico(loc=(0, 0, 0), yaw=0.0):
    a = RobloxAvatar("Tico", L.plastic("#2f6fdc", 0.4), L.plastic("#24324f", 0.45), loc=loc, yaw=yaw, tshirt=True, shorts=True,
                     shoes=L.plastic("#ff7b1c", 0.4))
    shirt_star(a)
    cap(a, L.plastic("#ff7b1c", 0.4))
    backpack(a, L.plastic("#ff7b1c", 0.4))
    return a


def make_mora(loc=(0, 0, 0), yaw=0.0):
    a = RobloxAvatar("Mora", L.plastic("#ffe066", 0.4), L.plastic("#5b3fa8", 0.45), skin="#c98b5a", loc=loc, yaw=yaw, tshirt=True,
                     shoes=L.plastic("#e8322e", 0.4))
    overalls(a, L.plastic("#7d5fd6", 0.45))
    glasses(a)
    hair(a, "bob_buns", "#2a1a12")
    toolbelt(a)
    return a


def make_pacho(loc=(0, 0, 0), yaw=0.0):
    a = RobloxAvatar("Pacho", L.plastic("#e8322e", 0.4), L.plastic("#3a3a46", 0.45), skin="#a86b45", loc=loc, yaw=yaw, tshirt=True,
                     shorts=True, shoes=L.plastic("#f2f2f2", 0.4), scale=1.12)
    tank(a, "#e8322e")
    hair(a, "spiky", "#1c1209")
    return a


def make_abuela(loc=(0, 0, 0), yaw=0.0):
    a = RobloxAvatar("Abuela", L.plastic("#2eae5a", 0.5), L.plastic("#3d2a52", 0.5), skin="#e8b07a", loc=loc, yaw=yaw,
                     shoes=L.plastic("#6b4022", 0.5), skirt=L.checker("#7a3fb0", "#5a2a88", 10))
    shawl(a, L.plastic("#c86bff", 0.6))
    hair(a, "granny", "#d8d8d8")
    glasses(a, "#8a6a2a")
    return a


FISH = [("#1f6fd1", "#ffffff"), ("#e8322e", "#ffffff"), ("#2eae5a", "#ffd23f")]


def make_fisher(i, loc=(0, 0, 0), yaw=0.0):
    c1, c2 = FISH[i % 3]
    a = RobloxAvatar(f"pescador{i}", L.stripes(c1, c2, 7, "Z"), L.plastic("#3b3b4a", 0.5), skin=["#a86b45", "#e8b07a", "#8d5a3b"][i % 3],
                     loc=loc, yaw=yaw, shoes=L.plastic("#3b2a20", 0.5))
    fisher_hat(a, L.plastic(["#ffd23f", "#f3e6c4", "#ff7b1c"][i % 3], 0.6))
    if i % 2 == 0:
        mustache(a)
    return a


KIDS = [("#ff4f7b", "#1d3557", "#f3c48c", "long", "#5a3418"), ("#06d6a0", "#264653", "#8d5a3b", "short", "#1c1209"),
        ("#ffd23f", "#3d405b", "#c98b5a", "bob_buns", "#7a4b2a"), ("#4fd1ff", "#22223b", "#e8b07a", "short", "#c9a227"),
        ("#c86bff", "#073b4c", "#a86b45", "long", "#1c1209"), ("#ff7b1c", "#1d3557", "#f3c48c", "spiky", "#3b2414")]


def make_kid(i, loc=(0, 0, 0), yaw=0.0):
    sh, pa, sk, hs, hc = KIDS[i % len(KIDS)]
    a = RobloxAvatar(f"nino{i}", L.plastic(sh, 0.4), L.plastic(pa, 0.45), skin=sk, loc=loc, yaw=yaw, tshirt=True, shorts=(i % 2 == 1),
                     shoes=L.plastic(["#f2f2f2", "#e8322e", "#1f6fd1"][i % 3], 0.4), scale=0.95)
    hair(a, hs, hc)
    return a


VEND = [("#2a9d8f", "#264653", "#c98b5a"), ("#e76f51", "#3d405b", "#8d5a3b"), ("#8338ec", "#22223b", "#f3c48c"),
        ("#f4a261", "#1d3557", "#a86b45"), ("#06d6a0", "#073b4c", "#e8b07a")]


def make_vendor(i, loc=(0, 0, 0), yaw=0.0):
    sh, pa, sk = VEND[i % 5]
    a = RobloxAvatar(f"vendedor{i}", L.stripes(sh, "#ffffff", 6, "Z") if i % 2 else L.plastic(sh, 0.45), L.plastic(pa, 0.5), skin=sk,
                     loc=loc, yaw=yaw, tshirt=(i % 2 == 0))
    if i in (0, 3):
        sombrero(a)
    else:
        hair(a, "short" if i != 2 else "long", ["#1c1209", "#3b2414", "#5a3418"][i % 3])
    if i in (1, 4):
        apron(a, L.checker("#e8322e", "#ffffff", 14))
    if i == 1:
        mustache(a)
    return a
