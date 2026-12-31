"""YA NOS VAMOS. Sala de la tía (180) con puerta abierta y ventana; recuerdo (460). Pista: mamá lleva las fotos en la mano desde el primer plano, y la vecina espía por la ventana."""
import json, math, os, random
import bpy
import isla_hogar as HO
from isla_hogar import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
RE = 460
R2.OUTFITS["tia"] = dict(R2.OUTFITS["lina"], shirt=("vest", "#1fa89a", "#fff3d6", "#ffd23f"), sleeve=("plain", "#1fa89a"), short_sleeve=False,
                         pants=("formal", "#5a3a6e"), shoe="#ffd23f", hair=("buns", "#b5482a"))
R2.OUTFITS["vecina"] = dict(R2.OUTFITS["vale"], shirt=("dress", "#8a4fd0", "#ffffff", "#ffd23f"), sleeve=("plain", "#8a4fd0"), hair=("buns", "#3a2418"))
R2.OUTFITS["hijo_jc"] = dict(R2.OUTFITS["nico"], skin="#8d5a3b", shirt=("stripes", "#2eae5a", "#ffffff"), sleeve=("stripes", "#2eae5a", "#ffffff"),
                             hair=("curly", "#17100c"), pants=("shorts", "#ff9f1c"))
VX, VZ = -1.55, 2.0                                                    # la ventana grande


def set_ventana():
    """Ventana de verdad en la sala: detrás cambian el día, la noche, la nieve y el dinosaurio."""
    g = empty("ventana", (SA + VX, 3.02, VZ))
    W, H = 1.7, 1.5
    for q in (-1, 1):
        box("ve_l", (0.1, 0.16, H + 0.2), (W / 2 * q, -0.05, 0), "#ffffff", g, bevel=0.02)
        box("ve_h", (W + 0.2, 0.16, 0.1), (0, -0.05, H / 2 * q), "#ffffff", g, bevel=0.02)
        box("ve_c", (0.3, 0.06, H + 0.3), ((W / 2 + 0.16) * q, -0.14, 0), P("#ff8a5c", 0.85), g, bevel=0.03)
    box("ve_r", (W + 0.5, 0.36, 0.08), (0, -0.16, -H / 2 - 0.08), "#ffffff", g, bevel=0.02)
    C.area_light("ve_luz", (SA + VX + 0.3, 3.45, VZ + 0.95), 0.9, 26, "#fff0dc", rot=(-0.55, 0, 0))
    cielos = {}
    for k, c, f in (("dia", "#7fd0ff", 0.75), ("noche", "#1a1f5c", 0.7), ("nieve", "#8fb4e8", 0.7), ("dino", "#ffb067", 0.8)):
        o = empty("ci_" + k, (0, 2.6, 0.1), g)
        o["s0"] = 2.3
        box("ci", (W, 0.03, H), (0, 0.0, 0), C.glow(c, f), o)
        if k == "dia":
            sphere("ci_s", 0.18, (0.5, -0.02, 0.45), C.glow("#ffe14d", 1.6), o, scale=(1, 0.05, 1), seg=20)
            for x, z in ((-0.4, 0.4), (0.15, 0.2)):
                sphere("ci_n", 0.14, (x, -0.02, z), C.glow("#ffffff", 1.0), o, scale=(1.8, 0.05, 0.7), seg=16)
        if k == "noche":
            sphere("ci_l", 0.2, (0.45, -0.02, 0.4), C.glow("#fff3c4", 1.5), o, scale=(1, 0.05, 1), seg=22)
            sphere("ci_l2", 0.17, (0.53, -0.03, 0.46), C.glow("#1a1f5c", 0.7), o, scale=(1, 0.05, 1), seg=22)
        if k in ("noche", "nieve"):
            rr = random.Random(4)
            for _ in range(16):
                sphere("ci_e", 0.018 if k == "noche" else 0.035, (rr.uniform(-0.8, 0.8), -0.02, rr.uniform(-0.6, 0.7)), C.glow("#ffffff", 1.8), o, seg=8)
        if k in ("dia", "dino"):
            sphere("ci_c", 0.7, (-0.3, -0.005, -1.15), C.glow("#3fc25a" if k == "dia" else "#7a4a2a", 0.8), o, scale=(1.5, 0.02, 1), seg=26)
        if k == "dino":
            box("ci_v", (0.7, 0.012, 0.7), (0.55, -0.016, -0.55), C.glow("#5a2f2a", 0.8), o, rot=(0, PI / 4, 0))
            sphere("ci_la", 0.1, (0.55, -0.03, -0.08), C.glow("#ff4a1e", 2.2), o, scale=(1.2, 0.1, 0.8), seg=14)
        cielos[k] = o
    return g, cielos


