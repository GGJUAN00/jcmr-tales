"""Le dabas el control DESCONECTADO. Sets: SALA 180 (sofá, puerta al fondo a la derecha), TELE 240 (pantalla del juego)."""
import json, math, os, random
import bpy
from isla_casa import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
SA, TV = 180, 240
SY = 0.62                                     # quien se sienta
SEAT = 0.52
KX, JX = SA - 0.52, SA + 0.5                  # hermano a la izquierda, JC a la derecha
NOTA = ("Ya sé que no", "está conectado.", "Pero si te digo,", "ya no juegas", "conmigo.")
R2.OUTFITS["nico_grande"] = dict(R2.OUTFITS["nico"], pants=("jeans", "#33507f"), shoe="#ffffff")


def tubo(name, pts, r, m, parent=None):
    """Cable: curva suave por los puntos."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r, 4, 12
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co, bp.handle_left_type, bp.handle_right_type = p, "AUTO", "AUTO"
    o = link(bpy.data.objects.new(name, cu))
    cu.materials.append(m)
    o.parent = parent
    return o


def enchufe(name, parent, loc, rot=(0, 0, 0), s=1.0):
    """La punta del cable, sin conectar a nada."""
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    g.scale = (s, s, s)
    box(name + "_c", (0.13, 0.17, 0.08), (0, 0, 0), P("#2a2d38", 0.35), g, bevel=0.025)
    box(name + "_r", (0.135, 0.03, 0.085), (0, 0.03, 0), P("#ffd23f", 0.4), g, bevel=0.01)
    box(name + "_m", (0.085, 0.1, 0.045), (0, -0.12, 0), C.metal("#dfe4ea", 0.2), g, bevel=0.006)
    return g


def mando(name, color, parent=None, loc=FAR, s=1.0):
    """Control de juego: cara de botones hacia +Z, borde superior (cable) hacia -Y."""
    g = empty(name, loc, parent)
    g["s0"] = s
    m, n = P(color, 0.3), P("#1c1e28", 0.4)
    box(name + "_c", (0.4, 0.2, 0.09), (0, 0, 0), m, g, bevel=0.04)
    for q in (-1, 1):
        o = sphere(name + "_a", 0.105, (0.19 * q, 0.07, -0.01), m, g, scale=(0.85, 1.5, 0.62), seg=22)
        o.rotation_euler = (0, 0, -0.35 * q)
        cyl(name + "_p", 0.045, 0.05, (0.085 * q, 0.055, 0.055), n, g, verts=20)
        sphere(name + "_pt", 0.047, (0.085 * q, 0.055, 0.083), n, g, scale=(1, 1, 0.45), seg=16)
    box(name + "_x1", (0.1, 0.032, 0.02), (-0.175, -0.01, 0.055), n, g, bevel=0.006)
    box(name + "_x2", (0.032, 0.1, 0.02), (-0.175, -0.01, 0.055), n, g, bevel=0.006)
    for (x, y), c in zip(((0.175, -0.05), (0.215, -0.01), (0.175, 0.03), (0.135, -0.01)), ("#ffd23f", "#ff4d5a", "#35d07f", "#4fb4ff")):
        sphere(name + "_b", 0.021, (x, y, 0.052), P(c, 0.2), g, scale=(1, 1, 0.6), seg=12)
    cyl(name + "_l", 0.018, 0.012, (0, -0.02, 0.05), C.glow("#ffffff", 1.2), g, verts=16)
    return g


def hoja(name, parent=None, loc=FAR, s=1.0):
    g = empty(name, loc, parent)
    g["s0"] = s
    box(name + "_h", (0.62, 0.012, 0.6), (0, 0, 0), mat("#f6e7b4", 0.9), g, bevel=0.004)
    for k in range(6):
        box(name + "_r", (0.56, 0.004, 0.005), (0, -0.007, 0.2 - 0.09 * k), mat("#a9c7ea", 0.9), g)
    for k, t in enumerate(NOTA):
        C.text(name + "_t", t, (0, -0.011, 0.215 - 0.09 * k), 0.08, "#a30d12", g, depth=0.001)
    box(name + "_cinta", (0.2, 0.006, 0.07), (0, -0.01, 0.3), P("#8fd3ff", 0.6), g, rot=(0, 0.12, 0))
    return g


def set_sala():
    g = C.room("sal", (SA, 0, 0), (7.4, 6.4, 3.4), wall="#c4a2ff", floor=LK.wood("#d99a5b", "#b0713a", 2.0), wainscot="#4aa8a0")
    C.area_light("sal_luz", (SA, -3.1, 3.2), 4.0, 62, "#fff0d8", rot=(0.95, 0, 0))
    so = P("#3f7fd9", 0.92)
    s2 = P("#5b98ec", 0.92)
    box("sf_b", (2.7, 1.0, 0.34), (0, 0.8, 0.2), so, g, bevel=0.08)
    box("sf_r", (2.7, 0.3, 0.95), (0, 1.3, 0.62), so, g, bevel=0.12)
    for q in (-1, 1):
        box("sf_c", (1.12, 0.86, 0.2), (0.57 * q, 0.74, 0.44), s2, g, bevel=0.07)
        box("sf_e", (1.1, 0.22, 0.6), (0.57 * q, 1.12, 0.78), s2, g, bevel=0.09)
        box("sf_a", (0.28, 1.05, 0.68), (1.35 * q, 0.8, 0.36), so, g, bevel=0.1)
    box("tap", (3.6, 1.9, 0.03), (0, -0.7, 0.012), LK.checker("#ff8a5c", "#ffe3b0", 5.0, 0.9), g, bevel=0.01)
    # ventana (izquierda) y puerta (derecha)
    box("ven_m", (1.55, 0.06, 1.25), (-2.45, 3.07, 2.05), "#ffffff", g, bevel=0.02)
    ven = box("ven", (1.35, 0.05, 1.05), (-2.45, 3.03, 2.05), C.glow("#7fd0ff", 0.6), g)
    box("ven_c", (0.05, 0.07, 1.05), (-2.45, 3.01, 2.05), "#ffffff", g)
    box("pu_m", (1.5, 0.1, 2.75), (2.55, 3.06, 1.37), "#ffffff", g, bevel=0.02)
    box("pu_f", (1.24, 0.04, 2.55), (2.55, 3.0, 1.28), C.glow("#ffc46b", 0.8), g)
    ho = empty("hoja_puerta", (3.17, 2.95, 0), g)
    box("ho_b", (1.24, 0.07, 2.55), (-0.62, 0, 1.28), LK.wood("#c98645", "#9c5f2b", 2.0), ho, bevel=0.02)
    for z in (0.7, 1.85):
        box("ho_p", (0.86, 0.09, 0.8), (-0.62, 0, z), LK.wood("#a8693a", "#7e4c27", 2.0), ho, bevel=0.03)
    sphere("ho_o", 0.06, (-1.12, -0.08, 1.2), P("#ffd23f", 0.2), ho, seg=14)
    # antes: cuarto de juegos vivo
    an = empty("antes", (0, 0, 0), g)
    an["s0"] = 1.0
    for k, (x, z, c, c2) in enumerate(((-0.75, 2.35, "#ff5d73", "#ffd23f"), (0.35, 2.45, "#7a5cff", "#5ff0c8"))):
        box("af", (0.8, 0.04, 1.0), (x, 3.04, z), P(c, 0.6), an, bevel=0.01, rot=(0, 0.03 * (1 - 2 * k), 0))
        if k:
            sphere("af_p", 0.26, (x, 3.0, z), P(c2, 0.5), an, scale=(1, 0.1, 1), seg=24)
            torus("af_t", 0.38, 0.03, (x, 2.99, z), "#ffffff", an, rot=(1.25, 0.3, 0))
        else:
            for a in range(5):
                box("af_e", (0.12, 0.02, 0.42), (x + 0.17 * math.sin(a * 1.257), 3.0, z + 0.17 * math.cos(a * 1.257)), P(c2, 0.5), an, rot=(0, a * 1.257, 0), bevel=0.01)
    rr = random.Random(5)
    for k in range(9):
        c = ("#e8322e", "#2f6fdc", "#2eae5a", "#ffd23f")[k % 4]
        box("jug", (0.2, 0.2, 0.2), (rr.uniform(-3.1, -1.9), rr.uniform(-1.2, 1.6), 0.12), P(c, 0.35), an, bevel=0.03, rot=(0, 0, rr.uniform(0, 3)))
    sphere("pel", 0.24, (2.2, 0.2, 0.24), LK.stripes("#e8322e", "#ffffff", 7.0), an, seg=24)
    box("mes_v", (0.5, 0.45, 0.5), (1.85, 1.35, 0.25), LK.wood("#c99a62", "#9c7043", 3.0), an, bevel=0.03)
    cyl("vaso", 0.09, 0.2, (1.85, 1.3, 0.6), P("#ff9f43", 0.2), an, verts=20)
    # después: mudanza
    de = empty("despues", (0, 0, 0), g)
    de["s0"] = 1.0
    car, cin = P("#c9965a", 0.9), P("#e9d3a4", 0.6)
    for x, y, z, w, r in ((-2.75, 1.9, 0, 0.9, 0.1), (-2.7, 1.95, 0.72, 0.7, -0.15), (-1.95, 2.45, 0, 0.75, 0.2), (-1.9, -1.9, 0, 0.6, -0.1), (-2.9, 0.4, 0, 0.75, 0.3)):
        k = empty("cj", (x, y, z), de)
        k.rotation_euler = (0, 0, r)
        box("cj_c", (w, w * 0.85, w * 0.8), (0, 0, w * 0.4), car, k, bevel=0.012)
        box("cj_t", (w * 0.2, w * 0.86, w * 0.81), (0, 0, w * 0.4), cin, k, bevel=0.006)
    for x, z in ((-0.75, 2.35), (0.35, 2.45)):      # huella de los afiches
        box("hu_af", (0.8, 0.01, 1.0), (x, 3.09, z), P("#ffe7c2", 0.95), de)
    return ho


def set_tele():
    """Pantalla del juego vista desde el sofá."""
    g = C.room("tel", (TV, 0, 0), (7, 6, 3.4), wall="#7ec9bf", floor=LK.wood("#d99a5b", "#b0713a", 2.0), wainscot="#4aa8a0")
    C.area_light("tel_luz", (TV, -3.0, 3.2), 4.0, 26, "#fff0d8", rot=(0.95, 0, 0))
    box("mtv", (3.2, 0.7, 0.6), (0, 2.5, 0.3), LK.wood("#a8693a", "#7e4c27", 2.0), g, bevel=0.03)
    box("tvm", (3.0, 0.14, 1.85), (0, 2.6, 1.7), P("#15161d", 0.25), g, bevel=0.04)
    s = empty("pant", (0, 2.5, 1.7), g)
    box("pt", (2.8, 0.02, 1.65), (0, 0, 0), C.glow("#57bdf5", 0.9), s)
    box("pt_p", (2.8, 0.02, 0.85), (0, -0.01, -0.4), C.glow("#4fc25a", 0.8), s)
    vs = [(-0.16, 0, 0.03), (0.16, 0, 0.03), (1.15, 0, -0.82), (-1.15, 0, -0.82)]
    me = bpy.data.meshes.new("pista")
    me.from_pydata(vs, [], [(0, 3, 2, 1)])
    me.materials.append(C.glow("#5b5f70", 0.7))
    o = link(bpy.data.objects.new("pista", me))
    o.parent, o.location = s, (0, -0.024, 0)
    ray = []
    for k in range(5):
        r = empty(f"raya{k}", (0, -0.032, 0), s)
        box("ry", (0.07, 0.004, 0.13), (0, 0, 0), C.glow("#ffffff", 1.2), r)
        ray.append(r)
    for x, z, w in ((-0.85, 0.45, 0.3), (0.95, 0.55, 0.24), (0.3, 0.62, 0.16)):
        sphere("nb", w, (x, -0.02, z), C.glow("#ffffff", 0.9), s, scale=(1.5, 0.05, 0.5), seg=20)
    co = empty("coche", (0.35, -0.05, -0.5), s)
    R, N = C.glow("#ff3d3d", 0.85), C.glow("#20222e", 0.5)
    box("co1", (0.5, 0.02, 0.17), (0, 0, 0), R, co, bevel=0.008)
    box("co2", (0.34, 0.02, 0.15), (0, 0.002, 0.13), C.glow("#c92a2a", 0.8), co, bevel=0.008)
    box("co3", (0.27, 0.02, 0.09), (0, -0.003, 0.13), C.glow("#bfe9ff", 0.9), co)
    for q in (-1, 1):
        box("co4", (0.1, 0.02, 0.14), (0.2 * q, 0.003, -0.11), N, co, bevel=0.008)
        box("co5", (0.09, 0.02, 0.05), (0.18 * q, -0.006, 0.02), C.glow("#ffe14d", 1.4), co)
    j2 = empty("aviso", (0, -0.06, 0.5), s)
    j2["s0"] = 1.0
    box("av", (1.42, 0.015, 0.42), (0, 0, 0), C.glow("#c81e3a", 0.8), j2, bevel=0.006)
    C.text("av1", "JUGADOR 2", (0, -0.014, 0.095), 0.15, "#ffffff", j2, emit=1.2, depth=0.002)
    C.text("av2", "CONECTA TU CONTROL", (0, -0.014, -0.085), 0.105, "#ffe14d", j2, emit=1.2, depth=0.002)
    return ray, co, j2


def build(talk):
    reset()
    J = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    SH = [(F(a), F(b), n) for a, b, n in J["shots"]]
    END = F(J["duration"])
    LK.Sky(zenith="#1f86f5", horizon="#c9efff")
    LK.post(bloom=0.3)
    cam = camara()
    puerta = set_sala()
    rayas, coche, aviso = set_tele()
    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    ni = R2.make("nico", FAR, scale=0.62, name="Nico")
    gr = R2.make("nico_grande", FAR, scale=1.06, name="NicoG")
    avs = (jc, ni, gr)

    CR, CA = "#ff4a3d", "#3f8cff"                         # rojo: el desconectado; azul: el bueno
    mk, mj, mg, mm = mando("mk", CR), mando("mj", CA), mando("mg", CA), mando("mm", CR)
    neg = P("#23252f", 0.45)
    # cable del control rojo tirado en el tapete (sofá): del regazo al piso y la punta suelta en primer término
    cab = empty("cab", (0, 0, 0))
    cab["s0"] = 1.0
    tubo("cab_t", [(KX, -0.24, 0.93), (KX - 0.03, -0.42, 0.72), (KX, -0.46, 0.2), (KX + 0.1, -0.55, 0.05), (KX - 0.25, -0.85, 0.05), (KX + 0.15, -1.15, 0.05), (KX + 0.5, -1.2, 0.06)], 0.018, neg, cab)
    enchufe("cab_e", cab, (KX + 0.62, -1.22, 0.075), (0, 0, 1.75), 1.35)
    cabj = empty("cabj", (0, 0, 0))                        # el mismo cable, del lado de JC (final)
    cabj["s0"] = 1.0
    tubo("cbj_t", [(JX, -0.02, 1.04), (JX + 0.03, -0.26, 0.75), (JX, -0.34, 0.2), (JX - 0.1, -0.6, 0.05), (JX + 0.2, -0.9, 0.05), (JX - 0.1, -1.2, 0.05), (JX - 0.4, -1.24, 0.06)], 0.018, neg, cabj)
    enchufe("cbj_e", cabj, (JX - 0.52, -1.26, 0.075), (0, 0, -1.75), 1.35)
    cola = empty("cola", FAR)                              # punta que JC levanta frente a su cara
    cola["s0"] = 1.0
    tubo("cola_t", [(0, 0, 0.12), (0.03, 0, 0.3), (-0.12, 0.05, 0.2), (-0.3, 0.1, -0.35), (-0.2, 0.1, -0.8)], 0.02, neg, cola)
    enchufe("cola_e", cola, (0, 0, 0), (PI / 2, 0, 0), 1.5)
    hj = hoja("hj")
    hs = hoja("hs", s=0.8)                                 # la que escribe el niño, en el piso
    caja = empty("caja", FAR)
    caja["s0"] = 1.0
    car, car2 = P("#c9965a", 0.9), P("#a87842", 0.95)
    box("k_f", (1.0, 0.8, 0.03), (0, 0, 0.02), car2, caja)
    for q in (-1, 1):
        box("k_x", (0.03, 0.8, 0.6), (0.5 * q, 0, 0.3), car, caja)
        box("k_y", (1.0, 0.03, 0.6), (0, 0.4 * q, 0.3), car, caja)
        box("k_sx", (0.32, 0.8, 0.025), (0.63 * q, 0, 0.55), car, caja, rot=(0, 0.45 * q, 0))
    box("k_sy", (1.0, 0.3, 0.025), (0, 0.52, 0.56), car, caja, rot=(-0.4, 0, 0))
    rr = random.Random(4)
    for k in range(12):                                    # recuerdos en el fondo
        c = ("#2f6fdc", "#2eae5a", "#ffd23f", "#c86bff", "#ffffff", "#ff7eb6")[k % 6]
        box("k_o", (rr.uniform(0.14, 0.3),) * 2 + (0.12,), (rr.uniform(-0.36, 0.36), rr.uniform(-0.25, 0.25), 0.1), P(c, 0.6), caja, bevel=0.03, rot=(rr.uniform(-0.3, 0.3), rr.uniform(-0.3, 0.3), rr.uniform(0, 3)))
    cerr = empty("cerrada", FAR)
    cerr["s0"] = 1.0
    box("cr", (0.75, 0.6, 0.55), (0, 0, 0), car, cerr, bevel=0.012)
    box("cr_t", (0.15, 0.61, 0.56), (0, 0, 0), P("#e9d3a4", 0.6), cerr, bevel=0.006)
    lap = empty("lapiz", FAR)
    lap["s0"] = 1.0
    cyl("lp", 0.022, 0.34, (0, 0, 0.2), P("#e8322e", 0.4), lap, verts=10)
    cyl("lp2", 0.012, 0.05, (0, 0, 0.01), P("#f1cf9a", 0.6), lap, verts=10)
    tel = empty("tel_m", FAR)
    tel["s0"] = 1.0
    box("tm", (0.46, 0.045, 0.9), (0, 0, 0), P("#14141b", 0.25), tel, bevel=0.03)
    box("tm_p", (0.42, 0.01, 0.84), (0, -0.025, 0), C.glow("#eaf4ff", 0.55), tel)
    box("tm_h", (0.42, 0.012, 0.12), (0, -0.027, 0.36), C.glow("#1fa37a", 0.6), tel)
    C.text("tm_n", "HERMANO", (0, -0.036, 0.36), 0.058, "#ffffff", tel, emit=1.0, depth=0.001)
    bur = empty("burbuja", (0.06, -0.034, 0.05), tel)
    box("bu", (0.29, 0.008, 0.13), (0, 0, 0), C.glow("#35c45c", 0.6), bur, bevel=0.003)
    C.text("bu_t", "¿Jugamos?", (0, -0.008, 0), 0.05, "#ffffff", bur, depth=0.001)
    bu2 = empty("burbuja2", (-0.07, -0.034, -0.14), tel)
    box("b2", (0.2, 0.008, 0.13), (0, 0, 0), C.glow("#ffffff", 0.8), bu2, bevel=0.003)
    for k in range(3):
        sphere("b2p", 0.016, (-0.045 + 0.045 * k, -0.008, 0), C.glow("#7b8794", 0.5), bu2, scale=(1, 0.3, 1), seg=10)
    antes, despues = bpy.data.objects["antes"], bpy.data.objects["despues"]
    props = [mk, mj, mg, mm, cab, cabj, cola, hj, hs, caja, cerr, lap, tel, aviso, antes, despues]
    d = Direccion(SH, cam, avs, (jc,), props)
    pon, con, brazo, pose, pl, cu = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu
    TAM = {False: 0.70, True: 0.82}                         # JC joven / adulto

    def siente(a, f, x, y, ang, face):
        if a is jc:
            return d.sienta(a, f, x, y, ang, SEAT, face)
        d.sienta(a, f, x, y - 0.33, ang, SEAT, face)
        for hp in a.hips:
            key(hp, "rotation_euler", f, (-0.3 if a is ni else -0.6, 0, 0), interp="CONSTANT")

    def juega(a, m, f0, f1, x, face, y=SY, ang=0.0, z=None, salta=False, fuerza=1.0):
        """Sentado en el sofá con el control: brazos adelante, control entre las manos y sacudidas."""
        siente(a, f0, x, y, ang, face)
        k = d.BASE[a][0]
        z0 = d.z_sentado(a, SEAT)
        zz = z0 + 1.02 * k
        dy = 0.66 * k + 0.33 if a is not jc else 0.6 * k
        ab = 0.3 if a is not jc else 0.62
        con(m, f0, (x + dy * math.sin(ang), y - dy * math.cos(ang), zz))
        key(m, "rotation_euler", f0, (0.35, 0, ang), interp="CONSTANT")
        for q in range(f0, f1, 3):
            s = 1 if ((q - f0) // 3) % 2 else -1
            for i, w in ((0, 1), (1, -1)):
                key(a.shoulders[i], "rotation_euler", q, ((-0.98 if a is not jc else -1.08) + 0.06 * s * w * fuerza, 0, ab * w))
            key(m, "rotation_euler", q, (0.35 + 0.05 * s * fuerza, 0.09 * s * fuerza, ang), interp="LINEAR")
        if salta:
            for q in range(f0, f1 - 8, 9):
                for df, v in ((0, 0), (4, 0.16), (9, 0)):
                    key(a.root, "location", q + df, z0 + v, index=2)
                    key(m, "location", q + df, zz + v, index=2)

    def carrera(f0, f1):
        for q in range(f0, f1, 2):                          # rayas de la pista que se acercan
            for k, r in enumerate(rayas):
                t = (((q - f0) / 16 + k / 5) % 1.0) ** 2
                key(r, "location", q, (0, -0.032, 0.0 - 0.8 * t), interp="CONSTANT")
                key(r, "scale", q, (0.25 + 1.4 * t, 1, 0.2 + 1.5 * t), interp="CONSTANT")
        for q in range(f0, f1 + 12, 12):
            key(coche, "location", q, (0.42 * math.sin(q * 0.11), -0.05, -0.5))
            key(coche, "rotation_euler", q, (0, 0.1 * math.sin(q * 0.11 + 1), 0))

    def de_espaldas(f0):
        for a, x, m in ((ni, TV - 0.55, mk), (jc, TV + 0.55, mj)):
            d.sienta(a, f0, x, 0.2, PI, 0.42, "happy")
            for i in (0, 1):
                brazo(a, i, f0, (-1.0, 0, 0.3 if i == 0 else -0.3))

    adulto = False
    for f0, f1, name in SH:
        if name == "quince":
            adulto = True
        s = TAM[adulto or name == "quince"]
        d.BASE[jc], d.HZ[jc] = (s, s, s), 2.04 * s
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        key(puerta, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        con(despues if (adulto and name not in ("escribe",)) else antes, f0)
        if name == "hook":
            juega(ni, mk, f0, f1, KX, "happy", fuerza=1.8, salta=True)
            ni.face(f0, eyes="wide", mouth="shout")
            juega(jc, mj, f0, f1, JX, "smile", fuerza=0.6)
            jc.look(T(0.35), yaw=-0.7, dur=7)
            con(cab, f0)
            pl(f0, f1, (SA - 0.12, -2.6, 1.28), (SA - 0.08, 0.4, 1.14), (SA - 0.2, -2.15, 1.26), (SA - 0.14, 0.4, 1.14), lens=28)
        elif name == "cable":
            juega(ni, mk, f0, f1, KX, "happy", fuerza=1.4)
            juega(jc, mj, f0, f1, JX, "smile", fuerza=0.6)
            con(cab, f0)
            pl(f0, f1, (KX + 0.5, -2.75, 0.4), (KX + 0.42, -0.9, 0.5), (KX + 0.5, -2.35, 0.32), (KX + 0.42, -0.9, 0.52), lens=25)
        elif name == "gane":
            pon(ni, f0, KX, SY, 0.0, "grito", z=SEAT)
            pon(jc, f0, JX, SY, 0.0)
            juega(jc, mj, f0, f1, JX, "neutral", fuerza=0.3)
            jc.look(f0, yaw=-0.8, pitch=-0.12, dur=2)
            ni.arms(f0, "up", dur=4)
            d.salta(ni.root, f0, f1, 0.26, z=SEAT, paso=10)
            con(mk, f0, (KX, 0.05, 0.62))
            key(mk, "rotation_euler", f0, (0, 0, 0.4), interp="CONSTANT")
            pl(f0, f1, (SA + 0.05, -2.6, 1.25), (SA - 0.1, 0.6, 1.3), (SA - 0.05, -2.15, 1.25), (SA - 0.12, 0.6, 1.35), lens=29)
        elif name in ("tele1", "tele2"):
            de_espaldas(f0)
            carrera(f0, f1)
            con(aviso, f0)
            if name == "tele1":
                for q in range(f0 + 10, f1, 14):            # el aviso parpadea
                    for df, v in ((0, 1.0), (4, 1.12), (9, 1.0)):
                        key(aviso, "scale", q + df, (v, 1, v), interp="BEZIER")
                pl(f0, f1, (TV, -2.7, 1.8), (TV, 2.4, 1.5), (TV, -1.5, 1.8), (TV, 2.5, 1.7), lens=28)
            else:
                pl(f0, f1, (TV, -1.6, 1.7), (TV, 2.5, 1.55), (TV, -0.5, 1.6), (TV, 2.5, 1.5), lens=27)
        elif name == "crack":
            juega(jc, mj, f0, f1, JX, "neutral", fuerza=0.4)
            jc.face(f0, eyes="open", mouth="flat")
            juega(ni, mk, f0, f1, KX, "happy", fuerza=1.5)
            jc.look(f0, yaw=0.0, dur=1)
            jc.look(T(0.5), yaw=0.35, pitch=-0.15, dur=8)
            jc.look(T(1.2), yaw=-0.5, pitch=0.0, dur=8)
            cu(jc, f0, f1, JX, SY, 0.0, d=1.75, side=0.1, push=0.4, lens=30, z=d.z_sentado(jc, SEAT), baja=0.2)
        elif name == "gol":
            x0 = SA - 1.2
            ni.move(f0, f1 + 4, (SA - 1.0, -0.2, 0), (SA - 0.25, -1.9, 0), gait="run")
            ni.face(f0, "grito")
            for i in (0, 1):
                brazo(ni, i, f0 + 1, (0, 2.5 if i == 0 else -2.5, 0))
            juega(jc, mj, f0, f1, JX, "worried", fuerza=0.2)
            jc.look(f0, yaw=-0.7, dur=1)
            jc.look(T(0.3), yaw=0.3, dur=int(f1 - f0 - 12))
            pl(f0, f1, (SA - 0.2, -4.2, 1.4), (SA - 0.15, 0.0, 0.95), (SA, -3.9, 1.4), (SA, 0.0, 0.95), lens=29)
        elif name in ("seis", "seis2"):
            pon(ni, f0, KX, SY - 0.1, 0.12, "happy", z=SEAT)
            for q in range(f0, f1, 7):                      # el gesto del 67: una mano sube y la otra baja
                s7 = 1 if ((q - f0) // 7) % 2 else -1
                key(ni.shoulders[0], "rotation_euler", q, (-1.25 + 0.42 * s7, 0, 0))
                key(ni.shoulders[1], "rotation_euler", q, (-1.25 - 0.42 * s7, 0, 0))
                key(ni.neck, "rotation_euler", q, 0.12 * s7, index=1)
            juega(jc, mj, f0, f1, JX, "neutral", fuerza=0.3)
            if name == "seis":
                cu(ni, f0, f1, KX, SY - 0.1, 0.12, d=1.95, side=0.05, push=0.45, lens=28, z=SEAT, baja=0.28)
            else:
                ni.face(f0, "wow")
                jc.face(f0, "wow")
                jc.look(f0, yaw=-0.75, pitch=-0.15, dur=2)
                pl(f0, f1, (SA + 0.1, -2.35, 1.35), (SA, 0.55, 1.3), (SA + 0.12, -1.95, 1.35), (SA + 0.02, 0.55, 1.33), lens=29)
        elif name == "dias1":
            juega(jc, mj, f0, f1, JX, "happy", fuerza=1.5, salta=True)
            juega(ni, mk, f0, f1, KX, "happy", fuerza=1.8)
            for q in range(f0, f1, 6):                      # se empujan con el hombro
                key(ni.root, "rotation_euler", q, 0.16 * (1 if ((q - f0) // 6) % 2 else -0.4), index=1)
            con(cab, f0)
            pl(f0, f1, (SA + 0.5, -2.7, 1.4), (SA, 0.6, 1.05), (SA + 0.25, -2.4, 1.4), (SA, 0.6, 1.08), lens=29)
        elif name == "dias2":
            juega(jc, mj, f0, f1, JX - 0.1, "smile", fuerza=0.15)
            siente(ni, f0, KX + 0.12, SY + 0.12, 0.0, "sleep")
            key(ni.root, "rotation_euler", f0, 0.2, index=1, interp="CONSTANT")
            key(ni.neck, "rotation_euler", f0, 0.3, index=1, interp="CONSTANT")
            for i in (0, 1):
                brazo(ni, i, f0, (-0.7, 0, 0.3 if i == 0 else -0.3))
            con(mk, f0, (KX + 0.2, 0.0, 0.78))
            jc.look(f0, yaw=-0.6, pitch=0.2, dur=2)
            pl(f0, f1, (SA + 0.35, -1.9, 1.35), (SA + 0.02, 0.6, 1.08), (SA + 0.3, -1.55, 1.32), (SA + 0.04, 0.6, 1.1), lens=30)
        elif name == "verdad":
            juega(jc, mj, f0, f1, JX, "sheepish", fuerza=0.15)
            juega(ni, mk, f0, f1, KX, "happy", fuerza=1.2)
            jc.look(f0, yaw=-0.5, dur=1)
            jc.look(T(0.35), yaw=-0.35, pitch=0.35, dur=7)
            cu(jc, f0, f1, JX, SY, 0.0, d=1.7, side=0.15, push=0.3, lens=30, z=d.z_sentado(jc, SEAT), baja=0.2)
        elif name == "enchufe":
            juega(ni, mk, f0, f1, KX, "happy", fuerza=1.2)
            con(cab, f0)
            pl(f0, f1, (KX + 0.95, -2.05, 0.5), (KX + 0.5, -1.1, 0.12), (KX + 0.85, -1.75, 0.38), (KX + 0.52, -1.12, 0.12), lens=32)
        elif name in ("quince", "mudas"):
            if name == "quince":
                jc.move(f0, f1, (SA + 1.7, -0.75, 0), (SA + 0.2, -0.75, 0), gait="walk")
                jc.face(f0, "determined")
                for q in range(f0, f1):
                    for i in (0, 1):
                        brazo(jc, i, q, (-1.3, 0, 0.15 if i == 0 else -0.15))
                key(cerr, "rotation_euler", f0, (0, 0, -PI / 2), interp="CONSTANT")
                con(cerr, f0, (SA + 1.7 - 0.62, -0.75, 0.98))
                key(cerr, "location", f0, (SA + 1.7 - 0.62, -0.75, 0.98), interp="LINEAR")
                key(cerr, "location", f1 - 1, (SA + 0.2 - 0.62, -0.75, 0.98), interp="LINEAR")
                pl(f0, f1, (SA + 0.5, -4.6, 1.6), (SA + 0.45, 0, 1.05), (SA + 0.1, -4.3, 1.6), (SA + 0.1, 0, 1.05), lens=29)
            else:
                pon(jc, f0, SA, -0.3, 0.0, "sad")
                pose(jc, f0, "jarras")
                jc.look(f0, yaw=-0.7, pitch=-0.1, dur=1)
                jc.look(T(0.2), yaw=0.7, pitch=-0.1, dur=14)
                pl(f0, f1, (SA + 0.2, -2.9, 1.55), (SA, 0, 1.35), (SA + 0.15, -2.6, 1.55), (SA, 0, 1.38), lens=29)
        elif name == "caja":
            con(caja, f0, (SA, -0.75, 0))
            con(mm, f0, (SA + 0.03, -0.75, 0.24))
            key(mm, "rotation_euler", f0, (0.1, 0.12, 0.5), interp="CONSTANT")
            pon(jc, f0, SA, 0.12, 0.0, "neutral", z=-0.12)
            key(jc.root, "rotation_euler", f0, 0.18, index=0, interp="CONSTANT")
            jc.look(f0, pitch=0.35, dur=1)
            jc.face(T(0.7), "wow")
            for i in (0, 1):
                brazo(jc, i, f0, (-1.1, 0, 0))
            pl(f0, f1, (SA + 0.25, -2.35, 2.2), (SA, -0.45, 0.72), (SA + 0.12, -1.75, 2.0), (SA, -0.5, 0.66), lens=29)
        elif name == "saca":
            pon(jc, f0, SA, 0.1, 0.0, "wow")
            for i in (0, 1):
                brazo(jc, i, f0, (-0.8, 0, 0.3 if i == 0 else -0.3))
                brazo(jc, i, T(0.02), (-1.15, 0, 0.6 if i == 0 else -0.6), dur=8)
            con(mm, f0, (SA, -0.52, 0.85))
            key(mm, "location", T(0.05), (SA, -0.52, 0.85))
            key(mm, "location", T(0.32), (SA, -0.5, 0.98))
            key(mm, "rotation_euler", f0, (1.15, 0, 0), interp="CONSTANT")
            jc.look(f0, pitch=0.2, dur=1)
            pl(f0, f1, (SA + 0.15, -2.35, 1.5), (SA, -0.1, 1.34), (SA + 0.1, -1.95, 1.48), (SA, -0.1, 1.34), lens=29)
        elif name in ("nota", "nota2"):
            con(hj, f0, (SA, -1.0, 1.35))
            con(mm, f0, (SA + 0.03, -0.9, 0.98))
            key(mm, "rotation_euler", f0, (1.2, 0, 0), interp="CONSTANT")
            if name == "nota":
                key(hj, "rotation_euler", f0, (0, 0, 1.4), interp="BEZIER")
                key(hj, "rotation_euler", T(0.3), (0, 0, 0.05), interp="BEZIER")
                pl(f0, f1, (SA + 0.12, -2.55, 1.42), (SA, -0.8, 1.32), (SA + 0.08, -2.3, 1.4), (SA, -0.8, 1.32), lens=33)
            else:
                key(hj, "rotation_euler", f0, (0, 0, 0.02), interp="CONSTANT")
                pl(f0, f1, (SA, -2.35, 1.3), (SA, -0.9, 1.2), (SA, -2.15, 1.3), (SA, -0.9, 1.2), lens=33)
        elif name == "lee":
            con(hj, f0, (SA, -1.0, 1.35))
            key(hj, "rotation_euler", f0, (0, 0, 0.02), interp="CONSTANT")
            pl(f0, f1, (SA, -2.5, 1.3), (SA, -0.9, 1.2), (SA, -2.3, 1.3), (SA, -0.9, 1.2), lens=33)
        elif name == "escribe":
            hx, hy = SA + 0.58, -1.0                          # el niño, de rodillas en el tapete, junto a la punta del cable
            pon(ni, f0, hx, hy + 0.35, 0.1, "smile", z=-0.42)
            for hp in ni.hips:
                key(hp, "rotation_euler", f0, (1.45, 0, 0), interp="CONSTANT")
            key(ni.root, "rotation_euler", f0, 0.3, index=0, interp="CONSTANT")
            ni.look(f0, pitch=0.35, dur=1)
            con(hs, f0, (hx, hy - 0.1, 0.05))
            key(hs, "rotation_euler", f0, (-PI / 2, 0, 0), interp="CONSTANT")
            brazo(ni, 0, f0, (-0.7, 0, 0.1))
            con(lap, f0, (hx + 0.12, hy - 0.05, 0.07))
            key(lap, "rotation_euler", f0, (0.35, 0.35, 0), interp="CONSTANT")
            for q in range(f0, f1, 3):
                sq = 1 if ((q - f0) // 3) % 2 else -1
                key(ni.shoulders[1], "rotation_euler", q, (-0.75, 0, 0.07 * sq))
                key(lap, "location", q, (hx + 0.12 + 0.03 * sq, hy - 0.05, 0.07))
            con(cab, f0)
            con(mk, f0, (KX - 0.05, 0.1, 0.62))
            pl(f0, f1, (SA + 0.6, -2.95, 1.1), (SA + 0.42, -0.75, 0.45), (SA + 0.55, -2.6, 1.05), (SA + 0.42, -0.75, 0.48), lens=30)
        elif name == "llora":
            pon(jc, f0, SA, -0.1, 0.0, "sad")
            jc.look(f0, pitch=0.22, dur=1)
            jc.look(T(0.7), pitch=0.0, dur=10)
            jc.face(T(0.75), "smile")
            for i in (0, 1):
                brazo(jc, i, f0, (-1.1, 0, 0.62 if i == 0 else -0.62))
            con(mm, f0, (SA, -0.6, 0.9))
            key(mm, "rotation_euler", f0, (0.7, 0, 0), interp="CONSTANT")
            cu(jc, f0, f1, SA, -0.1, 0.0, d=1.75, side=0.1, push=0.45, lens=30, baja=0.2)
        elif name == "movil":
            d.sienta(jc, f0, SA + 0.1, SY, 0.0, SEAT, "smile")
            brazo(jc, 1, f0, (-1.3, 0, -0.68))
            brazo(jc, 0, f0, (-1.3, 0, 0.68))
            con(tel, f0, (SA + 0.1, SY - 0.56, 1.1))
            key(tel, "scale", f0, (0.36,) * 3, interp="CONSTANT")
            key(tel, "rotation_euler", f0, (-0.25, 0, PI), interp="CONSTANT")
            jc.look(f0, pitch=0.18, dur=1)
            con(mm, f0, (SA - 0.55, 0.45, 0.62))
            key(mm, "rotation_euler", f0, (0, 0, 0.5), interp="CONSTANT")
            pl(f0, f1, (SA + 0.35, -1.95, 1.5), (SA + 0.03, 0.5, 1.28), (SA + 0.3, -1.6, 1.48), (SA + 0.03, 0.5, 1.3), lens=30)
        elif name == "pantalla":
            con(tel, f0, (SA, -0.6, 1.3))
            key(tel, "rotation_euler", f0, (0, 0.03, 0.06), interp="CONSTANT")
            for o, t in ((bur, 0.22), (bu2, 0.95)):
                key(o, "scale", f0, (0, 0, 0), interp="CONSTANT")
                for df, v in ((0, 0.2), (4, 1.2), (7, 1.0)):
                    key(o, "scale", T(t) + df, (v, 1, v), interp="LINEAR" if df < 7 else "CONSTANT")
            pl(f0, f1, (SA + 0.02, -1.9, 1.32), (SA, -0.6, 1.3), (SA + 0.02, -1.7, 1.31), (SA, -0.6, 1.29), lens=33)
        elif name == "toc":
            d.sienta(jc, f0, SA + 0.1, SY, 0.0, SEAT, "wow")
            jc.look(f0, yaw=0.0, dur=1)
            jc.look(T(0.12), yaw=0.95, dur=5)
            pl(f0, f1, (SA + 0.35, -2.0, 1.45), (SA + 0.15, 0.6, 1.28), (SA + 0.35, -1.75, 1.45), (SA + 0.18, 0.6, 1.3), lens=30)
        elif name in ("abre", "alto", "alto2"):
            gx, gy, jx, jy = SA + 2.5, 2.2, SA + 1.5, 1.75
            key(puerta, "rotation_euler", f0, (0, 0, 0 if name == "abre" else 1.75), interp="BEZIER")
            if name == "abre":
                key(puerta, "rotation_euler", T(0.25), (0, 0, 1.75), interp="CONSTANT")
                pon(gr, T(0.1), gx, gy + 0.25, 0.0, "happy")
                pose(gr, T(0.1), "jarras")
                pl(f0, f1, (SA + 2.35, -1.0, 0.7), (gx, 2.4, 1.15), (SA + 2.35, -0.5, 0.7), (gx, 2.4, 1.3), lens=28)
            else:
                pon(gr, f0, gx, gy, -0.75, "happy")
                pon(jc, f0, jx, jy, 0.75, "wow")
                gr.look(f0, yaw=-0.15, pitch=0.28, dur=1)
                jc.look(f0, yaw=0.2, pitch=0.1 if name == "alto" else -0.4, dur=1)
                if name == "alto":
                    jc.look(T(0.2), yaw=0.2, pitch=-0.4, dur=16)
                    pl(f0, f1, (SA + 1.9, -1.9, 1.35), (SA + 2.0, 1.9, 1.1), (SA + 1.9, -1.75, 1.6), (SA + 2.0, 1.9, 1.4), lens=29)
                else:
                    brazo(gr, 0, f0, (-0.3, 0, 0))
                    gr.place(f0, (gx, gy, 0), yaw=-1.05)
                    pon(jc, f0, SA + 1.62, 1.72, 0.55, "worried")
                    brazo(gr, 0, T(0.1), (-1.72, 0, 0.1), dur=6)      # le pone la mano en la cabeza
                    jc.face(f0, "worried")
                    pl(f0, f1, (SA + 1.95, -1.15, 1.75), (SA + 2.05, 2.0, 1.55), (SA + 1.97, -0.9, 1.75), (SA + 2.05, 2.0, 1.57), lens=29)
        elif name in ("toma", "toma2", "jala", "jala2", "gano", "fin"):
            G0 = KX - 0.16
            if name == "toma":
                juega(gr, mg, f0, f1, G0, "smile", fuerza=0.1)
                gr.look(f0, yaw=0.55, dur=2)
                d.sienta(jc, f0, JX + 0.1, SY, 0.0, SEAT, "happy")
                jc.look(f0, yaw=-0.6, dur=2)
                brazo(gr, 1, f0, (-1.0, 0, 0))
                brazo(gr, 1, T(0.1), (-1.15, 0, 0.5), dur=7)
                con(mm, f0, (SA - 0.1, 0.05, 1.05))
                key(mm, "location", T(0.1), (SA - 0.1, 0.05, 1.05))
                key(mm, "location", T(0.5), (SA + 0.16, -0.02, 1.08))
                key(mm, "rotation_euler", f0, (0.6, 0, 0.2), interp="CONSTANT")
                pl(f0, f1, (SA + 0.1, -2.75, 1.45), (SA, 0.6, 1.22), (SA + 0.06, -2.4, 1.45), (SA, 0.6, 1.24), lens=29)
            elif name == "toma2":
                juega(jc, mm, f0, f1, JX, "happy", fuerza=0.5)
                con(cabj, f0)
                juega(gr, mg, f0, f1, G0, "sheepish", fuerza=0.2)
                gr.look(f0, yaw=0.3, dur=2)
                cu(jc, f0, f1, JX, SY, 0.0, d=1.8, side=-0.15, push=0.3, lens=29, z=d.z_sentado(jc, SEAT), baja=0.3)
            elif name in ("jala", "jala2"):
                d.sienta(jc, f0, JX + 0.12, SY, 0.0, SEAT, "neutral" if name == "jala" else "wow")
                brazo(jc, 0, f0, (-1.05, 0, 0.6))
                con(mm, f0, (JX + 0.06, 0.16, 0.9))
                key(mm, "rotation_euler", f0, (0.3, 0, 0), interp="CONSTANT")
                siente(gr, f0, G0 - 0.08, SY + 0.1, 0.0, "smile")
                gr.look(f0, yaw=-0.5, pitch=-0.12, dur=1)
                xq, yq = JX + 0.42, SY - 0.6
                if name == "jala":
                    brazo(jc, 1, f0, (-0.7, 0, 0))
                    brazo(jc, 1, T(0.1), (-1.75, 0, 0), dur=14)
                    con(cola, f0, (xq, yq, 0.75))
                    key(cola, "location", T(0.1), (xq, yq, 0.75))
                    key(cola, "location", T(0.58), (xq, yq, 1.42))
                    jc.look(f0, yaw=0.15, pitch=0.3, dur=1)
                    jc.look(T(0.3), yaw=0.25, pitch=0.0, dur=9)
                    pl(f0, f1, (SA + 0.35, -2.2, 1.4), (SA + 0.35, 0.5, 1.15), (SA + 0.4, -1.95, 1.4), (SA + 0.42, 0.5, 1.2), lens=30)
                else:
                    brazo(jc, 1, f0, (-1.75, 0, 0))
                    con(cola, f0, (xq, yq, 1.42))
                    jc.look(f0, yaw=0.2, dur=1)
                    jc.look(T(0.45), yaw=-0.6, dur=6)
                    pl(f0, f1, (SA + 0.62, -1.45, 1.42), (SA + 0.6, 0.5, 1.33), (SA + 0.62, -1.2, 1.42), (SA + 0.6, 0.5, 1.34), lens=30)
            elif name == "gano":
                juega(gr, mg, f0, f1, G0, "smile", fuerza=0.3)
                gr.look(f0, yaw=0.0, dur=1)
                gr.look(T(0.25), yaw=0.4, pitch=0.12, dur=7)
                gr.face(T(1.0), "happy")
                juega(jc, mm, f0, f1, JX, "wow", fuerza=0.1)
                cu(gr, f0, f1, G0, SY - 0.33, 0.0, d=2.25, side=0.1, push=0.4, lens=30, z=d.z_sentado(gr, SEAT), baja=0.22)
            else:                                          # mismo encuadre del principio, con los papeles cambiados
                juega(jc, mm, f0, f1, JX, "grito", fuerza=1.8, salta=True)
                jc.face(f0, "happy")
                juega(gr, mg, f0, f1, G0, "happy", fuerza=0.8)
                gr.look(T(0.3), yaw=0.55, pitch=0.12, dur=8)
                con(cabj, f0)
                pl(f0, f1, (SA + 0.2, -2.55, 1.35), (SA, 0.55, 1.18), (SA + 0.1, -3.2, 1.4), (SA, 0.55, 1.12), lens=29)
        else:
            raise ValueError("plano sin escena: " + name)

    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    for l in tl["lines"]:
        if l["id"] in ("h1", "h2"):
            ni.track.gritos.append((l["f0"] + 1, l["f1"] + 1, 1.0 if l["id"] == "h1" else 0.7, "grito"))
    quien = {"j1": jc, "j2": jc, "h1": ni, "h2": ni, "a1": gr, "a2": gr}
    d.cierra(END, quien, tl["lines"], ("sal_luz", "tel_luz"), (puerta, coche, bur, bu2) + tuple(rayas))
    q15 = next(f0 for f0, _, n in SH if n == "quince")
    esc = next((f0, f1) for f0, f1, n in SH if n == "escribe")
    for o in bpy.data.objects:                              # antes: sol de vacaciones; después: tarde dorada
        if o.type == "LIGHT" and o.name.startswith("sal_luz"):
            e, c = o.data.energy * 0.74, tuple(o.data.color)
            for f, k, col in ((1, 1.0, c), (q15, 0.86, (1.0, 0.8, 0.58)), (esc[0], 1.0, c), (esc[1], 0.86, (1.0, 0.8, 0.58))):
                key(o.data, "energy", f, e * k, interp="CONSTANT")
                key(o.data, "color", f, col, interp="CONSTANT")
    return END
