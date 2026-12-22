"""Cabeza, cara y detalles de los personajes secundarios (los usa isla_rbx2.RobloxAvatar2)."""
import math

import numpy as np

from isla_lib import box, torus, sphere
import isla_cara as CARA
import isla_look as L

HR, HH, C = 0.31, 0.31, 0.085      # radio, media altura y redondeo de la cabeza
EX, EZ, MZ = 0.112, 0.045, -0.148
IRIS = [("#3d1b09", "#9a5a26"), ("#2a1206", "#7a4520"), ("#24401f", "#6fa04a"), ("#16324f", "#4f8fc4")]


def frente(x, z):
    x = np.asarray(x, float)
    y = -np.sqrt(np.clip(HR ** 2 - x ** 2, 0.0004, None))
    n = 0.036 * np.exp(-((x / 0.036) ** 2 + ((np.asarray(z) + 0.052) / 0.030) ** 2) ** 1.1)      # nariz de botón
    return y - n


def cabeza(name, piel, parent, loc):
    from isla_jc import _grid, _skin_mat, _lin, _st, _g
    m = 144
    ph = np.linspace(0, math.pi / 2, 9)
    r = np.concatenate([HR - C + C * np.sin(ph), np.full(40, HR), HR - C + C * np.cos(ph)])
    z = np.concatenate([-HH + C - C * np.cos(ph), np.linspace(-HH + C, HH - C, 42)[1:-1], HH - C + C * np.sin(ph)])
    a = np.linspace(-math.pi, math.pi, m, endpoint=False)
    a = a - 0.35 * np.sin(a)                                                  # más malla en la cara
    P = np.stack([r[:, None] * np.sin(a), -r[:, None] * np.cos(a), np.repeat(z[:, None], m, 1)], -1)
    X, Z = P[..., 0], P[..., 2]
    fr = P[..., 1] < 0
    P[..., 1] -= 0.036 * np.exp(-((X / 0.036) ** 2 + ((Z + 0.052) / 0.030) ** 2) ** 1.1) * fr
    col = np.ones(P.shape) * _lin(piel)
    rub = (np.exp(-(((np.abs(X) - 0.175) / 0.052) ** 2 + ((Z + 0.062) / 0.036) ** 2)) * fr)[..., None]
    col = col * (1 - 0.42 * rub) + _lin("#ff6f61") * (0.35 + 0.65 * _lin(piel).mean() ** 0.5) * 0.42 * rub
    col = col * (1 - 0.22 * _st(-0.20, -0.31, Z)[..., None])                  # sombra bajo la barbilla
    cu = np.exp(-(((np.abs(X) - EX) / 0.085) ** 2 + ((Z - EZ) / 0.100) ** 2)) * fr
    col = col * (1 - 0.14 * cu[..., None])                                    # sombra suave alrededor de los ojos
    o = _grid(name + "_head", P, _skin_mat(), parent, col)
    o.location = loc
    CARA.forma_cachete(o, P, 0.165, -0.085, 0.050, 0.042, 0.018, 0.010)
    return o


def _mezcla(a, b, t):
    p = [int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(q) for q in p)


def cara(av, piel, pelo, seed=0, mujer=False, mayor=False):
    """Ojos, cejas y boca. Devuelve el Track que los anima."""
    n, h = av.name, av.head
    ir = IRIS[seed % 4 if sum(int(piel[i:i + 2], 16) for i in (1, 3, 5)) > 480 else seed % 2]
    parp = _mezcla(piel, "#7a3a2a", 0.10)
    oj = CARA.ojos(n, h, frente, EX, EZ, sx=0.074, sy=0.056, sz=0.088, hondo=0.030, piel=parp, iris=ir, pestanas=mujer, giro=0.24, cruce=0.10)
    cc = _mezcla(pelo, "#6e6a66", 0.45) if sum(int(pelo[i:i + 2], 16) for i in (1, 3, 5)) > 540 else _mezcla(pelo, "#120a06", 0.35)
    ce = CARA.cejas(n, h, frente, EX, EZ + 0.112, ancho=0.056, alto=0.011 if mujer else 0.016, arco=0.013, color=cc, pelitos=True)
    t = 0.42 if mujer else 0.24
    lab = [_mezcla(piel, q, t) for q in ("#7a2a28", "#a8423c", "#d8645c", "#a8423c")]
    bo = CARA.boca(n, h, frente, MZ, k=0.66, grosor=0.62 if mujer else 0.46, labio=lab)
    av.eyes, av.brows, av.mouth_o = oj, ce, bo
    return CARA.Track(oj, ce, bo, [h], escala=0.66)


