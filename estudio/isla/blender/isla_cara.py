"""Motor de caras del estudio (JC y todos los secundarios).

- Geometría: ojos con iris, párpados y pestañas; cejas con pelitos; boca con labios, dientes y lengua; cachetes que suben.
- Actuación: las expresiones no saltan, llegan con un resorte suave; la mirada se mueve sola y se adelanta a la cabeza;
  los parpadeos cierran y abren con ritmo real; al hablar los labios siguen las letras de cada palabra del audio.

El rig se arma con ojos(), cejas() y boca() y lo anima Track (misma interfaz que FaceTrack: set, talk, blinks, bake).
"""
import json
import math
import os
import random
import re

import bpy
import numpy as np

from isla_lib import empty, sphere, link, _fcurves
import isla_faces as FACES
import isla_look as L

VOZ = []          # [(f0, f1, [(frame, letra)...], [frames donde empieza cada palabra])]


def cargar_voz(proj, fps=30):
    """Lee timeline.json y audio/<id>.json para saber qué letra suena en cada fotograma."""
    VOZ.clear()
    try:
        tl = json.load(open(os.path.join(proj, "timeline.json"), encoding="utf-8"))
        for l in tl.get("lines", []):
            p = os.path.join(proj, "audio", l["id"] + ".json")
            if not os.path.exists(p):
                continue
            le, pa, ini = [], [], None          # f0 del timeline ya es donde empieza la primera palabra dicha
            for w in json.load(open(p, encoding="utf-8")).get("words", []):
                t = re.sub(r"\[.*?\]", "", w["w"]).lower()
                t = re.sub(r"[^a-záéíóúüñ]", "", t)
                if not t or w["end"] <= w["start"]:
                    continue
                ini = w["start"] if ini is None else ini
                w = dict(w, start=w["start"] - ini, end=w["end"] - ini)
                pa.append(l["f0"] + 1 + w["start"] * fps)
                for i, c in enumerate(t):
                    le.append((l["f0"] + 1 + (w["start"] + (w["end"] - w["start"]) * i / len(t)) * fps, c))
                le.append((l["f0"] + 1 + w["end"] * fps, " "))
            VOZ.append((l["f0"] + 1, l["f1"] + 1, le, pa))
    except Exception as e:
        print("[cara] sin datos de voz:", e)


# ---------------------------------------------------------------- geometría
MOUTH = {  # ancho, comisura (sube +), abertura, grosor arriba, grosor abajo, onda
    "smile": (0.150, 0.050, 0.000, 0.017, 0.024, 0), "grin": (0.170, 0.052, 0.056, 0.016, 0.022, 0),
    "talk": (0.122, 0.016, 0.056, 0.018, 0.025, 0), "o": (0.068, 0.0, 0.062, 0.019, 0.024, 0),
    "flat": (0.124, 0.010, 0.0, 0.019, 0.026, 0), "frown": (0.112, -0.034, 0.0, 0.019, 0.027, 0),
    "wavy": (0.118, -0.012, 0.010, 0.017, 0.022, 0.004), "shout": (0.146, 0.038, 0.098, 0.016, 0.022, 0),
    "hum": (0.082, 0.004, 0.0, 0.022, 0.028, 0),
    "grito": (0.185, 0.026, 0.168, 0.016, 0.022, 0), "susto": (0.128, -0.030, 0.150, 0.016, 0.022, 0.003)}          # boca enorme de caricatura: gritos y sustos
FACES.EXPR.update(grito=("angry", "grito"), panico=("wide", "susto"))


