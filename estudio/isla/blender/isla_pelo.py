"""Pelo en mechones para todo el elenco (cabeza cilíndrica: radio 0.31, alto 0.62).

Cada peinado = un casquete peinado con surcos que nace justo en la línea del pelo + mechones que siguen la cabeza y
terminan en punta. Todo va en una sola malla con color por vértice, así que nada flota ni se ve como bloque.
    peinar(av, "messy", "#2a1a12", seed)      estilos: buzz short messy swoop curly long ponytail buns recogido picos
"""
import math
import random

import bpy
import numpy as np

from isla_lib import link
import isla_look as L

R, CR, TOP = 0.31, 0.085, 0.31
R0 = R - CR
ARC = CR * math.pi / 2


def _mat():
    if "pelo_estudio" in bpy.data.materials:
        return bpy.data.materials["pelo_estudio"]
    from isla_jc import _vcol
    m, nt, b = L._new("pelo_estudio")
    m.name = "pelo_estudio"
    nt.links.new(_vcol(nt).outputs["Color"], b.inputs["Base Color"])
    n = L._noise(nt, L._coord(nt, 1.0), 60, 3, 0.6)
    L._bump(nt, b, n.outputs["Fac"], 0.18, 0.006)
    L._set(b, 0.48, 0.42, coat=0.10)
    return m


def surf(a, u, off=0.0):
    """Punto sobre la cabeza: a = ángulo (0 = frente), u = distancia desde la coronilla, off = altura sobre la piel."""
    a, u, off = np.broadcast_arrays(np.asarray(a, float), np.asarray(u, float), np.asarray(off, float))
    ph = np.clip((u - R0) / CR, 0, math.pi / 2)
    r = np.where(u < R0, u, R0 + (CR + off) * np.sin(ph))
    z = np.where(u < R0, TOP + off, TOP - CR + (CR + off) * np.cos(ph)) - np.clip(u - R0 - ARC, 0, None)
    return np.stack([r * np.sin(a), -r * np.cos(a), z], -1)


def u_de_z(z):
    return R0 + ARC + (TOP - CR) - z


def linea(a, frente=0.185, sien=0.10, patilla=0.02, nuca=-0.17):
    """Altura del borde del pelo según el ángulo."""
    x = np.abs((np.asarray(a, float) + math.pi) % (2 * math.pi) - math.pi)
    return np.interp(x, [0, 0.55, 0.90, 1.15, 1.32, 1.62, 1.95, 2.4, math.pi],
                     [frente, frente - 0.006, (frente + sien) / 2 + 0.01, sien, patilla + 0.01, patilla, (patilla + nuca) / 2, nuca + 0.01, nuca])