def dino():
    """Dinosaurio de bloques que mete la cabeza por la ventana."""
    g = empty("dino", FAR)
    g["s0"] = 1.0
    v, v2 = P("#4cbf57", 0.45), P("#c9efae", 0.5)
    cab = empty("di_cab", (0, 0, 0), g)
    box("di_c", (0.95, 0.9, 0.6), (0, 0, 0.12), v, cab, bevel=0.1)
    box("di_h", (0.78, 0.62, 0.36), (0, -0.62, 0.04), v, cab, bevel=0.09)
    man = empty("di_man", (0, 0.1, -0.16), cab)
    box("di_m", (0.72, 1.1, 0.16), (0, -0.48, -0.08), v2, man, bevel=0.05)
    box("di_l", (0.4, 0.7, 0.05), (0, -0.52, 0.02), P("#ff6f91", 0.35), man, bevel=0.02)
    for q in (-1, 1):
        sphere("di_o", 0.17, (0.27 * q, -0.4, 0.46), P("#ffffff", 0.15), cab, seg=26)
        sphere("di_p", 0.095, (0.25 * q, -0.53, 0.47), P("#15161d", 0.1), cab, seg=20)
        sphere("di_b", 0.032, (0.285 * q, -0.615, 0.51), C.glow("#ffffff", 1.5), cab, seg=10)
        sphere("di_n", 0.045, (0.17 * q, -0.93, 0.15), P("#2f7d3a", 0.6), cab, seg=12)
        for k in range(4):
            box("di_d", (0.07, 0.05, 0.11), (0.32 * q - 0.0, -0.5 - 0.13 * k, -0.15), "#ffffff", cab, bevel=0.015)
    for k in range(3):
        box("di_d2", (0.08, 0.05, 0.11), (-0.18 + 0.18 * k, -0.9, -0.15), "#ffffff", cab, bevel=0.015)
        box("di_cr", (0.1, 0.22, 0.22), (0, 0.3 - 0.3 * k, 0.48), P("#ff8a3d", 0.45), cab, rot=(PI / 4, 0, 0), bevel=0.03)
    box("di_cu", (0.7, 1.2, 0.6), (0, 0.85, -0.05), v, cab, bevel=0.1)
    return g, man


def foto(name, k, parent, loc=(0, 0, 0)):
    """Foto cuadrada de JC niño: diente, dibujo, bebé o medalla."""
    f = empty(name, loc, parent)
    box("fo_m", (0.46, 0.016, 0.54), (0, 0, 0), "#ffffff", f, bevel=0.012)
    box("fo_f", (0.39, 0.01, 0.39), (0, -0.01, 0.04), P(("#8fd6ff", "#ffe08a", "#ffc2d9", "#bdf0c0")[k % 4], 0.6), f)
    piel, pelo = P("#7a4427", 0.5), P("#1b120d", 0.8)
    sphere("fo_p", 0.125, (0, -0.012, 0.075), pelo, f, scale=(1, 0.05, 1), seg=20)
    sphere("fo_c", 0.12, (0, -0.02, 0.05), piel, f, scale=(1, 0.06, 0.95), seg=22)
    box("fo_t", (0.2, 0.012, 0.09), (0, -0.018, -0.105), P("#8d929c", 0.6), f, bevel=0.01)
    for q in (-1, 1):
        sphere("fo_o", 0.028, (0.045 * q, -0.03, 0.07), "#ffffff", f, scale=(1, 0.1, 1.2), seg=12)
        sphere("fo_u", 0.015, (0.045 * q, -0.034, 0.068), "#15161d", f, scale=(1, 0.1, 1.2), seg=10)
    sphere("fo_b", 0.05, (0, -0.029, 0.0), "#5a0f14", f, scale=(1, 0.06, 0.5), seg=16)
    if k % 4 == 0:
        box("fo_d", (0.026, 0.006, 0.026), (0.004, -0.036, 0.014), "#ffffff", f, bevel=0.004)
    if k % 4 == 1:
        box("fo_h", (0.17, 0.01, 0.13), (0.1, -0.036, -0.1), "#ffffff", f, bevel=0.004, rot=(0, 0.2, 0))
        sphere("fo_s", 0.03, (0.1, -0.044, -0.1), "#ff7b1c", f, scale=(1, 0.1, 1), seg=12)
    if k % 4 == 3:
        cyl("fo_me", 0.04, 0.01, (0, -0.034, -0.1), P("#ffd23f", 0.2), f, rot=(PI / 2, 0, 0), verts=20)
    return f


