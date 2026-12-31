"""LA SEMILLA. Patio (0) y cuarto (120). Pista: desde el primer plano, el abuelo del fondo tiene una hoja asomada en el sombrero y el hermano guarda sus semillas en un frasco."""
import json, math, os, random
import bpy
import isla_casa as K
from isla_casa import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
CU = K.CUA
PIEL = "#8d5a3b"
R2.OUTFITS["hermano"] = dict(R2.OUTFITS["martin"], skin=PIEL, shirt=("hoodie", "#ffb01f", "#ffffff", "#2f6fdc"), sleeve=("cuff", "#ffb01f"), pants=("jeans", "#33507f"), shoe="#ffffff", hair=("swoop", "#17100c"))
R2.OUTFITS["abuelo"] = dict(R2.OUTFITS["efrain"], skin=PIEL)


def media_luna(name, r, th, m, parent, loc=(0, 0, 0), n=26):
    """Media rodaja plana, cara a -Y, con el lado recto arriba."""
    vs, fs = [], []
    for y in (-th / 2, th / 2):
        for k in range(n + 1):
            a = PI + PI * k / n
            vs.append((r * math.cos(a), y, r * math.sin(a)))
    N = n + 1
    fs.append(tuple(range(N)))
    fs.append(tuple(range(2 * N - 1, N - 1, -1)))
    for k in range(n):
        fs.append((k, k + N, k + N + 1, k + 1))
    fs.append((0, n, n + N, N))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    o = link(bpy.data.objects.new(name, me))
    o.data.materials.append(m if not isinstance(m, str) else P(m, 0.45))
    o.parent, o.location = parent, loc
    return o


def rodaja(name, s=1.0):
    g = empty(name, FAR)
    g["s0"] = s
    media_luna("ro_v", 0.34, 0.12, P("#2f9e3f", 0.4), g)
    media_luna("ro_b", 0.31, 0.13, P("#eaffd8", 0.5), g)
    media_luna("ro_r", 0.285, 0.14, P("#ff4a5a", 0.35), g)
    for x, z in ((-0.17, -0.06), (-0.06, -0.09), (0.06, -0.06), (0.17, -0.08), (0.0, -0.19), (-0.11, -0.17), (0.11, -0.17)):
        sphere("ro_s", 0.02, (x, -0.072, z), P("#1b1210", 0.3), g, scale=(0.7, 0.4, 1.2), seg=10)
    return g


def sandia(name, s=1.0):
    g = empty(name, FAR)
    g["s0"] = s
    sphere("sa", 0.34, (0, 0, 0), P("#43b649", 0.35), g, scale=(1.2, 1, 1), seg=36)
    for k in range(5):
        t = torus("sa_r", 0.338, 0.026, (0, 0, 0), "#1f7a35", g, rot=(0, 0, 0), major=40, minor=8)
        t.rotation_euler = (k * PI / 5, 0, 0)
        t.scale = (1.2, 1, 1)
    cyl("sa_t", 0.02, 0.1, (0.42, 0, 0.03), "#6b8f3a", g, rot=(0, PI / 2, 0), verts=10)
    return g


def rama(name, lado, parent, s=1.0):
    """Rama con hojas que sale hacia un lado."""
    g = empty(name, (0, 0, 0), parent)
    mad = LK.bark()
    cyl("ra_t", 0.035 * s, 0.46 * s, (0.2 * lado * s, 0, 0.09 * s), mad, g, rot=(0, (PI / 2 - 0.45) * lado, 0), verts=12)
    cyl("ra_t2", 0.02 * s, 0.24 * s, (0.3 * lado * s, 0, 0.24 * s), mad, g, rot=(0, 0.25 * lado, 0), verts=10)
    for x, z, a in ((0.42, 0.2, 0.7), (0.3, 0.38, 0.1), (0.24, 0.02, 1.5), (0.5, 0.3, 1.0), (0.18, 0.24, -0.4), (0.4, 0.06, 1.4)):
        sphere("ra_h", 0.1 * s, (x * lado * s, -0.03, z * s), P("#49c24f", 0.55), g, scale=(0.55, 0.25, 1.15), seg=16).rotation_euler = (0, a * lado, 0)
    return g


def arbolito(name, s=1.0, frutas=True):
    """Árbol de sandías que brota de una cabeza (origen en la base del tronco)."""
    g = empty(name, FAR)
    g["s0"] = s
    cyl("ar_t", 0.07, 0.55, (0, 0, 0.26), LK.bark(), g, verts=14)
    rr = random.Random(7)
    for k in range(13):
        a, r = k * 2.4, 0.09 + 0.026 * k
        sphere("ar_h", rr.uniform(0.19, 0.25), (r * math.cos(a), r * math.sin(a) * 0.8, 0.72 + rr.uniform(-0.12, 0.26)), P(("#49c24f", "#3aa945", "#5fd265")[k % 3], 0.7), g, seg=18)
    if frutas:
        for x, z in ((-0.36, 0.5), (0.34, 0.46), (0.08, 0.52)):
            q = sandia(name + "_f", 0.36)
            q.parent, q.location, q.scale = g, (x, -0.3, z), (0.36,) * 3
            cyl("ar_c", 0.01, 0.14, (x, -0.3, z + 0.17), "#6b8f3a", g, verts=8)
    return g


