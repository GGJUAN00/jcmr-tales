"""CADA GENERACIÓN SE QUEDABA DESPIERTA. De noche. Cuarto 1985 y 2026 (CUA), cuarto de la tele 2005 («antes», TV)
y la sala a las 3 a. m. («después», SA). La misma familia del episodio del cero: la niña de 1985 es la mamá de 2005
y la abuela de 2026; JC niño en 2005 y papá en 2026. Lo confiscado acaba en manos de la abuela."""
import json, math, os, random
import bpy
import isla_hogar as HO
from isla_hogar import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
PIEL = "#8d5a3b"
ROJO = "#e8322e"

R2.OUTFITS["hijo_jc"] = dict(R2.OUTFITS["nico"], skin=PIEL, shirt=("stripes", "#2eae5a", "#ffffff"), sleeve=("stripes", "#2eae5a", "#ffffff"),
                             hair=("curly", "#17100c"), pants=("shorts", "#ff9f1c"))
R2.OUTFITS["nina85"] = dict(R2.OUTFITS["maestra"], shirt=("dress", "#ff7eb6", "#ffffff", "#ffd23f"), sleeve=("plain", "#ff7eb6"), hair=("long", "#7a4b2a"))
R2.OUTFITS["bisa"] = dict(R2.OUTFITS["maestra"], shirt=("dress", "#2eae5a", "#ffffff", "#ffd23f"), sleeve=("plain", "#2eae5a"), hair=("long", "#2a1a12"), extras=[M._round_glasses])
R2.OUTFITS["abuela_m"] = dict(R2.OUTFITS["maestra"], shirt=("dress", "#b79ad8", "#ffffff", "#ffd23f"), sleeve=("plain", "#b79ad8"),
                              hair=("long", "#d9d9d9"), extras=[M._round_glasses])

C_RADIO, C_TELE, C_TABLET = "#ffb15c", "#6fb8ff", "#9fe8ff"


def radio(name):
    """Radio portátil de los 80 con dial que brilla."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    box(name + "_c", (0.42, 0.14, 0.24), (0, 0, 0), P("#c7c2b8", 0.5), g, bevel=0.025)
    for q in (-1, 1):
        cyl(name + "_p", 0.07, 0.02, (0.12 * q, -0.072, -0.01), P("#2a2d38", 0.8), g, rot=(PI / 2, 0, 0), verts=20)
    box(name + "_d", (0.14, 0.01, 0.05), (0, -0.074, 0.07), C.glow(C_RADIO, 2.0), g)
    cyl(name + "_a", 0.008, 0.4, (0.16, 0, 0.3), C.metal("#dfe4ea", 0.2), g, rot=(0, 0.4, 0), verts=8)
    box(name + "_m", (0.3, 0.03, 0.03), (0, 0, 0.15), P("#2a2d38", 0.6), g)
    return g


def linterna(name):
    g = empty(name, FAR)
    g["s0"] = 1.0
    cyl(name + "_c", 0.035, 0.22, (0, 0, 0), P("#ffd23f", 0.4), g, verts=14)
    cyl(name + "_f", 0.05, 0.05, (0, 0, 0.13), C.glow("#fff3c4", 3.0), g, verts=14)
    return g


def control(name):
    """Control de consola: cuerpo con dos agarres, cruceta y botones de colores."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    gris = P("#3a3f4c", 0.5)
    box(name + "_c", (0.3, 0.08, 0.12), (0, 0, 0), gris, g, bevel=0.03)
    for q in (-1, 1):
        sphere(name + "_a", 0.07, (0.13 * q, 0, -0.05), gris, g, seg=12)
    box(name + "_x1", (0.06, 0.012, 0.018), (-0.08, -0.045, 0.01), "#15161d", g)
    box(name + "_x2", (0.018, 0.012, 0.06), (-0.08, -0.045, 0.01), "#15161d", g)
    for k, (x, z, c) in enumerate(((0.07, 0.03, "#e8322e"), (0.1, 0.0, "#2f6fdc"), (0.07, -0.03, "#2eae5a"), (0.04, 0.0, "#ffd23f"))):
        sphere(name + "_b", 0.015, (x, -0.045, z), C.glow(c, 0.6), g, seg=8)
    return g