def boca(name, parent, front, MZ, k=1.0, grosor=1.0, labio=("#8f4a30", "#a35539", "#bd6e52", "#9c5238"), claro="#e86a72"):
    """Una sola malla (labios, interior, dientes, lengua) con una forma por gesto; la base es "flat"."""
    from isla_jc import _g, _lin, _st, _skin_mat
    n, m = 37, 14

    def lip(which, spec):
        w, cor, op, tu, tl, wav = spec
        w, cor, op, tu, tl, wav = w * k, cor * k, op * k, tu * k * grosor, tl * k * grosor, wav * k
        t = np.linspace(-1, 1, n)
        x = w * np.sin(t * math.pi / 2 * 0.98)
        prof = np.clip(1 - np.abs(t) ** 2.0, 0, 1) ** 0.72
        line = MZ + cor * np.abs(t) ** 2.0 - 0.35 * cor + wav * np.sin(t * 7)
        gap = op * np.clip(1 - np.abs(t) ** 2.2, 0, 1) ** 0.6
        a = np.linspace(0, 2 * math.pi, m, endpoint=False)
        if which == "u":
            r = tu * 0.78 * prof + 0.0022 * k
            r = r * (1 - 0.16 * _g(t, 0.10) + 0.08 * _g(np.abs(t) - 0.28, 0.2))
            zc, out = line + r * 0.82 + gap * 0.22, 0.012 * prof * k
        else:
            r = tl * 0.92 * prof + 0.0022 * k
            zc, out = line - r * 0.82 - gap * 0.78, 0.015 * prof * k
        P = np.zeros((n, m, 3))
        yc = front(x, zc) - out * 0.35
        P[..., 0] = x[:, None]
        P[..., 1] = yc[:, None] - np.cos(a)[None] * (out + 0.004 * k)[:, None]
        P[..., 2] = zc[:, None] + np.sin(a)[None] * r[:, None]
        return P

    def inner(nm, kind):
        w, cor, op, *_ = MOUTH[nm]
        op0 = op
        w, cor, op = w * k, cor * k, op * k
        t = np.linspace(-1, 1, 25)
        x = w * 0.94 * np.sin(t * math.pi / 2)
        g = np.clip(1 - np.abs(t) ** 2.2, 0, 1) ** 0.6 * op + 0.001
        line = MZ + cor * t ** 2 - 0.35 * cor
        zu, zl = line + g * 0.22 + 0.010 * k * (op > 0), line - g * 0.78 - 0.010 * k * (op > 0)
        if kind == "d":
            x = x * 0.86
            zu = np.minimum(zu, MZ - 0.35 * cor + op * 0.22 + 0.60 * cor * t ** 2 + 0.006 * k)
            zl = zu - 0.010 * k * (op > 0) - np.minimum(0.026 * k, g * 0.40)
        if kind == "t":
            x, zu = x * 0.55, zl + (0.016 * k + g * 0.30) * np.clip(1 - t * t, 0, 1) ** 0.5
        off = {"i": 0.003, "d": 0.0075, "t": 0.0095}[kind] * k
        if op0 <= 0.02 or (kind == "d" and MOUTH[nm][0] < 0.09):
            off = -0.018 * k
        if nm in ("grito", "susto"):
            off = {"i": 0.013, "d": 0.019, "t": 0.022}[kind] * k
        off = off * (1 - t ** 4) - 0.012 * k * t ** 8
        P = np.zeros((4, 25, 3))
        for j, q in enumerate(np.linspace(0, 1, 4)):
            zz = zl + (zu - zl) * q
            P[j, :, 0], P[j, :, 1], P[j, :, 2] = x, front(x, zz) - off - 0.004 * k * math.sin(q * math.pi) * (off > 0), zz
        return P

    def todo(nm):
        return np.concatenate([lip("u", MOUTH[nm]).reshape(-1, 3), lip("l", MOUTH[nm]).reshape(-1, 3)] + [inner(nm, q).reshape(-1, 3) for q in "idt"])
    F_, M_, C_ = [], [], []
    b = 0
    a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    for wh, c0, c1 in (("u", labio[0], labio[1]), ("l", labio[2], labio[3])):
        for j in range(n - 1):
            for i in range(m):
                F_.append((b + j * m + i, b + j * m + (i + 1) % m, b + (j + 1) * m + (i + 1) % m, b + (j + 1) * m + i))
                M_.append(0)
        kk = (np.sin(a) * 0.5 + 0.5)[None, :, None]
        C = np.ones((n, m, 3)) * (_lin(c0) * kk + _lin(c1) * (1 - kk))
        dentro = _st(0.35, 0.95, -np.sin(a) if wh == "u" else np.sin(a))[None, :, None]
        C_.append((C * (1 - 0.55 * dentro) + _lin("#3a1210") * 0.55 * dentro).reshape(-1, 3))
        b += n * m
    for q, c in (("i", "#4a1218"), ("d", "#ffffff"), ("t", claro)):
        for j in range(3):
            for i in range(24):
                F_.append((b + j * 25 + i, b + j * 25 + i + 1, b + (j + 1) * 25 + i + 1, b + (j + 1) * 25 + i))
                M_.append({"i": 1, "d": 2, "t": 3}[q])
        C_.append(np.ones((100, 3)) * _lin(c))
        b += 100
    P0 = todo("flat")
    me = bpy.data.meshes.new(name + "_boca")
    me.from_pydata(P0.tolist(), [], F_)
    for mt in (_skin_mat(), L.plastic("#4a1218", 0.5), L.plastic("#ffffff", 0.18), L.plastic(claro, 0.3)):
        me.materials.append(mt)
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    c = np.ones((len(P0), 4), np.float32)
    c[:, :3] = np.concatenate(C_)
    at.data.foreach_set("color", c.ravel())
    me.polygons.foreach_set("material_index", M_)
    me.polygons.foreach_set("use_smooth", [True] * len(F_))
    me.update()
    o = link(bpy.data.objects.new(name + "_boca", me))
    o.parent = parent
    o.shape_key_add(name="Basis", from_mix=False)
    for nm in MOUTH:
        if nm != "flat":
            kb = o.shape_key_add(name=nm, from_mix=False)
            kb.data.foreach_set("co", todo(nm).ravel().astype(np.float32))
            kb.value = 0.0
    return o


