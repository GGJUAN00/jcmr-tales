"""Apagabas la TELE al oír las llaves. Sets: SALA 180 (sofá y puerta), TELE 240 (la tele), PASILLO 300 (la puerta por fuera)."""
import json, math, os, random
import bpy
from isla_casa import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
SA, TV, PS = 180, 240, 300
SY, SEAT = 0.62, 0.52
R2.OUTFITS["hijo_jc"] = dict(R2.OUTFITS["nico"], skin="#8d5a3b", shirt=("stripes", "#2eae5a", "#ffffff"), sleeve=("stripes", "#2eae5a", "#ffffff"),
                             hair=("curly", "#17100c"), pants=("shorts", "#ff9f1c"))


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


def build(talk):
    reset()
    J = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    SH = [(F(a), F(b), n) for a, b, n in J["shots"]]
    END = F(J["duration"])
    LK.Sky(zenith="#1f86f5", horizon="#c9efff")
    LK.post(bloom=0.3)
    cam = camara()
    antes, despues = empty("antes"), empty("despues")
    antes["s0"] = despues["s0"] = 1.0
    puerta = set_sala(antes, despues)
    TA, TB = set_tele(antes, despues)
    brillo = set_pasillo(antes, despues)
    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None                # de niño: sin bigote ni barba
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    ma = R2.make("maestra", FAR, scale=1.05, name="Mama")
    hi = R2.make("hijo_jc", FAR, scale=0.62, name="Hijo")
    avs = (jc, jn, ma, hi)

    kM = llaves("kM", ma.shoulders[1], (0, -0.06, -1.0), 1.25)
    kJ = llaves("kJ", jc.hands[1], (0, -0.02, -0.14), 1.35)
    kG = llaves("kG", None, FAR, 1.0)                              # primer plano
    ca, cb = cuaderno("ca", "#2f6fdc"), cuaderno("cb", "#e8322e")
    con_ = empty("control", FAR)
    con_["s0"] = 1.0
    box("ct", (0.1, 0.06, 0.34), (0, 0, 0), P("#1c1e28", 0.35), con_, bevel=0.02)
    for k in range(6):
        sphere("ct_b", 0.014, (-0.022 + 0.044 * (k % 2), -0.032, 0.08 - 0.06 * (k // 2)), P(("#e8322e", "#ffffff")[k > 0], 0.3), con_, seg=8)
    ven = empty("ven_", FAR)                                       # ventilador: sopla hacia -Y
    ven["s0"] = 1.0
    bl = P("#f4f1ea", 0.35)
    cyl("vn_b", 0.24, 0.06, (0, 0, 0.03), bl, ven, verts=26)
    cyl("vn_p", 0.03, 0.95, (0, 0, 0.5), bl, ven, verts=12)
    sphere("vn_m", 0.12, (0, 0.06, 1.05), bl, ven, scale=(1, 1.3, 1), seg=18)
    for r in (0.4, 0.27, 0.14):
        torus("vn_r", r, 0.009, (0, -0.16, 1.05), "#dfe4ea", ven, rot=(PI / 2, 0, 0), major=32)
    torus("vn_r2", 0.42, 0.018, (0, -0.1, 1.05), "#35c4c4", ven, rot=(PI / 2, 0, 0), major=36)
    asp = empty("vn_asp", (0, -0.09, 1.05), ven)
    for k in range(4):
        h = empty("vn_h", (0, 0, 0), asp)
        h.rotation_euler = (0, k * PI / 2, 0)
        box("vn_a", (0.15, 0.02, 0.3), (0, 0, 0.2), P("#35c4c4", 0.3), h, bevel=0.03, rot=(0, 0, 0.45))
    vap = []                                                       # vapor de la tele caliente
    blanco = P("#ffffff", 0.95)
    for k in range(6):
        g = empty(f"vap{k}", FAR)
        g["s0"] = 1.0
        for j, (x, z, r) in enumerate(((0, 0, 0.055), (0.035, 0.075, 0.065), (0.02, 0.16, 0.07), (-0.03, 0.24, 0.06), (-0.015, 0.31, 0.045), (0.02, 0.37, 0.03))):
            sphere("vp", r, (x, 0, z), blanco, g, seg=12)
        vap.append(g)
    ond = []                                                       # ondas rojas: ¡quema!
    for k in range(3):
        g = empty(f"ond{k}", FAR)
        g["s0"] = 1.0
        for j in range(5):
            box("on", (0.05, 0.02, 0.13), (0.045 * (1 if j % 2 else -1), 0, 0.1 * j), C.glow("#ff3b1f", 1.8), g, bevel=0.02, rot=(0, 0.7 * (-1 if j % 2 else 1), 0))
        ond.append(g)
    aire = []                                                      # rayas de viento hacia la tele (-X)
    for k in range(3):
        g = empty(f"air{k}", FAR)
        g["s0"] = 1.0
        box("ai", (0.34, 0.012, 0.018), (0, 0, 0), C.glow("#ffffff", 0.9), g, bevel=0.006)
        aire.append(g)
    pap = []
    for k in range(6):
        g = empty(f"pap{k}", FAR)
        g["s0"] = 1.0
        box("pa", (0.24, 0.008, 0.32), (0, 0, 0), "#ffffff", g)
        box("pa_l", (0.17, 0.01, 0.02), (0, 0, 0.06), "#8fb4ff", g)
        box("pa_l", (0.17, 0.01, 0.02), (0, 0, 0.0), "#8fb4ff", g)
        pap.append(g)
    gota = empty("gota", FAR)
    gota["s0"] = 1.0
    sphere("go", 0.05, (0, 0, 0), P("#5cc8ff", 0.08), gota, scale=(0.8, 0.8, 1.35), seg=12)
    mal = empty("maletin", FAR)
    mal["s0"] = 1.0
    box("ml", (0.62, 0.17, 0.42), (0, 0, 0), P("#6b4024", 0.5), mal, bevel=0.03)
    torus("ml_a", 0.09, 0.016, (0, 0, 0.22), "#3b2414", mal, rot=(PI / 2, 0, 0))
    box("ml_c", (0.1, 0.18, 0.08), (0, 0, 0.12), P("#ffd23f", 0.25), mal, bevel=0.01)

    props = [antes, despues, kM, kJ, kG, ca, cb, con_, ven, gota, mal, TA[1], TB[1], TA[2], TB[2], brillo] + vap + ond + aire + pap
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl, cu = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu

    def siente(a, f, x, y, ang, face):
        if a in (jc, jn):
            return d.sienta(a, f, x, y, ang, SEAT, face)
        d.sienta(a, f, x, y - 0.33, ang, SEAT, face)
        for hp in a.hips:
            key(hp, "rotation_euler", f, (-0.3, 0, 0), interp="CONSTANT")

    def rebota(T_, f0, f1):
        """La pelota del programa salta por la pantalla."""
        p = T_[0]
        h = 0.82 if T_ is TA else 1.08
        for q in range(f0, f1 + 2, 2):
            t = (q - f0) / 16
            key(p, "location", q, (h * 0.42 * math.sin(q * 0.09), -0.03, h * (-0.16 + 0.34 * abs(math.sin(t * PI)))), interp="LINEAR")
            key(p, "rotation_euler", q, (0, 0.35 * math.sin(q * 0.18), 0), interp="LINEAR")

    def humea(f0, f1, x0, y0, z0, w=1.2, desde=0):
        for k, g in enumerate(vap):
            q = f0 + desde + k * 4
            while q < f1:
                x = x0 + w * (((k * 0.37) % 1) - 0.5)
                for t, s, dz in ((0, 0.3, 0), (8, 1.0, 0.3), (18, 1.2, 0.62), (24, 0.0, 0.8)):
                    if q + t < f1:
                        key(g, "location", q + t, (x + 0.06 * math.sin(t + k), y0, z0 + dz), interp="LINEAR" if t < 24 else "CONSTANT")
                        key(g, "scale", q + t, (s,) * 3, interp="LINEAR" if t < 24 else "CONSTANT")
                q += 25

    def quema(f0, f1, x, y, z):
        for k, g in enumerate(ond):
            con(g, f0, (x + 0.34 * (k - 1), y, z))
            for q in range(f0, f1, 8):
                key(g, "location", q, (x + 0.34 * (k - 1), y, z + 0.05 * (1 if (q // 8 + k) % 2 else -1)))

    def viento(f0, f1, x0, x1, y, z):
        for k, g in enumerate(aire):
            for q in range(f0 + k * 3, f1, 12):
                zz = z + 0.17 * (k - 1)
                key(g, "scale", q, (1, 1, 1), interp="CONSTANT")
                key(g, "location", q, (x0, y, zz), interp="LINEAR")
                if q + 9 < f1:
                    key(g, "location", q + 9, (x1, y, zz), interp="LINEAR")
                    key(g, "scale", q + 9, (0, 0, 0), interp="CONSTANT")

    def tintin(a, f0, f1, base=(-1.75, 0, 0), amp=0.28, paso=3):
        """Sacude las llaves con la mano derecha."""
        for q in range(f0, f1, paso):
            s = 1 if ((q - f0) // paso) % 2 else -1
            key(a.shoulders[1], "rotation_euler", q, (base[0] + amp * s, base[1], base[2] + 0.12 * s))
        k = kM if a is ma else kJ
        for q in range(f0, f1, paso):
            key(k, "rotation_euler", q, (-base[0], 0.7 * (1 if ((q - f0) // paso) % 2 else -1), 0))

    def estudia(a, cuad, f0, f1, x, y=SY, face="sheepish", reves=True):
        """Sentado en el sofá, escondido detrás del cuaderno."""
        siente(a, f0, x, y, 0.0, face)
        k = d.BASE[a][0]
        z0 = d.z_sentado(a, SEAT)
        j = a is jn
        for i, w in ((0, 1), (1, -1)):
            brazo(a, i, f0, (-1.2, 0, (0.35 if j else 0.12) * w))
        con(cuad, f0, (x, y - (0.70 * k if j else 0.33 + 0.92 * k), z0 + (1.12 if j else 1.18) * k))
        key(cuad, "rotation_euler", f0, (-0.12, PI if reves else 0, 0), interp="CONSTANT")
        return z0

    def abanica(a, cuad, f0, f1, x, y, yaw):
        """De pie junto a la tele, dándole aire con el cuaderno."""
        k = d.BASE[a][0]
        for q in range(f0, f1, 3):
            s = 1 if ((q - f0) // 3) % 2 else -1
            for i, w in ((0, 1), (1, -1)):
                key(a.shoulders[i], "rotation_euler", q, ((-1.45 if a in (jc, jn) else -1.0) + 0.35 * s, 0, 0.3 * w))
            r = 0.8 * k + 0.12
            key(cuad, "location", q, (x + r * math.sin(yaw), y - r * math.cos(yaw), (1.36 if a in (jc, jn) else 1.05) * k + 0.24 * s), interp="LINEAR")
            key(cuad, "rotation_euler", q, (-0.9 + 0.55 * s, 0, yaw), interp="LINEAR")
        vis(cuad, f0, True)

    adulto = False
    for f0, f1, name in SH:
        adulto = name in ("veinte", "llega", "oye", "saca", "entiende", "sonrie", "suena", "hijo1", "cuenta2", "hijo2", "abre2", "papa1", "sillon2", "reves2", "fin")
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        key(puerta, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        con(despues if adulto else antes, f0)
        for k in (kM, kJ, kG):
            key(k, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        if name == "hook":                                        # congelado de susto con la tele a todo dar
            pon(jn, f0, TV + 0.5, -0.1, -0.12, "panico")
            rebota(TA, f0, f1)
            brazo(jn, 0, f0, (0, 1.0, 0))
            brazo(jn, 1, f0, (-1.5, 0, -0.1))
            con(con_, f0, (TV + 0.64, -0.68, 0.93))
            key(con_, "rotation_euler", f0, (0.3, 0, 0), interp="CONSTANT")
            d.salta(jn.root, f0, f1 + 9, 0.16, paso=8)
            pl(f0, f1, (TV + 0.36, -2.2, 1.2), (TV + 0.3, 0.6, 1.13), (TV + 0.36, -1.85, 1.2), (TV + 0.3, 0.6, 1.15), lens=26)
        elif name == "llaves":
            con(kG, f0, (PS + 0.0, 1.35, 1.42))
            key(kG, "scale", f0, (1.7,) * 3, interp="CONSTANT")
            for q in range(f0, f1 + 3, 3):
                key(kG, "rotation_euler", q, (0, 0.55 * (1 if ((q - f0) // 3) % 2 else -1), 0.2))
            pl(f0, f1, (PS + 0.25, -0.35, 1.3), (PS + 0.05, 1.6, 1.2), (PS + 0.15, -0.05, 1.28), (PS + 0.05, 1.6, 1.2), lens=30)
        elif name == "vuela":
            rebota(TA, f0, f1)
            pon(jn, f0, TV + 0.35, -1.3, PI - 0.15, "grito", z=0.2)
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-2.7, 0, 0.1 * w))
                key(jn.hips[i], "rotation_euler", f0, (0.35 * w, 0, 0), interp="CONSTANT")
            key(jn.root, "rotation_euler", f0, 0.85, index=0, interp="CONSTANT")
            key(jn.root, "location", f0, (TV + 0.35, -1.3, 0.3), interp="LINEAR")
            key(jn.root, "location", f0 + (f1 - f0) // 2, (TV + 0.3, -0.35, 0.62), interp="LINEAR")
            key(jn.root, "location", f1 - 1, (TV + 0.25, 0.65, 0.35), interp="LINEAR")
            pl(f0, f1, (TV + 3.0, -1.5, 0.95), (TV + 0.3, 0.1, 1.02), (TV + 2.0, -1.0, 0.85), (TV + 0.15, 0.9, 1.05), lens=26)
        elif name == "apaga":
            pon(jn, f0, TV + 0.95, 1.4, PI + 0.75, "determined")
            brazo(jn, 0, f0, (-1.5, 0, 0))
            rebota(TA, f0, f1)
            q = f0 + 4
            key(TA[2], "scale", q, (1, 1, 1), interp="LINEAR")
            key(TA[2], "scale", q + 4, (1, 1, 0.02), interp="LINEAR")
            key(TA[2], "scale", q + 8, (0.02, 1, 0.02), interp="LINEAR")
            key(TA[2], "scale", q + 11, (0, 0, 0), interp="CONSTANT")
            con(TA[1], q)
            pl(f0, f1, (TV + 0.45, -1.35, 1.3), (TV + 0.32, 1.8, 1.12), (TV + 0.42, -1.05, 1.3), (TV + 0.3, 1.8, 1.14), lens=27)
        elif name == "caliente":
            con(TA[1], f0)
            pon(jn, f0, TV + 0.62, 1.12, -0.25, "panico")
            brazo(jn, 0, f0, (-0.9, 0, 0))
            for q in range(f0 + 3, f1, 3):                         # sacude la mano quemada
                key(jn.shoulders[0], "rotation_euler", q, (-1.5, 0, 0.45 + 0.35 * (1 if (q // 3) % 2 else -1)))
            d.salta(jn.root, f0 + 2, f1, 0.12, paso=8)
            humea(f0, f1, TV - 0.1, 2.15, 1.75)
            quema(f0, f1, TV - 0.18, 1.8, 1.0)
            pl(f0, f1, (TV + 0.35, -1.75, 1.25), (TV + 0.22, 1.5, 1.2), (TV + 0.35, -1.3, 1.25), (TV + 0.25, 1.5, 1.22), lens=28)
        elif name in ("sopla", "cuaderno", "hijo2"):
            nino = name != "hijo2"
            a, cd, ytv = (jn, ca, 1.55) if nino else (hi, cb, 1.75)
            con(TA[1] if nino else TB[1], f0)
            x, yaw = TV + (1.32 if nino else 1.4), -PI / 2 + 0.28
            pon(a, f0, x, ytv, yaw, "wow")
            humea(f0, f1, TV - 0.1, 2.15 if nino else 2.3, 1.75, 1.2 if nino else 1.6)
            if name == "sopla":
                for q in range(f0, f1, 14):                         # toma aire y sopla
                    key(a.root, "rotation_euler", q, -0.12, index=0)
                    key(a.root, "rotation_euler", min(q + 5, f1), 0.22, index=0)
                    a.face(q, eyes="closed", mouth="o")
                viento(f0 + 4, f1, x - 0.62, x - 1.35, ytv - 0.12, 1.12)
                pl(f0, f1, (TV + 0.75, -1.35, 1.25), (TV + 0.62, 1.7, 1.18), (TV + 0.72, -1.0, 1.25), (TV + 0.68, 1.7, 1.2), lens=28)
            else:
                a.face(f0, "panico")
                abanica(a, cd, f0, f1, x, ytv, yaw)
                viento(f0, f1, x - 0.7, x - 1.4, ytv - 0.2, 1.1)
                pl(f0, f1, (TV + 0.75, -1.1, 1.25), (TV + 0.7, 1.7, 1.15), (TV + 0.75, -1.35, 1.25), (TV + 0.68, 1.7, 1.18), lens=28)
        elif name == "ventilador":
            con(TA[1], f0)
            con(ven, f0, (TV + 1.2, 1.35, 0))
            key(ven, "rotation_euler", f0, (0, 0, -PI / 2 + 0.75), interp="CONSTANT")
            for q in range(f0, f1 + 2, 2):
                key(asp, "rotation_euler", q, (0, q * 0.62, 0), interp="LINEAR")
            pon(jn, f0, TV + 0.25, 0.35, 0.05, "happy")
            pose(jn, f0, "jarras")
            jn.look(f0, yaw=0.35, dur=1)
            jn.look(T(0.4), yaw=0.0, dur=6)
            humea(f0, f1, TV - 0.4, 2.15, 1.75)
            rr = random.Random(3)
            for k, g in enumerate(pap):
                z, y = rr.uniform(0.7, 2.0), rr.uniform(0.7, 1.6)
                vis(g, f0, True)
                for q in range(f0, f1 + 4, 4):
                    t = (q - f0) / 30
                    key(g, "location", q, (TV + 0.95 - 2.2 * t - 0.25 * k, y, z + 0.25 * math.sin(t * 6 + k)), interp="LINEAR")
                    key(g, "rotation_euler", q, (t * 5 + k, t * 4, k + t * 3), interp="LINEAR")
            pl(f0, f1, (TV + 0.35, -2.3, 1.2), (TV + 0.35, 0.9, 1.1), (TV + 0.35, -1.95, 1.2), (TV + 0.35, 0.9, 1.12), lens=27)
        elif name in ("abre", "mama1", "abre2", "papa1"):
            a, k = (ma, kM) if name in ("abre", "mama1") else (jc, kJ)
            gx, gy = SA + 2.5, 2.2
            if name.startswith("abre"):
                key(puerta, "rotation_euler", f0, (0, 0, 0), interp="BEZIER")
                key(puerta, "rotation_euler", T(0.28), (0, 0, 1.75), interp="CONSTANT")
                pon(a, T(0.05), gx, gy + 0.3, 0.0, "neutral")
                pose(a, T(0.05), "jarras")
                pl(f0, f1, (SA + 2.3, -1.0, 0.65), (gx, 2.4, 1.2), (SA + 2.3, -0.5, 0.65), (gx, 2.4, 1.35), lens=28)
            else:
                key(puerta, "rotation_euler", f0, (0, 0, 1.75), interp="CONSTANT")
                pon(a, f0, gx, gy, -0.12, "determined" if a is ma else "neutral")
                pose(a, f0, "jarras")
                if a is ma:
                    a.look(f0, yaw=-0.45, dur=1)
                    a.look(T(0.45), yaw=0.18, pitch=0.05, dur=12)
                    a.look(T(1.05), yaw=-0.1, pitch=0.08, dur=7)
                else:
                    a.look(f0, yaw=-0.3, dur=1)
                    a.look(T(0.5), yaw=0.0, pitch=0.05, dur=8)
                cu(a, f0, f1, gx, gy, -0.12, d=2.25, side=-0.1, push=0.5, lens=29, dz=-0.12, baja=0.16)
        elif name in ("sillon", "sillon2"):
            a, cd = (jn, ca) if name == "sillon" else (hi, cb)
            z0 = estudia(a, cd, f0, f1, SA)
            for t, y in ((0.0, 0.0), (0.38, -0.6), (0.75, 0.6), (1.15, 0.0)):
                a.look(T(t), yaw=y, dur=4 if t else 1)
            a.face(T(1.1), "smile")
            h = d.HZ[a] + z0
            yg = SY - (0.42 if a is jn else 0.68)
            con(gota, f0, (SA + 0.3, yg, h + 0.2))
            key(gota, "location", T(0.3), (SA + 0.3, yg, h + 0.2))
            key(gota, "location", T(1.3), (SA + 0.32, yg, h - 0.22))
            pl(f0, f1, (SA + 0.05, -2.0, 1.4), (SA, 0.5, 1.22), (SA + 0.05, -1.55, 1.4), (SA, 0.5, 1.24), lens=29)
        elif name in ("reves", "reves2"):
            a, cd, g = (jn, ca, ma) if name == "reves" else (hi, cb, jc)
            estudia(a, cd, f0, f1, SA - (0.5 if g is ma else 0.3))
            a.look(f0, yaw=0.75, pitch=-0.15, dur=1)
            gx = SA + (0.72 if g is ma else 0.62)
            gy = 0.0 if g is ma else -0.28
            pon(g, f0, gx, gy, -0.45, "neutral")
            if g is jc:
                pose(g, f0, "jarras")
            g.look(f0, yaw=-0.3, pitch=0.14, dur=1)
            key(g.neck, "rotation_euler", T(0.1), 0.0, index=1)
            key(g.neck, "rotation_euler", T(0.4), -0.3 if g is ma else -0.42, index=1)       # ladea la cabeza para leer
            qf = T(1.0) if name == "reves" else T(1.2)
            if qf + 6 < f1:                                             # y lo voltea a toda prisa
                a.face(qf - 3, "panico")
                key(cd, "rotation_euler", qf, (-0.12, PI, 0))
                key(cd, "rotation_euler", qf + 5, (-0.12, 0, 0))
            q = 0.0 if g is ma else 0.05
            pl(f0, f1, (SA + 0.1 + q, -3.25 + 5 * q, 1.5), (SA + 0.14 + q, 0.3, 1.3), (SA + 0.08 + q, -2.95 + 5 * q, 1.5), (SA + 0.14 + q, 0.3, 1.32), lens=28)
        elif name == "toca":
            con(TA[1], f0)
            pon(ma, f0, TV + 1.25, 1.35, -1.05, "neutral")
            brazo(ma, 0, f0, (-0.6, 0, 0))
            brazo(ma, 0, T(0.12), (-1.3, 0, 0.12), dur=9)
            ma.look(f0, yaw=0.0, pitch=0.2, dur=1)
            ma.face(T(0.5), "wow")
            humea(f0, f1, TV - 0.2, 2.15, 1.75, 1.0)
            quema(T(0.45), f1, TV - 0.18, 1.8, 0.95)
            pl(f0, f1, (TV + 0.8, -2.2, 1.5), (TV + 0.68, 1.6, 1.36), (TV + 0.75, -1.85, 1.5), (TV + 0.68, 1.6, 1.38), lens=28)
        elif name == "nada":
            con(TA[1], f0)
            pon(ma, f0, TV + 0.6, 0.95, -0.1, "neutral")
            pose(ma, f0, "jarras")
            ma.look(f0, yaw=-0.5, dur=1)
            ma.look(T(0.45), yaw=0.15, dur=9)
            ma.face(T(0.55), "smile")
            humea(f0, f1, TV - 0.2, 2.15, 1.75, 0.8)
            cu(ma, f0, f1, TV + 0.6, 0.95, -0.1, d=1.9, side=-0.15, push=0.4, lens=29, baja=0.2)
        elif name in ("veinte", "llega"):
            con(brillo, f0)
            if name == "veinte":
                jc.move(f0, f1, (PS - 1.9, 0.25, 0), (PS - 0.1, 0.35, 0), gait="walk")
                jc.face(f0, "sleep")
                con(mal, f0, (PS - 1.9, 0.0, 0.5))
                key(mal, "location", f0, (PS - 1.86, -0.05, 0.36), interp="LINEAR")
                key(mal, "location", f1 - 1, (PS - 0.06, 0.05, 0.36), interp="LINEAR")
                pl(f0, f1, (PS - 0.7, -3.4, 1.5), (PS - 0.65, 0.9, 1.2), (PS - 0.05, -3.2, 1.5), (PS, 0.9, 1.22), lens=28)
            else:
                pon(jc, f0, PS - 0.1, 0.75, 0.0, "sad")
                key(jc.root, "rotation_euler", f0, 0.12, index=0, interp="CONSTANT")
                jc.look(f0, pitch=0.3, dur=1)
                jc.look(T(0.5), yaw=0.5, pitch=-0.1, dur=5)
                jc.face(T(0.5), "wow")
                con(mal, f0, (PS - 0.65, 0.5, 0.24))
                pl(f0, f1, (PS + 0.1, -1.65, 1.5), (PS, 0.9, 1.4), (PS + 0.1, -1.4, 1.5), (PS + 0.05, 0.9, 1.42), lens=29)
        elif name == "oye":
            for q in range(f0, f1, 5):                              # el brillo de la tele parpadea en la ventana
                vis(brillo, q, (q // 5) % 3 != 1)
            pon(jc, f0, PS + 0.62, 1.55, 1.35, "wow")
            key(jc.root, "rotation_euler", f0, 0.12, index=0, interp="CONSTANT")
            jc.look(f0, yaw=0.15, dur=1)
            jc.look(T(0.9), yaw=-0.95, dur=7)
            jc.face(T(1.0), "neutral")
            brazo(jc, 0, f0, (-1.9, 0, 0.2))
            pl(f0, f1, (PS + 0.75, -1.9, 1.55), (PS + 0.95, 1.9, 1.42), (PS + 0.8, -1.3, 1.52), (PS + 1.0, 1.9, 1.45), lens=28)
        elif name in ("saca", "entiende"):
            con(kJ, f0)
            con(brillo, f0)
            pon(jc, f0, PS - 0.05, 0.9, 0.0, "neutral" if name == "saca" else "wow")
            if name == "saca":
                brazo(jc, 1, f0, (-0.4, 0, 0))
                brazo(jc, 1, T(0.08), (-2.05, 0, 0.0), dur=9)
                tintin(jc, T(0.45), f1, (-2.05, 0, 0.0), 0.12, 4)
                jc.look(f0, yaw=0.2, pitch=0.15, dur=2)
                pl(f0, f1, (PS + 0.25, -1.6, 1.5), (PS + 0.1, 0.8, 1.4), (PS + 0.2, -1.2, 1.5), (PS + 0.1, 0.8, 1.42), lens=29)
            else:
                brazo(jc, 1, f0, (-2.05, 0, 0.0))
                key(kJ, "rotation_euler", f0, (2.05, 0, 0), interp="CONSTANT")
                jc.look(f0, yaw=0.25, pitch=0.05, dur=1)
                jc.look(T(0.75), yaw=0.0, pitch=-0.12, dur=12)
                jc.face(T(0.8), "smile")
                cu(jc, f0, f1, PS - 0.05, 0.9, 0.0, d=1.85, side=0.12, push=0.5, lens=29, baja=0.2)
        elif name in ("flash", "cuenta", "cuenta2"):
            a, k = (jc, kJ) if name == "cuenta2" else (ma, kM)
            con(k, f0)
            con(brillo, f0)
            if name == "cuenta2":
                for q in range(f0, f1, 5):
                    vis(brillo, q, (q // 5) % 3 != 1)
            pon(a, f0, PS + 0.12, 1.1 if a is ma else 1.0, 0.1 if name == "flash" else 0.0, "smile")
            base = (-1.95, 0, 0.0) if a is ma else (-2.05, 0, 0.0)
            tintin(a, f0, f1, base, 0.2)
            if name == "flash":
                a.look(f0, yaw=0.75, dur=1)
                a.look(T(0.7), yaw=0.55, pitch=0.12, dur=8)
                key(a.neck, "rotation_euler", T(0.8), 0.22, index=1)
                pl(f0, f1, (PS + 0.35, -2.5, 1.6), (PS + 0.2, 1.2, 1.4), (PS + 0.3, -2.1, 1.6), (PS + 0.2, 1.2, 1.45), lens=28)
            else:
                for q in range(f0, f1, 17):                         # cuenta con la cabeza
                    key(a.neck, "rotation_euler", q, 0.0, index=0)
                    key(a.neck, "rotation_euler", min(q + 6, f1), 0.16, index=0)
                a.face(f0, "happy" if a is jc else "smile")
                cu(a, f0, f1, PS + (0.46 if a is ma else 0.34), 1.1 if a is ma else 1.0, 0.0, d=2.75 if a is ma else 2.3, side=0.0, push=0.4, lens=28, baja=0.14)
        elif name == "tiempo":                                      # adentro: el niño alcanza a sentarse
            z0 = d.z_sentado(jn, SEAT)
            siente(jn, f0, SA, SY, 0.0, "panico")
            for df, x, z in ((0, SA - 0.75, z0 + 0.75), (7, SA, z0 - 0.04), (10, SA, z0 + 0.1), (14, SA, z0)):
                key(jn.root, "location", f0 + df, (x, SY, z), interp="LINEAR")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (0, 2.2 * w, 0))
                brazo(jn, i, f0 + 8, (-1.2, 0, 0.35 * w), dur=5)
            con(ca, f0, (SA - 0.9, SY - 0.5, 1.9))
            for df, p, r in ((0, (SA - 0.9, SY - 0.5, 1.95), 1.2), (13, (SA, SY - 0.434, z0 + 0.69), PI)):
                key(ca, "location", f0 + df, p, interp="LINEAR")
                key(ca, "rotation_euler", f0 + df, (-0.12, r, 0), interp="LINEAR")
            jn.face(f0 + 18, "smile")
            pl(f0, f1, (SA + 0.35, -2.7, 1.45), (SA + 0.05, 0.6, 1.2), (SA + 0.25, -2.3, 1.45), (SA + 0.03, 0.6, 1.2), lens=28)
        elif name in ("sonrie", "suena"):
            con(kJ, f0)
            con(brillo, f0)
            if name == "sonrie":
                pon(jc, f0, PS - 0.05, 0.9, 0.0, "smile")
                brazo(jc, 1, f0, (-1.9, 0, 0))
                key(kJ, "rotation_euler", f0, (1.9, 0, 0), interp="CONSTANT")
                jc.look(f0, yaw=0.2, pitch=0.1, dur=1)
                jc.look(T(0.35), yaw=0.0, pitch=0.0, dur=6)
                jc.face(T(0.45), "happy")
                cu(jc, f0, f1, PS - 0.05, 0.9, 0.0, d=1.75, side=0.1, push=0.2, lens=29, baja=0.2)
            else:
                pon(jc, f0, PS, 0.7, 0.0, "grito")
                tintin(jc, f0, f1, (-2.5, 0, 0), 0.5)
                for q in range(f0, f1, 8):
                    s = 1 if ((q - f0) // 8) % 2 else -1
                    key(jc.root, "rotation_euler", q, 0.14 * s, index=1)
                    key(jc.shoulders[0], "rotation_euler", q, (0, 1.2 + 0.5 * s, 0))
                d.salta(jc.root, f0, f1, 0.2, paso=8)
                jc.face(f0, "happy")
                pl(f0, f1, (PS + 0.2, -2.6, 1.15), (PS, 0.9, 1.3), (PS + 0.15, -2.1, 1.1), (PS, 0.9, 1.32), lens=27)
        elif name == "hijo1":                                       # el mismo susto del principio
            pon(hi, f0, TV + 0.55, 0.0, -0.12, "panico")
            rebota(TB, f0, f1)
            for i, w in ((0, 1), (1, -1)):
                brazo(hi, i, f0, (0, 1.1 * w, 0))
            con(con_, f0, (TV + 0.98, -0.45, 0.72))
            key(con_, "rotation_euler", f0, (0.3, 0.6, 0), interp="CONSTANT")
            d.salta(hi.root, f0, f1, 0.2, paso=8)
            q = f1 - 9
            key(TB[2], "scale", q, (1, 1, 1), interp="LINEAR")
            key(TB[2], "scale", q + 5, (1, 1, 0.02), interp="LINEAR")
            key(TB[2], "scale", q + 8, (0, 0, 0), interp="CONSTANT")
            con(TB[1], q)
            pl(f0, f1, (TV + 0.36, -2.2, 1.2), (TV + 0.3, 0.6, 1.13), (TV + 0.36, -1.85, 1.2), (TV + 0.3, 0.6, 1.15), lens=26)
        elif name == "fin":
            con(TB[1], f0)
            pon(jc, f0, TV + 0.72, 1.3, -0.35, "neutral")
            brazo(jc, 0, f0, (-1.2, 0.5, 0))
            brazo(jc, 0, T(0.1), (-1.65, 0.75, 0), dur=6)
            jc.look(f0, yaw=-0.7, dur=1)
            jc.look(T(0.65), yaw=0.35, dur=8)
            jc.face(T(0.75), "happy")
            humea(f0, f1, TV - 0.3, 2.3, 1.75, 1.4)
            pl(f0, f1, (TV + 0.5, -1.75, 1.45), (TV + 0.4, 1.4, 1.38), (TV + 0.45, -1.3, 1.45), (TV + 0.42, 1.4, 1.4), lens=28)
        else:
            raise ValueError("plano sin escena: " + name)

    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    for l in tl["lines"]:
        if l["id"] == "h1":
            hi.track.gritos.append((l["f0"] + 1, l["f1"] + 1, 1.0, "grito"))
    quien = {"j1": jn, "h1": hi, "h2": hi, "j2": jc, "j3": jc, "j4": jc, "m1": ma, "m2": ma, "m3": ma}
    d.cierra(END, quien, tl["lines"], ("sal_luz", "tel_luz", "pas_luz"), (puerta, asp, TA[0], TB[0]))
    return END