def tablet(name):
    """Tablet con un juego de colores en la pantalla."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    box(name + "_c", (0.42, 0.025, 0.3), (0, 0, 0), P("#15161d", 0.25), g, bevel=0.02)
    box(name + "_p", (0.38, 0.006, 0.26), (0, -0.014, 0), C.glow("#2a6bd9", 1.2), g)
    rr = random.Random(4)
    for k in range(7):
        c = ("#ffd23f", "#ff5a3d", "#7cf08a", "#ff7eb6")[k % 4]
        box(name + "_j", (0.05, 0.004, 0.05), (rr.uniform(-0.15, 0.15), -0.019, rr.uniform(-0.1, 0.1)), C.glow(c, 1.8), g, bevel=0.01)
    return g


def parlante(name):
    """Parlante inteligente con el aro que se enciende. Devuelve (parlante, aro)."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    cyl(name + "_c", 0.17, 0.36, (0, 0, 0.18), P("#3a3f4c", 0.85), g, verts=36, smooth=True)
    cyl(name + "_t", 0.165, 0.02, (0, 0, 0.365), P("#22252f", 0.4), g, verts=36, smooth=True)
    aro = empty(name + "_aro", (0, 0, 0.378), g)
    aro["s0"] = 1.0
    torus(name + "_ar", 0.13, 0.018, (0, 0, 0), "#5cf0ff", aro)
    for o in aro.children:
        o.data.materials.clear()
        o.data.materials.append(C.glow("#5cf0ff", 3.0))
    for k in range(5):
        box(name + "_g", (0.24, 0.01, 0.012), (0, -0.168, 0.08 + k * 0.045), P("#2a2d38", 0.9), g)
    return g, aro


