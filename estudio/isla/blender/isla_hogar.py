"""Casa de los recuerdos: sala, tele y puerta con piezas de «antes» y «después». Cambiar SA, TV y PS mueve cada escenario."""
import math, random
from isla_casa import *  # noqa
from isla_direccion import PI, FAR
P = LK.plastic
SA, TV, PS = 180, 240, 300


def llaves(name, parent=None, loc=(0, 0, 0), s=1.0):
    """Llavero: aro con tres llaves y un corazón."""
    g = empty(name, loc, parent)
    g["s0"] = s
    oro = C.metal("#ffcf4a", 0.22)
    torus(name + "_aro", 0.085, 0.012, (0, 0, 0), "#dfe4ea", g, rot=(PI / 2, 0, 0))
    for k, (a, c) in enumerate(((-0.45, "#ffcf4a"), (0.0, "#dfe4ea"), (0.42, "#ffb02e"))):
        h = empty(name + f"_ll{k}", (0.075 * math.sin(a), 0.012 * k, -0.075 * math.cos(a)), g)
        h.rotation_euler = (0, -a, 0)
        m = C.metal(c, 0.22)
        torus(name + "_ca", 0.055, 0.02, (0, 0, -0.06), c, h, rot=(PI / 2, 0, 0))
        box(name + "_va", (0.034, 0.02, 0.2), (0, 0, -0.21), m, h, bevel=0.005)
        for q in (0, 1):
            box(name + "_di", (0.05, 0.02, 0.026), (0.034, 0, -0.25 - 0.045 * q), m, h, bevel=0.004)
    co = empty(name + "_cor", (0.13, -0.02, -0.12), g)
    for q in (-1, 1):
        sphere(name + "_c1", 0.036, (0.026 * q, 0, 0), P("#ff3d6e", 0.25), co, scale=(1, 0.6, 1), seg=14)
    o = box(name + "_c2", (0.062, 0.036, 0.062), (0, 0, -0.026), P("#ff3d6e", 0.25), co, bevel=0.008, rot=(0, PI / 4, 0))
    return g


