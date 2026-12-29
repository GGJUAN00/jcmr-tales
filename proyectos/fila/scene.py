"""TU MAMÁ TE DEJABA SOLO EN LA FILA. Un supermercado (360) y la caja gigante imaginada (460). Pista: mamá se asoma detrás de las galletas desde el principio."""
import json, math, os, random
import bpy
import isla_hogar as HO
from isla_hogar import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
SU, BO = 360, 460
GX, GY = 1.95, 2.3                                                    # góndola de las galletas
R2.OUTFITS["hijo_jc"] = dict(R2.OUTFITS["nico"], skin="#8d5a3b", shirt=("stripes", "#2eae5a", "#ffffff"), sleeve=("stripes", "#2eae5a", "#ffffff"),
                             hair=("curly", "#17100c"), pants=("shorts", "#ff9f1c"))
R2.OUTFITS["cajera"] = dict(skin="#e8b07a", shirt=("vest", "#e8322e", "#fff3d6", "#ffd23f"), sleeve=("cuff", "#fff3d6"), pants=("formal", "#2b2b33"),
                            shoe="#1e1e1e", sole="#1e1e1e", hair=("buns", "#a8401f"))


def casco(av):
    sphere(av.name + "_cas", 0.5, (0, 0.02, 0.02), P("#f7f9fc", 0.25), av.head, seg=40)
    sphere(av.name + "_vis", 0.4, (0, -0.2, 0.04), C.metal("#ffb52e", 0.12), av.head, scale=(1, 0.86, 0.78), seg=40)
    torus(av.name + "_col", 0.36, 0.06, (0, 0, -0.38), "#ff7b1c", av.head)
    box(av.name + "_moch", (0.75, 0.3, 0.85), (0, 0.42, -0.85), P("#dfe5ee", 0.4), av.head, bevel=0.06)
    for q in (-1, 1):
        cyl(av.name + "_ore", 0.1, 0.08, (0.49 * q, 0, 0.02), P("#ff7b1c", 0.35), av.head, rot=(0, PI / 2, 0), verts=24)


R2.OUTFITS["astro"] = dict(skin="#f1f4f8", shirt=("jacket", "#f1f4f8", "#c9d4e4", "#ff7b1c"), sleeve=("stripes2", "#f1f4f8", "#ff7b1c"), pants=("joggers", "#f1f4f8", "#ff7b1c"),
                           shoe="#8a94a6", sole="#5b6472", hair=("buzz", "#d8d8d8"), extras=[casco])


def galleta(name, r, loc, parent, rot=(PI / 2, 0, 0), chips=5):
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    cyl(name + "_m", r, r * 0.3, (0, 0, 0), P("#d99a4e", 0.8), g, verts=28)
    for k in range(chips):
        a = k * 2.4
        q = r * (0.25 + 0.42 * ((k * 7) % 5) / 5)
        sphere(name + "_c", r * 0.15, (q * math.cos(a), q * math.sin(a), r * 0.16), P("#4a2413", 0.5), g, seg=10)
    return g


def gondola(g):
    """Estante bajo con cajas de galletas y letrero; detrás cabe una mamá asomada."""
    h = empty("gondola", (GX, GY, 0), g)
    box("go_b", (2.5, 0.62, 0.16), (0, 0, 0.08), P("#2f6fdc", 0.4), h, bevel=0.03)
    box("go_f", (2.44, 0.06, 1.3), (0, 0.24, 0.72), P("#f4f7fb", 0.5), h)
    for z in (0.18, 0.76):
        box("go_e", (2.44, 0.56, 0.05), (0, -0.02, z), P("#ffffff", 0.4), h, bevel=0.01)
    cols = ("#ff9f1c", "#7a3fd0", "#ff4f8b", "#1fa3a3", "#ffd23f")
    for r, z in enumerate((0.21, 0.79)):
        for k in range(6):
            b = empty("caja_g", (-1.0 + 0.4 * k, -0.08, z), h)
            box("cg", (0.36, 0.24, 0.46), (0, 0, 0.23), P(cols[(k + 2 * r) % 5], 0.4), b, bevel=0.015)
            galleta("cg_g", 0.12, (0, -0.125, 0.2), b, chips=4)
            box("cg_l", (0.27, 0.01, 0.07), (0, -0.125, 0.39), "#ffffff", b)
    for q in (-1, 1):
        cyl("go_p", 0.03, 1.4, (1.2 * q, 0.2, 2.0), C.metal("#c3c8cf", 0.3), h, verts=14)
    box("go_s", (2.5, 0.08, 0.46), (0, 0.18, 2.78), P("#7a3fd0", 0.4), h, bevel=0.03)
    C.text("go_t", "GALLETAS", (0.12, 0.12, 2.78), 0.34, "#ffffff", h, depth=0.02, emit=0.4)
    galleta("go_g", 0.27, (-1.12, 0.08, 2.8), h, chips=7)
    return h


