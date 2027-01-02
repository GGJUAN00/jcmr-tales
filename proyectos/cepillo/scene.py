"""MOJABAS EL CEPILLO. Baño (BA) con «antes» (azulejos rosados, años 2000) y «después» (moderno), y el cuarto (CUA) para el grito y la cama.
El lavamanos está al fondo (y = +2.1); los personajes lo miran de frente con yaw = PI."""
import json, math, os, random
import bpy
import isla_hogar as HO
from isla_hogar import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
BA = 420
SX, SY, SZ = -2.6, 0.6, 0.9          # centro del lavamanos (pared izquierda) y su altura
AX, FY = SX + 0.66, -PI / 2 - 0.55     # dónde se para quien usa el lavamanos y hacia dónde mira (3/4 a cámara)
R2.OUTFITS["hijo_jc"] = dict(R2.OUTFITS["nico"], skin="#8d5a3b", shirt=("stripes", "#2eae5a", "#ffffff"), sleeve=("stripes", "#2eae5a", "#ffffff"),
                             hair=("curly", "#17100c"), pants=("shorts", "#ff9f1c"))
AGUA = "#8fdcff"


def cepillo(name, c):
    """Origen en el agarre; las cerdas arriba (+Z)."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    box(name + "_m", (0.028, 0.02, 0.2), (0, 0, 0.06), P(c, 0.35), g, bevel=0.008)
    box(name + "_c", (0.03, 0.032, 0.05), (0, 0.01, 0.165), P(c, 0.35), g, bevel=0.008)
    for k in range(6):
        box(name + "_s", (0.024, 0.028, 0.012), (0, 0.033, 0.147 + k * 0.0072), P("#ffffff" if k % 2 else "#7fd3ff", 0.6), g, bevel=0.003)
    return g


def pasta(name):
    """Tubo de pasta acostado, gordo y sin apretar."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    cyl(name + "_t", 0.045, 0.24, (0, 0, 0), P("#ffffff", 0.35), g, rot=(0, PI / 2, 0), verts=24)
    box(name + "_f", (0.03, 0.1, 0.012), (-0.135, 0, 0), P("#ffffff", 0.35), g)
    cyl(name + "_tapa", 0.028, 0.05, (0.145, 0, 0), P("#2f6fdc", 0.3), g, rot=(0, PI / 2, 0), verts=18)
    box(name + "_r", (0.13, 0.093, 0.04), (0.0, 0, 0.0), P("#e8322e", 0.4), g, bevel=0.01)
    box(name + "_r2", (0.06, 0.096, 0.012), (0.0, 0, 0.02), P("#ffffff", 0.4), g)
    return g