class Pelo:
    def __init__(self, av, color, seed=0):
        from isla_jc import _lin
        self.av, self.c = av, _lin(color)
        self.rr = random.Random(seed)
        self.V, self.F, self.C, self.n = [], [], [], 0
        self.claro = self.c.mean() > 0.45

    def grid(self, P, col, loop=True):
        n, m = P.shape[:2]
        for j in range(n - 1):
            for i in range(m if loop else m - 1):
                k = (i + 1) % m
                self.F.append((self.n + j * m + i, self.n + j * m + k, self.n + (j + 1) * m + k, self.n + (j + 1) * m + i))
        self.V.append(P.reshape(-1, 3))
        self.C.append(np.broadcast_to(col, P.shape).reshape(-1, 3))
        self.n += n * m

    def casquete(self, alto=0.03, vol=0.0, giro=0.0, surcos=34, hondo=0.006, **kw):
        m, n = 168, 34
        a = np.linspace(-math.pi, math.pi, m, endpoint=False)
        uh = u_de_z(linea(a, **kw))
        t = np.linspace(0, 1, n) ** 0.9
        P, C = np.zeros((n, m, 3)), np.zeros((n, m, 3))
        for j, q in enumerate(t):
            borde = (1 - q ** 10) ** 0.5 if q < 1 else 0.0
            ph = a * surcos + giro * q * 9 + 1.3 * np.sin(a * 5)
            s = np.sin(ph) * min(1, q * 2.2)
            off = (alto + vol * (1 - q ** 2)) * borde + hondo * s * borde - 0.004 * (1 - borde)
            P[j] = surf(a, uh * max(q, 0.004), off)
            C[j] = self.c * (0.80 + 0.26 * s[:, None] + 0.18 * (1 - q)) * (0.62 if q == 1 else 1)
        self.grid(P[::-1], C[::-1])

    def mechon(self, pts, w, th, tono=1.0, punta=1.0, ns=11):
        """Mechón aplanado que sigue los puntos y termina en punta."""
        p = np.array(pts, float)
        p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        k = len(p) - 3
        T = np.linspace(0, k - 1e-6, ns)
        i = T.astype(int)
        u = (T - i)[:, None]
        a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
        q = 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
        tg = np.gradient(q, axis=0)
        tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
        nr = q - np.stack([0 * q[:, 0], 0 * q[:, 0] + 0.02, np.clip(q[:, 2], -0.6, 0.12)], -1)
        sd = np.cross(tg, nr)
        sd /= np.linalg.norm(sd, axis=1, keepdims=True) + 1e-9
        nn = np.cross(sd, tg)
        t = np.linspace(0, 1, ns)
        f = np.clip(t / 0.16, 0.25, 1) ** 0.5 * np.clip(1 - punta * t ** 2.4, 0, 1) ** 0.8 + 0.03
        an = np.linspace(0, 2 * math.pi, 10, endpoint=False)
        P = q[:, None] + sd[:, None] * (np.cos(an)[None] * (w * f)[:, None])[..., None] + nn[:, None] * (np.sin(an)[None] * (th * f)[:, None])[..., None]
        raya = np.array([1.0, 0.78, 1.16, 0.84, 1.10, 1.0, 0.7, 0.7, 0.7, 0.7])[None, :, None]
        tono *= self.rr.uniform(0.86, 1.16)
        self.grid(P[:, ::-1], (self.c * tono * raya * (0.82 + 0.34 * np.sin(t * math.pi))[:, None, None])[:, ::-1])

    def bola(self, c, r, giro=2.4, n=11, achata=1.0):
        """Moño: mechones enrollados sobre una esfera."""
        c = np.array(c, float)
        e, a = np.meshgrid(np.linspace(-1.5, 1.5, 12), np.linspace(-math.pi, math.pi, 24, endpoint=False), indexing="ij")
        D = np.stack([np.cos(e) * np.sin(a), -np.cos(e) * np.cos(a), np.sin(e) * achata], -1)
        self.grid(c + D * r * 0.90, self.c * 0.7)
        for k in range(n):
            pts = []
            for q in np.linspace(-1.35, 1.35, 7):
                an = 2 * math.pi * k / n + giro * (q + 1.35) / 2.7
                pts.append(c + r * 0.93 * np.array([math.cos(q) * math.sin(an), -math.cos(q) * math.cos(an), math.sin(q) * achata]))
            self._cinta(pts, c, r * 0.36, r * 0.16)

    def _cinta(self, pts, c, w, th):
        p = np.array(pts)
        t = np.linspace(0, 1, len(p))
        tt = np.linspace(0, 1, 15)
        q = np.stack([np.interp(tt, t, p[:, i]) for i in range(3)], -1)
        q = c + (q - c) / np.linalg.norm(q - c, axis=1, keepdims=True) * np.interp(tt, t, np.linalg.norm(p - c, axis=1))[:, None]
        tg = np.gradient(q, axis=0)
        tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
        nr = (q - c) / (np.linalg.norm(q - c, axis=1, keepdims=True) + 1e-9)
        sd = np.cross(tg, nr)
        f = np.sin(np.clip(tt, 0.03, 0.97) * math.pi) ** 0.6
        an = np.linspace(0, 2 * math.pi, 10, endpoint=False)
        P = q[:, None] + sd[:, None] * (np.cos(an)[None] * (w * f)[:, None])[..., None] + nr[:, None] * (np.sin(an)[None] * (th * f)[:, None])[..., None]
        raya = np.array([1.0, 0.80, 1.18, 0.86, 1.10, 1.0, 0.7, 0.7, 0.7, 0.7])[None, :, None]
        self.grid(P[:, ::-1], np.broadcast_to(self.c * self.rr.uniform(0.88, 1.12) * raya, P.shape)[:, ::-1])

    def rizo(self, p, d, r=0.045, largo=0.10, vueltas=1.7, g=0.018):
        """Rizo en resorte."""
        p, d = np.array(p, float), np.array(d, float)
        d /= np.linalg.norm(d) + 1e-9
        x = np.cross(d, [0.31, 0.2, 0.93])
        x /= np.linalg.norm(x) + 1e-9
        y = np.cross(d, x)
        ns = 20
        t = np.linspace(0, 1, ns)
        an = self.rr.uniform(0, 6.3) + t * vueltas * 2 * math.pi
        rr = r * (1 - 0.35 * t)
        q = p + d * (t * largo)[:, None] + x * (np.cos(an) * rr)[:, None] + y * (np.sin(an) * rr)[:, None]
        tg = np.gradient(q, axis=0)
        tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
        s = np.cross(tg, d)
        s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9
        b = np.cross(s, tg)
        gr = g * np.sin(np.clip(t, 0.06, 0.94) * math.pi) ** 0.35
        am = np.linspace(0, 2 * math.pi, 7, endpoint=False)
        P = q[:, None] + s[:, None] * (np.cos(am)[None] * gr[:, None])[..., None] + b[:, None] * (np.sin(am)[None] * gr[:, None])[..., None]
        self.grid(P[:, ::-1], self.c * self.rr.uniform(0.75, 1.3) * (0.7 + 0.5 * t)[:, None, None] * np.ones((1, 7, 3)))

    def sobre(self, a0, u0, a1, u1, w, th, off=0.03, alza=0.0, cuelga=0.0, tono=1.0, k=5):
        """Mechón pegado a la cabeza de (a0,u0) a (a1,u1)."""
        t = np.linspace(0, 1, k)
        P = surf(a0 + (a1 - a0) * t, u0 + (u1 - u0) * t, off + alza * t ** 2)
        P[:, 2] -= cuelga * t ** 2
        self.mechon(P, w, th, tono)

    def pelusa(self, n, ln, alto, **kw):
        from isla_jc import _fuzz
        rg = np.random.default_rng(5)
        a = rg.uniform(-math.pi, math.pi, n)
        uh = u_de_z(linea(a, **kw))
        u = uh * np.sqrt(rg.uniform(0, 1, n)) * 0.985
        P = surf(a, u, alto * (1 - (u / uh) ** 10) ** 0.5 - 0.002)
        D = P - np.array([0, 0, 0.0])
        D /= np.linalg.norm(D, axis=1, keepdims=True)
        h = "#%02x%02x%02x" % tuple(int(round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))) for v in np.clip(self.c * (0.62 if self.claro else 1.0), 0, 1))
        _fuzz(self.av.name + "_pelusa", P, D, ln, ln * 0.24, h, self.av.head, 5, (0.95, 1.45) if self.claro else (0.6, 1.9))

    def listo(self, nombre="_pelo"):
        me = bpy.data.meshes.new(self.av.name + nombre)
        V = np.concatenate(self.V)
        me.from_pydata(V.tolist(), [], self.F)
        me.materials.append(_mat())
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        c = np.ones((len(V), 4), np.float32)
        c[:, :3] = np.clip(np.concatenate(self.C), 0, 1)
        at.data.foreach_set("color", c.ravel())
        me.polygons.foreach_set("use_smooth", [True] * len(self.F))
        me.update()
        o = link(bpy.data.objects.new(self.av.name + nombre, me))
        o.parent = self.av.head
        return o