def _shell(name, upper, mat, parent, col, borde):
    """Media cáscara del párpado (radio 1): el borde queda en z=0 y se gira para abrir o cerrar."""
    from isla_jc import _grid, _lin
    n, m = 22, 56
    e = (np.arange(n) / (n - 1)) * math.pi / 2 * 0.995
    a = 2 * math.pi * np.arange(m) / m
    P = np.zeros((n, m, 3))
    P[..., 0] = np.cos(e)[:, None] * np.sin(a)
    P[..., 1] = -np.cos(e)[:, None] * np.cos(a)
    P[..., 2] = np.sin(e)[:, None] * (1 if upper else -1)
    P = np.concatenate([P[:1] * np.array([0.93, 0.93, 1.0]), P])
    C = np.ones(P.shape) * (_lin(col) if isinstance(col, str) else col)
    C[:3 if upper else 2] = _lin(borde)
    if not upper:
        P = P[:, ::-1]
    return _grid(name, P, mat, parent, C)


def ojos(name, head, front, EX, EZ, sx=0.112, sy=0.080, sz=0.128, hondo=0.055, piel="#b06a40", iris=("#4a210b", "#b06a2c"),
         pestanas=False, giro=0.26, cruce=0.13):
    from isla_jc import _grid, _gloss, _lin, _st, _tube, _skin_mat, _mesh
    out = []
    rg = np.random.default_rng(11)
    fib0 = rg.uniform(0, 1, 150)
    for s in (-1, 1):
        x0 = EX * s
        g = empty(name + "_ojo", (x0, float(front(np.array(x0), np.array(EZ))) + hondo, EZ), head)
        g.rotation_euler = (0, 0, giro * s)
        g.scale = (sx, sy, sz)
        e, a = np.meshgrid(np.linspace(-1.55, 1.55, 40), np.linspace(-math.pi, math.pi, 72, endpoint=False), indexing="ij")
        P = np.stack([0.95 * np.cos(e) * np.sin(a), -0.95 * np.cos(e) * np.cos(a), 0.95 * np.sin(e)], -1)
        som = (0.50 * _st(0.20, 0.72, P[..., 2]) + 0.30 * _st(0.60, 0.95, np.abs(P[..., 0])))[..., None]
        _grid(name + "_globo", P, _gloss("jc_globo", 0.12, 0.5, coat=0.4), g, _lin("#ffffff") * (1 - som) + _lin("#b98f86") * som)
        look = empty(name + "_mirada", (0, 0, 0), g)
        nr, na, R = 26, 150, 0.64
        P, C = np.zeros((nr, na, 3)), np.zeros((nr, na, 3))
        a = np.linspace(0, 2 * math.pi, na, endpoint=False)
        fib = np.convolve(np.tile(fib0, 3), [0.25, 0.5, 0.25], "same")[na:2 * na]
        for j in range(nr):
            t = j / (nr - 1)
            q = R * t + 1e-3
            xx, zz = q * np.cos(a) - cruce * s, q * np.sin(a) * 0.92
            P[j] = np.stack([xx, -(0.956 + 0.006 * (1 - t)) * np.sqrt(np.clip(1 - xx * xx - zz * zz, 0, None)), zz], -1)
            pup, limb = float(_st(0.53, 0.58, np.array(t))), float(_st(0.82, 0.97, np.array(t)))
            luz = np.clip(0.55 - 0.55 * np.sin(a), 0.05, 1.1)[:, None]
            cc = (_lin(iris[0]) * (1 - luz) + _lin(iris[1]) * luz) * (0.62 + 0.75 * fib[:, None] * (0.4 + 0.6 * t))
            C[j] = (cc * (1 - limb) + _lin("#170a05") * limb) * pup + _lin("#040303") * (1 - pup)
        _grid(name + "_iris", P[::-1], _gloss("jc_iris", 0.45, 0.08, coat=0.0, emit=0.10), look, C[::-1], caps=False)
        blanco = _gloss("jc_brillo_ojo", 0.1, 0.5, emit=0.9)
        for nm, rr, bx, bz in (("_brillo", 0.15, -0.20, 0.24), ("_brillo2", 0.07, 0.20, -0.22)):
            bx -= cruce * s
            t = np.linspace(0, 2 * math.pi, 24, endpoint=False)
            Q = np.zeros((3, 24, 3))
            for j, q in enumerate((1e-3, 0.6, 1.0)):
                xx, zz = bx + rr * q * np.cos(t), bz + rr * q * 0.95 * np.sin(t)
                Q[j] = np.stack([xx, -0.969 * np.sqrt(np.clip(1 - xx * xx - zz * zz, 0, None)), zz], -1)
            _grid(name + nm, Q[::-1], blanco, look, np.ones(Q.shape), caps=False)
        tilt = empty(name + "_parpados", (0, 0, 0), g)
        up = _shell(name + "_parp_sup", True, _skin_mat(), tilt, piel, "#2a120a")
        lo = _shell(name + "_parp_inf", False, _skin_mat(), tilt, piel, "#7a4028")
        lo.scale, up.scale = (1.015,) * 3, (1.03,) * 3
        if pestanas:                 # pestañas hacia la esquina de afuera, pegadas al borde del párpado
            for q in range(5):
                an = s * (0.55 + 0.20 * q)
                p0 = np.array([math.sin(an), -math.cos(an), 0.0]) * 1.0
                ou = np.array([math.sin(an + 0.35 * s), -math.cos(an + 0.35 * s), 0.0])
                ln = 0.20 + 0.05 * q
                _tube(name + "_pestana", [p0, p0 + ou * ln * 0.55 + np.array([0, 0, 0.05]), p0 + ou * ln + np.array([0, 0, 0.20])],
                      [0.036, 0.026, 0.006], L.plastic("#1a0d08", 0.5), up, m=6)
        out.append(dict(s=s, up=up, lo=lo, tilt=tilt, look=look, g=g))
    return out


