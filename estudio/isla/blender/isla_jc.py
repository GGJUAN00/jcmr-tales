"""JC, el protagonista: el avatar de Roblox del dueño del canal, esculpido a partir de sus capturas.

Versión amigable (21-dic-2026, pedida por el dueño): mismos rasgos, estilo película animada.
Cabeza ovalada gigante (ojos grandes y brillantes con párpado relajado, sonrisa, bigote fino, barbita, pelo negro muy corto), torso que
ES un Moai de piedra, "67" de oro y diamantes, brazos y piernas delgados de piedra, pantaloneta negra y zuecos rojos.
Todo es malla generada aquí. Misma interfaz que RobloxAvatar (place, move, arms, look, face, talk, blinks, bake...).

    import isla_jc as JC
    jc = JC.make_jc(loc, yaw)                  # con espada y amuleto en la cintura
    jc = JC.make_jc(loc, yaw, props=False)     # sin accesorios (interiores estrechos, sentado)
"""
import bpy, math
import numpy as np
from isla_lib import empty, link, sphere, cyl, box, key
import isla_faces as FACES
import isla_look as L
from isla_roblox import RobloxAvatar, ALL

HIP, NECK = 0.70, 1.68          # alturas de cadera y cuello (cuello igual que el resto del elenco)
HW, HD, HH = 0.445, 0.43, 0.385  # semiejes de la cabeza


def _lin(c):
    c = c.lstrip("#")
    v = np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def _g(x, s):
    return np.exp(-(x / s) ** 2)


