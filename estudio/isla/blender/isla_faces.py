"""Caras planas estilo Roblox: un atlas de expresiones dibujado con numpy y una pista por personaje.

Cada personaje lleva un parche curvo en la cara de su cabeza cilíndrica con un material que mezcla su color de piel
con el atlas; para cambiar de expresión se mueve un nodo Mapping a la casilla (ojos, boca) correspondiente."""
import bpy, math
import numpy as np

EYES = ["open", "blink", "happy", "wide", "angry", "sad", "worried", "determined", "closed"]
MOUTHS = ["smile", "grin", "talk", "o", "flat", "frown", "wavy", "shout", "hum"]
T = 256       # tamaño de casilla
SS = 2        # supermuestreo
_atlas = None

EXPR = {  # nombre -> (ojos, boca)
    "neutral": ("open", "smile"), "happy": ("happy", "grin"), "laugh": ("happy", "shout"), "wow": ("wide", "o"),
    "worried": ("worried", "wavy"), "determined": ("determined", "flat"), "angry": ("angry", "flat"),
    "shout": ("angry", "shout"), "sad": ("sad", "frown"), "smile": ("open", "smile"), "grin": ("open", "grin"),
    "sheepish": ("worried", "smile"), "sleep": ("closed", "smile"), "hum": ("closed", "hum"), "proud": ("happy", "smile"),
}