def cejas(name, head, front, EX, ZB, ancho=0.082, alto=0.017, arco=0.018, color="#2a150e", pelitos=True):
    from isla_jc import _tube, _vmat, _lin, _fuzz
    out = []
    for s in (-1, 1):
        y0 = float(front(np.array(EX * s), np.array(ZB)))
        g = empty(name + "_ceja", (EX * s, y0, ZB), head)
        t = np.linspace(-1, 1, 9)
        x = ancho * t
        z = arco * (1 - (t * s - 0.15) ** 2)                      # el arco sube hacia afuera
        y = front(EX * s + x, ZB + z) - 0.002 - y0
        gr = [max(0.12, (1 - abs(q) ** 2.4)) * (1.0 - 0.28 * q * s) for q in t]
        _tube(name + "_ceja_m", np.stack([x, y, z], -1), [(alto * 0.62 * q, 0.0065) for q in gr], _vmat("jc_ceja_" + color, 0.9, 0.1), g, lambda _z: _lin(color), m=8)
        if pelitos:
            rg = np.random.default_rng(20 + s)
            k = 230
            u = rg.uniform(-0.96, 0.96, k)
            xx = ancho * u
            zz = arco * (1 - (u * s - 0.15) ** 2) + rg.normal(0, alto * 0.24, k) * (1 - np.abs(u) ** 3)
            yy = front(EX * s + xx, ZB + zz) - 0.006 - y0
            _fuzz(name + "_ceja_p", np.stack([xx, yy, zz], -1), np.stack([np.full(k, 0.95 * s), np.full(k, -0.22), 0.45 - 0.7 * (u * s)], -1), alto * 0.95, alto * 0.10, color, g, 30 + s)
        h = 0.01
        ex, zb = np.array(EX * s), np.array(ZB)
        g["fx"] = float((front(ex + h, zb) - front(ex - h, zb)) / (2 * h))
        g["fz"] = float((front(ex, zb + h) - front(ex, zb - h)) / (2 * h))
        g["cz"] = float((front(ex, zb + 0.03) + front(ex, zb - 0.03) - 2 * front(ex, zb)) / 0.0009)
        out.append((s, g))
    return out


