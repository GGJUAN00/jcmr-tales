"""En este pueblo, la nota que sacas es la edad con la que despiertas.
Sets (cada 60 m): PATIO 0, COCINA 60, CUARTO DE JC 120, SALÓN 180, ESCALERA 240, RECREO 300, CUARTO DE LA ABUELA 360, BUS 420."""
import json, math, os, random
import bpy
from isla_casa import *  # noqa
import isla_abuelos as AO
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
AUL, ESC, REC, ABU, BUS = 180, 240, 300, 360, 420
RY, BY = 3.0, 11.0
CANAS = "#f1f1ee"

O = R2.OUTFITS
O["nina"] = dict(O["abuela"], hair=("recogido", "#6b3f22"), extras=[lambda a: M._topbun(a, "#6b3f22"), M._round_glasses, AA._keys_necklace])
O["martin2"] = dict(O["martin"], pants=("shorts", "#ffffff"), shoe="#c98b5a", sole="#c98b5a", extras=[AO._pacifier])
O["aplicado"] = dict(skin="#e8b07a", shirt=("uniform", "#f4f4f4", "#ffffff", "#1d3a8a"), sleeve=("plain", "#f4f4f4"), pants=("formal", "#1d3a8a"), shoe="#2b2b2b",
                     hair=("messy", CANAS), extras=[lambda a: M._round_glasses(a, "#2b2b2b"), lambda a: _barbon(a)])
O["papa4"] = dict(O["papa_jc"], extras=[bigotito, lambda a: _babero(a)])


def _barbon(av):
    m = P(CANAS, 0.9)
    for k in range(18):
        t = k / 17 * 2 - 1
        for r in range(3):
            sphere(av.name + "_bb", 0.075 - 0.01 * r, (0.24 * t * (1 - 0.22 * r), -0.33 - 0.015 * r, -0.22 - 0.1 * r + 0.04 * abs(t)), m, av.head, seg=10)
    for s in (-1, 1):
        sphere(av.name + "_bg", 0.07, (0.075 * s, -0.36, -0.085), m, av.head, scale=(1.35, 0.6, 0.5), seg=12)


def _babero(av):
    cyl(av.name + "_bab", 0.27, 0.03, (0, -0.24, 0.2), P("#ff8fb8", 0.7), av.torso, rot=(PI / 2, 0, 0), verts=28)
    C.text(av.name + "_bab_t", "PAPÁ", (0, -0.262, 0.16), 0.15, "#ffffff", av.torso, depth=0.004)


def envejece(jc):
    """El mismo JC con 67 años: pelo, cejas y bigote blancos, barba, y bastón."""
    w = P(CANAS, 0.92)
    for o in jc.head.children_recursive:
        if o.type == "MESH" and any(n in o.name for n in ("_pelo", "_pelitos", "_bigote", "_barb", "_ceja", "_patilla", "_mosca", "_perilla")) or (o.type == "MESH" and o.material_slots and o.material_slots[0].material and "jc_pelo" in o.material_slots[0].material.name):
            for s in o.material_slots:
                s.material = w
    neg = lambda z: JCM._lin("#f1f1ee")
    rr = random.Random(4)
    for capa, (alto, largo, sale, n) in enumerate(((0.0, 0.135, 0.0, 25), (-0.022, 0.105, 0.012, 22), (-0.05, 0.075, 0.022, 17))):
        for k in range(n):
            t = (k / (n - 1) * 2 - 1) * (1 - 0.1 * capa)
            x0 = 0.262 * t
            z0 = JCM.MZ - 0.062 + alto + 0.15 * abs(t) ** 2.2
            lg = largo * (1 - 0.35 * abs(t)) * rr.uniform(0.9, 1.1)
            q = np.linspace(0, 1, 5)
            x = x0 * (1 - 0.16 * q) + rr.uniform(-0.006, 0.006) * q
            z = z0 - lg * q
            y = JCM._front(x0 * np.ones(5), np.maximum(z, -0.285)) - 0.004 - sale - 0.016 * np.sin(q * 2.6)
            JCM._tube(jc.name + "_barba", np.stack([x, y, z], -1), [(0.008, 0.006), (0.019, 0.013), (0.021, 0.015), (0.015, 0.011), (0.003, 0.003)], w, jc.head, neg, m=10)
    g = empty(jc.name + "_baston", (0, -0.02, -0.08), jc.hands[0])
    g["s0"] = 1.0
    cyl("bas_p", 0.028, 0.72, (0, 0, -0.36), LK.wood("#7a4b2a", "#4a2814", 2.0), g)
    torus("bas_m", 0.075, 0.026, (0.075, 0, 0.0), "#7a4b2a", g, rot=(PI / 2, 0, 0))
    return g


import numpy as np  # noqa: E402


def cuarto(nm, x, size, wall, piso, zoc, luz=58):
    g = C.room(nm, (x, 0, 0), size, wall=wall, floor=piso, wainscot=zoc)
    C.area_light(nm + "_luz", (x, -3.2, 3.2), 4.0, luz, "#fff2dc", rot=(0.95, 0, 0))
    return g


def set_salon():
    g = cuarto("aul", AUL, (8.4, 7, 3.4), "#ffe08a", LK.wood("#d9a05a", "#b0763a", 2.0), "#2ec4b6")
    box("piz_m", (4.6, 0.1, 1.75), (0, 3.36, 2.1), LK.wood("#8a5a33", "#5e3b20", 2.0), g, bevel=0.02)
    box("piz", (4.3, 0.06, 1.5), (0, 3.3, 2.1), P("#1f7a5a", 0.8), g)
    C.text("piz_t", "HOY: EXAMEN", (0, 3.25, 2.3), 0.42, "#ffffff", g, emit=0.3)
    C.text("piz_u", "tu nota = tu edad", (0, 3.25, 1.75), 0.3, "#ffd23f", g, emit=0.3)
    cols = ("#ff5d5d", "#3d8bff", "#9b5de5", "#ff9f43", "#2eae5a")
    for k, (x, y) in enumerate(((-2.0, 0.2), (0, 0.2), (2.0, 0.2), (-2.6, 1.9), (-0.95, 1.9), (0.95, 1.9), (2.6, 1.9))):
        box("pup", (1.05, 0.55, 0.06), (x, y, 0.74), LK.wood("#f0c68c", "#d9a05a", 3.0), g, bevel=0.015)
        for s in (-1, 1):
            box("pup_p", (0.05, 0.45, 0.72), (x + 0.46 * s, y, 0.36), "#5b6b7a", g)
        box("sil", (0.6, 0.5, 0.07), (x, y + 0.62, 0.42), P(cols[k % 5], 0.5), g, bevel=0.02)
        box("sil_r", (0.6, 0.06, 0.5), (x, y + 0.88, 0.75), P(cols[k % 5], 0.5), g, bevel=0.02)