def detalles(av, o, U, W):
    """Relieve en la ropa: cuello, puños, cinturón, suela y punta del zapato."""
    n = av.name
    st, pt = o.get("shirt", ("tee", "#2f6fdc")), o.get("pants", ("jeans", "#3b5b92"))
    osc = lambda c, t=0.22: _mezcla(c, "#000000", t)
    c1 = st[1]
    cu = {"jacket": osc(c1), "hoodie": osc(c1, 0.12), "polo": st[2] if len(st) > 2 else c1, "vest": st[2] if len(st) > 2 else c1}.get(st[0], osc(c1, 0.12))
    torus(n + "_cuello", 0.235, 0.036, (0, 0, W / 2 - 0.004), L.plastic(cu, 0.75), av.torso, major=36, minor=10).scale = (1, 0.84, 1)
    if st[0] in ("polo", "uniform", "vest"):                                  # solapas del cuello
        for s in (-1, 1):
            box(n + "_solapa", (0.17, 0.022, 0.085), (0.085 * s, -U / 2 - 0.012, W / 2 - 0.042), L.plastic(cu, 0.7), av.torso, bevel=0.010, rot=(-0.10, 0.42 * s, 0.05 * s))
    if st[0] in ("polo", "uniform", "jacket"):
        for k in range(3 if st[0] != "jacket" else 0):
            sphere(n + "_boton", 0.014, (0, -U / 2 - 0.004, W / 2 - 0.17 - 0.12 * k), L.plastic("#f4f4f4", 0.3), av.torso, scale=(1, 0.5, 1), seg=10)
    if pt[0] in ("jeans", "formal"):
        box(n + "_cinturon", (W + 0.014, U + 0.014, 0.062), (0, 0, -W / 2 + 0.034), L.plastic("#3a2416" if pt[0] == "jeans" else "#1c1614", 0.45), av.torso, bevel=0.012)
        box(n + "_hebilla", (0.085, 0.02, 0.060), (0, -U / 2 - 0.012, -W / 2 + 0.034), L.plastic("#e3b53a", 0.2), av.torso, bevel=0.008)
    sl = o.get("sleeve", ("plain", c1))
    for sh in av.shoulders:
        if o.get("short_sleeve"):
            box(n + "_ribete", (U + 0.022, U + 0.022, 0.035), (0, 0, -0.232), L.plastic(osc(sl[1], 0.14), 0.75), sh, bevel=0.010)
        else:
            box(n + "_puno", (U + 0.020, U + 0.020, 0.075), (0, 0, -W + 0.285), L.plastic(osc(sl[1], 0.10), 0.75), sh, bevel=0.014)
    zap, sue = o.get("shoe", "#f2f2f2"), o.get("sole", "#ffffff")
    for hp in av.hips:
        if zap == o.get("skin"):
            continue
        box(n + "_suela", (U + 0.030, U + 0.075, 0.048), (0, -0.022, -W + 0.025), L.plastic(sue if sue != zap else osc(zap, 0.35), 0.6), hp, bevel=0.018)
        box(n + "_puntera", (U + 0.012, 0.13, 0.085), (0, -U / 2 + 0.030, -W + 0.082), L.plastic(zap, 0.4), hp, bevel=0.034)
        for k in range(3 if pt[0] != "formal" else 0):
            box(n + "_cordon", (0.17, 0.018, 0.014), (0, -U / 2 - 0.037, -W + 0.066 + 0.022 * k), L.plastic("#ffffff" if zap.lower() not in ("#ffffff", "#f2f2f2", "#f4f4f4") else "#9aa3b2", 0.6), hp, bevel=0.007)
        if pt[0] != "shorts":
            box(n + "_ruedo", (U + 0.018, U + 0.018, 0.045), (0, 0, -W + 0.275), L.plastic(osc(pt[1], 0.14), 0.8), hp, bevel=0.012)
