"""EL PISO ES LAVA. Una sola sala (180) con «antes» y «después». El camino va de izquierda a derecha: alfombra → cojín → cojín → papá → baño."""
import json, math, os, random
import bpy
import isla_hogar as HO
from isla_hogar import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
SA = 180
R2.OUTFITS["hijo_jc"] = dict(R2.OUTFITS["nico"], skin="#8d5a3b", shirt=("stripes", "#2eae5a", "#ffffff"), sleeve=("stripes", "#2eae5a", "#ffffff"),
                             hair=("curly", "#17100c"), pants=("shorts", "#ff9f1c"))
X0, XA, XB, XP, XD, Y = -2.35, -1.2, -0.15, 1.0, 2.3, 0.35            # paradas del camino (x local)
HC = 0.24                                                            # altura de un cojín


def mat_lava():
    """Lava que fluye: costra oscura con grietas encendidas."""
    m, nt, b = LK._new("lava")
    v = LK._coord(nt, 1.0)
    n = LK._noise(nt, v, 1.25, 4, 0.55, dims="4D")
    w = n.inputs["W"]
    w.default_value = 0.0
    w.keyframe_insert("default_value", frame=1)
    w.default_value = 7.0
    w.keyframe_insert("default_value", frame=1200)
    c = LK._ramp(nt, n.outputs["Fac"], [(0.34, "#7a1002"), (0.44, "#d42a02"), (0.54, "#ff5a08"), (0.66, "#ffa51c"), (0.76, "#ffd84a")])
    nt.links.new(c, b.inputs["Base Color"])
    nt.links.new(c, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    LK._bump(nt, b, n.outputs["Fac"], 0.5, 0.12)
    LK._set(b, 0.45, 0.4)
    return m


def cojin(name, c, c2):
    g = empty(name, FAR)
    g["s0"] = 1.0
    sphere(name + "_c", 0.4, (0, 0, 0.12), P(c, 0.85), g, scale=(1.05, 0.95, 0.34), seg=30)
    box(name + "_b", (0.72, 0.64, 0.17), (0, 0, 0.12), P(c, 0.85), g, bevel=0.08)
    sphere(name + "_o", 0.05, (0, 0, 0.255), P(c2, 0.4), g, scale=(1, 1, 0.5), seg=14)
    for a in (-1, 1):
        for b in (-1, 1):
            sphere(name + "_p", 0.06, (0.36 * a, 0.32 * b, 0.12), P(c2, 0.6), g, seg=12)
    return g


def trapeador(name):
    """Origen en el piso. Palo inclinado hacia atrás y mechas de colores."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    cyl(name + "_p", 0.028, 1.45, (0, 0.13, 0.84), P("#ffd23f", 0.4), g, rot=(-0.17, 0, 0), verts=14)
    box(name + "_b", (0.34, 0.12, 0.1), (0, 0, 0.17), P("#2f6fdc", 0.3), g, bevel=0.03)
    for k in range(13):
        a = (k - 6) / 6
        cyl(name + "_m", 0.03, 0.26, (0.2 * a, -0.03 * (k % 2), 0.07), P("#ffffff" if k % 2 else "#cfe6ff", 0.9), g, rot=(0.35 * (1 if k % 2 else -1), 0.75 * a, 0), verts=10)
    return g


def balde(name):
    g = empty(name, FAR)
    g["s0"] = 1.0
    cyl(name + "_c", 0.24, 0.4, (0, 0, 0.2), P("#2f6fdc", 0.25), g, verts=30)
    torus(name + "_r", 0.245, 0.025, (0, 0, 0.4), "#1d4a90", g)
    cyl(name + "_a", 0.215, 0.02, (0, 0, 0.395), P("#bfe9ff", 0.05), g, verts=30)
    for k in range(7):
        sphere(name + "_e", 0.05 + 0.012 * (k % 3), (0.13 * math.cos(k * 0.9), 0.13 * math.sin(k * 0.9), 0.42), P("#ffffff", 0.15), g, seg=12)
    return g


def silla(name, c):
    g = empty(name, FAR)
    g["s0"] = 1.0
    w = LK.wood("#c98645", "#9c5f2b", 2.0)
    box(name + "_a", (0.72, 0.62, 0.08), (0, 0, 0.42), P(c, 0.5), g, bevel=0.03)
    box(name + "_r", (0.72, 0.07, 0.62), (0, 0.3, 0.78), w, g, bevel=0.03)
    for a in (-1, 1):
        for b in (-1, 1):
            box(name + "_p", (0.07, 0.07, 0.42), (0.3 * a, 0.25 * b, 0.21), w, g, bevel=0.01)
    return g


def set_casa(an, de):
    g = C.room("sal", (SA, 0, 0), (8.2, 6.4, 3.4), wall="#ffe2b8", floor=LK.wood("#d99a5b", "#b0713a", 2.0), wainscot="#4aa8a0")
    C.area_light("sal_luz", (SA, -3.1, 3.2), 4.0, 46, "#fff0d8", rot=(0.95, 0, 0))
    a, d = empty("an_s", (SA, 0, 0), an), empty("de_s", (SA, 0, 0), de)
    for q, c1, c2 in ((a, "#7a5cff", "#9a83ff"), (d, "#3f7fd9", "#5b98ec")):
        k = empty("sofa_g", (-0.9, 1.45, 0), q)
        HO.sofa(k, c1, c2)
    afiche(a, -2.3, 2.35, "#5b6cff", "#ffd23f")
    cuadro(a, -0.9, 2.4, "#bfe9ff", "#e85d75")
    cuadro(a, 0.45, 2.45, "#ffe3ec", "#8d5a3b", w=0.7, h=0.85)
    cuadro(d, -2.2, 2.4, "#ffe3ec", "#8d5a3b")
    cuadro(d, -0.8, 2.45, "#d8f5e0", "#f3c48c", w=0.95, h=0.8)
    cuadro(d, 0.5, 2.4, "#bfe9ff", "#e85d75", w=0.7, h=0.85)
    # la puerta del baño, la meta
    box("pu_m", (1.5, 0.1, 2.75), (XD, 3.06, 1.37), "#ffffff", g, bevel=0.02)
    ho = empty("hoja_bano", (XD + 0.62, 2.97, 0), g)
    hoja_puerta(ho, ("#6fb0e8", "#4b8fce"), ("#4b8fce", "#33689c"))
    box("le_b", (1.1, 0.06, 0.36), (XD, 2.93, 2.98), P("#1d3a8a", 0.4), g, bevel=0.03)
    C.text("le_t", "BAÑO", (XD, 2.89, 2.98), 0.27, "#ffffff", g, emit=1.2, depth=0.01)
    box("tap_b", (1.25, 0.6, 0.05), (XD, 2.45, 0.055), P("#ffffff", 0.95), g, bevel=0.02)
    for q, c1, c2 in ((a, "#e8322e", "#ffe3b0"), (d, "#2eae5a", "#eafbe0")):      # la alfombra: zona segura
        box("alf", (1.15, 1.5, 0.05), (X0 - 0.1, Y - 0.1, 0.06), LK.checker(c1, c2, 5.0, 0.9), q, bevel=0.015)
    rr = random.Random(5)
    for k in range(5):
        box("jug", (0.2,) * 3, (rr.uniform(-3.7, -3.2), rr.uniform(-0.6, 1.6), 0.13), P(("#e8322e", "#2f6fdc", "#2eae5a", "#ffd23f")[k % 4], 0.35), a, bevel=0.03, rot=(0, 0, rr.uniform(0, 3)))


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
    set_casa(antes, despues)
    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    ma = R2.make("maestra", FAR, scale=1.05, name="Mama")
    pa = R2.make("papa_jc", FAR, scale=1.0, name="Papa")
    hi = R2.make("hijo_jc", FAR, scale=0.62, name="Hijo")
    avs = (jc, jn, ma, pa, hi)

    lav = empty("lava", (SA, 0, 0))
    lav["s0"] = 1.0
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=46, size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name, o.parent = "lava_p", lav
    o.scale = (8.0, 6.2, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for v in o.data.vertices:
        v.co.z = 0.03 + 0.012 * math.sin(v.co.x * 5) * math.cos(v.co.y * 4)
    o.data.materials.clear()
    o.data.materials.append(mat_lava())
    ll = C.area_light("lava_luz", (0, -0.4, 0.12), 5.0, 55, "#ff6a1a", rot=(PI, 0, 0))
    ll.parent = lav
    bur = []
    for k in range(14):
        g = empty(f"bur{k}", FAR)
        g["s0"] = 1.0
        sphere("bu", 0.1, (0, 0, 0), C.glow(("#ff8a12", "#ffc02e")[k % 2], 1.3), g, seg=16)
        bur.append(g)
    moj = empty("mojado", (SA, 0, 0))                                 # piso recién trapeado: charcos brillantes
    moj["s0"] = 1.0
    rr = random.Random(3)
    for k in range(26):
        sphere("ch", 0.3, (rr.uniform(-3.6, 3.6), rr.uniform(-2.8, 2.2), 0.004), P("#b98a5c", 0.03), moj, scale=(rr.uniform(0.7, 1.7), rr.uniform(0.5, 1.1), 0.02), seg=22)
    gota = []
    for k in range(9):
        g = empty(f"gota{k}", FAR)
        g["s0"] = 1.0
        sphere("go", 0.07, (0, 0, 0), C.glow("#ff9a1a", 1.4), g, scale=(1, 1, 1.3), seg=12)
        gota.append(g)
    cA, cB, cC = cojin("cojA", "#ff4f8b", "#ffd23f"), cojin("cojB", "#2f9be8", "#ffffff"), cojin("cojC", "#2eae5a", "#ffd23f")
    tr, ba, si = trapeador("trap"), balde("balde"), silla("silla", "#e8322e")
    esp = empty("espanto", FAR)                                       # rayitas de susto
    esp["s0"] = 1.0
    for k in range(7):
        a = -0.95 + k * 0.317
        box("es", (0.035, 0.02, 0.2), (0.62 * math.sin(a), 0, 0.62 * math.cos(a)), C.glow("#ffe14d", 1.5), esp, rot=(0, a, 0), bevel=0.01)

    props = [antes, despues, lav, moj, cA, cB, cC, tr, ba, si, esp] + bur + gota
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl, cu = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu
    L = lambda x: SA + x

    def quema(f0, f1, on=True):
        """Lava encendida con burbujas."""
        con(lav, f0)
        rb = random.Random(f0)
        for g in bur:
            q = f0 - rb.randint(0, 18)
            while q < f1:
                x, y = L(rb.uniform(-3.4, 3.4)), rb.uniform(-2.0, 2.0)
                s = rb.uniform(0.6, 1.5)
                for t, k, z in ((0, 0.0, 0.02), (9, 0.7, 0.05), (16, 1.0, 0.09), (18, 1.25, 0.11), (19, 0.0, 0.1)):
                    if f0 <= q + t < f1:
                        key(g, "location", q + t, (x, y, z), interp="CONSTANT" if t == 19 else "LINEAR")
                        key(g, "scale", q + t, (k * s, k * s, k * s), interp="CONSTANT" if t == 19 else "LINEAR")
                q += 22 + rb.randint(0, 10)

    def cojines(f, papa=True, flota=0):
        con(cA, f, (L(XA), Y, 0.03))
        con(cB, f, (L(XB), Y, 0.03))
        if papa:
            con(si, f, (L(XP), Y + 0.1, 0.02))
            pon(pa, f, L(XP), Y + 0.12, 0.0, "neutral", z=0.47)

    def flota(g, f0, f1, x, fase=0):
        for q in range(f0, f1, 7):
            key(g, "location", q, (x, Y, 0.03 + 0.018 * (1 if ((q - f0) // 7 + fase) % 2 else -1)))

    def limpia(a, f0, f1, x, y, yaw, amp=0.3, paso=9, mueve=True):
        """Trapea de lado a lado agarrando el palo con las dos manos."""
        pon(a, f0, x, y, yaw)
        nino = 0.62 if a is jc else 1.05
        fx, fy = math.sin(yaw), -math.cos(yaw)
        rx, ry = math.cos(yaw), math.sin(yaw)
        for i, w in ((0, 1), (1, -1)):
            brazo(a, i, f0, (-1.15 if i else -0.85, 0, 0.42 * w))
        key(tr, "scale", f0, (nino * 1.05,) * 3, interp="CONSTANT")
        key(tr, "rotation_euler", f0, (0, 0, yaw), interp="CONSTANT")
        dd = 0.82 if a is ma else 0.66
        q, s = f0, 1
        while q < f1:
            w = amp * s if mueve else 0
            key(tr, "location", q, (x + fx * dd + rx * w, y + fy * dd + ry * w, 0.03))
            key(tr, "rotation_euler", q, (0, -0.25 * s * (amp / 0.3) if mueve else 0, yaw))
            key(a.root, "rotation_euler", q, yaw + 0.16 * s * (1 if mueve else 0), index=2)
            s, q = -s, q + paso
        vis(tr, f0, True)

    def salto(a, f0, f1, p, r, h=0.6, yaw=0.8):
        """Un salto de p a r con anticipación y aplaste. p, r = (x, y, z)."""
        b = d.BASE[a][0]
        pon(a, f0, *p[:2], yaw, "wow", z=p[2])
        n = f1 - f0
        for i in range(n + 1):
            u = i / n
            k = 0 if u < 0.0 else u
            key(a.root, "location", f0 + i, (p[0] + (r[0] - p[0]) * k, p[1] + (r[1] - p[1]) * k, p[2] + (r[2] - p[2]) * k + h * 4 * k * (1 - k)), interp="LINEAR")
        for i, w in ((0, 1), (1, -1)):
            brazo(a, i, f0, (0, 1.65 * w, 0))
            key(a.hips[i], "rotation_euler", f0, (-0.7 if i else 0.6, 0, 0), interp="CONSTANT")
            key(a.hips[i], "rotation_euler", f1, (0, 0, 0), interp="CONSTANT")
        for t, s in ((0, 0.8), (3, 1.12), (n - 2, 1.05), (n, 0.8), (n + 3, 1.06), (n + 6, 1.0)):
            key(a.root, "scale", f0 + t, (b * (2 - s) if s < 1 else b / math.sqrt(s), b * (2 - s) if s < 1 else b / math.sqrt(s), b * s), interp="LINEAR")

    def salpica(f, x, y):
        for k, g in enumerate(gota):
            a = k * 2 * PI / 9
            for t in range(0, 15, 2):
                u = t / 14
                key(g, "location", f + t, (x + 0.75 * u * math.cos(a), y + 0.55 * u * math.sin(a), 0.1 + (1.1 + 0.4 * (k % 3)) * 4 * u * (1 - u) * 0.55), interp="LINEAR")
                key(g, "scale", f + t, (1.2 - 0.7 * u,) * 3, interp="LINEAR")
            key(g, "scale", f + 15, (0, 0, 0), interp="CONSTANT")
            key(g, "scale", f - 1, (0, 0, 0), interp="CONSTANT")

    def dedo(a, f0, f1):
        for q in range(f0, f1, 4):
            key(a.shoulders[1], "rotation_euler", q, (-2.15 + 0.32 * (1 if (q // 4) % 2 else -1), 0, 0.1))

    def abraza(f):
        """Papá sostiene al niño de lado con un brazo."""
        brazo(pa, 0, f, (-0.75, 0.75, 0))
        brazo(pa, 1, f, (0, 0, 0))

    ZC = 0.03 + HC
    DE = ("veinte", "grita2", "hijo", "sin", "entiende", "cayo", "eslava", "esquina", "fin")
    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        con(despues if name in DE else antes, f0)
        key(lav, "scale", f0, (0, 0, 0), interp="CONSTANT")
        if name in ("grita", "grita2"):                               # mismo encuadre, veinte años después
            a, h = (ma, jn) if name == "grita" else (jc, hi)
            con(moj, f0)
            x = L(-0.35)
            pon(a, f0, x, -0.35, -0.12, "shout")
            key(tr, "scale", f0, (1.1 if a is ma else 0.78,) * 3, interp="CONSTANT")
            key(tr, "rotation_euler", f0, (0, 0.06, 0), interp="CONSTANT")
            con(tr, f0, (x - (0.6 if a is ma else 0.42), -0.95 if a is ma else -0.8, 0.03))
            brazo(a, 1 if a is ma else 1, f0, (-2.15, 0, 0.1))
            dedo(a, f0, f1)
            brazo(a, 0, f0, (-1.0, 0.1, 0))
            key(a.root, "location", f0, 0.0, index=2)
            d.salta(a.root, f0, f1, 0.06, paso=6)
            pon(h, f0, L(0.85), 1.0, -0.3, "panico" if h is jn else "worried")
            for i, w in ((0, 1), (1, -1)):
                brazo(h, i, f0, (0, 1.9 * w, 0))
            con(ba, f0, (L(-1.35), 0.6, 0.02))
            z = d.HZ[a]
            pl(f0, f1, (x + 0.2, -3.7, z * 0.8), (x + 0.16, 0, z * 0.64), (x + 0.15, -2.95, z * 0.86), (x + 0.12, 0, z * 0.7), lens=27)
        elif name in ("trapea", "veinte"):
            a = ma if name == "trapea" else jc
            con(moj, f0)
            con(ba, f0, (L(0.75), 0.75, 0.02))
            limpia(a, f0, f1, L(-0.35), 0.45, 0.25, amp=0.36, paso=8)
            a.face(f0, "determined" if a is ma else "hum")
            if a is ma:                                               # pista: el cojín ya está en el piso, justo detrás de ella
                con(cA, f0, (L(-1.25), 0.35, 0.02))
                pon(jn, f0, L(-2.2), 0.9, 0.6, "worried")
                jn.look(f0, yaw=0.3, dur=1)
                pl(f0, f1, (L(-0.5), -3.3, 1.7), (L(-0.7), 0.5, 1.0), (L(-0.55), -2.9, 1.65), (L(-0.72), 0.5, 1.02), lens=27)
            else:
                pl(f0, f1, (L(-0.1), -2.9, 1.35), (L(-0.3), 0.5, 0.95), (L(-0.2), -2.3, 1.45), (L(-0.32), 0.5, 1.05), lens=28)
        elif name in ("ola", "lava"):
            con(ba, f0, (L(3.2), 1.6, 0.02))
            cojines(f0)
            if name == "ola":                                         # la lava avanza por el piso hacia él
                quema(f0, f1)
                con(moj, f0)
                key(lav, "location", f0, (L(7.5), 0, 0), interp="LINEAR")
                key(lav, "location", f1 - 3, (L(0), 0, 0), interp="CONSTANT")
                pon(jn, f0, L(X0), Y, 0.5, "wow", z=0.09)
                jn.look(f0, yaw=0.5, pitch=0.15, dur=1)
                pa.look(f0, pitch=0.3, dur=1)
                pa.face(f0, "wow")
                pl(f0, f1, (L(-0.8), -4.6, 2.7), (L(-0.7), 0.6, 0.95), (L(-0.75), -4.2, 2.5), (L(-0.7), 0.6, 0.98), lens=19)
            else:
                key(lav, "location", f0, (L(0), 0, 0), interp="CONSTANT")
                quema(f0, f1)
                pon(jn, f0, L(X0), Y, 0.15, "panico", z=0.09)
                for i, w in ((0, 1), (1, -1)):
                    brazo(jn, i, f0, (-2.7, 0, 0.35 * w))
                d.salta(jn.root, f0, f1, 0.12, z=0.09, paso=6)
                con(esp, f0, (L(X0), Y, 1.2))
                pl(f0, f1, (L(X0 + 0.25), -1.75, 1.15), (L(X0 + 0.05), Y, 0.8), (L(X0 + 0.2), -1.4, 1.1), (L(X0 + 0.04), Y, 0.82), lens=27)
        elif name == "ganas":
            quema(f0, f1)
            cojines(f0)
            pon(jn, f0, L(X0), Y, 0.1, "panico", z=0.09)
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-0.7, 0, 1.0 * w))
            for q in range(f0, f1, 5):                                # bailecito de urgencia
                s = 1 if ((q - f0) // 5) % 2 else -1
                key(jn.root, "rotation_euler", q, 0.12 * s, index=1)
                key(jn.root, "location", q, L(X0) + 0.05 * s, index=0)
                key(jn.hips[0], "rotation_euler", q, (-0.75 if s > 0 else 0, 0, 0.12))
                key(jn.hips[1], "rotation_euler", q, (-0.75 if s < 0 else 0, 0, -0.12))
            jn.look(T(0.5), yaw=0.5, dur=5)
            pl(f0, f1, (L(X0 + 0.2), -1.95, 1.05), (L(X0), Y, 0.72), (L(X0 + 0.15), -1.6, 1.05), (L(X0), Y, 0.76), lens=27)
        elif name == "bano":                                          # la puerta, lejísimos, con toda la lava en medio
            quema(f0, f1)
            pon(jn, f0, L(XD - 0.15), -1.7, PI + 0.05, "panico", z=0.07)
            con(cC, f0, (L(XD - 0.15), -1.7, -0.17))
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-0.7, 0, 0.6 * w))
            d.salta(jn.root, f0, f1, 0.05, z=0.07, paso=5)
            pl(f0, f1, (L(XD - 0.4), -4.1, 1.75), (L(XD - 0.02), 2.0, 1.3), (L(XD - 0.35), -3.3, 1.7), (L(XD), 2.0, 1.4), lens=25)
        elif name in ("c1", "c2", "c3"):
            quema(f0, f1)
            cojines(f0)
            if name == "c1":
                p, r, n = (L(X0), Y, 0.09), (L(XA), Y, ZC), T(0.5)
                flota(cB, f0, f1, L(XB))
            elif name == "c2":
                p, r, n = (L(XA), Y, ZC), (L(XB), Y, ZC), T(0.42)
            else:
                p, r, n = (L(XB), Y, ZC), (L(XP - 0.66), Y - 0.3, 1.0), min(T(0.36), f1 - 5)
            salto(jn, f0, n, p, r)
            jn.face(n, "happy")
            c = {"c1": cA, "c2": cB}.get(name)
            if c:
                x = L(XA if c is cA else XB)
                for t, s in ((0, 1), (1, 0.55), (5, 1.15), (9, 1.0)):
                    key(c, "scale", n + t, (2 - s if s < 1 else 1, 2 - s if s < 1 else 1, s), interp="LINEAR")
                m = (p[0] + r[0]) / 2
                pl(f0, f1, (m - 0.2, -2.75, 1.25), (m, Y, 0.85), (m + 0.3, -2.45, 1.2), (m + 0.25, Y, 0.85), lens=27)
            else:
                abraza(f0)
                pa.look(f0, yaw=-0.5, pitch=0.2, dur=1)
                pa.face(f0, "wow")
                key(jn.root, "rotation_euler", n, 0.45, index=2, interp="CONSTANT")
                pl(f0, f1, (L(0.35), -3.3, 1.6), (L(0.6), Y, 1.35), (L(0.5), -2.7, 1.65), (L(0.8), Y, 1.5), lens=27)
        elif name in ("dos", "culpa"):
            if name == "dos":
                quema(f0, f1)
            else:
                con(moj, f0)
            cojines(f0)
            abraza(f0)
            pon(jn, f0, L(XP - 0.66), Y - 0.3, 0.2, "happy" if name == "dos" else "sheepish", z=1.0)
            if name == "dos":
                pa.look(f0, yaw=0.0, pitch=0.0, dur=1)
                pa.face(f0, "sad")
                pa.look(T(0.75), yaw=-0.25, pitch=0.1, dur=6)
                jn.look(f0, yaw=-0.6, pitch=-0.1, dur=1)
                jn.look(T(0.7), yaw=0.2, dur=5)
                pl(f0, f1, (L(XP - 0.35), -2.9, 1.95), (L(XP - 0.3), Y, 1.75), (L(XP - 0.32), -2.5, 2.0), (L(XP - 0.28), Y, 1.82), lens=28)
            else:
                brazo(jn, 1, f0, (0, -1.75, 0))
                brazo(jn, 0, f0, (0, 0, 0))
                jn.face(T(0.25), "happy")
                pa.face(f0, "wow")
                pa.look(f0, yaw=-0.1, pitch=0.25, dur=1)
                pa.face(T(0.45), "angry")
                pl(f0, f1, (L(XP - 0.35), -2.9, 1.95), (L(XP - 0.3), Y, 1.75), (L(XP - 0.32), -2.45, 1.98), (L(XP - 0.28), Y, 1.82), lens=28)
        elif name == "salto":                                         # el último salto, en cámara lenta
            quema(f0, f1)
            cojines(f0)
            pose(pa, f0, "out")
            pa.face(f0, "wow")
            pa.look(f0, yaw=0.6, dur=1)
            pon(jn, f0, L(XP + 0.45), Y - 0.1, 0.55, "wow", z=0.95)
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (0, 2.1 * w, 0))
                key(jn.hips[i], "rotation_euler", f0, (-0.9 if i else 0.7, 0, 0), interp="CONSTANT")
            key(jn.root, "location", f0, (L(XP + 0.42), Y - 0.35, 1.0), interp="LINEAR")
            key(jn.root, "location", (f0 + f1) // 2, (L(XP + 0.75), Y - 0.25, 1.22), interp="LINEAR")
            key(jn.root, "location", f1, (L(XP + 1.0), Y - 0.15, 1.05), interp="LINEAR")
            key(jn.root, "rotation_euler", f0, -0.12, index=1)
            key(jn.root, "rotation_euler", f1, 0.18, index=1)
            pl(f0, f1, (L(XP + 0.3), -2.9, 1.15), (L(XP + 0.45), Y, 1.5), (L(XP + 0.65), -2.5, 1.1), (L(XP + 0.7), Y, 1.5), lens=27)
        elif name == "resbala":
            quema(f0, f1)
            x, y = L(XD - 0.2), 0.7
            n = T(0.2)
            pon(jn, f0, x, y, 0.25, "panico", z=0.4)
            key(jn.root, "location", f0, (x - 0.25, y, 0.7), interp="LINEAR")
            key(jn.root, "location", n, (x, y, 0.0), interp="CONSTANT")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (0, 2.3 * w, 0))
            key(jn.hips[1], "rotation_euler", f0, (-1.1, 0, 0), interp="CONSTANT")
            salpica(n, x, y - 0.1)
            for q in range(n + 4, f1, 3):
                key(jn.root, "rotation_euler", q, 0.1 * (1 if (q // 3) % 2 else -1), index=1)
            pl(f0, f1, (x - 0.15, -2.0, 1.25), (x, y, 0.75), (x - 0.1, -1.55, 1.2), (x, y, 0.8), lens=27)
        elif name == "quien":                                         # se acabó la imaginación: piso mojado y mamá
            con(moj, f0)
            pon(ma, f0, L(-0.3), 0.3, 0.3, "angry")
            ma.look(f0, yaw=0.1, dur=1)
            brazo(ma, 1, f0, (0.25, -0.55, 0))
            brazo(ma, 0, f0, (-1.0, 0, 0))
            key(tr, "scale", f0, (1.1,) * 3, interp="CONSTANT")
            key(tr, "rotation_euler", f0, (0, 0, 0.3), interp="CONSTANT")
            con(tr, f0, (L(-0.78), -0.22, 0.03))
            cu(ma, f0, f1, L(-0.3), 0.3, 0.3, d=2.6, side=0.05, push=0.75, lens=28, baja=0.25)
        elif name in ("hijo", "sin"):
            quema(f0, f1)
            pon(hi, f0, L(X0), Y, 0.35, "worried", z=0.09)
            if name == "hijo":
                hi.look(f0, yaw=0.5, pitch=0.15, dur=1)
                hi.look(T(0.8), yaw=-0.2, pitch=0.2, dur=8)
                pl(f0, f1, (L(-0.9), -3.9, 1.9), (L(-1.25), 0.7, 0.8), (L(-1.3), -3.2, 1.75), (L(-1.6), 0.7, 0.82), lens=24)
            else:
                hi.face(f0, "sad")
                hi.look(f0, pitch=0.25, dur=1)
                key(hi.neck, "rotation_euler", f0, 0.2, index=1, interp="CONSTANT")
                pl(f0, f1, (L(X0 + 0.25), -1.5, 1.2), (L(X0), Y, 0.92), (L(X0 + 0.2), -1.2, 1.18), (L(X0), Y, 0.95), lens=28)
        elif name == "entiende":
            con(moj, f0)
            pon(jc, f0, L(0.3), 0.2, -0.15, "neutral")
            brazo(jc, 0, f0, (-1.0, 0, 0))
            key(tr, "scale", f0, (0.78,) * 3, interp="CONSTANT")
            key(tr, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
            con(tr, f0, (L(-0.08), -0.35, 0.03))
            jc.look(f0, yaw=-0.45, pitch=0.12, dur=1)
            jc.look(T(0.6), yaw=0.0, pitch=-0.08, dur=9)
            jc.face(T(0.65), "wow")
            cu(jc, f0, f1, L(0.3), 0.2, -0.15, d=2.0, side=0.05, push=0.5, lens=29, baja=0.2)
        elif name in ("solos", "ponia"):
            con(moj, f0)
            if name == "solos":                                       # recuerdo: los cojines en fila, y ella trapeando alrededor
                cojines(f0, papa=False)
                limpia(ma, f0, f1, L(-0.65), 1.35, 0.1, amp=0.3, paso=9)
                ma.face(f0, "hum")
                pl(f0, f1, (L(-0.9), -2.7, 1.75), (L(-0.68), 0.9, 0.85), (L(-0.5), -2.4, 1.6), (L(-0.62), 0.9, 0.9), lens=27)
            else:                                                     # deja caer uno, a escondidas
                con(cA, f0, (L(XA), Y, 0.02))
                pon(ma, f0, L(XB), 1.25, 0.0, "smile")
                key(tr, "scale", f0, (1.1,) * 3, interp="CONSTANT")
                key(tr, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
                con(tr, f0, (L(XB + 0.62), 0.9, 0.03))
                brazo(ma, 0, f0, (-1.0, -0.35, 0))
                brazo(ma, 1, f0, (-1.3, 0, 0))
                ma.look(f0, yaw=-0.75, dur=1)
                ma.look(T(0.35), yaw=0.1, pitch=0.2, dur=5)
                con(cB, f0, (L(XB - 0.2), 0.45, 1.05))
                key(cB, "location", T(0.12), (L(XB - 0.2), 0.45, 1.05), interp="LINEAR")
                key(cB, "location", T(0.32), (L(XB), Y, 0.03), interp="CONSTANT")
                pl(f0, f1, (L(XB - 0.35), -2.6, 1.7), (L(XB - 0.2), 0.8, 1.15), (L(XB - 0.3), -2.2, 1.7), (L(XB - 0.2), 0.8, 1.2), lens=27)
        elif name in ("mide", "mide2"):
            con(moj, f0)
            cojines(f0, papa=False)
            pon(ma, f0, L(0.75), 1.5, -0.5, "smile")
            ma.look(f0, yaw=-0.3, pitch=0.2, dur=1)
            key(tr, "scale", f0, (1.1,) * 3, interp="CONSTANT")
            key(tr, "rotation_euler", f0, (0, 0, -0.3), interp="CONSTANT")
            con(tr, f0, (L(1.32), 1.0, 0.03))
            brazo(ma, 1, f0, (-1.0, -0.1, 0))
            if name == "mide":
                salto(jn, f0, T(0.5), (L(X0), Y, 0.09), (L(XA), Y, ZC), h=0.6)
                salto(jn, T(0.62), min(T(1.05), f1), (L(XA), Y, ZC), (L(XB), Y, ZC), h=0.6)
                pl(f0, f1, (L(-0.9), -3.6, 1.85), (L(-0.75), 0.8, 1.05), (L(-0.45), -3.3, 1.8), (L(-0.35), 0.8, 1.1), lens=26)
            else:
                pon(jn, f0, L(XB), Y, 0.1, "laugh", z=ZC)
                for i, w in ((0, 1), (1, -1)):
                    brazo(jn, i, f0, (0, 2.4 * w, 0))
                d.salta(jn.root, f0, f1, 0.1, z=ZC, paso=8)
                ma.face(f0, "happy")
                pl(f0, f1, (L(0.25), -2.7, 1.7), (L(0.32), 1.0, 1.3), (L(0.28), -2.3, 1.7), (L(0.36), 1.0, 1.35), lens=27)
        elif name == "cayo":                                          # JC silba, mira a otro lado… y suelta un cojín
            con(moj, f0)
            pon(jc, f0, L(0.1), 0.95, 0.0, "hum")
            jc.look(f0, yaw=0.55, pitch=-0.18, dur=1)
            jc.look(T(0.95), yaw=-0.4, pitch=0.1, dur=5)
            jc.face(T(0.95), "smile")
            brazo(jc, 1, f0, (-0.95, -0.15, 0))
            key(tr, "scale", f0, (0.78,) * 3, interp="CONSTANT")
            key(tr, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
            con(tr, f0, (L(0.48), 0.4, 0.03))
            brazo(jc, 0, f0, (-0.3, 1.2, 0))
            con(cC, f0, (L(-0.72), 0.75, 1.0))
            key(cC, "location", T(0.42), (L(-0.72), 0.75, 1.0), interp="LINEAR")
            key(cC, "location", T(0.64), (L(-0.75), 0.6, 0.02), interp="CONSTANT")
            pl(f0, f1, (L(-0.25), -2.35, 1.4), (L(-0.18), 0.9, 0.98), (L(-0.25), -2.0, 1.4), (L(-0.2), 0.9, 0.98), lens=27)
        elif name == "eslava":
            quema(f0, f1)
            con(cA, f0, (L(XA), Y, 0.03))
            con(cC, f0, (L(XB), Y, 0.03))
            n = T(0.5)
            salto(hi, f0, n, (L(X0), Y, 0.09), (L(XA), Y, ZC), h=0.5)
            hi.face(f0, "laugh")
            if f1 - n > 12:
                salto(hi, n + 5, f1, (L(XA), Y, ZC), (L(XB), Y, ZC), h=0.5)
                hi.face(n + 5, "laugh")
            pl(f0, f1, (L(-1.7), -2.7, 1.2), (L(-1.6), Y, 0.9), (L(-0.9), -2.5, 1.2), (L(-0.8), Y, 0.95), lens=27)
        elif name in ("esquina", "fin"):                              # se trapeó a sí mismo contra el rincón
            quema(f0, f1)
            x, y = L(XD + 0.55), 1.75
            con(si, f0, (x, y, 0.02))
            pon(jc, f0, x, y - 0.02, -0.12, "worried", z=0.47)
            key(tr, "scale", f0, (0.78,) * 3, interp="CONSTANT")
            key(tr, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
            con(tr, f0, (x + 0.42, y - 0.45, 0.48))
            brazo(jc, 0, f0, (0.1, 0.2, 0))
            brazo(jc, 1, f0, (-1.15, 0, 0))
            if name == "esquina":
                jc.look(f0, yaw=0.5, pitch=0.25, dur=1)
                jc.look(T(0.45), yaw=-0.5, pitch=0.25, dur=6)
                jc.look(T(1.0), yaw=0.0, pitch=0.0, dur=6)
                pl(f0, f1, (x - 0.35, -1.9, 2.1), (x - 0.15, y, 1.15), (x - 0.4, -2.4, 2.2), (x - 0.2, y, 1.1), lens=26)
            else:
                xh = x - 1.12
                con(cC, f0, (xh, y - 0.45, 0.03))
                pon(hi, f0, xh, y - 0.45, 0.35, "neutral", z=ZC)
                pose(hi, f0, "jarras")
                hi.look(f0, yaw=0.4, pitch=-0.15, dur=1)
                hi.look(T(1.15), yaw=-0.3, dur=6)
                hi.face(T(1.2), "happy")
                jc.look(f0, yaw=-0.5, pitch=0.2, dur=1)
                jc.look(T(1.35), yaw=0.1, pitch=0.0, dur=7)
                jc.face(T(1.35), "sad")
                pl(f0, f1, (x - 0.75, -2.3, 1.75), (x - 0.56, y, 1.2), (x - 0.7, -1.75, 1.7), (x - 0.56, y, 1.25), lens=26)
        else:
            raise ValueError("plano sin escena: " + name)

    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    quien = {"m1": ma, "m2": ma, "p1": pa, "j1": jn, "j2": jc, "j3": jc, "j4": jc, "h1": hi, "h2": hi}
    d.cierra(END, quien, tl["lines"], ("sal_luz",), ())

    # JC grande: el palo pasa por su mano (antes le cruzaba la cara), fotograma a fotograma
    from mathutils import Vector
    sc = bpy.context.scene
    for f0, f1, name in SH:
        if name not in ("veinte", "grita2"):
            continue
        brazo(jc, 0, f0, (-0.95, 0.1, 0) if name == "veinte" else (-0.8, 0.1, 0))
        if name == "veinte":
            brazo(jc, 1, f0, (-0.25, 0.1, 0))
        pts = []
        for q in range(f0, f1):
            sc.frame_set(q)
            pts.append(jc.hands[0].matrix_world @ Vector((0.03, -0.045, -0.09)))
        h0 = sum(pts, Vector()) / len(pts)
        for q, h in zip(range(f0, f1), pts):
            w = math.sin((q - f0) / 8 * PI) * 0.2 if name == "veinte" else 0.0
            pie = Vector((h0.x + (0.10 if name == "veinte" else 0.12) + w, h0.y - 0.22, 0.03))
            v = (h - pie).normalized()
            key(tr, "location", q, tuple(pie), interp="LINEAR")
            key(tr, "rotation_euler", q, (-math.asin(v.y), math.atan2(v.x, v.z), 0), interp="LINEAR")
            key(tr, "scale", q, (0.66,) * 3, interp="CONSTANT")
    return END