def set_escalera():
    g = cuarto("esc", ESC, (9, 6, 3.9), "#8fd6ff", LK.checker("#3fae9f", "#66c9b8", 6.0, 0.8), "#ff7b1c")
    box("esc_p2", (9, 7, 0.1), (0, -6.45, -0.05), LK.checker("#3fae9f", "#66c9b8", 6.0, 0.8), g)
    for k in range(9):
        h = 0.19 * (k + 1)
        box("pel", (0.42 if k < 8 else 1.7, 1.8, h), (-1.55 + 0.42 * k + (0.64 if k == 8 else 0), 0.9, h / 2), LK.wood("#f0c68c", "#c98645", 2.0), g, bevel=0.015)
        cyl("bar", 0.03, 0.85, (-1.55 + 0.42 * k, 1.75, h + 0.42), "#ffffff", g)
    cyl("pas", 0.045, 3.75, (0.1, 1.75, 1.82), P("#e8322e", 0.4), g, rot=(0, PI / 2 - 0.4251, 0))
    for k in range(3):
        box("afi", (0.9, 0.04, 1.1), (-3.2 + 2.6 * k, 2.86, 2.5), P(("#ffd23f", "#9b5de5", "#2eae5a")[k], 0.6), g, bevel=0.02)


def set_abuela():
    g = cuarto("abu", ABU, (7.2, 6, 3.4), "#ffc4d6", LK.wood("#c98645", "#9c5f2b", 2.0), "#8e6fb8", 50)
    C.bed("cam_a", (-1.9, 1.5, 0), 0.0, sheet="#ffffff", blanket="#b79ad8", parent=g)
    box("com", (1.7, 0.7, 1.05), (1.2, 2.45, 0.52), LK.wood("#a8693a", "#7e4c27", 2.0), g, bevel=0.03)
    for k in range(2):
        box("com_f", (1.5, 0.05, 0.28), (1.2, 2.08, 0.2 + 0.31 * k), LK.wood("#c98645", "#9c5f2b", 2.0), g, bevel=0.015)
        sphere("com_p", 0.04, (1.2, 2.03, 0.2 + 0.31 * k), P("#ffd23f", 0.2), g, seg=10)
    caj = empty("cajon", (1.2, 2.08, 0.83), g)
    box("caj_f", (1.5, 0.05, 0.28), (0, 0, 0), LK.wood("#c98645", "#9c5f2b", 2.0), caj, bevel=0.015)
    box("caj_b", (1.4, 0.55, 0.03), (0, 0.28, -0.11), "#5e3b20", caj)
    for s in (-1, 1):
        box("caj_l", (0.03, 0.55, 0.2), (0.7 * s, 0.28, -0.02), "#7e4c27", caj)
    sphere("caj_p", 0.045, (0, -0.05, 0), P("#ffd23f", 0.2), caj, seg=12)
    cyl("abj", 0.1, 0.25, (1.75, 2.45, 1.17), P("#2f6fdc", 0.25), g, verts=18)
    for k in range(5):
        a = k * 1.25
        sphere("abf", 0.09, (1.75 + 0.11 * math.cos(a), 2.42 + 0.08 * math.sin(a), 1.42), P(("#ff3d6e", "#ffd23f")[k % 2], 0.6), g, seg=10)
    box("abv", (1.5, 0.05, 1.1), (1.2, 2.88, 2.35), C.glow("#6fc4ff", 0.55), g)
    box("abvm", (1.7, 0.04, 1.3), (1.2, 2.9, 2.35), "#ffffff", g)
    box("abt", (3.0, 2.0, 0.03), (0.6, -0.2, 0.012), LK.checker("#ffffff", "#ff8fb8", 5.0, 0.8), g, bevel=0.01)
    return caj


def set_bus():
    g = C.room("bus", (BUS, 0, 0), (6, 3.6, 2.9), wall="#ffc21f", floor=P("#6b7687", 0.7), wainscot="#ffffff")
    C.area_light("bus_luz", (BUS, -3.0, 2.6), 3.0, 40, "#fff2dc", rot=(0.95, 0, 0))
    for k in range(3):
        box("bus_v", (1.6, 0.05, 0.95), (-1.9 + 1.9 * k, 1.68, 1.85), C.glow("#9fdcff", 0.6), g, bevel=0.02)
        box("bus_a", (0.95, 0.6, 0.16), (-1.3 + 1.3 * k, 1.05, 0.5), P("#2f6fdc", 0.6), g, bevel=0.05)
        box("bus_r", (0.95, 0.16, 0.8), (-1.3 + 1.3 * k, 1.4, 0.9), P("#2f6fdc", 0.6), g, bevel=0.05)
        box("bus_b", (0.7, 0.4, 0.42), (-1.3 + 1.3 * k, 1.1, 0.21), "#3a3d44", g)
    for s in (-1, 1):
        cyl("bus_t", 0.035, 2.9, (2.1 * s, 0.35, 1.45), P("#ffffff", 0.2), g)
    cyl("bus_h", 0.03, 6, (0, 0.35, 2.55), P("#ffffff", 0.2), g, rot=(0, PI / 2, 0))


def hoja(name, txt, size=1.0, color="#e8322e", jc="JC"):
    g = empty(name, FAR)
    g["s0"] = size
    box(name + "_p", (0.56, 0.014, 0.72), (0, 0, 0), "#fffdf2", g)
    for k in range(3):
        box(name + "_l", (0.4, 0.004, 0.012), (0, -0.009, -0.2 - 0.05 * k), "#a9c8ee", g)
    if txt:
        C.text(name + "_n", txt, (0, -0.02, 0.0), 0.34, color, g, depth=0.004)
        torus(name + "_o", 0.25, 0.012, (0, -0.015, 0.03), color, g, rot=(PI / 2, 0, 0))
    else:
        C.text(name + "_n", "EXAMEN", (0, -0.02, 0.22), 0.12, "#2f6fdc", g, depth=0.004)
        for k in range(4):
            box(name + "_l", (0.4, 0.004, 0.012), (0, -0.009, 0.12 - 0.07 * k), "#a9c8ee", g)
    return g


