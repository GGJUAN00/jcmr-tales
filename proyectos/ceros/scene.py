"""CADA GENERACIÓN ESCONDÍA UN CERO. Cuarto 1985 (CUA 120), sala 2005 («antes», SA 180) y sala 2026 («después»).
La misma familia: la niña de 1985 es la mamá de 2005 y la abuela de 2026; JC niño en 2005 y papá en 2026."""
import json, math, os, random
import bpy
from mathutils import Vector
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


def examen(name, valor):
    """Hoja de examen de pie (mira a -Y) con la nota en rojo dentro de un círculo."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    box(name + "_h", (0.55, 0.02, 0.72), (0, 0, 0), P("#fbfbf4", 0.85), g, bevel=0.004)
    for k in range(6):
        box(name + "_l", (0.4, 0.006, 0.012), (0.0, -0.012, -0.28 + k * 0.075), P("#a9c8ee", 0.7), g)
    C.text(name + "_n", "Nombre: ______", (-0.05, -0.014, 0.29), 0.05, "#1b1530", g, depth=0.002)
    C.text(name + "_v", valor, (0.0, -0.016, 0.06), 0.34, ROJO, g, depth=0.004, emit=0.25)
    torus(name + "_c", 0.2, 0.014, (0.0, -0.016, 0.1), ROJO, g, rot=(PI / 2, 0, 0), major=28, minor=6)
    return g


def boli(name, color=ROJO):
    g = empty(name, FAR)
    g["s0"] = 1.0
    cyl(name + "_c", 0.028, 0.42, (0, 0, 0.21), P("#f4f1ea", 0.4), g, verts=12)
    cyl(name + "_t", 0.031, 0.12, (0, 0, 0.38), P(color, 0.3), g, verts=12)
    bpy.ops.mesh.primitive_cone_add(radius1=0.028, radius2=0.004, depth=0.07, vertices=12, rotation=(PI, 0, 0))
    o = bpy.context.object
    o.parent, o.location = g, (0, 0, -0.035)
    o.data.materials.append(P("#2a2d38", 0.3))
    return g


def cuaderno_firmas(name, filas=6):
    """Cuaderno abierto de pie, las dos páginas llenas de la misma firma. Devuelve (cuaderno, [filas])."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    rr = random.Random(3)
    lineas = []
    for q in (-1, 1):
        t = empty(name + "_t", (0, 0, 0), g)
        t.rotation_euler = (0, 0, 0.12 * q)
        box(name + "_p", (0.5, 0.02, 0.66), (0.26 * q, 0, 0), P("#2f6fdc", 0.45), t, bevel=0.012)
        box(name + "_b", (0.47, 0.03, 0.62), (0.255 * q, -0.012, 0), "#ffffff", t)
        for k in range(filas):
            o = empty(name + f"_f{q}{k}", (0.255 * q, -0.03, 0.22 - k * 0.09), t)
            o["s0"] = 1.0
            C.text(name + "_fi", "Marta", (rr.uniform(-0.03, 0.03), 0, 0), 0.095, "#1d3fa8", o, depth=0.002, rot=(PI / 2, rr.uniform(-0.15, 0.08), 0))
            box(name + "_ra", (0.2, 0.004, 0.006), (0.02, 0, -0.03), "#1d3fa8", o, rot=(0, rr.uniform(-0.2, 0.2), 0))
            lineas.append(o)
    for k in range(6):
        torus(name + "_r", 0.022, 0.006, (0, -0.005, -0.25 + 0.1 * k), "#dfe4ea", g, major=14, minor=6)
    return g, lineas