# ---------------------------------------------------------------- actuación
#          párpado arriba, párpado abajo, giro, ceja sube, ceja gira
EYE = {"open": (0.74, -0.92, -0.02, 0.0, 0.0), "blink": (-0.50, -0.52, 0.0, -0.006, 0.0), "happy": (0.72, -0.50, -0.05, 0.016, -0.06),
       "wide": (0.93, -0.96, 0.0, 0.032, -0.04), "angry": (0.46, -0.76, 0.22, -0.022, 0.26), "sad": (0.52, -0.86, -0.22, 0.010, -0.28),
       "worried": (0.76, -0.90, -0.14, 0.020, -0.24), "determined": (0.50, -0.70, 0.12, -0.014, 0.16), "closed": (-0.50, -0.52, -0.05, 0.004, -0.05)}
VIS = {}
for _c, _v in {"aá": dict(talk=1.0, shout=0.12), "eé": dict(talk=0.62, grin=0.25), "iíy": dict(grin=0.42, talk=0.12), "oó": dict(o=1.0),
               "uúüw": dict(o=0.55, hum=0.45), "mbp": dict(hum=0.35), "fv": dict(talk=0.14), "sczxjg": dict(talk=0.28, grin=0.14),
               "ltdnrñ": dict(talk=0.36), "hkq": dict(talk=0.40), " ": {}}.items():
    for _q in _c:
        VIS[_q] = _v


