"""NO ME VOY A ENOJAR. Sala (180) con «antes» y «después» y la trampa gigante (460). Pista: el jarrón ya tiene una grieta pegada con chicle desde el primer plano."""
import json, math, os, random
import bpy
import isla_hogar as HO
from isla_hogar import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
TR = 460
R2.OUTFITS["mama_nina"] = dict(R2.OUTFITS["maestra"], shirt=("stripes", "#e85d75", "#ffffff"), sleeve=("stripes", "#e85d75", "#ffffff"), short_sleeve=True,
                               pants=("shorts", "#3b5b92"), shoe="#ffffff")
PERFIL = [(0.13, 0.0), (0.21, 0.04), (0.3, 0.17), (0.325, 0.32), (0.27, 0.46), (0.15, 0.57), (0.115, 0.65), (0.185, 0.75)]


def lasca(name, a0, a1, i0, i1, parent, mats, centro=True):
    """Pedazo de jarrón: gira el perfil entre dos ángulos. Devuelve (vacío, centro)."""
    n = max(4, round(48 * (a1 - a0) / (2 * PI)))
    pts = []
    for i in range(i0, i1):                                            # perfil suavizado
        for k in range(4):
            t = k / 4
            p = [PERFIL[max(0, min(len(PERFIL) - 1, i + j))] for j in (-1, 0, 1, 2)]
            f = lambda q: 0.5 * (2 * p[1][q] + (p[2][q] - p[0][q]) * t + (2 * p[0][q] - 5 * p[1][q] + 4 * p[2][q] - p[3][q]) * t * t + (3 * p[1][q] - p[0][q] - 3 * p[2][q] + p[3][q]) * t ** 3)
            pts.append((f(0), f(1)))
    pts.append(PERFIL[i1])
    am, zm = (a0 + a1) / 2, (pts[0][1] + pts[-1][1]) / 2
    entero = a1 - a0 > 6.2
    c = (0, 0, 0) if entero or not centro else (0.26 * math.cos(am), 0.26 * math.sin(am), zm)
    vs = [(r * math.cos(a0 + (a1 - a0) * j / n) - c[0], r * math.sin(a0 + (a1 - a0) * j / n) - c[1], z - c[2]) for r, z in pts for j in range(n + 1)]
    fs, mi = [], []
    for q in range(len(pts) - 1):
        zz = (pts[q][1] + pts[q + 1][1]) / 2
        for j in range(n):
            fs.append((q * (n + 1) + j, q * (n + 1) + j + 1, (q + 1) * (n + 1) + j + 1, (q + 1) * (n + 1) + j))
            mi.append(1 if 0.25 < zz < 0.31 or zz > 0.71 or 0.41 < zz < 0.44 else 0)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    for m in mats:
        me.materials.append(m)
    for p, m in zip(me.polygons, mi):
        p.material_index, p.use_smooth = m, True
    e = empty(name, c, parent)
    o = link(bpy.data.objects.new(name + "_m", me))
    o.parent = e
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness, s.offset = 0.03, -1
    return e, c


def flor(name, parent, loc, c="#ffd23f", cae=0.0, h=0.34):
    g = empty(name, loc, parent)
    g.rotation_euler = (0, cae, 0)
    cyl(name + "_t", 0.014, h, (0, 0, h / 2), P("#3f9f24", 0.6), g, verts=10)
    k = empty(name + "_k", (0, 0, h), g)
    k.rotation_euler = (1.1, 0, 0)
    for q in range(7):
        a = q * 2 * PI / 7
        sphere(name + "_p", 0.06, (0.085 * math.cos(a), 0.085 * math.sin(a), 0), P(c, 0.5), k, scale=(1, 1, 0.35), seg=14)
    sphere(name + "_c", 0.05, (0, 0, 0.02), P("#ff7b1c", 0.5), k, seg=14)
    return g


def goma_pegada(name, r, loc, parent):
    g = empty(name, loc, parent)
    m = P("#ff7ec2", 0.35)
    sphere(name, r, (0, 0, 0), m, g, scale=(1.25, 0.45, 0.9), seg=22)
    sphere(name, r * 0.6, (r * 0.8, 0.0, -r * 0.5), m, g, scale=(1, 0.45, 1.1), seg=18)
    sphere(name, r * 0.5, (-r * 0.8, 0.0, r * 0.35), m, g, scale=(1, 0.45, 0.8), seg=18)
    return g


SEC = [(-PI / 2 - PI / 4 + k * PI / 2 + 0.25, -PI / 2 + PI / 4 + k * PI / 2 + 0.25) for k in range(4)]
CORTES = [(a0, a1, i0, i1) for a0, a1 in SEC for i0, i1 in ((0, 3), (3, 7))]