def _hex(c):
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def _draw_tile(eyes, mouth):
    n = T * SS
    y, x = np.mgrid[0:n, 0:n] / n  # y hacia arriba se maneja al copiar
    y = y[::-1]  # ahora y=1 arriba
    rgb = np.zeros((n, n, 3))
    a = np.zeros((n, n))

    def put(mask, color, alpha=1.0):
        col = _hex(color)
        rgb[mask] = col
        a[mask] = np.maximum(a[mask], alpha)

    def ell(cx, cy, rx, ry):
        return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1

    def seg_dist(pts):
        d = np.full(x.shape, 9.0)
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            vx, vy = x1 - x0, y1 - y0
            t = np.clip(((x - x0) * vx + (y - y0) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(x - (x0 + t * vx), y - (y0 + t * vy)))
        return d

    def arc(cx, cy, rx, ry, a0, a1, th, color, n_=28):
        pts = [(cx + rx * math.cos(a0 + (a1 - a0) * k / n_), cy + ry * math.sin(a0 + (a1 - a0) * k / n_)) for k in range(n_ + 1)]
        put(seg_dist(pts) <= th, color)

    def line(p, th, color):
        put(seg_dist(p) <= th, color)

    INK = "#161616"
    # mejillas
    for sx in (-1, 1):
        put(ell(0.5 + sx * 0.25, 0.43, 0.055, 0.032), "#ff8a9b", 0.55)
    # ojos
    ey, ex = 0.6, 0.15
    for sx in (-1, 1):
        cx = 0.5 + sx * ex
        if eyes in ("open", "angry", "sad", "worried", "determined", "wide"):
            r = (0.052, 0.088) if eyes != "wide" else (0.064, 0.11)
            put(ell(cx, ey, *r), INK)
            put(ell(cx - 0.016, ey + 0.032, r[0] * 0.38, r[1] * 0.28), "#ffffff")
            put(ell(cx + 0.018, ey - 0.03, r[0] * 0.18, r[1] * 0.13), "#ffffff")
        elif eyes == "blink" or eyes == "closed":
            arc(cx, ey + 0.02, 0.05, 0.035, math.pi * 1.1, math.pi * 1.9, 0.011, INK)
        elif eyes == "happy":
            arc(cx, ey - 0.03, 0.055, 0.06, math.pi * 0.1, math.pi * 0.9, 0.013, INK)
        # cejas
        by = ey + 0.13
        if eyes == "angry":
            line([(cx - 0.06 * sx, by + 0.02), (cx + 0.06 * sx, by - 0.035)], 0.014, INK)
        elif eyes in ("sad", "worried"):
            line([(cx - 0.06 * sx, by - 0.02), (cx + 0.06 * sx, by + 0.025)], 0.012, INK)
        elif eyes == "determined":
            line([(cx - 0.06 * sx, by + 0.005), (cx + 0.06 * sx, by - 0.02)], 0.013, INK)
        elif eyes == "wide":
            arc(cx, by, 0.06, 0.03, math.pi * 0.15, math.pi * 0.85, 0.011, INK)
        else:
            arc(cx, by - 0.01, 0.055, 0.02, math.pi * 0.15, math.pi * 0.85, 0.01, INK)
    # boca
    my = 0.3
    if mouth == "smile":
        arc(0.5, my + 0.07, 0.12, 0.09, math.pi * 1.15, math.pi * 1.85, 0.013, INK)
    elif mouth in ("grin", "shout", "talk"):
        rx, ry = {"grin": (0.13, 0.11), "shout": (0.13, 0.15), "talk": (0.085, 0.085)}[mouth]
        top = my + 0.05
        m = ell(0.5, top, rx, ry) & (y <= top)
        put(m, "#4a1520")
        put(m & (y > top - 0.03), "#ffffff")
        put(m & ell(0.5, top - ry * 0.85, rx * 0.55, ry * 0.35), "#e8607a")
        arc(0.5, top, rx, ry, math.pi, 2 * math.pi, 0.008, INK)
        line([(0.5 - rx, top), (0.5 + rx, top)], 0.008, INK)
    elif mouth == "o":
        put(ell(0.5, my, 0.045, 0.06), "#4a1520")
        arc(0.5, my, 0.045, 0.06, 0, 2 * math.pi, 0.008, INK)
    elif mouth == "hum":
        put(ell(0.5, my + 0.01, 0.025, 0.028), "#4a1520")
    elif mouth == "flat":
        line([(0.42, my), (0.58, my)], 0.012, INK)
    elif mouth == "frown":
        arc(0.5, my - 0.06, 0.1, 0.07, math.pi * 0.2, math.pi * 0.8, 0.013, INK)
    elif mouth == "wavy":
        pts = [(0.4 + k * 0.025, my + (0.012 if k % 2 else -0.012)) for k in range(9)]
        line(pts, 0.011, INK)
    # submuestreo 2x2
    rgb = rgb.reshape(T, SS, T, SS, 3).mean(axis=(1, 3))
    a = a.reshape(T, SS, T, SS).mean(axis=(1, 3))
    return rgb, a


def atlas():
    """Imagen con todas las combinaciones (columnas = ojos, filas = boca)."""
    global _atlas
    if _atlas and _atlas.name in bpy.data.images:
        return _atlas
    nE, nM = len(EYES), len(MOUTHS)
    W, H = nE * T, nM * T
    buf = np.zeros((H, W, 4), dtype=np.float32)
    for i, e in enumerate(EYES):
        for j, mth in enumerate(MOUTHS):
            rgb, a = _draw_tile(e, mth)
            rgb, a = rgb[::-1], a[::-1]  # filas de abajo hacia arriba (orden de Blender)
            pad = 6
            a[:pad, :] = a[-pad:, :] = 0
            a[:, :pad] = a[:, -pad:] = 0
            buf[j * T:(j + 1) * T, i * T:(i + 1) * T, :3] = rgb
            buf[j * T:(j + 1) * T, i * T:(i + 1) * T, 3] = a
    img = bpy.data.images.new("caras_roblox", W, H, alpha=True, float_buffer=False)
    img.pixels.foreach_set(buf.ravel())
    img.pack()
    _atlas = img
    return img


def face_material(name, skin_hex):
    from isla_lib import rgb as lin
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.45
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    uv = nt.nodes.new("ShaderNodeUVMap")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.name = "tile"
    mp.inputs["Scale"].default_value = (1 / len(EYES), 1 / len(MOUTHS), 1)
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = atlas()
    tx.extension = "EXTEND"
    tx.interpolation = "Linear"
    nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*lin(skin_hex), 1)
    nt.links.new(tx.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tx.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    m.diffuse_color = (*lin(skin_hex), 1)
    return m, mp


def face_patch(name, r, half_angle_deg, z0, z1, parent, mat, segs=20, rows=6):
    """Trozo de cilindro (frente = -Y) con UV de 0 a 1, un poco por fuera de la cabeza."""
    from isla_lib import link
    verts, faces, uvs = [], [], []
    a0 = math.radians(half_angle_deg)
    for j in range(rows + 1):
        z = z0 + (z1 - z0) * j / rows
        for i in range(segs + 1):
            a = -a0 + 2 * a0 * i / segs
            verts.append((r * math.sin(a), -r * math.cos(a), z))
    for j in range(rows):
        for i in range(segs):
            k = j * (segs + 1) + i
            faces.append((k, k + 1, k + segs + 2, k + segs + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            j, i = divmod(vi, segs + 1)
            uvl.data[li].uv = (i / segs, j / rows)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    return o


class FaceTrack:
    """Guarda expresiones, habla y parpadeos; al final escribe las claves del atlas (sin pisarse entre sí)."""

    def __init__(self, mapping_node, mat):
        self.mp, self.mat = mapping_node, mat
        self.base = [(1, "open", "smile")]
        self.talks = []
        self.blinks_ = []

    def set(self, f, eyes=None, mouth=None, expr=None):
        if expr:
            eyes, mouth = EXPR[expr]
        last = max((b for b in self.base if b[0] <= f), key=lambda b: b[0], default=self.base[0])
        self.base.append((f, eyes or last[1], mouth or last[2]))

    def talk(self, f0, f1):
        self.talks.append((f0, f1))

    def blinks(self, f0, f1, rng):
        f = f0 + rng.randint(10, 50)
        while f < f1:
            self.blinks_.append(f)
            f += rng.randint(60, 130)

    def bake(self, end, rng):
        base = sorted(self.base, key=lambda b: b[0])
        talk_open = set()
        for f0, f1 in self.talks:
            f, on = f0, True
            while f < f1:
                step = rng.choice((3, 4, 5))
                if on:
                    talk_open.update(range(f, f + step))
                f += step
                on = not on
        blink = set()
        for f in self.blinks_:
            blink.update((f, f + 1, f + 2))
        talking = set()
        for f0, f1 in self.talks:
            talking.update(range(f0, f1))
        prev, bi = None, 0
        sock = self.mp.inputs["Location"]
        nt = self.mat.node_tree
        for f in range(1, end + 2):
            while bi + 1 < len(base) and base[bi + 1][0] <= f:
                bi += 1
            _, e, mth = base[bi]
            if f in talking:
                mth = "talk" if f in talk_open else ("smile" if mth in ("talk", "shout", "grin") else mth)
            if f in blink and e not in ("happy", "closed", "blink"):
                e = "blink"
            state = (EYES.index(e), MOUTHS.index(mth))
            if state != prev:
                sock.default_value = (state[0] / len(EYES), state[1] / len(MOUTHS), 0)
                sock.keyframe_insert("default_value", frame=f)
                prev = state
        from isla_lib import _fcurves
        for fc in _fcurves(nt):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
