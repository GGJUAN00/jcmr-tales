"""LO ESTABA VIENDO. Sala (180) con papá en el sofá y tele (240). Pista: desde el primer plano hay un hilo rojo del control al dedo del pie de papá."""
import json, math, os, random
import bpy
from mathutils import Vector
import isla_hogar as HO
from isla_hogar import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
PIEL = "#8d5a3b"


def _suelas(av):
    """Suela lisa: la de la textura se veía como una ventana al estar sentado."""
    for hp in av.hips:
        box(av.name + "_suelo", (R2.U * 1.02, R2.U * 1.02, 0.05), (0, 0, -R2.W + 0.022), P("#5a6072", 0.7), hp, bevel=0.01)
        box(av.name + "_suela", (R2.U * 0.86, R2.U * 0.94, 0.05), (0, 0, -R2.W + 0.012), P("#f0e2c4", 0.6), hp, bevel=0.02)
        for k in range(4):
            box(av.name + "_suelr", (R2.U * 0.62, R2.U * 0.09, 0.05), (0, R2.U * (-0.3 + 0.2 * k), -R2.W + 0.008), P("#c98645", 0.6), hp, bevel=0.01)


R2.OUTFITS["papa_jc"] = dict(skin=PIEL, shirt=("polo", "#3f8fd9", "#2f6fb8", "#ffffff"), sleeve=("plain", "#3f8fd9"), short_sleeve=True,
                             pants=("formal", "#5a6072"), shoe="#c98645", sole="#8a5526", hair=("buzz", "#17100c"), extras=[_suelas, lambda av: R2._mustache(av, "#17100c")])
R2.OUTFITS["papa_viejo"] = dict(R2.OUTFITS["papa_jc"], hair=("buzz", "#d8d8d8"), extras=[_suelas, R2._mustache])
R2.OUTFITS["hijo_jc"] = dict(R2.OUTFITS["nico"], skin=PIEL, shirt=("stripes", "#2eae5a", "#ffffff"), sleeve=("stripes", "#2eae5a", "#ffffff"),
                             hair=("curly", "#17100c"), pants=("shorts", "#ff9f1c"))
for k, h in enumerate(("#c98b5a", "#e8b07a", PIEL)):
    R2.OUTFITS[f"musico{k}"] = dict(skin=h, shirt=("jacket", "#e8322e", "#ffffff", "#ffd23f"), sleeve=("cuff", "#e8322e"), pants=("formal", "#ffffff"), shoe="#1e1e1e", sole="#1e1e1e", hair=("buzz", "#2a1a12"))