def _resorte(obj, cortes, w=0.75, z=0.82):
    """Sigue el valor objetivo con un resorte amortiguado; en los cortes de plano salta directo."""
    x, v = float(obj[0]), 0.0
    out = np.empty(len(obj))
    for i, t in enumerate(obj):
        if i in cortes:
            x, v = float(t), 0.0
        else:
            for _ in range(2):
                v += ((t - x) * w * w - 2 * z * w * v) * 0.5
                x += v * 0.5
        out[i] = x
    return out


def _escribe(idb, path, index, vals, eps):
    """Escribe una curva completa de golpe (mucho más rápido que clave por clave)."""
    v = np.asarray(vals, float)
    d = np.abs(np.diff(v)) > eps
    keep = np.zeros(len(v), bool)
    keep[0] = keep[-1] = True
    keep[1:] |= d
    keep[:-1] |= d
    fr = np.nonzero(keep)[0]
    if index is None:
        idb.keyframe_insert(path, frame=1)
    else:
        idb.keyframe_insert(path, index=index, frame=1)
    fc = next(c for c in _fcurves(idb) if c.data_path == path and (index is None or c.array_index == index))
    kp = fc.keyframe_points
    if len(kp) > 1:
        kp.clear()
        kp.add(1)
    if len(fr) > 1:
        kp.add(len(fr) - len(kp))
    co = np.empty(2 * len(kp), np.float32)
    co[0::2], co[1::2] = (fr + 1)[:len(kp)], v[fr][:len(kp)]
    kp.foreach_set("co", co)
    for q in kp:
        q.interpolation = "LINEAR"
    fc.update()


def suaviza_cuerpo(av, end, cortes):
    """Brazos y cabeza llegan a la pose con inercia y un pequeño rebote (sin tocar el ruido ni los cortes de plano)."""
    saltos = {c + q for c in cortes for q in (-1, 0, 1, 2)}
    for o, w, z in [(av.neck, 0.95, 0.68)] + [(h, 1.0, 0.62) for h in av.shoulders]:
        for fc in list(_fcurves(o)):
            if fc.data_path != "rotation_euler" or len(fc.keyframe_points) < 2:
                continue
            mods = [m for m in fc.modifiers if not m.mute]
            for m in mods:
                m.mute = True
            v = np.array([fc.evaluate(f) for f in range(1, end + 2)])
            for m in mods:
                m.mute = False
            if np.ptp(v) > 1e-4:
                _escribe(o, "rotation_euler", fc.array_index, _resorte(v, saltos, w, z), 1e-3)