def _st(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _grid(name, P, mat, parent, col=None, loop=True, caps=True):
    """Malla de P[filas, columnas, 3]; loop une la última columna con la primera."""
    n, m = P.shape[:2]
    v = P.reshape(-1, 3)
    f = []
    for j in range(n - 1):
        for i in range(m if loop else m - 1):
            k = (i + 1) % m
            f.append((j * m + i, j * m + k, (j + 1) * m + k, (j + 1) * m + i))
    if caps and loop:
        f.append(tuple(range(m - 1, -1, -1)))
        f.append(tuple((n - 1) * m + i for i in range(m)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f)
    me.materials.append(mat)
    if col is not None:
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        c = np.ones((len(v), 4), np.float32)
        c[:, :col.shape[-1]] = col.reshape(-1, col.shape[-1])
        at.data.foreach_set("color", c.ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    return o


def _tube(name, pts, rad, mat, parent, col=None, m=14, flat=None):
    """Tubo suave por los puntos con radios variables (rad: número o par ancho/fondo)."""
    pts, rad = np.array(pts, float), np.array([r if isinstance(r, tuple) else (r, r) for r in rad], float)
    t = np.linspace(0, 1, len(pts))
    tt = np.linspace(0, 1, (len(pts) - 1) * 6 + 1)
    w = np.linspace(0, 1, 7)[:-1]

    def sm(a):  # Catmull-Rom
        a = np.vstack([2 * a[0] - a[1], a, 2 * a[-1] - a[-2]])
        o = []
        for k in range(1, len(a) - 2):
            for u in w:
                o.append(0.5 * (2 * a[k] + (a[k + 1] - a[k - 1]) * u + (2 * a[k - 1] - 5 * a[k] + 4 * a[k + 1] - a[k + 2]) * u * u
                                + (3 * a[k] - a[k - 1] - 3 * a[k + 1] + a[k + 2]) * u ** 3))
        o.append(a[-2])
        return np.array(o)
    c, r = sm(pts), np.maximum(sm(rad), 0.002)
    # puntas redondeadas
    r[0] *= 0.55
    r[-1] *= 0.55
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    up = np.array([0.0, 1.0, 0.0]) if abs(d[:, 1]).mean() < 0.8 else np.array([0.0, 0.0, 1.0])
    s = np.cross(d, up)
    s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9
    q = np.cross(s, d)
    a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    P = c[:, None] + s[:, None] * (np.cos(a)[None, :, None] * r[:, 0, None, None]) + q[:, None] * (np.sin(a)[None, :, None] * r[:, 1, None, None])
    C = None
    if col is not None:
        C = np.repeat(np.array([col(z) for z in c[:, 2]])[:, None], m, 1)
    return _grid(name, P, mat, parent, C)


# ---------------------------------------------------------------- materiales
def _vmat(name, rough, spec, bump=0.0, scale=30.0, grain=0.0, coat=0.0):
    """Color por vértice + grano de piedra o de piel."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m, nt, b = L._new(name)
    m.name = name
    at = nt.nodes.new("ShaderNodeVertexColor")
    at.layer_name = "Col"
    src = at.outputs["Color"]
    v = L._coord(nt, 1.0)
    n = L._noise(nt, v, scale, 6, 0.65)
    if grain:
        r = L._ramp(nt, n.outputs["Fac"], [(0.3, "#8a8a8a"), (0.7, "#ffffff")])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs[0].default_value = grain
        nt.links.new(src, mx.inputs[6])
        nt.links.new(r, mx.inputs[7])
        src = mx.outputs[2]
    nt.links.new(src, b.inputs["Base Color"])
    ml = nt.nodes.new("ShaderNodeMath")
    ml.operation = "MULTIPLY"
    ml.inputs[1].default_value = spec
    nt.links.new(at.outputs["Alpha"], ml.inputs[0])
    if bump:
        L._bump(nt, b, n.outputs["Fac"], bump, 0.02)
    L._set(b, rough, spec, coat=coat)
    nt.links.new(ml.outputs[0], b.inputs["Specular IOR Level"])
    m.diffuse_color = (0.3, 0.3, 0.3, 1)
    return m


def _vcol(nt):
    at = nt.nodes.new("ShaderNodeVertexColor")
    at.layer_name = "Col"
    return at


def _mul(nt, a, b, k):
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = k
    nt.links.new(a, mx.inputs[6])
    nt.links.new(b, mx.inputs[7])
    return mx.outputs[2]


def _skin_mat():
    """Piel: luz que atraviesa un poco, poros muy finos y brillo desigual."""
    if "jc_piel" in bpy.data.materials:
        return bpy.data.materials["jc_piel"]
    m, nt, b = L._new("jc_piel")
    m.name = "jc_piel"
    v = L._coord(nt, 1.0)
    big, fine = L._noise(nt, v, 5, 4, 0.55), L._noise(nt, v, 210, 2, 0.5)
    c = _mul(nt, _vcol(nt).outputs["Color"], L._ramp(nt, big.outputs["Fac"], [(0.32, "#e6d3c8"), (0.62, "#ffffff")]), 0.55)
    nt.links.new(c, b.inputs["Base Color"])
    L._bump(nt, b, fine.outputs["Fac"], 0.10, 0.004)
    L._set(b, 0.55, 0.36, coat=0.03)
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = 0.50, 0.66
    nt.links.new(big.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    for k, val in (("Subsurface Weight", 0.16), ("Subsurface Scale", 0.045), ("Subsurface Radius", (1.0, 0.36, 0.18))):
        if k in b.inputs:
            b.inputs[k].default_value = val
    m.diffuse_color = (0.4, 0.2, 0.1, 1)
    return m


def _stone_mat():
    """Piedra volcánica: manchas, poros, vetas claras y grietas finas."""
    if "jc_piedra" in bpy.data.materials:
        return bpy.data.materials["jc_piedra"]
    m, nt, b = L._new("jc_piedra")
    m.name = "jc_piedra"
    v = L._coord(nt, 1.0)
    a, f = L._noise(nt, v, 4.5, 8, 0.68), L._noise(nt, v, 75, 4, 0.7)
    vo = nt.nodes.new("ShaderNodeTexVoronoi")                      # poros
    vo.inputs["Scale"].default_value = 34
    nt.links.new(v, vo.inputs["Vector"])
    warp = nt.nodes.new("ShaderNodeMix")                           # grietas onduladas
    warp.data_type = "VECTOR"
    warp.inputs[0].default_value = 0.16
    nt.links.new(v, warp.inputs[4])
    nt.links.new(a.outputs["Color"], warp.inputs[5])
    cr = nt.nodes.new("ShaderNodeTexVoronoi")
    cr.feature = "DISTANCE_TO_EDGE"
    cr.inputs["Scale"].default_value = 2.6
    nt.links.new(warp.outputs[1], cr.inputs["Vector"])
    grieta = L._ramp(nt, cr.outputs["Distance"], [(0.0, "#7c7f86"), (0.010, "#ffffff")])
    poro = L._ramp(nt, vo.outputs["Distance"], [(0.05, "#85888f"), (0.17, "#ffffff")])
    c = _mul(nt, _vcol(nt).outputs["Color"], L._ramp(nt, a.outputs["Fac"], [(0.30, "#8f939b"), (0.50, "#dfe2e6"), (0.66, "#ffffff")]), 0.85)
    c = _mul(nt, c, L._ramp(nt, f.outputs["Fac"], [(0.35, "#a9acb2"), (0.60, "#ffffff")]), 0.55)
    c = _mul(nt, _mul(nt, c, poro, 0.60), grieta, 0.55)
    nt.links.new(c, b.inputs["Base Color"])
    h = None
    for src, k in ((a.outputs["Fac"], 0.9), (f.outputs["Fac"], 0.35), (poro, 0.35), (grieta, 0.45)):
        q = nt.nodes.new("ShaderNodeMath")
        q.operation = "MULTIPLY"
        q.inputs[1].default_value = k
        nt.links.new(src, q.inputs[0])
        if h:
            ad = nt.nodes.new("ShaderNodeMath")
            nt.links.new(h, ad.inputs[0])
            nt.links.new(q.outputs[0], ad.inputs[1])
            h = ad.outputs[0]
        else:
            h = q.outputs[0]
    L._bump(nt, b, h, 0.42, 0.018)
    L._set(b, 0.64, 0.40)
    m.diffuse_color = (0.5, 0.5, 0.55, 1)
    return m


def _gloss(name, rough, spec, coat=0.0, emit=0.0):
    """Color por vértice, liso y brillante (iris, gemas)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m, nt, b = L._new(name)
    m.name = name
    c = _vcol(nt).outputs["Color"]
    nt.links.new(c, b.inputs["Base Color"])
    if emit:
        nt.links.new(c, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    L._set(b, rough, spec, coat=coat)
    return m


def _mesh(name, v, f, col, mat, parent, smooth=False):
    """Malla libre con color por cara."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(v).tolist(), [], f)
    me.materials.append(mat)
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    n = np.array([len(q) for q in f])
    c = np.ones((int(n.sum()), 4), np.float32)
    c[:, :3] = np.repeat(np.asarray(col), n, axis=0)
    at.data.foreach_set("color", c.ravel())
    me.polygons.foreach_set("use_smooth", [smooth] * len(f))
    me.update()
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    return o


def _fuzz(name, roots, dirs, ln, w, col, parent, seed=1, var=(0.6, 1.9)):
    """Pelitos: conos finos de tres caras, todos en una malla."""
    rg = np.random.default_rng(seed)
    n = len(roots)
    d = dirs + rg.normal(0, 0.45, dirs.shape)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    a = np.cross(d, np.array([0.3, 0.2, 0.93]))
    a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9
    b = np.cross(d, a)
    L_ = ln * rg.uniform(0.6, 1.15, (n, 1))
    V = np.zeros((n, 4, 3))
    for k in range(3):
        t = 2 * math.pi * k / 3
        V[:, k] = roots + w * (a * math.cos(t) + b * math.sin(t))
    V[:, 3] = roots + d * L_
    F_ = [(4 * i + k, 4 * i + (k + 1) % 3, 4 * i + 3) for i in range(n) for k in range(3)]
    c = _lin(col) * rg.uniform(*var, (n, 1))
    return _mesh(name, V.reshape(-1, 3), F_, np.repeat(c, 3, axis=0), _gloss("jc_pelito", 0.62, 0.35), parent)


def _metal(name, color, rough):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m, nt, b = L._new(name)
    m.name = name
    b.inputs["Base Color"].default_value = (*_lin(color), 1)
    b.inputs["Metallic"].default_value = 0.85
    b.inputs["Emission Color"].default_value = (*_lin(color), 1)
    b.inputs["Emission Strength"].default_value = 0.12
    L._set(b, rough, 0.8)
    return m


def _diamonds():
    if "jc_diamantes" in bpy.data.materials:
        return bpy.data.materials["jc_diamantes"]
    m, nt, b = L._new("jc_diamantes")
    m.name = "jc_diamantes"
    v = L._coord(nt, 1.0)
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 70
    vo.inputs["Randomness"].default_value = 0.35
    nt.links.new(v, vo.inputs["Vector"])
    c = L._ramp(nt, vo.outputs["Distance"], [(0.0, "#ffffff"), (0.35, "#d9f1f4"), (0.7, "#b3cdd4")])
    nt.links.new(c, b.inputs["Base Color"])
    nt.links.new(c, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.35
    L._bump(nt, b, vo.outputs["Distance"], 0.8, 0.02)
    L._set(b, 0.12, 0.9)
    return m


# ---------------------------------------------------------------- cabeza
EX, EZ = 0.158, 0.060      # centro de los ojos
MZ = -0.182                # línea de la boca


def _bulge(x, z):
    """Relieve de la cara: suave, sin ojeras ni arrugas."""
    ax = np.abs(x)
    d = 0.022 * _g(x, 0.24) * _g(z - MZ, 0.13)                          # la zona de la boca sale apenas
    d += 0.056 * np.exp(-((x / 0.058) ** 2 + ((z + 0.052) / 0.044) ** 2) ** 1.15)   # nariz de botón
    for s in (-1, 1):
        d += 0.016 * _g(x - s * 0.046, 0.026) * _g(z + 0.062, 0.022)    # aletas
    d += 0.012 * _g(x, 0.030) * _st(-0.06, 0.02, z) * _st(0.12, 0.02, z)  # tabique
    d += 0.030 * _g(ax - 0.262, 0.105) * _g(z + 0.105, 0.085)           # cachetes
    d += 0.014 * _g(ax - EX, 0.14) * _g(z - (EZ + 0.165), 0.050)        # ceja
    d += 0.016 * _g(x, 0.11) * _g(z + 0.305, 0.05)                      # barbilla
    return d


def _front(x, z):
    """y de la superficie frontal de la cabeza."""
    q = np.clip(1 - (np.abs(x) / HW) ** 2.15 - (np.abs(z) / HH) ** 2.15, 0, None)
    return -HD * q ** 0.48 - _bulge(x, z) * _st(0.0, 0.25, q)


def _hairline(ang):
    a = np.linspace(0, math.pi, 200)
    y = np.interp(a, [0, 0.55, 0.95, 1.12, 1.30, 1.75, 2.3, 3.15], [0.318, 0.308, 0.268, 0.16, 0.075, 0.045, 0.02, 0.0])
    k = np.exp(-(np.arange(-14, 15) / 6.0) ** 2)
    y = np.convolve(np.pad(y, 14, mode="edge"), k / k.sum(), mode="valid")       # curva suave, sin esquinas
    return np.interp(ang, a, y)


def _hair(name, parent):
    """Pelo muy corto como casquete aparte: borde limpio y un poco de grosor."""
    n, m = 60, 260
    a = np.linspace(-math.pi, math.pi, m, endpoint=False)
    line = _hairline(np.abs(a))
    P = np.zeros((n, m, 3))
    for j in range(n):
        t = 1 - (1 - j / (n - 1)) ** 1.6
        z = line + (HH * 0.9995 - line) * t
        q = np.clip(1 - (np.abs(z) / HH) ** 2.15, 1e-6, None)
        c, s_ = np.abs(np.cos(a)), np.abs(np.sin(a))
        rad = (q / ((s_ / HW) ** 2.15 + (c / HD) ** 2.15)) ** (1 / 2.15)
        y = -rad * np.cos(a) + 0.02 * (z / HH) * _st(0, 0.4, -np.cos(a))
        g = 1 + 0.024 * min(1.0, 0.0 + j / 5.0) ** 0.5 - (0.010 if j == 0 else 0)
        P[j] = np.stack([rad * np.sin(a) * g, y * g, z * (1 + 0.020 * min(1, j / 5))], -1)
    rg = np.random.default_rng(7)
    k = 17000
    jj, ii = rg.uniform(0.4, n - 1.01, k), rg.uniform(0, m, k)
    keep = rg.uniform(0, 1, k) < np.clip(np.linalg.norm(P[jj.astype(int), ii.astype(int) % m][:, :2], axis=1) / 0.40, 0.06, 1)
    jj, ii = jj[keep], ii[keep]
    j0, i0 = jj.astype(int), ii.astype(int)
    u, w = (jj - j0)[:, None], (ii - i0)[:, None]
    q = (P[j0, i0 % m] * (1 - w) + P[j0, (i0 + 1) % m] * w) * (1 - u) + (P[j0 + 1, i0 % m] * (1 - w) + P[j0 + 1, (i0 + 1) % m] * w) * u
    nn = q / np.array([HW, HD, HH]) ** 2
    nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    _fuzz(name + "_pelitos", q, nn + np.array([0, 0.25, -0.15]), 0.0105, 0.0024, "#2a1d17", parent)
    return _grid(name + "_pelo", P, _vmat("jc_pelo", 0.92, 0.12, 0.45, 160, 0.35), parent, np.ones(P.shape) * _lin("#1c1411"))


def _barba(name, parent):
    m = _vmat("jc_pelo", 0.92, 0.12, 0.45, 160, 0.35)
    neg = lambda z: _lin("#1c1411")
    for s in (-1, 1):
        x = np.array([0.012, 0.045, 0.085, 0.120, 0.146]) * s
        z = MZ + np.array([0.062, 0.070, 0.064, 0.048, 0.028])
        _tube(name + "_bigote", np.stack([x, _front(x, z) - 0.001, z], -1), [(0.006, 0.005), (0.0085, 0.006), (0.0080, 0.006), (0.0055, 0.005), (0.002, 0.002)], m, parent, neg, m=12)
        rg = np.random.default_rng(3)
        t = rg.uniform(0.02, 0.98, 260)
        xx, zz = np.interp(t, np.linspace(0, 1, 5), x), np.interp(t, np.linspace(0, 1, 5), z) + rg.normal(0, 0.0032, 260) * (1 - 0.7 * t)
        _fuzz(name + "_bigotitos", np.stack([xx, _front(xx, zz) - 0.003, zz], -1), np.stack([np.full(260, 0.9 * s), np.full(260, -0.18), -0.20 - 0.5 * t], -1), 0.011, 0.0013, "#2a1d17", parent, 5 + s)
    x = np.linspace(-0.034, 0.034, 5)
    z = np.full(5, -0.285) + 0.008 * (x / 0.034) ** 2
    _tube(name + "_barbita", np.stack([x, _front(x, z) + 0.002, z], -1), [(0.008, 0.005), (0.015, 0.008), (0.017, 0.009), (0.015, 0.008), (0.008, 0.005)], m, parent, neg, m=14)
    rg = np.random.default_rng(4)
    xx, zz = np.clip(rg.normal(0, 0.014, 220), -0.028, 0.028), -0.284 + np.clip(rg.normal(0, 0.005, 220), -0.008, 0.008)
    _fuzz(name + "_barbitos", np.stack([xx, _front(xx, zz) - 0.004, zz], -1), np.stack([xx * 6, np.full(220, -0.5), np.full(220, -0.8)], -1), 0.0095, 0.0015, "#2a1d17", parent, 9)


def _head(name, parent):
    n, m = 260, 340
    th = np.linspace(0.004, math.pi - 0.004, n)[::-1]
    # más columnas al frente
    u = np.linspace(-math.pi, math.pi, m, endpoint=False)
    ph = u - 0.45 * np.sin(u)
    T, F = np.meshgrid(th, ph, indexing="ij")
    p = 2 / 2.15
    cz = np.cos(T)
    z = HH * np.sign(cz) * np.abs(cz) ** p
    st = np.abs(np.sin(T)) ** p
    x = HW * st * np.sign(np.sin(F)) * np.abs(np.sin(F)) ** p
    cf = np.cos(F)
    y = -HD * st * np.sign(cf) * np.abs(cf) ** p
    fr = _st(0.05, 0.45, cf * np.sin(T))
    y = y - _bulge(x, z) * fr
    y = y + 0.02 * (z / HH) * _st(0, 0.4, -cf)          # la nuca se inclina un poco
    P = np.stack([x, y, z], -1)
    # --- pintura
    ax = np.abs(x)
    base, light, dark = _lin("#a8623a"), _lin("#c98454"), _lin("#6b3319")
    C = np.ones(P.shape) * base

    def mix(w, col):
        nonlocal C
        C = C * (1 - w[..., None]) + col * w[..., None]
    f = fr
    mix(0.75 * f * _g(x, 0.30) * _g(z - 0.02, 0.28), light)
    mix(0.35 * _st(-0.16, -0.38, z), dark)
    mix(0.30 * f * _g(ax - 0.27, 0.075) * _g(z + 0.105, 0.055), _lin("#e8735a"))      # rubor
    mix(0.30 * f * _g(x, 0.055) * _g(z + 0.055, 0.035), _lin("#d08a5c"))              # luz en la nariz
    mix(0.55 * f * _g(ax - 0.024, 0.011) * _g(z + 0.088, 0.006), dark)                # fosas
    # sombras suaves de contacto: cuenca, nariz, bajo el labio y cuello
    ro = np.sqrt(((ax - EX) / 0.120) ** 2 + ((z - EZ) / 0.136) ** 2)
    mix(0.42 * f * _g(ro - 1.0, 0.16), dark)
    mix(0.30 * f * _g(ax - 0.066, 0.016) * _g(z + 0.062, 0.030), dark)
    mix(0.34 * f * _g(x, 0.060) * _g(z + 0.108, 0.012), dark)
    mix(0.32 * f * _g(x, 0.10) * _g(z - (MZ - 0.062), 0.014), dark)
    mix(0.45 * _st(-0.27, -0.375, z), dark)
    mix(0.26 * f * _g(x, 0.16) * _g(z - 0.225, 0.045), _lin("#dc9c70"))      # luz en la frente
    # pelo: gorro negro muy corto, con la línea que baja hacia la sien y la nuca
    ang = np.arctan2(np.abs(x), -y)                                          # 0 frente, pi atrás
    mix(0.45 * _st(-0.07, 0.0, z - _hairline(ang)) * _st(0.8, 1.3, ang), _lin("#3a1c10"))  # difuminado
    hair = np.zeros(z.shape)
    C = np.concatenate([C, (1 - 0.75 * hair)[..., None]], -1)
    import isla_cara as CARA
    o = _grid(name + "_head", P, _skin_mat(), parent, C)
    CARA.forma_cachete(o, P, 0.235, -0.115, 0.085, 0.070, 0.026, 0.016)
    return o


# ---------------------------------------------------------------- torso Moai
TW, TD, T0, T1 = 0.335, 0.250, 0.60, 1.70   # semiancho, semifondo, base y tope


def _moai(name, parent, oz):
    n, m = 260, 330
    zz = np.linspace(T0, T1, n)
    u = np.linspace(-math.pi, math.pi, m, endpoint=False)
    u = u - 0.42 * np.sin(u)
    Z, U = np.meshgrid(zz, u, indexing="ij")
    k = (Z - T0) / (T1 - T0)
    w = TW * (0.985 + 0.05 * k - 0.05 * k ** 2)
    dp = TD * (1.0 + 0.04 * k)
    # esquinas de arriba y abajo redondeadas
    rnd = 0.085
    e = np.minimum(np.clip((Z - T0) / rnd, 0, 1), np.clip((T1 - Z) / rnd, 0, 1))
    inset = rnd * (1 - np.sqrt(1 - (1 - e) ** 2))
    w, dp = w - inset, dp - inset
    ex = 2 / 4.6
    x = w * np.sign(np.sin(U)) * np.abs(np.sin(U)) ** ex
    y = -dp * np.sign(np.cos(U)) * np.abs(np.cos(U)) ** ex
    fr = _st(0.10, 0.75, np.cos(U)) * _st(0.0, 0.35, e)
    ax = np.abs(x)
    ZB, ZN0, ZM = 1.435, 1.045, 0.905        # borde de la ceja, punta de la nariz, boca
    # frente que sobresale y se corta de golpe en la ceja
    brow = _st(ZB - 0.030, ZB + 0.012, Z - 0.05 * (ax / TW) ** 2)
    d = 0.040 * brow
    recess = (1 - brow) * _st(ZM + 0.02, ZB - 0.03, Z)
    d -= 0.095 * recess * _g(ax - 0.19, 0.105) * _st(1.02, 1.40, Z)         # cuencas profundas
    d -= 0.020 * recess * _st(0.09, 0.2, ax)
    # nariz larga: angosta arriba, ancha y salida en la punta
    kn = np.clip((ZB - Z) / (ZB - ZN0), 0, 1)
    wn = 0.054 + 0.074 * kn ** 1.6
    prof = (0.036 + 0.165 * kn ** 1.3) * _st(ZN0 - 0.055, ZN0 + 0.022, Z) * (Z < ZB + 0.02)
    d += prof * np.exp(-(ax / wn) ** 2.6)
    d += 0.034 * _g(ax - 0.108, 0.036) * _g(Z - (ZN0 + 0.035), 0.045)        # aletas de la nariz
    d -= 0.020 * _g(ax - 0.150, 0.028) * _g(Z - (ZN0 + 0.02), 0.07)          # surco al lado
    # boca apretada: dos labios anchos y finos
    lipw = _st(0.235, 0.15, ax)
    d += 0.052 * lipw * _g(Z - (ZM + 0.036), 0.032) + 0.050 * lipw * _g(Z - (ZM - 0.044), 0.032)
    d -= 0.030 * lipw * _g(Z - (ZM - 0.010 + 0.045 * (ax / 0.2) ** 2), 0.010)
    d += 0.022 * _g(x, 0.17) * _g(Z - 0.765, 0.05)                           # mentón
    y = y - d * fr
    P = np.stack([x, y, Z - oz], -1)
    g0, g1, dk = _lin("#a3a6ad"), _lin("#7f828b"), _lin("#4a4d57")
    C = np.ones(P.shape) * g0
    back = _st(0.15, -0.35, np.cos(U))[..., None]
    C = C * (1 - back) + _lin("#5a5f69") * back

    def mix(q, c):
        nonlocal C
        q = np.clip(q, 0, 1)[..., None]
        C = C * (1 - q) + c * q
    mix(0.55 * fr * _g(ax - 0.30, 0.08), g1)
    mix(0.92 * fr * _g(Z - (ZB - 0.040), 0.030) * _st(0.03, 0.09, ax) * _st(0.33, 0.27, ax), dk)      # sombra de la ceja
    mix(0.50 * fr * _g(Z - (ZB - 0.10), 0.07) * _g(ax - 0.17, 0.09), g1)
    mix(0.62 * fr * _g(ax - (wn * 1.12), 0.026) * _st(ZN0 - 0.03, ZN0 + 0.05, Z) * _st(ZB, ZB - 0.06, Z), dk)
    mix(0.55 * fr * _g(Z - (ZN0 - 0.045), 0.022) * _g(x, 0.13), dk)                                    # bajo la nariz
    mix(0.75 * fr * lipw * _g(Z - (ZM - 0.010 + 0.045 * (ax / 0.2) ** 2), 0.009), dk)
    mix(0.40 * fr * lipw * _g(Z - (ZM - 0.100), 0.022), dk)
    mix(0.60 * fr * np.exp(-(ax / (wn * 0.7)) ** 4) * _st(ZN0 - 0.01, ZN0 + 0.05, Z) * _st(ZB, ZB - 0.1, Z), _lin("#cfd2d8"))      # luz en el tabique
    mix(_st(0.752, 0.742, Z), _lin("#0d0d11"))                                                          # pantaloneta
    mix(0.55 * _st(T1 - 0.10, T1 + 0.0, Z) * _st(0.9, 0.5, np.hypot(x / TW, y / TD)), dk)             # sombra bajo la cabeza
    mix(0.35 * _g(Z - 0.775, 0.022), dk)
    # pantaloneta de tela con pretina
    a = np.linspace(-math.pi, math.pi, 120, endpoint=False)
    def aro(nm, zc, rr, gr, c):
        q = np.zeros((12, 120, 3))
        for j, t in enumerate(np.linspace(-1, 1, 12)):
            w_, d_ = TW * 0.985 + gr * (1 - t ** 6 * 0.98), TD + 0.004 + gr * (1 - t ** 6 * 0.98)
            q[j] = np.stack([w_ * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** ex, -d_ * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** ex, np.full(120, zc - oz + rr * t)], -1)
        return _grid(name + nm, q, _vmat("jc_tela_" + c, 0.95, 0.12, 0.35, 170, 0.35), parent, np.ones(q.shape) * _lin(c), caps=False)
    aro("_pretina", 0.728, 0.034, 0.030, "#17171d")
    aro("_vivo_p", 0.708, 0.004, 0.0325, "#3a3a46")
    return _grid(name + "_moai", P, _stone_mat(), parent, C)


def _sixty_seven(name, parent, oz):
    g = empty(name + "_67", (0.02, -TD - 0.105, 1.475 - oz), parent)
    font = None
    for p in ("C:/Windows/Fonts/ARLRDBD.TTF", "C:/Windows/Fonts/ariblk.ttf"):
        try:
            font = bpy.data.fonts.load(p, check_existing=True)
            break
        except Exception:
            pass
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    rg = np.random.default_rng(67)
    for i, ch in enumerate("67"):
        for nm, off, ext, y, m in (("oro", 0.013, 0.030, 0.0, _metal("jc_oro", "#f0b41c", 0.22)), ("dia", -0.006, 0.010, -0.030, _diamonds())):
            cu = bpy.data.curves.new(name + "_67_" + nm, "FONT")
            cu.body, cu.size, cu.align_x, cu.align_y = ch, 0.39, "CENTER", "CENTER"
            cu.extrude, cu.offset, cu.bevel_depth, cu.bevel_resolution = ext, off, 0.007, 4
            if font:
                cu.font = font
            cu.materials.append(m)
            o = link(bpy.data.objects.new(cu.name, cu))
            o.parent = g
            o.location = (-0.092 + i * 0.184, y - 0.004 * i, 0.012 * i)
            o.rotation_euler = (math.pi / 2, 0, 0)
            if nm == "dia":
                bpy.context.view_layer.update()
                dg = bpy.context.evaluated_depsgraph_get()
                me = o.evaluated_get(dg).to_mesh()
                bvh = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p_.vertices) for p_ in me.polygons])
                dentro = lambda x, y: bvh.ray_cast(Vector((x, y, 1)), Vector((0, 0, -1)))[0]
                V, F_, K_ = [], [], []
                paso, R = 0.0172, 0.0092
                for iy in range(-18, 19):
                    for ix in range(-18, 19):
                        gx, gy = (ix + 0.5 * (iy % 2)) * paso, iy * paso * 0.866
                        if not all(dentro(gx + dx * R * 0.62, gy + dy * R * 0.62) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                            continue
                        z0 = dentro(gx, gy).z
                        b0, rot = len(V), rg.uniform(0, 0.8)
                        for rr, zz in ((R, 0.0), (R, 0.0022), (R * 0.56, 0.0066)):       # brillante: filetín, corona y mesa
                            for k in range(8):
                                t = rot + k * math.pi / 4
                                V.append((gx + rr * math.cos(t), gy + rr * math.sin(t), z0 + zz))
                        for ring in (0, 1):
                            for k in range(8):
                                k2 = (k + 1) % 8
                                F_.append((b0 + 8 * ring + k, b0 + 8 * ring + k2, b0 + 8 * ring + 8 + k2, b0 + 8 * ring + 8 + k))
                                K_.append(_lin(("#ffffff", "#cfe9f5", "#9fc4d6", "#f3fbff", "#7fa6bb")[rg.integers(5)]))
                        F_.append(tuple(b0 + 16 + k for k in range(8)))
                        K_.append(_lin(("#ffffff", "#e6f6fc", "#ffffff")[rg.integers(3)]))
                gem = _mesh(name + "_brillantes", V, F_, K_, _gloss("jc_brillante", 0.06, 1.0, coat=0.5, emit=0.22), g)
                gem.location, gem.rotation_euler = o.location, o.rotation_euler
                o.evaluated_get(dg).to_mesh_clear()
    return g


# ---------------------------------------------------------------- brazos, piernas, zuecos y accesorios
def _stone(z):
    return _lin("#9a9da4")


def _arm(name, sh, s):
    m = _stone_mat()
    _tube(name + "_brazo", [(-0.045 * s, 0, 0.025), (0.0, 0, -0.03), (0.085 * s, 0.012, -0.20), (0.150 * s, 0.012, -0.35), (0.225 * s, -0.012, -0.50),
                            (0.275 * s, -0.035, -0.605)],
          [0.050, 0.058, 0.050, 0.044, 0.038, (0.031, 0.030)], m, sh, _stone)
    h = empty(name + "_mano", (0.279 * s, -0.038, -0.612), sh)
    h.rotation_euler = (-0.18, -0.26 * s, 0)
    h.scale = (1.22,) * 3
    _tube(name + "_palma", [(-0.012 * s, 0.004, 0.075), (0, 0, 0.0), (0, 0, -0.05), (0, -0.004, -0.105)], [(0.024, 0.024), (0.026, 0.030), (0.029, 0.048), (0.027, 0.050)], m, h, _stone)
    for k in range(4):
        y = -0.044 + k * 0.029
        ln = (0.088, 0.105, 0.098, 0.074)[k]
        _tube(name + "_dedo", [(0, y, -0.095), (-0.004 * s, y * 1.10, -0.095 - ln * 0.5), (-0.024 * s, y * 1.10, -0.095 - ln)], [0.0175, 0.0170, 0.0145], m, h, _stone, m=8)
    _tube(name + "_pulgar", [(-0.006 * s, -0.036, -0.028), (-0.014 * s, -0.075, -0.066), (-0.020 * s, -0.084, -0.112)], [0.018, 0.016, 0.011], m, h, _stone, m=8)
    return h


def _leg(name, hp, s):
    m = _stone_mat()
    blk, st = _lin("#121216"), _lin("#8d9098")

    def col(z):
        return blk if z > -0.27 else st
    _tube(name + "_pierna", [(0, 0, 0.02), (0.002 * s, 0, -0.10), (0.004 * s, -0.012, -0.22), (0.012 * s, -0.045, -0.31), (0.018 * s, -0.012, -0.43),
                             (0.008 * s, 0.022, -0.56), (0.006 * s, 0.020, -0.645)],
          [0.100, 0.092, 0.070, 0.054, 0.053, 0.040, 0.031], m, hp, col, m=28)
    _tube(name + "_ruedo", [(0.060 * math.cos(t) + 0.006 * s, 0.060 * math.sin(t) - 0.030, -0.268) for t in np.linspace(0, 2 * math.pi, 13)], [0.007] * 13, _vmat("jc_tela_#17171d", 0.95, 0.12, 0.35, 170, 0.35), hp, lambda z: _lin("#17171d"), m=8)
    # zueco rojo: suela, capellada con huecos, correa y vivos amarillos
    f = empty(name + "_zueco", (0.006 * s, 0, -HIP), hp)
    f.rotation_euler = (0, 0, 0.12 * s)
    red, drk = L.plastic("#e01b1d", 0.30), L.plastic("#7d0c10", 0.5)
    n, mm = 26, 36
    v = -np.cos(np.linspace(0.02, math.pi - 0.02, n))
    P = np.zeros((n, mm, 3))
    a = np.linspace(0, 2 * math.pi, mm, endpoint=False)
    for j, t in enumerate(v):           # t=-1 punta (adelante), 1 talón
        w = 0.082 * (1 - np.abs(t) ** 2.6) ** 0.42 * (1.10 if t < 0 else 0.92) + 0.004
        h = np.interp(t, [-1, -0.8, -0.35, 0.05, 0.3, 1], [0.040, 0.080, 0.112, 0.108, 0.070, 0.052])
        ca, sa = np.cos(a), np.sin(a)
        P[j, :, 0] = w * np.sign(ca) * np.abs(ca) ** 0.8
        P[j, :, 1] = -0.045 + t * 0.158
        P[j, :, 2] = np.where(sa > 0, 0.032 + (h - 0.032) * np.abs(sa) ** 0.8, 0.032 - 0.032 * np.abs(sa) ** 0.4)
    kp = np.clip((1 - np.abs(v) ** 5) / (1 - 0.90 ** 5), 0, 1) ** 0.5            # puntas redondas, sin pellizco
    P[..., 2] = 0.030 + (P[..., 2] - 0.030) * kp[:, None]
    _grid(name + "_zueco_m", P, red, f)
    sole = P.copy()
    sole[..., 0] *= 1.07
    sole[..., 1] = -0.045 + (sole[..., 1] + 0.045) * 1.04
    sole[..., 2] = np.clip(sole[..., 2], 0, 0.026)
    _grid(name + "_suela", sole, L.plastic("#b81216", 0.45), f)
    sphere(name + "_boca_zueco", 1.0, (0, 0.050, 0.066), L.plastic("#3a0507", 0.8), f, scale=(0.066, 0.062, 0.016), seg=28)
    for kz in range(3):
        c = P[:, [0, mm // 2]]
        for lado, sg in ((0, 1), (mm // 2, -1)):
            pts = P[4:-4:3, lado] * np.array([1.045, 1.0, 0.0]) + np.array([0, 0, 0.007 + 0.0085 * kz])
            _tube(name + "_surco", pts, [0.0028] * len(pts), L.plastic("#8d0d11", 0.6), f, m=6)
    for ix in (-1, 0, 1):
        for iy in range(3):
            cyl(name + "_hueco", 0.0085, 0.01, (ix * 0.034, -0.158 + iy * 0.034, 0.080 + iy * 0.0165 - abs(ix) * 0.012), drk, f, rot=(0.42, ix * 0.35, 0), verts=10)
    for sx in (-1, 1):
        _tube(name + "_vivo", [(0.060 * sx, -0.150, 0.042), (0.090 * sx, -0.080, 0.046), (0.088 * sx, -0.015, 0.044)], [0.007, 0.012, 0.005], L.plastic("#ffb51f", 0.35), f, m=8)
        cyl(name + "_boton", 0.014, 0.012, (0.082 * sx, 0.012, 0.074), L.plastic("#f2f2f2", 0.3), f, rot=(0, math.pi / 2, 0), verts=12)
    _tube(name + "_correa", [(-0.080, 0.012, 0.074), (-0.064, 0.090, 0.082), (0, 0.122, 0.085), (0.064, 0.090, 0.082), (0.080, 0.012, 0.074)],
          [(0.010, 0.016)] * 5, red, f, m=8)


def _voxels(name, rows, pal, px, depth, parent, edge):
    """Objeto de píxeles: bloques por color, con un borde un poco más grande detrás."""
    n, m = len(rows), max(map(len, rows))
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == " ":
                continue
            p = ((c - (m - 1) / 2) * px, 0, ((n - 1) / 2 - r) * px)
            box(name + "_px", (px, depth, px), p, L.plastic(pal[ch], 0.22), parent, bevel=px * 0.07)
            box(name + "_bd", (px * 1.22, depth * 0.72, px * 1.22), p, edge, parent)


def _sword(name, parent):
    """Espada morada de píxeles, atravesada en la cintura (lado derecho de JC)."""
    g = empty(name + "_espada", (-0.47, 0.20, 0.86), parent)
    g.rotation_euler = (0, -math.pi / 4, math.pi / 2)
    ed, _, b = L._new("jc_borde_morado")
    b.inputs["Base Color"].default_value = (*_lin("#a02cff"), 1)
    b.inputs["Emission Color"].default_value = (*_lin("#a02cff"), 1)
    b.inputs["Emission Strength"].default_value = 0.9
    N = 17
    cel = {}
    for k in range(5, N):                                   # hoja en diagonal
        for d, ch in ((0, "d"), (1, "b"), (-1, "a")):
            if 0 <= k + d < N:
                cel[(k, k + d)] = ch if (k % 2 or d) else "b"
    cel[(N - 1, N - 1)] = "d"
    for q in range(-3, 4):                                  # guarda, perpendicular a la hoja
        for e, ch in ((0, "c"), (1, "a")):
            cel[(5 + q, 5 - q + e)] = ch if abs(q) < 3 else "k"
    for k in (2, 3, 4):                                     # mango
        cel[(k, k)] = "e"
        cel[(k, k - 1)] = "a"
    for c in ((0, 0), (0, 1), (1, 0), (1, 1)):              # pomo
        cel[c] = "c" if sum(c) % 2 else "a"
    rows = ["".join(cel.get((i, j), " ") for j in range(N)) for i in range(N)]
    _voxels(name + "_esp", rows, dict(a="#5a21c9", b="#8b4df0", c="#3c0f9a", d="#c3a6ff", e="#8d2fb8", k="#241046"), 0.070, 0.064, g, ed)
    return g


def _charm(name, parent):
    """Amuleto dorado de píxeles (lado izquierdo)."""
    g = empty(name + "_amuleto", (0.43, -0.02, 0.86), parent)
    g.rotation_euler = (0, math.pi / 2, math.pi / 2)
    ed = L.plastic("#3a1d08", 0.5)
    rows = ["  mmmm  ", " myyyym ", " mygygm ", " myyyym ", "mmyccymm", "mycyycym", " mygyym ", " mycgym ", " myyyym ", "  mmmm  "]
    _voxels(name + "_amu", rows, dict(m="#a4571b", y="#e9d271", c="#f6eec0", g="#1fa851"), 0.046, 0.085, g, ed)
    return g


# ---------------------------------------------------------------- el avatar
class JCAvatar(RobloxAvatar):
    def __init__(self, name="JC", loc=(0, 0, 0), yaw=0.0, scale=1.0, props=True):
        self.name = name
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (scale,) * 3
        r = self.root
        self.torso = empty(name + "_torso", (0, 0, 1.15), r)
        _moai(name, self.torso, 1.15)
        self.n67 = _sixty_seven(name, self.torso, 1.15)
        self.neck = empty(name + "_neck", (0, 0, NECK), r)
        self.head = empty(name + "_cabeza", (0, -0.02, HH - 0.025), self.neck)
        self.skull = _head(name, self.head)
        import isla_cara as CARA
        self.eyes = CARA.ojos(name, self.head, _front, EX, EZ, iris=("#3d1b09", "#9a5a26"))
        self.mouths = CARA.boca(name, self.head, _front, MZ, grosor=0.72)
        self.hair = _hair(name, self.head)
        _barba(name, self.head)
        self.brows = CARA.cejas(name, self.head, _front, EX, EZ + 0.172)
        self.track = CARA.Track(self.eyes, self.brows, self.mouths, [self.skull])
        self.hips, self.shoulders, self.hands = [], [], []
        for s in (-1, 1):
            hp = empty(name + "_hip", (0.165 * s, 0.02, HIP), r)
            _leg(name, hp, s)
            self.hips.append(hp)
            sh = empty(name + "_shoulder", ((TW + 0.03) * s, 0.01, 1.36), r)
            self.hands.append(_arm(name, sh, s))
            self.shoulders.append(sh)
        self.sword = _sword(name, r) if props else None
        self.charm = _charm(name, r) if props else None
        self.mouth = None
        ALL.append(self)

    def arms(self, f, pose, dur=6):
        """Igual que el resto; "up" se abre en V porque la cabeza de JC es enorme."""
        if pose != "up":
            return super().arms(f, pose, dur)
        for s, sh in zip((-1, 1), self.shoulders):
            for i, v in enumerate((0.0, -2.05 * s, 0.0)):
                key(sh, "rotation_euler", f, index=i)
                key(sh, "rotation_euler", f + dur, v, index=i)


def make_jc(loc=(0, 0, 0), yaw=0.0, scale=1.0, props=True):
    return JCAvatar("JC", loc, yaw, scale, props)