def cuaderno(name, color):
    """Cuaderno abierto, la portada mira a -Y. El texto está derecho cuando rot Y = 0."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    for q in (-1, 1):
        t = empty(name + "_t", (0, 0, 0), g)
        t.rotation_euler = (0, 0, 0.22 * q)
        box(name + "_p", (0.36, 0.02, 0.46), (0.185 * q, 0, 0), P(color, 0.45), t, bevel=0.012)
        box(name + "_h", (0.33, 0.03, 0.42), (0.18 * q, 0.022, 0), "#ffffff", t)
        if q == 1:
            box(name + "_e", (0.29, 0.006, 0.2), (0.185, -0.012, 0.06), "#ffffff", t, bevel=0.003)
            C.text(name + "_1", "MATE", (0.185, -0.018, 0.085), 0.1, "#1b1530", t, depth=0.002)
            C.text(name + "_2", "6 + 7", (0.185, -0.018, -0.005), 0.075, "#e8322e", t, depth=0.002)
        else:
            C.text(name + "_3", "2.º B", (-0.185, -0.014, 0.0), 0.11, "#ffffff", t, depth=0.002)
    for k in range(7):
        torus(name + "_r", 0.026, 0.006, (0, 0, -0.18 + 0.06 * k), "#dfe4ea", g, rot=(0, 0, 0), major=14, minor=6)
    return g


def dibujos(name, parent, w, h, y):
    """El programa de la tele: una pelota con cara que salta. Devuelve (pelota, negro, línea)."""
    s = empty(name, (0, y, 0), parent)
    box(name + "_cielo", (w, 0.02, h), (0, 0, 0), C.glow("#38b6ff", 1.0), s)
    box(name + "_pasto", (w, 0.02, h * 0.3), (0, -0.008, -h * 0.35), C.glow("#3fc25a", 0.9), s)
    sphere(name + "_sol", h * 0.13, (w * 0.33, -0.012, h * 0.3), C.glow("#ffe14d", 1.4), s, scale=(1, 0.05, 1), seg=20)
    for x, z in ((-0.3, 0.3), (0.02, 0.2)):
        sphere(name + "_nube", h * 0.1, (w * x, -0.012, h * z), C.glow("#ffffff", 1.0), s, scale=(1.7, 0.05, 0.6), seg=16)
    p = empty(name + "_pel", (0, -0.03, 0), s)
    r = h * 0.2
    sphere(name + "_p", r, (0, 0, 0), C.glow("#ff5a3d", 0.9), p, scale=(1, 0.06, 1), seg=24)
    for q in (-1, 1):
        sphere(name + "_oj", r * 0.26, (r * 0.36 * q, -0.014, r * 0.2), C.glow("#ffffff", 1.1), p, scale=(1, 0.06, 1.25), seg=14)
        sphere(name + "_pu", r * 0.12, (r * 0.36 * q, -0.024, r * 0.2), "#14141b", p, scale=(1, 0.08, 1.2), seg=10)
    sphere(name + "_bo", r * 0.3, (0, -0.014, -r * 0.35), "#5a0f14", p, scale=(1.2, 0.06, 0.8), seg=14)
    ne = box(name + "_negro", (w * 1.06, 0.03, h * 1.05), (0, -0.055, 0), P("#10131a", 0.12), s)
    ne["s0"] = 1.0
    li = box(name + "_linea", (w, 0.01, h), (0, -0.075, 0), C.glow("#ffffff", 2.2), s)
    li["s0"] = 0.0
    return p, ne, li


def sofa(g, c1, c2):
    so, s2 = P(c1, 0.92), P(c2, 0.92)
    box("sf_b", (2.7, 1.0, 0.34), (0, 0.8, 0.2), so, g, bevel=0.08)
    box("sf_r", (2.7, 0.3, 0.95), (0, 1.3, 0.62), so, g, bevel=0.12)
    for q in (-1, 1):
        box("sf_c", (1.12, 0.86, 0.2), (0.57 * q, 0.74, 0.44), s2, g, bevel=0.07)
        box("sf_e", (1.1, 0.22, 0.6), (0.57 * q, 1.12, 0.78), s2, g, bevel=0.09)
        box("sf_a", (0.28, 1.05, 0.68), (1.35 * q, 0.8, 0.36), so, g, bevel=0.1)


def cuadro(g, x, z, c, c2, y=3.04, w=0.8, h=1.0):
    box("cu_m", (w, 0.05, h), (x, y, z), LK.wood("#c98645", "#9c5f2b", 2.0), g, bevel=0.015)
    box("cu_f", (w * 0.84, 0.02, h * 0.86), (x, y - 0.03, z), P(c, 0.6), g)
    sphere("cu_s", w * 0.2, (x, y - 0.045, z + 0.05), P(c2, 0.5), g, scale=(1, 0.08, 1.1), seg=20)
    sphere("cu_t", w * 0.3, (x, y - 0.043, z - h * 0.3), P(c2, 0.5), g, scale=(1, 0.06, 0.5), seg=20)


def afiche(g, x, z, c, c2, y=3.04):
    box("af", (0.8, 0.04, 1.0), (x, y, z), P(c, 0.6), g, bevel=0.01, rot=(0, 0.04, 0))
    for a in range(5):
        box("af_e", (0.12, 0.02, 0.42), (x + 0.17 * math.sin(a * 1.257), y - 0.04, z + 0.17 * math.cos(a * 1.257)), P(c2, 0.5), g, rot=(0, a * 1.257, 0), bevel=0.01)


def set_sala(an, de):
    g = C.room("sal", (SA, 0, 0), (7.4, 6.4, 3.4), wall="#ffe2b8", floor=LK.wood("#d99a5b", "#b0713a", 2.0), wainscot="#4aa8a0")
    C.area_light("sal_luz", (SA, -3.1, 3.2), 4.0, 50, "#fff0d8", rot=(0.95, 0, 0))
    a, d = empty("an_s", (SA, 0, 0), an), empty("de_s", (SA, 0, 0), de)
    sofa(a, "#e2574c", "#f0776b")
    sofa(d, "#3f7fd9", "#5b98ec")
    box("tapa", (3.6, 1.9, 0.03), (0, -0.7, 0.012), LK.checker("#7a5cff", "#ffe3b0", 5.0, 0.9), a, bevel=0.01)
    box("tapd", (3.6, 1.9, 0.03), (0, -0.7, 0.012), LK.checker("#2eae5a", "#eafbe0", 5.0, 0.9), d, bevel=0.01)
    afiche(a, -0.75, 2.35, "#5b6cff", "#ffd23f")
    cuadro(a, 0.4, 2.42, "#bfe9ff", "#e85d75")
    cuadro(d, -0.8, 2.4, "#ffe3ec", "#8d5a3b")
    cuadro(d, 0.35, 2.45, "#d8f5e0", "#f3c48c", w=0.95, h=0.8)
    box("ven_m", (1.55, 0.06, 1.25), (-2.45, 3.07, 2.05), "#ffffff", g, bevel=0.02)
    box("ven", (1.35, 0.05, 1.05), (-2.45, 3.03, 2.05), C.glow("#7fd0ff", 0.6), g)
    box("ven_c", (0.05, 0.07, 1.05), (-2.45, 3.01, 2.05), "#ffffff", g)
    box("pu_m", (1.5, 0.1, 2.75), (2.55, 3.06, 1.37), "#ffffff", g, bevel=0.02)
    box("pu_f", (1.24, 0.04, 2.55), (2.55, 3.0, 1.28), C.glow("#ffc46b", 0.8), g)
    ho = empty("hoja_puerta", (3.17, 2.95, 0), g)
    hoja_puerta(ho)
    rr = random.Random(5)
    for k in range(8):
        c = ("#e8322e", "#2f6fdc", "#2eae5a", "#ffd23f")[k % 4]
        box("jug", (0.2, 0.2, 0.2), (rr.uniform(-3.1, -1.9), rr.uniform(-1.2, 1.6), 0.12), P(c, 0.35), a, bevel=0.03, rot=(0, 0, rr.uniform(0, 3)))
    cyl("mat", 0.2, 0.4, (-1.95, 1.3, 0.2), P("#ffffff", 0.4), d, verts=24)
    for k in range(8):
        box("mat_h", (0.12, 0.03, 0.7), (-1.95 + 0.14 * math.cos(k * 0.8), 1.3 + 0.14 * math.sin(k * 0.8), 0.7), LK.leaf(), d, rot=(0.35 * math.sin(k * 0.8), 0.35 * math.cos(k * 0.8), k * 0.8), bevel=0.01)
    return ho


def hoja_puerta(ho, c=("#c98645", "#9c5f2b"), c2=("#a8693a", "#7e4c27"), y=-0.0):
    box("ho_b", (1.24, 0.07, 2.55), (-0.62, y, 1.28), LK.wood(*c, 2.0), ho, bevel=0.02)
    for z in (0.7, 1.85):
        box("ho_p", (0.86, 0.09, 0.8), (-0.62, y, z), LK.wood(*c2, 2.0), ho, bevel=0.03)
    sphere("ho_o", 0.06, (-1.12, y - 0.08, 1.2), P("#ffd23f", 0.2), ho, seg=14)
    cyl("ho_ce", 0.035, 0.03, (-1.12, y - 0.045, 1.02), P("#ffd23f", 0.2), ho, rot=(PI / 2, 0, 0), verts=16)


def set_tele(an, de):
    g = C.room("tel", (TV, 0, 0), (7, 6, 3.4), wall="#ffe2b8", floor=LK.wood("#d99a5b", "#b0713a", 2.0), wainscot="#4aa8a0")
    C.area_light("tel_luz", (TV, -3.0, 3.2), 4.0, 50, "#fff0d8", rot=(0.95, 0, 0))
    a, d = empty("an_t", (TV, 0, 0), an), empty("de_t", (TV, 0, 0), de)
    # tele antigua, barrigona, con antena y perillas
    mad = LK.wood("#a8693a", "#7e4c27", 2.0)
    box("mue", (2.2, 0.85, 0.56), (0, 2.35, 0.28), LK.wood("#c98645", "#9c5f2b", 2.0), a, bevel=0.03)
    for q in (-1, 1):
        box("mue_p", (0.98, 0.03, 0.4), (0.53 * q, 1.92, 0.28), mad, a, bevel=0.02)
        sphere("mue_o", 0.035, (0.1 * q, 1.89, 0.28), P("#ffd23f", 0.2), a, seg=12)
    crt = empty("crt", (0, 2.3, 1.16), a)
    box("crt_c", (1.62, 0.7, 1.16), (0, 0, 0), mad, crt, bevel=0.07)
    box("crt_m", (1.2, 0.06, 0.98), (-0.14, -0.35, 0), P("#2a2d38", 0.35), crt, bevel=0.05)
    for k, z in enumerate((0.3, 0.06)):
        cyl("crt_p", 0.075, 0.06, (0.63, -0.37, z), P("#e9e2d0", 0.4), crt, rot=(PI / 2, 0, 0), verts=20)
        box("crt_pm", (0.018, 0.02, 0.09), (0.63, -0.405, z), "#1c1e28", crt, rot=(0, 0.6 - k, 0))
    for k in range(4):
        box("crt_r", (0.2, 0.02, 0.018), (0.63, -0.355, -0.16 - 0.06 * k), "#1c1e28", crt)
    for q in (-1, 1):
        cyl("crt_a", 0.012, 0.75, (0.24 * q, 0.1, 0.9), C.metal("#dfe4ea", 0.2), crt, rot=(0, 0.6 * q, 0), verts=10)
        sphere("crt_ab", 0.03, (0.455 * q, 0.1, 1.21), P("#e8322e", 0.3), crt, seg=12)
    A = dibujos("da", empty("da_g", (-0.14, 0, 0), crt), 1.04, 0.82, -0.385)
    # tele plana de hoy
    box("mu2", (2.7, 0.7, 0.42), (0, 2.45, 0.24), P("#f4f1ea", 0.4), d, bevel=0.03)
    pla = empty("plana", (0, 2.4, 1.18), d)
    box("pl_c", (2.0, 0.09, 1.2), (0, 0, 0), P("#15161d", 0.25), pla, bevel=0.025)
    box("pl_b", (0.6, 0.3, 0.05), (0, 0, -0.68), P("#15161d", 0.25), pla, bevel=0.02)
    box("pl_v", (0.12, 0.08, 0.14), (0, 0, -0.62), P("#15161d", 0.25), pla)
    B = dibujos("db", pla, 1.88, 1.08, -0.04)
    afiche(a, -1.75, 2.3, "#ff7eb6", "#ffffff", y=2.86)
    afiche(a, 1.75, 2.35, "#2eae5a", "#ffd23f", y=2.86)
    cuadro(d, -1.85, 2.2, "#ffe3ec", "#e85d75", y=2.86)
    cuadro(d, 1.85, 2.25, "#d8f5e0", "#8d5a3b", y=2.86)
    box("tpa", (3.4, 2.2, 0.03), (0, -0.1, 0.012), LK.checker("#7a5cff", "#ffe3b0", 5.0, 0.9), a, bevel=0.01)
    box("tpd", (3.4, 2.2, 0.03), (0, -0.1, 0.012), LK.checker("#2eae5a", "#eafbe0", 5.0, 0.9), d, bevel=0.01)
    return A, B


def set_pasillo(an, de):
    """Fuera de la casa: la puerta, el tapete y la ventana donde se ve el brillo de la tele."""
    g = C.room("pas", (PS, 0, 0), (7.4, 5.0, 3.6), wall="#8fd0c0", floor=C.floor_tiles("#fff7e6", "#e9a15a"), wainscot="#e76f51")
    C.area_light("pas_luz", (PS, -2.4, 3.3), 4.0, 48, "#fff0d8", rot=(0.95, 0, 0))
    a, d = empty("an_p", (PS, 0, 0), an), empty("de_p", (PS, 0, 0), de)
    box("pp_m", (1.56, 0.12, 2.8), (0, 2.38, 1.4), "#ffffff", g, bevel=0.02)
    for q, c, c2 in ((a, ("#d9534a", "#b83a33"), ("#b83a33", "#8f2a25")), (d, ("#3f7fd9", "#2b62b5"), ("#2b62b5", "#1d4a90"))):
        h = empty("pp_h", (0.62, 2.32, 0), q)
        hoja_puerta(h, c, c2)
        box("tpt", (1.3, 0.75, 0.04), (0, 1.55, 0.02), P("#8a5a34" if q is a else "#4a5060", 0.95), q, bevel=0.015)
        C.text("tpt_t", "HOGAR", (0, 1.5, 0.045), 0.26, "#ffe3b0", q, rot=(0, 0, 0), depth=0.004)
    C.text("num_a", "67", (0, 2.2, 2.3), 0.17, "#ffd23f", a, depth=0.02)
    C.text("num_d", "67", (0, 2.2, 2.3), 0.17, "#ffd23f", d, depth=0.02)
    box("vp_m", (1.35, 0.08, 1.3), (1.85, 2.38, 1.75), "#ffffff", g, bevel=0.02)
    v1 = box("vp_1", (1.15, 0.04, 1.1), (1.85, 2.34, 1.75), C.glow("#2f6fdc", 0.9), g)
    v2 = box("vp_2", (1.15, 0.05, 1.1), (1.85, 2.335, 1.75), C.glow("#5cb8ff", 1.0), g)
    for o in (v1, v2):
        o["s0"] = 1.0
    for x in (1.85,):
        box("vp_c", (0.05, 0.07, 1.1), (x, 2.3, 1.75), "#ffffff", g)
        box("vp_c2", (1.15, 0.07, 0.05), (x, 2.3, 1.75), "#ffffff", g)
    for q in (-1, 1):
        box("cort", (0.24, 0.03, 1.1), (1.85 + 0.46 * q, 2.315, 1.75), P("#ffe3b0", 0.8), g, bevel=0.01)
    cyl("mac", 0.26, 0.45, (-1.35, 1.95, 0.23), P("#ff7b1c", 0.5), g, verts=22)
    for k in range(10):
        r = k * 0.63
        box("mac_h", (0.13, 0.03, 0.8), (-1.35 + 0.17 * math.cos(r), 1.95 + 0.17 * math.sin(r), 0.8), LK.leaf(), g, rot=(0.35 * math.sin(r), 0.35 * math.cos(r), r), bevel=0.01)
    sphere("lamp", 0.13, (-1.05, 2.25, 2.35), C.glow("#ffe2a0", 2.0), g, seg=18)
    return v2
