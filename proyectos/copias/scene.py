"""En este pueblo, si dices «ya voy» y no vas, aparece otro tú. Y ese sí va.
Sets: PATIO (0), COCINA (60), SALA (120), CASA DE LA ABUELA (180), FACHADA (240).
Cada copia lleva su número encima; JC, el original, no. La flor es de la copia 1.
Los tiempos de cada plano salen de shots.json (armar.mjs)."""
import json, math, os, random
import bpy
from isla_casa import *  # noqa
from isla_lib import _fcurves as FC

HERE = os.path.dirname(os.path.abspath(__file__))
SAL, ABU, FAC = 120, 180, 240
P = LK.plastic

R2.OUTFITS["plomero"] = dict(skin="#c98b5a", shirt=("tee", "#ffb300", "#ffb300", "#ffffff"), sleeve=("plain", "#ffb300"), short_sleeve=True,
                             pants=("jeans", "#1f5f8b"), shoe="#3b2f25", sole="#1e1e1e", hair=("gorra", "#3b2414"),
                             extras=[lambda a: R2._flat_cap(a, "#e8322e")])


def _abdominales(av):
    m = P("#ff6b60", 0.4)
    for sx in (-1, 1):
        box(av.name + "_pecho", (0.33, 0.09, 0.2), (0.19 * sx, -0.21, 0.24), m, av.torso, bevel=0.045)
        for k in range(3):
            box(av.name + "_abd", (0.17, 0.06, 0.13), (0.1 * sx, -0.21, 0.04 - 0.15 * k), m, av.torso, bevel=0.03)


R2.OUTFITS["tio_fuerte"] = dict(R2.OUTFITS["efrain"], shirt=("tee", "#e8322e", "#e8322e", "#ffffff"), sleeve=("plain", "#a86b45"),
                                pants=("shorts", "#1e1e28"), shoe="#ffffff", extras=[R2._mustache, _abdominales])


def set_sala():
    g = C.room("sal", (SAL, 0, 0), (7.4, 6, 3.4), wall="#7fd1ff", floor=LK.wood("#e0a868", "#b97a3e", 2.0), wainscot="#ff9f43")
    C.area_light("sal_luz", (SAL, -3.2, 3.2), 4.0, 66, "#fff2dc", rot=(0.95, 0, 0))
    m = P("#e8453c", 0.75)
    box("sof_a", (2.9, 1.0, 0.36), (0, 1.2, 0.36), m, g, bevel=0.1)
    box("sof_r", (2.9, 0.34, 1.15), (0, 1.75, 0.75), m, g, bevel=0.12)
    for s in (-1, 1):
        box("sof_b", (0.32, 1.05, 0.72), (1.5 * s, 1.2, 0.5), m, g, bevel=0.1)
        box("sof_c", (0.5, 0.16, 0.46), (1.05 * s, 1.5, 0.82), P("#ffd23f", 0.7), g, bevel=0.08, rot=(-0.25, 0, 0.12 * s))
        box("sof_p", (0.1, 0.1, 0.2), (1.3 * s, 0.85, 0.1), "#5e3b20", g)
    box("sal_tap", (3.6, 2.2, 0.03), (0, -0.2, 0.012), LK.checker("#ffffff", "#2ec4b6", 5.0, 0.8), g, bevel=0.01)
    for x, c in ((-2.4, "#ff7eb6"), (2.4, "#2eae5a")):
        box("sal_cu", (0.9, 0.05, 1.1), (x, 2.86, 2.15), c, g, bevel=0.02)
        box("sal_cm", (1.04, 0.04, 1.24), (x, 2.88, 2.15), "#ffffff", g, bevel=0.02)
    box("sal_v", (1.7, 0.05, 1.1), (0, 2.88, 2.35), C.glow("#6fc4ff", 0.55), g)
    box("sal_vm", (1.9, 0.04, 1.3), (0, 2.9, 2.35), "#ffffff", g)
    cyl("sal_l", 0.04, 1.6, (2.5, 1.7, 0.8), "#ffffff", g)
    sphere("sal_lp", 0.32, (2.5, 1.7, 1.75), C.glow("#ffe0a0", 1.4), g, scale=(1, 1, 0.75))
    pu = empty("puf", (0, 0.1, 0), g)
    pu["s0"] = 1.0
    cyl("puf_c", 0.42, 0.42, (0, 0, 0.21), P("#ffd23f", 0.8), pu, verts=26)
    return dict(puf=pu)


def flor(name, parent=None, loc=FAR, rot=(0, 0, 0), size=1.0, color="#ff3d6e", seca=False):
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    g["s0"] = size
    cyl(name + "_t", 0.014, 0.4, (0, 0, 0.2), "#8a7a3a" if seca else "#2b9a3a", g, verts=8)
    box(name + "_h", (0.13, 0.02, 0.06), (0.06, 0, 0.17), "#8a7a3a" if seca else "#38b24a", g, bevel=0.01, rot=(0, -0.5, 0))
    m = P(color, 0.55)
    n = 6 if parent is None or not seca else 5
    for k in range(n):
        a = k * 2 * PI / n
        sphere(name + "_p", 0.066, (0.078 * math.cos(a), -0.01, 0.42 + 0.078 * math.sin(a)), m, g, scale=(1, 0.5, 1), seg=10)
    sphere(name + "_c", 0.052, (0, -0.03, 0.42), P("#ffd23f", 0.5), g, scale=(1, 0.7, 1), seg=10)
    return g


def set_abuela():
    g = C.room("abu", (ABU, 0, 0), (7.4, 6, 3.4), wall="#ffd9b8", floor=LK.wood("#c98645", "#9c5f2b", 2.0), wainscot="#8e6fb8")
    C.area_light("abu_luz", (ABU, -3.2, 3.2), 4.0, 52, "#ffe6c0", rot=(0.95, 0, 0))
    rr = random.Random(21)
    vivos = ("#ff3d6e", "#ff7b1c", "#c86bff", "#ffd23f", "#ff8fb8")
    secos = ("#a8705f", "#a8834e", "#8f7a92", "#b39a5c", "#b08a86")
    n = 0
    for r in range(4):                                        # tres años de domingos: de secas (arriba) a frescas (abajo)
        z = 2.55 - r * 0.62
        box("abu_est", (6.6, 0.42, 0.06), (0, 2.62, z), LK.wood("#8a5a33", "#5e3b20", 2.0), g, bevel=0.01)
        for k in range(15):
            x = -3.05 + k * 0.435
            cyl("abu_v", 0.075, 0.17, (x, 2.55, z + 0.115), P(rr.choice(("#7ec8f0", "#ffffff", "#ffd1e6", "#b7f0c8")), 0.25), g, verts=14)
            seca = r < 2
            flor(f"abu_f{n}", g, (x + rr.uniform(-0.02, 0.02), 2.55, z + 0.1), (rr.uniform(0.0, 0.2), rr.uniform(-0.35, 0.35), 0), 0.9, rr.choice(secos if seca else vivos), seca)
            n += 1
    me = empty("abu_mesa", (0.3, 0.1, 0), g)
    cyl("abu_m", 0.82, 0.06, (0, 0, 0.76), P("#ffffff", 0.6), me, verts=36)
    cyl("abu_ma", 0.84, 0.16, (0, 0, 0.68), LK.checker("#ffffff", "#ff8fb8", 7.0, 0.8), me, verts=36)
    cyl("abu_mp", 0.1, 0.62, (0, 0, 0.32), LK.wood("#8a5a33", "#5e3b20", 2.0), me)
    for s in (-1, 1):
        cyl("abu_pl", 0.21, 0.025, (0.45 * s, -0.12, 0.8), P("#ffffff", 0.2), me, verts=24)
        cyl("abu_pa", 0.16, 0.03, (0.45 * s, -0.12, 0.815), P("#ff9f43", 0.4), me, verts=20)
        cyl("abu_va", 0.055, 0.15, (0.3 * s, 0.28, 0.86), P("#7ec8f0", 0.15), me, verts=14)
    cyl("abu_jv", 0.07, 0.22, (0, 0.1, 0.9), P("#2f6fdc", 0.25), me, verts=16)
    # lavaplatos (isla): solo en el plano de los platos
    fr = empty("abu_freg", (0, -0.35, -50), g)
    box("fr_c", (2.5, 0.75, 0.78), (0, 0, 0.39), P("#8e6fb8", 0.4), fr, bevel=0.03)
    box("fr_t", (2.6, 0.82, 0.06), (0, 0, 0.8), P("#ffffff", 0.25), fr, bevel=0.02)
    r2 = random.Random(3)
    for k in range(26):
        sphere("fr_e", r2.uniform(0.06, 0.13), (-0.35 + r2.uniform(-0.42, 0.42), r2.uniform(-0.22, 0.22), 0.86 + r2.uniform(0, 0.07)), P("#f4fbff", 0.15), fr, seg=10)
    for k in range(7):
        cyl("fr_p", 0.2, 0.025, (0.85, 0.0, 0.85 + k * 0.034), P("#ffffff" if k % 2 else "#bfe4ff", 0.2), fr, verts=24)
    return dict(mesa=me, freg=fr)