def set_super():
    g = C.room("sup", (SU, 0, 0), (11, 11, 4.2), wall="#d8f3ee", floor=C.floor_tiles("#e9eef2", "#7fc4dc"), wainscot="#2eae7a")
    C.area_light("sup_fr", (SU + 0.3, -4.6, 3.9), 5.0, 62, "#fff6e6", rot=(0.95, 0, 0))
    C.area_light("sup_fo", (SU + 0.4, 1.0, 4.0), 5.0, 60, "#fffaf0")
    rr = random.Random(12)
    cols = ("#e8322e", "#2f6fdc", "#ffd23f", "#ff7b1c", "#c86bff", "#2eae5a", "#ffffff", "#ff4f8b")
    def pared(o, L_, n):
        for r in range(4):
            box("es", (L_, 0.5, 0.06), (0, 0, 0.25 + r * 0.72), P("#ffffff", 0.4), o)
            k = 0
            while k < n:
                c, t, m = rr.choice(cols), rr.choice("bcl"), rr.randint(3, 4)
                for j in range(min(m, n - k)):
                    x = -L_ / 2 + 0.2 + (L_ - 0.4) * (k + j) / (n - 1)
                    z = 0.28 + r * 0.72
                    if t == "b":
                        box("pr", (0.27, 0.2, 0.46), (x, -0.1, z + 0.23), P(c, 0.4), o, bevel=0.012)
                        box("pr_e", (0.2, 0.01, 0.12), (x, -0.205, z + 0.28), "#fff8e8", o)
                    elif t == "c":
                        cyl("pr", 0.12, 0.3, (x, -0.1, z + 0.15), P(c, 0.3), o, verts=18)
                        cyl("pr_e", 0.122, 0.12, (x, -0.1, z + 0.15), "#fff8e8", o, verts=18)
                    else:
                        cyl("pr", 0.1, 0.36, (x, -0.1, z + 0.18), P(c, 0.25), o, verts=16)
                        cyl("pr_t", 0.05, 0.1, (x, -0.1, z + 0.41), "#ffffff", o, verts=12)
                k += m
    f = empty("fondo", (0, 5.1, 0), g)
    pared(f, 10.4, 27)
    iz = empty("lado_i", (-5.1, 1.0, 0), g)
    iz.rotation_euler = (0, 0, PI / 2)
    pared(iz, 7.0, 18)
    de = empty("lado_d", (5.1, 1.0, 0), g)
    de.rotation_euler = (0, 0, -PI / 2)
    pared(de, 7.0, 18)
    box("rot", (4.4, 0.08, 0.62), (-1.3, 4.7, 3.5), P("#e8322e", 0.4), g, bevel=0.04)
    C.text("rot_t", "SÚPER AHORRO", (-1.3, 4.63, 3.5), 0.4, "#ffffff", g, depth=0.02, emit=0.4)
    # caja registradora con banda
    m = empty("mostrador", (-1.15, 2.7, 0), g)
    box("mo", (2.7, 0.85, 0.9), (0, 0, 0.45), P("#ffd23f", 0.4), m, bevel=0.04)
    box("mo_z", (2.72, 0.87, 0.16), (0, 0, 0.09), P("#e8322e", 0.4), m, bevel=0.02)
    box("mo_b", (1.7, 0.62, 0.04), (0.42, 0, 0.92), P("#23262f", 0.55), m, bevel=0.01)
    cyl("mo_p", 0.035, 1.9, (-1.22, 0.3, 1.8), C.metal("#c3c8cf", 0.3), m, verts=14)
    box("mo_n", (0.5, 0.14, 0.5), (-1.22, 0.28, 2.75), C.glow("#2ee06a", 1.0), m, bevel=0.04)
    C.text("mo_nt", "1", (-1.22, 0.19, 2.75), 0.4, "#ffffff", m, depth=0.02, emit=0.5)
    gondola(g)
    # la registradora: normal y viva
    r = empty("regis", (-0.95, -0.02, 0.9), m)
    box("re", (0.62, 0.5, 0.34), (0, 0, 0.17), P("#3d5af1", 0.35), r, bevel=0.04)
    tapa = empty("re_tapa", (0, 0.22, 0.34), r)
    box("re_a", (0.62, 0.42, 0.36), (0, -0.2, 0.2), P("#5b78ff", 0.35), tapa, bevel=0.05)
    box("re_v", (0.46, 0.02, 0.17), (0, -0.415, 0.24), C.glow("#0d3b2a", 0.6), tapa)
    C.text("re_n", "999", (0, -0.43, 0.24), 0.14, "#5dffa0", tapa, depth=0.004, emit=1.5)
    for k in range(9):
        box("re_k", (0.09, 0.02, 0.05), (-0.13 + 0.13 * (k % 3), -0.255, 0.1 + 0.075 * (k // 3)), "#fff8e8", r, bevel=0.008)
    return g, m, r, tapa


def set_jefe():
    """La caja vista por un niño de siete años."""
    g = empty("jefe", (BO, 0, 0))
    box("je_f", (40, 0.1, 30), (0, 9, 6), C.glow("#3a0716", 0.8), g)
    box("je_p", (40, 30, 0.1), (0, 0, -0.05), P("#2a0b18", 0.35), g)
    rr = random.Random(3)
    for k in range(26):
        a = PI * k / 25
        box("je_r", (0.5, 0.05, 9), (7 * math.cos(a), 8.5, 3.6 + 7 * math.sin(a)), C.glow(("#ff3b2e", "#7a1022")[k % 2], 0.9), g, rot=(0, PI / 2 - a, 0))
    for k in range(24):
        sphere("je_b", rr.uniform(0.03, 0.08), (rr.uniform(-3.5, 3.5), rr.uniform(-1, 5), rr.uniform(0.3, 6)), C.glow("#ff9a3c", 2.5), g, seg=8)
    box("je_m", (5.2, 1.0, 1.5), (0, 0.3, 0.75), P("#c9972b", 0.4), g, bevel=0.05)
    box("je_t", (5.4, 1.1, 0.1), (0, 0.3, 1.52), P("#23262f", 0.4), g, bevel=0.02)
    C.area_light("je_l1", (BO - 2.6, -3.6, 1.0), 2.5, 260, "#ff6a4a", rot=(1.35, 0, -0.5))
    C.area_light("je_l2", (BO + 1.6, -4.4, 5.0), 3.0, 330, "#ffe0c4", rot=(0.8, 0, 0.3))
    return g


def carrito(name):
    g = empty(name, FAR)
    g["s0"] = 1.0
    m = C.metal("#d3d9e2", 0.25)
    for z, s in ((0.42, 0.84), (0.62, 0.92), (0.82, 1.0)):
        for q in (-1, 1):
            box("ca_l", (0.022, 0.9 * s, 0.022), (0.3 * s * q, 0, z), m, g)
            box("ca_f", (0.6 * s, 0.022, 0.022), (0, 0.45 * s * q, z), m, g)
    for k in range(7):
        for q in (-1, 1):
            box("ca_v", (0.014, 0.014, 0.42), (0.28 * q, -0.38 + 0.127 * k, 0.62), m, g)
    for k in range(5):
        box("ca_w", (0.014, 0.014, 0.42), (-0.22 + 0.11 * k, -0.42, 0.62), m, g)
    box("ca_b", (0.52, 0.76, 0.02), (0, 0, 0.41), m, g)
    for x in (-1, 1):
        for y in (-1, 1):
            cyl("ca_r", 0.07, 0.05, (0.24 * x, 0.32 * y, 0.07), P("#23262f", 0.5), g, rot=(0, PI / 2, 0), verts=18)
            box("ca_t", (0.025, 0.025, 0.3), (0.24 * x, 0.32 * y, 0.26), m, g)
    cyl("ca_m", 0.03, 0.66, (0, 0.56, 0.98), P("#e8322e", 0.35), g, rot=(0, PI / 2, 0), verts=16)
    for q in (-1, 1):
        box("ca_s", (0.025, 0.16, 0.2), (0.3 * q, 0.5, 0.9), m, g, rot=(-0.6, 0, 0))
    for x, y, z, s, c in ((-0.12, -0.2, 0.62, 0.4, "#ff9f1c"), (0.13, -0.18, 0.58, 0.32, "#2f6fdc"), (0.02, 0.14, 0.6, 0.36, "#ff4f8b")):
        box("ca_p", (0.2, 0.16, s), (x, y, z), P(c, 0.4), g, bevel=0.012, rot=(0.06, 0.05, 0.3 * x))
    return g


def lechuga(name):
    g = empty(name, FAR)
    g["s0"] = 1.0
    sphere(name + "_n", 0.15, (0, 0, 0), P("#7cc433", 0.7), g, seg=22)
    rr = random.Random(6)
    for k in range(20):
        a, e = k * 2.4, -0.7 + 1.9 * (k / 20)
        s = 0.12 + 0.03 * rr.random()
        sphere(name + "_h", s, (0.13 * math.cos(a) * math.cos(e), 0.13 * math.sin(a) * math.cos(e), 0.13 * math.sin(e)), P(("#3f9f24", "#58b832", "#79cc46")[k % 3], 0.6), g,
               scale=(1, 0.95, 0.34), seg=16).rotation_euler = (rr.uniform(-0.5, 0.5), PI / 2 - e, a)
    return g


def build(talk):
    reset()
    J = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    SH = [(F(a), F(b), n) for a, b, n in J["shots"]]
    END = F(J["duration"])
    LK.Sky(zenith="#1f86f5", horizon="#c9efff")
    LK.post(bloom=0.3)
    cam = camara()
    _, most, regis, tapa = set_super()
    set_jefe()
    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    ma = R2.make("maestra", FAR, scale=1.05, name="Mama")
    hi = R2.make("hijo_jc", FAR, scale=0.62, name="Hijo")
    caj = R2.make("cajera", FAR, scale=1.0, name="Cajera")
    abu = R2.make("abuela", FAR, scale=0.95, name="Abuela")
    ast = R2.make("astro", FAR, scale=1.0, name="Astro")
    gente = [R2.make(k, FAR, scale=s, name="G" + k) for k, s in (("vale", 0.94), ("efrain", 1.0), ("lina", 0.92), ("martin", 0.98), ("tomas", 1.0), ("sami", 0.96))]
    fila = [abu, gente[0], gente[1], ast, gente[2], gente[3], gente[4], gente[5]]
    sexto = R2.make_extra(3, FAR)
    fila.append(sexto)
    avs = tuple([jc, jn, ma, hi, caj] + fila)

    lec, car = lechuga("lec"), carrito("car")
    ojos = empty("re_ojos", (0, 0, 0), tapa)                           # la registradora cobra vida
    ojos["s0"] = 1.0
    for q in (-1, 1):
        sphere("ro", 0.12, (0.16 * q, -0.36, 0.46), P("#ffffff", 0.15), ojos, scale=(1, 0.6, 1.1), seg=24)
        sphere("rp", 0.05, (0.15 * q, -0.43, 0.45), P("#14141b", 0.1), ojos, scale=(1, 0.5, 1.1), seg=16)
        box("rc", (0.22, 0.05, 0.05), (0.16 * q, -0.4, 0.6), P("#1b2a8a", 0.5), ojos, rot=(0, 0.45 * q, 0), bevel=0.015)
    dien = empty("re_dien", (0, 0, 0), regis)
    dien["s0"] = 1.0
    box("rb", (0.5, 0.4, 0.05), (0, -0.02, 0.345), P("#7a0f22", 0.5), dien)
    for k in range(6):
        for up in (0, 1):
            cyl("rd", 0.04, 0.09, (-0.23 + 0.092 * k, -0.22, 0.385), "#ffffff", dien, verts=4) if not up else None
    barb = empty("barba", (0, 0, 0), jn.head)                           # «ni me demoré»
    barb["s0"] = 1.0
    rr = random.Random(5)
    for k in range(44):
        t = (k % 11) / 10
        fila_ = k // 11
        w = 0.26 * (1 - 0.24 * fila_)
        sphere("bb", 0.085 - 0.008 * fila_, (w * (2 * t - 1), -0.29 - 0.085 * fila_ - 0.05 * (1 - (2 * t - 1) ** 2), -0.27 - 0.13 * fila_ - 0.05 * (1 - (2 * t - 1) ** 2)), P("#f7f7fb", 0.9), barb, scale=(0.9, 0.8, 1.3), seg=12)
    for q in (-1, 1):
        for k in range(4):
            sphere("bm", 0.058, ((0.04 + 0.055 * k) * q, -0.405 + 0.014 * k, -0.14 - 0.02 * k), P("#ffffff", 0.9), barb, scale=(1.2, 0.8, 0.8), seg=12)
        for k in range(3):
            sphere("bc", 0.04, ((0.09 + 0.055 * k) * q, -0.385 + 0.012 * k, 0.15), P("#ffffff", 0.9), barb, scale=(1.2, 0.8, 0.7), seg=10)
    dat = empty("datafono", FAR)
    dat["s0"] = 1.0
    box("da", (0.52, 0.18, 0.95), (0, 0, 0), P("#23262f", 0.35), dat, bevel=0.05)
    box("da_p", (0.42, 0.02, 0.3), (0, -0.095, 0.24), C.glow("#8dffb4", 1.0), dat)
    C.text("da_t", "9.999.999", (0, -0.11, 0.27), 0.082, "#0d3b2a", dat, depth=0.003)
    C.text("da_u", "PAGA YA", (0, -0.11, 0.17), 0.07, "#c4142a", dat, depth=0.003)
    for k in range(9):
        box("da_k", (0.1, 0.03, 0.07), (-0.13 + 0.13 * (k % 3), -0.1, -0.35 + 0.12 * (k // 3)), ("#e8322e", "#ffd23f", "#2eae5a")[k % 3] if k < 3 else "#f4f7fb", dat, bevel=0.01)
    pol = empty("polilla", FAR)
    pol["s0"] = 1.0
    sphere("po_c", 0.03, (0, 0, 0), P("#8a6a4a", 0.7), pol, scale=(0.7, 0.7, 1.5), seg=12)
    alas = []
    for q in (-1, 1):
        w = empty(f"ala{q}", (0, 0, 0.01), pol)
        sphere("po_a", 0.07, (0.07 * q, 0, 0.02), P("#e2c9a0", 0.7), w, scale=(1, 0.15, 0.85), seg=14)
        alas.append(w)
    chi = empty("chicle", FAR)
    chi["s0"] = 1.0
    box("ch", (0.2, 0.07, 0.3), (0, 0, 0), P("#ff4f8b", 0.35), chi, bevel=0.012)
    galleta("ch_g", 0.075, (0, -0.04, -0.03), chi, chips=4)
    box("ch_l", (0.15, 0.01, 0.05), (0, -0.036, 0.1), "#ffffff", chi)
    vid = []
    for k, c in enumerate(("#e8322e", "#ffd23f", "#2eae5a")):
        o = empty(f"viv{k}", FAR)
        o["s0"] = 1.0
        if k == 1:
            box("vi", (0.2, 0.16, 0.32), (0, 0, 0.16), P(c, 0.35), o, bevel=0.015)
        else:
            cyl("vi", 0.1, 0.27, (0, 0, 0.135), P(c, 0.3), o, verts=20)
        for q in (-1, 1):
            sphere("vi_o", 0.035, (0.04 * q, -0.1, 0.21), "#ffffff", o, seg=12)
            sphere("vi_p", 0.016, (0.04 * q, -0.132, 0.21), "#14141b", o, seg=10)
        vid.append(o)
    vuela = []
    for k in range(4):
        o = empty(f"vuela{k}", FAR)
        o["s0"] = 1.0
        box("vg", (0.3, 0.2, 0.38), (0, 0, 0), P(("#ff9f1c", "#7a3fd0", "#ff4f8b", "#ffd23f")[k], 0.4), o, bevel=0.015)
        galleta("vg_g", 0.1, (0, -0.105, -0.03), o, chips=4)
        vuela.append(o)

    props = [lec, car, ojos, dien, barb, dat, pol, chi] + vid + vuela
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl, cu = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu
    L = lambda x: SU + x
    CX, CY = L(-1.1), 3.45                                             # la cajera

    def asoma(a, f0, f1, x=GX + 0.15, sube=0.0, face="smile", baja=None):
        """Agachada detrás de las galletas: solo se ven los ojos."""
        z = (1.50 if a in (ma,) else 1.47) - d.HZ[a] + 0.32 + sube - (0.27 if name not in ("galletas", "mirando", "senora", "fin") else 0.0)
        pon(a, f0, L(x), GY + 0.75, -0.1, face, z=z)
        return z

    def cajera(f0, face="neutral", yaw=0.0):
        pon(caj, f0, CX, CY, yaw, face)

    A = J["at"]
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    KX, KY = L(0.35), -0.75                                            # el niño en la fila
    pos_fila = [(L(0.12 - 0.115 * k), 0.0 + 0.3 * k) for k in range(9)]

    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        key(tapa, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        key(regis, "scale", f0, (1, 1, 1), interp="CONSTANT")
        if name in ("uno", "yavengo"):                                 # mismo encuadre, veinte años después
            a, h = (ma, jn) if name == "uno" else (jc, hi)
            x, y = L(-0.35), -0.5
            cajera(f0)
            pon(gente[1], f0, L(-0.2), 1.5, PI, None)
            pon(h, f0, L(0.55), -0.6, -0.25, "wow" if h is jn else "neutral")
            h.look(f0, yaw=-0.55, pitch=-0.2, dur=1)
            pon(a, f0, x, y, 0.35, "happy")
            a.look(f0, yaw=0.3, pitch=0.12, dur=1)
            brazo(a, 1, f0, (-2.3, 0, 0.15))
            for q in range(5):
                key(a.shoulders[1], "rotation_euler", f0 + 4 * q, (-2.45, 0, 0.35 * (1 if q % 2 else -1)), interp="BEZIER")
            s = T(0.8)
            a.look(s - 2, yaw=0.0, dur=4)
            a.move(s, f1, (x, y, 0), (L(-1.9), -1.1, 0), gait="run")
            h.look(s + 5, yaw=-0.9, dur=6)
            if h is jn:
                h.face(s + 4, "worried")
            z = 1.35 if a is ma else 1.2
            pl(f0, f1, (L(0.15), -4.3, z + 0.15), (L(0.0), 0, z - 0.1), (L(0.2), -3.6, z), (L(0.12), 0, z - 0.2), lens=27)
        elif name == "sola":
            pon(jn, f0, KX, KY, 0.0, "worried")
            jn.look(f0, yaw=-0.8, dur=1)
            jn.look(T(0.35), yaw=0.8, dur=5)
            jn.face(T(0.6), "panico")
            jn.look(T(0.65), yaw=0.0, dur=3)
            brazo(jn, 0, f0, (-0.95, 0, 0.35))
            brazo(jn, 1, f0, (-0.95, 0, -0.35))
            asoma(ma, f0, f1, face="happy")
            pl(f0, f1, (L(0.25), -3.4, 1.25), (L(0.5), 0, 1.0), (L(0.32), -2.7, 1.2), (L(0.42), 0, 1.02), lens=27)
        elif name == "vida":
            con(ojos, f0)
            con(dien, f0)
            for q in range(f0, f1, 5):
                k = (q - f0) // 5
                key(tapa, "rotation_euler", q, (-0.62 if k % 2 else -0.12, 0, 0), interp="BEZIER")
                key(regis, "scale", q, (1.05, 1.05, 0.94) if k % 2 else (0.96, 0.96, 1.08), interp="BEZIER")
            for k, o in enumerate(vid):
                x = L(-1.15 + 0.12 + 0.36 * k)
                con(o, f0, (x, 2.62, 0.95))
                for q in range(f0, f1, 5):
                    j = (q - f0) // 5 + k
                    key(o, "location", q, (x, 2.62, 0.95 + (0.3 if j % 2 else 0)), interp="BEZIER")
                    key(o, "rotation_euler", q, (0, 0.25 * (1 if j % 2 else -1), 0), interp="BEZIER")
            pl(f0, f1, (L(-1.0), -0.35, 1.8), (L(-1.25), 2.7, 1.3), (L(-1.1), 0.1, 1.7), (L(-1.32), 2.7, 1.32), lens=26)
        elif name in ("nueve", "nadie"):                               # la fila eterna… y de golpe vacía
            cajera(f0, "neutral" if name == "nueve" else "smile")
            pon(jn, f0, L(0.75), -0.95, 0.15, "worried" if name == "nueve" else "wow")
            jn.look(f0, yaw=-0.4, dur=1)
            asoma(ma, f0, f1, x=GX - 0.15, face="smile")
            for k, a in enumerate(fila):
                x, y = L((-0.08 if k % 2 else -1.12) - 0.05 * k), -0.25 + 0.36 * k
                pon(a, f0, x, y, (PI + 0.35) if k % 3 else 0.3 + 0.1 * k, ("angry", "neutral", "sleep")[k % 3] if a is not ast else None)
                if name == "nadie":
                    q = T(0.12) + 1 + k
                    b = d.BASE[a][0]
                    key(a.root, "scale", q, (b, b, b), interp="LINEAR")
                    key(a.root, "scale", q + 4, (b * 0.3, b * 0.3, b * 1.7), interp="LINEAR")
                    key(a.root, "scale", q + 5, (0, 0, 0), interp="CONSTANT")
                    if k in (0, 3, 6):
                        d.puf(q + 3, x, y - 0.1, 1.0, k // 3, 0.9)
            if name == "nadie":
                jn.look(T(0.75), yaw=0.0, dur=4)
                jn.face(T(0.8), "panico")
                brazo(caj, 1, T(0.6), (-2.3, 0, 0.2), dur=5)
            c0, c1 = ((L(0.7), -5.1, 3.5), (L(0.6), -4.7, 3.3)) if name == "nueve" else ((L(0.6), -4.7, 3.3), (L(0.5), -3.7, 1.85))
            pl(f0, f1, c0, (L(-0.05), 0.5, 0.95), c1, (L(-0.05) if name == "nueve" else L(0.45), 0.4, 0.95), lens=26)
        elif name == "siguiente":
            cajera(f0, "shout", 0.05)
            brazo(caj, 1, f0, (-2.7, 0, 0.1))
            brazo(caj, 0, f0, (-0.5, 0.3, 0))
            for q in range(4):
                key(caj.shoulders[1], "rotation_euler", f0 + 5 * q, (-2.7 + 0.3 * (q % 2), 0, 0.1))
            pl(f0, f1, (CX + 0.3, 0.2, 2.1), (CX + 0.02, 3.4, 1.72), (CX + 0.2, 0.75, 2.0), (CX, 3.4, 1.78), lens=27)
        elif name in ("cero", "bolsillo"):
            pon(jn, f0, KX, KY, 0.0, "panico" if name == "cero" else "sheepish")
            asoma(ma, f0, f1, face="smile")
            if name == "cero":
                jn.look(f0, yaw=0.3, dur=1)
                jn.look(T(0.7), yaw=0.0, pitch=0.25, dur=5)
                jn.face(T(0.75), "worried")
                for i, w in ((0, 1), (1, -1)):
                    brazo(jn, i, T(0.6), (-0.35, 0.25 * w, 0), dur=6)
                pl(f0, f1, (L(0.3), -4.0, 1.25), (L(0.52), 0, 0.88), (L(0.3), -3.4, 1.15), (L(0.5), 0, 0.88), lens=27)
            else:
                for i, w in ((0, 1), (1, -1)):
                    brazo(jn, i, f0, (-0.3, 0.9 * w, 0))
                jn.look(f0, pitch=0.2, dur=1)
                jn.look(T(0.35), yaw=0.25, pitch=-0.2, dur=8)
                con(pol, f0, (KX + 0.25, KY - 0.35, 0.55))
                key(pol, "scale", f0, (0.85,) * 3, interp="CONSTANT")
                for q in range(f0, f1, 4):
                    t = (q - f0) / max(1, f1 - f0)
                    key(pol, "location", q, (KX + 0.25 + 0.3 * t + 0.05 * math.sin(q), KY - 0.42, 0.55 + 0.95 * t + 0.04 * math.cos(q * 1.7)), interp="BEZIER")
                for i, w in enumerate(alas):
                    for q in range(f0, f1, 2):
                        key(w, "rotation_euler", q, (0, 0, (0.9 if (q // 2) % 2 else -0.2) * (1 if i else -1)), interp="LINEAR")
                pl(f0, f1, (L(0.35), -3.1, 1.1), (L(0.42), 0, 0.88), (L(0.38), -2.8, 1.1), (L(0.46), 0, 0.95), lens=27)
        elif name == "lechuga":
            pon(jn, f0, KX, KY, 0.0, "grin")
            jn.face(T(0.55), "sheepish")
            brazo(jn, 0, f0, (-2.0, 0, -0.25))
            brazo(jn, 1, f0, (-2.0, 0, 0.25))
            z = 1.72
            con(lec, f0, (KX, KY - 0.35, z))
            for df, v, zz in ((0, 0.5, z - 0.4), (4, 1.5, z - 0.02), (7, 1.15, z - 0.1), (10, 1.28, z - 0.07)):
                key(lec, "scale", f0 + df, (v,) * 3, interp="LINEAR")
                key(lec, "location", f0 + df, (KX, KY - 0.35, zz), interp="LINEAR")
            key(lec, "rotation_euler", f0, (0, 0, 0), interp="LINEAR")
            key(lec, "rotation_euler", f1 - 1, (0, 0, 0.9), interp="LINEAR")
            asoma(ma, f0, f1, face="happy")
            pl(f0, f1, (L(0.35), -3.6, 1.0), (L(0.38), 0, 1.25), (L(0.36), -3.1, 0.95), (L(0.38), 0, 1.28), lens=27)
        elif name == "pase":
            pon(jn, f0, L(0.65), -0.8, -0.45, "sheepish")
            jn.look(f0, yaw=-0.4, pitch=-0.2, dur=1)
            brazo(jn, 0, f0, (-0.7, 0.75, 0))
            for q in range(6):
                key(jn.shoulders[0], "rotation_euler", f0 + 7 * q, (-0.7, 0.75 + (0.35 if q % 2 else 0), 0))
            jn.face(T(1.2), "grin")
            asoma(ma, f0, f1, x=GX, face="happy")
            abu.move(f0, f1, (L(0.05), -1.15, 0), (L(-0.75), 1.0, 0), gait="walk")
            abu.face(f0, "happy")
            pl(f0, f1, (L(0.3), -4.3, 1.5), (L(0.25), 0, 1.08), (L(0.35), -3.7, 1.4), (L(0.35), 0, 1.05), lens=27)
        elif name == "todos":
            pon(jn, f0, L(0.72), -0.8, -0.2, "sheepish")
            jn.look(f0, yaw=0.3, dur=1)
            jn.look(T(0.6), yaw=-0.5, dur=8)
            brazo(jn, 0, f0, (-0.8, 0.9, 0))
            asoma(ma, f0, f1, x=GX, face="laugh")
            for k, a in enumerate(gente + [sexto]):
                s = f0 - 14 + 9 * k
                p, q_ = (L(-1.45 - 0.1 * (k % 2)), -1.3, 0), (L(-0.1), 1.9, 0)
                if s < f0:
                    t = (f0 - s) / 34
                    p, s = (p[0] + (q_[0] - p[0]) * t, p[1] + (q_[1] - p[1]) * t, 0), f0
                    a.move(s, s + round(34 * (1 - t)), p, q_, gait="run")
                else:
                    key(a.root, "scale", f0, (0, 0, 0), interp="CONSTANT")
                    key(a.root, "scale", s, d.BASE[a], interp="CONSTANT")
                    a.move(s, s + 34, p, q_, gait="run")
                a.face(f0, "laugh")
            pl(f0, f1, (L(0.45), -4.2, 1.75), (L(0.25), 0, 1.05), (L(0.4), -3.8, 1.6), (L(0.3), 0, 1.02), lens=26)
        elif name == "astro":
            pon(jn, f0, L(0.72), -0.75, -0.3, "wow")
            brazo(jn, 0, f0, (-0.8, 0.9, 0))
            jn.look(f0, yaw=-0.5, pitch=-0.25, dur=1)
            pon(ast, f0, L(-0.5), -0.55, 0.35)
            for i, w in ((0, 1), (1, -1)):
                brazo(ast, i, f0, (-0.6, 0.55 * w, 0))
            for df, (x, z) in ((0, (-0.85, 0.0)), (10, (-0.7, 0.45)), (20, (-0.55, 0.02)), (30, (-0.42, 0.42)), (40, (-0.32, 0))):
                key(ast.root, "location", f0 + df, (L(x), -0.55, z), interp="BEZIER")
            ast.look(T(0.5), yaw=0.35, pitch=0.2, dur=5)
            pl(f0, f1, (L(0.2), -4.4, 1.35), (L(0.08), 0, 1.22), (L(0.18), -3.8, 1.3), (L(0.1), 0, 1.25), lens=27)
        elif name in ("jefe", "tarjeta"):
            pon(caj, f0, BO, 1.4, 0.0, "angry")
            key(caj.root, "scale", f0, (2.6,) * 3, interp="CONSTANT")
            if name == "jefe":
                pon(jn, f0, BO + 0.35, -1.7, PI - 0.1, "wow")
                jn.look(f0, pitch=-0.5, dur=1)
                caj.look(f0, pitch=0.3, dur=1)
                caj.face(T(0.2), "angry")
                pose(caj, f0, "jarras")
                key(caj.root, "location", f0, (BO, 1.4, -2.2), interp="BEZIER")
                key(caj.root, "location", T(0.3), (BO, 1.4, 0.35), interp="BEZIER")
                key(caj.root, "location", T(0.42), (BO, 1.4, 0), interp="BEZIER")
                pl(f0, f1, (BO + 0.1, -5.6, 0.75), (BO, 1.0, 2.6), (BO + 0.05, -5.0, 0.7), (BO, 1.0, 2.75), lens=24)
            else:
                caj.look(f0, pitch=0.25, dur=1)
                brazo(caj, 1, f0, (-1.35, 0, 0.3))
                brazo(caj, 0, f0, (0.25, 0.55, 0))
                con(dat, f0, (BO + 0.42, -1.2, 3.2))
                for df, y, v in ((0, 0.0, 1.3), (6, -1.75, 1.7), (9, -1.5, 1.6), (12, -1.6, 1.62)):
                    key(dat, "location", f0 + df, (BO + 0.42, y, 3.0), interp="LINEAR")
                    key(dat, "scale", f0 + df, (v,) * 3, interp="LINEAR")
                key(dat, "rotation_euler", f0, (0.2, 0.12, -0.12), interp="CONSTANT")
                caj.face(T(0.45), "grin")
                pl(f0, f1, (BO + 0.1, -4.9, 2.5), (BO + 0.05, 1.0, 4.1), (BO + 0.1, -4.6, 2.5), (BO + 0.05, 1.0, 4.15), lens=25)
        elif name == "grito":
            pon(jn, f0, KX, KY, 0.0, "shout")
            jn.look(f0, pitch=-0.12, dur=1)
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (0, 2.35 * w, 0))
            for q in range(f0, f1, 2):
                key(jn.root, "rotation_euler", q, 0.05 * (1 if (q // 2) % 2 else -1), index=1, interp="LINEAR")
            hz = d.HZ[jn]
            pl(f0, f1, (KX + 0.1, KY - 3.5, 1.35), (KX, KY, hz - 0.25), (KX, KY - 1.7, 1.2), (KX, KY, hz - 0.2), lens=27)
        elif name == "llego":
            pon(jn, f0, L(0.72), -0.75, -0.1, "panico")
            jn.look(f0, yaw=-0.6, pitch=-0.25, dur=1)
            jn.face(T(0.55), "wow")
            ma.move(f0, T(0.45), (L(-1.3), -0.6, 0), (L(-0.28), -0.55, 0), gait="walk")
            pon(ma, T(0.45) + 1, L(-0.28), -0.55, 0.1)
            ma.face(f0, "happy")
            brazo(ma, 1, f0, (-1.75, 0, -0.1))
            con(chi, f0, (L(0.02), -1.25, 1.42))
            key(chi, "location", f0, (L(-0.95), -1.3, 1.42), interp="LINEAR")
            key(chi, "location", T(0.45), (L(0.06), -1.25, 1.45), interp="LINEAR")
            cajera(f0)
            pl(f0, f1, (L(0.2), -4.4, 1.5), (L(0.12), 0, 1.18), (L(0.2), -3.9, 1.5), (L(0.14), 0, 1.2), lens=27)
        elif name == "demore":                                         # él ya tiene barba blanca
            con(barb, f0)
            pon(jn, f0, KX, KY, 0.0, "angry")
            jn.face(f0 + 1, "sad")
            jn.look(T(0.3), yaw=0.0, pitch=0.12, dur=6)
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-0.1, 0.12 * w, 0))
            pl(f0, f1, (KX + 0.2, KY - 2.6, 1.15), (KX, KY, 0.93), (KX + 0.1, KY - 2.05, 1.12), (KX, KY, 0.97), lens=27)
        elif name == "veinte":
            jc.move(f0, f1, (L(0.55), 0.75, 0), (L(0.55), -0.9, 0), gait="walk")
            ma.move(f0, f1, (L(-0.62), 0.45, 0), (L(-0.62), -1.2, 0), gait="walk")
            jc.face(f0, "happy")
            ma.face(f0, "smile")
            ma.look(f0, yaw=0.3, dur=1)
            jc.look(T(1.5), yaw=-0.45, dur=8)
            key(car, "scale", f0, (1.15,) * 3, interp="CONSTANT")
            for i, w in ((0, -0.12), (1, 0.12)):
                brazo(jc, i, f0, (-0.95, 0, -w))
            con(car, f0, (L(0.55), 0.0, 0))
            key(car, "location", f0, (L(0.55), 0.0, 0), interp="LINEAR")
            key(car, "location", f1 - 1, (L(0.55), -1.65, 0), interp="LINEAR")
            pl(f0, f1, (L(-0.05), -4.4, 1.6), (L(-0.1), 0, 1.12), (L(-0.05), -5.0, 1.6), (L(-0.1), -1.0, 1.15), lens=26)
        elif name == "pregunta":
            pon(ma, f0, L(-0.6), -0.2, 0.4, "smile")
            pon(jc, f0, L(0.58), -0.3, -0.35, "worried")
            jc.look(f0, yaw=-0.4, dur=1)
            jc.face(T(1.2), "smile")
            brazo(jc, 0, T(0.5), (-1.0, 0.35, 0), dur=6)
            brazo(jc, 0, T(1.8), (-0.35, 0.2, 0), dur=8)
            ma.look(f0, yaw=0.25, dur=1)
            ma.face(T(1.6), "sheepish")
            pl(f0, f1, (L(0.05), -4.2, 1.75), (L(-0.02), 0, 1.36), (L(0.05), -3.7, 1.7), (L(0.02), 0, 1.38), lens=27)
        elif name == "nada":
            x, y = L(-0.35), -0.4
            pon(ma, f0, x, y, 0.15, "laugh")
            ma.look(f0, yaw=0.15, dur=1)
            ma.face(T(0.7), "happy")
            brazo(ma, 0, f0, (-0.9, 0, 0.55))
            cu(ma, f0, f1, x, y, 0.15, d=2.4, side=0.1, push=0.35, lens=28, baja=0.2)
        elif name == "galletas":                                       # recuerdo: ella nunca se fue
            pon(jn, f0, L(0.15), -1.3, 2.3, "worried")
            cajera(f0)
            jn.look(f0, yaw=0.6, dur=1)
            jn.look(T(0.9), yaw=-0.6, dur=8)
            x = GX + 0.1
            z = asoma(ma, f0, f1, x=x, face="smile")
            key(ma.root, "location", f0, z - 0.4, index=2)
            key(ma.root, "location", T(0.55), z + 0.16, index=2)
            ma.look(f0, yaw=-0.35, pitch=0.1, dur=1)
            pl(f0, f1, (L(0.75), -4.0, 1.5), (L(1.15), 1.0, 1.12), (L(1.2), -1.4, 1.6), (L(x - 0.02), 2.6, 1.62), lens=26)
        elif name == "mirando":
            x = GX + 0.1
            z = asoma(ma, f0, f1, x=x, sube=0.3, face="smile")
            ma.look(f0, yaw=-0.25, pitch=0.12, dur=1)
            ma.face(T(1.1), "happy")
            pl(f0, f1, (L(x - 0.25), 0.35, 1.8), (L(x), 2.9, 1.72), (L(x - 0.15), 0.85, 1.8), (L(x), 2.9, 1.74), lens=27)
        elif name == "toca":
            cajera(f0)
            pon(jc, f0, L(-0.3), -0.55, 0.2, "smile")
            pon(hi, f0, L(0.55), -0.65, -0.2, "neutral")
            jc.look(f0, yaw=0.4, pitch=0.2, dur=1)
            hi.look(f0, yaw=-0.3, pitch=-0.15, dur=1)
            jc.look(T(0.75), yaw=0.9, pitch=0.0, dur=6)                # mira hacia las galletas
            jc.face(T(0.95), "grin")
            jc.look(T(1.2), yaw=0.0, dur=4)
            pl(f0, f1, (L(0.2), -4.3, 1.4), (L(0.12), 0, 1.0), (L(0.18), -3.7, 1.35), (L(0.12), 0, 1.02), lens=27)
        elif name == "calma":
            pon(hi, f0, L(-0.35), 1.6, PI - 0.5, "neutral")
            hi.look(f0, yaw=0.0, pitch=-0.2, dur=1)
            pon(hi, f0, L(-0.2), 1.35, 0.1, "neutral")
            hi.look(T(0.35), yaw=-0.5, pitch=-0.25, dur=5)
            cajera(f0, "smile", 0.15)
            caj.look(f0, yaw=0.25, pitch=0.3, dur=1)
            pl(f0, f1, (L(0.05), -1.9, 1.5), (L(-0.5), 2.0, 1.3), (L(0.0), -1.4, 1.45), (L(-0.5), 2.0, 1.32), lens=26)
        elif name == "senora":
            pon(hi, f0, L(0.5), -0.75, 0.0, "neutral")
            brazo(hi, 1, f0, (-0.4, 0, 0))
            brazo(hi, 1, T(0.45), (0, -1.75, 0), dur=6)                # señala con el pulgar, sin mirar
            hi.look(f0, yaw=-0.25, dur=1)
            hi.look(T(1.3), yaw=0.0, dur=5)
            z = asoma(jc, f0, f1, x=GX + 0.05, sube=0.05, face="grin")
            key(jc.root, "location", f0, z - 0.3, index=2)
            key(jc.root, "location", T(0.3), z, index=2)
            jc.look(f0, yaw=-0.3, dur=1)
            jc.face(T(1.45), "wow")
            pl(f0, f1, (L(0.35), -3.9, 1.45), (L(0.75), 0, 1.08), (L(0.45), -3.3, 1.4), (L(0.85), 0, 1.1), lens=27)
        elif name == "fin":
            x = GX + 0.05
            z = asoma(jc, f0, f1, x=x, sube=0.25, face="panico")
            key(jc.root, "location", f0, z, index=2)
            key(jc.root, "location", T(0.3), z + 0.35, index=2)
            for i, w in ((0, 1), (1, -1)):
                brazo(jc, i, f0, (0, 2.2 * w, 0))
            jc.face(T(0.5), "sheepish")
            for k, o in enumerate(vuela):
                sx = (-0.75, -0.3, 0.35, 0.8)[k]
                con(o, f0, (L(x + sx * 0.6), 1.9, 1.5))
                for t in range(0, f1 - f0 + 1, 3):
                    u = t / 30
                    key(o, "location", f0 + t, (L(x + sx * (0.6 + 0.8 * u)), 1.9 - 0.7 * u, 1.55 + 3.2 * u - 4.6 * u * u), interp="LINEAR")
                    key(o, "rotation_euler", f0 + t, (2.5 * u * (1 if k % 2 else -1), 3 * u, k), interp="LINEAR")
            pl(f0, f1, (L(x - 0.25), -1.1, 1.75), (L(x), 2.6, 1.72), (L(x - 0.2), -0.6, 1.75), (L(x), 2.6, 1.8), lens=26)
        else:
            raise ValueError("plano sin escena: " + name)

    quien = {"mama": ma, "nino": jn, "jc": jc, "cajera": caj, "hijo": hi}
    d.cierra(END, quien, tl["lines"], ("sup_luz",), (tapa, regis) + tuple(alas))
    return END
