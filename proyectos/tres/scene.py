"""MAMÁ CONTABA HASTA TRES. Sala (180) con «antes» y «después», cocina (60) y tres escenarios imaginados: planeta, laboratorio del 3 y la chancla."""
import json, math, os, random
import bpy
import isla_hogar as HO
from isla_hogar import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
MU, LAB, CA = 360, 440, 540
R2.OUTFITS["hijo_jc"] = dict(R2.OUTFITS["nico"], skin="#8d5a3b", shirt=("stripes", "#2eae5a", "#ffffff"), sleeve=("stripes", "#2eae5a", "#ffffff"),
                             hair=("curly", "#17100c"), pants=("shorts", "#ff9f1c"))
R2.OUTFITS["cient1"] = dict(skin="#e8b07a", shirt=("jacket", "#f4f7fb", "#7ec8f0", "#e8322e"), sleeve=("plain", "#f4f7fb"), pants=("formal", "#33507f"),
                            shoe="#1e1e1e", sole="#1e1e1e", hair=("messy", "#e9edf2"), extras=[M._round_glasses])
R2.OUTFITS["cient2"] = dict(skin="#a86b45", shirt=("jacket", "#f4f7fb", "#ffd1e6", "#2eae5a"), sleeve=("plain", "#f4f7fb"), pants=("formal", "#2b2b33"),
                            shoe="#1e1e1e", sole="#1e1e1e", hair=("buns", "#1c1209"), extras=[M._round_glasses])


def numero(name, s, size=0.85, c="#ffd23f"):
    """Número gordo que brota junto al dedo."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    C.text(name + "_s", s, (0.035, 0.07, -0.035), size, "#1b1530", g, depth=0.05)
    C.text(name + "_t", s, (0, 0, 0), size, c, g, emit=0.55, depth=0.05)
    return g


def chancla(name, c="#ff4f8b", c2="#ffd23f"):
    """Chancla de unos 0,5 de largo; la punta mira a -Y."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    for z, col, k in ((0.0, c2, 1.0), (0.035, c, 0.97)):
        sphere(name + "_p", 0.13, (0, -0.13, z), P(col, 0.6), g, scale=(1.0 * k, 1.05 * k, 0.16), seg=28)
        sphere(name + "_t", 0.11, (0, 0.15, z), P(col, 0.6), g, scale=(0.9 * k, 1.05 * k, 0.18), seg=28)
        box(name + "_m", (0.19 * k, 0.26, 0.034), (0, 0.01, z), P(col, 0.6), g, bevel=0.012)
    for q in (-1, 1):
        cyl(name + "_c", 0.018, 0.2, (0.05 * q, -0.115, 0.085), P("#7a5cff", 0.4), g, rot=(1.25, 0, 0.55 * q), verts=14)
    sphere(name + "_b", 0.026, (0, -0.2, 0.07), P(c2, 0.3), g, seg=14)
    return g


def planeta(name):
    g = empty(name, (MU, 0, 1.6))
    sphere(name + "_a", 1.15, (0, 0, 0), P("#2f8fe8", 0.35), g, seg=48)
    rr = random.Random(4)
    for x, y, z, s in ((-0.75, -0.6, 0.62, 0.42), (0.68, -0.62, 0.7, 0.36), (0.85, -0.55, -0.45, 0.42), (-0.7, -0.66, -0.62, 0.4), (0.0, -0.5, 1.05, 0.3), (0.05, -0.62, -1.0, 0.34)):
        n = math.sqrt(x * x + y * y + z * z) / 1.0
        for k in range(3):
            sphere(name + "_t", s * (0.95 - 0.2 * k), (x / n + rr.uniform(-0.14, 0.14), y / n * 0.92, z / n + rr.uniform(-0.14, 0.14)), P("#3fc25a", 0.7), g, scale=(1.1, 0.42, 0.85), seg=20)
    pup = []
    for q in (-1, 1):
        sphere(name + "_o", 0.27, (0.33 * q, -1.02, 0.16), P("#ffffff", 0.15), g, scale=(1, 0.42, 1.2), seg=28)
        pup.append(sphere(name + "_u", 0.105, (0.33 * q, -1.14, 0.14), P("#14141b", 0.1), g, scale=(1, 0.4, 1.1), seg=20))
        sphere(name + "_g", 0.034, (0.33 * q + 0.04, -1.185, 0.2), C.glow("#ffffff", 1.5), g, seg=10)
        box(name + "_ce", (0.34, 0.07, 0.07), (0.35 * q, -1.12, 0.58), P("#14361d", 0.6), g, rot=(0, 0.35 * q, 0), bevel=0.03)
    b = empty(name + "_boca", (0, -1.1, -0.42), g)
    sphere(name + "_b", 0.24, (0, 0, 0), P("#4a1018", 0.5), b, scale=(1.15, 0.3, 0.9), seg=26)
    sphere(name + "_l", 0.14, (0, -0.05, -0.09), P("#ff6b81", 0.4), b, scale=(1.1, 0.3, 0.6), seg=20)
    return g, b