def set_fachada():
    g = empty("fac", (FAC, 0, 0))
    box("fac_pa", (50, 50, 0.1), (0, 0, -0.05), LK.grass(), g)
    box("fac_ca", (1.7, 10, 0.03), (0, -3.2, 0.0), LK.flagstone(), g)
    mur = LK.stucco("#c9a7ff")
    box("fac_m1", (3.2, 0.3, 4.2), (-2.25, 2.0, 2.1), mur, g)
    box("fac_m2", (3.2, 0.3, 4.2), (2.25, 2.0, 2.1), mur, g)
    box("fac_m3", (1.3, 0.3, 1.75), (0, 2.0, 3.33), mur, g)
    box("fac_t", (8.4, 1.6, 0.35), (0, 2.3, 4.35), P("#ff7b1c", 0.6), g, bevel=0.06)
    box("fac_in", (2.2, 0.1, 3), (0, 3.6, 1.5), C.glow("#ffd9a0", 0.8), g)
    box("fac_fl", (2.4, 1.8, 0.04), (0, 2.9, 0.0), LK.wood("#c98645", "#9c5f2b", 2.0), g)
    for s in (-1, 1):
        box("fac_j", (0.12, 0.4, 2.45), (0.68 * s, 1.95, 1.22), "#ffffff", g, bevel=0.02)
        box("fac_v", (1.2, 0.08, 1.1), (2.2 * s, 1.82, 1.9), C.glow("#9fdcff", 0.4), g)
        box("fac_vm", (1.4, 0.06, 1.3), (2.2 * s, 1.85, 1.9), "#ffffff", g, bevel=0.02)
        for k in range(7):
            x = s * (1.25 + 0.36 * k)
            flor(f"fac_f{s}{k}", g, (x, 1.35, 0), (0, 0, 0), 1.35, ("#ff3d6e", "#ffd23f", "#ff7b1c", "#ffffff")[k % 4])
    box("fac_jd", (1.3, 0.4, 0.1), (0, 1.95, 2.44), "#ffffff", g, bevel=0.02)
    bis = empty("fac_bis", (-0.61, 1.86, 0), g)
    box("fac_p", (1.2, 0.08, 2.36), (0.6, 0, 1.2), LK.wood("#2a9d8f", "#1f776c", 2.0), bis, bevel=0.02)
    sphere("fac_po", 0.055, (1.05, -0.08, 1.1), P("#ffd23f", 0.2), bis, seg=12)
    for k, (x, y) in enumerate(((-4.6, 1.0), (4.8, 0.6), (-4.4, -5), (4.6, -6))):
        C.tree(f"fac_a{k}", (FAC + x, y, 0), h=3.0, seed=k + 3)
    return dict(bis=bis)


def numero(name, n, parent, loc, s=1.0):
    g = empty(name, loc, parent)
    g.scale = (s, s, s)
    cyl(name + "_b", 0.2, 0.05, (0, 0.012, 0), "#14131c", g, rot=(PI / 2, 0, 0), verts=28)
    cyl(name + "_a", 0.17, 0.06, (0, 0, 0), C.glow("#ffd84d", 0.9), g, rot=(PI / 2, 0, 0), verts=28)
    C.text(name + "_t", str(n), (0, -0.045, 0), 0.24 if n < 10 else 0.2, "#14131c", g, depth=0.006)
    return g


def bolsa(name, parent, loc, rot=(0, 0, 0)):
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    g["s0"] = 1.0
    m = P("#2b2f3a", 0.25)
    sphere(name + "_c", 0.27, (0, 0, -0.3), m, g, scale=(1, 0.9, 1.1), seg=16)
    cyl(name + "_n", 0.05, 0.12, (0, 0, -0.02), m, g)
    sphere(name + "_l", 0.09, (0, 0, 0.05), m, g, scale=(1.4, 0.7, 0.7), seg=10)
    return g


def auricular(name, parent, loc, rot):
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    g["s0"] = 1.0
    m = P("#e8322e", 0.3)
    box(name + "_m", (0.08, 0.08, 0.42), (0, 0, 0), m, g, bevel=0.03)
    for s in (-1, 1):
        cyl(name + "_o", 0.085, 0.1, (0, -0.05, 0.18 * s), m, g, rot=(PI / 2, 0, 0), verts=18)
    return g


def hoja(name, parent, loc, rot=(0, 0, 0), size=1.0):
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    g["s0"] = size
    box(name + "_p", (0.52, 0.012, 0.68), (0, 0, 0), "#fffdf2", g)
    C.text(name + "_n", "10", (0, -0.02, 0.02), 0.34, "#e8322e", g, depth=0.004)
    C.text(name + "_j", "JC", (-0.13, -0.02, 0.26), 0.1, "#2f6fdc", g, depth=0.004)
    torus(name + "_o", 0.24, 0.012, (0, -0.015, 0.03), "#e8322e", g, rot=(PI / 2, 0, 0))
    return g


