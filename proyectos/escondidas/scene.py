"""LAS ESCONDIDAS DETRÁS DE LA CORTINA. Sala (180) con «antes» y «después» y cortina hasta el piso; cocina (60) con el refrigerador."""
import json, math, os
import bpy
import isla_hogar as HO
from isla_hogar import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
PIEL = "#8d5a3b"
CX, CY, HY = SA - 2.45, 2.74, 2.97          # centro de la cortina, plano de la cortina y del que se esconde


def bigote_gris(av):
    import isla_pelo
    isla_pelo.bigote(av, "#e4e4e4", ancho=0.11, grueso=0.02, z=-0.092, fino=True)


R2.OUTFITS["hijo_jc"] = dict(R2.OUTFITS["nico"], skin=PIEL, shirt=("stripes", "#2eae5a", "#ffffff"), sleeve=("stripes", "#2eae5a", "#ffffff"),
                             hair=("curly", "#17100c"), pants=("shorts", "#ff9f1c"), shoe="#2eae5a", sole="#ffffff")
R2.OUTFITS["abuelo_jc"] = dict(R2.OUTFITS["papa_jc"], shirt=("vest", "#7a4b2a", "#f3ead8", "#c0392b"), sleeve=("cuff", "#f3ead8"),
                               pants=("formal", "#4a5060"), shoe="#4f9be8", sole="#ffffff", hair=("buzz", "#dcdcdc"), extras=[bigote_gris, M._round_glasses])
R2.OUTFITS["hermanita"] = dict(R2.OUTFITS["maestra"], skin=PIEL, shirt=("dress", "#ff7eb6", "#ffffff", "#ffd23f"), sleeve=("plain", "#ff7eb6"),
                               hair=("buns", "#17100c"), shoe="#ffd23f", sole="#ffffff")


def cortina(name, parent, c1, c2):
    """Cortina colgada de la barra; el empty está arriba para que se mezca desde ahí."""
    g = empty(name, (CX, CY, 2.92), parent)
    cyl(name + "_barra", 0.03, 2.15, (0, -0.02, 0.06), C.metal("#c9a14a", 0.3), g, rot=(0, PI / 2, 0), verts=14)
    for q in (-1, 1):
        sphere(name + "_pomo", 0.055, (1.08 * q, -0.02, 0.06), C.metal("#c9a14a", 0.3), g, seg=14)
    n = 11
    for k in range(n):
        x = -0.92 + 1.84 * k / (n - 1)
        col = c1 if k % 2 == 0 else c2
        cyl(name + "_p", 0.095, 2.66, (x, 0.02 * (k % 2), -1.37), P(col, 0.85), g, verts=16)
    box(name + "_bajo", (1.96, 0.2, 0.07), (0, 0.0, -2.66), P(c2, 0.85), g, bevel=0.03)
    return g