def control(name):
    """Control remoto grande, tumbado (mira hacia arriba y un poco a la cámara)."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    box("co_c", (0.17, 0.46, 0.07), (0, 0, 0), P("#22252f", 0.35), g, bevel=0.03)
    cyl("co_r", 0.035, 0.03, (-0.035, 0.17, 0.04), C.glow("#ff3b30", 1.4), g, verts=18)
    for k in range(9):
        cyl("co_b", 0.02, 0.025, (-0.045 + 0.045 * (k % 3), 0.08 - 0.055 * (k // 3), 0.04), "#dfe4ea", g, verts=12)
    for q in (-1, 1):
        box("co_f", (0.05, 0.05, 0.02), (0.035 * q, -0.14, 0.04), P("#ffd23f", 0.3), g, bevel=0.008)
    return g


def aspiradora(name):
    g = empty(name, FAR)
    g["s0"] = 1.0
    box("as_b", (0.5, 0.34, 0.14), (0, 0, 0.09), P("#7a4fd0", 0.3), g, bevel=0.05)
    cyl("as_t", 0.13, 0.62, (0, 0.18, 0.55), P("#7a4fd0", 0.3), g, rot=(-0.35, 0, 0), verts=26, smooth=True)
    cyl("as_v", 0.133, 0.26, (0, 0.17, 0.5), P("#c9f1ff", 0.08), g, rot=(-0.35, 0, 0), verts=26, smooth=True)
    cyl("as_p", 0.028, 0.75, (0, 0.38, 1.0), C.metal("#dfe4ea", 0.25), g, rot=(-0.35, 0, 0), verts=14)
    box("as_l", (0.4, 0.02, 0.05), (0, -0.175, 0.1), C.glow("#fff3c4", 2.0), g)
    return g


def cohete(name):
    g = empty(name, FAR)
    g["s0"] = 1.0
    cyl("ch_c", 0.3, 1.1, (0, 0, 0.85), P("#ffffff", 0.3), g, verts=36, smooth=True)
    bpy.ops.mesh.primitive_cone_add(radius1=0.3, radius2=0.0, depth=0.5, vertices=36)
    o = bpy.context.object
    o.parent, o.location = g, (0, 0, 1.65)
    o.data.materials.append(P("#e8322e", 0.35))
    for z in (0.42, 1.36):
        torus("ch_a", 0.3, 0.025, (0, 0, z), "#e8322e", g)
    sphere("ch_v", 0.13, (0, -0.27, 1.05), C.glow("#5cc8ff", 0.8), g, scale=(1, 0.35, 1), seg=24)
    torus("ch_vm", 0.135, 0.025, (0, -0.3, 1.05), "#ffd23f", g, rot=(PI / 2, 0, 0))
    for k in range(4):
        a = k * PI / 2 + PI / 4
        box("ch_f", (0.32, 0.05, 0.42), (0.38 * math.cos(a), 0.38 * math.sin(a), 0.42), P("#e8322e", 0.35), g, rot=(0, 0, a), bevel=0.02)
    fu = empty("ch_fu", (0, 0, 0.3), g)
    fu["s0"] = 1.0
    for r, h, c, e in ((0.22, 0.75, "#ff7b1c", 2.0), (0.13, 0.5, "#ffe14d", 3.0)):
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=0.0, depth=h, vertices=26, rotation=(PI, 0, 0))
        o = bpy.context.object
        o.parent, o.location = fu, (0, -0.02 if r < 0.2 else 0, -h / 2)
        o.data.materials.append(C.glow(c, e))
    return g, fu


def programa(name, w, h, y, parent):
    """Programa de cocina: un chef con su olla. Tapa lo que haya en la pantalla."""
    s = empty(name, (0, y, 0), parent)
    s["s0"] = 1.0
    box("pr_f", (w, 0.012, h), (0, 0, 0), C.glow("#148f8a", 0.5), s)
    box("pr_m", (w, 0.012, h * 0.3), (0, -0.012, -h * 0.35), C.glow("#e0532f", 0.5), s)
    c = empty(name + "_ch", (-w * 0.16, -0.02, h * 0.02), s)
    sphere("pr_c", h * 0.15, (0, 0, 0), C.glow("#b9743f", 0.45), c, scale=(1, 0.06, 1), seg=24)
    box("pr_g", (h * 0.26, 0.012, h * 0.14), (0, -0.004, h * 0.18), C.glow("#ffffff", 0.55), c, bevel=0.004)
    for k in range(3):
        sphere("pr_g2", h * 0.085, (h * 0.1 * (k - 1), -0.006, h * 0.27), C.glow("#ffffff", 0.55), c, scale=(1, 0.06, 1), seg=16)
    for q in (-1, 1):
        sphere("pr_o", h * 0.022, (h * 0.055 * q, -0.012, h * 0.03), "#15161d", c, scale=(1, 0.2, 1.2), seg=12)
        sphere("pr_b", h * 0.05, (h * 0.04 * q, -0.014, -h * 0.045), "#3a2418", c, scale=(1.2, 0.1, 0.45), seg=12)
    box("pr_t", (h * 0.36, 0.01, h * 0.24), (0, 0.004, -h * 0.25), C.glow("#ffffff", 0.5), c, bevel=0.004)
    o = empty(name + "_ol", (w * 0.2, -0.03, -h * 0.13), s)
    box("pr_ol", (h * 0.36, 0.014, h * 0.22), (0, 0, 0), C.glow("#4a5468", 0.5), o, bevel=0.006)
    box("pr_ot", (h * 0.42, 0.016, h * 0.03), (0, -0.002, h * 0.115), C.glow("#aab4c4", 0.8), o, bevel=0.004)
    hu = []
    for k in range(3):
        q = sphere("pr_h", h * 0.045, (h * 0.1 * (k - 1), -0.004, h * 0.2), C.glow("#ffffff", 1.0), o, scale=(1, 0.06, 1), seg=14)
        hu.append(q)
    return s, c, o, hu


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
    A, B = HO.set_tele(antes, despues)
    crt = next(o for o in bpy.data.objects if o.name == "crt")
    prog, chef, olla, vapor = programa("prog", 1.04, 0.82, -0.49, crt)
    prog.location.x = -0.14
    C.area_light("tv_brillo", (SA, -2.6, 0.9), 1.6, 16, "#8fc8ff", rot=(1.35, 0, 0))
    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    pa = R2.make("papa_jc", FAR, scale=1.05, name="Papa")
    pv = R2.make("papa_viejo", FAR, scale=1.03, name="PapaV")
    ma = R2.make("maestra", FAR, scale=1.03, name="Mama")
    hi = R2.make("hijo_jc", FAR, scale=0.62, name="Hijo")
    mu = [R2.make(f"musico{k}", FAR, scale=0.86, name=f"Mus{k}") for k in range(3)]
    avs = (jc, jn, pa, pv, ma, hi, *mu)
    for m in mu:                                                       # gorro alto de banda con pluma
        z = 0.46
        cyl("gb", 0.27, 0.42, (0, 0, z), P("#e8322e", 0.45), m.head, verts=30, smooth=True)
        cyl("gb2", 0.29, 0.05, (0, -0.02, z - 0.19), P("#1b1530", 0.4), m.head, verts=30, smooth=True)
        torus("gb3", 0.272, 0.016, (0, 0, z + 0.2), "#ffd23f", m.head)
        sphere("gb4", 0.07, (0, -0.02, z + 0.36), P("#ffffff", 0.8), m.head, scale=(1, 1, 2.1), seg=16)
    ct, ct2 = control("control"), control("control2")
    asp = aspiradora("aspiradora")
    co, fue = cohete("cohete")
    bom = empty("bombo", FAR)
    bom["s0"] = 1.0
    cyl("bm", 0.36, 0.3, (0, 0, 0), P("#ffffff", 0.4), bom, rot=(PI / 2, 0, 0), verts=36, smooth=True)
    for y in (-0.15, 0.15):
        torus("bm_a", 0.36, 0.03, (0, y, 0), "#ffd23f", bom, rot=(PI / 2, 0, 0))
    box("bm_e", (0.28, 0.01, 0.28), (0, -0.156, 0), P("#e8322e", 0.4), bom, rot=(0, PI / 4, 0))
    tro = empty("trompeta", FAR)
    tro["s0"] = 1.0
    oro = C.metal("#ffcf4a", 0.2)
    cyl("tr", 0.03, 0.5, (0, 0, 0), oro, tro, rot=(PI / 2, 0, 0), verts=14)
    bpy.ops.mesh.primitive_cone_add(radius1=0.15, radius2=0.03, depth=0.2, vertices=26, rotation=(-PI / 2, 0, 0))
    o = bpy.context.object
    o.parent, o.location = tro, (0, -0.32, 0)
    o.data.materials.append(oro)
    for k in range(3):
        cyl("tr_p", 0.016, 0.14, (0, -0.1 + 0.07 * k, 0.07), oro, tro, verts=10)
    hilos = []
    for k in range(3):                                                 # hilo rojo en tres tramos (cae un poco)
        o = cyl(f"hilo{k}", 0.011, 1.0, FAR, P("#ff2d2d", 0.5), None, verts=8)
        o["s0"] = 1.0
        hilos.append(o)
    nudo = empty("nudo", FAR)
    nudo["s0"] = 1.0
    torus("nu", 0.06, 0.013, (0, 0, 0), "#ff2d2d", nudo, rot=(PI / 2, 0, 0))
    for q in (-1, 1):
        sphere("nu_l", 0.05, (0.055 * q, -0.02, 0.07), P("#ff2d2d", 0.5), nudo, scale=(1, 0.35, 0.6), seg=14)
    zz = []
    for k in range(3):
        o = empty(f"zz{k}", FAR)
        o["s0"] = 1.0
        C.text("z", "Z", (0, 0, 0), 0.3 + 0.08 * k, "#5b6cff", o, depth=0.03)
        zz.append(o)
    not_ = []
    for k in range(5):
        o = empty(f"nota{k}", FAR)
        o["s0"] = 1.0
        m = C.glow(("#ffd23f", "#ff7eb6", "#7cf0ff")[k % 3], 1.0)
        sphere("no_b", 0.07, (0, 0, 0), m, o, scale=(1.25, 0.5, 0.9), seg=16)
        box("no_p", (0.02, 0.02, 0.3), (0.075, 0, 0.15), m, o)
        box("no_c", (0.12, 0.02, 0.05), (0.13, 0, 0.27), m, o, rot=(0, 0.4, 0))
        not_.append(o)
    palo = []
    for k in range(6):                                                 # palomitas y almohadón que saltan con el grito
        o = sphere(f"pal{k}", 0.055, FAR, P("#fff3cf", 0.8), None, seg=10)
        o["s0"] = 1.0
        palo.append(o)

    props = [antes, despues, prog, ct, ct2, asp, co, bom, tro, nudo, A[1], A[2], B[1], B[2]] + hilos + zz + not_ + palo
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl = d.pon, d.con, d.brazo, d.pose, d.pl
    L = lambda x: SA + x
    PX, PY, AS = L(-0.35), 0.42, 0.54                                  # sitio del que «no» duerme
    CX, CY, CZ = L(0.62), 0.42, 0.6                                    # el control, a su lado

    def hilo(f, a, b, cae=0.1):
        """Hilo rojo de a hasta b."""
        a, b = Vector(a), Vector(b)
        q1, q2 = a.lerp(b, 0.33) + Vector((0, 0, -cae)), a.lerp(b, 0.67) + Vector((0, 0, -cae))
        for o, (u, v) in zip(hilos, ((a, q1), (q1, q2), (q2, b))):
            e = v - u
            key(o, "location", f, tuple((u + v) / 2), interp="CONSTANT")
            key(o, "rotation_euler", f, tuple(e.to_track_quat("Z", "Y").to_euler()), interp="CONSTANT")
            key(o, "scale", f, (1, 1, e.length), interp="CONSTANT")

    def pie(a):
        """Punta del pie derecho (en pantalla) de quien está sentado."""
        k = d.BASE[a][0]
        z = d.z_sentado(a, AS)
        if a is jc:
            return (PX + 0.12, PY - 0.6, z + JCM.HIP * k + 0.03)
        return (PX + 0.26, PY - 0.98, z + 0.84 * k + 0.05)

    def ronca(a, f0, f1, cara="sleep", zetas=True, tira=True, cabeza=0.3):
        """En el sofá, roncando: la cabeza y el cuerpo suben y bajan."""
        d.sienta(a, f0, PX, PY, 0.0, AS, cara)
        for k, q in enumerate(range(f0, f1 + 14, 14)):
            key(a.neck, "rotation_euler", q, (cabeza - (0.14 if k % 2 else 0), 0.12, 0.05), interp="BEZIER")
        for i, w in ((0, 1), (1, -1)):
            brazo(a, i, f0, (-0.55, 0, 0.18 * w))
        con(ct, f0, (CX, CY, CZ))
        key(ct, "rotation_euler", f0, (0.25, 0, -0.2), interp="CONSTANT")
        if tira:
            p = pie(a)
            hilo(f0, (CX, CY - 0.2, CZ), p)
            con(nudo, f0, p)
        if zetas:
            zt = d.z_sentado(a, AS) + d.HZ[a]
            for k, o in enumerate(zz):
                key(o, "scale", f0, (0.45 + 0.1 * k,) * 3, interp="LINEAR")
                key(o, "scale", f1 - 1, (1.0 + 0.1 * k,) * 3, interp="LINEAR")
                key(o, "location", f0, (PX + 0.3 + 0.16 * k, PY - 0.2, zt + 0.22 + 0.24 * k), interp="LINEAR")
                key(o, "location", f1 - 1, (PX + 0.38 + 0.22 * k, PY - 0.2, zt + 0.36 + 0.32 * k), interp="LINEAR")

    def puntillas(a, f0, f1, p, q, brz=1):
        """Se acerca de puntillas con la mano estirada."""
        a.move(f0, f1, p, q, gait="walk")
        brazo(a, brz, f0, (-1.45, 0, 0))

    def grita(a, f0, f1):
        """Despierta de golpe."""
        d.sienta(a, f0, PX, PY, 0.0, AS, "sleep")
        z = d.z_sentado(a, AS)
        con(ct, f0, (CX, CY, CZ))
        key(ct, "rotation_euler", f0, (0.25, 0, -0.2), interp="CONSTANT")
        a.face(f0 + 2, "shout")
        for df, u in ((0, 0), (4, 0.34), (9, 0.0), (12, 0.08), (15, 0.0)):
            key(a.root, "location", f0 + df, z + u, index=2)
        for i, w in ((0, 1), (1, -1)):
            brazo(a, i, f0, (-0.55, 0, 0.18 * w))
            brazo(a, i, f0 + 1, (-2.5, 0.3 * w, -0.35 * w), dur=4)
        rr = random.Random(5)
        for o in palo:
            vx, vz = rr.uniform(-1.3, 1.3), rr.uniform(2.2, 3.4)
            key(o, "scale", f0, (1, 1, 1), interp="CONSTANT")
            for q in range(0, f1 - f0, 3):
                t = q / 30
                key(o, "location", f0 + q, (PX + vx * t, PY - 0.5 - 0.3 * t, max(0.06, 1.0 + vz * t - 4.4 * t * t)), interp="LINEAR")
        return z + d.HZ[a]

    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    luego = ("veinte", "secreto", "hilo", "ahora", "ronca", "grito2", "apagada", "parte", "fin")
    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        con(despues if name in luego else antes, f0)
        zp = d.z_sentado(pa, AS) + d.HZ[pa]
        if name == "uno":                                              # papá ronca, tú vas por el control
            ronca(pa, f0, f1)
            puntillas(jn, f0, f1, (L(1.6), -0.55, 0), (L(1.12), -0.35, 0), 0)
            jn.face(f0, "worried")
            pl(f0, f1, (L(0.45), -4.4, 1.55), (L(0.42), 0.3, 1.12), (L(0.45), -3.8, 1.5), (L(0.42), 0.3, 1.1), lens=26)
        elif name == "tu":
            pon(jn, f0, L(1.35), -0.4, -0.2, "sad")
            jn.look(f0, yaw=0.0, dur=1)
            jn.look(T(0.7), yaw=-0.75, pitch=0.1, dur=6)
            jn.face(T(0.75), "determined")
            ronca(pa, f0, f1)
            z = d.HZ[jn]
            pl(f0, f1, (L(0.95), -3.1, z + 0.25), (L(0.85), 0, z - 0.1), (L(1.0), -2.5, z + 0.2), (L(0.95), 0, z - 0.06), lens=27)
        elif name == "aspira":                                         # la aspiradora le pasa por encima
            ronca(pa, f0, f1)
            x0, x1 = L(1.9), L(0.2)
            ma.move(f0, f1, (x0, -0.75, 0), (x1, -0.75, 0), gait="walk")
            ma.face(f0, "happy")
            for i in (0, 1):
                brazo(ma, i, f0, (-1.15, 0, 0))
            key(asp, "scale", f0, (1.1,) * 3, interp="CONSTANT")
            key(asp, "rotation_euler", f0, (0, 0, -PI / 2), interp="CONSTANT")
            key(asp, "location", f0, (x0 - 1.0, -0.85, 0), interp="LINEAR")
            key(asp, "location", f1 - 1, (x1 - 1.0, -0.85, 0), interp="LINEAR")
            pl(f0, f1, (L(0.35), -4.5, 1.6), (L(0.3), 0.2, 1.2), (L(0.05), -4.2, 1.55), (L(0.0), 0.2, 1.2), lens=26)
        elif name in ("nada1", "nada2", "nada3"):                      # cada vez más desastre, él igual
            ronca(pa, f0, f1)
            k = int(name[-1])
            if k == 2:
                for q, o in enumerate(not_[:3]):
                    con(o, f0, (PX - 0.75 + 0.62 * q, PY - 0.35, zp + (0.35 if q != 1 else 0.62)))
            if k == 3:
                for q, x in enumerate((-0.95, 0.95)):
                    d.puf(f0 - 3, PX + x, PY - 0.2, zp - 0.3, q, 1.1)
            pl(f0, f1, (PX + 0.15, -2.5 + 0.12 * k, zp + 0.12), (PX + 0.08, 0.4, zp - 0.12), (PX + 0.12, -2.25 + 0.12 * k, zp + 0.1), (PX + 0.08, 0.4, zp - 0.1), lens=28)
        elif name == "banda":
            ronca(pa, f0, f1, zetas=False)
            for k, m in enumerate(mu):
                x0 = L(2.5 - 1.05 * k)
                m.move(f0, f1, (x0, -0.95, 0), (x0 - 1.5, -0.95, 0), gait="walk")
                m.face(f0, ("happy", "wow", "laugh")[k])
                for i in (0, 1):
                    brazo(m, i, f0, (-1.35, 0, 0.25 * (1 if i == 0 else -1)))
            for o, k, dx, z in ((bom, 0, -0.5, 0.85), (tro, 1, -0.55, 1.42), ):
                x0 = L(2.5 - 1.05 * k) + dx
                key(o, "rotation_euler", f0, (0, 0, -PI / 2), interp="CONSTANT")
                key(o, "scale", f0, (1.1,) * 3, interp="CONSTANT")
                key(o, "location", f0, (x0, -0.95, z), interp="LINEAR")
                key(o, "location", f1 - 1, (x0 - 1.5, -0.95, z), interp="LINEAR")
            for k, o in enumerate(not_):
                key(o, "scale", f0, (1.3,) * 3, interp="CONSTANT")
                key(o, "location", f0, (L(-1.1 + 0.6 * k), -0.2, 2.15 + 0.18 * (k % 2)), interp="LINEAR")
                key(o, "location", f1 - 1, (L(-1.2 + 0.6 * k), -0.2, 2.5 + 0.25 * (k % 2)), interp="LINEAR")
            pl(f0, f1, (L(0.1), -4.9, 1.75), (L(0.1), 0.2, 1.3), (L(-0.05), -4.6, 1.75), (L(-0.05), 0.2, 1.3), lens=26)
        elif name == "cohete":
            ronca(pa, f0, f1)
            x, y = L(1.35), -0.35
            key(co, "scale", f0, (1.0,) * 3, interp="CONSTANT")
            key(co, "location", f0, (x, y, 0.05), interp="CONSTANT")
            g = T(0.45)
            for q in range(f0, g, 2):
                key(co, "location", q, (x + (0.03 if (q // 2) % 2 else -0.03), y, 0.05), interp="LINEAR")
            key(co, "location", g, (x, y, 0.05), interp="BEZIER")
            key(co, "location", T(1.0), (x, y, 1.0), interp="LINEAR")
            key(co, "location", f1 - 1, (x, y, 4.0), interp="LINEAR")
            for q in range(f0, f1, 2):
                key(fue, "scale", q, (1.0, 1.0, 1.25 if (q // 2) % 2 else 0.85), interp="LINEAR")
            for q, (dx, df) in enumerate(((-0.5, 6), (0.45, 9), (0.0, 13))):
                d.puf(f0 + df, x + dx, y - 0.25, 0.4, q, 1.3)
            jn_x = L(-1.3)
            pon(jn, f0, jn_x, -0.5, 0.5, "wow")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-2.5, 0, 0.45 * w))
            jn.look(T(0.6), yaw=0.6, pitch=-0.4, dur=8)
            f = f0
            pl(f0, f1, (L(0.1), -5.0, 1.65), (L(0.0), 0.2, 1.4), (L(0.1), -4.7, 1.75), (L(0.0), 0.2, 1.5), lens=26)
        elif name == "control":                                        # la mano se acerca… el hilo se ve
            ronca(pa, f0, f1, zetas=False)
            jn.move(f0, T(1.7), (L(1.75), 0.0, 0), (L(1.22), 0.08, 0), gait="walk")
            pon(jn, T(1.7), L(1.22), 0.08, -0.75, "worried")
            jn.look(T(1.7), pitch=0.3, yaw=-0.2, dur=5)
            brazo(jn, 0, f0, (-1.15, 0, 0))
            pl(f0, f1, (L(0.75), -3.9, 1.6), (L(0.55), 0.3, 1.0), (L(0.8), -3.0, 1.45), (L(0.72), 0.3, 0.9), lens=28)
        elif name in ("grito", "grito2"):
            a = pa if name == "grito" else jc
            z = grita(a, f0, f1)
            n = jn if name == "grito" else hi
            pon(n, f0, L(0.95), -0.35, -0.35, "panico")
            for i, w in ((0, 1), (1, -1)):
                brazo(n, i, f0, (-2.5, 0, 0.45 * w))
            pl(f0, f1, (PX + 0.6, -4.0, z + 0.15), (PX + 0.55, 0.4, z - 0.25), (PX + 0.55, -3.4, z + 0.1), (PX + 0.52, 0.4, z - 0.2), lens=27)
        elif name in ("roncando", "quien"):
            d.sienta(pa, f0, PX, PY, 0.35, AS, "neutral")
            pa.look(f0, yaw=0.45, pitch=0.15, dur=1)
            con(ct, f0, (CX, CY, CZ))
            pon(jn, f0, L(1.05), -0.55, -0.45, "angry" if name == "roncando" else "determined")
            jn.look(f0, yaw=-0.3, pitch=-0.2, dur=1)
            if name == "roncando":
                brazo(jn, 0, f0, (-1.6, 0, 0.35))
                for k, q in enumerate(range(f0, f1, 6)):
                    key(jn.shoulders[0], "rotation_euler", q, (-1.6 + (0.3 if k % 2 else 0), 0, 0.35), interp="BEZIER")
                pa.face(T(0.7), "sheepish")
            else:
                pose(jn, f0, "jarras")
                pa.face(T(0.6), "worried")
                pa.look(T(0.8), yaw=-0.5, pitch=-0.1, dur=7)
            pl(f0, f1, (L(0.45), -3.6, 1.45), (L(0.4), 0.2, 1.12), (L(0.5), -3.1, 1.4), (L(0.45), 0.2, 1.1), lens=27)
        elif name in ("ojos", "verdes"):
            d.sienta(pa, f0, PX, PY, 0.12, AS, "proud" if name == "ojos" else "worried")
            if name == "ojos":
                pa.look(f0, yaw=0.2, pitch=-0.15, dur=1)
                brazo(pa, 1, T(0.3), (-0.75, 0, -0.3), dur=7)
            else:
                pa.look(f0, yaw=-0.45, pitch=0.0, dur=1)
                pa.look(T(0.35), yaw=0.1, pitch=-0.1, dur=5)
                pa.face(T(0.35), "proud")
                brazo(pa, 1, f0, (-0.5, 0, -0.2))
                brazo(pa, 1, T(0.3), (-2.35, 0, 0.3), dur=5)
            pl(f0, f1, (PX + 0.35, -2.7, zp + 0.1), (PX + 0.1, 0.4, zp - 0.15), (PX + 0.25, -2.15, zp + 0.08), (PX + 0.08, 0.4, zp - 0.12), lens=28)
        elif name == "cocina":                                         # la tele: un programa de cocina
            con(prog, f0)
            vis(A[1], f0, False)
            pon(jn, f0, TV + 0.95, 0.75, -0.35, "neutral")
            jn.look(f0, yaw=-1.0, dur=1)
            jn.look(T(0.9), yaw=0.1, dur=6)
            jn.face(T(0.95), "sheepish")
            for k, q in enumerate(range(f0, f1, 5)):
                key(chef, "rotation_euler", q, (0, 0.13 * (1 if k % 2 else -1), 0), interp="BEZIER")
                key(olla, "location", q, (1.04 * 0.2, -0.03, -0.82 * 0.13 + (0.02 if k % 2 else 0)), interp="BEZIER")
            for k, o in enumerate(vapor):
                key(o, "location", f0, index=2, value=0.15)
                key(o, "location", f1 - 1, index=2, value=0.33 + 0.04 * k)
            pl(f0, f1, (TV + 0.15, -2.7, 1.45), (TV + 0.15, 2.0, 1.2), (TV + 0.12, -1.9, 1.4), (TV + 0.12, 2.0, 1.2), lens=30)
        elif name in ("veinte", "secreto"):                            # el traspaso del secreto familiar
            jx, vx, y = L(-0.6), L(0.68), -0.35
            pon(jc, f0, jx, y, 0.35, "smile")
            pon(pv, f0, vx, y, -0.4, "happy")
            jc.look(f0, yaw=0.3, dur=1)
            pv.look(f0, yaw=-0.3, pitch=0.12, dur=1)
            if name == "veinte":
                jc.move(f0, T(0.8), (L(-1.8), 0.0, 0), (jx, y, 0), gait="walk")
                pon(jc, T(0.8), jx, y, 0.35, "smile")
                pl(f0, f1, (L(0.05), -4.6, 1.7), (L(0.05), 0.2, 1.35), (L(0.05), -4.0, 1.65), (L(0.05), 0.2, 1.35), lens=26)
            else:
                for i, w in ((0, 1), (1, -1)):
                    brazo(pv, i, f0, (-1.3, 0, 0.3 * w))
                    brazo(jc, i, f0, (-1.2, 0, 0.3 * w))
                key(ct2, "scale", f0, (1.35,) * 3, interp="CONSTANT")
                key(ct2, "rotation_euler", f0, (1.15, 0, 0.0), interp="CONSTANT")
                key(ct2, "location", f0, (L(0.3), -1.05, 1.22), interp="BEZIER")
                key(ct2, "location", f1 - 1, (L(0.0), -1.05, 1.3), interp="BEZIER")
                hilo(f0, (L(0.12), -1.06, 1.05), (L(0.42), -1.06, 0.5), 0.12)
                con(nudo, f0, (L(0.42), -1.06, 0.45))
                jc.face(f0, "wow")
                pl(f0, f1, (L(0.05), -3.7, 1.65), (L(0.05), 0, 1.3), (L(0.05), -3.1, 1.6), (L(0.05), 0, 1.3), lens=27)
        elif name == "hilo":                                           # del control… al dedo del pie
            ronca(jc, f0, f1, cara="grin", zetas=False, cabeza=0.0)
            jc.look(f0, yaw=0.25, pitch=0.25, dur=1)
            p = pie(jc)
            pl(f0, f1, (CX + 0.15, -1.6, 1.2), (CX, CY, CZ), (p[0] + 0.3, -3.6, 1.35), (p[0] + 0.12, p[1], p[2] + 0.5), lens=30)
            jc.face(T(1.3), "laugh")
        elif name in ("ahora", "ronca"):
            ronca(jc, f0, f1)
            if name == "ahora":
                z = d.z_sentado(jc, AS) + d.HZ[jc]
                pl(f0, f1, (PX + 0.3, -2.9, z + 0.15), (PX + 0.15, 0.4, z - 0.1), (PX + 0.28, -2.6, z + 0.15), (PX + 0.15, 0.4, z - 0.1), lens=28)
            else:
                puntillas(hi, f0, f1, (L(1.6), -0.55, 0), (L(1.12), -0.3, 0), 0)
                hi.face(f0, "grin")
                pl(f0, f1, (L(0.45), -4.4, 1.55), (L(0.42), 0.3, 1.1), (L(0.45), -3.8, 1.5), (L(0.42), 0.3, 1.08), lens=26)
        elif name == "apagada":                                        # la tele, negra
            vis(B[1], f0, True)
            pon(hi, f0, TV + 0.95, 0.35, -0.15, "neutral")
            hi.look(f0, yaw=0.0, dur=1)
            brazo(hi, 0, f0, (-1.2, 0, 1.0))
            brazo(hi, 0, f0 + 1, (0, 1.75, 0), dur=7)
            hi.look(T(0.7), yaw=-0.6, dur=6)
            hi.look(T(1.4), yaw=0.0, dur=6)
            hi.face(T(1.4), "sheepish")
            pl(f0, f1, (TV + 0.3, -3.5, 1.4), (TV + 0.25, 1.5, 1.15), (TV + 0.4, -2.7, 1.3), (TV + 0.35, 1.5, 1.1), lens=27)
        elif name == "parte":
            d.sienta(jc, f0, PX, PY, 0.12, AS, "wow")
            z = d.z_sentado(jc, AS) + d.HZ[jc]
            jc.look(f0, yaw=0.35, dur=1)
            jc.look(T(0.4), yaw=0.0, pitch=-0.15, dur=5)
            jc.face(T(0.35), "proud")
            for i, w in ((0, 1), (1, -1)):
                brazo(jc, i, f0, (-0.9, 0, 0.75 * w))
            pl(f0, f1, (PX + 0.3, -2.5, z + 0.08), (PX + 0.06, 0.4, z - 0.12), (PX + 0.2, -2.05, z + 0.06), (PX + 0.05, 0.4, z - 0.1), lens=29)
        elif name == "fin":                                            # otra vez roncando
            ronca(jc, f0, f1)
            pon(hi, f0, L(1.05), -0.6, -0.1, "neutral")
            hi.look(f0, yaw=-0.5, dur=1)
            hi.look(T(0.45), yaw=0.0, dur=4)
            pose(hi, f0, "jarras")
            pl(f0, f1, (L(0.35), -4.2, 1.55), (L(0.3), 0.3, 1.15), (L(0.35), -3.8, 1.5), (L(0.3), 0.3, 1.13), lens=27)
        else:
            raise ValueError("plano sin escena: " + name)

    quien = {"nino": jn, "jc": jc, "papa": pa, "hijo": hi}
    d.cierra(END, quien, tl["lines"], ("sal_luz", "tel_luz"), (hoja,))
    return END
