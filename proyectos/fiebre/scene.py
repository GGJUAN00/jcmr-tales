"""67 GRADOS. Sets: CUARTO 180 (cama y lámpara), SALA 240 (sofá), TELE 300 (caricaturas), PASILLO 360 (teléfono y puerta)."""
import json, math, os, random
import bpy
import isla_hogar as HO
from isla_hogar import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
CU, SA, TV, PA = 180, 240, 300, 360
HO.SA, HO.TV = SA, TV
SY, SEAT, BY, COL = 0.62, 0.52, 1.92, 0.62
R2.OUTFITS["hijo_jc"] = dict(R2.OUTFITS["nico"], skin="#8d5a3b", shirt=("stripes", "#2eae5a", "#ffffff"), sleeve=("stripes", "#2eae5a", "#ffffff"),
                             hair=("curly", "#17100c"), pants=("shorts", "#ff9f1c"))


def termometro(name):
    """Termómetro grande a lo largo de X (punta hacia +X), pantalla hacia -Y. Devuelve (raíz, [36.5, 52, 67])."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    bl = P("#f7f7f2", 0.3)
    box(name + "_c", (0.42, 0.07, 0.17), (0, 0, 0), bl, g, bevel=0.03)
    box(name + "_q", (0.24, 0.05, 0.08), (0.3, 0, 0), P("#35c4c4", 0.35), g, bevel=0.02)
    cyl(name + "_p", 0.022, 0.14, (0.47, 0, 0), C.metal("#dfe4ea", 0.2), g, rot=(0, PI / 2, 0), verts=16)
    sphere(name + "_pp", 0.027, (0.545, 0, 0), C.metal("#dfe4ea", 0.2), g, seg=14)
    box(name + "_m", (0.33, 0.02, 0.125), (-0.02, -0.032, 0), "#1c1e28", g, bevel=0.01)
    est = []
    for t, c, e in (("36.5", "#8ff0a8", 0.9), ("52.0", "#ffd23f", 1.1), ("67.0", "#ff4a3a", 1.5)):
        s = empty(name + "_" + t[:2], (0, 0, 0), g)
        s["s0"] = 1.0
        box(name + "_s", (0.3, 0.012, 0.1), (-0.02, -0.044, 0), C.glow(c, e), s)
        C.text(name + "_t", t + "°", (-0.02, -0.056, 0), 0.093, "#14141b", s, depth=0.003)
        est.append(s)
    return g, est


def cama(name, parent, c1, c2, c3):
    """Cama contra la pared, los pies hacia la cámara. Las piernas van debajo de la cobija."""
    g = empty(name, (0, 0, 0), parent)
    w = LK.wood("#c98645", "#9c5f2b", 2.0)
    box(name + "_b", (1.62, 2.35, 0.34), (0, 1.3, 0.27), w, g, bevel=0.04)
    box(name + "_c", (1.62, 0.12, 1.35), (0, 2.5, 0.72), w, g, bevel=0.06)
    box(name + "_pi", (1.62, 0.1, 0.72), (0, 0.1, 0.4), w, g, bevel=0.05)
    box(name + "_col", (1.5, 2.25, 0.22), (0, 1.3, 0.52), "#fbf7ee", g, bevel=0.06)
    box(name + "_al", (0.95, 0.26, 0.5), (0, 2.28, 0.9), "#ffffff", g, bevel=0.12, rot=(-0.18, 0, 0))
    box(name + "_cob", (1.64, 1.42, 0.4), (0, 0.88, 0.68), LK.checker(c1, c2, 4.0, 0.9), g, bevel=0.13)
    box(name + "_dob", (1.66, 0.24, 0.42), (0, 1.55, 0.69), P(c3, 0.9), g, bevel=0.1)
    return g


def lampara(name, loc, parent, c):
    g = empty(name, loc, parent)
    box(name + "_mesa", (0.52, 0.5, 0.6), (0, 0, 0.3), LK.wood("#a8693a", "#7e4c27", 2.0), g, bevel=0.03)
    sphere(name + "_tir", 0.03, (0, -0.27, 0.42), P("#ffd23f", 0.2), g, seg=12)
    cyl(name + "_ba", 0.13, 0.05, (0, 0, 0.625), P(c, 0.3), g, verts=26)
    cyl(name + "_pa", 0.022, 0.4, (0.1, 0.06, 0.83), P(c, 0.3), g, verts=12)
    sphere(name + "_bo", 0.085, (0.02, 0, 1.13), C.glow("#fff0b0", 2.6), g, seg=20)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.2, radius2=0.1, depth=0.24, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name + "_pan"
    o.data.materials.append(P(c, 0.4))
    o.parent = g
    o.location = (0.1, 0.05, 1.3)
    o.rotation_euler = (0, 0.35, 0)
    return g


def set_cuarto(an, de):
    g = C.room("cua", (CU, 0, 0), (6.6, 6.0, 3.4), wall="#8fd3f2", floor=LK.wood("#e0a868", "#b97a3e", 2.0), wainscot="#4b7fd1")
    C.area_light("cua_luz", (CU, -3.0, 3.2), 4.0, 33, "#fff2dc", rot=(0.95, 0, 0))
    a, d = empty("an_c", (CU, 0, 0), an), empty("de_c", (CU, 0, 0), de)
    cama("ca", a, "#e8322e", "#ffe3b0", "#ffd23f")
    cama("cd", d, "#2eae5a", "#eafbe0", "#ffffff")
    lampara("la", (1.12, BY, 0), a, "#e8322e")
    lampara("ld", (1.12, BY, 0), d, "#7a5cff")
    box("ven_m", (1.35, 0.06, 1.25), (-1.75, 2.87, 2.05), "#ffffff", g, bevel=0.02)
    box("ven", (1.15, 0.05, 1.05), (-1.75, 2.84, 2.05), C.glow("#bfe9ff", 0.9), g)
    box("ven_c", (0.05, 0.07, 1.05), (-1.75, 2.82, 2.05), "#ffffff", g)
    box("ven_c2", (1.15, 0.07, 0.05), (-1.75, 2.82, 2.05), "#ffffff", g)
    afiche(a, 0.95, 2.4, "#5b6cff", "#ffd23f", y=2.86)
    cuadro(d, 0.95, 2.4, "#ffe3ec", "#8d5a3b", y=2.86)
    box("mo", (0.5, 0.26, 0.6), (-1.65, 2.2, 0.34), P("#ff7b1c", 0.6), a, bevel=0.1)       # la mochila, abandonada
    box("mo2", (0.36, 0.1, 0.28), (-1.65, 2.04, 0.24), P("#ffb02e", 0.6), a, bevel=0.05)
    box("mod", (0.5, 0.26, 0.6), (-1.65, 2.2, 0.34), P("#e8322e", 0.6), d, bevel=0.1)
    box("mod2", (0.36, 0.1, 0.28), (-1.65, 2.04, 0.24), P("#ff8a80", 0.6), d, bevel=0.05)
    box("tac", (3.0, 1.7, 0.03), (0, -1.1, 0.012), LK.checker("#ffd23f", "#ffffff", 5.0, 0.9), a, bevel=0.01)
    box("tcd", (3.0, 1.7, 0.03), (0, -1.1, 0.012), LK.checker("#7a5cff", "#ffffff", 5.0, 0.9), d, bevel=0.01)


def set_pasillo(an, de):
    g = C.room("psl", (PA, 0, 0), (6.6, 5.0, 3.4), wall="#ffd9a0", floor=LK.wood("#d99a5b", "#b0713a", 2.0), wainscot="#e76f51")
    C.area_light("psl_luz", (PA, -2.4, 3.2), 4.0, 37, "#fff0d8", rot=(0.95, 0, 0))
    a, d = empty("an_p", (PA, 0, 0), an), empty("de_p", (PA, 0, 0), de)
    box("pu_m", (1.5, 0.1, 2.75), (-0.95, 2.4, 1.37), "#ffffff", g, bevel=0.02)
    box("pu_f", (1.24, 0.04, 2.55), (-0.95, 2.34, 1.28), C.glow("#9fd8f5", 0.8), g)
    ho = empty("hoja_cuarto", (-0.33, 2.29, 0), g)
    hoja_puerta(ho, ("#6fb0e8", "#4b8fce"), ("#4b8fce", "#33689c"))
    cuadro(a, 2.25, 2.25, "#bfe9ff", "#e85d75", y=2.36, w=0.7, h=0.85)
    cuadro(d, 1.2, 2.2, "#ffe3ec", "#8d5a3b", y=2.36)
    cuadro(d, 2.25, 2.25, "#d8f5e0", "#e85d75", y=2.36, w=0.7, h=0.85)
    tel = empty("tel_pared", (1.2, 2.3, 1.62), a)                    # el teléfono de pared, con disco
    box("tp_c", (0.44, 0.14, 0.62), (0, 0, 0), P("#e8322e", 0.25), tel, bevel=0.05)
    cyl("tp_d", 0.16, 0.04, (0, -0.08, -0.06), P("#f7f7f2", 0.3), tel, rot=(PI / 2, 0, 0), verts=30)
    for k in range(9):
        t = 0.6 + k * 0.6
        sphere("tp_n", 0.022, (0.11 * math.cos(t), -0.1, -0.06 + 0.11 * math.sin(t)), "#1c1e28", tel, seg=8)
    box("alf", (3.4, 1.0, 0.03), (0, 0.3, 0.012), LK.checker("#e8322e", "#ffe3b0", 6.0, 0.9), a, bevel=0.01)
    box("alfd", (3.4, 1.0, 0.03), (0, 0.3, 0.012), LK.checker("#4b7fd1", "#eaf3ff", 6.0, 0.9), d, bevel=0.01)
    return ho


def bocina(name):
    """Auricular rojo con cable rizado. De pie: habla abajo, oído arriba, mira hacia -X."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    r = P("#e8322e", 0.25)
    box(name + "_m", (0.08, 0.1, 0.42), (0.05, 0, 0), r, g, bevel=0.035)
    for z in (-0.2, 0.2):
        cyl(name + "_o", 0.085, 0.1, (0, 0, z), r, g, rot=(0, PI / 2, 0), verts=22)
    for k in range(14):
        torus(name + "_r", 0.034, 0.011, (0.05 + 0.012 * k, 0.03 * k, -0.27 - 0.03 * k + 0.0022 * k * k), "#c8262a", g, rot=(0.7, 0, 0), major=14, minor=6)
    return g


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
    set_cuarto(antes, despues)
    set_sala(antes, despues)
    TA, TB = set_tele(antes, despues)
    hoja = set_pasillo(antes, despues)
    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None                  # de niño: sin bigote ni barba
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    ma = R2.make("maestra", FAR, scale=1.05, name="Mama")
    hi = R2.make("hijo_jc", FAR, scale=0.62, name="Hijo")
    avs = (jc, jn, ma, hi)

    ter, EST = termometro("ter")
    boc = bocina("boc")
    cel = telefono("cel", None, FAR, size=1.0)
    cel["s0"] = 1.0
    vap = []
    blanco = P("#ffffff", 0.95)
    for k in range(5):
        g = empty(f"vap{k}", FAR)
        g["s0"] = 1.0
        for x, z, r in ((0, 0, 0.05), (0.035, 0.07, 0.06), (0.02, 0.15, 0.062), (-0.03, 0.23, 0.05), (-0.01, 0.3, 0.035)):
            sphere("vp", r, (x, 0, z), blanco, g, seg=12)
        vap.append(g)
    ond = []
    for k in range(4):
        g = empty(f"ond{k}", FAR)
        g["s0"] = 1.0
        for j in range(3):
            box("on", (0.03, 0.02, 0.09), (0.028 * (1 if j % 2 else -1), 0, 0.07 * j), C.glow("#ff3b1f", 1.8), g, bevel=0.012, rot=(0, 0.7 * (-1 if j % 2 else 1), 0))
        ond.append(g)
    sop = []                                                         # tazones de sopa
    for k, c in enumerate(("#2f6fdc", "#ffffff")):
        g = empty(f"sopa{k}", FAR)
        g["s0"] = 1.0
        cyl("so_b", 0.2, 0.15, (0, 0, 0.075), P(c, 0.25), g, verts=30)
        cyl("so_o", 0.225, 0.03, (0, 0, 0.15), P(c, 0.25), g, verts=30)
        cyl("so_s", 0.185, 0.02, (0, 0, 0.165), P("#ff9f3a", 0.2), g, verts=30)
        for q in range(5):
            sphere("so_f", 0.028, (0.1 * math.cos(q * 1.3), 0.1 * math.sin(q * 1.3), 0.178), P(("#ffe27a", "#2eae5a", "#ff6a2a")[q % 3], 0.4), g, seg=10)
        cyl("so_c", 0.013, 0.3, (0.14, 0, 0.27), C.metal("#dfe4ea", 0.2), g, rot=(0, 0.6, 0), verts=10)
        sop.append(g)
    cob = []                                                         # la cobija compartida del sofá
    for k, (c1, c2) in enumerate((("#e8322e", "#ffe3b0"), ("#2eae5a", "#eafbe0"))):
        g = empty(f"cobija{k}", FAR)
        g["s0"] = 1.0
        m = LK.checker(c1, c2, 4.0, 0.9)
        if k:
            box("cb_a", (2.3, 0.78, 0.3), (0, 0, 0.1), m, g, bevel=0.12)
            box("cb_b", (2.3, 0.16, 0.62), (0, -0.36, -0.15), m, g, bevel=0.07)
        else:                                                        # mamá es más alta: su lado sube
            box("cb_a", (1.22, 1.15, 0.36), (-0.6, -0.1, 0.08), m, g, bevel=0.12)
            box("cb_c", (1.26, 1.3, 0.68), (0.6, -0.12, 0.13), m, g, bevel=0.16)
            box("cb_b", (2.44, 0.16, 0.62), (0, -0.66, -0.15), m, g, bevel=0.07)
        cob.append(g)

    props = [antes, despues, ter, boc, cel, TA[1], TB[1], TA[2], TB[2]] + EST + vap + ond + sop + cob
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl, cu = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu

    def siente(a, f, x, y, ang, asiento, face):
        if a in (jc, jn):
            return d.sienta(a, f, x, y, ang, asiento, face)
        d.sienta(a, f, x, y - 0.2, ang, asiento, face)

    def encama(a, f, face):
        """Sentado en la cama con las piernas debajo de la cobija."""
        siente(a, f, CU, BY if a is jn else BY + 0.12, 0.0, COL, face)
        return d.z_sentado(a, COL)

    def tose(a, f, z0=0.0, n=2, y=None):
        """Dos sacudidas de tos falsa."""
        for k in range(n):
            q = f + 9 * k
            key(a.root, "rotation_euler", q, 0.0, index=0)
            key(a.root, "rotation_euler", q + 3, 0.2, index=0)
            key(a.root, "rotation_euler", q + 8, 0.0, index=0)
            a.face(q, eyes="closed", mouth="o")

    def marca(f, k):
        for j, e in enumerate(EST):
            vis(e, f, j == k)

    def termo(f, loc, rot=(0, 0, 0), k=2, s=1.0):
        con(ter, f, loc)
        key(ter, "rotation_euler", f, rot, interp="CONSTANT")
        key(ter, "scale", f, (s,) * 3, interp="CONSTANT")
        marca(f, k)

    def quema(f0, f1, x, y, z):
        for k, g in enumerate(ond):
            con(g, f0, (x + 0.13 * (k - 1.5), y, z))
            for q in range(f0, f1, 6):
                key(g, "location", q, (x + 0.13 * (k - 1.5), y, z + 0.035 * (1 if (q // 6 + k) % 2 else -1)))

    def humea(f0, f1, x0, y0, z0, w=0.2):
        for k, g in enumerate(vap):
            q = f0 + k * 4
            while q < f1:
                x = x0 + w * (((k * 0.37) % 1) - 0.5)
                for t, s, dz in ((0, 0.2, 0), (8, 0.6, 0.18), (18, 0.7, 0.42), (24, 0.0, 0.55)):
                    if q + t < f1:
                        key(g, "location", q + t, (x, y0, z0 + dz), interp="LINEAR" if t < 24 else "CONSTANT")
                        key(g, "scale", q + t, (s,) * 3, interp="LINEAR" if t < 24 else "CONSTANT")
                q += 25

    def rebota(T_, f0, f1):
        for q in range(f0, f1 + 2, 2):
            t = (q - f0) / 16
            key(T_[0], "location", q, (0.35 * math.sin(q * 0.09), -0.03, 0.82 * (-0.16 + 0.34 * abs(math.sin(t * PI)))), interp="LINEAR")

    def sofa2(f0, f1, grande, chico, k):
        """Los dos en el sofá, con la misma cobija y la sopa caliente."""
        siente(grande, f0, SA + (0.62 if grande is ma else 0.5), SY, -0.12, SEAT, "happy")
        siente(chico, f0, SA - 0.55, SY - (0.28 if grande is ma else 0.0), 0.12, SEAT, "happy")
        con(cob[k], f0, (SA, SY - 0.46, SEAT + 0.12))
        sx, sy, sz = (SA - 0.45, SY - 0.92, SEAT + 0.38) if grande is ma else (SA - 0.1, SY - 0.55, SEAT + 0.37)
        con(sop[k], f0, (sx, sy, sz))
        if grande is jc:
            humea(f0, f1, sx + 0.08, sy, sz + 0.2, 0.1)
        for q in range(f0, f1, 12):                                   # se ríen, cada uno a su ritmo
            for a, h in ((grande, 0), (chico, 5)):
                z = d.z_sentado(a, SEAT)
                key(a.root, "location", q + h, z, index=2)
                key(a.root, "location", q + h + 5, z + 0.035, index=2)

    def al_telefono(a, f0, x, y, yaw, face):
        pon(a, f0, x, y, yaw, face)
        k = d.BASE[a][0]
        if a is ma:
            brazo(a, 1, f0, (-2.35, 0, -0.12))
            con(boc, f0, (x + 0.56, y - 0.98, d.HZ[a] - 0.12))
            key(boc, "rotation_euler", f0, (0.12, 0.1, 0), interp="CONSTANT")
        else:
            brazo(a, 1, f0, (-2.35, 0, 0.0))
            con(cel, f0, (x + 0.52, y - 0.16, d.HZ[a] - 0.08))
            key(cel, "rotation_euler", f0, (0.1, 0.1, 0.95), interp="CONSTANT")

    DE = ("veinte", "llaman", "hijo1", "hijo1b", "lee2", "papa1", "regana", "entiende", "jefe2", "jefe2b", "finges", "gravisimo", "fin")
    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        key(hoja, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        con(despues if name in DE else antes, f0)
        if name in ("hook", "lampara", "espera", "sube"):
            encama(jn, f0, "sheepish")
            brazo(jn, 1, f0, (0, -1.35, 0))
            brazo(jn, 0, f0, (-0.9, 0, 0.3))
            tx, ty, tz = CU + 0.62, BY - 0.12, 1.2
            termo(f0, (tx, ty, tz), (0, 0.0, 0), 0)
            if name == "hook":                                        # vigila la puerta mientras hace trampa
                jn.look(f0, yaw=-0.55, dur=1)
                jn.look(T(0.45), yaw=0.65, dur=5)
                jn.look(T(0.95), yaw=-0.3, dur=5)
                jn.face(T(0.9), "smile")
                for q in range(f0, f1, 5):
                    key(ter, "location", q, (tx, ty, tz + 0.015 * (1 if (q // 5) % 2 else -1)))
                pl(f0, f1, (CU + 0.48, -0.62, 1.6), (CU + 0.44, 1.9, 1.3), (CU + 0.5, -0.2, 1.58), (CU + 0.48, 1.9, 1.32), lens=27)
            elif name == "lampara":
                jn.look(f0, yaw=0.75, dur=1)
                jn.face(f0, "smile")
                pl(f0, f1, (CU + 0.75, 0.0, 1.45), (CU + 0.66, 1.95, 1.25), (CU + 0.78, 0.2, 1.42), (CU + 0.72, 1.95, 1.25), lens=26)
            elif name == "espera":
                jn.look(f0, yaw=0.75, dur=1)
                marca(T(0.3), 1)
                quema(f0, f1, CU + 0.72, BY - 0.12, 1.34)
                pl(f0, f1, (CU + 0.8, 0.4, 1.42), (CU + 0.78, 1.9, 1.24), (CU + 0.76, 0.6, 1.4), (CU + 0.74, 1.9, 1.24), lens=27)
            else:
                jn.look(f0, yaw=0.75, dur=1)
                marca(f0, 1)
                marca(T(0.22), 2)
                quema(f0, f1, CU + 0.72, BY - 0.12, 1.34)
                humea(f0, f1, CU + 0.8, BY - 0.1, 1.27, 0.3)
                for q in range(T(0.2), f1, 2):
                    key(ter, "location", q, (tx + 0.012 * (1 if q % 4 else -1), ty, tz + 0.01 * (1 if q % 4 else -1)), interp="LINEAR")
                pl(f0, f1, (CU + 0.68, 0.95, 1.36), (CU + 0.64, 1.9, 1.22), (CU + 0.64, 1.15, 1.32), (CU + 0.62, 1.9, 1.21), lens=28)
        elif name == "susto":
            z0 = encama(jn, f0, "panico")
            brazo(jn, 1, f0, (-1.9, 0, -0.25))
            brazo(jn, 0, f0, (-1.9, 0, 0.25))
            termo(f0, (CU + 0.05, BY - 0.62, 1.14), (0.1, 0.12, 0), 2)
            for q in range(f0, f1, 3):                                # le baila en las manos
                key(ter, "location", q, (CU + 0.05 + 0.03 * (1 if q % 2 else -1), BY - 0.62, 1.14 + 0.05 * (1 if (q // 3) % 2 else -1)))
            quema(f0, f1, CU + 0.05, BY - 0.62, 1.3)
            d.salta(jn.root, f0, f1, 0.07, z=z0, paso=7)
            pl(f0, f1, (CU + 0.1, -0.35, 1.6), (CU + 0.04, 1.9, 1.42), (CU + 0.08, 0.0, 1.58), (CU + 0.04, 1.9, 1.43), lens=27)
        elif name in ("lee", "lee2"):
            a = ma if name == "lee" else jc
            h = d.HZ[a]
            pon(a, f0, CU - 0.2, -0.3, 0.0, "neutral")
            for i, w in ((0, 1), (1, -1)):
                brazo(a, i, f0, (-1.55, 0, 0.35 * w))
            termo(f0, (CU - 0.19, -1.35 if a is ma else -1.15, h - 0.42), (0.05, 0, 0), 2, 1.5 if a is ma else 1.3)
            a.look(f0, pitch=0.25, dur=1)
            a.face(T(0.35), "wow")
            y = -2.75 if a is ma else -2.4
            pl(f0, f1, (CU - 0.15, y, h - 0.05), (CU - 0.19, -0.3, h - 0.14), (CU - 0.15, y + 0.3, h - 0.08), (CU - 0.19, -0.3, h - 0.14), lens=27)
        elif name in ("mama1", "papa1"):
            a = ma if name == "mama1" else jc
            pon(a, f0, CU - 0.2, -0.2, 0.0, "neutral")
            pose(a, f0, "jarras")
            a.look(f0, yaw=0.0, pitch=0.2, dur=1)
            a.look(T(0.45), yaw=0.35 if a is ma else -0.3, pitch=0.05, dur=6)
            cu(a, f0, f1, CU - 0.2, -0.2, 0.0, d=2.25 if a is ma else 1.9, side=-0.1, push=0.35, lens=29, baja=0.16)
        elif name in ("tos", "tos2", "hijo1", "hijo1b"):
            a = jn if name.startswith("tos") else hi
            z0 = encama(a, f0, "sad")
            h = d.HZ[a] + z0
            if name in ("tos", "hijo1"):
                brazo(a, 1, f0, (-2.0, 0, -0.42 if a is jn else -0.1))
                tose(a, T(0.12), n=3 if name == "hijo1" else 2)
                a.face(T(1.0) if name == "tos" else T(1.15), "sad")
                pl(f0, f1, (CU + 0.15, -1.2, h + 0.15), (CU, 1.9, h - 0.2), (CU + 0.12, -0.75, h + 0.12), (CU, 1.9, h - 0.18), lens=28)
            else:
                a.look(f0, pitch=0.12, dur=1)
                key(a.neck, "rotation_euler", f0, 0.22, index=1, interp="CONSTANT")
                a.look(T(0.4), yaw=0.5, dur=4)                        # espía a ver si le creyeron
                a.look(T(0.72), yaw=0.0, dur=4)
                pl(f0, f1, (CU + 0.1, -0.05, h + 0.05), (CU, 1.9, h - 0.12), (CU + 0.08, 0.2, h + 0.03), (CU, 1.9, h - 0.1), lens=28)
        elif name in ("frente", "supo"):
            encama(jn, f0, "sheepish" if name == "frente" else "sad")
            pon(ma, f0, CU - 1.2, BY - 0.42, PI / 2 - 0.12, "neutral")
            brazo(ma, 1, f0, (-0.7, 0, 0))
            brazo(ma, 1, T(0.12), (-1.42, 0, 0.0), dur=8)
            ma.look(f0, pitch=0.12, dur=1)
            jn.look(f0, yaw=-0.4, pitch=-0.1, dur=1)
            if name == "supo":
                ma.look(T(0.5), yaw=-0.95, dur=8)
                ma.face(T(0.55), "smile")
            pl(f0, f1, (CU - 0.35, -1.75, 1.75), (CU - 0.55, 1.8, 1.4), (CU - 0.4, -1.35, 1.72), (CU - 0.55, 1.8, 1.42), lens=27)
        elif name in ("fria", "grave"):
            pon(ma, f0, CU - 0.9, 0.9, 0.35, "neutral")
            ma.look(f0, yaw=0.35, pitch=0.1, dur=1)
            if name == "fria":
                ma.look(T(0.3), yaw=-0.35, dur=6)
                ma.face(T(0.35), "determined")
            else:
                ma.face(f0, "worried")
                brazo(ma, 1, f0, (-2.2, 0, 0.35))
                ma.look(T(0.7), yaw=-0.2, pitch=0.05, dur=7)
                ma.face(T(0.75), "smile")
            cu(ma, f0, f1, CU - 0.9, 0.9, 0.35, d=2.2, side=0.1, push=0.35, lens=29, baja=0.18)
        elif name == "novas":
            z0 = encama(jn, f0, "happy")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (0, 2.4 * w, 0))
            d.salta(jn.root, f0, f1, 0.07, z=z0, paso=8)
            pl(f0, f1, (CU + 0.1, -0.4, 1.6), (CU, 1.9, 1.42), (CU + 0.08, -0.1, 1.6), (CU, 1.9, 1.45), lens=27)
        elif name == "sopa":
            encama(jn, f0, "happy")
            pose(jn, f0, "reach")
            con(sop[0], f0, (CU, BY - 0.72, 0.92))
            key(sop[0], "scale", f0, (1.25,) * 3, interp="CONSTANT")
            humea(f0, f1, CU + 0.32, BY - 0.66, 1.1, 0.12)
            pl(f0, f1, (CU + 0.1, -0.35, 1.75), (CU, 1.7, 1.25), (CU + 0.08, -0.05, 1.7), (CU, 1.7, 1.27), lens=28)
        elif name in ("cobija", "mejor", "quiso", "quiso2"):
            sofa2(f0, f1, ma, jn, 0)
            if name == "cobija":                                      # les cae encima
                key(cob[0], "location", f0, (SA, SY - 0.46, SEAT + 1.0), interp="LINEAR")
                key(cob[0], "location", f0 + 8, (SA, SY - 0.46, SEAT + 0.12))
                vis(sop[0], f0, False)
                for g in vap:
                    key(g, "scale", f0, (0, 0, 0), interp="CONSTANT")
                pl(f0, f1, (SA + 0.1, -2.7, 1.55), (SA, 0.6, 1.2), (SA + 0.08, -2.4, 1.5), (SA, 0.6, 1.2), lens=28)
            elif name == "mejor":
                for i, w in ((0, 1), (1, -1)):
                    brazo(jn, i, f0, (0, 2.1 * w, 0))
                jn.look(T(0.6), yaw=0.55, dur=6)
                ma.look(T(0.7), yaw=-0.55, pitch=0.15, dur=7)
                pl(f0, f1, (SA + 0.15, -2.6, 1.5), (SA + 0.1, 0.6, 1.27), (SA + 0.12, -2.25, 1.48), (SA + 0.1, 0.6, 1.29), lens=28)
            elif name == "quiso":
                z = d.z_sentado(ma, SEAT)
                for df, x, dz in ((0, SA + 1.25, 0.6), (8, SA + 0.62, -0.04), (12, SA + 0.62, 0.06), (16, SA + 0.62, 0)):
                    key(ma.root, "location", f0 + df, (x, SY - 0.2, z + dz), interp="LINEAR")
                jn.look(f0, yaw=0.5, dur=1)
                pl(f0, f1, (SA - 0.1, -2.6, 1.5), (SA + 0.14, 0.6, 1.24), (SA - 0.04, -2.35, 1.5), (SA + 0.14, 0.6, 1.27), lens=28)
            else:
                ma.face(f0, "smile")
                ma.look(f0, yaw=-0.6, pitch=0.22, dur=1)
                jn.look(f0, yaw=0.5, pitch=-0.12, dur=1)
                pl(f0, f1, (SA + 0.2, -2.35, 1.6), (SA + 0.16, 0.6, 1.36), (SA + 0.18, -2.05, 1.6), (SA + 0.16, 0.6, 1.38), lens=28)
        elif name == "cari":
            rebota(TA, f0, f1)
            pon(jn, f0, TV + 0.95, 0.75, -0.75, "happy")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (0, 2.2 * w, 0))
            d.salta(jn.root, f0, f1, 0.18, paso=8)
            pl(f0, f1, (TV + 0.45, -1.75, 1.25), (TV + 0.3, 1.5, 1.12), (TV + 0.42, -1.35, 1.25), (TV + 0.28, 1.5, 1.14), lens=27)
        elif name in ("veinte", "llaman"):
            if name == "veinte":
                jc.move(f0, f1, (PA + 2.0, 0.5, 0), (PA + 0.45, 0.55, 0), gait="walk")
                jc.face(f0, "sleep")
                pl(f0, f1, (PA + 0.75, -3.1, 1.5), (PA + 0.7, 1.0, 1.25), (PA + 0.3, -2.9, 1.5), (PA + 0.15, 1.0, 1.27), lens=28)
            else:
                pon(jc, f0, PA + 0.35, 0.6, -0.25, "neutral")
                jc.look(T(0.1), yaw=-0.95, dur=5)
                jc.face(T(0.25), "wow")
                key(hoja, "rotation_euler", T(0.35), (0, 0, 0))
                key(hoja, "rotation_euler", T(0.75), (0, 0, 0.7), interp="CONSTANT")
                pl(f0, f1, (PA + 0.2, -2.3, 1.55), (PA, 1.0, 1.35), (PA + 0.15, -1.9, 1.55), (PA - 0.05, 1.0, 1.37), lens=28)
        elif name == "regana":
            encama(hi, f0, "sheepish")
            hi.look(f0, yaw=-0.5, dur=1)
            pon(jc, f0, CU - 1.2, BY - 0.6, PI / 2 - 0.3, "angry")
            for q in range(f0, f1, 5):                                # dedo que regaña
                key(jc.shoulders[1], "rotation_euler", q, (-2.0 + 0.3 * (1 if (q // 5) % 2 else -1), 0, 0.1))
            jc.face(T(0.8), "neutral")
            pl(f0, f1, (CU - 0.3, -1.6, 1.7), (CU - 0.5, 1.7, 1.35), (CU - 0.35, -1.25, 1.68), (CU - 0.5, 1.7, 1.37), lens=27)
        elif name == "entiende":
            pon(jc, f0, CU - 1.0, 0.6, 0.15, "wow")
            jc.look(f0, yaw=0.35, pitch=0.05, dur=1)
            jc.look(T(0.65), yaw=0.0, pitch=-0.1, dur=11)
            jc.face(T(0.75), "smile")
            cu(jc, f0, f1, CU - 1.0, 0.6, 0.15, d=1.85, side=0.1, push=0.45, lens=29, baja=0.2)
        elif name == "pasillo":
            key(hoja, "rotation_euler", f0, (0, 0, 1.1), interp="LINEAR")
            key(hoja, "rotation_euler", T(0.35), (0, 0, 0), interp="CONSTANT")
            ma.move(f0, f1, (PA - 0.85, 1.35, 0), (PA + 0.75, 1.25, 0), gait="walk")
            ma.face(f0, "smile")
            pl(f0, f1, (PA + 0.2, -2.9, 1.6), (PA + 0.05, 1.6, 1.35), (PA + 0.35, -2.6, 1.6), (PA + 0.3, 1.6, 1.37), lens=28)
        elif name in ("jefe1", "jefe1b", "jefe2", "jefe2b"):          # la misma escena, veinte años después
            a = ma if name.startswith("jefe1") else jc
            x, y = PA + 0.35, 0.9
            al_telefono(a, f0, x, y, 0.0, "sad")
            if not name.endswith("b"):
                tose(a, T(0.12), n=3)
                a.face(T(1.1), "sad")
                a.look(T(1.2), yaw=-0.25, dur=5)
                cu(a, f0, f1, x + 0.1, y, 0.0, d=2.75 if a is ma else 2.3, side=0.0, push=0.4, lens=28, baja=0.16)
            else:
                key(a.neck, "rotation_euler", f0, 0.18, index=1, interp="CONSTANT")
                a.look(T(0.45), yaw=-0.55, dur=5)
                a.face(T(0.5), "smile")
                cu(a, f0, f1, x + (0.2 if a is ma else 0.12), y, 0.0, d=2.5 if a is ma else 1.95, side=0.0, push=0.25, lens=28, baja=0.16)
        elif name == "finges":
            key(hoja, "rotation_euler", f0, (0, 0, 1.75), interp="CONSTANT")
            pon(hi, f0, PA - 0.95, 1.55, 0.35, "determined")
            pose(hi, f0, "jarras")
            hi.look(f0, yaw=0.35, pitch=-0.2, dur=1)
            hi.face(T(1.1), "smile")
            al_telefono(jc, f0, PA + 0.55, 0.85, 0.0, "neutral")
            jc.look(T(0.25), yaw=-0.95, pitch=0.12, dur=5)
            jc.face(T(0.3), "panico")
            pl(f0, f1, (PA - 0.1, -2.35, 1.5), (PA - 0.15, 1.2, 1.2), (PA - 0.12, -1.9, 1.48), (PA - 0.15, 1.2, 1.22), lens=28)
        elif name == "gravisimo":
            pon(jc, f0, PA + 0.35, 0.9, -0.15, "sheepish")
            brazo(jc, 1, f0, (-2.1, 0, -0.45))
            jc.look(f0, yaw=-0.6, pitch=0.15, dur=1)
            jc.look(T(0.55), yaw=0.1, dur=5)
            jc.face(T(0.5), "happy")
            cu(jc, f0, f1, PA + 0.35, 0.9, -0.15, d=1.85, side=0.05, push=0.3, lens=29, baja=0.18)
        elif name == "fin":
            sofa2(f0, f1, jc, hi, 1)
            brazo(hi, 0, f0, (0, 2.0, 0))
            hi.look(T(0.7), yaw=0.55, pitch=-0.1, dur=6)
            jc.look(T(0.6), yaw=-0.55, pitch=0.12, dur=7)
            jc.look(T(1.25), yaw=0.0, dur=6)
            pl(f0, f1, (SA + 0.1, -2.5, 1.5), (SA + 0.02, 0.6, 1.22), (SA + 0.06, -1.95, 1.48), (SA + 0.02, 0.6, 1.25), lens=28)
        else:
            raise ValueError("plano sin escena: " + name)

    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    quien = {"j1": jn, "h1": hi, "h2": hi, "j2": jc, "j3": jc, "j4": jc, "m1": ma, "m2": ma, "m3": ma}
    d.cierra(END, quien, tl["lines"], ("cua_luz", "sal_luz", "tel_luz", "psl_luz"), (hoja, ter, TA[0], TB[0]))
    return END