def pajaro(name):
    g = empty(name, FAR)
    g["s0"] = 1.0
    az = P("#3aa0ff", 0.45)
    sphere("pj_c", 0.13, (0, 0, 0), az, g, scale=(1, 1.05, 1.05), seg=24)
    sphere("pj_b", 0.095, (0, -0.06, -0.03), P("#fff1c9", 0.5), g, scale=(0.9, 0.8, 0.95), seg=20)
    for q in (-1, 1):
        sphere("pj_o", 0.036, (0.05 * q, -0.115, 0.05), "#ffffff", g, seg=16)
        sphere("pj_p", 0.02, (0.048 * q, -0.145, 0.05), "#15161d", g, seg=12)
        sphere("pj_a", 0.09, (0.125 * q, 0.02, -0.01), P("#1f78d6", 0.45), g, scale=(0.3, 0.9, 0.75), seg=16)
    bpy.ops.mesh.primitive_cone_add(radius1=0.035, radius2=0.0, depth=0.09, vertices=14, rotation=(PI / 2, 0, 0))
    o = bpy.context.object
    o.parent, o.location = g, (0, -0.165, 0.01)
    o.data.materials.append(P("#ff9a1f", 0.4))
    for k in range(3):
        box("pj_k", (0.02, 0.02, 0.08), (0.02 * (k - 1), 0.02, 0.15), az, g, rot=(0, 0.35 * (k - 1), 0), bevel=0.006)
    for k in range(9):                                                 # el nido
        torus("pj_n", 0.15 + 0.012 * (k % 3), 0.018, (0, 0, -0.13 + 0.012 * k), ("#a9783f", "#c79655")[k % 2], g, rot=(0.1 * math.sin(k), 0.1 * math.cos(k), 0), major=18, minor=6)
    return g


def paraguas(name, c1="#e8322e", c2="#ffffff"):
    g = empty(name, FAR)
    g["s0"] = 1.0
    n = 8
    for k in range(n):
        a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n
        vs, fs = [(0, 0, 0.34)], []
        N = 6
        for q in range(1, N + 1):
            t = q / N
            for w in range(4):
                a = a0 + (a1 - a0) * w / 3
                r = 0.82 * math.sin(t * 1.25) / math.sin(1.25)
                vs.append((r * math.cos(a), r * math.sin(a), 0.34 * math.cos(t * 1.45) + 0.02))
        for w in range(3):
            fs.append((0, 1 + w, 2 + w))
        for q in range(N - 1):
            for w in range(3):
                i = 1 + q * 4 + w
                fs.append((i, i + 4, i + 5, i + 1))
        me = bpy.data.meshes.new("pg")
        me.from_pydata(vs, [], fs)
        me.update()
        o = link(bpy.data.objects.new("pg_g", me))
        o.data.materials.append(P(c1 if k % 2 else c2, 0.5))
        o.modifiers.new("s", "SOLIDIFY").thickness = 0.015
        o.parent = g
    cyl("pg_p", 0.018, 1.15, (0, 0, -0.2), C.metal("#dfe4ea", 0.25), g, verts=12)
    torus("pg_m", 0.06, 0.018, (0.06, 0, -0.78), "#7e4c27", g, rot=(PI / 2, 0, 0))
    sphere("pg_b", 0.03, (0, 0, 0.38), P("#ffd23f", 0.3), g, seg=12)
    return g


def silla(name, c="#b27440"):
    g = empty(name, FAR)
    g["s0"] = 1.0
    m = LK.wood("#c98645", "#9c5f2b", 2.0)
    box("si_a", (0.95, 0.85, 0.09), (0, 0, 0.5), m, g, bevel=0.03)
    for q in (-1, 1):
        for w in (-1, 1):
            box("si_p", (0.09, 0.09, 0.5), (0.4 * q, 0.35 * w, 0.25), m, g, bevel=0.015)
        box("si_r", (0.09, 0.08, 1.0), (0.42 * q, 0.42, 1.0), m, g, bevel=0.02)
        box("si_b", (0.1, 0.8, 0.07), (0.5 * q, 0.0, 0.86), m, g, bevel=0.02)
    for k in range(3):
        box("si_t", (0.8, 0.05, 0.16), (0, 0.42, 0.78 + 0.28 * k), m, g, bevel=0.02)
    return g