def set_recuerdo():
    """Fondo cálido con las fotos gigantes de lo que mamá contaba."""
    g = empty("recuerdo", (RE, 0, 0))
    box("re_f", (40, 0.1, 30), (0, 6, 4), C.glow("#f0954a", 0.42), g)
    box("re_p", (40, 26, 0.1), (0, 0, -0.05), P("#c9692f", 0.8), g)
    rr = random.Random(3)
    co = []
    for k in range(18):
        c = empty(f"re_co{k}", (rr.uniform(-4, 4), rr.uniform(3.2, 5.2), rr.uniform(0.6, 6)), g)
        m = C.glow(("#ff7e9d", "#fff3c4", "#ffd25a")[k % 3], 0.8)
        s = rr.uniform(0.09, 0.2)
        for q in (-1, 1):
            sphere("re_c", s, (0.62 * s * q, 0, 0.3 * s), m, c, scale=(1, 0.3, 1), seg=14)
        box("re_c2", (1.55 * s, 0.4 * s, 1.55 * s), (0, 0, -0.35 * s), m, c, rot=(0, PI / 4, 0), bevel=0.2 * s)
        co.append(c)
    fs = []
    for k in range(4):
        f = foto(f"gig{k}", k, g)
        f["s0"] = 1.0
        fs.append(f)
    C.area_light("re_luz", (RE - 1.8, -4.2, 4.2), 3.5, 130, "#fff0d8", rot=(0.85, 0, -0.38))
    return fs, co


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
    # la ventana y los afiches viejos de la sala estorban a la nueva
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in ("ven_m", "ven", "ven_c", "af", "af_e"):
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.name.startswith("cu_") and abs(o.location.x + 0.8) < 0.05:
            bpy.data.objects.remove(o, do_unlink=True)
    pared = next(o for o in bpy.data.objects if o.name.startswith("sal_pared+Y"))
    mp, gp = pared.data.materials[0], pared.parent
    bpy.data.objects.remove(pared, do_unlink=True)
    x0, x1, z0, z1 = VX - 0.85, VX + 0.85, VZ - 0.75, VZ + 0.75
    for a, b, c, e in ((-3.7, x0, 0, 3.4), (x1, 3.7, 0, 3.4), (x0, x1, 0, z0), (x0, x1, z1, 3.4)):
        box("sal_muro", (b - a, 0.2, e - c), ((a + b) / 2, 3.2, (c + e) / 2), mp, gp)
    ven, cielos = set_ventana()
    di, man = dino()
    gig, cors = set_recuerdo()
    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    ma = R2.make("maestra", FAR, scale=1.05, name="Mama")
    ti = R2.make("tia", FAR, scale=1.02, name="Tia")
    ve = R2.make("vecina", FAR, scale=0.8, name="Vecina")
    hi = R2.make("hijo_jc", FAR, scale=0.62, name="Hijo")
    avs = (jc, jn, ma, ti, ve, hi)

    bol = empty("bolso", FAR)                                         # el bolso de «ya nos vamos»
    bol["s0"] = 1.0
    box("bo", (0.46, 0.2, 0.34), (0, 0, 0), P("#ffb52e", 0.45), bol, bevel=0.06)
    box("bo_t", (0.48, 0.22, 0.14), (0, 0, 0.12), P("#e88a12", 0.45), bol, bevel=0.05)
    torus("bo_a", 0.17, 0.022, (0, 0, 0.2), "#a85f0c", bol, rot=(PI / 2, 0, 0))
    sphere("bo_b", 0.03, (0, -0.12, 0.07), P("#ffffff", 0.2), bol, seg=12)
    fot = empty("fotos", FAR)                                         # la tira de fotos doblada (pista)
    fot["s0"] = 0.62
    foto("fot0", 0, fot)
    foto("fot1", 1, fot, (0.07, 0.025, 0.05)).rotation_euler = (0, 0.18, 0)
    pan = empty("pantalla", FAR)                                      # la lámpara que le queda de sombrero
    pan["s0"] = 1.0
    bpy.ops.mesh.primitive_cone_add(radius1=0.5, radius2=0.3, depth=0.46, vertices=40)
    co = bpy.context.object
    co.parent, co.location = pan, (0, 0, 0.23)
    co.data.materials.append(C.glow("#ffe2a0", 0.7))
    on = empty("pan_on", (0, 0, 0), pan)
    on["s0"] = 1.0
    bpy.ops.mesh.primitive_cone_add(radius1=0.505, radius2=0.305, depth=0.45, vertices=40)
    co = bpy.context.object
    co.parent, co.location = on, (0, 0, 0.23)
    co.data.materials.append(C.glow("#ffd25a", 2.2))
    for z, r in ((0.01, 0.5), (0.45, 0.3)):
        torus("pan_r", r, 0.022, (0, 0, z), "#e8322e", pan)
    abr = empty("abrigo", FAR)                                        # el abrigo colgado del brazo
    abr["s0"] = 1.0
    box("ab", (0.42, 0.12, 0.62), (0, 0, -0.3), P("#d9534a", 0.9), abr, bevel=0.05)
    for q in (-1, 1):
        box("ab_m", (0.13, 0.11, 0.5), (0.25 * q, 0, -0.27), P("#b83a33", 0.9), abr, bevel=0.04, rot=(0, -0.14 * q, 0))
        sphere("ab_b", 0.025, (0, -0.07, -0.2 - 0.12 * (q + 1)), P("#ffd23f", 0.3), abr, seg=10)
    alm = empty("almohada", FAR)
    alm["s0"] = 1.0
    sphere("al", 0.36, (0, 0, 0), P("#ffffff", 0.85), alm, scale=(1.15, 0.42, 0.78), seg=30)
    for q in (-1, 1):
        for w in (-1, 1):
            sphere("al_e", 0.085, (0.33 * q, 0, 0.2 * w), P("#ffffff", 0.85), alm, scale=(1, 0.6, 1), seg=14)
        torus("al_r", 0.2, 0.012, (0.0, -0.105, 0.0), "#5b98ec", alm, rot=(PI / 2, 0, 0))
    tel = empty("tela", FAR)                                          # telarañas de tanto esperar
    tel["s0"] = 1.0
    for k in range(6):
        cyl("te", 0.004, 0.44, (0.2 * math.cos(k * PI / 6), 0, 0.2 * math.sin(k * PI / 6)), "#ffffff", tel, rot=(0, PI / 2 - k * PI / 6, 0), verts=6)
    for r in (0.1, 0.2, 0.3):
        torus("te_r", r * 0.7, 0.004, (0, 0, 0), "#ffffff", tel, rot=(PI / 2, 0, 0), major=12, minor=5)
    nie = []
    rr = random.Random(12)
    for k in range(22):
        o = sphere(f"nie{k}", 0.035, FAR, C.glow("#ffffff", 1.2), None, seg=10)
        o["s0"] = 1.0
        nie.append((o, rr.uniform(-1.9, 1.7), rr.uniform(0.2, 1.9), rr.uniform(0.8, 3.2)))
    zz = []
    for k in range(3):
        o = empty(f"zz{k}", FAR)
        o["s0"] = 1.0
        C.text("z", "Z", (0, 0, 0), 0.3 + 0.08 * k, "#5b6cff", o, depth=0.03)
        zz.append(o)
    globo = empty("globo", FAR)                                       # la vecina en la imaginación
    globo["s0"] = 1.0

    props = [antes, despues, di, bol, fot, pan, on, abr, alm, tel] + list(cielos.values()) + [n[0] for n in nie] + zz + gig
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl, cu = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu
    L = lambda x: SA + x
    WY = 3.95                                                          # la vecina, asomada dentro del marco

    def cielo(f, k):
        con(cielos[k], f)

    def espia(f0, f1, sube=True, cara="wow", dx=0.3):
        """La vecina asoma los ojos en la ventana."""
        z = VZ - 0.75 - d.HZ[ve] + 0.12
        pon(ve, f0, L(VX + dx), WY, 0.15, cara, z=z)
        if sube:
            for q in range(f0, f1, 14):
                key(ve.root, "location", q, (L(VX + dx), WY, z + (0.1 if ((q - f0) // 14) % 2 else -0.06)), interp="BEZIER")
        ve.look(f0, yaw=0.3, dur=1)

    def charla(a, b, f0, f1, xa, ya, xb, yb):
        """Dos que no paran de hablar: manos y cabezas en movimiento."""
        for k, (o, x, y, w) in enumerate(((a, xa, ya, 1), (b, xb, yb, -1))):
            pon(o, f0, x, y, 0.75 * w, ("laugh", "happy")[k])
            s = 1
            for q in range(f0, f1, 7):
                n = (q - f0) // 7
                brazo(o, 0 if w > 0 else 1, q, (-1.15 + 0.4 * (1 if (n + k) % 2 else -1), 0, -0.15 * w), dur=6)
                o.face(q, ("laugh", "happy", "wow", "laugh")[(n + k) % 4]) if n % 2 == 0 else None

    def bolsa(f, a, x, y, lado=1):
        con(bol, f, (x + 0.72 * lado, y - 0.12, 0.62))

    def lampara(f, a, x, y, luz=False):
        con(pan, f, (x, y, d.HZ[a] + 0.17))
        if luz:
            con(on, f)

    def nieva(f0, f1):
        for o, x, y, z in nie:
            key(o, "scale", f0, (1, 1, 1), interp="CONSTANT")
            key(o, "location", f0, (L(x), y - 0.6, z), interp="LINEAR")
            key(o, "location", f1 - 1, (L(x + 0.35), y - 1.0, max(0.04, z - 0.9)), interp="LINEAR")

    A = J["at"]
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    luego = ("veinte", "pregunta", "deti", "doshoras", "cinco", "vecina", "ahora", "despide", "almohada", "fin")

    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        con(despues if name in luego else antes, f0)
        cielo(f0, {"noche": "noche", "nieve": "nieve", "dino": "dino", "mueble": "noche", "mueble2": "noche", "ya": "nieve", "segundito": "nieve", "fin": "noche"}.get(name, "dia"))
        key(man, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        if name in ("uno", "despide"):                                # el mismo plano, veinte años después
            quien, nino = (ma, jn) if name == "uno" else (jc, hi)
            x, y = L(0.1), -0.1
            pon(quien, f0, x, y, -0.3, "happy")
            brazo(quien, 1, f0, (-2.6, 0, 0.2))
            for k, q in enumerate(range(f0, f1, 5)):
                key(quien.shoulders[1], "rotation_euler", q, (-2.6, 0, 0.2 + (0.32 if k % 2 else -0.12)), interp="BEZIER")
            bolsa(f0, quien, x, y, -1 if name == "uno" else -0.78)
            pon(nino, f0, L(-1.2), -0.55, 0.35, "happy" if name == "uno" else "neutral")
            nino.look(f0, yaw=0.45, pitch=-0.2, dur=1)
            if name == "uno":
                for k, q in enumerate(range(f0, f1, 5)):
                    key(jn.root, "location", q, (L(-1.2), -0.55, 0.16 if k % 2 else 0.0), interp="BEZIER")
                con(fot, f0, (x - 0.62, y - 0.42, 1.12))
            else:
                hi.look(T(0.7), yaw=0.0, pitch=0.0, dur=4)
            espia(f0, f1, dx=0.36)
            pl(f0, f1, (L(-0.4), -4.5, 1.6), (L(-0.45), 0.4, 1.4), (L(-0.42), -3.9, 1.55), (L(-0.46), 0.4, 1.4), lens=26)
        elif name == "dice":
            pon(jn, f0, L(0.75), -0.3, 0.6, "happy")
            jn.look(f0, yaw=0.3, dur=1)
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0, (-2.7, 0, 0.3 * w))
            pon(ma, f0, L(1.75), 0.4, -0.25, "happy")
            bolsa(f0, ma, L(1.75), 0.4)
            pl(f0, f1, (L(1.2), -3.7, 1.5), (L(1.25), 0.3, 1.3), (L(1.2), -3.4, 1.5), (L(1.25), 0.3, 1.3), lens=27)
        elif name == "eterno":                                         # llega la tía y se sientan los planes
            ti.move(f0, T(0.5), (L(-1.7), 0.5, 0), (L(-0.2), 0.45, 0), gait="walk")
            pon(ti, T(0.5), L(-0.2), 0.45, 0.6, "happy")
            pon(ma, f0, L(1.25), 0.45, -0.6, "wow")
            ma.face(T(0.5), "laugh")
            bolsa(f0, ma, L(1.25), 0.45)
            pon(jn, f0, L(0.52), -0.95, 0.0, "happy")
            jn.look(T(0.45), yaw=-0.5, pitch=-0.2, dur=5)
            jn.face(T(0.6), "worried")
            jn.look(T(1.2), yaw=0.0, pitch=0.0, dur=6)
            jn.face(T(1.25), "panico")
            for i, w in ((0, 1), (1, -1)):
                brazo(ti, i, T(0.45), (-0.9, 0.5 * w, 0), dur=6)
            pl(f0, f1, (L(0.5), -4.9, 1.7), (L(0.5), 0.2, 1.3), (L(0.52), -3.3, 1.35), (L(0.52), 0, 1.15), lens=27)
        elif name in ("sala", "puerta", "otravez"):
            xa, xb, jx = {"sala": (L(-0.85), L(0.85), L(0.0)), "puerta": (L(1.3), L(2.9), L(2.1)), "otravez": (L(-0.75), L(0.95), L(0.1))}[name]
            y = 0.45 if name != "puerta" else 1.5
            charla(ti, ma, f0, f1, xa, y, xb, y)
            pon(jn, f0, jx, y - 1.15, 0.0, {"sala": "worried", "puerta": "smile", "otravez": "sad"}[name])
            if name == "otravez":
                jn.look(f0, yaw=0.0, pitch=0.45, dur=1)
                for i in (0, 1):
                    brazo(jn, i, f0, (0.1, 0, 0))
                jn.face(T(0.55), "panico")
                jn.look(T(0.55), pitch=0.0, dur=3)
            else:
                jn.look(f0, yaw=-0.5, pitch=-0.25, dur=1)
                jn.look(T(0.35), yaw=0.5, pitch=-0.25, dur=6)
            c = (xa + xb) / 2
            pl(f0, f1, (c, y - 4.6, 1.75), (c, y, 1.35), (c, y - 4.1, 1.7), (c, y, 1.35), lens=27)
        elif name == "mejor":
            pon(ti, f0, L(-0.25), 0.45, 0.35, "wow")
            for i, w in ((0, 1), (1, -1)):
                brazo(ti, i, f0, (-1.0, 0.5 * w, 0))
            ti.face(T(0.7), "laugh")
            pon(ma, f0, L(1.15), 0.35, -0.7, "wow")
            pon(jn, f0, L(0.5), -0.6, 0.0, "worried")
            jn.face(T(0.6), "panico")
            z = d.HZ[ti]
            pl(f0, f1, (L(0.25), -4.0, 1.75), (L(0.3), 0.3, 1.4), (L(0.12), -3.0, 1.75), (L(0.12), 0.3, 1.45), lens=27)
        elif name in ("noche", "nieve", "dino"):
            xa, xb, y = L(0.12), L(1.4), 0.55
            charla(ti, ma, f0, f1, xa, y, xb, y)
            pon(jn, f0, L(-0.72), y - 1.05, 0.0, {"noche": "sleep", "nieve": "worried", "dino": "wow"}[name])
            if name == "noche":
                key(jn.root, "rotation_euler", f0, 0.0, index=1, interp="BEZIER")
                key(jn.root, "rotation_euler", T(0.8), 0.16, index=1, interp="BEZIER")
                espia(f0, f1)
            if name == "nieve":
                nieva(f0, f1)
                for i, w in ((0, 1), (1, -1)):
                    brazo(jn, i, f0, (-1.0, 0, -0.75 * w))
                for q in range(f0, f1, 2):
                    key(jn.root, "rotation_euler", q, 0.025 * (1 if (q // 2) % 2 else -1), index=1, interp="LINEAR")
                espia(f0, f1)
            if name == "dino":
                key(di, "scale", f0, (1.12,) * 3, interp="CONSTANT")
                for df, yy in ((0, 4.5), (9, 2.35), (14, 2.5)):
                    key(di, "location", f0 + df, (L(VX + 0.1), yy, VZ - 0.05), interp="BEZIER")
                key(di, "location", f1 - 1, (L(VX + 0.1), 2.35, VZ), interp="BEZIER")
                key(di, "rotation_euler", f0, (0, 0, 0.15), interp="CONSTANT")
                for df, a in ((8, 0), (15, 0.5), (32, 0.42), (38, 0.05)):
                    if f0 + df < f1:
                        key(man, "rotation_euler", f0 + df, (a, 0, 0), interp="BEZIER")
                jn.look(T(0.35), yaw=-0.7, pitch=-0.3, dur=4)
                jn.face(T(0.4), "panico")
                for i, w in ((0, 1), (1, -1)):
                    brazo(jn, i, T(0.4), (-2.6, 0, 0.3 * w), dur=4)
            if name == "dino":
                pl(f0, f1, (L(-0.3), -4.4, 1.9), (L(-0.55), 0.6, 1.55), (L(-0.55), -3.3, 1.9), (L(-0.85), 0.8, 1.66), lens=26)
            else:
                pl(f0, f1, (L(0.0), -4.9, 1.95), (L(-0.12), 0.6, 1.5), (L(-0.05), -4.4, 1.9), (L(-0.2), 0.6, 1.52), lens=25)
        elif name == "ya":
            pon(jn, f0, L(0.35), -0.4, 0.25, "sad")
            jn.look(f0, yaw=0.4, pitch=-0.35, dur=1)
            pon(ma, f0, L(1.25), 0.1, 1.2, "laugh")
            brazo(jn, 1, f0, (-1.7, 0, -0.35))
            for k, q in enumerate(range(f0, f1, 5)):
                key(jn.shoulders[1], "rotation_euler", q, (-1.7 + (0.3 if k % 2 else 0), 0, -0.35), interp="BEZIER")
            con(tel, f0, (L(0.35) - 0.36, -0.55, d.HZ[jn] + 0.12))
            pl(f0, f1, (L(0.55), -3.2, 1.35), (L(0.62), 0, 1.15), (L(0.45), -2.6, 1.3), (L(0.52), 0, 1.12), lens=27)
        elif name == "segundito":
            pon(ma, f0, L(1.0), 0.2, -0.3, "happy")
            ma.look(f0, yaw=-0.35, pitch=0.3, dur=1)
            brazo(ma, 0, f0, (-2.3, 0, 0.25))
            ma.look(T(0.65), yaw=0.75, pitch=0, dur=4)
            pon(ti, f0, L(2.3), 0.6, -0.8, "laugh")
            pl(f0, f1, (L(0.95), -3.5, 1.75), (L(1.05), 0.2, 1.5), (L(0.95), -3.1, 1.75), (L(1.05), 0.2, 1.5), lens=27)
        elif name in ("mueble", "mueble2"):                           # JC, la lámpara de la sala
            x, y = L(0.35), -0.35
            pon(jn, f0, x, y, 0.0, "neutral")
            brazo(jn, 0, f0, (0, PI / 2 - 0.1, 0))
            brazo(jn, 1, f0, (0, -PI / 2 + 0.1, 0))
            lampara(f0, jn, x, y, luz=False)
            con(tel, f0, (x + 0.3, y - 0.12, 0.72))
            if name == "mueble":
                charla(ti, ma, f0, f1, L(-0.65), 1.0, L(1.5), 1.0)
                jn.look(T(0.6), yaw=-0.4, dur=6)
                pl(f0, f1, (x + 0.1, -4.7, 1.55), (x, 0.2, 1.25), (x + 0.05, -4.0, 1.5), (x, 0.2, 1.22), lens=27)
            else:
                ti.move(f0, T(0.4), (L(-1.9), 0.3, 0), (L(-0.75), 0.05, 0), gait="walk")
                pon(ti, T(0.4), L(-0.75), 0.05, 0.6, "happy")
                brazo(ti, 1, f0, (-1.5, 0, 0.0))
                hx = x - 0.55
                con(abr, f0, (L(-1.4), -0.4, 1.15))
                key(abr, "location", f0, (L(-1.4), -0.4, 1.15), interp="BEZIER")
                key(abr, "location", T(0.45), (hx, y - 0.1, 0.98), interp="BEZIER")
                on_ = min(f1 - 6, T(0.7))
                key(on, "scale", on_, (1, 1, 1), interp="CONSTANT")
                jn.face(on_, "worried")
                pl(f0, f1, (x - 0.1, -3.9, 1.5), (x - 0.15, 0.1, 1.22), (x - 0.08, -3.4, 1.45), (x - 0.12, 0.1, 1.2), lens=27)
        elif name in ("veinte", "pregunta", "deti", "doshoras", "cinco", "vecina"):
            jx, mx, y = L(-0.55), L(0.72), -0.1
            pon(jc, f0, jx, y, 0.35, "smile")
            pon(ma, f0, mx, y, -0.35, "smile")
            jc.look(f0, yaw=0.35, dur=1)
            ma.look(f0, yaw=-0.35, pitch=0.12, dur=1)
            if name == "veinte":
                for a, o in ((jc, L(-1.6)), (ma, L(1.7))):
                    a.move(f0, T(1.1), (o, 0.7, 0), (jx if a is jc else mx, y, 0), gait="walk")
                pon(jc, T(1.1), jx, y, 0.35, "smile")
                pon(ma, T(1.1), mx, y, -0.35, "happy")
                espia(f0, f1, dx=-0.35)
                pl(f0, f1, (L(-0.1), -5.0, 1.75), (L(-0.1), 0.2, 1.45), (L(0.05), -4.0, 1.7), (L(0.05), 0.2, 1.42), lens=26)
            elif name == "pregunta":
                jc.face(f0, "worried")
                brazo(jc, 1, T(0.3), (-1.2, 0, -0.1), dur=7)
                brazo(jc, 1, T(1.5), (-0.3, 0, 0), dur=8)
                ma.face(T(1.3), "sheepish")
                pl(f0, f1, (L(-0.1), -3.5, 1.65), (L(-0.1), 0, 1.42), (L(-0.22), -3.0, 1.62), (L(-0.22), 0, 1.42), lens=27)
            elif name == "deti":
                ma.face(f0, "smile")
                ma.look(f0, yaw=-0.3, pitch=0.1, dur=1)
                z = d.HZ[ma]
                con(fot, f0, (mx - 0.62, y - 0.62, z - 0.62))
                key(fot, "location", f0, (mx - 0.62, y - 0.6, z - 1.0), interp="BEZIER")
                key(fot, "location", T(0.4), (mx - 0.62, y - 0.62, z - 0.55), interp="BEZIER")
                pl(f0, f1, (mx - 0.4, y - 2.7, z), (mx - 0.24, y, z - 0.28), (mx - 0.36, y - 2.35, z), (mx - 0.22, y, z - 0.27), lens=28)
            elif name == "doshoras":
                jc.face(f0, "sad")
                jc.look(f0, yaw=0.35, pitch=-0.05, dur=1)
                jc.face(T(0.9), "smile")
                brazo(jc, 0, T(0.7), (-1.25, 0, 0.6), dur=8)
                z = d.HZ[jc]
                pl(f0, f1, (jx + 0.45, y - 2.6, z), (jx + 0.12, y, z - 0.3), (jx + 0.4, y - 2.1, z), (jx + 0.1, y, z - 0.27), lens=28)
            elif name == "cinco":
                ma.face(f0, "neutral")
                ma.look(f0, yaw=-0.3, dur=1)
                brazo(ma, 1, f0, (-2.35, 0, 0.15))
                jc.face(T(0.6), "neutral")
                pl(f0, f1, (L(0.42), -3.6, 1.75), (L(0.36), 0, 1.5), (L(0.42), -3.2, 1.75), (L(0.38), 0, 1.52), lens=27)
            else:                                                      # y ahí estaba la vecina
                pon(jc, f0, L(0.05), y, -0.3, "wow")
                pon(ma, f0, L(1.6), y, -0.4, "sheepish")
                jc.look(f0, yaw=-0.7, dur=1)
                ma.look(f0, yaw=-0.7, dur=1)
                espia(f0, f1, sube=False, cara="wow")
                z = VZ - 0.75 - d.HZ[ve]
                for df, u in ((0, 0.1), (8, 0.62), (24, 0.6), (33, -0.7)):
                    if f0 + df < f1:
                        key(ve.root, "location", f0 + df, (L(VX + 0.05), WY, z + u), interp="BEZIER")
                ve.look(f0, yaw=0.0, dur=1)
                ve.face(T(0.45), "sheepish")
                pl(f0, f1, (L(-0.4), -4.0, 1.85), (L(-0.65), 1.4, 1.75), (L(-0.7), -2.9, 1.9), (L(-0.95), 1.6, 1.82), lens=27)
        elif name in ("diente", "dibujos", "orgullo"):
            k = ("diente", "dibujos", "orgullo").index(name)
            for q, o in enumerate(cors):
                pass
            if name != "orgullo":
                for n_, (o, x, z, s, r) in enumerate(((gig[k], 0.0, 2.35, 4.5, 0.05 if k else -0.05), (gig[2 + k], (1.75 if k else -1.75), 4.0, 2.2, 0.16 if k else -0.16))):
                    o["s0"] = s
                    key(o, "location", f0, (x, 1.0 + 0.8 * n_, z - 2.6), interp="BEZIER")
                    key(o, "location", T(0.32), (x, 1.0 + 0.8 * n_, z + 0.12), interp="BEZIER")
                    key(o, "location", T(0.45), (x, 1.0 + 0.8 * n_, z), interp="BEZIER")
                    key(o, "scale", f0, (s,) * 3, interp="CONSTANT")
                    key(o, "rotation_euler", f0, (0, r * 3, 0), interp="BEZIER")
                    key(o, "rotation_euler", T(0.4), (0, r, 0), interp="BEZIER")
                    key(o, "rotation_euler", f1 - 1, (0, -r * 0.4, 0), interp="BEZIER")
                pl(f0, f1, (RE + 0.15, -4.6, 2.1), (RE, 1, 2.1), (RE, -3.7, 2.1), (RE, 1, 2.08), lens=27)
            else:
                pon(ma, f0, RE + 0.12, 0.0, 0.0, "happy")
                ma.look(f0, yaw=-0.2, pitch=0.35, dur=1)
                ma.look(T(0.7), yaw=0.0, pitch=0.0, dur=10)
                ma.face(T(0.7), "smile")
                for i, w in ((0, 1), (1, -1)):
                    brazo(ma, i, f0, (-1.05, 0, 0.42 * w))
                con(gig[1], f0, (0.12, -0.62, 1.3))
                key(gig[1], "scale", f0, (1.15,) * 3, interp="CONSTANT")
                key(gig[1], "rotation_euler", f0, (0, 0.05, 0), interp="CONSTANT")
                z = d.HZ[ma]
                pl(f0, f1, (RE + 0.2, -3.3, z), (RE + 0.12, 0, z - 0.42), (RE + 0.12, -2.8, z), (RE + 0.12, 0, z - 0.4), lens=28)
        elif name == "ahora":                                          # el que no se calla es él
            charla(ti, jc, f0, f1, L(-0.9), 0.45, L(0.8), 0.4)
            pon(hi, f0, L(-0.06), -0.8, 0.0, "neutral")
            hi.look(f0, yaw=0.5, pitch=-0.25, dur=1)
            hi.look(T(0.8), yaw=0.0, pitch=0.0, dur=6)
            espia(f0, f1)
            pl(f0, f1, (L(-0.1), -4.6, 1.7), (L(-0.1), 0.2, 1.35), (L(-0.05), -3.7, 1.55), (L(-0.05), 0.1, 1.25), lens=27)
        elif name == "almohada":
            x, y = L(-0.2), -0.6
            pon(hi, f0, x, y, 0.0, "neutral")
            pon(jc, f0, L(0.95), 0.3, -0.35, "smile")
            jc.look(f0, yaw=-0.4, pitch=0.25, dur=1)
            hi.look(f0, yaw=0.45, pitch=-0.25, dur=1)
            hi.look(T(1.0), yaw=0.0, pitch=0.0, dur=6)
            hi.face(T(1.2), "smile")
            for i, w in ((0, 1), (1, -1)):
                brazo(hi, i, f0, (-0.2, 0, 0))
                brazo(hi, i, T(1.1), (-1.35, 0, 0.1 * w), dur=6)
            key(alm, "scale", f0, (0, 0, 0), interp="CONSTANT")
            key(alm, "location", f0, (x, y + 0.45, 0.5), interp="CONSTANT")
            g = T(1.15)
            key(alm, "location", g, (x, y - 0.55, 0.55), interp="BEZIER")
            for df, v in ((0, 0.3), (5, 1.12), (8, 1.0)):
                key(alm, "scale", g + df, (v,) * 3, interp="LINEAR")
            key(alm, "location", g + 6, (x, y - 0.58, 0.72), interp="BEZIER")
            jc.face(T(1.45), "wow")
            pl(f0, f1, (L(0.15), -3.9, 1.35), (L(0.2), 0, 1.1), (L(0.0), -3.2, 1.25), (L(0.05), 0, 1.02), lens=27)
        elif name == "fin":                                            # el hijo ya es parte de los muebles
            x, y = L(0.0), -0.35
            charla(ti, jc, f0, f1, L(-1.0), 0.95, L(1.05), 0.95)
            pon(hi, f0, x, y, 0.0, "sleep")
            lampara(f0, hi, x, y)
            on_ = T(0.35)
            key(on, "scale", on_, (1, 1, 1), interp="CONSTANT")
            con(alm, f0, (x, y - 0.55, 0.72))
            for i, w in ((0, 1), (1, -1)):
                brazo(hi, i, f0, (-1.35, 0, 0.1 * w))
            for k, o in enumerate(zz):
                key(o, "scale", f0, (0.2,) * 3, interp="LINEAR")
                key(o, "scale", f1 - 1, (1.0,) * 3, interp="LINEAR")
                key(o, "location", f0, (x + 0.08 * k, y - 0.3, 1.8 + 0.1 * k), interp="LINEAR")
                key(o, "location", f1 - 1, (x + 0.05 + 0.2 * k, y - 0.3, 1.95 + 0.3 * k), interp="LINEAR")
            pl(f0, f1, (x + 0.1, -4.3, 1.5), (x, 0.2, 1.3), (x + 0.05, -3.9, 1.5), (x, 0.2, 1.3), lens=27)
        else:
            raise ValueError("plano sin escena: " + name)

    quien = {"nino": jn, "jc": jc, "mama": ma, "tia": ti, "hijo": hi}
    d.cierra(END, quien, tl["lines"], ("sal_luz",), (hoja, di, man))
    return END
