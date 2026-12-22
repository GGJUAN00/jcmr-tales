"""Personajes estilo Roblox, versión 2.

Lo que cambia frente a isla_roblox.RobloxAvatar:
- La ropa es una textura dibujada (como las plantillas de camisa y pantalón de Roblox): sombreado pintado, cierres,
  bolsillos, costuras, cordones, logos, rayas en las mangas y tenis con suela.
- Las manos son un bloque de piel al final de la manga, como en Roblox.
- El pelo son mechones gruesos (no una esfera lisa).
Misma interfaz de movimiento (place, move, arms, cheer, look, face, talk, blinks...)."""
import bpy, math, random
import numpy as np
from isla_lib import empty, link, sphere, cyl, box, SKIN, rgb
import isla_faces as FACES
import isla_pelo as PELO
import isla_elenco as EL
import isla_look as L
from isla_roblox import RobloxAvatar, ALL, _head_mesh

U, W = 0.42, 0.84
TEX = 384  # pixeles por cara del atlas


# ---------------------------------------------------------------- caja con UV en atlas (frente, atrás, izq, der, arriba, abajo)
REG = {"front": (0, 1), "back": (1, 2), "left": (2, 3), "right": (3, 4), "top": (4, 5), "bottom": (5, 6)}


def ubox(name, size, loc, material, parent=None, bevel=0.012):
    sx, sy, sz = size
    x, y, z = sx / 2, sy / 2, sz / 2
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    # caras con orden de vértices (abajo-izq, abajo-der, arriba-der, arriba-izq) mirando la cara desde fuera
    faces = {"front": (0, 1, 5, 4), "back": (2, 3, 7, 6), "left": (3, 0, 4, 7), "right": (1, 2, 6, 5),
             "top": (4, 5, 6, 7), "bottom": (3, 2, 1, 0)}
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], list(faces.values()))
    uvl = me.uv_layers.new(name="UVMap")
    corners = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for poly, reg in zip(me.polygons, faces.keys()):
        a, b = REG[reg]
        for k, li in enumerate(poly.loop_indices):
            u, w = corners[k]
            uvl.data[li].uv = ((a + u) / 6, w)
    me.materials.append(material)
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    o.location = loc
    if bevel:
        bv = o.modifiers.new("bev", "BEVEL")
        bv.width = bevel
        bv.segments = 2
        bv.limit_method = "NONE"
        try:
            bv.harden_normals = False
        except Exception:
            pass
    return o


# ---------------------------------------------------------------- pintura de texturas (numpy)
def _hex(c):
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)


class Canvas:
    """Una cara de TEX x TEX; x de 0 a 1 izq->der, y de 0 a 1 abajo->arriba."""

    def __init__(self, base, grain=0.035, seed=0):
        n = TEX
        self.y, self.x = np.mgrid[0:n, 0:n].astype(np.float32) / n
        self.y = self.y[::-1].copy()
        self.c = np.ones((n, n, 3), np.float32) * _hex(base)
        rr = np.random.default_rng(seed)
        self.c *= 1 + (rr.random((n, n, 1)).astype(np.float32) - 0.5) * grain  # grano de tela

    def rect(self, x0, y0, x1, y1, col, a=1.0):
        m = (self.x >= x0) & (self.x <= x1) & (self.y >= y0) & (self.y <= y1)
        self.c[m] = self.c[m] * (1 - a) + _hex(col) * a
        return self

    def line(self, pts, th, col, a=1.0):
        d = np.full(self.x.shape, 9.0, np.float32)
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            vx, vy = x1 - x0, y1 - y0
            t = np.clip(((self.x - x0) * vx + (self.y - y0) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(self.x - (x0 + t * vx), self.y - (y0 + t * vy)))
        m = d <= th
        self.c[m] = self.c[m] * (1 - a) + _hex(col) * a
        return self

    def ell(self, cx, cy, rx, ry, col, a=1.0):
        m = ((self.x - cx) / rx) ** 2 + ((self.y - cy) / ry) ** 2 <= 1
        self.c[m] = self.c[m] * (1 - a) + _hex(col) * a
        return self

    def shade(self, top=0.08, bottom=0.18, sides=0.12):
        """Sombreado pintado como en las plantillas de Roblox: más oscuro abajo y en los bordes."""
        f = 1 + top * self.y - bottom * (1 - self.y) ** 2
        f -= sides * (np.abs(self.x - 0.5) * 2) ** 3
        self.c *= f[..., None]
        return self

    def folds(self, n=3, a=0.07, seed=1):
        rr = random.Random(seed)
        for _ in range(n):
            x0 = rr.uniform(0.15, 0.85)
            y0 = rr.uniform(0.15, 0.55)
            self.line([(x0, y0), (x0 + rr.uniform(-0.12, 0.12), y0 + rr.uniform(0.12, 0.25))], 0.012, "#000000", a)
        return self

    def stitch(self, pts, col="#000000", a=0.35):
        """Costura punteada."""
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            k = int(max(abs(x1 - x0), abs(y1 - y0)) / 0.03)
            for i in range(0, k, 2):
                t0, t1 = i / k, (i + 1) / k
                self.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], 0.004, col, a)
        return self