def build(talk):
    reset()
    J = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    SH = [(F(a), F(b), n) for a, b, n in J["shots"]]
    END = F(J["duration"])
    LK.Sky(zenith="#1f86f5", horizon="#c9efff")
    LK.post(bloom=0.3)
    cam = camara()
    K.set_patio()
    cu = K.set_cuarto()
    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    hn = R2.make("hermano", FAR, scale=0.8, name="HerN")
    he = R2.make("hermano", FAR, scale=1.0, name="Her")
    ma = R2.make("maestra", FAR, scale=1.05, name="Mama")
    ab = R2.make("abuelo", FAR, scale=1.0, name="Abuelo")
    avs = (jc, jn, hn, he, ma, ab)

    # mesa del patio con mantel
    mesa = empty("mesa_p", FAR)
    mesa["s0"] = 1.0
    box("me_t", (1.9, 1.0, 0.07), (0, 0, 0.72), "#ffffff", mesa, bevel=0.02)
    box("me_m", (1.94, 1.04, 0.05), (0, 0, 0.75), LK.checker("#ff5a5a", "#fff6ee", 7.0, 0.8), mesa, bevel=0.015)
    for q in (-1, 1):
        for w in (-1, 1):
            box("me_p", (0.09, 0.09, 0.7), (0.85 * q, 0.42 * w, 0.35), LK.wood("#c98645", "#9c5f2b", 2.0), mesa)
    sm = sandia("sandia_m", 1.0)
    sm2, sm3 = sandia("sandia_2", 0.8), sandia("sandia_3", 0.7)
    r1, r2 = rodaja("rodaja1"), rodaja("rodaja2")
    # el frasco de semillas del hermano
    fr = empty("frasco", FAR)
    fr["s0"] = 1.0
    cyl("fr_v", 0.15, 0.34, (0, 0, 0.17), P("#d8f3ff", 0.08), fr, verts=28, smooth=True)
    rr = random.Random(3)
    for k in range(60):
        a = rr.uniform(0, 2 * PI)
        sphere("fr_s", 0.022, (0.148 * math.cos(a), 0.148 * math.sin(a), rr.uniform(0.02, 0.2)), "#1b1210", fr, scale=(0.8, 0.8, 1.2), seg=8)
    cyl("fr_t", 0.16, 0.06, (0, 0, 0.36), P("#e8322e", 0.35), fr, verts=28)
    box("fr_e", (0.24, 0.012, 0.09), (0, -0.155, 0.26), "#ffffff", fr, bevel=0.01)
    C.text("fr_x", "PELIGRO", (0, -0.165, 0.258), 0.052, "#e8322e", fr, depth=0.002)
    # vaso y jarra de agua
    va = empty("vaso", FAR)
    va["s0"] = 1.0
    cyl("va_v", 0.11, 0.3, (0, 0, 0.15), P("#e6f7ff", 0.05), va, verts=26, smooth=True)
    cyl("va_a", 0.112, 0.2, (0, 0, 0.11), P("#4fbdf5", 0.08), va, verts=26, smooth=True)
    gotas = []
    for k in range(14):
        o = sphere(f"gota{k}", 0.045, FAR, P("#4fbdf5", 0.06), None, scale=(0.9, 0.9, 1.25), seg=12)
        o["s0"] = 1.0
        gotas.append(o)
    pg = paraguas("paraguas")
    pa = pajaro("pajaro")
    gra = empty("gratis", FAR)
    gra["s0"] = 1.0
    box("gr_p", (0.03, 0.03, 0.34), (0, 0.012, -0.2), LK.wood(), gra)
    box("gr_t", (0.52, 0.03, 0.2), (0, 0, 0), "#ffffff", gra, bevel=0.012)
    C.text("gr_x", "GRATIS", (0, -0.02, 0), 0.12, "#e8322e", gra, depth=0.004)
    ar = arbolito("arbol_b", 1.0)
    ra = empty("ramas", FAR)
    ra["s0"] = 1.0
    rama("rI", -1, ra, 1.15).location = (-0.3, 0, 0)
    rama("rD", 1, ra, 1.15).location = (0.3, 0, 0)
    # semilla que baja a la panza y brote
    sem = empty("semilla", FAR)
    sem["s0"] = 1.0
    sphere("se", 0.1, (0, 0, 0), P("#1b1210", 0.25), sem, scale=(0.7, 0.35, 1.1), seg=20)
    torus("se_h", 0.17, 0.016, (0, 0, 0), "#ffe14d", sem, rot=(PI / 2, 0, 0))
    bro = empty("brote", FAR)
    bro["s0"] = 1.0
    cyl("br_t", 0.018, 0.2, (0, 0, 0.1), "#49c24f", bro, verts=10)
    for q in (-1, 1):
        sphere("br_h", 0.1, (0.08 * q, 0, 0.22), P("#49c24f", 0.5), bro, scale=(1, 0.3, 0.5), seg=16).rotation_euler = (0, -0.5 * q, 0)
    te = empty("testa", FAR)                                           # el testamento
    te["s0"] = 1.0
    box("te_p", (0.62, 0.015, 0.74), (0, 0, 0), "#fffdf2", te, bevel=0.006)
    C.text("te_1", "TESTAMENTO", (0, -0.012, 0.27), 0.078, "#1b1530", te, depth=0.003)
    for k in range(3):
        box("te_l", (0.46, 0.006, 0.02), (0, -0.01, 0.13 - 0.07 * k), "#9aa3b5", te)
    media_luna("te_r", 0.15, 0.01, P("#2f9e3f", 0.5), te, (0, -0.012, -0.12))
    media_luna("te_r2", 0.12, 0.014, P("#ff4a5a", 0.5), te, (0, -0.014, -0.12))
    si = silla("silla")
    som = empty("sombrero", FAR)
    som["s0"] = 1.0
    paja = P("#f1cf7a", 0.85)
    cyl("so_a", 0.52, 0.035, (0, 0, 0), paja, som, verts=40, smooth=True)
    cyl("so_c", 0.31, 0.26, (0, 0, 0.13), paja, som, verts=36, smooth=True)
    cyl("so_b", 0.317, 0.07, (0, 0, 0.05), P("#e8322e", 0.6), som, verts=36, smooth=True)
    hoj = empty("so_h", (0.2, -0.12, 0.3), som)
    for q in (-1, 1):
        sphere("so_h1", 0.1, (0.07 * q, 0, 0.05), P("#49c24f", 0.5), hoj, scale=(1, 0.35, 0.5), seg=16).rotation_euler = (0, -0.6 * q, 0)
    cin = empty("cinta", FAR)                                          # cinta de «no pasar» alrededor de la sandía
    cin["s0"] = 1.0
    for q in (-1, 1):
        cyl("ci_p", 0.03, 0.9, (0.75 * q, 0, 0.45), P("#ff7b1c", 0.4), cin, verts=14)
    for k in range(10):
        box("ci_c", (0.15, 0.02, 0.12), (-0.675 + 0.15 * k, -0.02, 0.72), P("#ffd23f" if k % 2 else "#1b1530", 0.4), cin)
    sud = []
    for k in range(3):
        o = sphere(f"sud{k}", 0.05, FAR, P("#8fdcff", 0.06), None, scale=(0.8, 0.8, 1.3), seg=12)
        o["s0"] = 1.0
        sud.append(o)
    pens = empty("pensar", FAR)                                        # burbuja de imaginación
    pens["s0"] = 1.0

    props = [mesa, sm, sm2, sm3, r1, r2, fr, va, pg, pa, gra, ar, ra, sem, bro, te, si, som, cin, pens] + gotas + sud + [cu["des"], cu["deb"], cu["blo"]]
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl = d.pon, d.con, d.brazo, d.pose, d.pl
    XM, YM = 0.95, 0.75                                                # mesa

    def pop(o, f0, f, s=None, t=8):
        s = s or o.get("s0", 1.0)
        key(o, "scale", f0, (0, 0, 0), interp="CONSTANT")
        for df, v in ((0, 0.2), (t // 2 + 1, 1.18), (t, 0.94), (t + 3, 1.0)):
            key(o, "scale", f + df, (v * s,) * 3, interp="LINEAR")

    def corre(a, f0, f1, p, q):
        a.move(f0, f1, p, q, gait="run")

    def viejo(f, x, y, yaw=0.0, cara="sleep", gorro=True):
        """El abuelo en su silla."""
        con(si, f, (x, y, 0))
        key(si, "rotation_euler", f, (0, 0, yaw), interp="CONSTANT")
        d.sienta(ab, f, x, y - 0.02, yaw, 0.52, cara)
        z = d.z_sentado(ab, 0.52) + d.HZ[ab]
        if gorro:
            con(som, f, (x, y - 0.02, z + 0.24))
        return z

    def mesa_puesta(f, x=XM, y=YM, frasco=True, sand=True):
        con(mesa, f, (x, y, 0))
        if sand:
            con(sm, f, (x + 0.4, y + 0.1, 1.08))
        if frasco:
            con(fr, f, (x - 0.42, y - 0.18, 0.775))

    def come(a, f0, f1, k, i=1, r=r1, dx=0.18):
        """Rodaja en la mano, a la altura del pecho."""

    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        N = f1 - f0
        zn = d.HZ[jn]
        if name == "uno":                                              # se tragó la semilla
            mesa_puesta(f0)
            viejo(f0, -1.5, 2.9, 0.2)
            pon(jn, f0, -0.35, -0.35, 0.15, "wow")
            jn.look(f0, yaw=0.35, pitch=-0.15, dur=1)
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-1.35, 0, 0.35 * w))
            con(r1, f0, (-0.3, -0.95, 0.86))
            key(r1, "rotation_euler", f0, (0, 0.08, 0.1), interp="CONSTANT")
            pon(hn, f0, 0.72, -0.2, -0.45, "panico")
            hn.look(f0, yaw=-0.3, pitch=0.12, dur=1)
            brazo(hn, 0, f0, (-1.0, 0, 0.2))
            brazo(hn, 0, f0 + 1, (-1.5, 0, 0.5), dur=6)
            brazo(hn, 1, f0, (-2.7, 0, 0.35))
            for q in range(f0 + 6, f1, 5):
                key(hn.root, "location", q, (0.72, -0.2, 0.09 if ((q - f0) // 5) % 2 else 0.0), interp="BEZIER")
            jn.face(T(0.9), "worried")
            pl(f0, f1, (0.1, -4.1, 1.5), (0.12, 0.2, 1.22), (0.12, -3.4, 1.45), (0.14, 0.2, 1.2), lens=28)
        elif name == "juro":
            mesa_puesta(f0)
            pon(jn, f0, -0.3, -0.3, 0.55, "worried")
            jn.look(f0, yaw=0.25, pitch=-0.25, dur=1)
            pon(hn, f0, 0.55, -0.3, -0.5, "determined")
            brazo(hn, 1, f0, (-2.6, 0, 0.1))
            brazo(hn, 0, f0, (-0.55, 0, 0.15))
            hn.look(f0, yaw=-0.25, pitch=0.2, dur=1)
            pl(f0, f1, (0.35, -3.0, 1.6), (0.25, 0, 1.3), (0.42, -2.6, 1.6), (0.32, 0, 1.32), lens=28)
        elif name == "arbol":                                          # el árbol le brota de la cabeza
            pon(jn, f0, 0, -0.3, 0.0, "wow")
            jn.look(f0, pitch=0.3, dur=1)
            con(sem, f0, (0, -0.72, 0.62))
            for k in range(3):
                key(sem, "scale", f0 + 5 * k, ((1.0, 1.35, 1.0)[k],) * 3, interp="BEZIER")
            g = T(0.45)
            key(sem, "scale", g, (0, 0, 0), interp="CONSTANT")
            con(ar, f0, (0, -0.28, zn + 0.22))
            pop(ar, f0, g, 1.15, 12)
            jn.look(g, pitch=-0.45, dur=5)
            jn.face(g, "panico")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-0.5, 0, 0.5 * w))
                brazo(jn, i, g, (-2.5, 0, 0.45 * w), dur=6)
            pl(f0, f1, (0.05, -3.4, 1.35), (0, 0, 1.15), (0.0, -4.1, 1.75), (0, 0, 1.62), lens=27)
        elif name == "creiste":
            pon(jn, f0, 0, -0.3, 0.0, "worried")
            con(bro, f0, (0.02, -0.28, zn + 0.2))
            pop(bro, f0, T(0.35), 1.0, 8)
            jn.look(T(0.4), pitch=-0.4, dur=5)
            jn.look(T(0.85), pitch=0.0, dur=5)
            jn.face(T(0.85), "sad")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-0.95, 0, 0.85 * w))
            pl(f0, f1, (0.15, -2.5, zn + 0.12), (0, 0, zn - 0.08), (0.05, -2.05, zn + 0.12), (0, 0, zn - 0.02), lens=29)
        elif name == "agua":                                           # mamá le ofrece agua
            pon(ma, f0, 0.95, 0.2, -0.55, "happy")
            brazo(ma, 0, f0, (-1.2, 0, 0.25))
            ma.look(f0, yaw=-0.25, pitch=0.3, dur=1)
            con(va, f0, (0.2, -0.62, 0.95))
            key(va, "location", f0, (0.45, -0.5, 0.95), interp="BEZIER")
            key(va, "location", T(0.35), (0.12, -0.72, 0.98), interp="BEZIER")
            pon(jn, f0, -0.45, -0.4, 0.4, "panico")
            jn.look(f0, yaw=-0.7, dur=1)
            brazo(jn, 1, f0, (-1.5, 0, -0.1))
            for k, q in enumerate(range(f0 + 3, f1, 4)):
                key(jn.neck, "rotation_euler", q, (0, 0, 0.45 if k % 2 else -0.45), interp="BEZIER")
            pl(f0, f1, (0.15, -3.9, 1.5), (0.2, 0, 1.22), (0.1, -3.4, 1.45), (0.15, 0, 1.2), lens=27)
        elif name == "regarlo":                                        # el agua sale volando
            pon(jn, f0, 0, -0.3, 0.0, "shout")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-1.6, 0, 0.9 * w))
                brazo(jn, i, f0 + 2, (-1.5, 0.9 * w, -0.2 * w), dur=5)
            rr = random.Random(8)
            for o in gotas:
                vx, vz = rr.uniform(-1.6, 1.6), rr.uniform(1.0, 2.6)
                key(o, "scale", f0, (1, 1, 1), interp="CONSTANT")
                for q in range(0, N, 3):
                    t = q / 30
                    key(o, "location", f0 + q, (vx * t, -0.9 - 0.5 * t, max(0.03, 0.9 + vz * t - 4.2 * t * t)), interp="LINEAR")
            con(va, f0, (0.0, -0.95, 0.95))
            key(va, "location", f0, (0.0, -0.95, 0.95), interp="LINEAR")
            key(va, "location", f1 - 1, (1.5, -0.6, 1.3), interp="LINEAR")
            key(va, "rotation_euler", f0, (0, 0.4, 0), interp="LINEAR")
            key(va, "rotation_euler", f1 - 1, (0, 5.0, 0), interp="LINEAR")
            pl(f0, f1, (0.1, -3.3, 1.25), (0, 0, 1.05), (0.05, -3.0, 1.25), (0, 0, 1.05), lens=27)
        elif name == "sol":                                            # corre con el paraguas
            x0, x1 = -1.5, 0.75
            corre(jn, f0, f1, (x0, -0.6, 0), (x1, -0.6, 0))
            jn.face(f0, "panico")
            brazo(jn, 1, f0, (-2.9, 0, 0.1))
            con(pg, f0, (x0 + 0.1, -0.7, 1.72))
            key(pg, "location", f0, (x0 + 0.1, -0.72, 1.72), interp="LINEAR")
            key(pg, "location", f1 - 1, (x1 + 0.1, -0.72, 1.72), interp="LINEAR")
            viejo(f0, 1.9, 2.6, -0.25)
            pl(f0, f1, (-0.4, -4.4, 1.5), (-0.4, 0, 1.3), (0.2, -4.2, 1.5), (0.2, 0, 1.3), lens=26)
        elif name == "crezca":                                         # escondido debajo de la mesa
            con(mesa, f0, (0, -0.2, 0))
            key(mesa, "scale", f0, (1.35, 1.35, 1.7), interp="CONSTANT")
            con(sm, f0, (0.75, -0.1, 1.66))
            pon(jn, f0, 0, -0.25, 0.0, "worried", z=-0.42)
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-0.9, 0, 0.8 * w))
            for a in (jn,):
                a.look(f0, yaw=-0.5, dur=1)
                a.look(T(0.4), yaw=0.5, dur=6)
            pl(f0, f1, (0.1, -3.5, 1.05), (0, 0, 0.92), (0.05, -2.9, 1.0), (0, 0, 0.86), lens=28)
        elif name in ("ramas", "pajaro"):
            pon(jn, f0, 0, -0.3, 0.0, "worried")
            con(ra, f0, (0, -0.28, zn - 0.02))
            con(bro, f0, (0.0, -0.28, zn + 0.2))
            if name == "ramas":
                pop(ra, f0, T(0.3), 1.0, 10)
                pop(bro, f0, T(0.75), 1.3, 8)
                jn.look(T(0.4), yaw=-0.4, dur=4)
                jn.look(T(0.85), yaw=0.4, dur=4)
                jn.face(T(0.45), "panico")
                for i, w in ((0, 1), (1, -1)):
                    brazo(jn, i, T(0.4), (-2.3, 0.5 * w, 0.2 * w), dur=6)
                pl(f0, f1, (0.1, -3.1, zn + 0.1), (0, 0, zn - 0.02), (0.05, -2.6, zn + 0.12), (0, 0, zn + 0.04), lens=28)
            else:
                key(bro, "scale", f0, (0, 0, 0), interp="CONSTANT")
                key(pa, "scale", f0, (1.35,) * 3, interp="CONSTANT")
                key(pa, "location", f0, (1.3, -0.4, zn + 1.1), interp="BEZIER")
                key(pa, "location", T(0.4), (0.0, -0.3, zn + 0.42), interp="BEZIER")
                for k, q in enumerate(range(T(0.5), f1, 6)):
                    key(pa, "rotation_euler", q, (0, 0.14 * (1 if k % 2 else -1), 0.2 * (1 if k % 2 else -1)), interp="BEZIER")
                con(gra, f0, (0.62, -0.5, zn + 0.62))
                pop(gra, f0, T(0.6), 1.15, 8)
                jn.face(f0, "wow")
                jn.look(f0, pitch=-0.4, dur=1)
                jn.look(T(0.7), pitch=0.0, dur=5)
                jn.face(T(0.75), "sad")
                pl(f0, f1, (0.2, -3.3, zn + 0.2), (0.12, 0, zn + 0.1), (0.15, -2.9, zn + 0.2), (0.12, 0, zn + 0.12), lens=28)
        elif name == "testamento":                                     # solemne, en su cama
            bx, by = CU - 2.1, 0.62
            d.sienta(jn, f0, bx, by, 0.25, 0.66, "sad")
            jn.look(f0, yaw=0.4, pitch=-0.2, dur=1)
            jn.look(T(1.1), yaw=0.2, pitch=0.3, dur=8)
            pon(ma, f0, bx + 1.45, 0.35, -0.6, "worried")
            ma.look(f0, yaw=-0.3, pitch=0.25, dur=1)
            ma.face(T(1.3), "wow")
            con(te, f0, (bx + 0.48, by - 0.9, 0.98))
            key(te, "rotation_euler", f0, (-0.1, 0.06, 0.12), interp="CONSTANT")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-1.25, 0, 0.1 * w - 0.25))
            con(sm, f0, (bx - 0.75, by + 0.5, 0.98))
            con(sm2, f0, (bx + 0.62, by + 0.75, 0.95))
            pl(f0, f1, (bx + 0.6, -3.5, 1.6), (bx + 0.6, 0.6, 1.2), (bx + 0.45, -2.7, 1.5), (bx + 0.45, 0.6, 1.18), lens=28)
        elif name in ("veinte", "reclamas", "tres", "mentira", "comoque", "quien", "elabuelo"):
            jx, hx, y = -0.62, 0.62, -0.25
            mesa_puesta(f0, 1.9, 1.3)
            pon(jc, f0, jx, y, 0.45, "smile")
            pon(he, f0, hx, y, -0.4, "smile")
            jc.look(f0, yaw=0.3, pitch=-0.05, dur=1)
            he.look(f0, yaw=-0.3, pitch=0.1, dur=1)
            if name == "veinte":
                viejo(f0, -2.0, 2.6, 0.25)
                jc.move(f0, T(1.0), (-1.9, 0.0, 0), (jx, y, 0), gait="walk")
                he.move(f0, T(1.0), (1.8, 0.0, 0), (hx, y, 0), gait="walk")
                pon(jc, T(1.0), jx, y, 0.45, "smile")
                pon(he, T(1.0), hx, y, -0.4, "happy")
                pl(f0, f1, (0.0, -5.0, 1.7), (0, 0.2, 1.4), (0.0, -4.2, 1.65), (0, 0.2, 1.38), lens=26)
            elif name == "reclamas":
                con(r1, f0, (jx + 0.35, y - 0.72, 1.12))
                brazo(jc, 1, f0, (-1.5, 0, -0.1))
                brazo(jc, 0, f0, (-1.4, 0, 0.45))
                jc.face(f0, "determined")
                he.face(T(0.4), "worried")
                pl(f0, f1, (0.1, -3.5, 1.6), (0, 0, 1.4), (0.0, -3.0, 1.6), (-0.05, 0, 1.4), lens=27)
            elif name == "tres":
                jc.face(f0, "shout")
                z = d.HZ[jc]
                brazo(jc, 1, f0, (-2.4, 0, 0.25))
                for k, q in enumerate(range(f0, f1, 6)):
                    key(jc.shoulders[1], "rotation_euler", q, (-2.4 + (0.35 if k % 2 else 0), 0, 0.25), interp="BEZIER")
                pl(f0, f1, (jx + 0.5, y - 2.5, z), (jx + 0.12, y, z - 0.22), (jx + 0.42, y - 2.1, z), (jx + 0.1, y, z - 0.2), lens=28)
            elif name == "mentira":
                jc.face(f0, "angry")
                brazo(jc, 1, f0, (-1.5, 0, -0.45))
                he.face(f0, "worried")
                he.face(T(0.5), "wow")
                pl(f0, f1, (0.05, -3.1, 1.6), (0.05, 0, 1.42), (0.2, -2.8, 1.62), (0.2, 0, 1.45), lens=27)
            elif name == "comoque":                                    # la cara del que también lo creía
                z = d.HZ[he]
                he.face(f0, "neutral")
                he.face(T(0.25), "wow")
                he.look(T(0.9), yaw=0.0, pitch=0.0, dur=8)
                he.face(T(1.1), "panico")
                for k, o in enumerate(sud):
                    key(o, "scale", f0, (0, 0, 0), interp="CONSTANT")
                    q = T(0.7 + 0.22 * k)
                    key(o, "scale", q, (1.1,) * 3, interp="CONSTANT")
                    sx = hx + (0.36 if k % 2 else -0.36)
                    key(o, "location", q, (sx, y - 0.34, z + 0.22), interp="LINEAR")
                    key(o, "location", f1 - 1, (sx + (0.05 if k % 2 else -0.05), y - 0.36, z - 0.2), interp="LINEAR")
                pl(f0, f1, (hx - 0.4, y - 2.9, z), (hx, y, z - 0.18), (hx - 0.1, y - 1.95, z + 0.02), (hx, y, z - 0.05), lens=29)
            elif name == "quien":
                jc.face(f0, "worried")
                brazo(jc, 1, T(0.2), (-1.3, 0, -0.25), dur=6)
                he.face(f0, "sheepish")
                he.look(f0, yaw=0.3, pitch=0.35, dur=1)
                pl(f0, f1, (0.0, -3.4, 1.6), (0, 0, 1.42), (-0.1, -3.0, 1.6), (-0.1, 0, 1.42), lens=27)
            else:                                                      # señala atrás, sin mirar
                z = d.HZ[he]
                he.face(f0, "sheepish")
                he.look(f0, yaw=-0.2, pitch=0.3, dur=1)
                brazo(he, 1, T(0.2), (-1.5, 0, 0.9), dur=7)
                jc.look(T(0.6), yaw=0.9, dur=6)
                jc.face(T(0.7), "wow")
                pl(f0, f1, (0.45, -3.7, 1.65), (0.4, 0, 1.42), (0.45, -3.3, 1.65), (0.4, 0, 1.42), lens=27)
        elif name in ("el", "sinprobar"):                              # veinte años de precauciones
            if name == "el":
                mesa_puesta(f0, 0.75, 0.55, sand=False)
                pon(he, f0, -0.35, -0.1, 0.25, "worried")
                con(pg, f0, (-0.02, -0.25, 2.62))
                brazo(he, 1, f0, (-2.75, 0, 0.1))
                brazo(he, 0, f0, (-1.0, 0, 0.6))
                he.look(f0, yaw=0.5, dur=1)
                he.look(T(0.9), yaw=-0.5, dur=8)
                pl(f0, f1, (0.1, -4.4, 1.85), (0.05, 0, 1.62), (0.2, -3.6, 1.75), (0.15, 0, 1.5), lens=27)
            else:
                con(mesa, f0, (0.95, 0.35, 0))
                con(sm, f0, (0.95, 0.35, 1.1))
                con(cin, f0, (0.95, -0.35, 0))
                pon(he, f0, -0.75, -0.3, 0.8, "panico")
                he.look(f0, yaw=0.3, dur=1)
                for i, w in ((0, 1), (1, -1)):
                    brazo(he, i, f0, (-1.45, 0, 0.15 * w))
                for k, q in enumerate(range(f0, f1, 2)):
                    key(he.root, "rotation_euler", q, 0.03 * (1 if k % 2 else -1), index=1, interp="LINEAR")
                pl(f0, f1, (0.1, -4.0, 1.7), (0.1, 0, 1.3), (0.1, -3.6, 1.65), (0.1, 0, 1.3), lens=27)
        elif name in ("abuelo", "fin"):                                # el abuelo tiene su propio árbol
            x, y = 0.0, 0.2
            z = viejo(f0, x, y, 0.0, "smile", gorro=False)
            con(ar, f0, (x, y, z + 0.22))
            key(ar, "scale", f0, (1.35,) * 3, interp="CONSTANT")
            key(pa, "scale", f0, (1.4,) * 3, interp="CONSTANT")
            key(pa, "location", f0, (x + 0.5, y - 0.25, z + 1.5), interp="CONSTANT")
            for k, q in enumerate(range(f0, f1, 6)):
                key(pa, "rotation_euler", q, (0, 0.14 * (1 if k % 2 else -1), 0.2 * (1 if k % 2 else -1)), interp="BEZIER")
            for i, w in ((0, 1), (1, -1)):
                brazo(ab, i, f0, (-1.15, 0, 0.42 * w))
            con(r2, f0, (x, y - 0.95, z - 0.62))
            if name == "abuelo":
                key(ar, "rotation_euler", f0, (0, -0.05, 0), interp="BEZIER")
                key(ar, "rotation_euler", f1 - 1, (0, 0.05, 0), interp="BEZIER")
                ab.face(T(0.7), "neutral")
                pl(f0, f1, (0.1, -2.9, z + 0.15), (0, 0.2, z + 0.02), (0.15, -4.2, z + 0.55), (0.03, 0.2, z + 0.42), lens=27)
            else:
                ab.face(f0, "happy")
                pon(jc, f0, -1.3, -0.1, 0.5, "panico")
                pon(he, f0, 1.35, 0.0, -0.5, "panico")
                jc.look(f0, yaw=0.4, pitch=-0.4, dur=1)
                he.look(f0, yaw=-0.4, pitch=-0.25, dur=1)
                for a in (jc, he):
                    for i, w in ((0, 1), (1, -1)):
                        brazo(a, i, f0, (-2.75, 0, (0.45 if a is jc else -0.25) * w))
                pl(f0, f1, (0.1, -5.0, 1.95), (0, 0.2, 1.72), (0.05, -4.6, 1.95), (0, 0.2, 1.72), lens=26)
        else:
            raise ValueError("plano sin escena: " + name)

    quien = {"nino": jn, "jc": jc, "mama": ma, "abuelo": ab, "h1": hn, "hermano": he}
    d.cierra(END, quien, tl["lines"], ("cua_luz",))
    return END