def cueva(name):
    """La cobija hecha cueva: un domo rojo que brilla por dentro."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    sphere(name + "_d", 0.62, (0, 0, 0), C.glow("#ff5f45", 0.45), g, scale=(0.95, 1.05, 0.75), seg=24)
    for k in range(6):
        a = k * PI / 3
        box(name + "_r", (0.9, 0.04, 0.02), (0, 0, 0.38 + 0.02 * k), C.glow("#ffffff", 0.35), g, rot=(0, 0, a))
    return g


def nota(name, c="#ffd23f"):
    g = empty(name, FAR)
    g["s0"] = 1.0
    sphere(name + "_c", 0.05, (0, 0, 0), C.glow(c, 1.6), g, scale=(1.3, 0.6, 1.0), seg=10)
    box(name + "_p", (0.016, 0.016, 0.18), (0.055, 0, 0.09), C.glow(c, 1.6), g)
    box(name + "_b", (0.07, 0.016, 0.03), (0.085, 0, 0.17), C.glow(c, 1.6), g, rot=(0, 0.4, 0))
    return g


def numero(name, txt, color):
    g = empty(name, FAR)
    g["s0"] = 1.0
    C.text(name + "_t", txt, (0, 0, 0), 0.26, color, g, depth=0.05, emit=0.6)
    return g


def mesa(name, w, d, h, color="#c98645", parent=None, loc=(0, 0, 0)):
    g = empty(name, loc, parent)
    box(name + "_t", (w, d, 0.06), (0, 0, h), LK.wood(color, "#9c5f2b", 2.0), g, bevel=0.015)
    for qx in (-1, 1):
        for qy in (-1, 1):
            box(name + "_p", (0.07, 0.07, h), (qx * (w / 2 - 0.08), qy * (d / 2 - 0.08), h / 2), LK.wood("#9c5f2b", "#7e4c27", 2.0), g)
    return g


def noche(sky):
    """Todo pasa de noche: cielo oscuro, sol de luna y lámparas bajas y frías."""
    els = sky.ramp.color_ramp.elements
    els[0].color, els[-1].color = (*rgb("#25306a"), 1), (*rgb("#090d26"), 1)
    sky.amb.inputs["Color"].default_value = (*rgb("#5a6fb8"), 1)
    sky.amb.inputs["Strength"].default_value = 0.12
    sky.sun.data.energy, sky.sun.data.color = 0.35, rgb("#9fb4ff")
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name.startswith(("cua_luz", "tel_luz", "sal_luz")):
            o.data.energy *= 0.16
            o.data.color = rgb("#b9c8ff")
        if o.name == "relleno":
            o.data.energy = 0.1
        if o.name == "luz_cara":
            o.data.energy, o.data.color = 7.0, rgb("#c9d4ff")


def build(talk):
    reset()
    J = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    SH = [(F(a), F(b), n) for a, b, n in J["shots"]]
    END = F(J["duration"])
    sky = LK.Sky(zenith="#1f86f5", horizon="#c9efff")
    LK.post(bloom=0.45)
    cam = camara()
    antes, despues = empty("antes"), empty("despues")
    antes["s0"] = despues["s0"] = 1.0
    hoja = HO.set_sala(antes, despues)
    TVA, TVB = HO.set_tele(antes, despues)
    key(TVA[2], "scale", 1, (0.0,) * 3, interp="CONSTANT")             # la línea blanca de la tele vieja, apagada
    key(TVA[1], "scale", 1, (0.0,) * 3, interp="CONSTANT")
    cua = set_cuarto()
    cua["blo"].scale = (0, 0, 0)
    cua["des"].scale = (0, 0, 0)
    cua["deb"].scale = (0, 0, 0)
    X = CUA
    BX, BY, AS = X - 2.1, 1.25, 0.62                                  # la cama: los niños se sientan aquí
    mesita = mesa("mesita_n", 0.5, 0.45, 0.55, "#e0a868", loc=(X - 1.15, 2.25, 0))
    lado = mesa("mesa_lado", 0.5, 0.5, 0.55, "#f4f1ea", parent=despues, loc=(SA + 1.75, 0.9, 0))
    L = lambda x: SA + x
    T_ = lambda x: TV + x

    luces = []
    for k in range(3):                                                # la luz de cada aparato en la cara
        o = C.point_light(f"luz_ap{k}", FAR, 0.0, "#ffd59a", 0.12)
        luces.append(o)

    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    ni = R2.make("nina85", FAR, scale=0.62, name="Nina")
    bi = R2.make("bisa", FAR, scale=1.03, name="Bisa")
    ma = R2.make("maestra", FAR, scale=1.05, name="Mama")
    ab = R2.make("abuela_m", FAR, scale=1.0, name="Abuela")
    hi = R2.make("hijo_jc", FAR, scale=0.62, name="Hijo")
    avs = (jc, jn, ni, bi, ma, ab, hi)

    ra = radio("radio")
    ra2 = radio("radio_abu")
    li = linterna("linterna")
    ct = control("control")
    ct2 = control("control_abu")
    tb = tablet("tablet")
    tb2 = tablet("tablet_abu")
    par, aro = parlante("parlante")
    cv = cueva("cueva")
    notas = [nota(f"nota{k}", ("#ffd23f", "#ff7eb6", "#7cf08a")[k % 3]) for k in range(5)]
    nums = [numero(f"num{k}", t, c) for k, (t, c) in enumerate((("1985", "#ff7eb6"), ("2005", "#5cb8ff"), ("2026", "#7cf08a")))]
    vapor = []
    for k in range(5):
        o = sphere(f"vapor{k}", 0.07, FAR, P("#ffffff", 0.9), None, seg=10)
        o["s0"] = 1.0
        vapor.append(o)
    bulto = empty("bulto", FAR)                                       # la tablet escondida brilla bajo la cobija
    bulto["s0"] = 1.0
    sphere("bulto_b", 0.16, (0, 0, 0), C.glow("#7fd0ff", 1.4), bulto, scale=(1.3, 1.0, 0.35), seg=16)

    noche(sky)
    props = [antes, despues, ra, ra2, li, ct, ct2, tb, tb2, par, cv, *notas, *nums, *vapor, bulto, lado]
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl = d.pon, d.con, d.brazo, d.pose, d.pl
    HZ = d.HZ

    def luz(k, f, loc, color, energy):
        o = luces[k]
        key(o, "location", f, loc, interp="CONSTANT")
        key(o.data, "energy", f, energy, interp="CONSTANT")
        key(o.data, "color", f, rgb(color), interp="CONSTANT")

    def sostiene(a, f, o, x, y, s=1.0, dz=0.0, rotz=0.0, sentado=None, yaw=0.0):
        """El aparato frente al pecho, con los dos brazos estirados. Devuelve dónde quedó."""
        pose(a, f, "hoja")
        base = d.z_sentado(a, sentado) if sentado is not None else 0.0
        z = base + HZ[a] * 0.5 + dz
        q = 0.32 * d.BASE[a][0] + 0.05
        loc = (x + math.sin(yaw) * q, y - math.cos(yaw) * q, z)
        key(o, "scale", f, (s,) * 3, interp="CONSTANT")
        key(o, "rotation_euler", f, (0, rotz, yaw), interp="CONSTANT")
        key(o, "location", f, loc, interp="CONSTANT")
        return loc

    def baila(o, f0, f1, base, amp=0.06, paso=6):
        for k, q in enumerate(range(f0, f1, paso)):
            key(o, "location", q, (base[0], base[1], base[2] + (amp if k % 2 else 0.0)), interp="BEZIER")

    def suben_notas(f0, f1, x, y, z):
        rr = random.Random(f0)
        for k, o in enumerate(notas):
            dx, ph = rr.uniform(-0.5, 0.5), k * 7
            key(o, "scale", f0, (1.0,) * 3, interp="CONSTANT")
            for q in range(0, f1 - f0, 3):
                t = ((q + ph) % 36) / 36
                key(o, "location", f0 + q, (x + dx * t + 0.1 * math.sin(6 * t + k), y - 0.1, z + 0.9 * t), interp="LINEAR")
                key(o, "rotation_euler", f0 + q, (0, 0.4 * math.sin(5 * t + k), 0), interp="LINEAR")

    for f0, f1, name in SH:
        d.limpiar(f0)
        for k in range(3):
            key(luces[k].data, "energy", f0, 0.0, interp="CONSTANT")
        T = lambda t: f0 + round(t * 30)
        if name in ("mama1", "mano", "global", "confisca2", "n05", "mudo"):
            con(antes, f0)
            if name in ("global", "confisca2"):
                key(TVA[1], "scale", f0, (1.0,) * 3, interp="CONSTANT")
        elif name in ("pasillo", "abu", "abu2", "fin"):
            con(despues, f0)
            con(lado, f0)

        if name in ("hook", "hook2"):                                  # los tres niños, cada uno con su aparato
            cosas = ((ni, ra, -0.75, C_RADIO, "worried"), (jn, ct, 0.0, C_TELE, "grin"), (hi, tb, 0.75, C_TABLET, "panico"))
            for k, (a, o, x, c, cara) in enumerate(cosas):
                pon(a, f0, X + x + 0.4, -0.6, -0.12 * (k - 1), cara)
                p = sostiene(a, f0, o, X + x + 0.4, -0.6, 1.0 if o is not tb else 0.8)
                a.look(f0, pitch=0.3, dur=1)
                a.look(T(0.6), yaw=0.3 * (1 - k), pitch=0.05, dur=6)
                luz(k, f0, (p[0], p[1] - 0.35, p[2] + 0.1), c, 30.0)
                key(nums[k], "location", f0, (X + x + 0.4, -0.7, HZ[a] + 0.36), interp="CONSTANT")
                key(nums[k], "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
                key(nums[k], "scale", f0, (1.0,) * 3, interp="CONSTANT")
            if name == "hook":
                pl(f0, f1, (X + 0.4, -4.0, 1.35), (X + 0.4, 0, 0.95), (X + 0.4, -3.4, 1.25), (X + 0.4, 0, 0.92), lens=27)
            else:
                pl(f0, f1, (X + 1.6, -3.2, 1.2), (X + 0.4, -0.6, 0.95), (X + 1.4, -2.9, 1.15), (X + 0.35, -0.6, 0.95), lens=27)
        elif name == "reloj":                                          # el reloj corre hacia la madrugada
            for o, v in ((cua["mm"], 4 * PI), (cua["hh"], PI / 3)):
                r0 = tuple(o.rotation_euler)
                key(o, "rotation_euler", f0, r0, interp="LINEAR")
                key(o, "rotation_euler", f1, (r0[0], r0[1], r0[2] - v), interp="LINEAR")
            pl(f0, f1, (X + 0.05, 1.45, 2.3), (X, 2.82, 2.35), (X + 0.03, 1.75, 2.32), (X, 2.82, 2.35), lens=32)
        elif name in ("n85", "radio85"):                               # 1985: la cueva roja que suena en la cama
            con(cv, f0, (BX, BY, AS + 0.1))
            baila(cv, f0, f1, (BX, BY, AS + 0.1), amp=0.03, paso=8)
            suben_notas(f0, f1, BX, BY, AS + 0.55)
            luz(0, f0, (BX, BY - 0.9, AS + 0.4), C_RADIO, 10.0)
            if name == "n85":
                pl(f0, f1, (X - 0.2, -2.6, 1.9), (BX + 0.3, BY - 0.3, 0.7), (X - 0.4, -2.2, 1.75), (BX + 0.2, BY - 0.2, 0.75), lens=27)
            else:
                pl(f0, f1, (BX + 0.55, BY - 1.75, 1.15), (BX, BY, 0.85), (BX + 0.4, BY - 1.45, 1.1), (BX, BY, 0.88), lens=31)
        elif name == "dentro":                                         # dentro de la cueva: la niña, la radio y la linterna
            d.sienta(ni, f0, BX, BY, 0.0, AS, "grin")
            p = sostiene(ni, f0, ra, BX, BY, 0.9, sentado=AS)
            baila(ra, f0, f1, p, amp=0.015, paso=6)
            con(li, f0, (BX + 0.18, BY - 0.25, p[2] + 0.22))
            key(li, "rotation_euler", f0, (0.6, 0, 0.3), interp="CONSTANT")
            ni.look(f0, pitch=0.25, dur=1)
            for q in range(f0, f1, 8):
                ni.look(q, yaw=0.18 * (1 if (q // 8) % 2 else -1), pitch=0.1, dur=6)
            luz(0, f0, (p[0], p[1] - 0.4, p[2] + 0.05), C_RADIO, 14.0)
            luz(1, f0, (BX + 0.1, BY - 0.5, p[2] + 0.4), "#fff3c4", 6.0)
            z = d.z_sentado(ni, AS) + HZ[ni] * 0.8
            pl(f0, f1, (BX + 0.25, BY - 1.2, z + 0.05), (BX, BY, z - 0.05), (BX + 0.18, BY - 1.0, z + 0.03), (BX, BY, z - 0.05), lens=30)
        elif name == "bisa":                                           # la abuela de 1985 entra y mira la cueva
            con(cv, f0, (BX, BY, AS + 0.1))
            baila(cv, f0, f1, (BX, BY, AS + 0.1), amp=0.03, paso=8)
            luz(0, f0, (BX, BY - 0.9, AS + 0.4), C_RADIO, 10.0)
            bi.move(f0, T(0.8), (X - 0.2, -1.2, 0), (BX + 0.9, BY - 0.9, 0), gait="walk")
            pon(bi, T(0.8), BX + 0.9, BY - 0.9, 1.0, "determined")
            pose(bi, T(0.8), "jarras")
            bi.look(T(0.85), yaw=0.2, pitch=0.25, dur=5)
            pl(f0, f1, (X + 0.3, -2.5, 1.5), (BX + 0.5, BY - 0.4, 1.0), (X + 0.1, -2.2, 1.45), (BX + 0.4, BY - 0.4, 1.0), lens=28)
        elif name == "grillos":                                        # «¡Son… los grillos!»
            d.sienta(ni, f0, BX, BY, 0.0, AS, "sheepish")
            ni.face(T(0.7), "grin")
            ni.look(f0, yaw=0.45, pitch=-0.15, dur=1)
            brazo(ni, 0, f0, (-1.2, 0, 0.3))
            brazo(ni, 1, f0, (0.2, -0.3, 0))
            luz(0, f0, (BX + 0.3, BY - 0.6, 1.0), C_RADIO, 6.0)
            d.cu(ni, f0, f1, BX, BY, 0.25, d=1.6, side=-0.2, lens=32, z=d.z_sentado(ni, AS))
        elif name == "confisca1":                                      # ¡CONFISCADA!
            d.sienta(ni, f0, BX, BY, 0.2, AS, "sad")
            ni.look(f0, yaw=0.4, pitch=-0.3, dur=1)
            pon(bi, f0, BX + 0.85, BY - 0.85, 0.75, "angry")
            bi.face(f0, "shout")
            pon(bi, f0, BX + 0.85, BY - 0.85, -0.6, "angry")
            bi.face(f0, "shout")
            p = sostiene(bi, f0, ra, BX + 0.85, BY - 0.85, 1.1, dz=0.3, yaw=-0.6)
            for q in range(f0 + 2, f1, 5):
                key(ra, "location", q, (p[0], p[1], p[2] + (0.05 if (q // 5) % 2 else 0)), interp="BEZIER")
            pl(f0, f1, (BX - 0.6, BY - 3.7, 1.65), (BX + 0.4, BY - 0.4, 1.4), (BX - 0.5, BY - 3.4, 1.65), (BX + 0.4, BY - 0.4, 1.45), lens=26)
        elif name in ("n05", "mudo"):                                  # 2005: JC niño pegado a la tele, sin volumen
            key(TVA[1], "scale", f0, (0.0,) * 3, interp="CONSTANT")
            pon(jn, f0, T_(0.0), 1.0, PI, "determined")
            p = (T_(0.0), 1.0 + 0.3, HZ[jn] * 0.5)
            pose(jn, f0, "hoja")
            con(ct, f0, p)
            key(ct, "rotation_euler", f0, (0, 0, PI), interp="CONSTANT")
            for q in range(f0, f1, 3):
                key(jn.shoulders[q // 3 % 2], "rotation_euler", q, (-1.5 + (0.12 if (q // 3) % 2 else 0), 0, 0), interp="BEZIER")
            luz(0, f0, (T_(0.0), 1.6, 1.0), C_TELE, 22.0)
            if name == "n05":
                pl(f0, f1, (T_(1.5), -1.6, 1.5), (T_(0.0), 1.6, 0.9), (T_(1.2), -1.2, 1.4), (T_(0.0), 1.6, 0.9), lens=27)
            else:
                jn.face(f0, "grin")
                jn.look(f0, pitch=0.1, dur=1)
                pl(f0, f1, (T_(-0.75), 1.6, 1.15), (T_(0.0), 1.0, 1.0), (T_(-0.65), 1.65, 1.12), (T_(0.0), 1.0, 1.0), lens=30)
        elif name in ("mama1", "mano"):                                # la tele apagada… pero caliente
            key(TVA[1], "scale", f0, (1.0,) * 3, interp="CONSTANT")
            if name == "mama1":
                pon(jn, f0, T_(-0.65), -0.3, 0.3, "sheepish")
                pose(jn, f0, "rezo")
                ma.move(f0, T(0.9), (T_(1.8), -1.2, 0), (T_(0.55), 1.15, 0), gait="walk")
                pon(ma, T(0.9), T_(0.55), 1.15, PI * 0.85, "determined")
                ma.look(f0, yaw=-0.3, dur=1)
                pl(f0, f1, (T_(0.3), -2.9, 1.5), (T_(0.0), 0.8, 1.0), (T_(0.2), -2.5, 1.45), (T_(0.0), 0.8, 1.0), lens=26)
            else:
                pon(ma, f0, T_(0.45), 1.25, PI + 0.6, "wow")
                brazo(ma, 0, f0, (-2.0, 0, 0.0), dur=4)
                rr = random.Random(7)
                for k, o in enumerate(vapor):
                    x0 = T_(-0.2 + 0.12 * k)
                    for q in range(0, f1 - f0, 3):
                        t = ((q + 6 * k) % 24) / 24
                        key(o, "location", f0 + q, (x0 + 0.05 * math.sin(7 * t + k), 2.3, 1.78 + 0.45 * t), interp="LINEAR")
                        key(o, "scale", f0 + q, ((1.0 - t) * 1.2,) * 3, interp="LINEAR")
                pl(f0, f1, (T_(-2.3), 0.1, 2.1), (T_(0.3), 1.65, 1.55), (T_(-2.1), 0.3, 2.05), (T_(0.3), 1.65, 1.55), lens=28)
        elif name == "global":                                         # «¡Por… el calentamiento global!»
            pon(jn, f0, T_(-0.6), 0.2, 0.35, "sheepish")
            jn.face(T(0.6), "grin")
            pose(jn, f0, "duda")
            d.cu(jn, f0, f1, T_(-0.6), 0.2, 0.35, d=1.7, side=0.2, lens=32)
        elif name == "confisca2":                                      # la mamá levanta el control
            pon(jn, f0, T_(-0.6), 0.2, 0.35, "panico")
            pon(ma, f0, T_(0.45), 0.6, -0.5, "angry")
            ma.face(f0, "shout")
            brazo(ma, 1, f0, (-2.9, -0.2, 0), dur=4)
            con(ct, f0, (T_(0.62), 0.45, 2.05))
            key(ct, "rotation_euler", f0, (0, 0, 0.2), interp="CONSTANT")
            for df, u in ((0, 0), (4, 0.3), (9, 0.0), (12, 0.06), (15, 0.0)):
                key(jn.root, "location", f0 + df, u, index=2)
            for i, w in ((0, 1), (1, -1)):
                brazo(jn, i, f0 + 1, (-2.5, 0, 0.45 * w), dur=4)
            pl(f0, f1, (T_(0.0), -3.1, 1.5), (T_(0.0), 0.4, 1.2), (T_(0.0), -2.8, 1.5), (T_(0.0), 0.4, 1.25), lens=26)
        elif name in ("n26", "tablet", "parl", "esconde", "ronca", "jc1", "jc2", "confisca3"):   # 2026: el hijo, la tablet y el parlante
            con(par, f0, (X - 1.15, 2.25, 0.58))
            d.sienta(hi, f0, BX, BY, 0.0, AS, "grin")
            zt = d.z_sentado(hi, AS)
            if name in ("n26", "tablet", "parl"):
                p = sostiene(hi, f0, tb, BX, BY, 0.75, sentado=AS)
                hi.look(f0, pitch=0.3, dur=1)
                luz(0, f0, (p[0], p[1] - 0.3, p[2] + 0.12), C_TABLET, 14.0)
                if name == "n26":
                    pl(f0, f1, (X - 0.4, -2.3, 1.65), (BX + 0.4, BY, 0.85), (X - 0.6, -1.9, 1.55), (BX + 0.3, BY, 0.88), lens=27)
                elif name == "tablet":
                    hi.face(T(0.5), "grin")
                    pl(f0, f1, (BX + 0.3, BY - 1.25, zt + HZ[hi] * 0.85), (BX, BY, zt + HZ[hi] * 0.72), (BX + 0.22, BY - 1.05, zt + HZ[hi] * 0.84), (BX, BY, zt + HZ[hi] * 0.72), lens=30)
                else:
                    for q in range(f0, f1, 4):
                        v = 1.0 + (0.2 if (q // 4) % 2 else 0)
                        key(aro, "scale", q, (v, v, 1.0), interp="BEZIER")
                    luz(1, f0, (X - 1.15, 1.9, 1.1), "#5cf0ff", 8.0)
                    pl(f0, f1, (X - 1.25, 1.15, 1.05), (X - 1.15, 2.25, 0.75), (X - 1.2, 1.35, 1.0), (X - 1.15, 2.25, 0.75), lens=32)
            elif name == "esconde":                                    # esconde la tablet y cierra los ojos
                hi.face(T(0.45), "sleep")
                brazo(hi, 0, f0, (-1.5, 0, 0))
                brazo(hi, 1, f0, (-1.5, 0, 0))
                brazo(hi, 0, T(0.4), (0.1, 0.2, 0), dur=4)
                brazo(hi, 1, T(0.4), (0.1, -0.2, 0), dur=4)
                p = (BX, BY - 0.32, zt + HZ[hi] * 0.5)
                key(tb, "scale", f0, (0.75,) * 3, interp="CONSTANT")
                key(tb, "location", f0, p, interp="BEZIER")
                key(tb, "location", T(0.4), (BX, BY - 0.35, AS + 0.02), interp="BEZIER")
                key(tb, "scale", T(0.45), (0.0,) * 3, interp="CONSTANT")
                con(bulto, T(0.45), (BX, BY - 0.38, AS + 0.08))
                key(bulto, "scale", f0, (0.0,) * 3, interp="CONSTANT")
                key(bulto, "scale", T(0.45), (1.0,) * 3, interp="CONSTANT")
                luz(1, f0, (X - 1.15, 1.9, 1.1), "#5cf0ff", 8.0)
                pl(f0, f1, (BX + 0.9, BY - 2.0, 1.4), (BX, BY, 0.85), (BX + 0.75, BY - 1.75, 1.35), (BX, BY, 0.85), lens=29)
            else:
                con(bulto, f0, (BX, BY - 0.38, AS + 0.08))
                hi.face(f0, "sleep" if name in ("ronca", "jc1") else ("neutral" if name == "jc2" else "panico"))
                brazo(hi, 0, f0, (0.1, 0.2, 0))
                brazo(hi, 1, f0, (0.1, -0.2, 0))
                if name != "confisca3":                                # el ronquido falso: sube y baja exagerado
                    for k, q in enumerate(range(f0, f1, 9)):
                        key(hi.root, "location", q, zt + (0.05 if k % 2 else 0.0), index=2)
                if name == "ronca":
                    jc.move(f0, T(1.0), (BX + 2.2, BY - 1.6, 0), (BX + 1.05, BY - 0.55, 0), gait="walk")
                    pon(jc, T(1.0), BX + 1.05, BY - 0.55, 0.9, "smile")
                    pose(jc, T(1.0), "jarras")
                    pl(f0, f1, (BX + 1.0, BY - 3.4, 1.55), (BX + 0.6, BY - 0.3, 1.0), (BX + 0.9, BY - 3.1, 1.5), (BX + 0.6, BY - 0.3, 1.0), lens=26)
                elif name == "jc1":
                    pon(jc, f0, BX + 1.05, BY - 0.55, 0.9, "smile")
                    pose(jc, f0, "jarras")
                    jc.look(f0, yaw=0.1, pitch=0.25, dur=1)
                    d.cu(jc, f0, f1, BX + 1.05, BY - 0.55, 0.9, d=1.9, side=0.25, lens=33)
                elif name == "jc2":                                    # ronca… con los ojos abiertos
                    hi.look(f0, yaw=0.5, pitch=-0.15, dur=1)
                    pon(jc, f0, BX + 1.05, BY - 0.55, 0.9, "grin")
                    d.cu(hi, f0, f1, BX, BY, 0.3, d=1.5, side=-0.15, lens=32, z=zt)
                else:                                                  # ¡Confiscada!
                    pon(jc, f0, BX + 0.95, BY - 0.6, 0.9, "proud")
                    brazo(jc, 0, f0, (-2.9, 0.2, 0), dur=4)
                    con(tb, f0, (BX + 0.8, BY - 0.72, 2.2))
                    key(tb, "scale", f0, (0.8,) * 3, interp="CONSTANT")
                    key(tb, "rotation_euler", f0, (0, 0, 0.5), interp="CONSTANT")
                    hi.look(f0, yaw=0.5, pitch=-0.35, dur=1)
                    luz(0, f0, (BX + 0.75, BY - 1.0, 2.3), C_TABLET, 10.0)
                    pl(f0, f1, (BX + 0.6, BY - 3.5, 1.6), (BX + 0.5, BY - 0.3, 1.4), (BX + 0.55, BY - 3.2, 1.6), (BX + 0.5, BY - 0.3, 1.45), lens=26)
        elif name == "pasillo":                                        # 3 a. m.: una luz de colores en la sala
            PX, PY, AS2 = L(-0.5), 0.42, 0.54
            d.sienta(ab, f0, PX, PY, 0.0, AS2, "grin")
            luz(0, f0, (PX, PY - 0.9, 1.2), C_TABLET, 14.0)
            luz(1, f0, (PX - 0.6, PY - 0.7, 0.9), C_RADIO, 10.0)
            pl(f0, f1, (L(1.6), -3.0, 1.2), (PX, PY, 0.9), (L(0.9), -2.0, 1.1), (PX, PY, 0.9), lens=30)
        elif name in ("abu", "abu2", "fin"):                           # la abuela, con todo lo confiscado
            PX, PY, AS2 = L(-0.5), 0.42, 0.54
            d.sienta(ab, f0, PX, PY, 0.0, AS2, "grin" if name != "abu2" else "proud")
            zs = d.z_sentado(ab, AS2)
            pose(ab, f0, "hoja")
            con(ct2, f0, (PX, PY - 0.42, zs + HZ[ab] * 0.47))
            key(ct2, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
            for q in range(f0, f1, 3):
                key(ab.shoulders[q // 3 % 2], "rotation_euler", q, (-1.5 + (0.1 if (q // 3) % 2 else 0), 0, 0), interp="BEZIER")
            con(ra2, f0, (PX - 0.62, PY - 0.05, AS2 + 0.13))
            key(ra2, "rotation_euler", f0, (0, 0, 0.3), interp="CONSTANT")
            con(tb2, f0, (L(1.75), 0.9, 0.78))
            key(tb2, "rotation_euler", f0, (-0.35, 0, 0.6), interp="CONSTANT")
            luz(0, f0, (PX, PY - 0.9, 1.2), C_TABLET, 14.0)
            luz(1, f0, (PX - 0.6, PY - 0.7, 0.9), C_RADIO, 10.0)
            if name == "abu":                                          # «¡Shhh!»: un dedo a la boca
                brazo(ab, 1, f0, (-2.2, 0, -0.9), dur=3)
                ab.look(f0, yaw=0.0, pitch=0.0, dur=1)
                pl(f0, f1, (L(0.2), -2.4, 1.2), (PX, PY, 0.95), (L(0.05), -2.1, 1.15), (PX, PY, 0.95), lens=29)
            elif name == "abu2":
                ab.face(T(0.4), "grin")
                ab.look(f0, pitch=0.2, dur=1)
                d.cu(ab, f0, f1, PX, PY, 0.0, d=1.8, side=0.25, lens=33, z=zs)
            else:                                                      # papá e hijo la descubren
                pon(jc, f0, L(0.75), -0.55, 0.6, "wow")
                pon(hi, f0, L(1.25), -0.95, 0.7, "wow")
                jc.look(f0, yaw=0.1, dur=1)
                hi.look(f0, yaw=0.1, pitch=0.2, dur=1)
                pose(jc, f0, "out")
                pl(f0, f1, (L(0.3), -4.1, 1.5), (L(0.3), -0.1, 0.95), (L(0.3), -3.7, 1.45), (L(0.3), -0.1, 0.95), lens=25)
        else:
            raise ValueError("plano sin escena: " + name)

    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    quien = {"bisa": bi, "nina": ni, "mama": ma, "nino": jn, "jc": jc, "abuela": ab, "hijo": hi}
    d.cierra(END, quien, tl["lines"], ("sal_luz", "cua_luz", "tel_luz"), (hoja,) + tuple(luces))
    return END