class Track(FACES.FaceTrack):
    def __init__(self, eyes, brows, mouth, cheeks=(), escala=1.0):
        super().__init__(None, None)
        self.eyes, self.brows, self.mouth_o, self.cheeks, self.k = eyes, brows, mouth, list(cheeks), escala
        self.cortes, self.miradas, self.gritos = set(), [], []      # gritos: (f0, f1, fuerza 0-1) al hablar a gritos
        self.b0 = [tuple(g.location) for _, g in brows]

    def corte(self, f):
        self.cortes.add(int(f))

    def mira(self, f, yaw, pitch, dur):
        self.miradas.append((int(f), yaw, pitch, dur))

    def bake(self, end, rng):
        N = end + 1
        rng = random.Random(rng.random())
        base = sorted(enumerate(self.base), key=lambda b: (b[1][0], b[0]))
        ojo = np.zeros((N, 5))
        gestos_ = list(MOUTH)
        M_ = {g: np.zeros(N) for g in gestos_}
        bi, est = 0, []
        for i in range(N):
            while bi + 1 < len(base) and base[bi + 1][1][0] <= i + 1:
                bi += 1
            _, e, m = base[bi][1]
            est.append((e, m))
            v = EYE.get(e, EYE["open"])
            if e == "happy" and m in ("shout", "grin"):            # risa: los ojos se achinan
                v = (0.44, 0.41, -0.02, 0.026, -0.05) if m == "shout" else (0.66, -0.42, -0.04, 0.016, -0.06)
            ojo[i] = v
            M_[m][i] = 1.0
        cachete = 0.55 * M_["smile"] + 1.0 * M_["grin"] + np.array([0.9 if (e == "happy" and m == "shout") else 0 for e, m in est])
        # --- habla: letras reales si hay audio; si no, sílabas
        habla = np.zeros(N)
        acento = np.zeros(N)
        vis = {g: np.zeros(N) for g in gestos_}
        for f0, f1 in self.talks:
            dat = next((d for d in VOZ if abs(d[0] - f0) <= 2), None)
            if dat and dat[2]:
                le, pa = dat[2], dat[3]
            else:
                le, f = [], float(f0)
                while f < f1:
                    le.append((f, rng.choice("aeoeai")))
                    le.append((f + rng.choice((2.5, 3.0)), rng.choice("mstnl ")))
                    f += rng.choice((4.5, 5.5, 6.0))
                pa = [q[0] for q in le[::6]]
            for j, (f, c) in enumerate(le):
                a, b = int(round(f)) - 2, int(round(le[j + 1][0] if j + 1 < len(le) else f1)) - 1      # los labios se adelantan un poco
                for i in range(max(0, a), min(N, max(b, a + 1))):
                    for g in gestos_:
                        vis[g][i] = VIS.get(c, {}).get(g, 0.0)
            habla[max(0, f0 - 1):min(N, f1)] = 1
            for f in pa[::3]:
                i = int(f) - 1
                fu = rng.uniform(0.4, 1.0)
                for q in range(9):
                    if 0 <= i + q < N:
                        acento[i + q] = max(acento[i + q], fu * math.sin(math.pi * (q + 1) / 10))
        for f0, f1, k, nm in self.gritos:
            for i in range(max(0, f0 - 3), min(N, f1)):
                ab = min(1.0, vis["talk"][i] + 1.3 * vis["shout"][i] + 0.8 * vis["o"][i] + 0.8 * vis["grin"][i])
                for g in gestos_:
                    vis[g][i] *= 1 - k
                vis[nm][i] = k * max(ab, 0.6)
        boca_ = {}
        for g in gestos_:
            if g == "flat":
                continue
            q = 0.42 if g in ("smile", "frown", "grin") else 0.12                      # la emoción se nota también al hablar
            boca_[g] = _resorte(M_[g] * (1 - habla) + (M_[g] * q + vis[g]) * habla, self.cortes, w=1.15, z=0.86)
        # --- mirada: pequeños saltos, adelantada al giro de la cabeza
        gx, gz = np.zeros(N), np.zeros(N)
        f, x, z = 0, 0.0, 0.0
        saltos = []
        while f < N:
            d = rng.randint(24, 72)
            gx[f:f + d], gz[f:f + d] = x, z
            f += d
            saltos.append(f)
            x, z = (0.0, 0.0) if rng.random() < 0.55 else (rng.uniform(-0.10, 0.10), rng.uniform(-0.05, 0.06))
        for f, yaw, pitch, dur in self.miradas:
            a, b = max(0, f - 3), min(N, f + dur + 10)
            sig = min([c for c in self.cortes if c > f] + [N])
            b = min(b, sig - 1)
            gx[a:b] = max(-0.20, min(0.20, yaw * 0.5))
            gz[a:b] = max(-0.14, min(0.14, -pitch * 0.4))
        gx, gz = _resorte(gx, self.cortes, 1.7, 0.95), _resorte(gz, self.cortes, 1.7, 0.95)
        # --- parpadeos
        cierre = np.zeros(N)
        for f in sorted(self.blinks_):
            if any(0 <= f + 6 - c <= 8 for c in self.cortes):
                continue
            for q, v in enumerate((0.45, 0.95, 1.0, 0.72, 0.38, 0.14)):
                if 0 <= f - 1 + q < N:
                    cierre[f - 1 + q] = max(cierre[f - 1 + q], v)
        S = [_resorte(ojo[:, c], self.cortes, *p) for c, p in enumerate(((0.95, 0.80), (0.85, 0.9), (0.7, 0.9), (0.62, 0.62), (0.62, 0.66)))]
        up = S[0] + 0.35 * gz + 0.05 * acento
        lo = S[1] + 0.25 * gz
        abierto = up > -0.3
        up = np.where(abierto, up * (1 - cierre) - 0.50 * cierre, up)
        lo = np.where(abierto, lo * (1 - cierre) - 0.52 * cierre, lo)
        au, al = -np.arcsin(np.clip(up, -0.99, 0.99)), -np.arcsin(np.clip(lo, -0.99, 0.99))
        for d in self.eyes:
            s = d["s"]
            _escribe(d["up"], "rotation_euler", 0, au, 2e-3)
            _escribe(d["lo"], "rotation_euler", 0, al, 2e-3)
            _escribe(d["tilt"], "rotation_euler", 1, np.where(True, -S[2], 0) * s, 2e-3)
            _escribe(d["look"], "rotation_euler", 2, gx, 1e-3)
            _escribe(d["look"], "rotation_euler", 0, -gz, 1e-3)
        asim = _resorte(np.array([0.004 if e in ("determined", "open") and m in ("smile", "flat") else 0.0 for e, m in est]), self.cortes, 0.5, 0.8)
        for (s, g), b in zip(self.brows, self.b0):
            dz = (S[3] + 0.010 * acento - 0.006 * cierre + asim * s) * self.k
            _escribe(g, "location", 2, b[2] + dz, 2e-4)
            _escribe(g, "location", 1, b[1] + g["fz"] * dz + 0.5 * g["cz"] * dz * dz - 0.003 * self.k, 2e-4)
            _escribe(g, "rotation_euler", 1, -S[4] * s, 2e-3)
            _escribe(g, "rotation_euler", 0, S[4] * s * g["fx"], 2e-3)
            _escribe(g, "rotation_euler", 2, S[4] * s * g["fz"], 2e-3)
        sk = self.mouth_o.data.shape_keys
        for g, v in boca_.items():
            _escribe(sk, f'key_blocks["{g}"].value', None, np.clip(v, 0, 1.0), 4e-3)
        abre = np.clip(boca_["grito"] + boca_["susto"], 0, 1)          # la barbita se recoge cuando la boca enorme llega al mentón
        if abre.max() > 0.05:
            for o in self.mouth_o.parent.children:
                if "_barbit" in o.name:
                    o.location = (0, 0, 0)
                    _escribe(o, "location", 1, 0.09 * np.clip(abre * 2.2, 0, 1), 2e-3)
        ch = _resorte(np.clip(cachete, 0, 1), self.cortes, 0.8, 0.85)
        for o in self.cheeks:
            _escribe(o.data.shape_keys, 'key_blocks["cachete"].value', None, ch, 4e-3)


def forma_cachete(o, P, ex, ez, sx, sz, sale, sube):
    """Clave de forma: al sonreír, el cachete sale y sube."""
    ax = np.abs(P[..., 0])
    w = np.exp(-(((ax - ex) / sx) ** 2 + ((P[..., 2] - ez) / sz) ** 2)) * (P[..., 1] < 0)
    Q = P.copy()
    Q[..., 1] -= sale * w
    Q[..., 2] += sube * w
    o.shape_key_add(name="Basis", from_mix=False)
    kb = o.shape_key_add(name="cachete", from_mix=False)
    kb.data.foreach_set("co", Q.reshape(-1, 3).ravel().astype(np.float32))
    kb.value = 0.0