def set_bano(an, de):
    """El lavamanos va en la pared IZQUIERDA (x = -3): de frente, la cámara ve a quien se cepilla de perfil."""
    g = C.room("ban", (BA, 0, 0), (6.0, 5.0, 3.3), wall="#9fd3e3", floor=LK.checker("#e9f3f6", "#7fbfd6", 7.0, 0.5), wainscot="#9fd3e3")
    C.area_light("ban_luz", (BA, -2.4, 3.0), 3.6, 11, "#fff4e2", rot=(0.95, 0, 0))
    W = -2.9                                                          # cara interior de la pared del lavamanos
    for q0, c1, c2, mueble in ((an, "#ff9fbb", "#ffe3ec", "#e85d75"), (de, "#9fd8cc", "#eefaf7", "#3c4a5c")):
        q = empty("ban_" + q0.name, (BA, 0, 0), q0)
        box("az", (0.03, 4.9, 1.5), (W + 0.02, 0, 0.75), LK.checker(c1, c2, 12.0, 0.5), q)
        box("az_f", (5.9, 0.03, 1.5), (0, 2.42, 0.75), LK.checker(c1, c2, 12.0, 0.5), q)
        box("mueble", (0.62, 1.5, SZ - 0.05), (SX, SY, (SZ - 0.05) / 2), P(mueble, 0.45), q, bevel=0.03)
        for k in (-1, 1):
            box("pu", (0.02, 0.66, 0.62), (SX + 0.31, SY + 0.35 * k, 0.42), P(mueble, 0.35), q, bevel=0.02)
            sphere("po", 0.025, (SX + 0.33, SY + 0.08 * k, 0.55), C.metal("#dfe4ea", 0.2), q, seg=12)
    box("top", (0.7, 1.6, 0.06), (SX, SY, SZ - 0.02), P("#c9b99c", 0.35), g, bevel=0.02)
    sphere("lav", 0.32, (SX + 0.02, SY, SZ + 0.005), P("#ffffff", 0.12), g, scale=(0.85, 1.25, 0.22), seg=32)
    sphere("lav_h", 0.26, (SX + 0.02, SY, SZ + 0.03), P("#b9dbe6", 0.1), g, scale=(0.85, 1.25, 0.12), seg=28)
    cyl("gr_b", 0.035, 0.22, (SX - 0.25, SY, SZ + 0.1), C.metal("#dfe4ea", 0.15), g, verts=16)
    cyl("gr_p", 0.024, 0.2, (SX - 0.16, SY, SZ + 0.2), C.metal("#dfe4ea", 0.15), g, rot=(0, PI / 2, 0), verts=14)
    for k in (-1, 1):
        sphere("ll", 0.04, (SX - 0.25, SY + 0.16 * k, SZ + 0.12), P("#e8322e" if k < 0 else "#2f6fdc", 0.3), g, seg=12)
    box("esp_m", (0.04, 1.3, 1.0), (W + 0.05, SY, 1.95), "#ffffff", g, bevel=0.02)
    box("esp", (0.03, 1.18, 0.88), (W + 0.08, SY, 1.95), C.glow("#bfe3f2", 0.35), g)
    box("esp_b", (0.031, 0.45, 0.88), (W + 0.085, SY - 0.3, 1.95), C.glow("#e9f7ff", 0.5), g, rot=(0.5, 0, 0))
    cyl("vaso", 0.055, 0.14, (SX - 0.12, SY - 0.55, SZ + 0.07), P("#ffd23f", 0.3), g, verts=18)
    box("toa_b", (0.05, 0.7, 0.05), (W + 0.05, -1.4, 1.55), C.metal("#dfe4ea", 0.2), g)
    box("toa", (0.06, 0.6, 0.8), (W + 0.08, -1.4, 1.15), P("#ffb15c", 0.9), g, bevel=0.04)
    for k in range(10):                                               # cortina de la ducha al fondo
        box("cor", (0.24, 0.04, 2.0), (0.4 + k * 0.22, 2.1, 1.25), P("#ffd23f" if k % 2 else "#ffffff", 0.8), g, rot=(0, 0, 0.35 * (1 if k % 2 else -1)))
    box("cor_b", (2.4, 0.04, 0.04), (1.4, 2.1, 2.28), C.metal("#dfe4ea", 0.2), g)
    box("tap", (0.6, 1.0, 0.03), (SX + 0.75, SY, 0.02), P("#7ec8ff", 0.95), g, bevel=0.01)
    box("pu_m", (0.1, 1.2, 2.5), (2.95, -0.6, 1.25), "#ffffff", g)
    box("pu_h", (0.06, 1.05, 2.35), (2.9, -0.6, 1.2), P("#c98645", 0.5), g, bevel=0.02)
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
    set_bano(antes, despues)
    cua = set_cuarto()
    for k in ("des", "deb", "blo"):
        cua[k].scale = (0, 0, 0)
    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    ma = R2.make("maestra", FAR, scale=1.05, name="Mama")
    hi = R2.make("hijo_jc", FAR, scale=0.62, name="Hijo")
    avs = (jc, jn, ma, hi)

    cn, cj, ch = cepillo("cep_n", "#2eae5a"), cepillo("cep_j", "#2f6fdc"), cepillo("cep_h", "#ff7b1c")
    tubo = pasta("tubo")
    chorro = empty("chorro", FAR)
    chorro["s0"] = 1.0
    cyl("ch", 0.016, 0.24, (0, 0, -0.12), C.glow(AGUA, 1.3), chorro, verts=12)
    gotas = []
    for k in range(8):
        g = empty(f"gota{k}", FAR)
        g["s0"] = 1.0
        sphere("go", 0.018, (0, 0, 0), C.glow(AGUA, 1.6), g, scale=(1, 1, 1.4), seg=10)
        gotas.append(g)
    brillo = empty("brillo", FAR)                                    # destello de «limpio»
    brillo["s0"] = 1.0
    for k in range(4):
        a = k * PI / 4
        box("br", (0.16, 0.01, 0.022), (0, 0, 0), C.glow("#ffd84a", 1.1), brillo, rot=(0, a, 0))
    esp = empty("espanto", FAR)
    esp["s0"] = 1.0
    for k in range(7):
        a = -0.95 + k * 0.317
        box("es", (0.035, 0.02, 0.2), (0.62 * math.sin(a), 0, 0.62 * math.cos(a)), C.glow("#ffe14d", 1.5), esp, rot=(0, a, 0), bevel=0.01)
    luna = empty("luna", FAR)
    luna["s0"] = 1.0
    sphere("lu", 0.25, (0, 0, 0), C.glow("#fff3c4", 2.0), luna, seg=24)

    props = [antes, despues, cn, cj, ch, tubo, chorro, brillo, esp, luna] + gotas
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl, cu = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu
    L = lambda x: BA + x
    K = lambda x: CUA + x
    HZ = d.HZ

    # el cepillo en la mano: CHILD_OF a la mano derecha, encendido solo en los planos donde se agarra
    def agarre(o):
        c = o.constraints.new("CHILD_OF")
        c.name = "mano"
        c.influence = 0.0
        return c
    MANO = {cn: agarre(cn), cj: agarre(cj), ch: agarre(ch)}

    def en_mano(o, a, f):
        c = MANO[o]
        c.target = a.hands[0]
        c.inverse_matrix = __import__("mathutils").Matrix.Identity(4)
        c.influence = 1.0
        c.keyframe_insert("influence", frame=f)
        key(o, "location", f, (0.02, -0.06, -0.1), interp="CONSTANT")
        key(o, "rotation_euler", f, (-PI / 2, 0, 0), interp="CONSTANT")
        key(o, "scale", f, (1.0,) * 3, interp="CONSTANT")

    def suelto(o, f, loc, rot=(0, 0, 0), s=1.0):
        c = MANO[o]
        c.influence = 0.0
        c.keyframe_insert("influence", frame=f)
        key(o, "location", f, loc, interp="CONSTANT")
        key(o, "rotation_euler", f, rot, interp="CONSTANT")
        key(o, "scale", f, (s,) * 3, interp="CONSTANT")

    def en_vaso(f, despues_=False):
        x, y, z = L(SX - 0.12), SY - 0.55, SZ + 0.08
        if despues_:
            suelto(cj, f, (x - 0.02, y, z), (0.12, -0.1, 0))
            suelto(ch, f, (x + 0.025, y + 0.01, z), (-0.1, 0.15, 0))
        else:
            suelto(cn, f, (x, y, z), (0.1, 0.12, 0))
        con(tubo, f, (L(SX + 0.02), SY + 0.55, SZ + 0.05))
        key(tubo, "rotation_euler", f, (0, 0, PI / 2), interp="CONSTANT")

    def agua(f0, f1):
        con(chorro, f0, (L(SX - 0.06), SY, SZ + 0.3))
        rr = random.Random(f0)
        for g in gotas:
            q = f0 + rr.randint(0, 8)
            while q < f1 - 6:
                x, y = L(SX + rr.uniform(-0.05, 0.12)), SY + rr.uniform(-0.12, 0.12)
                for t, z, s in ((0, SZ + 0.1, 1.0), (5, SZ + 0.2 + rr.uniform(0, 0.08), 1.0), (9, SZ + 0.05, 0.6), (10, SZ + 0.05, 0.0)):
                    key(g, "location", q + t, (x, y, z), interp="LINEAR")
                    key(g, "scale", q + t, (s,) * 3, interp="CONSTANT" if t == 10 else "LINEAR")
                q += 11 + rr.randint(0, 5)

    def destello(f0, f1, loc):
        con(brillo, f0, loc)
        for q in range(f0, f1, 4):
            s = 1.0 if ((q - f0) // 4) % 2 else 0.6
            key(brillo, "scale", q, (s,) * 3, interp="LINEAR")
            key(brillo, "rotation_euler", q, (0, (q - f0) * 0.06, 0), interp="LINEAR")

    def frota(a, f0, f1, amp=0.25, paso=3, x=-1.55, z=0.25):
        """Cepilla el aire / sacude: el antebrazo va y viene."""
        for q in range(f0, f1, paso):
            s = 1 if ((q - f0) // paso) % 2 else -1
            key(a.shoulders[0], "rotation_euler", q, (x, 0, z + amp * s))

    def cama(a, f, face="smile", z=0.62):
        pon(a, f, K(-2.1), 1.2, 0.0, face, z=z)

    CUPO = (L(SX - 0.12), SY - 0.55, SZ + 0.12)                    # el vaso de los cepillos
    TUBO = (L(SX + 0.02), SY + 0.55, SZ + 0.06)                     # la pasta

    def lavamanos(a, f, face, giro=0.55):
        pon(a, f, L(AX), SY, -giro, face)          # yaw 0 = mira a cámara; negativo = gira hacia el lavamanos

    def plano_lav(f0, f1, cerca=False):                              # de frente-lado: se ve la cara y el lavamanos
        if cerca:
            pl(f0, f1, (L(SX + 1.25), SY - 1.25, 1.35), (L(SX + 0.4), SY + 0.05, 1.0), (L(SX + 1.1), SY - 1.05, 1.3), (L(SX + 0.4), SY + 0.05, 1.0), lens=28)
        else:
            pl(f0, f1, (L(SX + 2.1), SY - 2.4, 1.6), (L(SX + 0.45), SY + 0.1, 1.0), (L(SX + 1.8), SY - 2.0, 1.55), (L(SX + 0.45), SY + 0.1, 1.0), lens=26)

    def plano_chorro(f0, f1):
        pl(f0, f1, (L(SX + 0.85), SY - 0.8, SZ + 0.42), (L(SX + 0.05), SY, SZ + 0.15), (L(SX + 0.72), SY - 0.66, SZ + 0.38), (L(SX + 0.05), SY, SZ + 0.15), lens=30)

    def plano_obj(f0, f1, o):
        pl(f0, f1, (o[0] + 0.62, o[1] - 0.55, o[2] + 0.3), o, (o[0] + 0.5, o[1] - 0.45, o[2] + 0.26), o, lens=34)

    DE = ("veinte", "hijo", "jura", "toca2", "pasta", "igual", "lunes", "entiende", "mojado2", "noche", "pillado", "fin", "fin2")
    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        con(despues if name in DE else antes, f0)
        en_vaso(f0, name in DE)
        if name == "grito":                                           # cuarto: mamá en la puerta, el niño en la cama
            cama(jn, f0, "sleep")
            jn.face(T(0.55), "panico")
            con(esp, T(0.55), (K(-2.1), 1.2, 1.55))
            pon(ma, f0, K(0.4), 0.0, -0.7, "angry")
            pose(ma, f0, "jarras")
            pl(f0, f1, (K(-0.4), -2.9, 1.8), (K(-0.9), 0.9, 1.1), (K(-0.5), -2.4, 1.75), (K(-1.0), 0.9, 1.1), lens=24)
        elif name == "corre":
            n = T(0.35)
            cama(jn, f0, "panico")
            key(jn.root, "location", n, (K(-2.1), 0.6, 0.62), interp="LINEAR")
            key(jn.root, "location", min(f1, n + 10), (K(-1.0), -0.6, 0.0), interp="LINEAR")
            key(jn.root, "location", f1, (K(1.0), -1.6, 0.0), interp="LINEAR")
            key(jn.root, "rotation_euler", n, 0.9, index=2, interp="CONSTANT")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (0, 1.9 * w, 0))
            d.salta(jn.root, n + 10, f1, 0.12, paso=5)
            pl(f0, f1, (K(-1.4), -3.4, 1.4), (K(-1.6), 0.6, 0.8), (K(-0.6), -3.0, 1.35), (K(-0.4), 0.0, 0.75), lens=22)
        elif name in ("moja", "agua", "sacude"):
            lavamanos(jn, f0, "determined" if name != "sacude" else "grin", giro=0.75)
            brazo(jn, 0, f0, (-1.6, 0, 0.2))
            en_mano(cn, jn, f0)
            agua(f0, f1)
            if name == "sacude":
                frota(jn, f0, f1, amp=0.45, paso=3)
                key(chorro, "scale", f0, (0, 0, 0), interp="CONSTANT")
                plano_lav(f0, f1, cerca=True)
            elif name == "moja":
                plano_lav(f0, f1)
            else:
                pon(jn, f0, L(AX + 0.25), SY + 0.45, -0.75, "determined")
                suelto(cn, f0, (L(SX + 0.02), SY - 0.02, SZ + 0.12), (0.5, -0.3, 0.2))
                for q in range(f0, f1, 5):
                    key(cn, "location", q, (L(SX + 0.02), SY - 0.02 + 0.03 * (1 if ((q - f0) // 5) % 2 else -1), SZ + 0.12), interp="LINEAR")
                plano_chorro(f0, f1)
        elif name in ("sonido", "chiqui"):                            # «cepilla» el aire frente a la boca
            lavamanos(jn, f0, "grin" if name == "chiqui" else "happy", giro=0.0)
            brazo(jn, 0, f0, (-2.2, 0, 0.55))
            en_mano(cn, jn, f0)
            frota(jn, f0, f1, amp=0.3, paso=3, x=-2.2, z=0.55)
            cu(jn, f0, f1, L(AX), SY, 0.0, d=2.0 if name == "chiqui" else 2.3, side=0.12, push=0.4, lens=30, baja=0.2)
        elif name in ("toca", "dedo"):                                # mamá toca el cepillo en el vaso
            pon(ma, f0, L(AX + 0.05), SY - 0.5, -0.6, "worried" if name == "toca" else "neutral")
            brazo(ma, 0, f0, (-1.15, 0, 0.15))
            pon(jn, f0, L(AX + 0.55), SY + 0.75, -0.3, "worried")
            jn.look(f0, yaw=-0.4, pitch=0.1, dur=1)
            if name == "toca":
                pl(f0, f1, (L(AX + 1.7), SY - 2.7, 1.75), (L(AX - 0.1), SY - 0.1, 1.2), (L(AX + 1.45), SY - 2.35, 1.7), (L(AX - 0.1), SY - 0.1, 1.2), lens=26)
            else:
                key(ma.shoulders[0], "rotation_euler", T(0.5), (-1.25, 0, 0.12))
                plano_obj(f0, f1, CUPO)
        elif name == "mojado":
            pon(ma, f0, L(AX + 0.1), SY - 0.4, 0.35, "smile")
            pose(ma, f0, "jarras")
            pon(jn, f0, L(AX + 0.95), SY - 1.25, -0.3, "happy")
            destello(f0, f1, (CUPO[0], CUPO[1], CUPO[2] + 0.3))
            cu(ma, f0, f1, L(AX + 0.1), SY - 0.4, 0.35, d=2.5, side=-0.1, push=0.5, lens=28, baja=0.2)
        elif name == "cama":
            n = T(0.4)
            pon(jn, f0, K(-2.1), -0.2, 0.0, "happy")
            key(jn.root, "location", f0, (K(-2.1), -0.3, 0.0), interp="LINEAR")
            key(jn.root, "location", n, (K(-2.1), 0.8, 1.0), interp="LINEAR")
            key(jn.root, "location", n + 6, (K(-2.1), 1.2, 0.62), interp="LINEAR")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (0, 2.2 * w, 0))
            pl(f0, f1, (K(-1.0), -2.5, 1.4), (K(-2.0), 0.9, 0.85), (K(-1.2), -2.2, 1.35), (K(-2.0), 1.0, 0.85), lens=24)
        elif name == "invicto":
            cama(jn, f0, "grin")
            pose(jn, f0, "vee")
            destello(f0, f1, (K(-2.1), 1.2, 1.75))
            cu(jn, f0, f1, K(-2.1), 1.2, 0.0, d=1.9, side=0.1, push=0.45, lens=29, baja=0.2, z=0.62)
        elif name in ("veinte", "hijo"):                              # baño moderno: JC entra, el hijo sale corriendo
            pon(jc, f0, L(0.9), -1.1, -0.9, "neutral")
            if name == "veinte":
                lavamanos(hi, f0, "grin", giro=0.5)
                agua(f0, T(0.8))
                pl(f0, f1, (L(0.6), -3.4, 1.9), (L(-0.4), 0.6, 1.0), (L(0.3), -3.0, 1.8), (L(-0.5), 0.6, 1.0), lens=22)
            else:
                pon(hi, f0, L(AX), SY, 1.2, "grin")
                key(hi.root, "location", f1, (L(0.8), -0.9, 0), interp="LINEAR")
                d.salta(hi.root, f0, f1, 0.1, paso=5)
                pl(f0, f1, (L(-0.6), -3.2, 1.4), (L(-0.7), 0.3, 0.8), (L(-0.3), -2.9, 1.35), (L(0.0), 0.0, 0.8), lens=24)
        elif name == "jura":
            pon(hi, f0, L(0.6), -0.6, 0.15, "smile")
            pose(hi, f0, "rezo")
            cu(hi, f0, f1, L(0.6), -0.6, 0.15, d=1.7, side=0.1, push=0.4, lens=30, baja=0.2)
        elif name == "toca2":
            pon(jc, f0, L(AX + 0.1), SY - 0.5, -0.6, "neutral")
            brazo(jc, 0, f0, (-1.0, 0, 0.12))
            key(jc.shoulders[0], "rotation_euler", T(0.4), (-1.2, 0, 0.1))
            plano_obj(f0, f1, CUPO)
        elif name in ("pasta", "igual", "lunes"):
            if name != "igual":
                pon(jc, f0, L(AX + 0.05), SY + 0.45, -0.5, "neutral" if name == "pasta" else "wow")
                jc.look(f0, pitch=0.35, dur=1)
            if name == "pasta":
                plano_lav(f0, f1)
            elif name == "igual":
                destello(f0, f1, (TUBO[0] + 0.12, TUBO[1] - 0.05, TUBO[2] + 0.2))
                plano_obj(f0, f1, TUBO)
            else:
                jc.look(f0, yaw=0.3, pitch=0.0, dur=1)
                cu(jc, f0, f1, L(AX + 0.05), SY + 0.45, -0.5, d=1.8, side=0.15, push=0.4, lens=30, baja=0.2)
        elif name == "entiende":
            pon(jc, f0, L(-0.2), 0.0, -0.15, "neutral")
            jc.look(f0, yaw=-0.45, pitch=0.12, dur=1)
            jc.look(T(0.6), yaw=0.0, pitch=-0.08, dur=9)
            jc.face(T(0.65), "wow")
            cu(jc, f0, f1, L(-0.2), 0.0, -0.15, d=2.0, side=0.05, push=0.5, lens=29, baja=0.2)
        elif name in ("recuerdo", "revisa", "gana"):                  # antes: mamá mira la pasta y no dice nada
            if name != "revisa":
                pon(ma, f0, L(AX + 0.05), SY + 0.45, -0.5, "neutral" if name == "recuerdo" else "smile")
                ma.look(f0, pitch=0.35, dur=1)
            if name == "recuerdo":
                plano_lav(f0, f1)
            elif name == "revisa":
                destello(f0, f1, (TUBO[0] + 0.12, TUBO[1] - 0.05, TUBO[2] + 0.2))
                plano_obj(f0, f1, TUBO)
            else:
                ma.look(f0, yaw=0.5, pitch=0.0, dur=1)
                ma.face(T(0.3), "happy")
                pon(jn, f0, L(0.0), -0.2, 0.9, "grin")
                key(jn.root, "location", f1, (L(1.3), -0.9, 0), interp="LINEAR")
                d.salta(jn.root, f0, f1, 0.1, paso=5)
                pl(f0, f1, (L(0.2), -3.0, 1.75), (L(-0.9), 0.6, 1.1), (L(0.4), -2.7, 1.7), (L(-0.8), 0.6, 1.1), lens=24)
        elif name == "mojado2":
            pon(jc, f0, L(AX + 0.1), SY - 0.3, 0.45, "smile")
            pon(hi, f0, L(0.2), -0.6, -0.5, "grin")
            pose(jc, f0, "jarras")
            destello(f0, f1, (CUPO[0], CUPO[1], CUPO[2] + 0.3))
            pl(f0, f1, (L(0.5), -2.9, 1.6), (L(-0.9), 0.2, 1.15), (L(0.3), -2.6, 1.55), (L(-0.9), 0.2, 1.15), lens=25)
        elif name == "noche":                                         # de noche: JC moja SU cepillo a escondidas
            lavamanos(jc, f0, "hum", giro=0.35)
            brazo(jc, 0, f0, (-1.55, 0, 0.2))
            en_mano(cj, jc, f0)
            agua(f0, f1)
            jc.look(f0, yaw=0.6, dur=1)
            jc.look(T(0.6), yaw=-0.6, dur=6)
            plano_lav(f0, f1)
        elif name == "pillado":
            lavamanos(jc, f0, "panico", giro=-0.3)
            brazo(jc, 0, f0, (-1.55, 0, 0.2))
            en_mano(cj, jc, f0)
            pon(hi, f0, L(0.9), -0.7, -0.9, "angry")
            pose(hi, f0, "jarras")
            con(esp, T(0.2), (L(AX), SY, HZ[jc] + 0.3))
            pl(f0, f1, (L(0.2), -3.2, 1.5), (L(-0.8), 0.2, 1.0), (L(0.0), -2.9, 1.45), (L(-0.8), 0.2, 1.0), lens=24)
        elif name in ("fin", "fin2"):
            lavamanos(jc, f0, "sheepish" if name == "fin" else "grin", giro=0.0)
            brazo(jc, 0, f0, (-2.2, 0, 0.55))
            en_mano(cj, jc, f0)
            frota(jc, f0, f1, amp=0.25, paso=4, x=-2.2, z=0.55)
            if name == "fin":
                cu(jc, f0, f1, L(AX), SY, 0.0, d=1.7, side=0.15, push=0.35, lens=30, baja=0.2)
            else:
                pon(hi, f0, L(0.7), -0.6, -0.9, "neutral")
                pose(hi, f0, "jarras")
                hi.face(T(1.2), "happy")
                pl(f0, f1, (L(0.3), -3.0, 1.45), (L(-0.8), 0.2, 1.0), (L(0.1), -2.7, 1.4), (L(-0.8), 0.2, 1.0), lens=24)
        else:
            raise ValueError("plano sin escena: " + name)

    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    quien = {"m1": ma, "m2": ma, "j1": jn, "j2": jc, "j3": jc, "h1": hi, "h2": hi}
    d.cierra(END, quien, tl["lines"], ("ban_luz", "cua_luz"), ())
    return END