def cojin(name):
    g = empty(name, FAR)
    g["s0"] = 1.0
    box(name + "_c", (0.95, 0.75, 0.2), (0, 0, 0), P("#f0776b", 0.92), g, bevel=0.08)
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
    hoja = HO.set_sala(antes, despues)
    KO = set_cocina()
    ca = cortina("cort_a", antes, "#ff9f1c", "#ffbf5a")
    cd = cortina("cort_d", despues, "#2f6fdc", "#5b98ec")
    bis = bpy.data.objects["nevera_bisagra"]
    C.point_light("nev_luz", (COC - 2.4, 1.75, 1.55), 18, "#e6f2ff", 0.25)

    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    pa = R2.make("papa_jc", FAR, scale=1.0, name="Papa")
    ab = R2.make("abuelo_jc", FAR, scale=0.97, name="Abuelo")
    hi = R2.make("hijo_jc", FAR, scale=0.62, name="Hijo")
    he = R2.make("hermanita", FAR, scale=0.56, name="Hermanita")
    avs = (jc, jn, pa, ab, hi, he)
    co = cojin("cojin")

    ko = [v for v in (KO.values() if isinstance(KO, dict) else ()) if hasattr(v, "location")]
    props = [antes, despues, co] + ko
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl, cu = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu
    L = lambda x: SA + x
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))

    def palabra(f0, f1, p, n=0):
        c = [q["f"] for q in tl["captions"] if q["w"].lower().strip("¡!¿?.…,").startswith(p) and f0 - 3 <= q["f"] < f1]
        return max(f0 + 1, c[n]) if len(c) > n else f0 + 4

    def mece(g, f0, f1, amp=0.025, paso=7):
        """La cortina se mece (alguien se ríe detrás)."""
        s = 1
        for q in range(f0, f1 + 1, paso):
            key(g, "rotation_euler", q, (amp * s, 0, 0), interp="BEZIER")
            s = -s

    def quieta(g, f0):
        key(g, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")

    def pataleta(a, f0, f1, x, y, amp=0.025, paso=5):
        """Los pies se mueven de lado, nerviosos."""
        s = 1
        for q in range(f0, f1, paso):
            key(a.root, "location", q, (x + amp * s, y, 0), interp="LINEAR")
            s = -s

    def escondido(a, f0, f1, x=CX + 0.08, y=HY, wig=True):
        pon(a, f0, x, y, 0.0, "laugh")
        if wig:
            pataleta(a, f0, f1, x, y)

    def nevera(f0, f1, abre=True):
        if abre:
            key(bis, "rotation_euler", f0, (0, 0, 0), interp="LINEAR")
            key(bis, "rotation_euler", f0 + 7, (0, 0, -1.75), interp="LINEAR")
        else:
            key(bis, "rotation_euler", f0, (0, 0, -1.75), interp="CONSTANT")
        key(bis, "rotation_euler", f1, (0, 0, -1.75), interp="CONSTANT")

    def cuenta(a, f0, f1, cerca=False):
        """De espaldas, con el brazo en la pared y la cara escondida."""
        x, y = L(1.95), 2.55
        pon(a, f0, x, y, PI, "sleep")
        brazo(a, 0, f0, (-2.55, 0, -0.35))
        brazo(a, 1, f0, (-0.4, 0, 0.2))
        d.agita(a, f0, f1, idx=(1,), amp=0.12, base=-0.4, paso=8)
        if cerca:
            hz = d.HZ[a]
            pl(f0, f1, (x - 1.0, 3.1, hz + 0.05), (x, 2.55, hz - 0.12), (x - 0.85, 3.08, hz + 0.02), (x, 2.55, hz - 0.1), lens=24)
        else:
            pl(f0, f1, (L(0.3), -1.5, 1.65), (L(1.5), 2.2, 1.25), (L(0.45), -1.15, 1.6), (L(1.6), 2.2, 1.25), lens=22)
        return x, y

    def busca_jarras(a, f0, f1, x, y):
        f2 = f0 + (f1 - f0) // 2
        pose(a, f0, "jarras")
        a.look(f0, yaw=0.5, dur=4)
        a.look(f2, yaw=-0.5, dur=5)
        a.face(f0, "grin" if a is pa else "smile")

    def asoma(a, f0, x, y, yaw, face):
        pon(a, f0, x, y, yaw, face)

    hiders_antes = ("pies", "cortina", "zapatos", "cuenta", "cuenta2", "diez", "busca", "sofa", "hermanita", "vio", "senala", "shh", "guino")
    DE = ("veinte", "tu", "diez2", "zapatitos", "dos", "cuatro", "cuatro2", "abuelo", "abuelo2", "sonrie", "refri")
    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        key(hoja, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        for g in (ca, cd):
            quieta(g, f0)
        sala = name not in ("nevera", "tampoco", "fin")
        if sala:
            con(despues if name in DE else antes, f0)
        cor = cd if name in DE else ca
        if name in hiders_antes and name != "cortina":
            escondido(jn, f0, f1)
        if name in ("veinte", "tu", "diez2", "zapatitos", "dos", "cuatro", "cuatro2", "sonrie", "refri"):
            escondido(hi, f0, f1, x=CX + 0.3)
        if name in ("cuatro", "cuatro2", "sonrie", "refri"):
            escondido(ab, f0, f1, x=CX - 0.3, wig=False)

        if name in ("pies", "zapatitos"):                             # el primer plano: zapatos bajo la cortina
            mece(cor, f0, f1, 0.02)
            tx = CX + (0.12 if name == "pies" else 0.3)
            pl(f0, f1, (tx + 0.4, 1.3, 0.42), (tx, CY, 0.2), (tx + 0.25, 1.75, 0.32), (tx + 0.05, CY, 0.18), lens=30 if name == "pies" else 26)
        elif name in ("zapatos", "dos"):
            mece(cor, f0, f1, 0.012, 5)
            x = CX + (0.08 if name == "zapatos" else 0.3)
            k = 1.0 if name == "zapatos" else 1.9
            ox = 0.15 if name == "zapatos" else -0.15
            pl(f0, f1, (x + ox, HY - 0.97 * k, 0.2), (x, HY, 0.1), (x + ox * 0.7, HY - 0.79 * k, 0.17), (x, HY, 0.1), lens=36 if name == "zapatos" else 30)
        elif name == "cortina":                                       # se asoma por el borde y se tapa la risa
            x = CX + 0.95
            asoma(jn, f0, x, HY - 0.08, -0.15, "grin")
            brazo(jn, 1, f0, (-1.2, 0, 0.3))
            mece(cor, f0, f1, 0.02)
            pl(f0, f1, (CX + 0.95, 0.2, 1.1), (CX + 0.85, 2.9, 0.95), (CX + 0.95, 0.6, 1.05), (CX + 0.85, 2.9, 0.95), lens=30)
        elif name in ("cuenta", "veinte"):
            a = pa if name == "cuenta" else jc
            cuenta(a, f0, f1)
        elif name in ("cuenta2", "tu"):
            a = pa if name == "cuenta2" else jc
            cuenta(a, f0, f1, cerca=True)
            a.face(T(0.5), "happy" if name == "cuenta2" else "smile")
        elif name in ("diez", "diez2"):
            a = pa if name == "diez" else jc
            x, y = L(0.85), -0.35
            pon(a, f0, x, y, 0.25, "grin" if a is pa else "smile")
            busca_jarras(a, f0, f1, x, y)
            if name == "diez2":
                pl(f0, f1, (L(0.9), -3.6, 1.5), (L(-0.6), 1.2, 0.95), (L(0.8), -3.2, 1.5), (L(-0.6), 1.2, 0.95), lens=24)
            else:
                cu(a, f0, f1, x, y, 0.25, d=2.5, side=-0.15, push=0.35, lens=27, baja=0.22)
        elif name == "busca":                                         # pasa junto a la cortina mirando al otro lado
            n = f1 - 4
            pa.move(f0, n, (L(1.0), -0.6, 0), (CX + 0.5, -0.45, 0), gait="walk")
            pa.face(f0, "grin")
            pose(pa, f0, "jarras")
            pa.look(f0, yaw=0.8, pitch=-0.1, dur=4)
            pa.look(T(0.9), yaw=1.1, pitch=0.15, dur=5)
            pl(f0, f1, (L(0.4), -3.5, 1.45), (L(-0.3), 1.2, 0.95), (L(-0.3), -3.4, 1.4), (L(-1.3), 1.4, 0.9), lens=24)
        elif name == "sofa":                                          # levanta el cojín para ver debajo
            x, y = L(0.55), -0.05
            pon(pa, f0, x, y, PI - 1.0, "wow")
            brazo(pa, 0, f0, (-3.0, 0, 0.1))
            brazo(pa, 1, f0, (-3.0, 0, -0.1))
            con(co, f0, (x, y + 0.05, 2.45))
            key(co, "location", f0, (x, y + 0.6, 0.6), interp="LINEAR")
            key(co, "location", T(0.25), (x, y + 0.05, 2.45), interp="LINEAR")
            key(co, "rotation_euler", f0, (0.4, 0, 0), interp="LINEAR")
            key(co, "rotation_euler", T(0.25), (0.15, 0, 0.1), interp="LINEAR")
            pa.look(T(0.3), pitch=0.45, dur=4)
            pl(f0, f1, (L(2.9), -1.5, 1.9), (L(0.5), 0.0, 1.75), (L(2.65), -1.3, 1.85), (L(0.5), 0.0, 1.8), lens=25)
        elif name == "nevera":
            x = COC - 2.4
            pon(pa, f0, x - 0.05, 1.35, PI, "grin")
            brazo(pa, 0, f0, (-1.5, 0, 0.2))
            nevera(f0, f1)
            pl(f0, f1, (COC - 3.4, 2.3, 1.85), (x - 0.05, 1.35, 1.6), (COC - 3.3, 2.15, 1.8), (x - 0.05, 1.35, 1.62), lens=22)
        elif name == "tampoco":
            x, y = COC - 2.05, 1.15
            nevera(f0, f1, False)
            pon(pa, f0, x, y, 0.3, "worried")
            pose(pa, f0, "duda")
            for df, v in ((0, 0.0), (6, 0.12), (12, 0.0)):
                key(pa.root, "location", T(0.25) + df, v, index=2)
            cu(pa, f0, f1, x, y, 0.3, d=2.3, side=0.15, push=0.3, lens=27, baja=0.25)
        elif name == "hermanita":                                     # la hermanita lo ve
            x, y = L(0.35), -0.55
            pon(he, f0, x, y, -0.35, "neutral")
            he.look(f0, yaw=0.3, dur=1)
            he.look(T(0.35), yaw=-0.75, pitch=0.05, dur=4)
            he.face(T(0.4), "wow")
            cu(he, f0, f1, x, y, -0.35, d=1.7, side=0.05, push=0.3, lens=29, baja=0.16)
        elif name == "vio":                                           # lo que ve ella
            mece(ca, f0, f1, 0.015)
            pl(f0, f1, (L(-1.9), 0.4, 0.95), (CX + 0.1, CY, 0.3), (L(-2.0), 0.9, 0.8), (CX + 0.1, CY, 0.25), lens=34)
        elif name == "senala":
            x, y = L(-0.3), -0.6
            yw = math.atan2(-(CX - x), (CY - y)) + PI
            pon(he, f0, x, y, yw, "happy")
            brazo(he, 1, f0, (-1.55, 0, 0.0))
            pon(pa, f0, L(1.35), 0.15, 0.45, "grin")
            pa.look(f0, yaw=0.5, dur=1)
            pa.look(T(0.45), yaw=-0.6, dur=4)
            pa.face(T(0.45), "wow")
            pl(f0, f1, (L(1.2), -2.9, 1.15), (L(-1.0), 1.4, 0.75), (L(1.0), -2.6, 1.1), (L(-1.05), 1.4, 0.75), lens=24)
        elif name == "shh":                                           # papá: ¡shhh!
            x, y = L(0.6), -0.2
            pon(pa, f0, x, y, 0.0, "sheepish")
            brazo(pa, 1, f0, (-2.6, 0, 0.7))
            pa.look(f0, yaw=0.45, pitch=0.2, dur=1)
            pon(he, f0, L(0.05), -0.55, 0.5, "wow")
            cu(pa, f0, f1, x, y, 0.0, d=2.4, side=-0.25, push=0.25, lens=28, baja=0.32)
        elif name == "guino":                                         # y le guiña a la cortina
            x, y = L(-0.15), 0.05
            pon(pa, f0, x, y, -0.3, "grin")
            pa.look(T(0.2), yaw=-0.6, dur=4)
            pon(he, f0, L(0.45), -0.6, 0.2, "laugh")
            he.look(f0, yaw=-0.7, dur=1)
            brazo(he, 0, f0, (-2.2, 0, -0.6))
            mece(ca, f0, f1, 0.02)
            pl(f0, f1, (L(0.75), -2.2, 1.75), (L(-0.75), 1.3, 1.2), (L(0.55), -1.9, 1.7), (L(-0.8), 1.3, 1.2), lens=25)
        elif name in ("cuatro",):                                     # ¡cuatro zapatos!
            mece(cd, f0, f1, 0.012, 6)
            pl(f0, f1, (CX + 0.1, 1.5, 0.3), (CX + 0.02, HY, 0.12), (CX + 0.05, 0.9, 0.42), (CX, HY, 0.15), lens=30)
        elif name == "cuatro2":
            x, y = L(-0.2), -0.6
            pon(jc, f0, x, y, -0.55, "wow")
            jc.look(f0, yaw=-0.2, pitch=-0.35, dur=1)
            jc.face(T(0.75), "grin")
            cu(jc, f0, f1, x, y, -0.55, d=2.2, side=0.1, push=0.35, lens=28, baja=0.2)
        elif name in ("abuelo", "abuelo2"):                           # el abuelo también se esconde
            pon(ab, f0, CX + 0.8, HY - 0.06, -0.15, "grin")
            brazo(ab, 1, f0, (-1.2, 0, 0.3))
            pon(hi, f0, CX + 0.95, HY - 0.16, -0.2, "grin")
            brazo(hi, 1, f0, (-1.1, 0, 0.3))
            mece(cd, f0, f1, 0.02)
            if name == "abuelo":
                pl(f0, f1, (CX + 1.3, -0.3, 1.4), (CX + 0.9, 2.9, 1.15), (CX + 1.28, 0.1, 1.35), (CX + 0.9, 2.9, 1.15), lens=29)
            else:
                ab.face(T(0.35), "happy")
                cu(ab, f0, f1, CX + 0.8, HY - 0.06, -0.15, d=1.8, side=0.05, push=0.25, lens=30, baja=0.12)
        elif name == "sonrie":
            x, y = L(-0.2), -0.6
            pon(jc, f0, x, y, -0.45, "smile")
            jc.look(f0, yaw=-0.35, pitch=-0.1, dur=1)
            jc.face(T(0.8), "grin")
            mece(cd, f0, f1, 0.015)
            cu(jc, f0, f1, x, y, -0.45, d=2.4, side=0.0, push=0.45, lens=28, baja=0.18)
        elif name == "refri":                                          # hace como que no los ve
            x, y = L(0.3), -0.4
            pon(jc, f0, x, y, 0.5, "grin")
            pose(jc, f0, "jarras")
            jc.look(f0, yaw=0.6, pitch=0.1, dur=3)
            mece(cd, f0, f1, 0.03, 5)
            pl(f0, f1, (L(0.9), -2.9, 1.05), (L(-1.0), 1.5, 0.7), (L(0.7), -2.6, 1.0), (L(-1.1), 1.5, 0.7), lens=24)
        elif name == "fin":                                           # el mismo chiste de papá: el refrigerador
            x = COC - 2.4
            pon(jc, f0, x - 0.05, 1.35, PI, "grin")
            brazo(jc, 0, f0, (-1.5, 0, 0.2))
            nevera(f0, f1)
            pl(f0, f1, (COC - 3.35, 2.25, 1.75), (x - 0.05, 1.35, 1.6), (COC - 3.25, 2.05, 1.7), (x - 0.05, 1.35, 1.6), lens=26)
        else:
            raise ValueError("plano sin escena: " + name)

    quien = {"p1": pa, "p2": pa, "p3": pa, "a1": ab, "j1": jc, "j2": jc}
    d.cierra(END, quien, tl["lines"], ("sal_luz", "coc_luz"), (hoja, ca, cd, bis))
    return END