def celular(name):
    """Celular de pie. Devuelve (celular, pantalla de la app, pantalla bloqueada)."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    box(name + "_c", (0.36, 0.035, 0.7), (0, 0, 0), P("#15161d", 0.25), g, bevel=0.04)
    app = empty(name + "_app", (0, -0.02, 0), g)
    app["s0"] = 1.0
    box(name + "_a", (0.31, 0.006, 0.6), (0, 0, 0), C.glow("#3f8fd9", 0.9), app)
    box(name + "_ai", (0.16, 0.008, 0.16), (0, -0.004, 0.08), C.glow("#ffffff", 1.2), app, bevel=0.02)
    C.text(name + "_at", "COLEGIO", (0, -0.008, -0.1), 0.05, "#ffffff", app, depth=0.002, emit=1.0)
    blo = empty(name + "_blo", (0, -0.03, 0), g)
    blo["s0"] = 1.0
    box(name + "_b", (0.31, 0.006, 0.6), (0, 0, 0), C.glow("#2a0c10", 0.6), blo)
    torus(name + "_bc", 0.09, 0.016, (0, -0.006, 0.08), ROJO, blo, rot=(PI / 2, 0, 0), major=24, minor=6)
    box(name + "_bx", (0.17, 0.008, 0.026), (0, -0.008, 0.08), C.glow(ROJO, 1.5), blo, rot=(0, PI / 4, 0))
    C.text(name + "_bt", "BLOQUEADA", (0, -0.01, -0.1), 0.042, "#ff6b6b", blo, depth=0.002, emit=1.2)
    return g, app, blo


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


def caja(name):
    """Caja de cartón con tapa que se abre hacia atrás. Devuelve (caja, tapa)."""
    g = empty(name, FAR)
    g["s0"] = 1.0
    cart = P("#c9925a", 0.9)
    box(name + "_b", (0.8, 0.55, 0.42), (0, 0, 0.21), cart, g, bevel=0.015)
    box(name + "_i", (0.74, 0.49, 0.02), (0, 0, 0.41), P("#7a5534", 0.9), g)
    box(name + "_e", (0.5, 0.01, 0.16), (0, -0.28, 0.24), P("#fbfbf4", 0.8), g)
    C.text(name + "_et", "NO TOCAR", (0, -0.288, 0.23), 0.07, ROJO, g, depth=0.002)
    tapa = empty(name + "_tapa", (0, 0.275, 0.42), g)
    tapa["s0"] = 1.0
    box(name + "_tp", (0.84, 0.58, 0.04), (0, -0.29, 0.02), cart, tapa, bevel=0.012)
    return g, tapa


def mesa(name, w, d, h, color="#c98645", parent=None, loc=(0, 0, 0)):
    g = empty(name, loc, parent)
    box(name + "_t", (w, d, 0.06), (0, 0, h), LK.wood(color, "#9c5f2b", 2.0), g, bevel=0.015)
    for qx in (-1, 1):
        for qy in (-1, 1):
            box(name + "_p", (0.07, 0.07, h), (qx * (w / 2 - 0.08), qy * (d / 2 - 0.08), h / 2), LK.wood("#9c5f2b", "#7e4c27", 2.0), g)
    return g


def numero(name, txt, color):
    g = empty(name, FAR)
    g["s0"] = 1.0
    C.text(name + "_t", txt, (0, 0, 0), 0.26, color, g, depth=0.05, emit=0.6)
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
    cua = set_cuarto()
    cua["blo"].scale = (0, 0, 0)
    X = CUA
    mesa("escritorio", 1.0, 0.62, 0.55, "#e0a868", loc=(X + 0.7, 0.6, 0))
    radio = empty("radio85", (X + 1.02, 0.72, 0.58))
    box("ra_c", (0.34, 0.14, 0.2), (0, 0, 0.1), P("#c7c2b8", 0.5), radio, bevel=0.02)
    for q in (-1, 1):
        cyl("ra_p", 0.055, 0.02, (0.1 * q, -0.07, 0.1), P("#2a2d38", 0.8), radio, rot=(PI / 2, 0, 0), verts=18)
    mesita = mesa("mesita", 1.2, 0.6, 0.38, "#a8693a", parent=antes, loc=(SA, -0.55, 0))
    lado = mesa("mesa_lado", 0.5, 0.5, 0.55, "#f4f1ea", parent=despues, loc=(SA + 1.75, 0.9, 0))
    L = lambda x: SA + x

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

    e0 = [examen(f"ex0_{k}", "0") for k in range(3)]                   # los tres ceros del gancho
    e8 = examen("ex8", "8")                                            # el de 1985 (luego, girado, el infinito)
    ec = examen("exc", "0")                                            # el cero de la caja
    bo = boli("boli")
    bo["s0"] = 0.6
    bo2 = boli("boli2", "#1d3fa8")
    cu, filas = cuaderno_firmas("cuaderno")
    cel, app, blo = celular("cel")
    par, aro = parlante("parlante")
    cj, tapa = caja("caja")
    nums = [numero(f"num{k}", t, c) for k, (t, c) in enumerate((("1985", "#ff7eb6"), ("2005", "#5cb8ff"), ("2026", "#7cf08a")))]
    bolas = []
    for k in range(7):                                                 # bolas de papel de los intentos de firma
        o = sphere(f"bola{k}", 0.06, FAR, P("#fbfbf4", 0.9), None, seg=8)
        o["s0"] = 1.0
        bolas.append(o)

    props = [antes, despues, *e0, e8, ec, bo, bo2, cu, cel, app, blo, par, cj, *nums, *bolas, mesita, lado]
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl = d.pon, d.con, d.brazo, d.pose, d.pl
    HZ = d.HZ

    def sostiene(a, f, o, x, y, s=1.0, dz=0.0, rotz=0.0):
        """La hoja frente al pecho, con los dos brazos estirados."""
        pose(a, f, "hoja")
        z = HZ[a] * 0.5 + dz
        key(o, "scale", f, (s,) * 3, interp="CONSTANT")
        key(o, "rotation_euler", f, (0, rotz, 0), interp="CONSTANT")
        key(o, "location", f, (x, y - 0.32 * d.BASE[a][0] - 0.05, z), interp="CONSTANT")

    def plano_mesa(o, f, x, y, z, s=1.0, giro=0.0):
        """Algo acostado sobre una mesa, con la cara hacia arriba y la parte de arriba hacia el fondo."""
        key(o, "scale", f, (s,) * 3, interp="CONSTANT")
        key(o, "rotation_euler", f, (-PI / 2, 0, giro), interp="CONSTANT")
        key(o, "location", f, (x, y, z), interp="CONSTANT")

    EX, EY, EZ = X + 0.7, 0.55, 0.62                                   # hoja sobre el escritorio
    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        if name in ("hook", "jc1", "jc2", "n26", "bloquea", "parlante", "todos", "abu1", "caja", "infinito", "inf2", "cenar", "fin"):
            con(despues, f0)
            con(lado, f0)
        elif name in ("n05", "firma", "cien", "mama1", "castigado"):
            con(antes, f0)
            con(mesita, f0)

        if name == "hook":                                             # los tres niños esconden su cero
            for k, (a, x) in enumerate(((ni, -0.72), (jn, 0.0), (hi, 0.72))):
                pon(a, f0, L(x), -0.5, -0.12 * (k - 1), ("worried", "panico", "sheepish")[k])
                sostiene(a, f0, e0[k], L(x), -0.5, 0.62)
                a.look(T(0.5), yaw=0.35 * (1 - k), pitch=0.0, dur=6)
                key(nums[k], "location", f0, (L(x), -0.6, HZ[a] + 0.36), interp="CONSTANT")
                key(nums[k], "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
                key(nums[k], "scale", f0, (1.0,) * 3, interp="CONSTANT")
                for q in range(f0, f1, 8):
                    key(e0[k], "rotation_euler", q, (0, 0.06 * (1 if (q // 8 + k) % 2 else -1), 0), interp="BEZIER")
            pl(f0, f1, (L(0.0), -3.9, 1.3), (L(0.0), 0, 1.0), (L(0.0), -3.3, 1.2), (L(0.0), 0, 0.98), lens=27)
        elif name == "cero":                                           # el cero, de cerca, tiembla
            con(despues, f0)
            pon(hi, f0, L(0.0), -0.5, 0.0, "panico")
            sostiene(hi, f0, e0[2], L(0.0), -0.5, 0.62)
            z = HZ[hi] * 0.5
            for q in range(f0, f1, 2):
                key(e0[2], "location", q, (L(0.0) + (0.012 if (q // 2) % 2 else -0.012), -0.75, z), interp="LINEAR")
            pl(f0, f1, (L(0.0), -1.85, z + 0.05), (L(0.0), 0, z), (L(0.0), -1.45, z + 0.04), (L(0.0), 0, z), lens=32)
        elif name == "n85":                                            # 1985: la niña, el cero y el bolígrafo
            pon(ni, f0, EX, 1.05, 0.0, "worried")
            ni.look(f0, yaw=-0.5, dur=1)
            ni.look(T(0.6), yaw=0.5, dur=7)
            ni.look(T(1.3), yaw=0.0, pitch=0.35, dur=5)
            ni.face(T(1.35), "grin")
            brazo(ni, 0, f0, (-1.2, 0, 0.2))
            plano_mesa(e0[0], f0, EX, EY, EZ, 0.6)
            con(bo, f0, (EX + 0.28, 0.72, EZ + 0.05))
            key(bo, "rotation_euler", f0, (0, 1.3, 0.4), interp="CONSTANT")
            pl(f0, f1, (EX - 0.15, -1.55, 1.25), (EX, 0.8, 0.8), (EX - 0.05, -1.2, 1.2), (EX, 0.8, 0.8), lens=30)
        elif name in ("dibuja", "ocho"):                               # desde arriba: el cero se vuelve ocho
            g = T(0.55) if name == "dibuja" else f0
            if name == "dibuja":
                plano_mesa(e0[0], f0, EX, EY, EZ, 0.6)
                vis(e0[0], g, False)
            plano_mesa(e8, g, EX, EY, EZ, 0.6)
            con(bo, f0, (EX, EY, EZ + 0.12))
            key(bo, "rotation_euler", f0, (0.9, 0, 0.5), interp="CONSTANT")
            for k, q in enumerate(range(f0, f1, 3)):                   # el bolígrafo dibuja dos vueltas
                a_ = k * 1.3
                key(bo, "location", q, (EX + 0.06 * math.sin(a_), EY + 0.02 + 0.05 * math.cos(a_ * 0.5), EZ + 0.12), interp="LINEAR")
            if name == "ocho":
                con(bo, f0, (EX + 0.25, EY - 0.1, EZ + 0.15))
            pl(f0, f1, (EX, EY - 0.38, EZ + 0.8), (EX, EY + 0.03, EZ), (EX, EY - 0.3, EZ + 0.66), (EX, EY + 0.03, EZ), lens=34)
        elif name in ("bisa", "gira", "castigo"):                      # la abuela de 1985 lo descubre
            bx = X - 0.55
            pon(ni, f0, EX, 1.05, -0.5, "worried" if name != "castigo" else "sad")
            ni.look(f0, yaw=-0.4, dur=1)
            pon(bi, f0, bx, 0.05, 0.25, "determined" if name == "bisa" else ("neutral" if name == "gira" else "angry"))
            if name == "castigo":
                bi.look(f0, yaw=0.5, dur=1)
                pose(bi, f0, "jarras")
                brazo(bi, 0, T(0.2), (-1.6, 0, 0.6), dur=5)
                pl(f0, f1, (X + 0.35, -2.7, 1.4), (X + 0.15, 0.5, 1.0), (X + 0.3, -2.3, 1.35), (X + 0.15, 0.5, 1.0), lens=27)
            else:
                sostiene(bi, f0, e8, bx, 0.05, 0.75, dz=0.25)
                if name == "gira":
                    bi.face(T(1.1), "proud")
                    key(e8, "rotation_euler", T(0.35), (0, 0, 0), interp="BEZIER")
                    key(e8, "rotation_euler", T(1.05), (0, -PI / 2, 0), interp="BEZIER")
                    z = HZ[bi] * 0.5 + 0.25
                    pl(f0, f1, (bx + 0.15, -1.55, z + 0.08), (bx, 0, z), (bx + 0.1, -1.25, z + 0.06), (bx, 0, z), lens=33)
                else:
                    bi.look(f0, yaw=0.0, pitch=-0.2, dur=1)
                    d.cu(bi, f0, f1, bx, 0.05, 0.25, d=2.2, side=0.3, lens=32)
        elif name in ("n05", "firma"):                                 # 2005: JC niño practica la firma
            pon(jn, f0, L(0.0), -0.05, 0.0, "determined")
            jn.look(f0, yaw=0.0, pitch=0.45, dur=1)
            brazo(jn, 0, f0, (-1.0, 0, 0.25))
            plano_mesa(cu, f0, L(0.0), -0.55, 0.42, 0.75)
            for k, o in enumerate(filas):                               # las firmas aparecen una tras otra
                q = f0 + 2 + k * max(1, (f1 - f0 - 6) // len(filas)) if name == "firma" else f0
                key(o, "scale", f0, (0.0,) * 3 if name == "firma" else (1.0,) * 3, interp="CONSTANT")
                key(o, "scale", q, (1.0,) * 3, interp="CONSTANT")
            con(bo2, f0, (L(0.15), -0.5, 0.55))
            key(bo2, "rotation_euler", f0, (0.4, 0, 0), interp="CONSTANT")
            for k, q in enumerate(range(f0, f1, 3)):
                key(bo2, "location", q, (L(0.15 + 0.1 * math.sin(k * 1.7)), -0.5 + 0.04 * math.cos(k * 0.9), 0.55), interp="LINEAR")
            for k, o in enumerate(bolas):
                con(o, f0, (L(-0.9 + 0.3 * k), -0.6 - 0.25 * (k % 2), 0.06))
            if name == "n05":
                jn.face(T(1.2), "grin")
                pl(f0, f1, (L(0.25), -2.9, 1.65), (L(0.0), -0.3, 0.6), (L(0.2), -2.4, 1.5), (L(0.0), -0.3, 0.6), lens=28)
            else:
                pl(f0, f1, (L(0.0), -1.1, 1.35), (L(0.0), -0.5, 0.42), (L(0.0), -0.95, 1.2), (L(0.0), -0.5, 0.42), lens=33)
        elif name == "cien":                                           # el cuaderno lleno y las hojas que vuelan
            pon(jn, f0, L(0.0), -0.2, 0.0, "proud")
            sostiene(jn, f0, cu, L(0.0), -0.2, 0.75, dz=0.15)
            rr = random.Random(9)
            for k, o in enumerate(bolas):
                vx, vz = rr.uniform(-1.0, 1.0), rr.uniform(1.6, 2.4)
                key(o, "scale", f0, (0.8,) * 3, interp="CONSTANT")
                for q in range(0, f1 - f0, 3):
                    t = q / 30
                    key(o, "location", f0 + q, (L((0.5 if vx > 0 else -0.5) + vx * t * 1.2), -0.7, max(0.06, 0.5 + vz * t - 3.5 * t * t)), interp="LINEAR")
            z = HZ[jn] * 0.5 + 0.15
            pl(f0, f1, (L(0.1), -2.4, z + 0.2), (L(0.0), 0, z), (L(0.05), -2.0, z + 0.15), (L(0.0), 0, z), lens=30)
        elif name in ("mama1", "castigado"):                           # la mamá de 2005 (la niña de 1985)
            mx = L(0.85)
            pon(jn, f0, L(-0.45), -0.35, 0.35, "sheepish" if name == "mama1" else "panico")
            jn.look(f0, yaw=0.4, dur=1)
            pon(ma, f0, mx, -0.45, -0.35, "wow" if name == "mama1" else "angry")
            if name == "mama1":
                sostiene(ma, f0, cu, mx, -0.45, 0.8, dz=0.2)
                ma.look(f0, pitch=0.25, dur=1)
                ma.face(T(0.9), "happy")
                d.cu(ma, f0, f1, mx, -0.45, -0.35, d=2.4, side=-0.3, lens=31)
            else:
                ma.face(f0, "shout")
                for i, w in ((0, 1), (1, -1)):
                    brazo(ma, i, f0, (-2.6, 0.2 * w, -0.3 * w), dur=4)
                z0 = 0.0
                for df, u in ((0, 0), (4, 0.3), (9, 0.0), (12, 0.06), (15, 0.0)):
                    key(jn.root, "location", f0 + df, z0 + u, index=2)
                for i, w in ((0, 1), (1, -1)):
                    brazo(jn, i, f0 + 1, (-2.5, 0, 0.45 * w), dur=4)
                pl(f0, f1, (L(0.2), -3.6, 1.55), (L(0.2), 0, 1.05), (L(0.2), -3.2, 1.5), (L(0.2), 0, 1.05), lens=27)
        elif name in ("n26", "bloquea"):                               # 2026: JC en el sofá, el hijo y el celular
            PX, PY, AS = L(-0.5), 0.42, 0.54
            d.sienta(jc, f0, PX, PY, 0.0, AS, "smile")
            jc.look(f0, yaw=-0.5, pitch=-0.2, dur=1)
            con(par, f0, (L(1.75), 0.9, 0.58))
            if name == "n26":
                con(cel, f0, (L(0.55), 0.55, 0.62))
                key(cel, "rotation_euler", f0, (-PI / 2 + 0.25, 0, 0.2), interp="CONSTANT")
                key(cel, "scale", f0, (0.55,) * 3, interp="CONSTANT")
                hi.move(f0, f1, (L(1.6), -0.4, 0), (L(0.85), -0.05, 0), gait="walk")
                hi.face(f0, "grin")
                brazo(hi, 0, f0, (-1.45, 0, 0))
                pl(f0, f1, (L(0.25), -3.2, 1.35), (L(0.2), 0.3, 0.95), (L(0.2), -2.7, 1.3), (L(0.2), 0.3, 0.95), lens=27)
            else:
                pon(hi, f0, L(1.0), -0.25, -0.3, "grin")
                pose(hi, f0, "hoja")
                z = HZ[hi] * 0.5
                key(cel, "scale", f0, (0.55,) * 3, interp="CONSTANT")
                key(cel, "rotation_euler", f0, (0.3, 0, -0.3), interp="CONSTANT")
                key(cel, "location", f0, (L(0.92), -0.5, z + 0.05), interp="CONSTANT")
                hi.look(f0, pitch=0.35, yaw=-0.15, dur=1)
                for q in range(f0, f1, 7):
                    key(hi.shoulders[1], "rotation_euler", q, (-1.5 + (0.12 if (q // 7) % 2 else 0), 0, 0), interp="BEZIER")
                d.cu(hi, f0, f1, L(1.0), -0.25, -0.3, d=1.8, side=-0.25, lens=32)
        elif name == "bloq":                                           # la pantalla: BLOQUEADA
            con(despues, f0)
            pon(hi, f0, L(1.0), -0.25, 0.0, "grin")
            key(cel, "scale", f0, (1.0,) * 3, interp="CONSTANT")
            key(cel, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
            key(cel, "location", f0, (L(1.0), -0.75, 0.95), interp="CONSTANT")
            key(blo, "scale", f0, (0.0,) * 3, interp="CONSTANT")
            key(blo, "scale", T(0.3), (1.0,) * 3, interp="CONSTANT")
            pl(f0, f1, (L(1.0), -1.85, 0.97), (L(1.0), 0, 0.95), (L(1.0), -1.6, 0.97), (L(1.0), 0, 0.95), lens=32)
        elif name == "parlante":                                       # «Nueva nota de Nico: cero»
            con(par, f0, (L(1.75), 0.9, 0.58))
            for q in range(f0, f1, 4):
                v = 1.0 + (0.18 if (q // 4) % 2 else 0)
                key(aro, "scale", q, (v, v, 1.0), interp="BEZIER")
            pl(f0, f1, (L(1.6), 0.0, 1.1), (L(1.75), 0.9, 0.75), (L(1.65), 0.25, 1.05), (L(1.75), 0.9, 0.75), lens=32)
        elif name == "todos":                                          # JC se gira despacio hacia su hijo
            PX, PY, AS = L(-0.5), 0.42, 0.54
            d.sienta(jc, f0, PX, PY, 0.0, AS, "wow")
            jc.look(f0, yaw=0.0, dur=1)
            jc.look(T(0.2), yaw=0.75, dur=8)
            pon(hi, f0, L(1.0), -0.25, -0.3, "panico")
            pose(hi, f0, "hoja")
            key(cel, "scale", f0, (0.55,) * 3, interp="CONSTANT")
            key(cel, "location", f0, (L(0.92), -0.5, HZ[hi] * 0.5 + 0.05), interp="CONSTANT")
            key(cel, "rotation_euler", f0, (0.3, 0, -0.3), interp="CONSTANT")
            con(par, f0, (L(1.75), 0.9, 0.58))
            pl(f0, f1, (L(0.25), -2.7, 1.25), (L(0.25), 0.2, 0.9), (L(0.25), -2.35, 1.2), (L(0.25), 0.2, 0.9), lens=28)
        elif name in ("jc1", "jc2"):                                   # «En mi época éramos más listos»
            pon(jc, f0, L(-0.2), -0.2, 0.4, "proud")
            pose(jc, f0, "jarras")
            pon(hi, f0, L(0.9), -0.35, -0.4, "sheepish")
            hi.look(f0, yaw=-0.2, pitch=-0.2, dur=1)
            con(par, f0, (L(1.75), 0.9, 0.58))
            if name == "jc1":
                jc.look(f0, yaw=0.3, pitch=0.2, dur=1)
                pl(f0, f1, (L(0.35), -3.4, 1.5), (L(0.35), 0, 1.05), (L(0.35), -3.0, 1.45), (L(0.35), 0, 1.05), lens=28)
            else:
                jc.face(f0, "grin")
                jc.look(f0, yaw=0.0, pitch=0.1, dur=1)
                jc.look(T(0.9), yaw=0.15, pitch=-0.1, dur=6)
                d.cu(jc, f0, f1, L(-0.2), -0.2, 0.4, d=2.0, side=0.25, lens=33)
        elif name in ("abu1", "caja"):                                 # la abuela llega con la caja
            pon(jc, f0, L(-0.45), -0.2, 0.35, "wow")
            jc.look(f0, yaw=0.6, dur=1)
            pon(hi, f0, L(0.2), -0.35, 0.25, "wow")
            if name == "abu1":
                ab.move(f0, T(0.7), (L(2.0), 0.6, 0), (L(1.4), -0.15, 0), gait="walk")
                pon(ab, T(0.7), L(1.4), -0.15, -0.35, "happy")
                ab.face(f0, "grin")
                pose(ab, f0, "carga")
                con(cj, f0, (L(1.8), 0.2, 0.7))
                for q, (x, y) in ((f0, (L(2.0), 0.6)), (T(0.7), (L(1.4), -0.15))):
                    key(cj, "location", q, (x - 0.2, y - 0.45, 0.7), interp="LINEAR")
                key(cj, "scale", f0, (0.9,) * 3, interp="CONSTANT")
                key(cj, "rotation_euler", f0, (0, 0, -0.35), interp="CONSTANT")
                pl(f0, f1, (L(0.75), -3.8, 1.5), (L(0.8), 0.4, 1.05), (L(0.7), -3.4, 1.45), (L(0.7), 0.4, 1.05), lens=26)
            else:
                pon(ab, f0, L(1.4), -0.15, -0.35, "grin")
                pose(ab, f0, "out")
                cx, cy = L(0.95), -0.75
                con(cj, f0, (cx, cy, 0.0))
                key(cj, "rotation_euler", f0, (0, 0, -0.2), interp="CONSTANT")
                key(tapa, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
                key(tapa, "rotation_euler", T(0.25), (-1.9, 0, 0), interp="BEZIER")
                cosas = ((cu, 0.55, -0.25, 0.25), (ec, 0.5, 0.2, -0.3), (e8, 0.5, 0.05, 0.1))
                for k, (o, s, dx, rz) in enumerate(cosas):              # salen el cuaderno, un cero y el «infinito»
                    q = T(0.35) + 3 * k
                    key(o, "scale", f0, (0.0,) * 3, interp="CONSTANT")
                    key(o, "scale", q, (s,) * 3, interp="CONSTANT")
                    key(o, "rotation_euler", q, (0, -PI / 2 if o is e8 else rz, rz), interp="CONSTANT")
                    key(o, "location", q, (cx + dx * 0.3, cy, 0.3), interp="BEZIER")
                    key(o, "location", q + 9, (cx + dx, cy - 0.05, 1.05 + 0.12 * k), interp="BEZIER")
                pl(f0, f1, (L(0.75), -2.7, 1.45), (L(0.85), -0.5, 0.75), (L(0.75), -2.3, 1.35), (L(0.85), -0.5, 0.8), lens=29)
        elif name in ("infinito", "inf2"):                             # «¿Y este infinito de quién es?»
            pon(hi, f0, L(0.45), -0.35, 0.35, "neutral")
            pon(ab, f0, L(1.35), -0.15, -0.4, "happy" if name == "infinito" else "worried")
            ab.look(f0, yaw=-0.2, pitch=0.15, dur=1)
            sostiene(hi, f0, e8, L(0.45), -0.35, 0.62, rotz=-PI / 2)
            if name == "infinito":
                pon(jc, f0, L(-0.5), -0.1, 0.4, "wow")
                hi.look(f0, yaw=0.4, dur=1)
                pl(f0, f1, (L(0.55), -3.3, 1.4), (L(0.55), 0, 0.95), (L(0.55), -2.9, 1.35), (L(0.55), 0, 0.95), lens=28)
            else:
                ab.face(T(0.5), "sheepish")
                z = HZ[hi] * 0.5
                pl(f0, f1, (L(0.95), -1.75, 1.35), (L(1.3), -0.15, 1.55), (L(0.98), -1.5, 1.38), (L(1.3), -0.15, 1.6), lens=30)
        elif name == "cenar":                                          # «¡A cenar!» y sale corriendo
            pon(hi, f0, L(0.45), -0.35, 0.35, "wow")
            sostiene(hi, f0, e8, L(0.45), -0.35, 0.62, rotz=-PI / 2)
            ab.move(f0, f1, (L(1.35), -0.15, 0), (L(3.3), 1.5, 0), gait="run")
            ab.face(f0, "panico")
            pose(ab, f0, "carga")
            pon(jc, f0, L(-0.5), -0.1, 0.4, "laugh")
            pl(f0, f1, (L(0.8), -3.6, 1.45), (L(1.0), 0.4, 1.0), (L(1.0), -3.2, 1.45), (L(1.4), 0.6, 1.0), lens=27)
        elif name == "fin":                                            # padre e hijo se miran
            pon(jc, f0, L(-0.25), -0.25, 0.3, "sheepish")
            pon(hi, f0, L(0.55), -0.35, -0.3, "grin")
            jc.look(f0, yaw=0.4, pitch=0.15, dur=1)
            hi.look(f0, yaw=-0.4, pitch=-0.2, dur=1)
            jc.look(T(0.7), yaw=0.0, dur=6)
            hi.look(T(0.7), yaw=0.0, dur=6)
            pose(jc, f0, "out")
            sostiene(hi, f0, e8, L(0.55), -0.35, 0.62, rotz=-PI / 2)
            pl(f0, f1, (L(0.15), -3.0, 1.35), (L(0.15), 0, 1.0), (L(0.15), -2.7, 1.3), (L(0.15), 0, 1.0), lens=28)
        else:
            raise ValueError("plano sin escena: " + name)

    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    quien = {"bisa": bi, "mama": ma, "jc": jc, "abuela": ab, "hijo": hi}
    d.cierra(END, quien, tl["lines"], ("sal_luz", "cua_luz"), (hoja,))
    return END