def liga(av, loc, r, color="#ff4f7b", rot=(0, 0, 0)):
    from isla_lib import torus
    for k in (-1, 1):
        torus(av.name + "_liga", r, r * 0.28, (loc[0], loc[1], loc[2]), L.plastic(color, 0.6), av.head, rot=(rot[0] + 0.12 * k, rot[1], rot[2]), major=22, minor=8)


def monyo(av, color, c=(0, 0.10, 0.45), r=0.155):
    p = Pelo(av, color, 9)
    p.bola(c, r, achata=0.88)
    for s in (-1, 1):                                                  # dos mechoncitos sueltos junto a la cara
        p.sobre(1.02 * s, 0.38, 1.12 * s, 0.66, 0.022, 0.012, 0.022, alza=0.02)
        p.sobre(1.10 * s, 0.38, 1.24 * s, 0.60, 0.018, 0.010, 0.020, alza=0.028)
    p.listo("_monyo")


def picos(av, color):
    p = Pelo(av, color, 7)
    for u0, n, ln in ((0.02, 4, 0.30), (0.13, 9, 0.27), (0.23, 14, 0.21), (0.31, 17, 0.14)):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (n % 2)) / n + p.rr.uniform(-0.1, 0.1)
            if u0 > 0.3 and abs((a + math.pi) % (2 * math.pi) - math.pi) < 0.5:
                continue
            b = surf(a, u0, 0.0)
            d = np.array([math.sin(a) * u0 * 1.7, -math.cos(a) * u0 * 1.7 - 0.05, 1.0 - u0])
            d /= np.linalg.norm(d)
            q = ln * p.rr.uniform(0.85, 1.15)
            p.mechon([b, b + d * q * 0.5, b + d * q + np.array([0, -0.03, 0.02])], 0.056, 0.042)
    p.listo("_picos")