def set_mundo():
    g = empty("mundo", (MU, 0, 0))
    box("mu_f", (40, 0.1, 30), (0, 9, 2), C.glow("#140f3d", 0.7), g)
    rr = random.Random(9)
    for k in range(70):
        sphere("mu_e", rr.uniform(0.025, 0.075), (rr.uniform(-8, 8), 8.5, rr.uniform(-7, 12)), C.glow("#fff6cf", 2.2), g, seg=8)
    C.area_light("mu_luz", (MU - 2.2, -4.5, 4.5), 3.5, 420, "#fff4e0", rot=(0.85, 0, -0.45))
    sir = []
    for q in (-1, 1):
        s = empty(f"sirena{q}", (0.98 * q, -0.15, 2.92), g)
        cyl("si_b", 0.2, 0.1, (0, 0, 0), P("#2a2d38", 0.4), s, verts=22)
        sphere("si_c", 0.18, (0, 0, 0.1), C.glow("#ff2436", 2.4), s, scale=(1, 1, 1.15), seg=20)
        ray = empty("si_r", (0, 0, 0.14), s)
        for w in (0, 1):
            box("si_h", (0.34, 0.03, 0.1), (0.4 * (1 if w else -1), -0.02, 0), C.glow("#ff5a66", 2.0), ray, bevel=0.01)
        sir.append(ray)
    return sir


def set_lab():
    g = C.room("lab", (LAB, 0, 0), (8, 6.4, 4.2), wall="#5b6f9c", floor=C.floor_tiles("#dfe8f5", "#8fa3c8"), wainscot="#2b3a55")
    C.area_light("lab_luz", (LAB, -3.1, 3.8), 4.0, 74, "#eaf2ff", rot=(0.9, 0, 0))
    cyl("lab_b", 1.15, 0.3, (0, 1.6, 0.15), C.metal("#9fb0c8", 0.3), g, verts=40)
    torus("lab_r", 1.15, 0.05, (0, 1.6, 0.3), "#ffd23f", g)
    tr = empty("gran3", (0, 1.6, 1.62), g)
    C.text("g3_s", "3", (0.07, 0.16, -0.05), 2.9, "#5a0a14", tr, depth=0.16)
    C.text("g3", "3", (0, 0, 0), 2.9, "#ff3b4e", tr, emit=0.8, depth=0.16)
    for a in (0.62, -0.62):                                           # cadenas cruzadas
        c = empty("cad", (0, -0.32, 0.0), tr)
        c.rotation_euler = (0, a, 0)
        for k in range(15):
            torus("cad_e", 0.1, 0.028, (-1.33 + 0.19 * k, 0, 0), "#c9d2de", c, rot=(PI / 2 if k % 2 else 0, 0, 0), major=18, minor=8, rough=0.25)
    box("cand", (0.42, 0.16, 0.36), (0, -0.44, -0.02), C.metal("#ffcf4a", 0.25), tr, bevel=0.05)
    torus("cand_a", 0.14, 0.035, (0, -0.44, 0.2), "#dfe4ea", tr, rot=(PI / 2, 0, 0), rough=0.25)
    sphere("cand_o", 0.045, (0, -0.53, 0.0), P("#1b1530", 0.4), tr, seg=12)
    for q in (-1, 1):
        box("lab_p", (1.5, 0.05, 1.25), (2.75 * q, 3.03, 2.3), P("#16382c", 0.8), g, bevel=0.02)
        box("lab_pm", (1.62, 0.03, 1.37), (2.75 * q, 3.05, 2.3), LK.wood("#c98645", "#9c5f2b", 2.0), g, bevel=0.02)
    C.text("lab_t1", "1  2  ?", (-2.75, 2.98, 2.42), 0.42, "#ffffff", g, depth=0.004)
    C.text("lab_t2", "2 + 1 = ?", (2.75, 2.98, 2.42), 0.32, "#ffffff", g, depth=0.004)
    C.text("lab_t3", "¡PELIGRO!", (2.75, 2.98, 2.02), 0.22, "#ffd23f", g, depth=0.004)
    return tr