def jarrones():
    azul, oro = (P("#2f6fdc", 0.18), P("#ffd23f", 0.2))
    ok = empty("jar_ok", FAR)
    ok["s0"] = 1.0
    lasca("ok", 0, 2 * PI, 0, 7, ok, (azul, oro))
    grieta = empty("grieta", (0, 0, 0), ok)
    grieta["s0"] = 1.0
    zz = [(-0.1, 0.58), (-0.16, 0.49), (-0.06, 0.42), (-0.17, 0.33), (-0.05, 0.25), (-0.12, 0.15)]
    def R(z):
        for (r0, z0), (r1, z1) in zip(PERFIL, PERFIL[1:]):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return 0.2
    for (x0, z0), (x1, z1) in zip(zz, zz[1:]):
        p0, p1 = (x0, -math.sqrt(max(0.0, R(z0) ** 2 - x0 * x0)) - 0.012, z0), (x1, -math.sqrt(max(0.0, R(z1) ** 2 - x1 * x1)) - 0.012, z1)
        dx, dy, dz = (p1[q] - p0[q] for q in range(3))
        L_ = math.sqrt(dx * dx + dy * dy + dz * dz)
        cyl("gr", 0.0085, L_ * 1.06, tuple((p0[q] + p1[q]) / 2 for q in range(3)), P("#0f1f4d", 0.8), grieta, rot=(0, math.acos(dz / L_), math.atan2(dy, dx)), verts=8)
    goma_pegada("gr_ch", 0.042, (-0.17, -0.285, 0.33), grieta)
    flor("ok_f", ok, (0.03, 0, 0.55), h=0.42, cae=0.15)
    mal = empty("jar_mal", FAR)
    mal["s0"] = 1.0
    rr = random.Random(8)
    fin = []
    for k, (a0, a1, i0, i1) in enumerate(CORTES):
        e, c = lasca(f"mal{k}", a0, a1, i0, i1, mal, (azul, oro))
        j = 1.9 if i0 else 1.0
        loc = (c[0] * 1.08 + rr.uniform(-0.02, 0.02) * j + (0.05 if i0 else 0), c[1] * 1.08 + rr.uniform(-0.02, 0.02) * j, c[2] + rr.uniform(-0.01, 0.03) * j)
        rot = tuple(rr.uniform(-0.12, 0.12) * j for _ in range(3))
        e.location, e.rotation_euler = loc, rot
        fin.append((loc, rot))
    cyl("mal_in", 0.13, 0.55, (0.02, 0, 0.32), P("#0f1f4d", 0.9), mal, verts=20)
    cin = empty("cintas", (0, 0, 0), mal)
    cin["s0"] = 1.0
    ct = P("#f3dfa0", 0.35)
    for z, r, ry in ((0.36, 0.352, 0.16), (0.2, 0.34, -0.2)):
        t = torus("ci", r, 0.024, (0, 0, z), "#f3dfa0", cin, rot=(0, ry, 0))
        t.scale = (1, 1, 1.9)
    for x, z, a in ((0.08, 0.5, 0.7), (0.08, 0.5, -0.7), (-0.14, 0.56, 0.25)):
        box("ci_x", (0.3, 0.02, 0.065), (x, -0.31, z), ct, cin, rot=(-0.35, a, 0), bevel=0.004)
    chi = empty("chicles", (0, 0, 0), mal)
    chi["s0"] = 1.0
    for r, l in ((0.075, (0.16, -0.31, 0.3)), (0.06, (-0.2, -0.27, 0.42)), (0.055, (0.02, -0.2, 0.63))):
        goma_pegada("mc", r, l, chi)
    flor("mal_f", chi, (0.1, -0.02, 0.62), h=0.34, cae=1.0)
    cas = []
    for k, (a0, a1, i0, i1) in enumerate(CORTES):
        e, _ = lasca(f"casc{k}", a0, a1, i0, i1, None, (azul, oro))
        e["s0"] = 1.0
        cas.append(e)
    nu = empty("jar_nuevo", FAR)
    nu["s0"] = 0.7
    lasca("nu", 0, 2 * PI, 0, 7, nu, (P("#ff4f8b", 0.18), P("#ffffff", 0.2)))
    torus("nu_l", 0.332, 0.022, (0, 0, 0.32), "#ffd23f", nu)
    for q in (-1, 1):
        sphere("nu_m", 0.085, (0.09 * q, -0.35, 0.33), P("#ffd23f", 0.3), nu, scale=(1.15, 0.4, 0.75), seg=18)
    sphere("nu_n", 0.04, (0, -0.375, 0.33), P("#ffb52e", 0.3), nu, seg=14)
    flor("nu_f", nu, (0, 0, 0.55), c="#ffffff", h=0.3, cae=0.5)
    return ok, grieta, mal, cin, chi, cas, fin, nu