# ================================================================ escena
def build(talk):
    reset()
    J = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    SH = [(F(a), F(b), n) for a, b, n in J["shots"]]
    AT = J["at"]
    END = F(J["duration"])
    LK.Sky(zenith="#1f86f5", horizon="#c9efff")
    LK.post(bloom=0.3)
    cam = Cam(lens=30)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 4.0
    camara_viva(cam, amp=0.025)
    ld = bpy.data.lights.new("luz_cara", "AREA")
    ld.energy, ld.size, ld.color, ld.use_shadow = 20, 1.6, (1.0, 0.95, 0.88), False
    lc = link(bpy.data.objects.new("luz_cara", ld))
    lc.parent = cam.cam
    lc.location = (-0.5, 0.7, 0)

    set_patio()
    K = set_cocina()
    bpy.data.objects["lista"].location.z = -50
    L_ = set_sala()
    B = set_abuela()
    V = set_fachada()

    EJ = 0.82
    mk = lambda n: JCM.JCAvatar(n, FAR, 0.0, EJ, False)
    jc, uno, siete, doce, quince, nuevo = (mk(n) for n in ("JC", "Uno", "Siete", "Doce", "Quince", "Nuevo"))
    papa = R2.make("papa_jc", FAR, scale=1.12, name="Papa")
    papa2 = R2.make("papa_jc", FAR, scale=1.12, name="Papados")
    mama = R2.make("maestra", FAR, scale=1.05, name="Mama")
    mama2 = R2.make("maestra", FAR, scale=1.05, name="Mamados")
    abu = R2.make("abuela", FAR, scale=0.92, name="Abuela")
    tio = R2.make("efrain", FAR, scale=1.05, name="Tio")
    tio2 = R2.make("tio_fuerte", FAR, scale=1.05, name="Tiodos")
    tio2.torso.scale = (1.32, 1.2, 1.0)
    for sh in tio2.shoulders:
        sh.location.x *= 1.36
        sh.scale = (1.35, 1.35, 1.0)
    plo = R2.make("plomero", FAR, scale=1.0, name="Plomero")
    # plantillas para las multitudes (se repiten como instancias)
    tJa, tJb = mk("PlantA"), mk("PlantB")
    tPa = R2.make("papa_jc", FAR, scale=1.12, name="PlantP")
    tPl = R2.make("plomero", FAR, scale=1.0, name="PlantL")
    plant = dict(A=tJa, B=tJb, P=tPa, L=tPl)
    jcs = (jc, uno, siete, doce, quince, nuevo)
    avs = jcs + (papa, papa2, mama, mama2, abu, tio, tio2, plo)
    BASE = {a: tuple(a.root.scale) for a in avs}
    HZ = {a: (2.04 if a in jcs else 2.0) * BASE[a][0] for a in avs}

    ZN = 2.62
    num = {uno: 1, siete: 7, doce: 12, quince: 15, nuevo: 24}
    for a, n in num.items():
        numero(f"num_{a.name}", n, a.root, (0, 0, ZN), 1.35)
    for a, n, lc, k in ((papa2, 4, (0, -0.27, 1.36), 1.15), (tio2, 1, (0, 0, 2.86), 1.05), (mama2, 1, (0, 0, 2.62), 1.05)):
        numero(f"num_{a.name}", n, a.root, lc, k)

    # -------------------------------------------------- utilería
    def mano(a, fn, *x, loc=(0, -0.05, -0.09), rot=(1.3, 0, 0), i=1, **k):
        return fn(f"{x[0]}", a.hands[i] if a in jcs else a.shoulders[i], loc, rot, **k)
    fu = mano(uno, flor, "flor_uno", size=1.9)
    fj = mano(jc, flor, "flor_jc", size=1.9)
    b7 = mano(siete, bolsa, "bolsa_7", loc=(0, 0, -0.12), rot=(0, 0, 0))
    bj = mano(jc, bolsa, "bolsa_j", loc=(0, 0, -0.12), rot=(0, 0, 0))
    aj = auricular("aur_j", jc.hands[1], (0, -0.06, -0.06), (1.9, 0, 0.3))
    aa = auricular("aur_a", abu.shoulders[1], (0, -0.1, -0.85), (2.3, 0, 0.3))
    h12 = hoja("hoja12", None, FAR, size=1.0)
    hN = hoja("hojaN", None, (COC - 2.4, 1.985, 1.36), size=1.0)
    # hojas de palma para abanicar
    ab = []
    for a in (siete, quince):
        g = empty("abanico_" + a.name, (0, -0.05, -0.1), a.hands[1])
        g.rotation_euler = (1.3, 0, 0)
        g["s0"] = 1.0
        cyl("ab_t", 0.02, 0.5, (0, 0, 0.2), "#8a5a33", g)
        sphere("ab_h", 0.3, (0, 0, 0.72), LK.leaf(), g, scale=(0.9, 0.12, 1.25), seg=16)
        ab.append(g)
    # rosquilla y pesas
    ro = empty("rosca", (0, -0.26, -0.72), tio.shoulders[1])
    ro["s0"] = 1.0
    torus("rosca_m", 0.13, 0.07, (0, 0, 0), P("#d9964a", 0.6), ro, rot=(0.3, 0, 0))
    torus("rosca_g", 0.13, 0.058, (0, -0.03, 0.02), P("#ff7eb6", 0.25), ro, rot=(0.3, 0, 0))
    pes = empty("pesas", FAR)
    pes["s0"] = 1.0
    cyl("pe_b", 0.035, 2.3, (0, 0, 0), P("#c9ced6", 0.2), pes, rot=(0, PI / 2, 0))
    for s in (-1, 1):
        cyl("pe_1", 0.4, 0.13, (0.88 * s, 0, 0), P("#22252e", 0.4), pes, rot=(0, PI / 2, 0), verts=28)
        cyl("pe_2", 0.28, 0.12, (1.02 * s, 0, 0), P("#e8322e", 0.4), pes, rot=(0, PI / 2, 0), verts=28)
    # escalera y llave inglesa
    es = empty("escalera", (COC - 0.2, 0.75, 0))
    es["s0"] = 1.0
    for s in (-1, 1):
        box("es_l", (0.07, 0.07, 1.9), (0.42 * s, 0.25, 0.9), P("#ffb300", 0.4), es, rot=(-0.14, 0, 0))
    for k in range(4):
        box("es_p", (0.84, 0.2, 0.05), (0, 0.10 + 0.06 * k, 0.28 + 0.3 * k), P("#ffb300", 0.4), es)

    def llave(name, parent, loc, rot):
        g = empty(name, loc, parent)
        g.rotation_euler = rot
        g["s0"] = 1.0
        m = P("#c3c8cf", 0.2)
        box(name + "_m", (0.08, 0.04, 0.42), (0, 0, 0.2), m, g, bevel=0.015)
        for s in (-1, 1):
            box(name + "_q", (0.06, 0.05, 0.16), (0.07 * s, 0, 0.47), m, g, bevel=0.015, rot=(0, -0.25 * s, 0))
        return g
    ll2 = llave("llave_p", papa2.shoulders[1], (0, -0.08, -0.8), (PI, 0, 0))
    llp = llave("llave_l", plo.shoulders[1], (0, -0.1, -0.8), (1.45, 0, 0))
    con_ = empty("control", (0, -0.12, -0.8), papa.shoulders[1])
    con_["s0"] = 1.0
    box("control_c", (0.11, 0.3, 0.06), (0, 0, 0), P("#22252e", 0.3), con_, bevel=0.02)
    pal = empty("palomitas", (0, 0, 0), papa.root)
    pal["s0"] = 1.0
    cyl("pal_c", 0.19, 0.3, (0, -0.42, 1.02), LK.stripes("#e8322e", "#ffffff", 12.0, axis="X"), pal, verts=20)
    rr = random.Random(2)
    for k in range(16):
        sphere("pal_p", 0.055, (rr.uniform(-0.14, 0.14), -0.42 + rr.uniform(-0.14, 0.14), 1.19 + rr.uniform(0, 0.05)), P("#fff3c4", 0.6), pal, seg=8)
    # olla y plato de mamá / JC
    def olla(name, parent, loc, rot=(0, 0, 0)):
        g = empty(name, loc, parent)
        g.rotation_euler = rot
        g["s0"] = 1.0
        cyl(name + "_c", 0.27, 0.3, (0, 0, 0), P("#2f6fdc", 0.25), g, verts=26)
        cyl(name + "_s", 0.24, 0.02, (0, 0, 0.15), P("#ff9f43", 0.35), g, verts=22)
        for s in (-1, 1):
            torus(name + "_a", 0.06, 0.018, (0.31 * s, 0, 0.05), "#22252e", g, rot=(0, 0, 0))
        return g
    om = olla("olla_m", mama.root, (0, -0.52, 1.28))
    oj = olla("olla_j", None, FAR)
    # tina
    ti = empty("tina", (0, 0, 0))
    ti["s0"] = 1.0
    t0 = sphere("ti_c", 0.8, (0, 0, 0.42), P("#ff8fb8", 0.2), ti, scale=(1.15, 0.8, 0.62), seg=30)
    rr = random.Random(9)
    for k in range(70):
        a, r = rr.uniform(0, 2 * PI), math.sqrt(rr.uniform(0, 1))
        sphere("ti_e", rr.uniform(0.08, 0.17), (0.82 * r * math.cos(a), 0.56 * r * math.sin(a), 0.86 + rr.uniform(-0.02, 0.1)), P("#f6fcff", 0.15), ti, seg=10)
    for k in range(9):
        sphere("ti_b", rr.uniform(0.05, 0.11), (rr.uniform(-0.9, 0.9), rr.uniform(-0.5, 0.2), rr.uniform(1.3, 2.3)), P("#dff6ff", 0.05), ti, seg=12)
    esp = empty("espuma", (0, 0, 0.36), quince.head)
    esp["s0"] = 1.0
    for k in range(12):
        sphere("esp", rr.uniform(0.1, 0.17), (rr.uniform(-0.26, 0.26), rr.uniform(-0.2, 0.2), rr.uniform(-0.03, 0.14)), P("#f6fcff", 0.15), esp, seg=10)
    # libro, lápiz, escoba, arbusto, cucharón, gorro de chef
    lib = empty("libro", (COC + 0.6, -0.18, 0.80))
    lib["s0"] = 1.0
    for s in (-1, 1):
        box("lib", (0.36, 0.48, 0.03), (0.18 * s, 0, 0.02), "#fffdf2", lib, bevel=0.01, rot=(0, -0.08 * s, 0))
        for k in range(5):
            box("lib_l", (0.26, 0.015, 0.004), (0.18 * s, 0.16 - 0.08 * k, 0.043), "#8a93a5", lib, rot=(0, -0.08 * s, 0))
    lap = empty("lapiz", (0, -0.05, -0.1), doce.hands[1])
    lap["s0"] = 1.0
    cyl("lap_c", 0.028, 0.34, (0, 0, 0), P("#ffd23f", 0.4), lap, rot=(0.9, 0, 0), verts=8)
    esc = empty("escoba", (0, -0.05, -0.08), jc.hands[1])
    esc.rotation_euler = (0.75, 0, 0)
    esc["s0"] = 1.0
    cyl("esc_p", 0.03, 1.5, (0, 0, 0.1), P("#c98645", 0.6), esc)
    box("esc_c", (0.42, 0.13, 0.28), (0, 0, -0.74), P("#ffd23f", 0.8), esc, bevel=0.04)
    arb = empty("arbusto", FAR)
    arb["s0"] = 1.0
    for k in range(16):
        a = k * 0.9
        sphere("arb", rr.uniform(0.2, 0.3), (0.36 * math.cos(a) * rr.uniform(0.3, 1), 0.18 * math.sin(a), rr.uniform(0.2, 0.62)), LK.leaf(), arb, seg=10)
    for k in range(6):
        sphere("arb_f", 0.05, (rr.uniform(-0.45, 0.45), -0.34, rr.uniform(0.25, 0.7)), P("#ffffff", 0.5), arb, seg=8)
    mata = empty("mata", (0.55, -0.85, 0))
    mata["s0"] = 1.0
    for k in range(9):
        flor(f"mata{k}", mata, (-0.45 + 0.11 * k, 0.12 * (k % 3) - 0.1, 0), (0, 0.12 * ((k % 3) - 1), 0), 1.25 + 0.15 * (k % 2), ("#ff3d6e", "#ff3d6e", "#ffd23f")[k % 3])
    che = empty("chef", (0, 0, 0.33), jc.head)
    che["s0"] = 1.0
    cyl("che_b", 0.3, 0.2, (0, 0, 0.05), P("#ffffff", 0.7), che, verts=26)
    for k in range(6):
        sphere("che_g", 0.2, (0.19 * math.cos(k * 1.05), 0.19 * math.sin(k * 1.05), 0.26), P("#ffffff", 0.8), che, seg=12)
    cuch = empty("cucharon", (0, -0.1, -0.82), mama.shoulders[1])
    cuch.rotation_euler = (PI, 0, 0)
    cuch["s0"] = 1.0
    cyl("cuch_m", 0.022, 0.5, (0, 0, 0.2), P("#c3c8cf", 0.2), cuch)
    sphere("cuch_c", 0.1, (0, 0, 0.48), P("#c3c8cf", 0.2), cuch, scale=(1, 1, 0.7), seg=14)
    pla = empty("plato_j", (0, -0.07, -0.1), jc.hands[0])
    pla.rotation_euler = (1.35, 0, 0)
    pla["s0"] = 1.0
    cyl("plaj", 0.24, 0.03, (0, 0, 0), P("#ffffff", 0.2), pla, rot=(PI / 2, 0, 0), verts=26)
    pvac = empty("plato_vacio", (0, 0, 0), jc.root)
    pvac["s0"] = 1.0
    cyl("pvac", 0.3, 0.03, (0, -0.68, 1.02), P("#ffffff", 0.2), pvac, rot=(0.5, 0, 0), verts=26)
    # mesas largas del patio
    mes = empty("mesas", (0, 0, 0))
    mes["s0"] = 1.0
    for y in (0.35, 2.3):
        box("mes_t", (11, 0.8, 0.08), (0, y, 0.74), LK.checker("#ffffff", "#e8322e", 9.0, 0.7), mes, bevel=0.02)
        for k in range(6):
            box("mes_p", (0.1, 0.6, 0.7), (-5 + 2 * k, y, 0.35), "#8a5a33", mes)
        for k in range(11):
            x = -4.75 + 0.95 * k
            cyl("mes_pl", 0.2, 0.02, (x, y - 0.05, 0.79), P("#ffffff", 0.2), mes, verts=20)
            sphere("mes_co", 0.12, (x, y - 0.05, 0.83), P(("#ff9f43", "#2eae5a", "#e8322e")[k % 3], 0.5), mes, scale=(1, 1, 0.6), seg=10)
    servida = empty("servida", (COC + 0.6, 0.1, 0.79))
    servida["s0"] = 1.0
    for s in (-1, 1):
        cyl("ser_p", 0.21, 0.025, (0.6 * s, -0.2, 0), P("#ffffff", 0.2), servida, verts=24)
        sphere("ser_c", 0.13, (0.6 * s, -0.2, 0.04), P("#ff9f43", 0.5), servida, scale=(1, 1, 0.6), seg=12)
    # nubecita al desaparecer
    hum = []
    for j in range(3):
        g = empty(f"humo{j}", FAR)
        g["s0"] = 1.0
        for k in range(12):
            a = k * 2 * PI / 12
            sphere("hu", 0.16, (0.42 * math.cos(a), 0.12 * math.sin(3 * a), 0.55 * math.sin(a)), P("#ffffff", 0.9), g, seg=10)
        for k in range(8):
            a = k * 2 * PI / 8 + 0.3
            box("hu_e", (0.07, 0.07, 0.07), (0.72 * math.cos(a), -0.1, 0.85 * math.sin(a)), C.glow("#ffd84d", 1.6), g, rot=(0.7, 0.7, 0))
        hum.append(g)

    # -------------------------------------------------- multitudes
    insts = []

    def grupo(name, items, z=0.0):
        """items: (x, y, yaw, plantilla, número o None)"""
        g = empty(name)
        g["s0"] = 1.0
        out = []
        for k, (x, y, yw, t, n) in enumerate(items):
            e = empty(f"{name}_{k}", (x, y, z), g)
            e.rotation_euler = (0, 0, yw)
            e["s0"] = 1.0
            insts.append((e, t))
            if n:
                numero(f"{name}_n{k}", n, e, (0, 0, ZN * EJ), 1.35 * EJ)
            out.append(e)
        return g, out
    NN = [2, 3, 4, 5, 6, 8, 9, 10, 11, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23]
    it = []
    for r, (y, m) in enumerate(((1.75, 5), (2.75, 6), (3.75, 7))):
        for k in range(m):
            it.append(((k - (m - 1) / 2) * 0.98, y, 0.0, "AB"[(k + r) % 2], NN[len(it)]))
    gH, iH = grupo("gHook", it)
    it = []
    for y in (1.15, 3.1):
        for k in range(9):
            it.append(((k - 4) * 0.95, y, -0.05 * (k - 4), "A" if (k + int(y)) % 3 else "B", NN[len(it)]))
    gM, iM = grupo("gMesa", it)
    gF, iF = grupo("gFila", [((k - 4) * 0.62 + (0.1 if k % 2 else 0), 1.3 + 0.75 * (k % 2), 0.0, "B" if k % 2 else "A", NN[k + 3]) for k in range(9)])
    rr = random.Random(4)
    gL, iL = grupo("gPlom", [(-4.4 + 0.98 * (k % 10) + rr.uniform(-0.1, 0.1), 1.2 + 0.95 * (k // 10) + rr.uniform(-0.1, 0.1), rr.uniform(-0.15, 0.15), "L", None) for k in range(40)])
    gP, iP = grupo("gPapa", [((k % 6 - 2.5) * 1.12 + (0.5 if (k // 6) % 2 else 0), 1.4 + 1.0 * (k // 6), 0.0, "P", None) for k in range(24)])
    grupos = [gH, gM, gF, gL, gP]

    props = [fu, fj, b7, bj, aj, aa, h12, hN, ro, pes, es, ll2, llp, con_, pal, om, oj, ti, esp, lib, lap, esc, arb, mata, che, cuch, pla, pvac, mes, servida,
             L_["puf"], K["plato"], K["esc"], K["cuentas"], K["balde"], K["trono"], K["hoja_papa"], K["hoja_jc"]] + ab + hum + grupos

    # -------------------------------------------------- ayudas
    def limpiar(f):
        for a in avs:
            a.place(f, FAR, yaw=0.0)
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=1, interp="CONSTANT")
            key(a.root, "scale", f, BASE[a], interp="CONSTANT")
            for sh in a.shoulders:
                key(sh, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.neck, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
        for p in props:
            vis(p, f, False)
        key(K["mesa"], "location", f, (0.6, 0.1, -50), interp="CONSTANT")
        key(K["planta"], "location", f, (2.75, 0.9, -50), interp="CONSTANT")
        key(B["mesa"], "location", f, (0.3, 0.1, 0), interp="CONSTANT")
        key(B["freg"], "location", f, (0, -0.35, -50), interp="CONSTANT")
        key(V["bis"], "rotation_euler", f, (0, 0, 0), interp="CONSTANT")

    def con(o, f, loc=None):
        if loc:
            key(o, "location", f, loc, interp="CONSTANT")
        vis(o, f, True)

    def pon(a, f, x, y, yaw=0.0, face=None, z=0.0):
        a.place(f, (x, y, z), yaw=yaw)
        if face:
            a.face(f, face)

    def brazo(a, i, f, rot, dur=0):
        sh = a.shoulders[i]
        if dur:
            key(sh, "rotation_euler", f)
        key(sh, "rotation_euler", f + dur, rot, interp="BEZIER" if dur else "CONSTANT")

    def pose(a, f, p):
        Q = {"reach": ((-1.45, 0, 0),) * 2, "out": ((0, 1.3, 0), (0, -1.3, 0)), "jarras": ((0.25, 0.55, 0), (0.25, -0.55, 0)), "duda": ((-0.5, 1.0, 0), (-0.5, -1.0, 0)),
             "ruego": ((-1.3, -0.25, 0), (-1.3, 0.25, 0)), "flor": ((0, 0.12, 0), (-1.3, 0, 0)), "carga": ((-1.15, 0, 0.4), (-1.15, 0, -0.4)), "vee": ((0, 2.3, 0), (0, -2.3, 0)),
             "yo": ((-0.7, -0.5, 0), (-0.7, 0.5, 0))}[p]
        brazo(a, 0, f, Q[0])
        brazo(a, 1, f, Q[1])

    def sienta(a, f, x, y, yaw, asiento=0.0, face=None):
        hip = (JCM.HIP if a in jcs else 0.84) * BASE[a][0]
        pon(a, f, x, y, yaw, face, z=asiento - hip + (0.1 if a in jcs else 0.2))
        for hp in a.hips:
            key(hp, "rotation_euler", f, (-1.5, 0, 0), interp="CONSTANT")

    def agita(a, f0, f1, idx=(0, 1), amp=0.6, base=-1.6, paso=4):
        f, s = f0, 1
        while f < f1:
            for i in idx:
                key(a.shoulders[i], "rotation_euler", f, (base + amp * s * (1 if i else -1), 0, 0))
            s = -s
            f += paso

    def salta(o, f0, f1, h=0.22, z=0.0, paso=9, fase=0):
        f = f0 + fase
        while f + paso <= f1:
            key(o, "location", f, z, index=2)
            key(o, "location", f + paso // 2, z + h, index=2)
            key(o, "location", f + paso, z, index=2)
            f += paso

    def brota(a, f0, f):
        b = BASE[a][0]
        key(a.root, "scale", f0, (0, 0, 0), interp="CONSTANT")
        for df, s in ((0, 0.25), (4, 1.16), (7, 0.95), (10, 1.0)):
            key(a.root, "scale", f + df, (b * (2 - s if s > 1 else s), b * (2 - s if s > 1 else s), b * s), interp="LINEAR")

    def puf(j, f, x, y, z=0.95):
        g = hum[j % 3]
        key(g, "location", f, (x, y, z), interp="CONSTANT")
        key(g, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        for df, s in ((0, 0.4), (3, 1.0), (7, 1.35), (11, 0.0)):
            key(g, "scale", f + df, (s, s, s), interp="LINEAR" if df < 11 else "CONSTANT")

    def cu(a, f0, f1, x, y, yaw, d=1.9, side=0.25, dz=0.0, lens=36, push=0.3, z=0.0, baja=0.14):
        hz = HZ[a] + z
        fx, fy, rx, ry = math.sin(yaw), -math.cos(yaw), math.cos(yaw), math.sin(yaw)
        p = lambda q: (x + fx * q + rx * side, y + fy * q + ry * side, hz + dz)
        cam.shot(f0, f1, p(d), (x, y, hz - baja), p(d - push), (x, y, hz - baja), lens0=lens)

    def pl(f0, f1, p0, t0, p1=None, t1=None, lens=30, lens1=None):
        cam.shot(f0, f1, p0, t0, p1, t1, lens0=lens, lens1=lens1)

    def mesa(f):
        key(K["mesa"], "location", f, (0.6, 0.1, 0), interp="CONSTANT")

    zj = 0.56 + 0.1 - JCM.HIP * EJ                 # altura de JC sentado en el sofá
    zm = 0.56 + 0.2 - 0.84 * 1.05

    limpiar(1)
    for f0, f1, name in SH:
        limpiar(f0)
        T = lambda s: f0 + round(s * 30)
        # -------------------------------- gancho y regla
        if name in ("hook", "hook2"):
            pon(jc, f0, 0, -1.0, 0.0, "wow" if name == "hook" else "worried")
            pose(jc, f0, "duda")
            for a, x, y, fc in ((uno, -0.98, -0.05, "smile"), (siete, 0.98, -0.05, "grin"), (doce, -1.75, 0.85, "happy"), (quince, 1.75, 0.85, "laugh"), (nuevo, 0.0, 0.8, "happy")):
                pon(a, f0, x, y, -0.12 * x, fc)
                salta(a.root, f0, f1, 0.12, paso=10, fase=int(abs(x) * 3))
            pose(uno, f0, "flor")
            con(fu, f0)
            pose(siete, f0, "flor")
            con(b7, f0)
            agita(quince, f0, f1, (0, 1), 0.3, -2.7)
            con(gH, f0)
            for k, e in enumerate(iH):
                salta(e, f0, f1, 0.13, paso=10, fase=(k * 3) % 8)
            if name == "hook":
                pl(f0, f1, (0, -4.7, 2.6), (0, 0.0, 1.3), (0, -4.1, 2.45), (0, -0.2, 1.35), lens=28)
            else:
                pl(f0, f1, (0.05, -4.0, 2.0), (0, -0.6, 1.45), (0, -3.2, 1.9), (0, -0.6, 1.5), lens=30)
        elif name in ("yavoy", "aparece", "sale", "celos", "yavoy2", "dijo", "primero", "feliz"):
            solo = name in ("yavoy", "celos", "yavoy2", "dijo", "feliz")
            x = SAL + (0.0 if solo else -0.72)
            sienta(jc, f0, x, 0.95, 0.0, 0.56, dict(yavoy="hum", aparece="hum", sale="grin", celos="sad", yavoy2="hum", dijo="hum", primero="hum", feliz="proud")[name])
            con(L_["puf"], f0, ((x - SAL), 0.05, 0))
            if name in ("yavoy", "aparece"):
                pose(jc, f0, "vee")
            if name in ("aparece", "primero"):
                ot, t = (nuevo, 0.86) if name == "aparece" else (uno, 0.32)
                jc.face(T(t + 0.1), "wow")
                jc.look(T(t), yaw=0.55, dur=5)
                pon(ot, f0, SAL + 0.72, 0.15, -0.12, "happy")
                brota(ot, f0, T(t))
                puf(0, T(t), SAL + 0.72, 0.3)
                ot.arms(T(t + 0.25), "up", dur=5)
                pl(f0, f1, (SAL + 0.0, -3.5, 1.6), (SAL + 0.02, 0.6, 1.12), (SAL + 0.02, -2.9, 1.55), (SAL + 0.04, 0.6, 1.2), lens=30)
            elif name == "sale":
                nuevo.move(f0, f1, (SAL + 0.72, 0.1, 0), (SAL + 0.35, -2.6, 0), gait="run")
                nuevo.face(f0, "determined")
                jc.look(f0, yaw=0.3, dur=5)
                pl(f0, f1, (SAL + 0.1, -4.6, 1.3), (SAL + 0.0, 0.4, 1.15), (SAL + 0.1, -4.9, 1.3), (SAL + 0.05, 0.2, 1.15), lens=30)
            elif name == "feliz":
                pose(jc, f0, "vee")
                for a, s, g in ((siete, -1, ab[0]), (quince, 1, ab[1])):
                    pon(a, f0, SAL + 0.98 * s, 0.35, -0.55 * s, "happy")
                    con(g, f0)
                    agita(a, f0, f1, (1,), 0.22, -1.45, 5)
                pl(f0, f1, (SAL, -4.0, 1.7), (SAL, 0.7, 1.2), (SAL, -3.4, 1.65), (SAL, 0.7, 1.25), lens=30)
            elif name == "dijo":
                brazo(jc, 1, f0, (-2.5, 0.0, -0.05))
                con(aj, f0)
                cu(jc, f0, f1, x, 0.95, 0.0, d=2.8, side=0.15, push=0.45, z=zj, lens=34, baja=0.2)
            elif name == "celos":
                jc.look(f0, yaw=-0.35, dur=5)
                cu(jc, f0, f1, x, 0.95, 0.0, d=2.1, side=0.25, push=0.35, z=zj)
            else:
                pose(jc, f0, "vee")
                cu(jc, f0, f1, x, 0.95, 0.0, d=3.0, side=0.15, push=0.5, z=zj, lens=33, baja=0.3)
        elif name == "uno1":
            uno.move(f0, f1, (0.1, 2.6, 0), (0.0, -0.9, 0))
            uno.face(f0, "smile")
            for q in (f0, f1 - 1):
                key(uno.shoulders[1], "rotation_euler", q, (-1.3, 0, 0), interp="CONSTANT")
            pose(uno, f0, "flor")
            con(fu, f0)
            pl(f0, f1, (0.45, -3.6, 1.2), (0.1, 1.6, 1.2), (0.35, -3.3, 1.45), (0.08, -0.9, 1.35), lens=30)
        elif name == "uno2":
            uno.move(f0, f1, (0.5, -0.6, 0), (0.55, -3.4, 0))
            pose(uno, f0, "flor")
            con(fu, f0)
            pon(jc, f0, -0.45, 0.9, PI + 0.1, "worried")
            jc.arms(f0, "rest", dur=1)
            brazo(jc, 0, f0 + 2, (-0.5, 1.0, 0), dur=6)
            brazo(jc, 1, f0 + 2, (-0.5, -1.0, 0), dur=6)
            pl(f0, f1, (0.05, 4.1, 1.9), (0.0, 0.0, 1.25), (0.05, 3.7, 1.9), (0.0, 0.0, 1.3), lens=30)
        # -------------------------------- los vecinos
        elif name in ("tio1", "tio2"):
            if name == "tio1":
                pon(tio, f0, 0, 0, 0.1, "hum")
                brazo(tio, 1, f0, (-1.5, 0.0, 0.3))
                for q in range(f0, f1, 12):
                    key(tio.shoulders[1], "rotation_euler", q, (-1.45, 0, -0.3))
                    key(tio.shoulders[1], "rotation_euler", q + 6, (-1.8, 0, -0.4))
                con(ro, f0)
                con(pes, f0, (0.1, -0.75, 0.4))
                pl(f0, f1, (0.3, -4.2, 1.5), (0.0, 0, 1.3), (0.2, -3.5, 1.55), (0.0, 0, 1.4), lens=30)
            else:
                pon(tio2, f0, 0.35, 0, 0.0, "grin")
                pose(tio2, f0, "vee")
                brazo(tio2, 0, f0, (0, 2.85, 0))
                brazo(tio2, 1, f0, (0, -2.85, 0))
                for q in range(f0, f1, 14):
                    key(pes, "location", q, (0.35, -0.02, 2.62))
                    key(pes, "location", q + 7, (0.35, -0.02, 2.74))
                con(pes, f0)
                pon(tio, f0, -0.85, 0.95, 0.3, "wow")
                con(ro, f0)
                brazo(tio, 1, f0, (-1.45, 0, 0.35))
                pl(f0, f1, (-0.1, -5.3, 1.0), (0.02, 0, 1.7), (-0.05, -4.8, 0.95), (0.05, 0, 1.75), lens=28)
        elif name == "papa1":
            con(K["balde"], f0)
            pon(papa, f0, COC - 0.3, 0.75, -0.3, "worried")
            pose(papa, f0, "jarras")
            papa.look(f0, pitch=-0.25, yaw=-0.3, dur=5)
            for k, d in enumerate(K["gotas"]):
                for r in range(2):
                    q = f0 + k * 8 + r * 24
                    if q + 9 >= f1:
                        continue
                    key(d, "location", q, (-1.0, 0.0, 3.2), interp="LINEAR")
                    key(d, "location", q + 9, (-1.0, 0.0, 0.45), interp="CONSTANT")
            pl(f0, f1, (COC - 0.7, -3.5, 1.4), (COC - 0.6, 0.2, 1.35), (COC - 0.7, -3.0, 1.45), (COC - 0.6, 0.2, 1.4), lens=29)
        elif name == "papa1b":
            for d in K["gotas"]:
                key(d, "location", f0, (-1.0, 0.0, 6.0), interp="CONSTANT")
            con(es, f0)
            pon(papa2, f0, COC - 0.2, 0.62, 0.15, "grin", z=0.62)
            brazo(papa2, 1, f0, (0.0, -2.75, 0))
            for q in range(f0, f1, 8):
                key(papa2.shoulders[1], "rotation_euler", q, (0, -2.6, 0))
                key(papa2.shoulders[1], "rotation_euler", q + 4, (0, -2.95, 0))
            con(ll2, f0)
            pl(f0, f1, (COC - 0.1, -3.9, 1.1), (COC - 0.1, 0.6, 1.75), (COC - 0.1, -3.4, 1.05), (COC - 0.1, 0.6, 1.85), lens=28)
        elif name == "papa2":
            sienta(papa, f0, SAL, 0.95, 0.0, 0.56, "laugh")
            con(con_, f0)
            con(pal, f0)
            brazo(papa, 1, f0, (-1.35, 0, 0))
            brazo(papa, 0, f0, (-0.9, 0, -0.3))
            pl(f0, f1, (SAL + 0.3, -3.2, 1.6), (SAL, 0.8, 1.2), (SAL + 0.15, -2.6, 1.6), (SAL, 0.8, 1.3), lens=30)
        elif name in ("plom1", "plom2", "plom3"):
            pon(plo, f0, 0, -0.4, 0.0, "smile" if name != "plom3" else "sheepish")
            con(llp, f0)
            brazo(plo, 1, f0, (-1.45, 0, -0.3))
            if name == "plom1":
                cu(plo, f0, f1, 0, -0.4, 0.0, d=3.0, side=0.15, push=0.3, lens=32, baja=0.35)
            else:
                con(gL, f0)
                for k, e in enumerate(iL):
                    salta(e, f0, f1, 0.14, paso=8, fase=(k * 5) % 8)
                if name == "plom2":
                    pl(f0, f1, (0, -3.8, 2.3), (0, 0, 1.6), (0, -5.8, 4.4), (0, 1.6, 1.0), lens=28)
                else:
                    plo.look(T(0.05), pitch=0.3, yaw=-0.2, dur=5)
                    brazo(plo, 0, f0, (-1.3, 0, -0.5))
                    cu(plo, f0, f1, 0, -0.4, 0.0, d=2.6, side=0.2, push=0.4, lens=32, baja=0.25)
        elif name == "mama1":
            pon(mama, f0, 0, 0, 0.0, "determined")
            pose(mama, f0, "jarras")
            pl(f0, f1, (0.35, -3.6, 0.9), (0, 0, 1.45), (0.0, -2.9, 1.0), (0, 0, 1.6), lens=30)
        elif name == "mama2":
            mama.move(f0, f1, (COC - 0.6, 1.7, 0), (COC + 0.3, -1.9, 0), gait="run")
            mama.face(f0, "determined")
            for q in range(f0, f1 + 1, 5):
                for i in (0, 1):
                    key(mama.shoulders[i], "rotation_euler", q, (-1.15, 0, 0))
            con(om, f0)
            pl(f0, f1, (COC + 0.2, -4.7, 1.2), (COC - 0.3, 0.6, 1.4), (COC + 0.2, -5.0, 1.2), (COC + 0.1, -1.0, 1.4), lens=30)
        # -------------------------------- la vida perfecta
        elif name == "siete":
            siete.move(f0, f1, (-1.1, 1.6, 0), (0.1, -0.7, 0))
            siete.face(f0, "determined")
            con(b7, f0)
            for q in range(f0, f1 + 1, 6):
                key(siete.shoulders[1], "rotation_euler", q, (-0.45, 0, 0))
            pl(f0, f1, (0.4, -3.8, 1.1), (-0.5, 0.8, 1.15), (0.4, -3.5, 1.2), (0.0, -0.5, 1.25), lens=30)
        elif name in ("doce", "doce2"):
            mesa(f0)
            con(lib, f0)
            con(lap, f0)
            pon(doce, f0, COC + 0.6, 0.92, 0.0, "determined" if name == "doce" else "hum")
            doce.look(f0, pitch=0.25, dur=2)
            f, s = f0, 1
            while f < f1:
                key(doce.shoulders[1], "rotation_euler", f, (-1.15, 0, -0.3 + 0.1 * s), interp="LINEAR")
                s, f = -s, f + 3
            brazo(doce, 0, f0, (-1.1, 0, 0.35))
            if name == "doce":
                pl(f0, f1, (COC + 0.75, -2.5, 1.75), (COC + 0.6, 0.6, 1.2), (COC + 0.65, -2.0, 1.75), (COC + 0.6, 0.6, 1.25), lens=30)
            else:
                pon(jc, f0, COC - 0.62, 0.75, 0.25, "grin")
                brazo(jc, 1, f0, (-1.1, -0.75, 0))
                jc.look(T(0.7), yaw=-0.25, dur=6)
                pl(f0, f1, (COC + 0.1, -3.6, 1.65), (COC + 0.05, 0.6, 1.2), (COC + 0.1, -3.0, 1.65), (COC + 0.05, 0.6, 1.25), lens=30)
        elif name == "quince":
            con(ti, f0)
            con(esp, f0)
            pon(quince, f0, 0, 0.05, 0.1, "laugh", z=-0.15)
            pose(quince, f0, "vee")
            agita(quince, f0, f1, (0, 1), 0.25, -2.6, 6)
            pl(f0, f1, (0.3, -3.6, 1.7), (0, 0, 1.15), (0.1, -3.0, 1.6), (0, 0, 1.25), lens=30)
        # -------------------------------- los prefieren
        elif name == "nota":
            pon(doce, f0, COC - 0.4, 0.4, 0.0, "happy")
            for i, s in ((0, 1), (1, -1)):
                brazo(doce, i, f0, (-1.5, 0, 0.0))
            con(h12, f0, (COC - 0.4, -0.28, 0.98))
            pon(jc, f0, COC + 0.62, 1.2, -0.35, "worried")
            jc.look(f0, yaw=-0.3, dur=5)
            pl(f0, f1, (COC + 0.1, -3.3, 1.5), (COC + 0.0, 0.4, 1.2), (COC + 0.0, -2.7, 1.5), (COC - 0.05, 0.4, 1.25), lens=30)
        elif name == "nevera":
            con(hN, f0)
            pon(mama, f0, COC - 1.22, 1.5, -0.3, "happy")
            brazo(mama, 0, f0, (0.12, 0, 0))
            mama.look(f0, yaw=-0.35, dur=5)
            pl(f0, f1, (COC - 1.85, -2.2, 1.7), (COC - 1.9, 1.7, 1.5), (COC - 1.9, -1.7, 1.65), (COC - 1.9, 1.7, 1.5), lens=29)
        elif name in ("abraza", "rico"):
            con(esp, f0)
            pon(quince, f0, -0.46, -0.3, 0.25, "smile" if name == "abraza" else "laugh")
            pon(mama, f0, 0.42, 0.16, -0.75, "happy")
            brazo(mama, 0, f0, (-0.85, 0, 0.1))
            brazo(mama, 1, f0, (-0.95, 0, -0.35))
            for a in (mama, quince):
                for q in range(f0, f1 + 9, 10):
                    key(a.root, "rotation_euler", q, 0.05 * (1 if ((q - f0) // 10) % 2 else -1), index=1)
            if name == "abraza":
                pl(f0, f1, (0.3, -4.2, 1.6), (0, 0, 1.45), (0.15, -3.5, 1.65), (0, 0, 1.5), lens=30)
            else:
                pl(f0, f1, (0.45, -2.9, 1.9), (0, 0, 1.7), (0.3, -2.5, 1.9), (0, 0, 1.75), lens=31)
        elif name == "comer":
            pon(mama, f0, -0.15, 0.6, 0.0, "shout")
            brazo(mama, 1, f0, (0, -2.85, 0))
            con(cuch, f0)
            pl(f0, f1, (0.15, -3.9, 1.6), (0.05, 0.6, 1.95), (0.1, -3.3, 1.65), (0.05, 0.6, 1.95), lens=30)
        elif name == "nuevo":
            sienta(jc, f0, SAL - 0.75, 0.95, 0.0, 0.56, "hum")
            t = AT["n12"] - 0.05 - J["shots"][[s[2] for s in J["shots"]].index("nuevo")][0]
            pon(nuevo, f0, SAL + 0.35, -0.2, -0.05, "wow")
            brota(nuevo, f0, T(t))
            puf(0, T(t), SAL + 0.35, 0.0)
            nuevo.face(T(t + 0.45), "grin")
            jc.face(T(t + 0.1), "sheepish")
            pl(f0, f1, (SAL + 0.15, -3.3, 1.75), (SAL + 0.12, 0, 1.4), (SAL + 0.2, -2.7, 1.75), (SAL + 0.18, 0, 1.5), lens=30)
        elif name in ("mesa1", "mesa2", "real", "duele", "verdad1", "verdad2"):
            con(mes, f0)
            con(gM, f0)
            if name in ("mesa1", "mesa2"):
                for k, e in enumerate(iM):
                    salta(e, f0, f1, 0.08, paso=8, fase=(k * 3) % 8)
            if name == "mesa1":
                pl(f0, f1, (-1.3, -4.4, 3.0), (-0.6, 1.3, 1.0), (1.0, -4.4, 2.9), (0.5, 1.3, 1.0), lens=27)
            elif name in ("mesa2", "real"):
                pon(jc, f0, 0, -1.15, 0.0, "sad" if name == "mesa2" else "shout")
                if name == "mesa2":
                    con(pvac, f0)
                    pose(jc, f0, "carga")
                    pl(f0, f1, (0.1, -4.6, 2.1), (0, 0, 1.15), (0.05, -4.0, 2.05), (0, 0, 1.2), lens=30)
                else:
                    agita(jc, f0, f1, (0, 1), 0.5, -1.5, 5)
                    salta(jc.root, f0, f1, 0.14)
                    pl(f0, f1, (0.25, -3.9, 1.75), (0, -0.9, 1.3), (0.15, -3.3, 1.75), (0, -0.9, 1.4), lens=30)
            elif name == "duele":
                pon(jc, f0, 0, -1.15, 0.0, "sad")
                key(jc.neck, "rotation_euler", f0, (0.0, 0, 0))
                key(jc.neck, "rotation_euler", T(0.5), (0.2, -0.08, 0))
                cu(jc, f0, f1, 0, -1.15, 0.0, d=2.0, side=0.1, push=0.25)
            else:
                pon(mama, f0, 0.0, -1.3, 0.0, "worried" if name == "verdad1" else "sad")
                brazo(mama, 0, f0, (-0.55, 0.1, 0))
                mama.look(f0, pitch=0.14, dur=4)
                if name == "verdad1":
                    cu(mama, f0, f1, 0.0, -1.3, 0.0, d=2.7, side=-0.25, push=0.35, baja=0.22, lens=33)
                else:
                    cu(mama, f0, f1, 0.0, -1.3, 0.0, d=2.1, side=0.15, push=0.35, baja=0.18, lens=35)
        # -------------------------------- el domingo
        elif name == "flor":
            con(mata, f0)
            pon(uno, f0, 0.35, -0.05, 0.1, "smile")
            uno.look(f0, pitch=0.35, dur=2)
            brazo(uno, 1, f0, (-0.75, 0, 0))
            brazo(uno, 1, T(0.85), (-1.45, 0, 0), dur=7)
            uno.look(T(1.0), pitch=0.0, dur=6)
            con(fu, T(0.85))
            pl(f0, f1, (0.6, -3.6, 1.2), (0.4, 0, 1.0), (0.55, -3.1, 1.3), (0.4, 0, 1.15), lens=30)
        elif name == "sigue1":
            uno.move(f0, f1, (0.55, 0.6, 0), (0.6, -1.4, 0))
            uno.face(f0, "smile")
            pose(uno, f0, "flor")
            con(fu, f0)
            jc.move(f0, f1, (-0.55, 3.0, 0), (-0.5, 1.2, 0))
            jc.face(f0, "determined")
            con(arb, f0)
            key(arb, "location", f0, (-0.55, 2.45, 0.25), interp="LINEAR")
            key(arb, "location", f1 - 1, (-0.5, 0.65, 0.25), interp="CONSTANT")
            pl(f0, f1, (0.1, -4.6, 1.5), (0.0, 0.8, 1.2), (0.1, -4.8, 1.5), (0.0, 0.4, 1.2), lens=30)
        elif name == "sigue2":
            pon(jc, f0, 0, 0, 0.0, "worried")
            con(arb, f0, (0, -0.62, 0.42))
            jc.look(f0, yaw=0.35, dur=6)
            jc.look(T(0.6), yaw=-0.3, dur=6)
            cu(jc, f0, f1, 0, 0, 0.0, d=2.7, side=0.1, push=0.45, baja=0.25, lens=33)
        elif name == "cruza":
            uno.move(f0, f1, (FAC - 0.2, -3.0, 0), (FAC + 0.1, -1.0, 0))
            pose(uno, f0, "flor")
            con(fu, f0)
            jc.move(f0, f1, (FAC - 0.3, -4.8, 0), (FAC - 0.25, -3.5, 0))
            pl(f0, f1, (FAC + 0.9, -8.6, 2.2), (FAC - 0.1, -1.6, 1.4), (FAC + 0.8, -7.6, 2.2), (FAC - 0.05, -0.8, 1.45), lens=30)
        elif name == "toca":
            pon(uno, f0, FAC + 0.1, 0.95, PI, "smile")
            pose(uno, f0, "flor")
            con(fu, f0)
            for q in range(3):
                key(uno.shoulders[0], "rotation_euler", T(0.1 + 0.22 * q), (-1.15, 0, 0))
                key(uno.shoulders[0], "rotation_euler", T(0.21 + 0.22 * q), (-1.55, 0, 0))
            pl(f0, f1, (FAC - 1.9, -1.7, 1.6), (FAC + 0.1, 1.2, 1.35), (FAC - 1.7, -1.4, 1.6), (FAC + 0.1, 1.2, 1.4), lens=30)
        elif name in ("abre", "puntual"):
            pon(abu, f0, FAC + 0.0, 2.55, 0.0, "happy" if name == "abre" else "laugh")
            if name == "abre":
                key(V["bis"], "rotation_euler", f0, (0, 0, 0), interp="BEZIER")
                key(V["bis"], "rotation_euler", T(0.5), (0, 0, 1.75), interp="CONSTANT")
                pon(uno, f0, FAC - 0.5, 0.6, PI + 0.1, "smile")
                pose(uno, f0, "flor")
                con(fu, f0)
                pl(f0, f1, (FAC + 0.35, -3.0, 1.9), (FAC - 0.3, 1.9, 1.35), (FAC + 0.4, -2.6, 1.85), (FAC - 0.28, 1.9, 1.4), lens=30)
            else:
                key(V["bis"], "rotation_euler", f0, (0, 0, 1.75), interp="CONSTANT")
                abu.arms(f0, "out", dur=7)
                cu(abu, f0, f1, FAC, 2.55, 0.0, d=2.5, side=0.05, push=0.4, baja=0.18, lens=34)
        elif name == "flores1":
            pl(f0, f1, (ABU - 1.9, 0.3, 2.3), (ABU - 1.5, 2.6, 2.2), (ABU + 1.0, 0.1, 1.5), (ABU + 1.0, 2.6, 1.45), lens=29)
        elif name == "flores2":
            key(B["mesa"], "location", f0, (0.3, 0.1, -50), interp="CONSTANT")
            pon(jc, f0, ABU - 0.9, 1.0, 0.15, "wow")
            jc.look(f0, yaw=-0.4, pitch=-0.2, dur=5)
            jc.look(T(0.5), yaw=0.35, pitch=-0.1, dur=8)
            pl(f0, f1, (ABU - 0.6, -1.9, 1.75), (ABU - 0.85, 1.4, 1.55), (ABU - 0.7, -1.5, 1.7), (ABU - 0.85, 1.4, 1.55), lens=29)
        elif name == "dos":
            pon(abu, f0, ABU + 0.95, 0.75, -0.5, "smile")
            pon(uno, f0, ABU - 0.5, 0.8, 0.45, "smile")
            pose(uno, f0, "flor")
            con(fu, f0)
            pl(f0, f1, (ABU + 0.3, -3.6, 2.3), (ABU + 0.25, 0.4, 1.0), (ABU + 0.28, -2.9, 2.1), (ABU + 0.25, 0.4, 1.05), lens=30)
        elif name == "hace":
            pon(abu, f0, ABU + 0.3, 1.15, 0.05, "happy")
            brazo(abu, 1, f0, (-2.35, 0.0, -0.12))
            con(aa, f0)
            abu.look(T(1.0), yaw=0.2, pitch=0.05, dur=9)
            abu.face(T(1.3), "smile")
            pl(f0, f1, (ABU + 0.0, -2.6, 1.7), (ABU + 0.3, 1.0, 1.4), (ABU + 0.1, -1.8, 1.7), (ABU + 0.3, 1.0, 1.5), lens=31)
        elif name == "vio":
            pon(uno, f0, ABU - 0.3, 0.6, 0.1, "smile")
            pose(uno, f0, "flor")
            con(fu, f0)
            key(B["mesa"], "location", f0, (0.3, 0.1, -50), interp="CONSTANT")
            uno.face(T(0.25), "wow")
            uno.look(T(0.15), yaw=-0.45, dur=5)
            cu(uno, f0, f1, ABU - 0.3, 0.6, 0.1, d=2.6, side=0.1, push=0.35, lens=33, baja=0.2)
        elif name in ("daflor", "desap"):
            key(B["mesa"], "location", f0, (0.3, 0.1, -50), interp="CONSTANT")
            xj, xu = ABU - 0.68, ABU + 0.68
            pon(jc, f0, xj, 0.5, 0.95, "worried")
            pon(uno, f0, xu, 0.5, -0.95, "smile")
            if name == "daflor":
                brazo(uno, 1, f0, (-0.8, 0, 0))
                con(fu, f0)
                brazo(jc, 1, f0, (-0.2, 0, 0))
                brazo(jc, 1, T(0.3), (-1.0, 0, 0), dur=8)
                pl(f0, f1, (ABU, -3.2, 1.6), (ABU, 0.4, 1.3), (ABU, -2.9, 1.6), (ABU, 0.4, 1.3), lens=30)
            else:
                brazo(jc, 1, f0, (-0.85, 0, 0))
                con(fj, f0)
                t = T(0.32)
                b = BASE[uno][0]
                key(uno.root, "scale", t, (b, b, b), interp="LINEAR")
                key(uno.root, "scale", t + 5, (0, 0, 0), interp="CONSTANT")
                puf(0, t, xu, 0.35)
                jc.face(t + 3, "wow")
                pl(f0, f1, (ABU, -2.9, 1.6), (ABU, 0.4, 1.3), (ABU - 0.1, -2.6, 1.6), (ABU - 0.1, 0.4, 1.3), lens=30)
        elif name in ("espera", "claro1"):
            pon(abu, f0, ABU + 0.3, 1.2, 0.0, "happy" if name == "espera" else "laugh")
            brazo(abu, 0, f0, (-0.7, 0, 0.35))
            brazo(abu, 1, f0, (-0.7, 0, -0.35))
            key(B["mesa"], "location", f0, (0.3, 0.1, -50), interp="CONSTANT")
            cu(abu, f0, f1, ABU + 0.3, 1.2, 0.0, d=2.5 if name == "espera" else 2.2, side=0.15, push=0.55, baja=0.16, lens=35)
        elif name == "sabias":
            pon(jc, f0, ABU - 0.5, 0.9, 0.1, "wow")
            pose(jc, f0, "flor")
            con(fj, f0)
            key(B["mesa"], "location", f0, (0.3, 0.1, -50), interp="CONSTANT")
            cu(jc, f0, f1, ABU - 0.5, 0.9, 0.1, d=2.4, side=0.15, push=0.35, lens=34, baja=0.2)
        elif name == "claro2":
            key(B["mesa"], "location", f0, (0.3, 0.1, -50), interp="CONSTANT")
            pon(abu, f0, ABU + 0.55, 0.7, -0.3, "laugh")
            pon(jc, f0, ABU - 0.6, 0.6, 0.3, "sheepish")
            brazo(jc, 1, f0, (-0.75, 0, 0))
            con(fj, f0)
            brazo(abu, 0, f0, (-0.5, 0.1, 0))
            pl(f0, f1, (ABU, -3.6, 1.65), (ABU, 0.5, 1.3), (ABU, -3.0, 1.65), (ABU, 0.5, 1.35), lens=30)
        elif name == "platos":
            key(B["mesa"], "location", f0, (0.3, 0.1, -50), interp="CONSTANT")
            key(B["freg"], "location", f0, (0, -0.35, 0), interp="CONSTANT")
            pon(jc, f0, ABU - 0.42, 0.45, 0.05, "happy")
            con(pla, f0)
            brazo(jc, 0, f0, (-1.35, 0, 0))
            f, s = f0, 1
            while f < f1:
                key(jc.shoulders[1], "rotation_euler", f, (-1.35, 0, -0.35 + 0.18 * s))
                s, f = -s, f + 4
            pon(abu, f0, ABU + 0.72, 0.55, -0.2, "laugh")
            pl(f0, f1, (ABU + 0.1, -3.5, 1.9), (ABU + 0.1, 0.3, 1.2), (ABU + 0.1, -3.1, 1.85), (ABU + 0.1, 0.3, 1.25), lens=30)
        elif name == "van1":
            con(gF, f0)
            pon(jc, f0, 0.1, -0.7, 0.0, "determined")
            con(esc, f0)
            f, s = f0, 1
            while f < f1:
                key(jc.shoulders[1], "rotation_euler", f, (-0.9, 0, 0.35 * s))
                key(jc.shoulders[0], "rotation_euler", f, (-0.8, 0, 0.3 * s))
                s, f = -s, f + 6
            orden = [4, 1, 7, 2, 6, 0, 8, 3]
            for e in iF:
                vis(e, f0, True)
            for k, i in enumerate(orden):
                q = T(0.12 + 0.15 * k)
                e = iF[i]
                puf(k, q, e.location.x, e.location.y - 0.35)
                vis(e, q + 2, False)
            pl(f0, f1, (0, -4.6, 2.2), (0, 0.6, 1.15), (0, -4.2, 2.1), (0, 0.6, 1.2), lens=29)
        elif name == "van2":
            pon(siete, f0, 0.68, 0, -0.45, "happy")
            pon(jc, f0, -0.68, 0, 0.45, "determined")
            con(b7, f0)
            brazo(siete, 1, f0, (-0.9, 0, 0))
            vis(b7, T(0.3), False)
            con(bj, T(0.3))
            brazo(jc, 1, f0, (-1.0, 0, 0))
            siete.arms(T(0.35), "up", dur=5)
            t = T(0.78)
            b = BASE[siete][0]
            key(siete.root, "scale", t, (b, b, b), interp="LINEAR")
            key(siete.root, "scale", t + 5, (0, 0, 0), interp="CONSTANT")
            puf(0, t, 0.68, -0.15)
            jc.face(T(0.85), "smile")
            pl(f0, f1, (0.05, -3.9, 1.6), (0, 0, 1.2), (0.0, -3.4, 1.6), (0, 0, 1.25), lens=30)
        # -------------------------------- esta vez cocina JC
        elif name in ("cocino", "ven"):
            mesa(f0)
            pon(jc, f0, COC + 0.6, 0.95, 0.0, "hum" if name == "cocino" else "happy")
            con(che, f0)
            con(oj, f0, (COC + 0.6, 0.0, 0.94))
            if name == "cocino":
                f = f0
                while f < f1:
                    u = (f - f0) / 30 * 7
                    key(jc.shoulders[1], "rotation_euler", f, (-1.25 + 0.1 * math.sin(u), 0, -0.4 + 0.15 * math.cos(u)), interp="LINEAR")
                    f += 3
                pl(f0, f1, (COC + 0.8, -3.0, 1.9), (COC + 0.6, 0.6, 1.3), (COC + 0.7, -2.5, 1.85), (COC + 0.6, 0.6, 1.35), lens=30)
            else:
                jc.arms(f0, "up", dur=5)
                pl(f0, f1, (COC + 0.45, -2.4, 1.6), (COC + 0.6, 0.7, 1.5), (COC + 0.5, -1.9, 1.6), (COC + 0.6, 0.7, 1.55), lens=30)
        elif name in ("voy", "sentada"):
            sienta(mama, f0, SAL, 0.95, 0.0, 0.56, "hum" if name == "voy" else "smile")
            con(L_["puf"], f0, (0, 0.0, 0))
            brazo(mama, 0, f0, (0, 1.25, 0))
            brazo(mama, 1, f0, (0, -1.25, 0))
            if name == "sentada":
                mama.face(T(0.7), "hum")
                key(mama.neck, "rotation_euler", T(0.6), (0, 0, 0))
                key(mama.neck, "rotation_euler", T(1.3), (-0.12, 0.1, 0))
                pl(f0, f1, (SAL + 0.25, -3.3, 1.6), (SAL, 0.8, 1.3), (SAL + 0.1, -2.5, 1.65), (SAL, 0.8, 1.45), lens=30)
            else:
                pl(f0, f1, (SAL - 0.2, -3.0, 1.5), (SAL, 0.8, 1.3), (SAL - 0.1, -2.6, 1.55), (SAL, 0.8, 1.38), lens=30)
        elif name == "dosm":
            mesa(f0)
            con(servida, f0)
            pon(jc, f0, COC + 0.0, 0.98, 0.15, "happy")
            con(che, f0)
            pon(mama2, f0, COC + 1.12, 1.0, -0.2, "happy")
            brota(mama2, f0, T(0.27))
            puf(0, T(0.27), COC + 1.12, 0.8, 1.2)
            jc.look(T(0.3), yaw=0.5, dur=5)
            jc.face(T(0.35), "wow")
            jc.face(T(1.1), "laugh")
            mama2.arms(T(0.5), "out", dur=6)
            pl(f0, f1, (COC + 0.55, -3.7, 1.9), (COC + 0.55, 0.7, 1.4), (COC + 0.55, -3.0, 1.85), (COC + 0.55, 0.7, 1.45), lens=30)
        elif name == "papa40":
            pon(papa, f0, 0, -0.6, 0.0, "sheepish")
            pose(papa, f0, "duda")
            con(gP, f0)
            for k, e in enumerate(iP):
                salta(e, f0, f1, 0.13, paso=10, fase=(k * 3) % 8)
            pl(f0, f1, (0, -4.2, 2.2), (0, 0, 1.7), (0, -5.4, 3.5), (0, 0.8, 1.4), lens=28)
        else:
            raise ValueError("plano sin escena: " + name)

    # la última clave de cada plano se queda quieta (sin esto, el gesto se va cayendo hacia el plano siguiente)
    ini = [q for q, _, _ in SH] + [END + 1]
    quietos = [x for a in avs for x in (a.root, a.neck, *a.shoulders, *a.hips)] + props + [pes, arb, lap]
    for o in quietos:
        for fc in FC(o):
            kps = fc.keyframe_points
            xs = [kp.co.x for kp in kps]
            j = 0
            for q in ini:
                while j < len(xs) and xs[j] < q - 0.5:
                    j += 1
                if j:
                    kps[j - 1].interpolation = "CONSTANT"
            fc.update()
    # -------------------------------------------------- plantillas: gestos en bucle
    for k, a in plant.items():
        a.place(1, (0, 0, 0), yaw=0.0)
        a.face(1, dict(A="laugh", B="smile", P="grin", L="smile")[k])
        if k in "AP":
            f, s = 1, 1
            while f < END:
                for i, sg in ((0, 1), (1, -1)):
                    key(a.shoulders[i], "rotation_euler", f, (-0.2, sg * ((0.55 if k == "P" else 2.3) + 0.28 * s * (1 if i else -1)), 0))
                s, f = -s, f + 6
        elif k == "L":
            brazo(a, 1, 1, (-1.3, 0, 0))
    # -------------------------------------------------- vida, gestos y boca
    for a in avs + tuple(plant.values()):
        vida(a, 0.55, f_end=END)
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    who = {"jc": jc, "mama": mama, "abuela": abu}
    for l in tl["lines"]:
        if l["speaker"] in who:
            who[l["speaker"]].talk(l["f0"] + 1, l["f1"] + 1, expr_after=None)
    for a in avs + tuple(plant.values()):
        a.blinks(1, END)
    RB.bake_all(END)
    # lo que no sale en un plano no se calcula en ese plano
    from isla_ligero import ocultar_por_plano, ocultar_escenarios, una_lampara
    ocultar_por_plano(SH, avs, props)
    for n in ("coc_luz", "sal_luz", "abu_luz"):
        una_lampara(n)
    ocultar_escenarios(SH, cam)
    # cada plantilla pasa a su colección (fuera de la escena) y las multitudes la repiten
    cols = {}
    for k, a in plant.items():
        c = bpy.data.collections.new("multitud_" + k)
        for o in [a.root] + list(a.root.children_recursive):
            for u in list(o.users_collection):
                u.objects.unlink(o)
            c.objects.link(o)
        cols[k] = c
    for e, t in insts:
        e.instance_type = "COLLECTION"
        e.instance_collection = cols[t]
    return END