def _capas(p, capas, frente_z=0.15, lado_z=0.02, atras_z=-0.20, w=0.060, alza=0.03, giro=0.0, base=0.022):
    for u0, n, ln in capas:
        for i in range(n):
            a = 2 * math.pi * i / n + p.rr.uniform(-0.14, 0.14)
            x = abs((a + math.pi) % (2 * math.pi) - math.pi)
            lim = u_de_z(np.interp(x, [0, 0.8, 1.2, 1.7, 2.3, math.pi], [frente_z, frente_z - 0.01, lado_z + 0.05, lado_z, atras_z + 0.05, atras_z]))
            u1 = min(u0 + ln * p.rr.uniform(0.85, 1.15), lim + p.rr.uniform(-0.03, 0.012))
            if u1 - u0 < 0.08:
                continue
            p.sobre(a, u0, a + giro + p.rr.uniform(-0.18, 0.18), u1, w * p.rr.uniform(0.8, 1.15), 0.024, base, alza=alza * p.rr.uniform(0.4, 1.5))


def peinar(av, style, color, seed=0):
    p = Pelo(av, color, seed)
    if style == "buzz":
        p.casquete(0.014, 0.004, surcos=0, hondo=0.0)
        p.listo()
        p.pelusa(7000, 0.017, 0.013)
        return
    if style == "gorra":                                                # debajo de un sombrero: solo asoma el borde
        p.casquete(0.012, 0.0, surcos=40, hondo=0.003)
        _capas(p, ((0.40, 26, 0.17), (0.45, 26, 0.16)), alza=0.020, giro=0.12, frente_z=0.150, lado_z=0.0, w=0.046, base=0.014)
        p.listo()
        return
    if style in ("short", "messy"):
        p.casquete(0.026, 0.014, giro=0.4)
        if style == "short":
            _capas(p, ((0.05, 9, 0.24), (0.15, 15, 0.22), (0.26, 22, 0.18), (0.38, 24, 0.16)), alza=0.012, giro=0.45, frente_z=0.165, w=0.052)
        else:
            _capas(p, ((0.03, 9, 0.30), (0.12, 15, 0.28), (0.24, 21, 0.24), (0.37, 24, 0.20)), alza=0.052, giro=0.30, base=0.030)
            for i in range(6):                                          # remolino rebelde arriba
                a = i * 1.05
                b = surf(a, 0.05, 0.02)
                p.mechon([b, b + np.array([math.sin(a) * 0.05, -math.cos(a) * 0.05, 0.075]), b + np.array([math.sin(a) * 0.13, -math.cos(a) * 0.13, 0.085])], 0.042, 0.022)
    elif style == "swoop":
        p.casquete(0.030, 0.030, giro=0.7)
        _capas(p, ((0.26, 20, 0.22), (0.38, 24, 0.18)), alza=0.012, giro=0.25, frente_z=0.17, w=0.050)
        for j, (off, u) in enumerate(((0.030, 0.10), (0.052, 0.16), (0.068, 0.22), (0.060, 0.29))):      # copete que cruza la frente
            for i in range(6):
                a0 = -1.15 + 0.12 * i - 0.05 * j
                p.sobre(a0, u + 0.02 * i, 0.55 + 0.16 * i, u + 0.12 + 0.015 * i, 0.055, 0.028, off + 0.012, alza=0.02, k=6)
    elif style == "curly":
        p.casquete(0.040, 0.030, surcos=0)
        n = 175
        for i in range(n):
            q = (i + 0.5) / n
            a = i * 2.39996
            x = abs((a + math.pi) % (2 * math.pi) - math.pi)
            u = 0.62 * math.sqrt(q)
            if u > u_de_z(float(linea(x))) - 0.035:
                continue
            b = surf(a, u, 0.022)
            d = b - np.array([0, 0, 0.10])
            p.rizo(b, d + np.array([p.rr.uniform(-.1, .1), p.rr.uniform(-.1, .1), -0.05]), p.rr.uniform(0.030, 0.042), p.rr.uniform(0.07, 0.11), p.rr.uniform(1.4, 2.1), 0.0165)
    elif style == "long":
        p.casquete(0.032, 0.012, surcos=40, patilla=-0.06, nuca=-0.24)
        for s in (-1, 1):
            for i in range(17):                                         # raya al medio: cada mechón baja por un lado hasta el hombro
                q = i / 16
                y = -0.20 + 0.36 * q
                ini = np.array([0.012 * s, y, TOP + 0.040])
                a = s * (0.92 + 1.95 * q)
                largo = -0.46 + 0.05 * p.rr.uniform(-1, 1) - 0.05 * q
                m1, m2, m3 = surf(a * 0.86, 0.32, 0.042), surf(a, 0.52, 0.050), surf(a, 0.74, 0.058)
                fin = surf(a, 0.74, 0.050 + 0.02 * p.rr.uniform(0, 1))
                fin[2] = largo
                p.mechon([ini, m1, m2, m3, fin], 0.066, 0.026, ns=16)
            for i in range(4):                                          # fleco abierto
                p.mechon([[0.012 * s, -0.17 - 0.02 * i, TOP + 0.045], surf(s * (0.30 + 0.10 * i), 0.34, 0.038), surf(s * (0.66 + 0.12 * i), 0.43 + 0.03 * i, 0.030)], 0.046, 0.020)
    else:                                                               # recogidos: ponytail, buns, recogido
        p.casquete(0.026, 0.008, surcos=44, patilla=0.0, nuca=-0.17)
        nudos = {"ponytail": [(math.pi, 0.30)], "recogido": [(math.pi, 0.10)], "buns": [(-1.75, 0.27), (1.75, 0.27)]}[style]
        N = 46
        for i in range(N):
            a = -math.pi + 2 * math.pi * (i + 0.5) / N
            uh = float(u_de_z(linea(a, patilla=0.0))) - 0.012
            na, nu = nudos[0] if len(nudos) == 1 else (nudos[0] if a < 0 else nudos[1])
            q0, q1 = surf(a, uh, 0.012), surf(na, nu, 0.040)
            pts = [q0]
            for t in (0.25, 0.5, 0.75):                                 # camino por encima de la cabeza
                b = q0 * (1 - t) + q1 * t
                aa, rr_ = math.atan2(b[0], -b[1]), math.hypot(b[0], b[1])
                u = min(uh * (1 - t) + nu * t, uh)
                if rr_ < 0.17:
                    b[2] = TOP + 0.034
                    pts.append(b)
                else:
                    pts.append(surf(aa, max(u, min(rr_, R0)), 0.032))
            p.mechon(pts + [q1], 0.036, 0.014, punta=0.5, ns=14)
        if style == "ponytail":
            c = np.array([0, 0.335, 0.20])
            for i in range(17):
                an = i * 2.4
                r = 0.055 * math.sqrt((i + 0.5) / 17)
                o = np.array([r * math.cos(an), 0, r * math.sin(an)])
                ab = np.array([1.5 * o[0], 0.07 + o[2] * 0.8, 0])
                p.mechon([c + o * 0.5, c + o + ab * 0.8 + [0, 0.05, 0.02], c + o * 1.6 + ab * 1.3 + [0, 0.05, -0.16], c + o * 1.3 + ab + [0, 0.02, -0.33], c + o * 0.5 + ab * 0.5 + [0, 0.03, -0.46 - 0.04 * p.rr.random()]], 0.046, 0.032, ns=15)
            liga(av, (0, 0.345, 0.21), 0.062, rot=(math.pi / 2 - 0.3, 0, 0))
            for s in (-1, 1):
                p.sobre(1.0 * s, 0.38, 1.13 * s, 0.64, 0.022, 0.012, 0.020, alza=0.02)
        if style == "buns":
            for s in (-1, 1):
                p.bola((0.245 * s, 0.06, 0.40), 0.125)
                liga(av, (0.215 * s, 0.05, 0.325), 0.085, rot=(0.0, 0.45 * s, 0))
            for i in range(5):                                          # flequillo suave
                p.sobre(-0.52 + 0.26 * i, 0.30, -0.60 + 0.30 * i, 0.49 - 0.012 * abs(i - 2), 0.050, 0.018, 0.026)
    p.listo()


def bigote(av, color="#d8d8d8", ancho=0.125, grueso=0.026, z=-0.088, fino=False):
    """Bigote de pelitos en dos alas."""
    p = Pelo(av, color, 3)
    k = 5 if fino else 9
    for s in (-1, 1):
        for i in range(k):
            q = i / (k - 1)
            x1 = ancho * (0.55 + 0.45 * q)
            y = lambda x: -math.sqrt(max(0.318 ** 2 - x * x, 0)) - 0.004
            x0 = 0.006 + 0.02 * q
            zz = z + grueso * (0.5 - q) * (0.5 if fino else 1.0)
            p.mechon([[x0 * s, y(x0) - 0.004, zz + 0.010], [0.5 * x1 * s, y(0.5 * x1) - (0.002 if fino else 0.012), zz + 0.004], [x1 * s, y(x1), zz - 0.018 - 0.010 * (1 - q)]],
                     0.010 if fino else 0.017, 0.007 if fino else 0.012)
    p.listo("_bigote")