def set_campo():
    g = empty("campo", (CA, 0, 0))
    box("ca_p", (60, 44, 0.1), (0, 12, -0.05), P("#59c25e", 0.95), g)
    box("ca_c", (60, 2.6, 0.03), (0, 5.4, 0.015), P("#cfc6b4", 0.9), g)
    casas = []
    for k, (x, y, c, t) in enumerate(((-4.6, 8.2, "#ffd166", "#e8322e"), (0.3, 9.4, "#7ec8f0", "#2f6fdc"), (5.0, 8.0, "#ffb3cf", "#7a5cff"), (-9.5, 9.5, "#c7f0c2", "#ff7b1c"), (9.8, 9.6, "#ffe2b8", "#2eae5a"))):
        h = empty(f"casa{k}", (x, y, 0), g)
        box("cs", (3.2, 2.6, 2.2), (0, 0, 1.1), P(c, 0.8), h, bevel=0.04)
        for q in (-1, 1):
            box("cs_t", (2.3, 3.0, 0.16), (0.88 * q, 0, 2.72), P(t, 0.7), h, rot=(0, 0.58 * q, 0), bevel=0.03)
            box("cs_v", (0.6, 0.06, 0.6), (0.95 * q, -1.32, 1.3), C.glow("#bfe9ff", 0.7), h, bevel=0.02)
        box("cs_p", (0.62, 0.08, 1.25), (0, -1.32, 0.62), P("#8a5a34", 0.6), h, bevel=0.02)
        casas.append(h)
    for x, y in ((-2.4, 6.9), (2.7, 7.1), (7.4, 7.0), (-7.0, 7.4)):
        C.tree("arb", (CA + x, y, 0), h=2.6, s=0.9, seed=int(abs(x) * 10))
    s = LK_sol = bpy.data.lights.new("sol_ca", "AREA")
    s.energy, s.size, s.color = 900, 9, (1.0, 0.95, 0.85)
    o = link(bpy.data.objects.new("sol_ca", s))
    o.location, o.rotation_euler = (CA - 4, -7, 9), (0.75, 0, -0.42)
    return casas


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
    hoja = HO.set_sala(antes, despues)
    KO = set_cocina()
    sirenas = set_mundo()
    pla, plab = planeta("pla")
    set_lab()
    casas = set_campo()
    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    ma = R2.make("maestra", FAR, scale=1.05, name="Mama")
    pa = R2.make("papa_jc", FAR, scale=1.0, name="Papa")
    hi = R2.make("hijo_jc", FAR, scale=0.62, name="Hijo")
    abu = R2.make("abuela", FAR, scale=0.95, name="Abuela")
    s1 = R2.make("cient1", FAR, scale=1.0, name="Cient1")
    s2 = R2.make("cient2", FAR, scale=0.95, name="Cient2")
    avs = (jc, jn, ma, pa, hi, abu, s1, s2)

    n1, n2, nh = numero("n1", "1"), numero("n2", "2"), numero("nh", "2½", 0.72, "#ff7b1c")
    dudas = [numero(f"du{k}", c, 0.5, col) for k, (c, col) in enumerate((("?", "#ff4f8b"), ("3", "#ffd23f"), ("?", "#4fd1ff")))]
    gotas = []
    for k in range(2):
        g = empty(f"sudor{k}", FAR)
        g["s0"] = 1.0
        sphere("su", 0.05, (0, 0, 0), P("#5cc8ff", 0.06), g, scale=(0.8, 0.8, 1.35), seg=16)
        gotas.append(g)
    cg, cm = chancla("chg"), chancla("chm", "#2f9be8", "#ffffff")     # la gigante y la de la abuela
    cg["s0"], cm["s0"] = 8.0, 1.0
    som = empty("sombra_ch", FAR)
    som["s0"] = 1.0
    cyl("som", 1.0, 0.012, (0, 0, 0), P("#2f7a3a", 0.95), som, verts=40)
    cel = empty("cel", FAR)
    cel["s0"] = 1.0
    box("cel_c", (0.19, 0.035, 0.38), (0, 0, 0), P("#15161d", 0.25), cel, bevel=0.02)
    box("cel_p", (0.165, 0.01, 0.34), (0, 0.02, 0), C.glow("#8fdcff", 1.2), cel)
    sphere("cel_l", 0.025, (0.05, -0.02, 0.13), P("#4a5060", 0.15), cel, seg=12)
    ti = empty("tina", FAR)                                           # platón con espuma y pila de platos
    ti["s0"] = 1.0
    cyl("ti_c", 0.42, 0.26, (0, 0, 0.13), P("#2f6fdc", 0.3), ti, verts=34)
    rr = random.Random(2)
    for k in range(22):
        a, r = rr.uniform(0, 6.28), rr.uniform(0, 0.36)
        sphere("ti_e", rr.uniform(0.06, 0.12), (r * math.cos(a), r * math.sin(a), 0.27 + rr.uniform(0, 0.06)), P("#ffffff", 0.25), ti, seg=14)
    for k in range(9):
        cyl("ti_p", 0.2, 0.022, (0.72, 0.02 * (k % 2), 0.03 + 0.034 * k), P(("#ffffff", "#d8ecff")[k % 2], 0.15), ti, verts=30)
    pla_t = empty("plato_t", FAR)
    pla_t["s0"] = 1.0
    cyl("pt_c", 0.21, 0.03, (0, 0, 0), P("#ffffff", 0.12), pla_t, rot=(PI / 2, 0, 0), verts=34)
    torus("pt_r", 0.15, 0.008, (0, -0.02, 0), "#8fc7ff", pla_t, rot=(PI / 2, 0, 0))
    per = empty("periodico", FAR)
    per["s0"] = 1.0
    for q in (-1, 1):
        box("per_h", (0.36, 0.015, 0.5), (0.175 * q, 0, 0), "#f4f1e6", per, rot=(0, 0, 0.18 * q))
        for k in range(5):
            box("per_l", (0.27, 0.004, 0.022), (0.175 * q, -0.022 + 0.0 * q, 0.0 - 0.055 * k), "#8a93a5", per, rot=(0, 0, 0.18 * q))
    C.text("per_t", "NOTICIAS", (0, -0.05, 0.13), 0.1, "#1b1530", per, depth=0.003)
    jug = empty("juguetes", FAR)
    jug["s0"] = 1.0
    for k, (x, y, z) in enumerate(((0, 0, 0), (0.22, 0.03, 0), (0.1, 0.02, 0.2), (-0.32, -0.1, 0), (0.5, -0.15, 0))):
        box("ju", (0.19,) * 3, (x, y, z + 0.1), P(("#e8322e", "#2f6fdc", "#ffd23f", "#2eae5a", "#ff7b1c")[k], 0.35), jug, bevel=0.03, rot=(0, 0, 0.3 * k))

    props = [antes, despues, n1, n2, nh, cg, cm, som, cel, ti, pla_t, per, jug, KO["cuentas"], KO["trono"], KO["balde"], KO["esc"], KO["plato"], KO["hoja_papa"], KO["hoja_jc"]] + dudas + gotas
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl, cu = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu
    L = lambda x: SA + x

    def brotan(g, f, loc, s=1.0):
        """El número salta a escena con rebote."""
        key(g, "location", f, loc, interp="CONSTANT")
        key(g, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        for df, v in ((0, 0.3), (3, 1.3), (6, 0.92), (9, 1.0)):
            key(g, "scale", f + df, (v * s,) * 3, interp="LINEAR")
        for q in range(4):
            key(g, "rotation_euler", f + 3 + 4 * q, (0, 0.12 * (1 if q % 2 else -1) * (1 - q / 4), 0))

    def suda(g, f, x, y, z, dur=16):
        key(g, "location", f, (x, y, z), interp="LINEAR")
        key(g, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        key(g, "scale", f, (0.4,) * 3, interp="LINEAR")
        key(g, "scale", f + 5, (1.1,) * 3, interp="LINEAR")
        key(g, "location", f + 5, (x, y, z - 0.02), interp="LINEAR")
        key(g, "location", f + dur, (x + 0.02, y, z - 0.42), interp="LINEAR")
        key(g, "scale", f + dur, (0, 0, 0), interp="CONSTANT")

    def dedo(a, f0, f1, golpe=()):
        """Brazo arriba que marca cada número."""
        brazo(a, 1, f0, (-2.55, 0, 0.12))
        for q in golpe:
            for df, v in ((-3, -2.55), (0, -2.95), (4, -2.45), (8, -2.6)):
                if f0 <= q + df < f1:
                    key(a.shoulders[1], "rotation_euler", q + df, (v, 0, 0.12))

    def al_telefono(a, f0, x, y, yaw, face, z=0.0):
        pon(a, f0, x, y, yaw, face, z=z)
        if a is ma:
            brazo(a, 1, f0, (-2.35, 0, -0.12))
            con(cel, f0, (x + 0.5, y - 0.72, d.HZ[a] - 0.12))
            key(cel, "rotation_euler", f0, (0.15, 0.1, 0.5), interp="CONSTANT")
        else:
            brazo(a, 1, f0, (-2.35, 0, 0.0))
            con(cel, f0, (x + 0.52, y - 0.16, d.HZ[a] - 0.08 + z))
            key(cel, "rotation_euler", f0, (0.1, 0.1, 0.95), interp="CONSTANT")

    def cocina(f0, papa=True):
        for o in ("plato", "hoja_jc" if not papa else "hoja_papa"):
            if not papa:
                con(KO[o], f0)

    A = J["at"]
    W = {w["w"]: 0 for w in ()}
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))

    def palabra(f0, f1, p, n=0):
        """Fotograma en que se dice la palabra dentro del plano."""
        c = [q["f"] for q in tl["captions"] if q["w"].lower().strip("¡!¿?.…,").startswith(p) and f0 - 3 <= q["f"] < f1]
        return max(f0 + 1, c[n]) if len(c) > n else f0 + 4

    DE = ("veinte", "cuenta", "pregunta", "duda", "idea", "llama", "fin")
    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        key(hoja, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        con(despues if name in DE else antes, f0)
        if name in ("uno", "cuenta"):                                 # mismo encuadre, veinte años después
            a, h = (ma, jn) if name == "uno" else (jc, hi)
            k = 1.0 if a is ma else 0.8
            x, y, z = L(-0.25), -0.35, d.HZ[a]
            pon(a, f0, x, y, -0.05, "shout")
            q1 = palabra(f0, f1, "uno")
            golpes = [q1] + ([palabra(f0, f1, "dos")] if a is jc else [])
            dedo(a, f0, f1, golpes)
            brazo(a, 0, f0, (0.25, 0.55, 0))
            nx = (x - 0.42, y - 0.6, z * 0.72) if a is ma else (x - 0.86 * k, y - 0.05, z * 0.74)
            brotan(n1, q1, nx, 0.8)
            if a is jc:
                key(n1, "scale", golpes[1] - 1, (0, 0, 0), interp="CONSTANT")
                brotan(n2, golpes[1], nx, 0.8)
            if a is ma:
                pon(h, f0, L(0.6), 0.12, -0.3, "wow")
                h.look(f0, yaw=-0.5, pitch=-0.15, dur=1)
                con(jug, f0, (L(0.45), -0.85, 0.03))
            else:
                d.sienta(h, f0, L(1.25), 0.1, -0.35, 0.03, "neutral")
                con(jug, f0, (L(0.85), -0.45, 0.03))
                brazo(h, 0, f0, (-1.0, 0, 0.2))
                brazo(h, 1, f0, (-1.0, 0, -0.2))
            pl(f0, f1, (x + 0.2, -3.75, z * 0.82), (x + 0.16, 0, z * 0.66), (x + 0.15, -3.1, z * 0.86), (x + 0.12, 0, z * 0.7), lens=27)
        elif name == "alarma":                                        # el niño se congela; detrás, el dedo
            pon(ma, f0, L(-0.75), 0.15, 0.15, "angry")
            dedo(ma, f0, f1)
            pon(jn, f0, L(0.55), -0.95, -0.1, "wow")
            jn.look(f0, yaw=-0.7, pitch=-0.1, dur=1)
            jn.look(T(0.4), yaw=0.0, pitch=0.0, dur=4)
            jn.face(T(0.42), "panico")
            brazo(jn, 0, f0, (-0.9, 0, 0.3))
            brazo(jn, 1, f0, (-0.9, 0, -0.3))
            con(jug, f0, (L(0.95), -1.0, 0.03))
            pl(f0, f1, (L(0.15), -3.7, 1.3), (L(-0.05), 0, 1.0), (L(0.3), -3.1, 1.2), (L(0.15), 0, 0.98), lens=27)
        elif name == "planeta":
            for q in range(f0, f1, 2):                                # tiembla de miedo
                s = 1 if ((q - f0) // 2) % 2 else -1
                key(pla, "location", q, (MU + 0.05 * s, 0, 1.6 + 0.02 * s), interp="LINEAR")
                key(plab, "scale", q, (1 + 0.1 * s, 1, 1 + 0.18 * s), interp="LINEAR")
            for i, r in enumerate(sirenas):
                key(r, "rotation_euler", f0, (0, 0, 0), interp="LINEAR")
                key(r, "rotation_euler", f1, (0, 0, 9.0 * (1 if i else -1)), interp="LINEAR")
            suda(gotas[0], T(0.15), MU + 0.85, -0.95, 2.2, 18)
            suda(gotas[1], T(0.55), MU - 0.85, -0.95, 2.2, 18)
            pl(f0, f1, (MU + 0.3, -5.6, 1.8), (MU, 0, 1.72), (MU + 0.1, -4.2, 1.65), (MU, 0, 1.68), lens=28)
        elif name in ("dosm", "medio"):                               # pista: mira de reojo y suda
            x, y = L(-0.25), 0.0
            pon(ma, f0, x, y, 0.0, "angry")
            n, p = (n2, "dos") if name == "dosm" else (nh, "medio")
            q1 = palabra(f0, f1, p)
            dedo(ma, f0, f1, [q1])
            ma.face(max(f0 + 1, q1 - 5), "shout")
            brazo(ma, 0, f0, (0.25, 0.55, 0))
            brotan(n, q1, (x - 0.12, y - 0.1, d.HZ[ma] + 0.66), 0.8 if name == "medio" else 0.9)
            e = min(q1 + 9, f1 - 8)
            ma.look(e, yaw=-0.35 if name == "dosm" else 0.4, pitch=0.05, dur=4)
            ma.face(e + 1, "worried")
            suda(gotas[0], e, x + 0.37, y - 0.36, d.HZ[ma] - 0.1)
            if name == "medio":
                suda(gotas[1], e + 5, x - 0.36, y - 0.36, d.HZ[ma] - 0.12)
            cu(ma, f0, f1, x, y, 0.0, d=2.6, side=-0.14, push=0.3, lens=27, baja=0.24)
        elif name == "lab":
            pon(jn, f0, LAB - 0.85, -0.9, PI + 0.4, "wow")
            jn.look(f0, pitch=-0.35, dur=1)
            pl(f0, f1, (LAB + 0.35, -4.4, 1.15), (LAB - 0.12, 1.4, 1.4), (LAB + 0.2, -3.7, 1.0), (LAB - 0.1, 1.4, 1.5), lens=25)
        elif name == "ciencia":
            pon(s1, f0, LAB - 0.8, -0.35, 0.25, "worried")
            pon(s2, f0, LAB + 0.8, -0.35, -0.25, "worried")
            for a, q in ((s1, 1), (s2, -1)):
                a.look(f0, yaw=0.5 * q, dur=1)
                pose(a, f0, "reach" if False else "jarras")
                for i in (0, 1):
                    brazo(a, i, T(0.42), (-0.75, 0.32 if i == 0 else -0.32, 0), dur=5)
                a.look(T(0.45), yaw=0.0, dur=5)
                a.face(T(0.5), "sheepish")
            pl(f0, f1, (LAB, -4.3, 1.9), (LAB, 0, 1.55), (LAB, -3.8, 1.9), (LAB, 0, 1.58), lens=26)
        elif name in ("cielo", "chancla"):
            x = CA
            pon(jn, f0, x - (0.1 if name == "cielo" else 0.75), 0.0, 0.0, "wow")
            con(som, f0, (x + 0.35, 2.3, 0.05))
            if name == "cielo":
                jn.look(f0, yaw=0.2, pitch=-0.45, dur=1)
                jn.face(T(0.6), "panico")
                con(cg, f0, (x + 0.5, 6.0, 7.6))
                key(cg, "location", f0, (x + 1.0, 6.5, 8.6), interp="LINEAR")
                key(cg, "location", f1, (x + 0.55, 3.0, 4.3), interp="LINEAR")
                key(cg, "rotation_euler", f0, (1.35, 1.1, 0), interp="LINEAR")
                key(cg, "rotation_euler", f1, (1.45, 0.15, 0), interp="LINEAR")
                key(som, "scale", f0, (0.4, 0.5, 1), interp="LINEAR")
                key(som, "scale", f1, (1.0, 1.6, 1), interp="LINEAR")
                pl(f0, f1, (x + 0.1, -2.7, 0.55), (x + 0.12, 0.8, 1.55), (x + 0.1, -2.35, 0.5), (x + 0.15, 0.8, 1.6), lens=22)
            else:
                g = max(f0 + 6, f0 + round(0.24 * 30))
                con(cg, f0, (x + 0.55, 2.9, 4.2))
                key(cg, "location", f0, (x + 0.55, 2.9, 4.2), interp="LINEAR")
                key(cg, "rotation_euler", f0, (1.45, 0.15, 0), interp="LINEAR")
                key(cg, "location", g, (x + 0.6, 2.4, 1.55), interp="LINEAR")
                for k in range(6):                                    # clavada de punta, vibrando
                    key(cg, "rotation_euler", g + 3 * k, (1.4, 0.12 + 0.13 * (1 if k % 2 else -1) * (1 - k / 6), 0), interp="LINEAR")
                key(som, "scale", f0, (1.0, 1.6, 1), interp="CONSTANT")
                jn.face(f0, "panico")
                for df, z in ((0, 0.0), (5, 0.75), (10, 0.0), (13, 0.18), (16, 0.0)):
                    key(jn.root, "location", g + df, z, index=2, interp="LINEAR")
                for i, w in ((0, 1), (1, -1)):
                    brazo(jn, i, g, (0, 2.4 * w, 0))
                for c in casas:
                    zz = 0.0
                    for df, z in ((0, zz), (4, 0.45), (8, 0), (11, 0.12), (14, 0)):
                        key(c, "location", g + df, z, index=2, interp="LINEAR")
                d.puf(g, x + 1.5, 1.6, 0.4, 0, 1.0)
                d.puf(g, x - 0.95, 1.8, 0.4, 1, 1.0)
                pl(f0, f1, (x + 0.1, -4.5, 1.5), (x + 0.05, 1.2, 1.5), (x + 0.05, -4.1, 1.4), (x + 0.05, 1.2, 1.45), lens=24)
        elif name in ("otros", "abuela"):
            x = L(2.55)
            if name == "otros":
                pon(jn, f0, L(1.45), 0.2, 2.2, "worried")
                jn.look(f0, yaw=0.0, dur=1)
                jn.look(T(0.3), yaw=-1.0, dur=4)
                for q in range(T(0.05), f1 - 1, 3):                   # alguien golpea
                    key(hoja, "rotation_euler", q, (0, 0, 0.05 * (1 if (q // 3) % 2 else 0)), interp="LINEAR")
                pl(f0, f1, (L(1.25), -2.7, 1.35), (L(1.95), 2.4, 1.25), (L(1.4), -2.2, 1.35), (L(2.05), 2.4, 1.28), lens=26)
            else:
                key(hoja, "rotation_euler", f0, (0, 0, 0.1), interp="LINEAR")
                key(hoja, "rotation_euler", f0 + 6, (0, 0, 1.8), interp="CONSTANT")
                pon(abu, f0, x - 0.08, 2.15, -0.05, "angry")
                brazo(abu, 0, f0, (0.25, 0.55, 0))
                brazo(abu, 1, f0, (-2.35, 0, 0.0))
                key(abu.root, "location", f0, (x - 0.08, 2.75, 0))
                key(abu.root, "location", T(0.35), (x - 0.08, 1.75, 0))
                con(cm, f0, (x + 0.5, 1.05, 1.95))
                key(cm, "scale", f0, (1.35,) * 3, interp="CONSTANT")
                key(cm, "location", f0, (x + 0.4, 2.1, 1.98))
                key(cm, "location", T(0.35), (x + 0.4, 1.1, 1.98))
                key(cm, "rotation_euler", f0, (PI / 2, 0.2, 0), interp="CONSTANT")
                d.puf(f0 + 2, x - 0.75, 1.5, 0.35, 0, 0.8)
                d.puf(f0 + 2, x + 0.75, 1.5, 0.35, 1, 0.8)
                pl(f0, f1, (x - 0.35, -1.9, 0.75), (x, 1.9, 1.35), (x - 0.25, -1.35, 0.8), (x, 1.9, 1.42), lens=25)
        elif name == "papa":                                          # en el sofá… y ya no está
            q = T(0.75)
            d.sienta(pa, f0, L(0.55), 0.45, 0.0, 0.54, "neutral")
            for i, w in ((0, 1), (1, -1)):
                brazo(pa, i, f0, (-1.2, 0, 0.12 * w))
            con(per, f0, (L(0.55), -0.6, 1.12))
            pa.look(f0, pitch=0.2, dur=1)
            pa.look(T(0.4), pitch=0.0, yaw=0.0, dur=3)
            pa.face(T(0.4), "panico")
            key(per, "location", T(0.42), (L(0.55), -0.6, 1.12), interp="LINEAR")
            key(per, "location", T(0.75), (L(0.55), -0.6, 1.0), interp="LINEAR")
            key(per, "location", T(1.25), (L(0.5), -0.5, 0.06), interp="LINEAR")
            key(per, "rotation_euler", q, (0, 0, 0), interp="LINEAR")
            key(per, "rotation_euler", T(1.25), (-1.45, 0, 0.4), interp="CONSTANT")
            key(pa.root, "scale", q, (0, 0, 0), interp="CONSTANT")
            d.puf(q, L(0.55), 0.1, 1.0, 0, 1.25)
            pl(f0, f1, (L(0.35), -3.5, 1.45), (L(0.5), 0.6, 1.0), (L(0.4), -3.0, 1.45), (L(0.52), 0.6, 1.02), lens=27)
        elif name in ("platos", "caso"):
            x, y = COC + 0.6, 1.0
            pon(pa, f0, x, y, 0.0, "determined" if name == "platos" else "worried")
            con(ti, f0, (x - 0.12, 0.05, 0.78))
            con(pla_t, f0, (x, 0.12, 1.42))
            for q in range(f0, f1, 3 if name == "platos" else 7):
                s = 1 if ((q - f0) // (3 if name == "platos" else 7)) % 2 else -1
                key(pa.shoulders[0], "rotation_euler", q, (-1.3 + 0.12 * s, 0, 0.42), interp="LINEAR")
                key(pa.shoulders[1], "rotation_euler", q, (-1.3 - 0.12 * s, 0, -0.42), interp="LINEAR")
                key(pla_t, "rotation_euler", q, (0.1, 0.35 * s, 0), interp="LINEAR")
                key(pla_t, "location", q, (x + 0.03 * s, 0.08, 1.38 + 0.04 * s), interp="LINEAR")
            if name == "platos":
                pa.look(f0, pitch=0.2, dur=1)
                pl(f0, f1, (x + 0.35, -3.3, 1.8), (x + 0.1, 1.0, 1.3), (x + 0.2, -2.7, 1.8), (x + 0.05, 1.0, 1.4), lens=26)
            else:
                pa.look(f0, yaw=-0.45, dur=1)
                pa.look(T(0.45), yaw=0.0, dur=4)
                pa.face(T(0.5), "sheepish")
                suda(gotas[0], T(0.3), x + 0.36, y - 0.36, d.HZ[pa] - 0.1)
                cu(pa, f0, f1, x, y, 0.0, d=2.4, side=0.05, push=0.35, lens=29, baja=0.3)
        elif name == "corre":
            pon(ma, f0, L(-1.05), 0.0, 0.35, "angry")
            pose(ma, f0, "jarras")
            ma.look(f0, yaw=0.35, pitch=0.2, dur=1)
            n = T(0.85)
            jn.move(f0, n, (L(2.5), 0.1, 0), (L(0.15), -0.35, 0), gait="run")
            jn.face(f0, "panico")
            pon(jn, n + 1, L(0.15), -0.35, -0.3, "sheepish")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (0, 2.2 * w, 0))
            brazo(jn, 0, n + 1, (0, 0, 0))
            brazo(jn, 1, n + 1, (-2.3, 0, 0.75))
            jn.look(n + 2, yaw=-0.35, pitch=-0.25, dur=3)
            ma.face(n + 5, "smile")
            pl(f0, f1, (L(0.35), -3.7, 1.55), (L(0.2), 0, 1.05), (L(-0.25), -3.2, 1.55), (L(-0.42), 0, 1.15), lens=26)
        elif name in ("veinte", "pregunta"):
            hx, hy = L(0.95), -0.55
            d.sienta(hi, f0, hx, hy, -0.2 if name == "veinte" else -0.1, 0.03, "smile" if name == "veinte" else "neutral")
            con(jug, f0, (hx - 0.42, hy - 0.62, 0.03))
            for i, w in ((0, 1), (1, -1)):
                brazo(hi, i, f0, (-1.0, 0, 0.25 * w))
            if name == "veinte":
                pon(jc, f0, L(-0.65), 0.1, 0.35, "angry")
                pose(jc, f0, "jarras")
                jc.look(f0, yaw=0.3, pitch=0.25, dur=1)
                jc.look(T(1.4), yaw=0.0, pitch=0.0, dur=6)
                hi.look(f0, pitch=0.35, dur=1)
                d.agita(hi, T(0.3), f1, amp=0.18, base=-1.0, paso=6)
                pl(f0, f1, (L(0.35), -4.1, 1.65), (L(0.12), 0, 0.88), (L(0.15), -3.4, 1.5), (L(0.08), 0, 0.92), lens=27)
            else:
                hi.look(f0, yaw=-0.45, pitch=-0.3, dur=1)
                hi.look(T(0.9), yaw=-0.1, pitch=-0.1, dur=6)
                key(hi.neck, "rotation_euler", T(0.4), 0.0, index=1)
                key(hi.neck, "rotation_euler", T(0.65), 0.22, index=1)
                hi.face(T(1.45), "smile")
                pl(f0, f1, (hx - 0.15, hy - 2.3, 1.15), (hx, hy, 0.78), (hx - 0.1, hy - 1.75, 1.08), (hx, hy, 0.82), lens=29)
        elif name in ("duda", "idea"):
            x, y = L(-0.25), 0.0
            pon(jc, f0, x, y, 0.0, "angry" if name == "duda" else "worried")
            brazo(jc, 0, f0, (0.25, 0.55, 0))
            if name == "duda":
                dedo(jc, f0, f1)
                con(n2, f0, (x - 0.52, y - 0.1, 1.2))
                key(n2, "scale", f0, (0.75,) * 3, interp="CONSTANT")
                key(n2, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
                key(n2, "location", T(0.75), (x - 0.52, y - 0.1, 1.2), interp="LINEAR")
                key(n2, "location", T(1.05), (x - 0.55, y - 0.25, 0.27), interp="CONSTANT")   # el número se cae
                jc.face(T(0.35), "wow")
                key(jc.shoulders[1], "rotation_euler", T(0.8), (-2.55, 0, 0.12))
                key(jc.shoulders[1], "rotation_euler", T(1.35), (-1.6, 0, 0.12))
                cu(jc, f0, f1, x, y, 0.0, d=2.3, side=-0.08, push=0.4, lens=28, baja=0.28)
            else:
                brazo(jc, 0, f0, (0, 0, 0))
                brazo(jc, 1, f0, (-2.2, 0, 0.55))
                jc.look(f0, yaw=-0.3, pitch=-0.2, dur=1)
                jc.look(T(0.6), yaw=0.35, pitch=-0.15, dur=7)
                jc.look(T(1.1), yaw=0.0, pitch=0.0, dur=5)
                jc.face(T(1.1), "sheepish")
                for k, (g, dx, dz) in enumerate(zip(dudas, (-0.68, 0.0, 0.7), (1.62, 2.14, 1.62))):
                    brotan(g, T(0.2 + 0.3 * k), (x + dx, y + 0.1, dz), 0.8)
                cu(jc, f0, f1, x, y, 0.0, d=2.75, side=0.0, push=0.25, lens=27, baja=0.08)
        elif name == "llama":                                         # escondido detrás del sofá
            x, y = L(-0.25), 2.0
            al_telefono(jc, f0, x, y, 0.0, "worried", z=-0.28)
            jc.look(f0, yaw=-0.45, dur=1)
            jc.look(T(0.6), yaw=0.35, dur=5)
            jc.look(T(1.1), yaw=0.0, dur=5)
            d.sienta(hi, f0, L(0.62), 0.45, -0.1, 0.54, "smile")
            hi.look(T(0.7), yaw=-0.9, pitch=-0.1, dur=6)
            hi.face(T(1.3), "happy")
            pl(f0, f1, (L(0.15), -2.7, 1.6), (L(0.08), 1.6, 1.15), (L(0.1), -2.0, 1.6), (L(0.05), 1.6, 1.2), lens=28)
        elif name in ("mamatel", "regano", "unomas"):
            x, y = COC - 0.75, 0.6
            if name == "unomas":
                pon(ma, f0, x, y, 0.0, "shout")
                q1 = palabra(f0, f1, "uno")
                dedo(ma, f0, f1, [q1])
                brazo(ma, 0, f0, (0.25, 0.55, 0))
                brotan(n1, f0 + 1, (x - 0.37, y - 0.55, d.HZ[ma] * 0.83), 0.7)
                cu(ma, f0, f1, x, y, 0.0, d=2.4, side=-0.12, push=0.4, lens=28, baja=0.28)
            else:
                al_telefono(ma, f0, x, y, 0.0, "laugh" if name == "mamatel" else "smile")
                if name == "mamatel":
                    ma.look(T(0.6), yaw=-0.25, dur=6)
                    ma.face(T(0.65), "happy")
                    d.agita(ma, f0, T(0.6), idx=(0,), amp=0.12, base=-0.5, paso=4)
                else:
                    ma.face(T(0.22), "angry")
                    ma.look(f0, yaw=-0.3, dur=1)
                    ma.look(T(0.2), yaw=0.0, dur=3)
                    brazo(ma, 0, f0, (0.25, 0.55, 0))
                cu(ma, f0, f1, x + 0.12, y, 0.0, d=2.7, side=0.0, push=0.45, lens=28, baja=0.26)
        elif name in ("invento", "invento2"):                         # lo que no viste: ella también estaba asustada
            x, y = L(-0.45), -0.45
            pon(jn, f0, L(1.0), 1.75, 0.0, "worried", z=-0.05)
            jn.look(f0, yaw=-0.35, dur=1)
            pon(ma, f0, x, y, 0.1, "worried" if name == "invento" else "wow")
            if name == "invento":
                dedo(ma, f0, f1)
                brazo(ma, 0, f0, (-2.2, 0, -0.3))
                ma.look(f0, yaw=-0.35, dur=1)
                ma.look(T(0.4), yaw=0.35, dur=4)
                suda(gotas[0], f0 + 2, x + 0.37, y - 0.36, d.HZ[ma] - 0.1)
            else:
                q1 = palabra(f0, f1, "medio") - 4
                dedo(ma, f0, f1, [max(f0 + 4, q1)])
                brazo(ma, 0, f0, (0.25, 0.55, 0))
                brotan(nh, max(f0 + 3, q1), (x - 0.05, y - 0.05, d.HZ[ma] + 0.62), 0.75)
                ma.face(f0 + 5, "happy")
            pl(f0, f1, (L(0.05), -3.3, 1.7), (L(-0.12), 0, 1.55), (L(0.03), -3.0, 1.7), (L(-0.14), 0, 1.6), lens=27)
        elif name == "fin":
            key(hoja, "rotation_euler", f0, (0, 0, 1.8), interp="CONSTANT")
            m = f1 - 13
            c = f0 + round((m - f0) * 0.62)                           # rodea el sofá y sale por la puerta
            jc.move(f0, c, (L(-1.3), -0.95, 0), (L(2.35), -0.75, 0), gait="run")
            jc.move(c, m, (L(2.35), -0.75, 0), (L(2.55), 2.0, 0), gait="run")
            hi.move(f0 + 2, c + 8, (L(-2.4), -0.95, 0), (L(2.35), -0.75, 0), gait="run")
            hi.move(c + 8, m + 9, (L(2.35), -0.75, 0), (L(2.55), 1.7, 0), gait="run")
            jc.face(f0, "panico")
            hi.face(f0, "laugh")
            for i, w in ((0, 1), (1, -1)):
                brazo(jc, i, f0, (0, 2.3 * w, 0))
                brazo(hi, i, f0, (0, 2.3 * w, 0))
            key(jc.root, "scale", m + 3, (0, 0, 0), interp="CONSTANT")
            key(hi.root, "scale", m + 12, (0, 0, 0), interp="CONSTANT")
            d.puf(m + 2, L(2.55), 1.8, 0.8, 0, 0.9)
            pl(f0, f1, (L(1.3), -4.2, 1.35), (L(-0.75), -0.9, 0.9), (L(1.5), -3.6, 1.5), (L(2.35), 1.0, 0.95), lens=24)
        else:
            raise ValueError("plano sin escena: " + name)

    quien = {"m1": ma, "m2": ma, "m3": ma, "m4": ma, "m5": ma, "p1": pa, "j1": jn, "j2": jc, "j3": jc, "j4": jc, "h1": hi}
    d.cierra(END, quien, tl["lines"], ("sal_luz", "coc_luz", "lab_luz"), (hoja, pla, plab) + tuple(casas) + tuple(sirenas))
    return END