def set_trampa():
    """La ratonera gigante: el queso es la confianza."""
    g = empty("trampa", (TR, 0, 0))
    box("tr_f", (40, 0.1, 30), (0, 9, 6), C.glow("#3a0716", 0.8), g)
    box("tr_p", (40, 30, 0.1), (0, 0, -0.05), P("#2a0b18", 0.35), g)
    for k in range(26):
        a = PI * k / 25
        box("tr_r", (0.5, 0.05, 9), (7 * math.cos(a), 8.5, 3.0 + 7 * math.sin(a)), C.glow(("#ff3b2e", "#7a1022")[k % 2], 0.9), g, rot=(0, PI / 2 - a, 0))
    box("tr_b", (3.0, 4.6, 0.18), (0, 0.6, 0.09), LK.wood("#d9a062", "#b0713a", 2.0), g, bevel=0.05)
    ac = C.metal("#dfe5ee", 0.22)
    cyl("tr_e", 0.05, 2.7, (0, 0.9, 0.32), ac, g, rot=(0, PI / 2, 0), verts=16)
    for q in (-1, 1):
        for k in range(8):
            torus("tr_m", 0.13, 0.03, (q * (0.75 + 0.075 * k), 0.9, 0.32), "#c9d2de", g, rot=(0, PI / 2, 0), rough=0.25, major=20, minor=8)
    barra = empty("tr_barra", (0, 0.9, 0.32), g)
    for q in (-1, 1):
        cyl("tr_a", 0.05, 1.9, (1.32 * q, 0, 0.95), ac, barra, verts=16)
        sphere("tr_s", 0.055, (1.32 * q, 0, 1.9), ac, barra, seg=14)
    cyl("tr_t", 0.05, 2.64, (0, 0, 1.9), ac, barra, rot=(0, PI / 2, 0), verts=16)
    # queso en forma de corazón
    q0 = empty("tr_queso", (0.75, -0.75, 0.5), g)
    m = P("#ffd23f", 0.45)
    for q in (-1, 1):
        sphere("qu", 0.2, (0.13 * q, 0, 0.1), m, q0, scale=(1, 0.75, 1), seg=24)
    box("qu_b", (0.34, 0.28, 0.34), (0, 0, -0.03), m, q0, rot=(0, PI / 4, 0), bevel=0.05)
    for x, z, r in ((-0.12, 0.12, 0.05), (0.13, 0.03, 0.04), (0.0, -0.12, 0.045)):
        sphere("qu_h", r, (x, -0.17, z), P("#d99a1e", 0.6), q0, scale=(1, 0.4, 1), seg=14)
    le = empty("tr_letrero", (0, 1.6, 3.35), g)
    box("le", (3.1, 0.1, 0.95), (0, 0, 0), P("#fff3d6", 0.5), le, bevel=0.05)
    box("le_m", (3.24, 0.06, 1.09), (0, 0.04, 0), P("#e8322e", 0.4), le, bevel=0.05)
    C.text("le_1", "NO ME VOY", (0, -0.07, 0.2), 0.4, "#c4142a", le, depth=0.02)
    C.text("le_2", "A ENOJAR", (0, -0.07, -0.23), 0.4, "#c4142a", le, depth=0.02)
    for q in (-1, 1):
        cyl("le_c", 0.02, 3, (1.2 * q, 0, 1.9), "#c9a26a", le, verts=8)
    C.area_light("tr_l1", (TR - 2.6, -3.6, 1.6), 2.5, 230, "#ff8a6a", rot=(1.25, 0, -0.5))
    C.area_light("tr_l2", (TR + 1.6, -4.4, 5.0), 3.0, 380, "#ffe8d0", rot=(0.8, 0, 0.3))
    return barra, le, q0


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
    PX, PY, PZ = SA + 1.8, 0.45, 0.62                                  # la mesita del jarrón
    for g, c in ((antes, ("#a8693a", "#7e4c27")), (despues, ("#c98645", "#9c5f2b"))):
        m = empty("mesita", (PX, PY, 0), g)
        cyl("me_t", 0.42, 0.06, (0, 0, PZ - 0.03), LK.wood(*c, 2.0), m, verts=40)
        cyl("me_p", 0.07, PZ - 0.06, (0, 0, PZ / 2), LK.wood(*c, 2.0), m, verts=18)
        cyl("me_b", 0.28, 0.05, (0, 0, 0.025), LK.wood(*c, 2.0), m, verts=32)
    ok, grieta, mal, cin, chi, cas, fin, nu = jarrones()
    barra, letrero, queso = set_trampa()
    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    ma = R2.make("maestra", FAR, scale=1.05, name="Mama")
    ni = R2.make("mama_nina", FAR, scale=0.64, name="Nina")
    abu = R2.make("abuela", FAR, scale=0.97, name="Abuela")
    avs = (jc, jn, ma, ni, abu)

    pel = empty("pelota", FAR)
    pel["s0"] = 1.0
    sphere("pe", 0.2, (0, 0, 0), P("#ff5a3d", 0.35), pel, seg=36)
    for r in ((0, 0, 0), (PI / 2, 0, 0), (0, PI / 2, 0)):
        torus("pe_l", 0.2, 0.012, (0, 0, 0), "#ffffff", pel, rot=r)
    bom = empty("bomba", FAR)
    bom["s0"] = 1.0
    for k in range(5):
        cyl("bo_c", 0.13, 0.78, (-0.46 + 0.23 * k, 0.05, 0.4), P("#e8322e", 0.35), bom, verts=24)
        cyl("bo_t", 0.1, 0.05, (-0.46 + 0.23 * k, 0.05, 0.81), P("#ffd23f", 0.4), bom, verts=20)
    for z in (0.16, 0.66):
        box("bo_b", (1.2, 0.31, 0.07), (0, 0.05, z), P("#23262f", 0.5), bom, bevel=0.02)
    box("bo_d", (0.92, 0.12, 0.42), (0, -0.13, 0.42), P("#15161d", 0.3), bom, bevel=0.03)
    num = []
    for k, s in enumerate(("00:10", "00:09", "00:08")):
        o = empty(f"num{k}", (0, 0, 0), bom)
        o["s0"] = 1.0
        C.text("bo_n", s, (0, -0.205, 0.32), 0.27, "#ff3b4e", o, depth=0.006, emit=3.0)
        num.append(o)
    luzb = sphere("bo_l", 0.06, (0.38, -0.05, 0.9), C.glow("#ff2436", 3.0), bom, seg=16)
    luzb["s0"] = 1.0
    tub = empty("pegante", FAR)
    tub["s0"] = 1.0
    cyl("tu", 0.1, 0.3, (0, 0, 0), P("#ffffff", 0.35), tub, verts=24)
    cyl("tu_e", 0.102, 0.14, (0, 0, -0.02), P("#2eae5a", 0.35), tub, verts=24)
    bpy.ops.mesh.primitive_cone_add(radius1=0.06, radius2=0.018, depth=0.14, vertices=20)
    co = bpy.context.object
    co.parent, co.location = tub, (0, 0, 0.22)
    co.data.materials.append(P("#ff7b1c", 0.4))
    rol = empty("rollo", FAR)
    rol["s0"] = 1.0
    torus("ro", 0.13, 0.05, (0, 0, 0), "#f3dfa0", rol, rot=(PI / 2, 0, 0))
    torus("ro_i", 0.09, 0.02, (0, -0.01, 0), "#c98645", rol, rot=(PI / 2, 0, 0))
    bur = []
    for a, y, z in ((jn, -0.52, -0.2), (ni, -0.5, -0.14)):              # bomba de chicle en la boca
        b = empty("bur_" + a.name, (0, y, z), a.head)
        b["s0"] = 1.0
        sphere("bu", 0.24, (0, -0.14, 0), P("#ff7ec2", 0.12), b, seg=36)
        sphere("bu_b", 0.045, (-0.09, -0.34, 0.1), C.glow("#ffffff", 1.2), b, seg=12)
        bur.append(b)
    chis = []
    for k in range(6):
        o = empty(f"chis{k}", FAR)
        o["s0"] = 1.0
        for a in (0, PI / 2):
            box("ch", (0.22, 0.012, 0.03), (0, 0, 0), C.glow("#fff3a0", 2.4), o, rot=(0, a, 0))
        chis.append(o)
    gotas = []
    for k in range(2):
        g = empty(f"sudor{k}", FAR)
        g["s0"] = 1.0
        sphere("su", 0.05, (0, 0, 0), P("#5cc8ff", 0.06), g, scale=(0.8, 0.8, 1.35), seg=16)
        gotas.append(g)
    tro = empty("trozo", FAR)
    tro["s0"] = 1.0
    lasca("tz", -2.0, -1.35, 4, 6, tro, (P("#2f6fdc", 0.18), P("#ffd23f", 0.2)))

    props = [antes, despues, ok, grieta, mal, cin, chi, nu, pel, bom, luzb, tub, rol, tro] + num + cas + bur + chis + gotas
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl, cu = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu
    L = lambda x: SA + x
    KX, KY = L(0.98), -0.15                                            # quien rompe el jarrón
    MX, MY = L(2.0), 1.4                                               # quien pregunta, detrás del jarrón

    def feo(f, chicle=True, cinta=True):
        con(mal, f, (PX, PY, PZ))
        if cinta:
            con(cin, f)
        if chicle:
            con(chi, f)

    def suda(g, f, x, y, z, dur=16):
        key(g, "location", f, (x, y, z), interp="LINEAR")
        key(g, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        key(g, "scale", f, (0.4,) * 3, interp="LINEAR")
        key(g, "scale", f + 5, (1.1,) * 3, interp="LINEAR")
        key(g, "location", f + dur, (x + 0.02, y, z - 0.4), interp="LINEAR")
        key(g, "scale", f + dur, (0, 0, 0), interp="CONSTANT")

    def brilla(f0, f1, x, y, z):
        """Destellos alrededor de una sonrisa sospechosa."""
        for k, o in enumerate(chis):
            a = 0.35 + k * PI * 2 / 6
            con(o, f0, (x + 0.62 * math.cos(a), y - 0.3, z + 0.58 * math.sin(a)))
            for q in range(f0, f1 - 1, 8):
                key(o, "scale", q, ((1.0 if ((q - f0) // 8 + k) % 2 else 0.12),) * 3, interp="BEZIER")

    def rompe(f0, f1, a):
        """El pelotazo: el jarrón cae hacia cámara y estalla."""
        g = f0 + 13
        con(ok, f0, (PX - 0.02, PY - 0.35, 1.02))
        for df, x, y, z, rx, ry in ((0, -0.02, -0.35, 1.02, 0.25, -0.35), (5, 0.06, -0.62, 0.86, 0.6, -0.8), (13, -0.3, -0.95, 0.12, 1.2, -1.5)):
            key(ok, "location", f0 + df, (PX + x, PY + y, z), interp="BEZIER" if df else "LINEAR")
            key(ok, "rotation_euler", f0 + df, (rx, ry, 0), interp="LINEAR")
        key(ok, "scale", g, (0, 0, 0), interp="CONSTANT")
        con(pel, f0, (PX + 0.32, PY - 0.1, 1.28))
        for df, x, y, z in ((0, 0.32, -0.1, 1.28), (8, 0.62, -0.2, 1.45), (20, 0.95, -0.5, 0.2), (27, 1.1, -0.6, 0.5), (34, 1.2, -0.7, 0.2)):
            if f0 + df < f1:
                key(pel, "location", f0 + df, (PX + x, PY + y, z), interp="BEZIER")
                key(pel, "rotation_euler", f0 + df, (0, 0.18 * df, 0.05 * df), interp="LINEAR")
        cx, cy = PX - 0.3, PY - 0.95
        d.puf(g - 1, cx, cy, 0.35, 0, 0.75)
        rr = random.Random(3)
        for k, o in enumerate(cas):
            an = k * 2 * PI / 8 + 0.3
            r = 0.36 + 0.24 * (k % 3) / 2
            fx, fy = cx + r * math.cos(an), cy + r * 0.75 * math.sin(an)
            key(o, "location", f0, FAR, interp="CONSTANT")
            key(o, "location", g, (cx, cy, 0.2), interp="LINEAR")
            key(o, "scale", g, (1, 1, 1), interp="CONSTANT")
            key(o, "rotation_euler", g, (0, 0, 0), interp="LINEAR")
            key(o, "location", g + 5, (cx + 0.6 * r * math.cos(an), cy + 0.5 * r * math.sin(an), 0.55 + 0.25 * rr.random()), interp="LINEAR")
            key(o, "location", g + 10, (fx, fy, 0.11), interp="LINEAR")
            key(o, "rotation_euler", g + 10, (rr.uniform(-1.4, 1.4), rr.uniform(-1.2, 1.2), rr.uniform(0, 6)), interp="LINEAR")
        pon(a, f0, KX, KY, 0.35, "wow")
        a.look(f0, yaw=0.45, pitch=0.0, dur=1)
        a.look(g, yaw=0.3, pitch=0.35, dur=4)
        a.face(g + 1, "panico")
        for i, w in ((0, 1), (1, -1)):
            brazo(a, i, f0, (-1.5, 0.25 * w, 0))
            brazo(a, i, g + 3, (-2.6, 0, -0.25 * w), dur=5)

    def regados(f):
        cx, cy = PX - 0.3, PY - 0.95
        rr = random.Random(3)
        for k, o in enumerate(cas):
            rr.random()
            an = k * 2 * PI / 8 + 0.3
            r = 0.36 + 0.24 * (k % 3) / 2
            con(o, f, (cx + r * math.cos(an), cy + r * 0.75 * math.sin(an), 0.11))
            key(o, "rotation_euler", f, (rr.uniform(-1.4, 1.4), rr.uniform(-1.2, 1.2), rr.uniform(0, 6)), interp="CONSTANT")

    def cae_trozo(f, f1):
        key(tro, "scale", f, (1, 1, 1), interp="CONSTANT")
        for df, y, z, r in ((0, -0.05, PZ + 0.0, 0), (6, -0.35, PZ - 0.2, 1.4), (10, -0.42, -0.36, 2.6), (13, -0.48, -0.2, 3.2), (16, -0.5, -0.38, 3.6)):
            if f + df < f1:
                key(tro, "location", f + df, (PX + 0.02, PY + y, z), interp="LINEAR")
                key(tro, "rotation_euler", f + df, (r, 0, 0.2 * r), interp="LINEAR")

    def dulce(a, f0, f1, x, y, enoja):
        """Sonrisa dulce… demasiado dulce."""
        pon(a, f0, x, y, -0.12, "happy" if not enoja else "smile")
        a.look(f0, yaw=-0.12, pitch=0.12, dur=1)
        z = d.HZ[a]
        if not enoja:
            key(a.root, "rotation_euler", f0, 0.05, index=1, interp="BEZIER")
            key(a.root, "rotation_euler", f1 - 1, -0.05, index=1, interp="BEZIER")
            pl(f0, f1, (x - 0.3, y - 2.7, z), (x, y, z - 0.25), (x - 0.25, y - 2.3, z), (x, y, z - 0.25), lens=30)
        else:
            a.face(f0 + 6, "grin")
            key(a.root, "rotation_euler", f0, -0.05, index=1, interp="BEZIER")
            key(a.root, "rotation_euler", f1 - 1, 0.07, index=1, interp="BEZIER")
            pl(f0, f1, (x - 0.12, y - 2.05, z - 0.12), (x, y, z - 0.22), (x, y - 1.5, z - 0.18), (x, y, z - 0.2), lens=30, lens1=33)
        brilla(f0, f1, x, y, z - 0.2)

    A = J["at"]
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    luego = ("veinte", "perdon", "roto", "yo", "abuela", "nada", "asi", "dulce2", "enojar2")

    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        con(despues if name in luego else antes, f0)
        key(ok, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        key(barra, "rotation_euler", f0, (0.75, 0, 0), interp="CONSTANT")
        if name in ("uno", "pelota"):                                  # mismo encuadre, otra culpable
            rompe(f0, f1, jn if name == "uno" else ni)
            if name == "uno":
                con(grieta, f0)
            pl(f0, f1, (L(1.55), -4.0, 1.3), (L(1.47), 0, 0.95), (L(1.5), -3.5, 1.3), (L(1.44), 0, 0.82), lens=26)
        elif name == "vida":
            regados(f0)
            pon(jn, f0, KX + 0.12, KY + 0.1, 0.1, "panico")
            jn.look(f0, yaw=0.2, pitch=0.4, dur=1)
            jn.look(T(0.45), yaw=-0.5, pitch=0.0, dur=4)
            jn.look(T(0.85), yaw=0.5, dur=4)
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-2.75, 0, -0.35 * w))
            for q in range(f0, f1, 3):
                key(jn.root, "rotation_euler", q, 0.03 * (1 if (q // 3) % 2 else -1), index=1, interp="LINEAR")
            pl(f0, f1, (L(1.35), -3.4, 1.15), (L(1.2), 0, 0.88), (L(1.25), -2.7, 1.15), (L(1.14), 0, 0.95), lens=27)
        elif name == "bomba":
            pon(jn, f0, KX - 0.05, KY + 0.2, 0.25, "wow")
            jn.look(f0, yaw=0.3, pitch=0.25, dur=1)
            jn.face(T(0.75), "panico")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-1.6, 0.3 * w, 0))
            con(bom, f0, (L(1.72), -0.75, 0))
            for df, v in ((0, 0.5), (4, 1.15), (7, 0.95), (10, 1.0)):
                key(bom, "scale", f0 + df, (v,) * 3, interp="LINEAR")
            for k, o in enumerate(num):
                a, b = T(0.4 * k), T(0.4 * (k + 1)) if k < 2 else f1
                key(o, "scale", f0, (1, 1, 1) if k == 0 else (0, 0, 0), interp="CONSTANT")
                key(o, "scale", a, (1, 1, 1), interp="CONSTANT")
                if k < 2:
                    key(o, "scale", b, (0, 0, 0), interp="CONSTANT")
            for q in range(f0, f1, 6):
                key(luzb, "scale", q, ((1.5 if (q - f0) // 6 % 2 == 0 else 0.6),) * 3, interp="CONSTANT")
            pl(f0, f1, (L(1.4), -4.3, 1.2), (L(1.38), 0, 0.78), (L(1.5), -3.3, 1.0), (L(1.45), 0, 0.78), lens=27)
        elif name == "goma":
            pon(jn, f0, KX + 0.05, KY + 0.15, 0.5, "worried")
            jn.look(f0, yaw=0.3, pitch=0.05, dur=1)
            regados(f0)
            for k, o in enumerate(cas):
                s = f0 + 1 + k
                (lx, ly, lz), rot = fin[k]
                key(o, "location", s, o.location if False else (PX - 0.3 + (0.36 + 0.12 * (k % 3)) * math.cos(k * 2 * PI / 8 + 0.3), PY - 0.95 + 0.4 * math.sin(k * 2 * PI / 8 + 0.3), 0.11), interp="LINEAR")
                key(o, "location", s + 5, (PX + 1.7 * lx, PY - 0.5 + ly, PZ + 0.55 + lz), interp="LINEAR")
                key(o, "location", s + 10, (PX + lx, PY + ly, PZ + lz), interp="LINEAR")
                key(o, "rotation_euler", s, (1.2, 0.5, k), interp="LINEAR")
                key(o, "rotation_euler", s + 10, rot, interp="LINEAR")
            brazo(jn, 1, f0, (-1.7, 0, -0.15))
            con(tub, f0, (KX + 0.42, KY - 0.33, 1.05))
            key(tub, "rotation_euler", f0, (0.2, 1.9, 0), interp="CONSTANT")
            for q in range(f0, f1, 5):
                key(tub, "scale", q, (1.3, 1.3, 1.3) if (q - f0) // 5 % 2 else (1.05, 1.05, 1.45), interp="BEZIER")
            pl(f0, f1, (L(1.5), -3.7, 1.35), (L(1.45), 0, 0.95), (L(1.52), -3.1, 1.3), (L(1.48), 0, 0.98), lens=27)
        elif name == "cinta":
            feo(f0, chicle=False)
            for df, v in ((0, 0.2), (4, 1.12), (8, 1.0)):
                key(cin, "scale", f0 + df, (v,) * 3, interp="LINEAR")
            key(mal, "rotation_euler", f0, (0, 0, -1.6), interp="LINEAR")
            key(mal, "rotation_euler", T(0.55), (0, 0, 0), interp="LINEAR")
            pon(jn, f0, KX + 0.05, KY + 0.15, 0.45, "angry")
            jn.look(f0, yaw=0.3, dur=1)
            brazo(jn, 1, f0, (-1.6, 0, 0.1))
            con(rol, f0, (KX + 0.4, KY - 0.35, 1.05))
            for q in range(f0, f1, 5):
                k = (q - f0) // 5
                key(jn.shoulders[1], "rotation_euler", q, (-1.6 + 0.35 * (1 if k % 2 else -1), 0, 0.1), interp="BEZIER")
                key(rol, "location", q, (KX + 0.4, KY - 0.35, 1.05 + 0.14 * (-1 if k % 2 else 1)), interp="BEZIER")
            pl(f0, f1, (L(1.6), -3.0, 1.4), (L(1.5), 0, 1.0), (L(1.62), -2.6, 1.35), (L(1.52), 0, 1.0), lens=27)
        elif name in ("chicle", "chicle2"):
            a, b = (jn, bur[0]) if name == "chicle" else (ni, bur[1])
            if name == "chicle":
                feo(f0)
            else:
                con(ok, f0, (PX, PY, PZ))
                con(grieta, f0)
            pon(a, f0, KX + 0.12, KY, 0.12, "smile")
            a.look(f0, yaw=0.12, dur=1)
            p = min(f1 - 3, T(0.5 if name == "chicle" else 0.75))
            con(b, f0)
            key(b, "scale", f0, (0.25,) * 3, interp="BEZIER")
            key(b, "scale", p, (1.25,) * 3, interp="BEZIER")
            key(b, "scale", p + 1, (0, 0, 0), interp="CONSTANT")
            a.face(p + 1, "sheepish")
            pl(f0, f1, (L(1.45), -2.9, 1.3), (L(1.42), 0, 1.0), (L(1.42), -2.45, 1.25), (L(1.4), 0, 1.0), lens=27)
        elif name == "mira":
            feo(f0)
            pon(jn, f0, KX, KY, 0.05, "sheepish")
            jn.look(f0, yaw=0.0, dur=1)
            jn.look(T(0.9), yaw=0.55, pitch=-0.3, dur=6)
            jn.face(T(0.95), "panico")
            ma.move(f0, T(0.45), (L(2.45), 2.4, 0), (MX, MY, 0), gait="walk")
            ma.face(f0, "angry")
            ma.look(T(0.45), yaw=-0.1, pitch=0.3, dur=5)
            ma.look(T(1.2), yaw=-0.5, pitch=0.25, dur=6)
            pose(ma, T(0.45), "jarras")
            pl(f0, f1, (L(1.55), -4.4, 1.6), (L(1.52), 0.3, 1.25), (L(1.55), -3.6, 1.55), (L(1.52), 0.3, 1.28), lens=27)
        elif name == "siempre":
            feo(f0)
            pon(jn, f0, KX + 0.08, KY, 0.0, "sheepish")
            jn.look(f0, yaw=0.35, pitch=-0.15, dur=1)
            jn.look(T(0.7), yaw=-0.25, pitch=-0.1, dur=5)
            jn.face(T(0.7), "grin")
            jn.look(T(1.25), yaw=0.5, pitch=0.2, dur=4)
            jn.face(T(1.3), "panico")
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (0.35, 0.12 * w, 0))
            suda(gotas[0], T(0.25), KX + 0.36, KY - 0.35, 1.2)
            cae_trozo(T(1.0), f1)
            pl(f0, f1, (L(1.45), -3.3, 1.25), (L(1.42), 0, 0.92), (L(1.42), -2.8, 1.2), (L(1.42), 0, 0.9), lens=27)
        elif name in ("dulce", "enojar"):
            dulce(ma, f0, f1, MX, MY, name == "enojar")
        elif name in ("dulce2", "enojar2"):
            dulce(abu, f0, f1, MX - 0.1, MY + 0.2, name == "enojar2")
        elif name == "trampa":
            pon(jn, f0, TR - 0.35, -3.3, PI - 0.25, "worried")
            jn.move(f0, T(1.5), (TR - 0.35, -3.6, 0), (TR - 0.2, -2.3, 0), gait="walk")
            pon(jn, T(1.5), TR - 0.2, -2.3, -0.2, "worried")
            jn.look(T(1.5), yaw=0.0, pitch=0.0, dur=1)
            jn.face(T(1.75), "panico")
            jn.look(T(1.75), yaw=0.35, dur=5)
            for k in range(5):
                key(letrero, "rotation_euler", T(0.5 * k), (0, 0.03 * (1 if k % 2 else -1), 0), interp="BEZIER")
                key(queso, "rotation_euler", T(0.5 * k), (0, 0, 0.25 * (1 if k % 2 else -1)), interp="BEZIER")
            pl(f0, f1, (TR + 0.5, -8.2, 2.6), (TR, 0, 1.9), (TR + 0.2, -6.3, 1.6), (TR, 0, 1.75), lens=26)
        elif name == "fuiyo":
            feo(f0)
            pon(jn, f0, KX, KY, 0.0, "sad")
            jn.look(f0, yaw=0.0, pitch=0.35, dur=1)
            jn.look(T(0.5), yaw=0.25, pitch=-0.2, dur=7)
            brazo(jn, 0, T(0.12), (-2.5, 0, 0.1), dur=6)
            z = d.HZ[jn]
            pl(f0, f1, (KX + 0.15, KY - 2.4, z + 0.35), (KX + 0.08, KY, z - 0.32), (KX + 0.12, KY - 1.95, z + 0.25), (KX + 0.06, KY, z - 0.28), lens=28)
        elif name == "grito":
            feo(f0)
            pon(jn, f0, KX, KY, 0.35, "panico")
            jn.look(f0, yaw=0.35, pitch=-0.3, dur=1)
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-2.3, 0, 0.5 * w))
            jn.face(T(0.95), "worried")
            pon(ma, f0, MX, MY, -0.35, "neutral")
            ma.look(f0, yaw=-0.35, pitch=0.3, dur=1)
            pose(ma, f0, "jarras")
            pl(f0, f1, (L(1.5), -4.0, 1.6), (L(1.5), 0.3, 1.28), (L(1.55), -3.5, 1.6), (L(1.55), 0.3, 1.32), lens=27)
        elif name == "risa":
            feo(f0)
            pon(ma, f0, MX + 0.12, MY - 0.1, -0.15, "neutral")
            ma.look(f0, yaw=-0.1, pitch=0.42, dur=1)
            ma.face(T(0.55), "sheepish")
            ma.look(T(0.95), yaw=0.4, pitch=0.0, dur=6)
            ma.face(T(1.1), "laugh")
            brazo(ma, 0, T(0.85), (-2.25, 0, 0.62), dur=6)
            for q in range(T(1.1), f1, 3):
                key(ma.root, "rotation_euler", q, 0.025 * (1 if (q // 3) % 2 else -1), index=1, interp="LINEAR")
            pl(f0, f1, (L(1.75), -2.9, 1.75), (L(1.9), 0.6, 1.52), (L(1.8), -2.2, 1.75), (L(1.95), 0.6, 1.62), lens=27)
        elif name in ("veinte", "perdon"):
            feo(f0)
            pon(ma, f0, MX + 0.1, MY, -0.3, "smile")
            ma.look(f0, yaw=-0.4, pitch=0.12, dur=1)
            pose(jc, f0, "carga")
            x, y = L(0.92), -0.1
            if name == "veinte":
                n = T(1.5)
                jc.move(f0, n, (L(-0.6), -0.75, 0), (x, y, 0), gait="walk")
                pon(jc, n, x, y, 0.15, "smile")
                jc.face(f0, "smile")
                pose(jc, n, "carga")
                con(nu, f0, (L(-0.6) + 0.45, -0.95, 0.66))
                for q in range(f0, n + 1, 3):
                    t = (q - f0) / (n - f0)
                    key(nu, "location", q, (L(-0.6) + 0.45 * (1 - t) + 0.08 * t + (x - L(-0.6)) * t, -0.95 + (y - 0.62 + 0.95) * t, 0.66 + 0.02 * math.sin(q)), interp="LINEAR")
                ma.face(T(1.4), "happy")
                pl(f0, f1, (L(1.0), -5.0, 1.65), (L(0.95), 0.3, 1.2), (L(1.45), -4.0, 1.6), (L(1.45), 0.3, 1.25), lens=26)
            else:
                pon(jc, f0, x, y, 0.15, "worried")
                pose(jc, f0, "carga")
                con(nu, f0, (x + 0.08, y - 0.62, 0.66))
                jc.look(f0, yaw=0.45, pitch=-0.1, dur=1)
                jc.look(T(0.8), yaw=0.2, pitch=0.3, dur=8)
                jc.face(T(0.85), "sad")
                pl(f0, f1, (L(1.2), -3.8, 1.6), (L(1.2), 0.2, 1.28), (L(1.15), -3.1, 1.55), (L(1.12), 0.2, 1.3), lens=27)
        elif name in ("roto", "yo"):
            feo(f0)
            pon(ma, f0, MX + 0.05, MY - 0.15, -0.3, "laugh" if name == "roto" else "sheepish")
            ma.look(f0, yaw=-0.3, pitch=0.12, dur=1)
            pon(jc, f0, L(1.0), 0.0, 0.5, "worried")
            jc.look(f0, yaw=0.4, dur=1)
            if name == "roto":
                ma.look(T(1.1), yaw=0.0, pitch=0.42, dur=8)
                ma.face(T(1.15), "sheepish")
                jc.face(T(1.6), "wow")
                pl(f0, f1, (L(1.45), -3.3, 1.85), (L(1.7), 0.6, 1.48), (L(1.55), -2.6, 1.8), (L(1.75), 0.6, 1.5), lens=27)
            else:
                ma.look(T(0.1), yaw=-0.2, pitch=0.0, dur=3)
                ma.face(T(0.55), "grin")
                brazo(ma, 0, f0, (-1.0, 0.0, 0.55))
                jc.face(f0, "wow")
                z = d.HZ[ma]
                pl(f0, f1, (MX - 0.15, -1.2, z - 0.1), (MX, MY, z - 0.28), (MX - 0.05, -0.7, z - 0.12), (MX, MY, z - 0.25), lens=30)
        elif name in ("abuela", "nada", "asi"):
            feo(f0)
            mx, jx, ax, ay = L(2.78 if name != "asi" else 3.35), L(0.78), L(1.58), 1.6
            con(nu, f0, (L(1.42), -0.55, 0.0) if name != "nada" else FAR)
            pon(ma, f0, mx, 0.1, 0.0, "smile")
            pon(jc, f0, jx, -0.1, 0.0, "smile")
            for a, w in ((ma, -1), (jc, 1)):
                for i, v in ((0, 1), (1, -1)):
                    brazo(a, i, f0, (0.35, 0.12 * v, 0))
            if name == "abuela":
                abu.move(f0, T(0.7), (L(2.3), 2.85, 0), (ax, ay, 0), gait="walk")
                abu.face(f0, "angry")
                abu.look(T(0.7), yaw=0.0, pitch=0.3, dur=4)
                pose(abu, T(0.7), "jarras")
                for a, w in ((ma, -1), (jc, 1)):
                    a.look(f0, yaw=0.3 * w, dur=1)
                    a.look(T(0.35), yaw=0.0, dur=3)
                    a.face(T(0.35), "panico")
                pl(f0, f1, (L(1.76), -5.1, 2.0), (L(1.76), 0.3, 1.6), (L(1.76), -4.6, 2.0), (L(1.76), 0.3, 1.62), lens=22)
            else:
                pon(abu, f0, ax, ay, 0.0, "angry")
                pose(abu, f0, "jarras")
                a, x, w = (ma, mx, -1) if name == "nada" else (jc, jx, 1)
                abu.look(f0, yaw=0.45 * -w, pitch=0.12, dur=1)
                a.face(f0, "sheepish")
                a.look(f0, yaw=0.4 * w, pitch=-0.05, dur=1)
                a.look(T(0.45), yaw=-0.2 * w, dur=4)
                a.face(T(0.5), "grin")
                z = d.HZ[a]
                suda(gotas[0], T(0.15), x - 0.42 * w, -0.35, z - 0.05)
                if name == "asi":
                    cae_trozo(T(0.6), f1)
                    pl(f0, f1, (L(1.35), -3.5, z + 0.05), (L(1.38), 0, z - 0.42), (L(1.35), -3.0, z), (L(1.4), 0, z - 0.45), lens=27)
                else:
                    pl(f0, f1, (L(2.2), -3.3, z), (L(2.3), 0, z - 0.4), (L(2.25), -2.8, z), (L(2.34), 0, z - 0.38), lens=27)
        elif name == "fin":                                            # ahora caen los dos
            pon(ma, f0, TR + 0.75, -0.7, -0.15, "panico")
            pon(jc, f0, TR - 0.75, -0.8, 0.15, "panico")
            for a, w in ((ma, -1), (jc, 1)):
                a.look(f0, yaw=0.35 * w, dur=1)
                a.look(T(0.4), yaw=0.0, pitch=-0.35, dur=4)
                for i, v in ((0, 1), (1, -1)):
                    brazo(a, i, f0, (-1.25, 0.35 * v, 0) if a is jc else (0.35, 0.3 * v, 0))
            key(queso, "scale", f0, (0, 0, 0), interp="CONSTANT")
            for q in range(f0, f1 - 5, 2):
                key(barra, "rotation_euler", q, (0.75 + 0.05 * (1 if (q // 2) % 2 else -1), 0, 0), interp="LINEAR")
            key(barra, "rotation_euler", f1 - 5, (0.8, 0, 0), interp="LINEAR")
            key(barra, "rotation_euler", f1 - 1, (-0.25, 0, 0), interp="LINEAR")
            pl(f0, f1, (TR + 0.2, -6.6, 2.1), (TR, 0, 1.95), (TR + 0.1, -5.8, 2.1), (TR, 0, 1.95), lens=26)
        if name != "fin":
            key(queso, "scale", f0, (1, 1, 1), interp="CONSTANT")

    quien = {"nino": jn, "jc": jc, "mama": ma, "abuela": abu}
    d.cierra(END, quien, tl["lines"], ("sal_luz",), (hoja, barra, letrero, queso))
    return END