def build(talk):
    reset()
    J = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    SH = [(F(a), F(b), n) for a, b, n in J["shots"]]
    END = F(J["duration"])
    LK.Sky(zenith="#1f86f5", horizon="#c9efff")
    LK.post(bloom=0.3)
    cam = camara()
    set_patio()
    K = set_cocina()
    bpy.data.objects["lista"].location.z = -50
    U = set_cuarto()
    set_salon()
    set_escalera()
    M.patio("rec", (REC, 0, 0))
    C.bench("banca", (REC, BY, 0))
    caj = set_abuela()
    set_bus()

    mk = lambda n: JCM.JCAvatar(n, FAR, 0.0, 0.82, False)
    jc, viejo = mk("JC"), mk("Viejo")
    bast = envejece(viejo)
    r = lambda k, s, n: R2.make(k, FAR, scale=s, name=n)
    abu, nina, mama = r("abuela", 0.92, "Abuela"), r("nina", 0.8, "Nina"), r("maestra", 1.05, "Mama")
    papa, mart, apl, dire = r("papa4", 0.58, "Papa"), r("martin2", 0.5, "Martin"), r("aplicado", 0.8, "Aplicado"), r("profe", 1.08, "Director")
    nico, lina, vale = r("nico", 0.8, "Nico"), r("lina", 0.8, "Lina"), r("vale", 0.8, "Vale")
    bast2 = empty("baston_a", (0, -0.05, -0.8), abu.shoulders[1])
    bast2["s0"] = 1.0
    cyl("bs2", 0.03, 0.9, (0, 0, -0.2), LK.wood("#7a4b2a", "#4a2814", 2.0), bast2)
    avs = (jc, viejo, abu, nina, mama, papa, mart, apl, dire, nico, lina, vale)

    h67, h12, h12b, h99, h2, h4, hb = hoja("h67", "67"), hoja("h12", "12", color="#1f9a4a"), hoja("h12b", "12", color="#1f9a4a"), hoja("h99", "99"), hoja("h2", "2"), hoja("h4", "4"), hoja("hb", "")
    h12c = hoja("h12c", "12", color="#1f9a4a")
    bal = empty("balon", FAR)
    bal["s0"] = 1.0
    sphere("bal", 0.17, (0, 0, 0), "#ffffff", bal, seg=24)
    for v in ((0, -1, 0), (0.8, -0.4, 0.4), (-0.8, -0.4, 0.4), (0, -0.5, -0.85), (0.1, -0.35, 0.93), (0, 1, 0)):
        n = math.sqrt(sum(c * c for c in v))
        sphere("bal_n", 0.06, tuple(0.125 * c / n for c in v), "#22252e", bal, seg=10)
    dom = empty("domino", (REC, BY - 0.75, 0))
    dom["s0"] = 1.0
    cyl("dom_m", 0.72, 0.06, (0, 0, 0.7), P("#e8453c", 0.5), dom, verts=36)
    cyl("dom_p", 0.07, 0.7, (0, 0, 0.35), "#ffffff", dom)
    rr = random.Random(5)
    for k in range(11):
        g = empty("fic", (-0.42 + 0.085 * k, -0.1 + 0.08 * math.sin(k * 1.2), 0.745), dom)
        g.rotation_euler = (0, 0, rr.uniform(-0.3, 0.3) + (PI / 2 if k % 3 == 0 else 0))
        box("fic_b", (0.075, 0.15, 0.03), (0, 0, 0), "#fffdf2", g, bevel=0.008)
        for q in (-0.035, 0.035):
            sphere("fic_p", 0.012, (0, q, 0.016), "#14131c", g, seg=8)
    mang = empty("ficha_manga", (0, -0.1, -0.78), abu.shoulders[0])
    mang["s0"] = 1.0
    box("fm", (0.13, 0.05, 0.26), (0, -0.14, 0.0), "#fffdf2", mang, bevel=0.01)
    for q in (-0.06, 0.06):
        sphere("fm_p", 0.022, (0, -0.17, q), "#14131c", mang, seg=8)
    olla = empty("olla", (0, -0.52, 1.28), mama.root)
    olla["s0"] = 1.0
    cyl("ol", 0.27, 0.3, (0, 0, 0), P("#2f6fdc", 0.25), olla, verts=26)
    cyl("ol_s", 0.24, 0.02, (0, 0, 0.15), P("#ff9f43", 0.35), olla, verts=22)
    sopa = empty("sopa", (COC + 0.6, -0.1, 0.8))
    sopa["s0"] = 1.0
    cyl("so", 0.25, 0.15, (0, 0, 0.09), P("#ffffff", 0.2), sopa, verts=28)
    cyl("so_s", 0.215, 0.02, (0, 0, 0.162), P("#ff9f43", 0.35), sopa, verts=24)
    lap = empty("lapiz", (0, -0.05, -0.1), viejo.hands[1])
    lap["s0"] = 1.0
    cyl("lap", 0.03, 0.36, (0, 0, 0), P("#ffd23f", 0.4), lap, rot=(0.9, 0, 0), verts=8)
    lap2 = empty("lapiz2", (0, -0.05, -0.1), jc.hands[1])
    lap2["s0"] = 1.0
    cyl("lap2", 0.03, 0.36, (0, 0, 0), P("#ffd23f", 0.4), lap2, rot=(0.9, 0, 0), verts=8)
    silla = empty("trona", (COC + 0.6, 0.72, 0))
    silla["s0"] = 1.0
    box("tr", (0.6, 0.5, 0.5), (0, 0, 0.25), P("#9b5de5", 0.5), silla, bevel=0.05)
    props = [bast, bast2, h67, h12, h12b, h12c, h99, h2, h4, hb, bal, dom, mang, olla, sopa, lap, lap2, silla, U["des"], U["deb"], U["blo"],
             K["plato"], K["esc"], K["cuentas"], K["balde"], K["trono"], K["hoja_papa"], K["hoja_jc"]]
    d = Direccion(SH, cam, avs, (jc, viejo), props, [(K["mesa"], (0.6, 0.1, -50)), (K["planta"], (2.75, 0.9, -50)), (caj, (1.2, 2.08, 0.83))])
    pon, con, brazo, pose, pl, cu, sienta = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu, d.sienta

    def camina(a, f0, f1, p0, p1, gait="walk", palo=None):
        a.move(f0, f1, p0, p1, gait=gait)
        if palo is not None:                                # brazo del bastón: golpea el suelo a cada paso
            f, s = f0, 1
            while f < f1 + 8:
                key(a.shoulders[palo], "rotation_euler", f, (-0.45 + 0.18 * s, 0, 0))
                s, f = -s, f + 8

    def mesa_exam(a, x, f0, f1, lz, h, fila=0.2):
        """a sentado en el pupitre escribiendo"""
        sienta(a, f0, AUL + x, fila + 0.62, 0.0, 0.46, "determined")
        a.look(f0, pitch=0.22, dur=2)
        f, s = f0, 1
        while f < f1:
            key(a.shoulders[1], "rotation_euler", f, (-1.15, 0, -0.3 + 0.1 * s), interp="LINEAR")
            s, f = -s, f + 3
        brazo(a, 0, f0, (-1.1, 0, 0.35))
        con(lz, f0)
        key(h, "rotation_euler", f0, (-PI / 2, 0, 0), interp="CONSTANT")
        con(h, f0, (AUL + x, fila - 0.02, 0.785))

    def tiene(a, h, f0, x, y, z=1.0, dy=0.66):
        pose(a, f0, "hoja")
        if a in (jc, viejo):
            brazo(a, 0, f0, (-1.4, 0, 0.42))
            brazo(a, 1, f0, (-1.4, 0, -0.42))
        key(h, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        con(h, f0, (x, y - dy, z))

    def clase(f0, caras, saltar=(0, 0)):
        for a, (x, y), c in zip((nico, lina, vale), ((-2.0, 0.2), (2.0, 0.2), (-0.95, 1.9)), caras):
            sienta(a, f0, AUL + x, y + 0.62, 0.0, 0.46, c)

    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda s: f0 + round(s * 30)
        if name == "hook":
            pon(viejo, f0, CUA + 0.5, 0.2, 0.0, "wow")
            tiene(viejo, h67, f0, CUA + 0.5, 0.2, 0.86, 0.6)
            viejo.look(T(0.7), yaw=0.0, pitch=0.18, dur=7)
            viejo.look(T(1.25), yaw=0.0, pitch=0.0, dur=5)
            pl(f0, f1, (CUA + 0.75, -2.75, 1.65), (CUA + 0.5, 0.2, 1.3), (CUA + 0.55, -2.25, 1.6), (CUA + 0.5, 0.2, 1.34), lens=31)
        elif name == "hook2":
            pon(viejo, f0, CUA + 0.5, 0.0, 0.0, "worried")
            con(bast, f0)
            brazo(viejo, 0, f0, (-0.35, 0, 0))
            brazo(viejo, 1, f0, (0.35, -0.5, 0))
            d.salta(viejo.root, T(0.25), T(0.6), 0.05, paso=6)
            viejo.look(T(0.9), yaw=0.4, dur=6)
            viejo.look(T(1.4), yaw=0.0, dur=6)
            pl(f0, f1, (CUA + 0.1, -4.4, 1.3), (CUA + 0.45, 0, 1.0), (CUA + 0.4, -3.6, 1.4), (CUA + 0.5, 0, 1.15), lens=30)
        elif name in ("regla1", "justo2"):
            sienta(jc, f0, AUL, 0.82, 0.0, 0.46, "proud" if name == "regla1" else "grin")
            brazo(jc, 0, f0, (-0.9, 0, 0.3))
            brazo(jc, 1, f0, (-1.5, 0, 0.35))
            key(h67, "rotation_euler", f0, (0, 0.08, 0), interp="CONSTANT")
            con(h67, f0, (AUL + 0.56, 0.28, 1.2))
            clase(f0, ("wow", "wow", "worried"))
            pl(f0, f1, (AUL + 0.35, -3.0, 1.7), (AUL + 0.2, 0.6, 1.3), (AUL + 0.25, -2.5, 1.7), (AUL + 0.2, 0.6, 1.33), lens=30)
        elif name == "regla2":
            t = T(0.62)
            pon(jc, f0, CUA - 1.0, -0.1, 0.2, "sleep")
            jc.look(f0, yaw=0.0, pitch=0.2, dur=2)
            pon(viejo, f0, CUA - 1.0, -0.1, 0.2, "wow")
            d.borra(jc, t - 4)
            d.brota(viejo, f0, t)
            d.puf(t, CUA - 1.0, -0.55, 0.9, s=1.3)
            viejo.arms(t + 8, "out", dur=5)
            pl(f0, f1, (CUA - 0.6, -3.9, 1.5), (CUA - 1.0, 0, 1.15), (CUA - 0.7, -3.2, 1.5), (CUA - 1.0, 0, 1.2), lens=30)
        elif name in ("cajon1", "cajon2"):
            if name == "cajon1":
                pon(abu, f0, ABU - 0.05, 1.45, 0.45, "worried")
                abu.look(f0, yaw=0.3, pitch=0.2, dur=5)
                abu.look(T(1.5), yaw=-0.5, dur=6)
                brazo(abu, 1, f0, (-1.1, 0, 0))
                key(caj, "location", f0, (1.2, 1.62, 0.83), interp="LINEAR")
                key(caj, "location", T(1.6), (1.2, 1.62, 0.83))
                key(caj, "location", T(2.1), (1.2, 2.08, 0.83), interp="CONSTANT")
                key(hb, "rotation_euler", f0, (-0.2, 0, 0.15), interp="CONSTANT")
                con(hb, f0, (ABU + 0.95, 1.0, 1.42))
                key(hb, "location", T(0.95), (ABU + 0.95, 1.0, 1.38))
                key(hb, "location", T(1.5), (ABU + 1.2, 1.8, 0.95))
                vis(hb, T(1.65), False)
                pl(f0, f1, (ABU + 0.9, -2.3, 2.0), (ABU + 0.75, 1.6, 1.25), (ABU + 0.95, -1.7, 1.95), (ABU + 0.8, 1.6, 1.25), lens=30)
            else:
                pon(abu, f0, ABU + 0.6, 1.2, 0.0, "sheepish")
                pose(abu, f0, "jarras")
                abu.look(T(0.1), yaw=0.35, dur=5)
                cu(abu, f0, f1, ABU + 0.6, 1.2, 0.0, d=2.4, side=0.1, push=0.4, lens=35)
        elif name in ("apl1", "apl2"):
            sienta(apl, f0, AUL, 0.82, 0.0, 0.46, "proud" if name == "apl1" else "sleep")
            clase(f0, ("wow", "happy", "smile") if name == "apl1" else ("grin", "happy", "smile"))
            if name == "apl1":
                tiene(apl, h99, f0, AUL, 0.82, 1.12, 0.72)
                pl(f0, f1, (AUL - 0.4, -2.9, 1.8), (AUL, 0.6, 1.4), (AUL - 0.1, -2.1, 1.75), (AUL, 0.6, 1.45), lens=30)
            else:
                for q in range(f0, f1, 24):
                    key(apl.neck, "rotation_euler", q, (0.18, 0.1, 0))
                    key(apl.neck, "rotation_euler", q + 12, (0.4, 0.16, 0))
                pon(dire, f0, AUL + 1.05, 1.5, -0.45, "sheepish")
                brazo(dire, 1, f0, (-2.05, 0, -0.45))
                pl(f0, f1, (AUL + 0.6, -3.0, 1.8), (AUL + 0.35, 0.8, 1.45), (AUL + 0.45, -2.4, 1.8), (AUL + 0.35, 0.8, 1.5), lens=30)
        elif name in ("mart1", "mart2"):
            sienta(mart, f0, CUA + 0.6, -0.2, 0.0, 0.03, "happy" if name == "mart1" else "sad")
            con(U["blo"], f0)
            if name == "mart1":
                d.agita(mart, f0, f1, (0, 1), 0.4, -1.5, 5)
                key(h2, "rotation_euler", f0, (0, 0.12, 0), interp="CONSTANT")
                con(h2, f0, (CUA + 1.25, -0.2, 0.42))
                pl(f0, f1, (CUA + 1.0, -2.9, 1.0), (CUA + 0.8, 0, 0.55), (CUA + 0.95, -2.4, 0.95), (CUA + 0.8, 0, 0.55), lens=30)
            else:
                d.agita(mart, f0, f1, (0, 1), 0.5, -2.2, 4)
                pl(f0, f1, (CUA + 0.7, -1.9, 0.95), (CUA + 0.6, -0.2, 0.68), (CUA + 0.65, -1.5, 0.95), (CUA + 0.6, -0.2, 0.7), lens=32)
        elif name in ("papa1", "papa2"):
            con(silla, f0)
            pon(papa, f0, COC + 0.6, 0.7, 0.0, "proud" if name == "papa1" else "sheepish", z=0.5)
            if name == "papa1":
                pon(mama, f0, COC - 0.55, 1.1, 0.4, "worried")
            pose(mama, f0, "jarras")
            mama.look(f0, yaw=0.3, pitch=0.25, dur=5)
            if name == "papa1":
                tiene(papa, h4, f0, COC + 0.6, 0.7, 1.12, 0.52)
                vis(h4, f0, True)
                pl(f0, f1, (COC + 0.3, -3.2, 1.6), (COC + 0.1, 0.7, 1.35), (COC + 0.35, -2.6, 1.55), (COC + 0.15, 0.7, 1.35), lens=29)
            else:
                pl(f0, f1, (COC + 0.75, -1.5, 1.6), (COC + 0.6, 0.7, 1.35), (COC + 0.7, -1.1, 1.6), (COC + 0.6, 0.7, 1.4), lens=31)
        elif name == "justo1":
            for a, x, h in ((nico, -1.0, h12), (lina, 0.0, h12b), (vale, 1.0, h12c)):
                pon(a, f0, AUL + x, -0.55, 0.0, "laugh")
                tiene(a, h, f0, AUL + x, -0.55, 1.0, 0.6)
                for q in range(f0 + int(4 + x * 3), f1 - 9, 10):
                    for o, z in ((a.root, 0.0), (h, 1.0)):
                        for dq, v in ((0, z), (5, z + 0.16), (10, z)):
                            key(o, "location", q + dq, v, index=2)
            pl(f0, f1, (AUL, -6.0, 1.7), (AUL, -0.4, 1.2), (AUL, -5.2, 1.7), (AUL, -0.4, 1.22), lens=29)
        elif name == "justo3":
            pon(viejo, f0, CUA + 0.5, 0.0, 0.0, "sad")
            con(bast, f0)
            brazo(viejo, 0, f0, (-0.35, 0, 0))
            cu(viejo, f0, f1, CUA + 0.5, 0, 0.0, d=2.3, side=0.15, push=0.35, lens=34)
        elif name == "genial":
            camina(viejo, f0, f1, (0.0, 1.8, 0), (0.0, 0.2, 0), palo=0)
            viejo.face(f0, "proud")
            con(bast, f0)
            pl(f0, f1, (0.5, -3.4, 1.0), (0, 1.0, 1.15), (0.35, -3.0, 1.1), (0, 0.4, 1.2), lens=30)
        elif name == "bus":
            sienta(viejo, f0, BUS, 1.0, 0.0, 0.6, "proud")
            con(bast, f0)
            brazo(viejo, 0, f0, (-0.7, 0, 0))
            pon(nico, f0, BUS - 0.95, 0.35, 0.5, "smile")
            pon(lina, f0, BUS + 0.95, 0.35, -0.5, "smile")
            brazo(nico, 1, f0, (-0.9, 0, -0.2))
            brazo(lina, 0, f0, (-0.9, 0, 0.2))
            pl(f0, f1, (BUS + 0.2, -3.2, 1.55), (BUS, 0.8, 1.2), (BUS + 0.05, -2.6, 1.55), (BUS, 0.8, 1.25), lens=29)
        elif name == "director":
            pon(dire, f0, AUL + 0.75, -0.75, -0.55, "smile")
            pon(viejo, f0, AUL - 0.75, -0.75, 0.55, "proud")
            con(bast, f0)
            brazo(viejo, 0, f0, (-0.35, 0, 0))
            brazo(dire, 0, f0, (-0.95, 0, 0.2))
            key(dire.root, "rotation_euler", f0, 0.0, index=0)
            key(dire.root, "rotation_euler", T(0.55), 0.28, index=0)
            key(dire.root, "rotation_euler", T(1.2), 0.0, index=0)
            pl(f0, f1, (AUL, -4.5, 1.7), (AUL, -0.6, 1.35), (AUL, -3.9, 1.7), (AUL, -0.6, 1.4), lens=30)
        elif name in ("sopa1", "sopa2"):
            key(K["mesa"], "location", f0, (0.6, 0.1, 0), interp="CONSTANT")
            con(sopa, f0)
            pon(viejo, f0, COC + 0.6, 0.95, 0.0, "proud" if name == "sopa1" else "laugh")
            brazo(viejo, 0, f0, (-0.9, 0, 0.1))
            brazo(viejo, 1, f0, (-0.9, 0, -0.1))
            pon(mama, f0, COC - 0.72, 0.75, 0.35 if name == "sopa1" else 0.15, "smile")
            brazo(mama, 0, f0, (-1.0, 0, 0.3))
            brazo(mama, 1, f0, (-1.0, 0, -0.3))
            con(olla, f0)
            mama.look(f0, yaw=0.3, pitch=0.12, dur=4)
            if name == "sopa1":
                pl(f0, f1, (COC + 0.1, -3.6, 1.8), (COC + 0.05, 0.6, 1.3), (COC + 0.1, -3.1, 1.75), (COC + 0.05, 0.6, 1.35), lens=30)
            else:
                cu(mama, f0, f1, COC - 0.72, 0.75, 0.15, d=2.9, side=0.3, push=0.4, lens=31, baja=0.3)
        elif name in ("esc1", "esc2", "lado"):
            n = dict(esc1=2, esc2=3, lado=5)[name]
            zz = lambda k: 0.19 * (k + 1)
            xx = lambda k: ESC - 1.55 + 0.42 * k
            if name != "lado":
                pon(viejo, f0, xx(n), 0.6, PI / 2 - 0.55, "worried" if name == "esc1" else "determined", z=zz(n))
                con(bast, f0)
                key(viejo.root, "location", f0, (xx(n), 0.6, zz(n)))
                key(viejo.root, "location", T(0.45), (xx(n), 0.6, zz(n)))
                key(viejo.root, "location", T(0.75), (xx(n + 1), 0.6, zz(n + 1)))
                key(viejo.hips[1], "rotation_euler", T(0.3), (0, 0, 0))
                key(viejo.hips[1], "rotation_euler", T(0.55), (-0.9, 0, 0))
                key(viejo.hips[1], "rotation_euler", T(0.8), (0, 0, 0))
                brazo(viejo, 0, f0, (-0.5, 0, 0))
                brazo(viejo, 1, f0, (-0.3, -0.4, 0))
                if name == "esc2":
                    for a, r in ((nico, 0), (lina, 0.4)):
                        a.move(T(0.1 + r), T(1.0 + r), (xx(-3), 1.35, 0), (xx(8), 1.35, zz(8)), gait="run")
                        a.face(f0, "laugh")
                pl(f0, f1, (ESC - 0.4, -4.0, 1.9), (xx(n) + 0.15, 0.6, zz(n) + 0.95), (ESC - 0.3, -3.5, 1.95), (xx(n) + 0.3, 0.6, zz(n) + 1.05), lens=30 if name == "esc1" else 27)
            else:
                for a, k in ((abu, 4), (viejo, 6)):
                    pon(a, f0, xx(k), 0.55, 0.0, "smile" if a is abu else "determined", z=zz(k))
                    key(a.root, "location", T(0.35), (xx(k), 0.55, zz(k)))
                    key(a.root, "location", T(0.6), (xx(k - 1), 0.55, zz(k - 1)))
                    key(a.root, "location", T(1.0), (xx(k - 1), 0.55, zz(k - 1)))
                    key(a.root, "location", T(1.25), (xx(k - 2), 0.55, zz(k - 2)))
                    pose(a, f0, "out")
                    for q in range(f0, f1 + 8, 16):
                        key(a.root, "rotation_euler", q, 0.08, index=1)
                        key(a.root, "rotation_euler", q + 8, -0.08, index=1)
                abu.look(f0, yaw=0.5, dur=5)
                pl(f0, f1, (ESC + 0.2, -4.6, 1.9), (ESC + 0.25, 0.6, 1.75), (ESC + 0.05, -4.2, 1.9), (ESC + 0.05, 0.6, 1.75), lens=29)
        elif name in ("rec1", "rec2", "cuidado"):
            if name == "rec1":
                camina(viejo, f0, f1, (REC, RY + 1.2, 0), (REC, RY + 0.4, 0), palo=0)
                viejo.face(f0, "happy")
                con(bast, f0)
                pl(f0, f1, (REC + 0.4, RY - 3.4, 1.3), (REC, RY + 0.8, 1.15), (REC + 0.3, RY - 3.0, 1.3), (REC, RY + 0.4, 1.2), lens=30)
            elif name == "rec2":
                pon(viejo, f0, REC, RY, 0.0, "worried")
                con(bast, f0)
                brazo(viejo, 0, f0, (-0.35, 0, 0))
                viejo.arms(T(0.1), "rest", dur=1)
                brazo(viejo, 1, T(0.1), (0, -2.4, 0), dur=7)
                pon(nico, f0, REC - 1.35, RY - 0.3, 1.2, "laugh")
                pon(lina, f0, REC + 1.35, RY - 0.3, -1.2, "laugh")
                con(bal, f0, (REC - 1.0, RY - 0.4, 0.2))
                key(bal, "location", f0, (REC - 1.0, RY - 0.4, 0.2))
                key(bal, "location", T(0.45), (REC, RY - 0.5, 2.35))
                key(bal, "location", T(0.95), (REC + 1.0, RY - 0.4, 0.2))
                pl(f0, f1, (REC, RY - 4.6, 1.5), (REC, RY, 1.2), (REC, RY - 4.2, 1.5), (REC, RY, 1.25), lens=28)
            else:
                pon(viejo, f0, REC, RY, 0.0, "wow")
                con(bast, f0)
                brazo(viejo, 0, f0, (-0.35, 0, 0))
                pon(nico, f0, REC + 0.95, RY + 1.1, -0.35, "shout")
                pose(nico, f0, "out")
                con(bal, f0, (REC + 0.9, RY - 3.0, 1.9))
                key(bal, "location", f0, (REC + 0.9, RY - 2.4, 1.9), interp="LINEAR")
                key(bal, "location", T(0.55), (REC + 0.12, RY - 0.38, 1.62), interp="LINEAR")
                key(bal, "location", T(0.9), (REC - 1.3, RY - 1.3, 0.4), interp="LINEAR")
                key(viejo.root, "rotation_euler", T(0.55), 0.0, index=0)
                key(viejo.root, "rotation_euler", T(0.68), -0.16, index=0)
                key(viejo.root, "rotation_euler", T(0.95), 0.0, index=0)
                pl(f0, f1, (REC + 0.3, RY - 3.7, 1.6), (REC + 0.2, RY, 1.3), (REC + 0.2, RY - 3.3, 1.6), (REC + 0.2, RY, 1.35), lens=30)
        elif name in ("solo", "senta", "misma", "primera", "ojos", "domino", "duele", "rapido"):
            xv, xa = REC - 0.5, REC + 0.5
            cara = dict(solo="sad", senta="sad", misma="neutral", primera="worried", ojos="wow", domino="grin", duele="worried", rapido="worried")[name]
            sienta(viejo, f0, xv, BY - 0.05, 0.0, 0.52, cara)
            con(bast, f0)
            brazo(viejo, 0, f0, (-0.75, 0, 0))
            if name in ("misma", "primera", "ojos", "domino", "duele", "rapido"):
                sienta(abu, f0, xa, BY - 0.05, 0.0, 0.52, dict(misma="neutral", primera="neutral", ojos="wow", domino="sheepish", duele="smile", rapido="smile")[name])
            if name == "solo":
                viejo.look(f0, pitch=0.22, dur=3)
                pl(f0, f1, (REC, BY - 5.6, 1.9), (REC, BY, 0.95), (REC, BY - 4.9, 1.8), (REC, BY, 1.0), lens=30)
            elif name == "senta":
                viejo.look(f0, pitch=0.2, dur=2)
                viejo.look(T(1.0), yaw=0.55, dur=7)
                viejo.face(T(1.05), "wow")
                abu.move(f0, T(0.75), (REC + 2.4, BY - 0.75, 0), (xa, BY - 0.7, 0))
                t = T(0.95)
                za = d.z_sentado(abu, 0.52)
                key(abu.root, "rotation_euler", T(0.75), 0.0, index=2, interp="CONSTANT")
                key(abu.root, "location", t - 5, (xa, BY - 0.6, 0))
                key(abu.root, "location", t, (xa, BY - 0.05, za))
                for hp in abu.hips:
                    key(hp, "rotation_euler", t - 5, (0, 0, 0))
                    key(hp, "rotation_euler", t, (-1.3, 0, 0))
                abu.face(f0, "smile")
                con(bast2, f0)
                pl(f0, f1, (REC + 0.1, BY - 4.4, 1.6), (REC + 0.1, BY, 1.05), (REC, BY - 3.7, 1.55), (REC, BY, 1.1), lens=30)
            elif name == "misma":
                for a, s in ((viejo, 1), (abu, -1)):
                    a.look(T(0.1), yaw=0.55 * s, dur=6)
                    a.look(T(0.95), yaw=0.0, dur=6)
                pl(f0, f1, (REC, BY - 3.1, 1.5), (REC, BY, 1.2), (REC, BY - 2.7, 1.5), (REC, BY, 1.22), lens=31)
            elif name in ("primera", "rapido"):
                abu.look(f0, yaw=-0.35, dur=4)
                if name == "rapido":
                    abu.look(T(0.9), yaw=0.15, pitch=0.12, dur=12)
                    abu.face(T(1.0), "sad")
                cu(abu, f0, f1, xa, BY - 0.05, 0.0, d=2.2, side=-0.2, push=0.35, lens=35, z=d.z_sentado(abu, 0.52))
            elif name == "duele":
                viejo.look(f0, yaw=0.3, dur=5)
                cu(viejo, f0, f1, xv, BY - 0.05, 0.0, d=2.3, side=0.25, push=0.35, lens=34, z=d.z_sentado(viejo, 0.52))
            elif name == "ojos":
                for a, fase in ((viejo, 0), (abu, 9)):
                    for q in range(f0 - fase, f1, 28):
                        key(a.neck, "rotation_euler", max(f0, q), (0, 0.04, 0))
                        key(a.neck, "rotation_euler", q + 14, (0.1, 0.14 if a is viejo else -0.14, 0))
                AO.zzz("zz1", viejo.head, T(0.1), f1 - 1, loc=(0.1, -0.1, 0.62))
                AO.zzz("zz2", abu.head, T(0.35), f1 - 1, loc=(0.1, -0.1, 0.62))
                for o in bpy.data.objects:
                    if o.name.startswith(("zz1_", "zz2_")):
                        for sl in o.material_slots:
                            sl.material = C.glow("#2438ff", 1.2)
                pl(f0, f1, (REC, BY - 3.3, 1.5), (REC, BY, 1.25), (REC, BY - 2.8, 1.5), (REC, BY, 1.28), lens=31)
            else:
                con(dom, f0)
                con(mang, f0)
                vis(bast, f0, False)
                brazo(viejo, 0, f0, (-1.0, 0, 0.3))
                brazo(viejo, 1, f0, (-1.0, 0, -0.1))
                brazo(abu, 1, f0, (-1.0, 0, -0.3))
                brazo(abu, 0, f0, (-0.2, 0, 0))
                brazo(abu, 0, T(0.3), (-1.35, 0, 0.1), dur=9)
                abu.look(T(0.2), yaw=0.35, dur=5)
                viejo.look(f0, pitch=0.2, dur=3)
                viejo.look(T(0.7), yaw=0.6, dur=5)
                viejo.face(T(0.75), "wow")
                pl(f0, f1, (REC + 0.1, BY - 3.7, 2.0), (REC, BY - 0.2, 1.1), (REC + 0.1, BY - 3.2, 1.95), (REC, BY - 0.2, 1.15), lens=30)
        elif name in ("paso", "paso2"):
            y0, y1 = (RY + 3.4, RY + 2.4) if name == "paso" else (RY + 2.4, RY + 1.3)
            for a, x, b, i in ((viejo, -0.5, bast, 0), (abu, 0.5, bast2, 1)):
                camina(a, f0, f1, (REC + x, y0, 0), (REC + x, y1, 0), palo=i)
                a.face(f0, "smile")
                con(b, f0)
            if name == "paso":
                pl(f0, f1, (REC, y0 - 5.2, 0.7), (REC, y0 - 0.5, 0.85), (REC, y1 - 4.6, 0.75), (REC, y1, 0.95), lens=30)
            else:
                viejo.look(T(0.2), yaw=0.45, dur=8)
                abu.look(T(0.45), yaw=-0.45, dur=8)
                pl(f0, f1, (REC, y0 - 3.7, 1.6), (REC, y0, 1.3), (REC, y1 - 3.0, 1.6), (REC, y1, 1.35), lens=30)
        elif name in ("flash", "corre2"):
            ad, at = (jc, abu) if name == "flash" else (nina, jc)
            camina(ad, f0, f1, (REC + 0.55, RY + 1.5, 0), (REC + 0.6, RY - 2.2, 0), gait="run")
            ad.face(f0, "laugh")
            if name == "flash":
                camina(abu, f0, f1, (REC - 0.55, RY + 2.2, 0), (REC - 0.55, RY + 1.7, 0), palo=1)
                con(bast2, f0)
                abu.face(f0, "sad")
            else:
                camina(jc, f0, f1, (REC - 0.55, RY + 3.0, 0), (REC - 0.45, RY + 0.4, 0), gait="run")
                jc.face(f0, "laugh")
            pl(f0, f1, (REC, RY - 4.6, 1.5), (REC, RY + 1.2, 1.15), (REC, RY - 5.4, 1.55), (REC - 0.1, RY, 1.15), lens=29)
        elif name == "exam1":
            mesa_exam(viejo, 0, f0, f1, lap, hb)
            clase(f0, ("determined", "neutral", "worried"))
            pl(f0, f1, (AUL + 0.35, -2.6, 1.75), (AUL, 0.6, 1.2), (AUL + 0.15, -2.0, 1.75), (AUL, 0.6, 1.25), lens=30)
        elif name == "exam2":
            pon(viejo, f0, AUL, -0.4, 0.0, "grin")
            tiene(viejo, h12, f0, AUL, -0.4, 0.92, 0.6)
            pl(f0, f1, (AUL + 0.25, -3.4, 1.6), (AUL, -0.4, 1.25), (AUL + 0.1, -2.8, 1.55), (AUL, -0.4, 1.28), lens=30)
        elif name == "doce":
            pon(jc, f0, CUA - 0.6, 0.0, 0.1, "laugh")
            jc.arms(f0, "up", dur=4)
            d.puf(T(0.02) + 1, CUA - 0.6, -0.4, 0.9, s=1.3)
            d.salta(jc.root, T(0.15), f1, 0.25, paso=11)
            pl(f0, f1, (CUA - 0.4, -3.7, 1.4), (CUA - 0.6, 0, 1.2), (CUA - 0.45, -3.3, 1.4), (CUA - 0.6, 0, 1.25), lens=30)
        elif name == "corri":
            camina(jc, f0, f1, (0.0, 2.4, 0), (0.1, -1.2, 0), gait="run")
            jc.face(f0, "happy")
            pl(f0, f1, (0.3, -4.2, 1.3), (0, 1.0, 1.2), (0.3, -4.5, 1.3), (0.1, -0.4, 1.2), lens=30)
        elif name == "cama":
            pon(jc, f0, ABU - 0.65, 1.4, -0.9, "happy")
            jc.face(T(0.35), "worried")
            jc.look(T(0.3), yaw=-0.25, pitch=0.2, dur=5)
            jc.look(T(0.95), yaw=0.65, dur=6)
            pl(f0, f1, (ABU - 0.7, -2.9, 2.0), (ABU - 1.2, 1.4, 0.95), (ABU - 0.8, -2.4, 1.95), (ABU - 1.15, 1.4, 1.0), lens=30)
        elif name == "cajon3":
            pon(jc, f0, ABU + 0.3, 1.25, 0.6, "worried")
            jc.look(f0, yaw=0.35, pitch=0.25, dur=3)
            brazo(jc, 1, f0, (-1.0, 0, 0))
            key(caj, "location", f0, (1.2, 2.08, 0.83))
            key(caj, "location", T(0.4), (1.2, 1.6, 0.83), interp="CONSTANT")
            jc.face(T(0.85), "wow")
            jc.look(T(1.2), yaw=-0.5, pitch=0.0, dur=5)
            pl(f0, f1, (ABU + 1.0, -1.7, 2.1), (ABU + 0.8, 1.6, 1.1), (ABU + 0.95, -1.2, 2.05), (ABU + 0.8, 1.6, 1.15), lens=30)
        elif name == "nina1":
            pon(nina, f0, REC + 0.45, RY - 1.2, PI - 0.15, "neutral")
            con(bal, f0, (REC + 0.85, RY - 0.8, 0.17))
            for a, x, y in ((nico, -1.3, 2.6), (vale, 1.5, 3.2)):
                pon(a, f0, REC + x, RY + y, 0.0, "laugh")
                d.salta(a.root, f0, f1, 0.2, paso=10, fase=int(3 + x))
            pon(jc, f0, REC - 0.5, RY + 1.1, 0.3, "worried")
            pl(f0, f1, (REC + 0.25, RY - 5.0, 1.75), (REC + 0.1, RY, 1.2), (REC + 0.3, RY - 4.2, 1.7), (REC + 0.15, RY, 1.25), lens=30)
        elif name in ("nina2", "nina3"):
            pon(nina, f0, REC + 0.2, RY, PI if name == "nina2" else 0.0, "smile" if name == "nina2" else "grin")
            if name == "nina2":
                key(nina.root, "rotation_euler", f0, PI - 0.4, index=2)
                key(nina.root, "rotation_euler", T(0.55), 0.0, index=2, interp="CONSTANT")
                cu(nina, f0, f1, REC + 0.2, RY, 0.0, d=2.5, side=0.15, push=0.55, lens=34)
            else:
                pose(nina, f0, "jarras")
                con(bal, f0, (REC + 0.62, RY - 0.35, 0.17))
                nina.look(T(0.9), yaw=0.0, pitch=0.0, dur=4)
                pl(f0, f1, (REC + 0.45, RY - 3.5, 1.1), (REC + 0.2, RY, 1.1), (REC + 0.35, RY - 2.7, 1.25), (REC + 0.2, RY, 1.2), lens=30)
        elif name == "abuela":
            pon(jc, f0, REC - 0.4, RY + 0.2, 0.0, "wow")
            cu(jc, f0, f1, REC - 0.4, RY + 0.2, 0.0, d=2.3, side=0.1, push=0.5, lens=35)
        elif name in ("guardo1", "guardo2"):
            if name == "guardo1":
                pon(nina, f0, REC, RY, 0.0, "happy")
                tiene(nina, h12, f0, REC, RY, 0.92, 0.62)
                pl(f0, f1, (REC + 0.3, RY - 3.5, 1.55), (REC, RY, 1.2), (REC + 0.1, RY - 2.7, 1.5), (REC, RY, 1.25), lens=30)
            else:
                pon(nina, f0, REC + 0.36, RY, -0.35, "laugh")
                pon(jc, f0, REC - 0.4, RY, 0.35, "laugh")
                brazo(jc, 1, f0, (-0.9, 0, 0.35))
                brazo(nina, 0, f0, (-0.75, 0, -0.35))
                for a in (nina, jc):
                    for q in range(f0, f1 + 9, 10):
                        key(a.root, "rotation_euler", q, 0.06 * (1 if ((q - f0) // 10) % 2 else -1), index=1)
                pl(f0, f1, (REC, RY - 3.5, 1.5), (REC, RY, 1.2), (REC, RY - 2.9, 1.5), (REC, RY, 1.25), lens=30)
        elif name == "gol":
            pon(nina, f0, REC - 0.62, 16.6, PI, "laugh")
            pon(jc, f0, REC + 0.85, 20.4, 0.0, "worried")
            key(nina.hips[1], "rotation_euler", f0, (0.7, 0, 0))
            key(nina.hips[1], "rotation_euler", T(0.25), (-1.1, 0, 0))
            key(nina.hips[1], "rotation_euler", T(0.6), (0, 0, 0))
            nina.arms(T(0.6), "up", dur=5)
            con(bal, f0, (REC - 0.05, 17.2, 0.17))
            key(bal, "location", T(0.22), (REC - 0.05, 17.2, 0.17), interp="LINEAR")
            key(bal, "location", T(0.65), (REC + 1.25, 21.2, 1.75), interp="CONSTANT")
            jc.arms(T(0.3), "up", dur=5)
            key(jc.root, "rotation_euler", T(0.35), 0.0, index=1)
            key(jc.root, "rotation_euler", T(0.7), -0.85, index=1)
            jc.face(T(0.4), "wow")
            pl(f0, f1, (REC - 0.2, 12.4, 1.7), (REC + 0.2, 19, 1.0), (REC - 0.1, 13.0, 1.7), (REC + 0.2, 19, 1.05), lens=29)
        elif name == "corre1":
            camina(nina, f0, f1, (REC, RY + 1.6, 0), (REC, RY - 1.2, 0), gait="run")
            nina.face(f0, "laugh")
            pl(f0, f1, (REC + 0.4, RY - 2.4, 1.4), (REC, RY + 1.6, 1.2), (REC + 0.3, RY - 4.4, 1.4), (REC, RY - 1.2, 1.25), lens=30)
        elif name in ("otro1", "otro2"):
            mesa_exam(jc, 0, f0, f1, lap2, hb)
            if name == "otro1":
                sienta(nina, f0, AUL + 2.0, 0.82, 0.0, 0.46, "smile")
                sienta(nico, f0, AUL - 2.0, 0.82, 0.0, 0.46, "worried")
                nina.look(T(0.5), yaw=-0.5, dur=6)
                pl(f0, f1, (AUL + 0.9, -3.8, 2.0), (AUL + 0.6, 0.6, 1.2), (AUL + 0.8, -3.2, 1.9), (AUL + 0.55, 0.6, 1.2), lens=29)
            else:
                jc.look(T(0.75), pitch=0.0, dur=5)
                jc.face(T(0.8), "proud")
                cu(jc, f0, f1, AUL, 0.82, 0.0, d=2.6, side=0.15, push=0.7, lens=33, z=d.z_sentado(jc, 0.46), baja=0.25)
        else:
            raise ValueError("plano sin escena: " + name)

    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    d.cierra(END, dict(jc=jc, viejo=viejo, abuela=abu, nina=nina, mama=mama, martin=mart, k01=nico), tl["lines"], ("coc_luz", "cua_luz", "aul_luz", "esc_luz", "abu_luz", "bus_luz"), (caj, hb))
    return END