def _atlas_material(name, regions, rough=0.55):
    """regions: dict cara -> Canvas. Devuelve un material con la textura armada."""
    n = TEX
    buf = np.ones((n, 6 * n, 4), np.float32)
    for reg, (a, _) in REG.items():
        cv = regions.get(reg) or regions.get("side") or regions["front"]
        buf[:, a * n:(a + 1) * n, :3] = np.clip(cv.c, 0, 1)[::-1]
    img = bpy.data.images.new(name, 6 * n, n, alpha=False)
    # numpy en sRGB -> la imagen es sRGB (se deja así)
    img.pixels.foreach_set(buf.ravel())
    img.pack()
    m, nt, b = L._new(name)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    tx.interpolation = "Linear"
    uv = nt.nodes.new("ShaderNodeUVMap")
    nt.links.new(uv.outputs["UV"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    L._set(b, rough, 0.45, coat=0.08)
    mean = buf[:, :n, :3].reshape(-1, 3).mean(0)
    m.diffuse_color = (*[float(v) for v in mean], 1)
    return m


# ---------------------------------------------------------------- prendas
def shirt_tex(style, c1, c2="#ffffff", accent="#ffd23f", seed=0):
    """Torso. Estilos: tee, logo, hoodie, jacket, stripes, polo, dress, vest, uniform."""
    f, bk, sd, tp = Canvas(c1, seed=seed), Canvas(c1, seed=seed + 1), Canvas(c1, seed=seed + 2), Canvas(c1, seed=seed + 3)
    if style == "stripes":
        for cv in (f, bk, sd):
            for k in range(5):
                cv.rect(0, 0.08 + k * 0.19, 1, 0.08 + k * 0.19 + 0.085, c2)
    if style == "jacket":  # chaqueta abierta con camiseta debajo
        f.rect(0.36, 0, 0.64, 1, c2).shade(0.05, 0.1, 0)
        f.line([(0.36, 0), (0.36, 1)], 0.008, "#2a2a2a").line([(0.64, 0), (0.64, 1)], 0.008, "#2a2a2a")
        for k in range(14):  # dientes del cierre
            yy = 0.04 + k * 0.068
            f.rect(0.33, yy, 0.355, yy + 0.02, "#c9ccd2").rect(0.645, yy + 0.034, 0.67, yy + 0.054, "#c9ccd2")
        f.rect(0.0, 0.0, 1, 0.07, accent, 0.9)  # pretina
        f.rect(0.08, 0.12, 0.28, 0.32, "#000000", 0.12).rect(0.72, 0.12, 0.92, 0.32, "#000000", 0.12)  # bolsillos
        f.line([(0.43, 0.98), (0.45, 0.72)], 0.008, "#f2f2f2").line([(0.57, 0.98), (0.55, 0.72)], 0.008, "#f2f2f2")
        f.ell(0.5, 0.55, 0.08, 0.06, accent, 0.9)  # logo de la camiseta
    if style == "hoodie":
        f.rect(0.25, 0.08, 0.75, 0.34, "#000000", 0.14).stitch([(0.25, 0.34), (0.75, 0.34)])  # bolsillo canguro
        f.line([(0.42, 1.0), (0.4, 0.66)], 0.01, "#f2f2f2").line([(0.58, 1.0), (0.6, 0.66)], 0.01, "#f2f2f2")
        f.ell(0.4, 0.65, 0.018, 0.018, "#f2f2f2").ell(0.6, 0.65, 0.018, 0.018, "#f2f2f2")
        f.ell(0.5, 0.52, 0.11, 0.08, accent, 0.95).ell(0.5, 0.52, 0.06, 0.04, c2, 0.95)
        f.rect(0, 0, 1, 0.06, "#000000", 0.15)
        bk.ell(0.5, 0.95, 0.42, 0.22, "#000000", 0.22)  # capucha en la espalda
    if style == "logo":
        f.ell(0.5, 0.6, 0.18, 0.14, c2, 0.95)
        star = [(0.5 + 0.12 * math.sin(k * 4 * math.pi / 5), 0.6 + 0.09 * math.cos(k * 4 * math.pi / 5)) for k in range(6)]
        f.line(star, 0.014, accent)
    if style == "polo":
        f.rect(0.44, 0.62, 0.56, 1, "#000000", 0.08).ell(0.5, 0.82, 0.015, 0.015, "#f2f2f2").ell(0.5, 0.7, 0.015, 0.015, "#f2f2f2")
        f.line([(0.28, 1), (0.44, 0.86), (0.5, 0.96), (0.56, 0.86), (0.72, 1)], 0.02, c2)
    if style == "vest":  # chaleco de portero / uniforme
        f.rect(0.4, 0, 0.6, 1, c2)
        f.line([(0.4, 1), (0.5, 0.7), (0.6, 1)], 0.03, accent)
        for k in range(4):
            f.ell(0.5, 0.15 + k * 0.15, 0.018, 0.018, "#d9b44a")
        f.rect(0.1, 0.55, 0.28, 0.6, accent)  # placa
    if style == "uniform":  # colegio: camisa blanca + corbata
        f.line([(0.5, 1), (0.47, 0.82), (0.5, 0.25), (0.53, 0.82), (0.5, 1)], 0.03, accent)
        f.line([(0.3, 1), (0.45, 0.9)], 0.02, "#000000", 0.2).line([(0.7, 1), (0.55, 0.9)], 0.02, "#000000", 0.2)
        f.rect(0.68, 0.6, 0.85, 0.75, "#000000", 0.1)
    if style == "dress":
        f.rect(0, 0.0, 1, 0.42, c2).line([(0, 0.42), (1, 0.42)], 0.01, "#000000", 0.25)
        for k in range(6):
            f.ell(0.1 + k * 0.16, 0.2, 0.03, 0.03, accent)
    if style in ("tee", "logo", "uniform", "polo", "stripes"):
        f.line([(0.32, 1), (0.5, 0.9), (0.68, 1)], 0.014, "#000000", 0.3)  # cuello
    for cv in (f, bk, sd):
        cv.folds(3, 0.06, seed).shade()
    tp.shade(0, 0, 0)
    return _atlas_material(f"camisa_{style}_{c1}", {"front": f, "back": bk, "side": sd, "top": tp})


def sleeve_tex(c1, style="plain", c2="#ffffff", seed=0):
    sd = Canvas(c1, seed=seed)
    if style == "stripes2":  # dos rayas a lo largo de la manga
        sd.rect(0.3, 0, 0.42, 1, c2).rect(0.58, 0, 0.7, 1, c2)
    if style == "stripes":
        for k in range(5):
            sd.rect(0, 0.08 + k * 0.19, 1, 0.16 + k * 0.19, c2)
    if style == "cuff":
        sd.rect(0, 0, 1, 0.12, "#000000", 0.18)
    sd.folds(2, 0.06, seed + 4).shade(0.05, 0.14, 0.12)
    return _atlas_material(f"manga_{style}_{c1}", {"front": sd})


def pants_tex(style, c1, c2="#ffffff", shoe="#f2f2f2", sole="#ffffff", seed=0, shoe_h=0.14):
    """Pierna completa (incluye el tenis pintado abajo). Estilos: jeans, joggers, shorts, skirt, formal."""
    f, s = Canvas(c1, 0.06, seed), Canvas(c1, 0.06, seed + 1)
    for cv, front in ((f, True), (s, False)):
        if style == "jeans":
            cv.stitch([(0.12, 1), (0.12, 0.2)], "#e6b45a", 0.5).stitch([(0.88, 1), (0.88, 0.2)], "#e6b45a", 0.5)
            if front:
                cv.line([(0.15, 0.98), (0.4, 0.8), (0.45, 1.0)], 0.01, "#000000", 0.25)  # bolsillo
            cv.rect(0, shoe_h, 1, shoe_h + 0.07, "#ffffff", 0.15)  # dobladillo
            # desgaste claro en la rodilla
            cv.ell(0.5, 0.55, 0.3, 0.12, "#ffffff", 0.08)
        if style == "joggers":
            if not front:
                cv.rect(0.42, shoe_h, 0.58, 1, c2)
            cv.rect(0, shoe_h, 1, shoe_h + 0.08, "#000000", 0.22)
        if style == "formal":
            cv.line([(0.5, 1), (0.5, shoe_h)], 0.006, "#000000", 0.25)
        cv.folds(3, 0.07, seed + 2).shade(0.06, 0.12, 0.1)
        if shoe_h <= 0:
            continue
        # tenis
        cv.rect(0, 0, 1, shoe_h, shoe).rect(0, 0, 1, shoe_h * 0.32, sole)
        cv.line([(0, shoe_h * 0.32), (1, shoe_h * 0.32)], 0.006, "#000000", 0.3)
        if front:
            for k in range(3):
                cv.line([(0.3, shoe_h * (0.55 + k * 0.14)), (0.7, shoe_h * (0.55 + k * 0.14))], 0.007, "#ffffff", 0.85)
    return _atlas_material(f"pantalon_{style}_{c1}_{shoe}", {"front": f, "side": s, "back": s})


# ---------------------------------------------------------------- pelo en mechones
def _clump(name, loc, size, rot, mat, parent):
    o = box(name, size, loc, mat, parent, bevel=min(size) * 0.42, rot=rot)
    o.modifiers["bev"].segments = 3
    return o


def hair2(av, style, color, seed=0):
    PELO.peinar(av, style, color, seed)


def hand_block(av, skin_m):
    for sh in av.shoulders:
        box(av.name + "_mano", (U * 0.98, U * 0.98, 0.2), (0, 0, -W + 0.16), skin_m, sh, bevel=0.025)


# ---------------------------------------------------------------- el avatar
class RobloxAvatar2(RobloxAvatar):
    """outfit = dict(shirt=('jacket', c1, c2, accent), sleeve=('stripes2', c1, c2), pants=('jeans', c1, c2),
    shoe=c, sole=c, hair=('messy', color), skin=hex, extras=[callables])"""

    def __init__(self, name, outfit, loc=(0, 0, 0), yaw=0.0, scale=1.0):
        self.name = name
        o = outfit
        skin = o.get("skin", SKIN)
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (scale,) * 3
        r = self.root
        skin_m = L.plastic(skin, 0.45)
        seed = sum(map(ord, name))
        st = o.get("shirt", ("tee", "#2f6fdc"))
        shirt_m = shirt_tex(st[0], *st[1:], seed=seed)
        sl = o.get("sleeve", ("plain", st[1]))
        sleeve_m = sleeve_tex(sl[1], sl[0], *(sl[2:] or ("#ffffff",)), seed=seed)
        pt = o.get("pants", ("jeans", "#3b5b92"))
        pants_m = pants_tex(pt[0], pt[1], *(pt[2:] or ("#ffffff",)), shoe=o.get("shoe", "#f2f2f2"), sole=o.get("sole", "#ffffff"), seed=seed,
                            shoe_h=0.0 if pt[0] == "shorts" else 0.14)
        self.torso = ubox(name + "_torso", (W, U, W), (0, 0, W + U), shirt_m, r)
        self.neck = empty(name + "_neck", (0, 0, 2 * W), r)
        hr, hh = 0.31, 0.62
        self.head = EL.cabeza(name, skin, self.neck, (0, 0, hh / 2 + 0.01))
        pelo = o.get("hair", ("buzz", "#2a1a12"))
        self.track = EL.cara(self, skin, pelo[1], seed, mujer=o.get("mujer", pelo[0] in ("long", "ponytail", "buns", "recogido")))
        self.hips, self.shoulders = [], []
        short_sleeve = o.get("short_sleeve", False)
        for sx in (-1, 1):
            hp = empty(name + "_hip", (U / 2 * sx, 0, W), r)
            if pt[0] == "shorts":
                ubox(name + "_leg", (U, U, 0.36), (0, 0, -0.18), pants_m, hp)
                box(name + "_shin", (U * 0.97, U * 0.97, W - 0.36 - 0.12), (0, 0, -0.36 - (W - 0.48) / 2), skin_m, hp, bevel=0.012)
                box(name + "_shoe", (U + 0.01, U + 0.05, 0.13), (0, -0.02, -W + 0.065), o.get("shoe", "#f2f2f2"), hp, bevel=0.03)
            else:
                ubox(name + "_leg", (U, U, W), (0, 0, -W / 2), pants_m, hp)
            self.hips.append(hp)
            sh = empty(name + "_shoulder", ((W / 2 + U / 2) * sx, 0, 2 * W - 0.06), r)
            if short_sleeve:
                ubox(name + "_sleeve", (U + 0.01, U + 0.01, 0.3), (0, 0, -0.09), sleeve_m, sh)
                box(name + "_arm", (U * 0.97, U * 0.97, W - 0.3 - 0.2), (0, 0, -0.24 - (W - 0.5) / 2), skin_m, sh, bevel=0.012)
            else:
                ubox(name + "_arm", (U, U, W - 0.2), (0, 0, -(W - 0.2) / 2 + 0.06), sleeve_m, sh)
            self.shoulders.append(sh)
        hand_block(self, skin_m)
        EL.detalles(self, o, U, W)
        if "hair" in o:
            hair2(self, *o["hair"], seed=seed)
        for fn in o.get("extras", []):
            fn(self)
        self.mouth = None
        ALL.append(self)


# ---------------------------------------------------------------- elenco de la temporada 1
OUTFITS = {
    "sami": dict(skin="#e8b07a", shirt=("jacket", "#2f6fdc", "#ffffff", "#ffd23f"), sleeve=("stripes2", "#2f6fdc", "#ffffff"),
                 pants=("jeans", "#33507f"), shoe="#e8322e", hair=("messy", "#2a1a12")),
    "lina": dict(skin="#e8b07a", shirt=("dress", "#ff7eb6", "#ffffff", "#ffd23f"), sleeve=("plain", "#ff7eb6"), short_sleeve=True,
                 pants=("joggers", "#ffd1e6", "#ffffff"), shoe="#ffffff", sole="#ff7eb6", hair=("buns", "#2a1a12")),
    "efrain": dict(skin="#a86b45", shirt=("vest", "#2b3a55", "#e9e2d0", "#c0392b"), sleeve=("cuff", "#e9e2d0"),
                   pants=("formal", "#2b2b33"), shoe="#1e1e1e", sole="#1e1e1e", hair=("buzz", "#d8d8d8")),
    "martin": dict(skin="#c98b5a", shirt=("hoodie", "#2eae5a", "#ffffff", "#ffd23f"), sleeve=("cuff", "#2eae5a"),
                   pants=("joggers", "#22223b", "#ffffff"), shoe="#ffd23f", hair=("swoop", "#1c1209")),
    "nico": dict(skin="#f3c48c", shirt=("stripes", "#ff7b1c", "#ffffff"), sleeve=("stripes", "#ff7b1c", "#ffffff"), short_sleeve=True,
                 pants=("shorts", "#3b5b92"), shoe="#2f6fdc", hair=("curly", "#7a4b2a")),
    "vale": dict(skin="#8d5a3b", shirt=("uniform", "#f4f4f4", "#ffffff", "#1d3a8a"), sleeve=("plain", "#f4f4f4"), short_sleeve=True,
                 pants=("formal", "#1d3a8a"), shoe="#1e1e1e", sole="#ffffff", hair=("ponytail", "#1c1209")),
}


def _mustache(av, color="#d8d8d8"):
    PELO.bigote(av, color)


def _flat_cap(av, color="#7a6a55"):
    m = L.plastic(color, 0.7)
    sphere(av.name + "_gorra", 0.352, (0, 0.01, 0.255), m, av.head, scale=(1.0, 1.05, 0.46), seg=32)
    box(av.name + "_visera", (0.42, 0.2, 0.04), (0, -0.33, 0.24), m, av.head, bevel=0.03, rot=(0.15, 0, 0))


def _suspenders(av, color="#5a4632"):
    for sx in (-1, 1):
        box(av.name + "_tirante", (0.07, 0.44, 0.84), (0.2 * sx, 0, 0), L.plastic(color, 0.6), av.torso)


def _knee_socks(av, color="#d8cfbd"):
    for hp in av.hips:
        box(av.name + "_media", (U * 0.99, U * 0.99, 0.3), (0, 0, -W + 0.27), L.plastic(color, 0.7), hp, bevel=0.01)


OUTFITS.update({
    # Tomás: niño de otra época — colores apagados, tirantes, gorra plana, medias hasta la rodilla
    "tomas": dict(skin="#d9b58f", shirt=("polo", "#d9d0bb", "#efe7d6", "#7a6a55"), sleeve=("plain", "#d9d0bb"), short_sleeve=True,
                  pants=("shorts", "#6e5a44"), shoe="#3b2f25", hair=("gorra", "#5a4632"),
                  extras=[_suspenders, _flat_cap, _knee_socks]),
    # Don Efraín con bigote canoso
    "efrain": dict(OUTFITS["efrain"], extras=[_mustache]),
})


# ---------------------------------------------------------------- JC: el avatar del dueño del canal
def _moai_torso(av):
    """Torso de piedra con una cara de Moai tallada en relieve (no es un estampado)."""
    t = av.torso
    st = L.rock("#8d8a84")
    dk = L.rock("#6f6c66")
    box(av.name + "_moai_ceja", (0.62, 0.08, 0.12), (0, -0.235, 0.22), dk, t, bevel=0.03)
    for sx in (-1, 1):
        box(av.name + "_moai_ojo", (0.16, 0.05, 0.1), (0.15 * sx, -0.225, 0.12), dk, t, bevel=0.02)
    box(av.name + "_moai_nariz", (0.16, 0.16, 0.36), (0, -0.28, 0.0), st, t, bevel=0.04)
    box(av.name + "_moai_boca", (0.34, 0.07, 0.07), (0, -0.24, -0.24), dk, t, bevel=0.02)
    box(av.name + "_moai_barbilla", (0.4, 0.06, 0.1), (0, -0.23, -0.34), st, t, bevel=0.03)


def _chain67(av):
    import isla_city as C
    gold = L.plastic("#e8b923", 0.2)
    for k in range(9):
        a = math.pi * (0.15 + 0.7 * k / 8)
        sphere(av.name + "_cadena", 0.03, (0.26 * math.cos(a), -0.225, 0.41 - 0.2 * math.sin(a)), gold, av.torso, seg=8)
    C.text(av.name + "_67", "67", (0, -0.29, 0.12), 0.16, "#f5d04a", av.torso, emit=0.4, depth=0.03)


def _crocs(av):
    red = L.plastic("#e3262b", 0.35)
    for hp in av.hips:
        box(av.name + "_croc", (U + 0.04, U + 0.12, 0.16), (0, -0.05, -W + 0.08), red, hp, bevel=0.06)
        for k in range(3):
            cyl(av.name + "_hueco", 0.025, 0.02, (-0.1 + k * 0.1, -0.08, -W + 0.165), "#a3161a", hp, verts=8)


def _pixel_sword(av):
    """Espada morada de píxeles en la mano derecha."""
    hand = av.shoulders[1]
    g = empty(av.name + "_espada", (0, -0.1, -W + 0.1), hand)
    g.rotation_euler = (-1.2, 0, 0)
    pur, lt = L.plastic("#7b2ff7", 0.3), L.plastic("#b48cff", 0.3)
    for k in range(8):
        box(av.name + "_hoja", (0.12, 0.06, 0.12), (0, 0, 0.12 + k * 0.11), pur if k % 2 else lt, g)
    box(av.name + "_guarda", (0.36, 0.07, 0.08), (0, 0, 0.06), L.plastic("#4b1a9e", 0.3), g)
    box(av.name + "_mango", (0.08, 0.07, 0.2), (0, 0, -0.06), L.plastic("#3b2a20", 0.5), g)


OUTFITS["jc"] = dict(skin="#7a4a2e", shirt=("tee", "#8d8a84", "#8d8a84", "#8d8a84"), sleeve=("plain", "#7a4a2e"), short_sleeve=True,
                     pants=("shorts", "#1e1e1e"), shoe="#e3262b", hair=("buzz", "#1a1a1a"),
                     extras=[_moai_torso, _chain67, _crocs])


def make_jc(loc=(0, 0, 0), yaw=0.0, scale=1.0, sword=False):
    """El protagonista JC (avatar de Roblox del canal). sword=True le pone la espada de píxeles."""
    o = dict(OUTFITS["jc"])
    if sword:
        o["extras"] = o["extras"] + [_pixel_sword]
    return RobloxAvatar2("JC", o, loc=loc, yaw=yaw, scale=scale)


def make(key, loc=(0, 0, 0), yaw=0.0, scale=1.0, name=None):
    return RobloxAvatar2(name or key.capitalize(), OUTFITS[key], loc=loc, yaw=yaw, scale=scale)


def make_extra(i, loc=(0, 0, 0), yaw=0.0):
    """Extras con ropa variada para llenar las escenas."""
    rr = random.Random(100 + i)
    shirts = ["tee", "logo", "hoodie", "jacket", "stripes", "polo"]
    cols = ["#e8322e", "#2f6fdc", "#2eae5a", "#ffd23f", "#c86bff", "#ff7b1c", "#06d6a0", "#ff4f7b", "#4fd1ff", "#3d405b"]
    skins = ["#f3c48c", "#e8b07a", "#c98b5a", "#a86b45", "#8d5a3b", "#6b4226"]
    c1 = rr.choice(cols)
    o = dict(skin=rr.choice(skins), shirt=(rr.choice(shirts), c1, "#ffffff", rr.choice(cols)), sleeve=("plain", c1),
             short_sleeve=rr.random() < 0.4, pants=(rr.choice(["jeans", "joggers", "shorts", "formal"]), rr.choice(["#33507f", "#22223b", "#3a3a46", "#5b4636"])),
             shoe=rr.choice(["#f2f2f2", "#1e1e1e", "#e8322e", "#2f6fdc"]),
             hair=(rr.choice(["messy", "swoop", "curly", "ponytail", "long", "buzz"]), rr.choice(["#1c1209", "#3b2414", "#7a4b2a", "#c9a227", "#d8d8d8"])))
    return RobloxAvatar2(f"extra{i}", o, loc=loc, yaw=yaw, scale=rr.uniform(0.92, 1.05))
