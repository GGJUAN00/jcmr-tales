"""En este pueblo, el que pierde una discusión es el hijo por 24 horas.
Cuatro sets separados: PATIO, COCINA, CUARTO y TIENDA. Corbata roja = "papá"; gorra de hélice = "hijo".
Los tiempos de cada plano salen de shots.json (armar.mjs)."""
import json, math, os, random
import bpy
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_sombra as S
import isla_abuela as AA  # noqa
import isla_risa as RI
import isla_roblox as RB
import isla_mascota as M
import isla_jc as JCM
from isla_vida import vida, gestos, postura, camara_viva

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
PAT, COC, CUA, TIE = 0, 60, 120, 180
PI = math.pi
def bigotito(av):
    import isla_pelo
    isla_pelo.bigote(av, "#17100c", ancho=0.105, grueso=0.016, z=-0.092, fino=True)


R2.OUTFITS["papa_jc"] = dict(skin="#8d5a3b", shirt=("polo", "#d3dff3", "#b4c5e4", "#8fa3c8"), sleeve=("cuff", "#d3dff3"),
                             pants=("formal", "#1d3a8a"), shoe="#3b2414", sole="#1e1e1e", hair=("buzz", "#17100c"),
                             extras=[bigotito])


def yaw_to(p, q):
    return math.atan2(q[0] - p[0], -(q[1] - p[1]))


def vis(o, f, on):
    s = getattr(o, "_", None)
    v = o.get("s0", 1.0) if on else 0.0
    key(o, "scale", f, (v, v, v), interp="CONSTANT")


def corbata(name, parent=None, loc=(0, 0, 0), size=1.0, rot=(0, 0, 0)):
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    g["s0"] = size
    m = LK.plastic("#f01828", 0.45)
    prof = [(0.0, 0.055), (-0.10, 0.05), (-0.13, 0.045), (-0.52, 0.10), (-0.62, 0.0)]
    vs, fs = [], []
    for z, w in prof:
        vs += [(-w, -0.02, z), (w, -0.02, z), (w, 0.02, z), (-w, 0.02, z)]
    for k in range(len(prof) - 1):
        a, b = 4 * k, 4 * k + 4
        fs += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1), (a + 2, a + 3, b + 3, b + 2), (a + 3, a, b, b + 3)]
    fs.append((3, 2, 1, 0))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    me.update()
    o = link(bpy.data.objects.new(name + "_tela", me))
    o.parent = g
    box(name + "_nudo", (0.15, 0.08, 0.12), (0, -0.01, -0.03), LK.plastic("#c40f1e", 0.45), g, bevel=0.02)
    for k in range(3):
        box(name + "_raya", (0.10 + 0.03 * k, 0.012, 0.022), (0, -0.026, -0.23 - 0.1 * k), "#ffd23f", g, rot=(0, 0.5, 0))
    return g


def gorra(name, head, z, r):
    g = empty(name, (0, 0, z), head)
    g["s0"] = 1.0
    sphere(name + "_copa", r, (0, 0, 0), LK.plastic("#ffd23f", 0.4), g, scale=(1.02, 1.02, 0.62), seg=24)
    for k, c in enumerate(("#e8322e", "#2f6fdc", "#2eae5a")):
        o = sphere(name + "_gajo", r * 1.012, (0, 0, 0), LK.plastic(c, 0.4), g, scale=(0.32, 1.03, 0.63), seg=20)
        o.rotation_euler = (0, 0, k * PI / 3)
    box(name + "_visera", (r * 1.3, r * 0.7, 0.045), (0, -r * 1.12, -0.02), LK.plastic("#e8322e", 0.4), g, bevel=0.02, rot=(-0.22, 0, 0))
    cyl(name + "_eje", 0.02, 0.16, (0, 0, r * 0.62 + 0.06), "#dddddd", g)
    h = empty(name + "_helice", (0, 0, r * 0.62 + 0.14), g)
    for s, c in ((-1, "#e8322e"), (1, "#2f6fdc")):
        box(name + "_aspa", (0.26, 0.09, 0.02), (0.15 * s, 0, 0), LK.plastic(c, 0.4), h, bevel=0.01, rot=(0.35 * s, 0, 0))
    return g, h


def telefono(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), size=1.0):
    g = empty(name, loc, parent)
    g.rotation_euler = rot
    g["s0"] = size
    box(name + "_c", (0.2, 0.03, 0.38), (0, 0, 0), LK.plastic("#14141b", 0.25), g, bevel=0.02)
    box(name + "_p", (0.18, 0.01, 0.34), (0, -0.018, 0), C.glow("#2ed16a", 1.4), g)
    C.text(name + "_t1", "EL", (0, -0.03, 0.07), 0.07, "#ffffff", g, emit=1.5, depth=0.003)
    C.text(name + "_t2", "JEFE", (0, -0.03, 0.0), 0.07, "#ffffff", g, emit=1.5, depth=0.003)
    sphere(name + "_b", 0.03, (0, -0.026, -0.1), C.glow("#ff3b4e", 2), g, seg=10)
    return g


def nave(name, c1, c2):
    g = empty(name, FAR)
    g["s0"] = 1.0
    sphere(name + "_c", 0.13, (0, 0, 0), LK.plastic(c1, 0.3), g, scale=(0.8, 2.0, 0.7), seg=16)
    sphere(name + "_v", 0.08, (0, -0.07, 0.07), LK.plastic("#bfeaff", 0.1), g, scale=(0.8, 1.2, 0.8), seg=12)
    for s in (-1, 1):
        box(name + "_ala", (0.24, 0.14, 0.03), (0.17 * s, 0.07, 0), LK.plastic(c2, 0.4), g, bevel=0.01, rot=(0, 0, 0.35 * s))
        cyl(name + "_m", 0.035, 0.12, (0.1 * s, 0.24, 0), C.glow("#ffb347", 3), g, rot=(PI / 2, 0, 0))
    return g


def marcas(name, n, parent, loc, w, h, color="#1b1530", cols=None):
    """n palitos en grupos de cinco (el quinto cruza), en una sola malla."""
    vs, fs = [], []
    gr = math.ceil(n / 5)
    cols = cols or max(4, round(math.sqrt(gr * 1.5)))
    rows = math.ceil(gr / cols)
    cw, ch = w / cols, h / rows

    def seg(x0, z0, x1, z1, t):
        dx, dz = x1 - x0, z1 - z0
        L = math.hypot(dx, dz)
        nx, nz = -dz / L * t, dx / L * t
        b = len(vs)
        vs.extend([(x0 - nx, 0, z0 - nz), (x1 - nx, 0, z1 - nz), (x1 + nx, 0, z1 + nz), (x0 + nx, 0, z0 + nz)])
        fs.append((b, b + 1, b + 2, b + 3))
    for i in range(n):
        g, k = divmod(i, 5)
        x0, z0 = -w / 2 + (g % cols) * cw, h / 2 - (g // cols + 1) * ch
        t = min(cw, ch) * 0.045
        if k < 4:
            x = x0 + cw * (0.2 + 0.18 * k)
            seg(x, z0 + ch * 0.15, x, z0 + ch * 0.85, t)
        else:
            seg(x0 + cw * 0.08, z0 + ch * 0.25, x0 + cw * 0.88, z0 + ch * 0.75, t)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat(color, 0.6))
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    o.location = loc
    return o


def chulo(name, parent, loc, s=0.1):
    g = empty(name, loc, parent)
    box(name + "_a", (s * 0.28, 0.01, s * 0.6), (-s * 0.25, 0, -s * 0.12), "#17a34a", g, rot=(0, -0.75, 0))
    box(name + "_b", (s * 0.28, 0.01, s * 1.15), (s * 0.22, 0, s * 0.1), "#17a34a", g, rot=(0, 0.6, 0))
    return g


# ================================================================ sets
def set_patio():
    box("pasto", (70, 70, 0.1), (0, 0, -0.05), LK.grass())
    box("camino", (1.8, 9, 0.03), (0, 1.0, 0.0), LK.flagstone())
    RI._casita("casa", (0, 7.5, 0), 0, 9, 5, 5.0, "#ffb84d", "#e8322e", seed=3)
    RI._casita("vec1", (-12, 9, 0), 0, 7, 5, 5.0, "#5fd0c5", "#7b3fa0", seed=5)
    RI._casita("vec2", (12, 9, 0), 0, 7, 5, 5.0, "#ff8fb8", "#1d3a8a", seed=6)
    RI._casita("vec3", (-13, -9, 0), PI, 7, 5, 5.0, "#ffe066", "#2eae5a", seed=7)
    RI._casita("vec4", (13, -9, 0), PI, 7, 5, 5.0, "#a8d8ff", "#e8322e", seed=8)
    RI._casita("vec5", (0, -16, 0), PI, 9, 5, 5.0, "#c9a7ff", "#ff7b1c", seed=9)
    for k, (x, y) in enumerate(((-5.6, 4.5), (5.8, 4.2), (-7.5, -2), (7.8, -1.5), (-4.8, -9), (5.2, -10))):
        C.tree(f"arbol{k}", (x, y, 0), h=3.0, seed=k)
    blanco = LK.plastic("#ffffff", 0.5)
    for s in (-1, 1):
        for k in range(12):
            box("cerca", (0.16, 0.06, 0.8), (s * (1.5 + k * 0.42), 4.2, 0.4), blanco, bevel=0.03)
        box("cerca_h", (4.9, 0.04, 0.1), (s * 3.8, 4.24, 0.5), blanco)
        for k in range(6):
            x = s * (1.4 + k * 0.7)
            sphere("flor", 0.12, (x, 3.7, 0.3), LK.plastic(("#ff4f7b", "#ffd23f", "#c86bff")[k % 3], 0.5), seg=10)
            cyl("tallo", 0.02, 0.3, (x, 3.7, 0.15), "#2b8a2a")


def set_cocina():
    g = C.room("coc", (COC, 0, 0), (7.4, 6, 3.4), wall="#ffd166", floor=C.floor_tiles("#fff7e6", "#4fb3bf"), wainscot="#2a9d8f")
    C.area_light("coc_luz", (COC, -3.2, 3.2), 4.0, 68, "#fff2dc", rot=(0.95, 0, 0))
    C.fridge("nevera", (-2.4, 2.45, 0), parent=g)
    papel = empty("hoja_jc", (-2.4, 2.45 - 0.46, 1.32), g)
    papel["s0"] = 1.0
    box("hoja_jc_p", (0.7, 0.01, 0.98), (0, 0.012, 0), "#fffdf2", papel)
    C.text("hoja_jc_t", "JC PERDIÓ", (0, -0.005, 0.41), 0.1, "#e8322e", papel, depth=0.003)
    marcas("hoja_jc_m", 412, papel, (0, -0.002, -0.06), 0.62, 0.76)
    hp = empty("hoja_papa", (-2.4, 2.45 - 0.46, 1.32), g)
    hp["s0"] = 1.0
    box("hoja_papa_p", (0.7, 0.01, 0.98), (0, 0.0, 0), "#fffdf2", hp)
    C.text("hoja_papa_t", "PAPÁ PERDIÓ", (0, -0.017, 0.39), 0.088, "#2f6fdc", hp, depth=0.003)
    marcas("hoja_papa_m", 8, hp, (0, -0.014, -0.02), 0.6, 0.4, cols=2)
    C.text("hoja_papa_a", "a propósito :)", (0, -0.017, -0.4), 0.07, "#e8322e", hp, depth=0.003)
    mad = LK.wood("#f3f0ea", "#dcd6ca", 3.0)
    box("meson", (3.0, 0.7, 0.9), (0.4, 2.5, 0.45), mad, g, bevel=0.03)
    box("meson_t", (3.1, 0.76, 0.07), (0.4, 2.48, 0.93), LK.plastic("#e76f51", 0.3), g, bevel=0.02)
    mic = empty("micro", (0.4, 2.5, 0.97), g)
    box("micro_c", (0.95, 0.5, 0.55), (0, 0, 0.28), LK.plastic("#e8eaee", 0.3), mic, bevel=0.03)
    box("micro_v", (0.6, 0.02, 0.4), (-0.12, -0.25, 0.28), C.glow("#ffcf6b", 0.9), mic)
    box("micro_d", (0.2, 0.02, 0.1), (0.33, -0.255, 0.42), "#14141b", mic)
    C.text("micro_h", "NO", (0.33, -0.27, 0.42), 0.09, "#ff4040", mic, emit=3, depth=0.003)
    box("vent", (1.5, 0.05, 1.1), (0.4, 2.88, 2.3), C.glow("#6fc4ff", 0.55), g)
    box("vent_m", (1.7, 0.04, 1.3), (0.4, 2.9, 2.3), "#ffffff", g)
    mesa = empty("mesa", (0.6, 0.1, 0), g)
    box("mesa_t", (1.9, 1.1, 0.08), (0, 0, 0.74), LK.wood("#c98645", "#9c5f2b", 2.0), mesa, bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("mesa_p", (0.09, 0.09, 0.72), (0.85 * sx, 0.45 * sy, 0.36), LK.wood("#c98645", "#9c5f2b", 2.0), mesa)
    # brócoli en plato
    pl = empty("plato", (0, 0, 0.8), mesa)
    pl["s0"] = 1.0
    cyl("plato_c", 0.27, 0.03, (0, 0, 0), LK.plastic("#ffffff", 0.3), pl, verts=24)

    def broc(n, par, x, y, z, s=1.0):
        cyl(n + "_t", 0.035 * s, 0.13 * s, (x, y, z + 0.06 * s), LK.plastic("#9bd35a", 0.6), par)
        for q in range(5):
            sphere(n + "_h", 0.062 * s, (x + 0.05 * s * math.cos(q * 1.26), y + 0.05 * s * math.sin(q * 1.26), z + 0.15 * s), LK.plastic("#2f9e3f", 0.8), par, seg=8)
        sphere(n + "_h", 0.07 * s, (x, y, z + 0.19 * s), LK.plastic("#38b24a", 0.8), par, seg=8)
    for k in range(5):
        broc(f"broc{k}", pl, 0.13 * math.cos(k * 1.26), 0.13 * math.sin(k * 1.26), 0.02, 1.15)
    # planta sospechosa
    pt = empty("planta", (2.75, 0.9, 0), g)
    cyl("planta_m", 0.32, 0.5, (0, 0, 0.25), LK.plastic("#ff7b1c", 0.5), pt, verts=20)
    for k in range(9):
        a = k * 0.7
        box("planta_h", (0.12, 0.03, 0.8), (0.18 * math.cos(a), 0.18 * math.sin(a), 0.85), LK.leaf(), pt, rot=(0.35 * math.sin(a), 0.35 * math.cos(a), a), bevel=0.01)
    esc = empty("escondido", (0, 0, 0), pt)
    esc["s0"] = 1.0
    for k in range(6):
        broc(f"esc{k}", esc, 0.24 * math.cos(k * 1.05), 0.24 * math.sin(k * 1.05), 0.48 + 0.03 * (k % 2), 1.5)
    # cuentas
    cu = empty("cuentas", (0, 0, 0.79), mesa)
    cu["s0"] = 1.0
    rr = random.Random(5)
    for k in range(34):
        q = empty(f"cuenta{k}", (rr.uniform(-0.6, 0.6), rr.uniform(-0.32, 0.32), 0.006 + k * 0.012), cu)
        q.rotation_euler = (rr.uniform(-0.05, 0.05), rr.uniform(-0.05, 0.05), rr.uniform(-0.7, 0.7))
        box("cu_p", (0.36, 0.48, 0.008), (0, 0, 0), "#ffffff", q)
        C.text("cu_t", "PAGAR", (0, 0.1, 0.008), 0.1, "#e8322e", q, rot=(0, 0, 0), depth=0.002)
        for j in range(3):
            box("cu_l", (0.26, 0.02, 0.003), (0, -0.02 - 0.06 * j, 0.006), "#8a93a5", q)
    # gotera
    bal = empty("balde", (-1.0, 0.0, 0), g)
    bal["s0"] = 1.0
    cyl("balde_c", 0.3, 0.42, (0, 0, 0.21), LK.plastic("#2f6fdc", 0.4), bal, verts=22)
    cyl("balde_a", 0.27, 0.02, (0, 0, 0.42), LK.plastic("#8fdcff", 0.1), bal, verts=22)
    gotas = []
    for k in range(3):
        d = sphere(f"gota{k}", 0.06, (-1.0, 0.0, 3.2), LK.plastic("#5cc8ff", 0.08), g, scale=(0.8, 0.8, 1.3), seg=10)
        gotas.append(d)
    # sillón del rey
    tr = empty("trono", (-0.2, 0.9, 0), g)
    tr["s0"] = 1.0
    rojo = LK.plastic("#c2185b", 0.7)
    box("tr_a", (1.3, 0.9, 0.5), (0, 0, 0.27), rojo, tr, bevel=0.1)
    box("tr_e", (1.3, 0.3, 1.7), (0, 0.45, 0.9), rojo, tr, bevel=0.12)
    for s in (-1, 1):
        box("tr_b", (0.26, 0.9, 0.8), (0.7 * s, 0, 0.45), rojo, tr, bevel=0.1)
        sphere("tr_o", 0.11, (0.6 * s, 0.4, 1.8), LK.plastic("#ffd23f", 0.2), tr, seg=12)
    # lista de 47 tareas en la pared derecha
    li = empty("lista", (2.55, 2.84, 1.62), g)
    box("li_p", (1.5, 0.02, 2.3), (0, 0, 0), "#fffdf2", li)
    C.text("li_t", "TAREAS DE PAPÁ", (0, -0.02, 1.0), 0.15, "#e8322e", li, depth=0.004)
    tar = ["40  Pagar la luz", "41  Gotera", "42  Llamar al jefe", "43  Lavar platos", "44  Sacar basura", "45  Otra vez el jefe", "46  Bañar al perro", "47  JUGAR CON JC"]
    chs = []
    for k, tx in enumerate(tar):
        z = 0.74 - k * 0.235
        ult = k == 7
        if ult:
            box("li_u", (1.44, 0.008, 0.25), (0, -0.013, z), "#ffe14d", li)
        C.text(f"li_{k}", tx, (-0.42, -0.022, z), 0.115 if not ult else 0.12, "#1b1530", li, align="LEFT", depth=0.003)
        box("li_c", (0.17, 0.008, 0.17), (-0.6, -0.016, z), "#1b1530", li)
        box("li_c2", (0.135, 0.01, 0.135), (-0.6, -0.018, z), "#ffffff", li)
        if not ult:
            chs.append(chulo(f"li_ch{k}", li, (-0.6, -0.03, z), 0.17))
    return dict(plato=pl, esc=esc, cuentas=cu, balde=bal, gotas=gotas, trono=tr, hoja_papa=hp, chs=chs, mesa=mesa, hoja_jc=papel, planta=pt)


def set_cuarto():
    g = C.room("cua", (CUA, 0, 0), (7, 6, 3.4), wall="#6ec6ff", floor=LK.wood("#e0a868", "#b97a3e", 2.0), wainscot="#ff7eb6")
    C.area_light("cua_luz", (CUA, -3.2, 3.2), 4.0, 68, "#fff2dc", rot=(0.95, 0, 0))
    C.bed("cama", (-2.1, 1.5, 0), 0.0, sheet="#ffd23f", blanket="#e8322e", parent=g)
    for w, h, x, z, c in ((1.5, 1.1, 1.6, 2.1, "#9fdcff"),):
        box("cv", (w, 0.05, h), (x, 2.88, z), C.glow("#6fc4ff", 0.55), g)
        box("cv_m", (w + 0.2, 0.04, h + 0.2), (x, 2.9, z), "#ffffff", g)
    box("tapete", (3.4, 2.4, 0.03), (0.7, -0.1, 0.012), LK.checker("#ffd23f", "#2eae5a", 5.0, 0.8), g, bevel=0.01)
    rel, hh, mm, _ = AA.reloj_pared("reloj", (0, 2.82, 2.35), g, size=1.5)
    rr = random.Random(12)
    des = empty("desorden", (0, 0, 0), g)
    des["s0"] = 1.0
    deb = empty("debajo", (0, 0, 0), g)
    deb["s0"] = 1.0
    cols = ("#e8322e", "#2f6fdc", "#2eae5a", "#c86bff", "#ff7b1c", "#ffffff")
    for k in range(26):
        c = LK.plastic(rr.choice(cols), 0.6)
        sz = (rr.uniform(0.18, 0.4), rr.uniform(0.18, 0.4), rr.uniform(0.08, 0.25))
        box("ds", sz, (rr.uniform(-1.6, 2.4), rr.uniform(-1.0, 1.8), sz[2] / 2 + 0.03), c, des, bevel=0.03, rot=(0, 0, rr.uniform(0, 3)))
    for k in range(30):
        c = LK.plastic(rr.choice(cols), 0.6)
        s = rr.uniform(0.16, 0.34)
        x = -1.38 + rr.uniform(-0.1, 0.45)
        box("db", (s, s, s * 0.7), (x, rr.uniform(0.4, 2.3), 0.1 + rr.uniform(0, 0.36)), c, deb, bevel=0.03, rot=(rr.uniform(-0.5, 0.5), rr.uniform(-0.5, 0.5), rr.uniform(0, 3)))
    blo = empty("bloques", (0.7, -0.3, 0.03), g)
    blo["s0"] = 1.0
    n = 0
    for x, y, h in ((-0.95, 0.5, 5), (-0.6, 0.65, 3), (0.95, 0.55, 6), (0.62, 0.7, 2), (-0.85, -0.35, 1), (0.9, -0.3, 2), (0.0, 0.85, 4)):
        for z in range(h):
            box("bl", (0.24, 0.24, 0.24), (x, y, 0.12 + z * 0.245), LK.plastic(cols[n % 5], 0.35), blo, bevel=0.025, rot=(0, 0, 0.1 * (n % 3)))
            n += 1
    return dict(des=des, deb=deb, blo=blo, hh=hh, mm=mm)


def set_tienda():
    g = C.room("tie", (TIE, 0, 0), (8, 6, 3.6), wall="#c9f2c7", floor=C.floor_tiles("#ffffff", "#ff8fb8"), wainscot="#e8322e")
    C.area_light("tie_luz", (TIE, -3.2, 3.3), 4.0, 44, "#fff8ec", rot=(0.95, 0, 0))
    rr = random.Random(8)
    cols = ("#e8322e", "#2f6fdc", "#ffd23f", "#ff7b1c", "#c86bff", "#2eae5a")
    for r in range(4):
        box("est", (7.0, 0.6, 0.07), (0, 2.5, 0.3 + r * 0.75), LK.plastic("#ffffff", 0.4), g, bevel=0.01)
        for k in range(15):
            c = cols[(k // 3 + r) % 6]
            b = empty("cj", (-3.2 + k * 0.455, 2.35, 0.34 + r * 0.75), g)
            box("cj_c", (0.38, 0.18, 0.56), (0, 0, 0.28), LK.plastic(c, 0.4), b, bevel=0.01)
            sphere("cj_o", 0.1, (0, -0.1, 0.22), LK.plastic("#fff3c4", 0.5), b, scale=(1, 0.25, 1), seg=12)
            box("cj_b", (0.3, 0.012, 0.1), (0, -0.095, 0.46), "#ffffff", b)
    h = empty("cereal", (0, 0, 0), g)
    h["s0"] = 1.0
    box("ce_c", (0.62, 0.2, 0.9), (0, 0, 0.45), LK.plastic("#ff2e63", 0.35), h, bevel=0.015)
    C.text("ce_1", "NAVE", (0, -0.115, 0.74), 0.17, "#ffffff", h, depth=0.01)
    C.text("ce_2", "CRUNCH", (0, -0.115, 0.6), 0.13, "#ffe14d", h, depth=0.01)
    sphere("ce_b", 0.19, (0, -0.11, 0.33), LK.plastic("#fff3c4", 0.5), h, scale=(1, 0.2, 0.8), seg=18)
    cyl("ce_s", 0.15, 0.02, (0.2, -0.125, 0.12), LK.plastic("#ffe14d", 0.4), h, rot=(PI / 2, 0, 0), verts=18)
    C.text("ce_3", "¡JUGUETE!", (0.2, -0.145, 0.12), 0.05, "#e8322e", h, depth=0.004)
    return dict(cereal=h)


# ================================================================ escena
def build(talk):
    reset()
    J = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    SH = [(F(a), F(b), n) for a, b, n in J["shots"]]
    AT = J["at"]
    END = F(J["duration"])
    LK.Sky(zenith="#1f86f5", horizon="#c9efff")
    LK.post(bloom=0.3)
    cam = Cam(lens=30)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 4.0
    camara_viva(cam, amp=0.025)
    # luz suave de cara: acompaña a la cámara, abre las sombras de la gorra y da brillo a los ojos
    ld = bpy.data.lights.new("luz_cara", "AREA")
    ld.energy, ld.size, ld.color, ld.use_shadow = 20, 1.6, (1.0, 0.95, 0.88), False
    lc = link(bpy.data.objects.new("luz_cara", ld))
    lc.parent = cam.cam
    lc.location = (-0.5, 0.7, 0)

    set_patio()
    K = set_cocina()
    Q = set_cuarto()
    V = set_tienda()

    jc = JCM.make_jc(FAR, scale=0.82, props=False)
    papa = R2.make("papa_jc", FAR, scale=1.12, name="Papa")
    mama = R2.make("maestra", FAR, scale=1.05, name="Mama")
    lina = R2.make("lina", FAR, scale=0.72, name="Lina")
    abu = R2.make("abuela", FAR, scale=0.92, name="Abuela")
    tio = R2.make("efrain", FAR, scale=1.05, name="Tio")
    avs = (jc, papa, mama, lina, abu, tio)
    BASE = {a: tuple(a.root.scale) for a in avs}
    dog = S.perro("Perro", FAR)
    HZ = {a: (2.04 if a is jc else 2.0) * BASE[a][0] for a in avs}

    # corbatas y gorras
    tie = {a: corbata("corb_" + a.name, a.torso, (0, -0.235, 0.40), 1.05) for a in (papa, lina, mama)}
    tie[jc] = corbata("corb_JC", jc.torso, (0, -0.33, 0.52), 1.15, rot=(-0.30, 0, 0))
    tie["dog"] = corbata("corb_dog", dog.head, (0, -0.10, -0.16), 0.75)
    cap = {}
    for a in avs:
        z, r = (0.30, 0.43) if a is jc else (0.285, 0.352)
        cap[a], h = gorra("gorra_" + a.name, a.head, z, r)
        key(h, "rotation_euler", 1, (0, 0, 0), interp="LINEAR")
        key(h, "rotation_euler", END, (0, 0, END * 0.55), interp="LINEAR")
    y67 = jc.n67.location.y
    vuela = corbata("corb_vuela", None, FAR, 1.5)
    # llaves del perro
    ll = empty("llaves", (0, -0.5, -0.06), dog.head)
    ll["s0"] = 0.62
    torus("ll_aro", 0.09, 0.015, (0, 0, -0.08), LK.plastic("#ffd23f", 0.2), ll, rot=(PI / 2, 0, 0))
    for k in range(4):
        q = empty("ll_k", (0, 0, -0.16), ll)
        q.rotation_euler = (0, -0.5 + 0.33 * k, 0)
        cyl("ll_c", 0.05, 0.02, (0, 0, -0.03), LK.plastic("#e8b923", 0.2), q, rot=(PI / 2, 0, 0))
        box("ll_p", (0.025, 0.02, 0.16), (0, 0, -0.14), LK.plastic("#e8b923", 0.2), q)
    # teléfonos
    tel_j = telefono("tel_jc", jc.hands[1], (0, -0.06, -0.10), (1.4, 0, 0), 1.5)
    tel_p = telefono("tel_papa", papa.shoulders[1], (0, -0.2, -0.78), (1.4, 0, 0), 1.5)
    tel_m = telefono("tel_mesa", None, (COC + 0.6, -0.15, 1.08), (-0.25, 0, 0), 1.5)
    n1, n2 = nave("nave1", "#e8322e", "#ffd23f"), nave("nave2", "#2f6fdc", "#ff7b1c")
    # trofeos de mamá
    tro = empty("trofeos", FAR)
    tro["s0"] = 0.66
    for k in range(11):
        x = -0.95 + (k % 6) * 0.38 + (0.19 if k > 5 else 0)
        z = 0 if k < 6 else 0.5
        cyl("tf_b", 0.13, 0.12, (x, 0, z + 0.06), "#3b2414", tro)
        cyl("tf_c", 0.13, 0.26, (x, 0, z + 0.36), LK.plastic("#ffd23f", 0.15), tro, verts=16)
        cyl("tf_p", 0.03, 0.14, (x, 0, z + 0.18), LK.plastic("#ffd23f", 0.15), tro)

    props = [K["plato"], K["esc"], K["cuentas"], K["balde"], K["trono"], K["hoja_papa"], Q["des"], Q["deb"], Q["blo"], V["cereal"], tel_j, tel_p, tel_m, n1, n2, tro, ll, vuela]

    # -------------------------------------------------- ayudas
    def limpiar(f):
        for a in avs:
            a.place(f, FAR, yaw=0.0)
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=1, interp="CONSTANT")
            key(a.root, "scale", f, BASE[a], interp="CONSTANT")
            for sh in a.shoulders:
                key(sh, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.neck, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            vis(cap[a], f, False)
        for o in tie.values():
            vis(o, f, False)
        key(jc.n67, "location", f, y67, index=1, interp="CONSTANT")
        for p in props:
            vis(p, f, False)
        key(dog.root, "location", f, FAR, interp="CONSTANT")
        key(K["mesa"], "location", f, (0.6, 0.1, -50), interp="CONSTANT")
        key(K["planta"], "location", f, (2.75, 0.9, -50), interp="CONSTANT")
        vis(K["hoja_jc"], f, True)

    def mesa(f):
        key(K["mesa"], "location", f, (0.6, 0.1, 0), interp="CONSTANT")

    def con(o, f):
        vis(o, f, True)

    def corb(a, f, on=True):
        vis(tie[a], f, on)
        if a is jc:
            key(jc.n67, "location", f, y67 - (0.13 if on else 0), index=1, interp="CONSTANT")

    def pon(a, f, x, y, yaw=0.0, face=None, z=0.0):
        a.place(f, (x, y, z), yaw=yaw)
        if face:
            a.face(f, face)

    def brazo(a, i, f, rot, dur=0):
        sh = a.shoulders[i]
        if dur:
            key(sh, "rotation_euler", f)
        key(sh, "rotation_euler", f + dur, rot, interp="BEZIER" if dur else "CONSTANT")

    def pose(a, f, p):
        P = {"reach": ((-1.45, 0, 0),) * 2, "out": ((0, 1.3, 0), (0, -1.3, 0)), "jarras": ((0.25, 0.55, 0), (0.25, -0.55, 0)),
             "senala": ((0, 0.1, 0), (-1.55, 0, 0)), "arriba1": ((0, 0, 0), (-2.7, -0.15, 0)), "cruz": ((-1.0, -0.45, 0), (-1.0, 0.45, 0)),
             "ruego": ((-1.3, -0.25, 0), (-1.3, 0.25, 0))}[p]
        brazo(a, 0, f, P[0])
        brazo(a, 1, f, P[1])

    def sienta(a, f, x, y, yaw, asiento=0.0, face=None):
        hip = (JCM.HIP if a is jc else 0.84) * BASE[a][0]
        pon(a, f, x, y, yaw, face, z=asiento - hip + (0.1 if a is jc else 0.2))
        for hp in a.hips:
            key(hp, "rotation_euler", f, (-1.5, 0, 0), interp="CONSTANT")

    def agita(a, f0, f1, idx=(0, 1), amp=0.6, base=-1.6, paso=4):
        f, s = f0, 1
        while f < f1:
            for i in idx:
                key(a.shoulders[i], "rotation_euler", f, (base + amp * s * (1 if i else -1), 0, 0))
            s = -s
            f += paso

    def salta(a, f0, f1, h=0.22, z=0.0, paso=9):
        f = f0
        while f + paso <= f1:
            key(a.root, "location", f, z, index=2)
            key(a.root, "location", f + paso // 2, z + h, index=2)
            key(a.root, "location", f + paso, z, index=2)
            f += paso

    def cu(a, f0, f1, x, y, yaw, d=1.9, side=0.25, dz=0.0, lens=36, push=0.3, z=0.0, baja=0.14):
        """Primer plano frente a la cara; `side` corre la cámara a la derecha del personaje."""
        hz = HZ[a] + z
        fx, fy, rx, ry = math.sin(yaw), -math.cos(yaw), math.cos(yaw), math.sin(yaw)
        p = lambda q: (x + fx * q + rx * side, y + fy * q + ry * side, hz + dz)
        cam.shot(f0, f1, p(d), (x, y, hz - baja), p(d - push), (x, y, hz - baja), lens0=lens)

    def pl(f0, f1, p0, t0, p1=None, t1=None, lens=30, lens1=None):
        cam.shot(f0, f1, p0, t0, p1, t1, lens0=lens, lens1=lens1)

    def vuelo(f0, f1, a, b, alto=0.9):
        con(vuela, f0)
        n = 6
        for k in range(n + 1):
            u = k / n
            p = [a[i] + (b[i] - a[i]) * u for i in range(3)]
            p[2] += alto * 4 * u * (1 - u)
            key(vuela, "location", round(f0 + (f1 - f0) * u), p, interp="LINEAR")
            key(vuela, "rotation_euler", round(f0 + (f1 - f0) * u), (0, u * 2 * PI * 2, 0), interp="LINEAR")
        vis(vuela, f1, False)

    limpiar(1)
    for f0, f1, name in SH:
        limpiar(f0)
        T = lambda s: f0 + round(s * 30)
        # -------------------------------- gancho y regla
        if name in ("hook", "loop"):
            pon(jc, f0, -0.62, -0.45, 0.12, "angry")
            corb(jc, f0)
            brazo(jc, 0, f0, (0.25, 0.55, 0))
            brazo(jc, 1, f0, (-0.5, -1.25, 0))
            pon(papa, f0, 0.62, 0.45, -0.2, "sad")
            con(cap[papa], f0)
            agita(papa, f0, f1, amp=0.45, base=-2.75)
            salta(papa, f0, f1, 0.18)
            pl(f0, f1, (0.05, -3.9, 1.8), (0.08, 0.1, 1.5), (0.05, -3.2, 1.85), (0.08, 0.1, 1.55), lens=28)
        elif name == "hook2":
            pon(papa, f0, 0, 0, 0, "shout")
            con(cap[papa], f0)
            for k, q in enumerate(range(f0, f1, 4)):                    # brazos en V para no tapar a JC
                for i, sg in ((0, 1), (1, -1)):
                    key(papa.shoulders[i], "rotation_euler", q, (-0.25, sg * (2.45 + (0.28 if (k + i) % 2 else -0.28)), 0))
            salta(papa, f0, f1, 0.2)
            pon(jc, f0, -1.45, 0.9, 0.35, "proud")
            corb(jc, f0)
            pl(f0, f1, (0.3, -3.4, 1.8), (-0.32, 0, 1.75), (0.2, -3.0, 1.85), (-0.28, 0, 1.82), lens=28)
        elif name == "duelo":
            pon(papa, f0, 0.95, 0, yaw_to((0.95, 0), (-0.95, -2.3)), "determined")
            corb(papa, f0)
            pose(papa, f0, "jarras")
            pon(jc, f0, -0.95, 0, yaw_to((-0.95, 0), (0.95, -2.3)), "determined")
            con(cap[jc], f0)
            pose(jc, f0, "jarras")
            pl(f0, f1, (0, -4.7, 1.2), (0.05, 0, 1.3), (0, -4.0, 1.3), (0.05, 0, 1.35), lens=30)
        elif name == "pierde":
            pon(papa, f0, 0, 0, 0.1, "wow")
            con(cap[papa], f0 + 6)
            cu(papa, f0, f1, 0, 0, 0.1, d=2.0, push=0.45)
        elif name == "pista":                                          # pregunta abierta: la lista, sin enseñar la última línea
            pl(f0, f1, (COC + 2.3, 1.0, 2.2), (COC + 2.46, 2.84, 2.12), (COC + 2.34, 1.02, 2.12), (COC + 2.47, 2.84, 2.0), lens=30)
        elif name == "corb1":
            pon(papa, f0, 0.72, 0, yaw_to((0.72, 0), (-0.75, -2.4)), "sheepish")
            corb(papa, f0)
            pon(jc, f0, -0.75, 0, yaw_to((-0.75, 0), (0.75, -2.4)), "grin")
            corb(papa, T(0.95), False)
            con(cap[papa], T(1.0))
            vuelo(T(0.95), T(1.5), (0.65, -0.4, 1.6), (-0.7, -0.4, 1.35), 0.6)
            corb(jc, T(1.5))
            pl(f0, f1, (0.1, -4.3, 1.6), (0.05, 0, 1.45), (0.05, -3.6, 1.6), (0.05, 0, 1.5), lens=30)
        elif name == "corb2":
            pon(jc, f0, 0, 0, 0.0, "proud")
            corb(jc, f0)
            pose(jc, f0, "jarras")
            pl(f0, f1, (0.5, -2.3, 1.1), (0, 0, 1.25), (0.25, -1.75, 1.3), (0, 0, 1.4), lens=32)
        elif name == "abu1":
            pon(abu, f0, 0.75, 0, yaw_to((0.75, 0), (-0.7, -2.0)), "angry")
            agita(abu, f0, f1, (0,), 0.22, -1.3)
            pon(lina, f0, -0.7, 0, yaw_to((-0.7, 0), (0.75, -2.2)), "shout")
            agita(lina, f0, f1, (0, 1), 0.5, -1.4, 5)
            pl(f0, f1, (0.0, -3.7, 1.35), (0.05, 0, 1.2), (0.0, -3.0, 1.4), (0.05, 0, 1.3), lens=30)
        elif name == "abu2":  # la abuela pide permiso con las rodillas juntas; Lina manda desde la silla
            pon(lina, f0, -0.62, 0.2, 0.45, "determined")
            corb(lina, f0)
            pose(lina, f0, "cruz")
            pon(abu, f0, 0.55, 0.1, -0.5, "worried")
            con(cap[abu], f0)
            brazo(abu, 1, f0, (-2.9, 0, 0))
            f, s = f0, 1
            while f < f1:
                key(abu.root, "rotation_euler", f, 0.09 * s, index=1)
                for i, hp in enumerate(abu.hips):
                    key(hp, "rotation_euler", f, (-0.5 if (i == 0) == (s > 0) else 0, 0, 0))
                s, f = -s, f + 4
            pl(f0, f1, (0.0, -3.4, 1.3), (0.0, 0.1, 1.3), (0.05, -2.8, 1.4), (0.05, 0.1, 1.4), lens=30)
        elif name == "tio1":
            pon(tio, f0, 0.7, 0.1, yaw_to((0.7, 0.1), (-0.7, -1.5)), "shout")
            agita(tio, f0, f1, (0,), 0.25, -0.8)
            key(tio.root, "rotation_euler", f0, 0.12, index=0, interp="CONSTANT")
            key(dog.root, "location", f0, (-0.55, 0.1, 0), interp="CONSTANT")
            key(dog.root, "rotation_euler", f0, (0, 0, yaw_to((-0.7, 0.1), (0.5, -0.5))), interp="CONSTANT")
            dog.wag(f0, f1)
            salta_f = T(0.5)
            key(dog.head, "rotation_euler", f0, (0, 0, 0))
            for q in range(3):
                key(dog.head, "rotation_euler", salta_f + q * 8, (-0.4, 0, 0))
                key(dog.head, "rotation_euler", salta_f + 4 + q * 8, (0.05, 0, 0))
            pl(f0, f1, (-0.3, -3.6, 0.9), (0.05, 0, 1.2), (-0.2, -3.0, 0.9), (0.05, 0, 1.25), lens=30)
        elif name == "tio2":
            key(dog.root, "location", f0, (-0.05, -0.5, 0.0), interp="CONSTANT")
            key(dog.root, "rotation_euler", f0, (0, 0, 0.15), interp="CONSTANT")
            key(dog.head, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
            dog.wag(f0, f1)
            con(tie["dog"], f0)
            con(ll, f0)
            pon(tio, f0, 0.55, 1.0, -0.2, "sad")
            con(cap[tio], f0)
            pose(tio, f0, "ruego")
            pl(f0, f1, (0.3, -3.2, 0.9), (0.1, -0.2, 0.95), (0.2, -2.7, 0.9), (0.1, -0.2, 1.0), lens=28)
        elif name == "mama1":
            pon(mama, f0, 0, 0, 0, "determined")
            pose(mama, f0, "jarras")
            key(tro, "location", f0, (0, -0.95, 0), interp="CONSTANT")
            con(tro, f0)
            pl(f0, f1, (0.4, -3.9, 0.55), (0, 0, 1.25), (-0.15, -3.3, 0.6), (0, 0, 1.35), lens=30)
        elif name == "mama2":  # todos huyen
            pon(mama, f0, 0, 1.6, 0, "angry")
            pose(mama, f0, "jarras")
            for a, x in ((papa, -0.95), (jc, 0.1), (tio, 1.0)):
                a.move(f0, f1, (x * 0.7, 0.6, 0), (x * 1.3, -1.9, 0), gait="run")
                a.face(f0, "shout" if a is not jc else "wow")
            corb(papa, f0)
            con(cap[jc], f0)
            pl(f0, f1, (0, -4.6, 1.3), (0, 0, 1.35), (0, -4.8, 1.3), (0, 0, 1.35), lens=23)
        elif name == "jc412":
            pon(jc, f0, COC - 1.6, 0.7, 0.2, "sad")
            con(cap[jc], f0)
            jc.look(T(0.5), pitch=0.18, dur=10)
            cu(jc, f0, f1, COC - 1.6, 0.7, 0.2, d=2.1, side=0.15, push=0.45, lens=34)
        elif name == "nevera":
            pl(f0, f1, (COC - 1.9, 0.3, 1.5), (COC - 2.4, 2.0, 1.32), (COC - 2.3, 0.85, 1.36), (COC - 2.4, 2.0, 1.32), lens=32)
        elif name == "manana":
            pon(jc, f0, 0, 0, 0, "determined")
            con(cap[jc], f0)
            cu(jc, f0, f1, 0, 0, 0, d=1.9, side=-0.2, push=0.5)
        # -------------------------------- la discusión
        elif name == "cielo":
            pon(papa, f0, 0.5, 0, 0.0, "proud")
            corb(papa, f0)
            key(papa.shoulders[0], "rotation_euler", f0, (0, 1.6, 0))
            key(papa.shoulders[0], "rotation_euler", f0 + 9, (-0.25, 2.6, 0))
            pl(f0, f1, (0.1, -3.7, 0.7), (0.1, 0, 1.9), (0.15, -3.2, 0.65), (0.1, 0, 2.1), lens=30)
        elif name == "azul":
            pon(jc, f0, 0, 0, 0.2, "worried")
            con(cap[jc], f0)
            jc.look(T(0.05), pitch=-0.22, yaw=0.2, dur=6)
            jc.look(T(0.75), pitch=0.0, yaw=0.0, dur=5)
            cu(jc, f0, f1, 0, 0, 0.2, d=2.0, side=0.2, push=0.4)
        elif name == "perdi1":
            pon(papa, f0, 0, 0, -0.1, "neutral")
            corb(papa, f0)
            cu(papa, f0, f1, 0, 0, -0.1, d=2.3, side=-0.2, push=0.4, baja=0.22)
        elif name == "perdi2":
            pon(papa, f0, 0, 0, -0.1, "smile")
            corb(papa, f0)
            corb(papa, f0 + 3, False)
            vuelo(f0 + 3, f1 - 1, (0, -0.35, 1.7), (-1.0, -0.6, 1.9), 0.25)
            con(cap[papa], f0 + 5)
            cu(papa, f0, f1, 0, 0, -0.1, d=2.2, side=-0.1, push=0.1, baja=0.2)
        elif name == "raro":
            pon(jc, f0, 0, 0, 0.1, "worried")
            jc.look(f0, yaw=0.35, dur=8)
            cu(jc, f0, f1, 0, 0, 0.1, d=1.75, side=0.2, push=0.25)
        elif name == "micro":
            pon(papa, f0, COC - 0.75, 1.45, 0.25, "shout")
            corb(papa, f0)
            for q in range(f0, f1, 8):                                  # señala el microondas y golpea el aire
                key(papa.shoulders[1], "rotation_euler", q, (0, -1.25, 0))
                key(papa.shoulders[1], "rotation_euler", q + 4, (0, -1.60, 0))
            papa.look(T(0.2), yaw=0.35, dur=5)
            papa.look(T(1.0), yaw=0.0, dur=5)
            pl(f0, f1, (COC + 0.35, -1.9, 1.8), (COC - 0.2, 1.7, 1.62), (COC + 0.25, -1.4, 1.8), (COC - 0.2, 1.7, 1.66), lens=30)
        elif name == "corb3":
            pon(jc, f0, 0, 0, 0.0, "wow")
            jc.look(T(0.9), pitch=0.3, dur=6)
            vuelo(f0, T(0.62), (0.7, -1.5, 2.2), (0, -0.35, 1.4), 0.2)
            corb(jc, T(0.62))
            jc.face(T(1.25), "grin")
            pl(f0, f1, (0.35, -2.5, 1.45), (0, 0, 1.4), (0.2, -2.0, 1.5), (0, 0, 1.45), lens=32)
        elif name == "dormir":
            pon(jc, f0, CUA + 0.2, 0.2, -0.1, "shout")
            corb(jc, f0)
            pose(jc, f0, "senala")
            cu(jc, f0, f1, CUA + 0.2, 0.2, -0.1, d=2.2, side=-0.15, push=0.5, lens=34)
        elif name == "cinco":
            sienta(papa, f0, CUA - 2.1, 0.75, 0.25, 0.68, "sad")
            con(cap[papa], f0)
            pose(papa, f0, "ruego")
            pl(f0, f1, (CUA - 1.5, -1.9, 1.8), (CUA - 2.05, 0.75, 1.6), (CUA - 1.6, -1.45, 1.8), (CUA - 2.05, 0.75, 1.65), lens=32)
        # -------------------------------- travesuras
        elif name == "broc1":
            mesa(f0)
            con(K["plato"], f0)
            pon(papa, f0, COC + 0.6, 1.15, 0.0, "angry", z=-0.55)
            con(cap[papa], f0)
            pose(papa, f0, "cruz")
            pon(jc, f0, COC - 0.75, 0.45, 0.6, "proud")
            corb(jc, f0)
            pl(f0, f1, (COC + 0.2, -3.2, 1.75), (COC + 0.05, 0.6, 1.2), (COC + 0.25, -2.8, 1.7), (COC + 0.08, 0.6, 1.25), lens=30)
        elif name == "broc2":
            key(K["planta"], "location", f0, (2.75, 0.9, 0), interp="CONSTANT")
            con(K["esc"], f0)
            pon(papa, f0, COC + 2.0, 1.5, 0.35, "sheepish")
            con(cap[papa], f0)
            papa.look(f0 + 4, yaw=-0.5, dur=7)
            pl(f0, f1, (COC + 2.1, -2.3, 1.6), (COC + 2.3, 1.1, 1.35), (COC + 2.15, -1.8, 1.55), (COC + 2.35, 1.1, 1.4), lens=30)
        elif name == "cuarto1":
            con(Q["des"], f0)
            pon(jc, f0, CUA - 0.4, -0.1, 0.35, "angry")
            corb(jc, f0)
            brazo(jc, 1, f0, (-1.4, 0, 0))
            pon(papa, f0, CUA + 0.85, 0.7, -0.35, "sad")
            con(cap[papa], f0)
            pl(f0, f1, (CUA + 0.2, -3.8, 2.4), (CUA + 0.2, 0.3, 1.1), (CUA + 0.2, -3.2, 2.2), (CUA + 0.2, 0.3, 1.2), lens=28)
        elif name == "cuarto2":
            con(Q["deb"], f0)
            pon(papa, f0, CUA - 0.75, 1.9, 0.3, "grin")
            con(cap[papa], f0)
            pose(papa, f0, "jarras")
            pl(f0, f1, (CUA + 0.1, -2.1, 1.7), (CUA - 1.0, 1.5, 1.25), (CUA - 0.05, -1.7, 1.6), (CUA - 1.0, 1.5, 1.28), lens=27)
        elif name == "tienda1":  # pataleta en el piso
            papa.place(f0, (TIE + 0.1, -1.5, 0.27), yaw=0.35)
            papa.face(f0, "shout")
            con(cap[papa], f0)
            key(papa.root, "rotation_euler", f0, -PI / 2, index=0, interp="CONSTANT")
            f, s = f0, 1
            while f < f1:
                for i, hp in enumerate(papa.hips):
                    key(hp, "rotation_euler", f, (-0.45 + 0.45 * s * (1 if i else -1), 0, 0))
                for i, sh in enumerate(papa.shoulders):
                    key(sh, "rotation_euler", f, (-0.5 - 0.5 * s * (1 if i else -1), (0.7 if i == 0 else -0.7), 0))
                s, f = -s, f + 4
            pon(jc, f0, TIE + 1.0, 1.0, -0.4, "worried")
            corb(jc, f0)
            pl(f0, f1, (TIE + 0.1, -3.9, 2.9), (TIE + 0.25, 0.1, 0.7), (TIE + 0.1, -3.4, 2.8), (TIE + 0.25, 0.1, 0.75), lens=28)
        elif name == "tienda2":
            pon(papa, f0, TIE + 0.0, 0.5, 0.0, "happy")
            con(cap[papa], f0)
            pose(papa, f0, "reach")
            key(V["cereal"], "location", f0, (0.0, -0.38, 1.05), interp="CONSTANT")
            con(V["cereal"], f0)
            pl(f0, f1, (TIE + 0.25, -2.6, 1.9), (TIE + 0.0, 0.2, 1.75), (TIE + 0.15, -2.2, 1.9), (TIE + 0.0, 0.2, 1.8), lens=30)
        # -------------------------------- ser papá
        elif name == "rey":
            con(K["trono"], f0)
            sienta(jc, f0, COC - 0.2, 0.75, 0.0, 0.52, "proud")
            corb(jc, f0)
            pose(jc, f0, "out")
            pl(f0, f1, (COC + 0.2, -2.6, 0.9), (COC - 0.2, 0.7, 1.15), (COC + 0.0, -2.0, 0.95), (COC - 0.2, 0.7, 1.2), lens=30)
        elif name == "tel1":
            mesa(f0)
            con(tel_m, f0)
            f, s = f0, 1
            while f < f1:
                key(tel_m, "rotation_euler", f, (-0.25, 0.1 * s, 0), interp="LINEAR")
                s, f = -s, f + 2
            pon(jc, f0, COC + 0.45, 1.25, 0.05, "wow")
            corb(jc, f0)
            pl(f0, f1, (COC + 0.75, -1.9, 1.5), (COC + 0.55, 0.2, 1.3), (COC + 0.7, -1.4, 1.45), (COC + 0.55, 0.2, 1.3), lens=30)
        elif name in ("jefe1", "jefe2"):
            x, y = (COC - 0.9, 0.4) if name == "jefe1" else (COC + 0.3, -1.2)
            pon(jc, f0, x, y, 0.1, "worried" if name == "jefe1" else "sad")
            corb(jc, f0)
            brazo(jc, 1, f0, (-1.6, 0, -0.35))
            con(tel_j, f0)
            cu(jc, f0, f1, x, y, 0.1, d=2.3, side=0.45, push=0.45, lens=32, baja=0.2)
            if name == "jefe2":
                cam.shake(f0, f1, 0.02)
        elif name == "cuentas":
            mesa(f0)
            con(K["cuentas"], f0)
            pon(jc, f0, COC + 0.6, 1.0, 0.0, "wow")
            corb(jc, f0)
            jc.arms(f0, "up", dur=5)
            pl(f0, f1, (COC + 0.6, -2.3, 2.1), (COC + 0.6, 0.45, 1.15), (COC + 0.6, -1.9, 2.0), (COC + 0.6, 0.45, 1.2), lens=30)
        elif name == "gotera":
            con(K["balde"], f0)
            pon(jc, f0, COC - 0.4, 0.5, -0.35, "worried")
            corb(jc, f0)
            jc.look(f0, pitch=-0.35, dur=5)
            for k, d in enumerate(K["gotas"]):
                a = f0 + k * 8
                key(d, "location", a, (-1.0, 0.0, 3.2), interp="LINEAR")
                key(d, "location", a + 9, (-1.0, 0.0, 0.45), interp="CONSTANT")
            pl(f0, f1, (COC - 0.7, -3.1, 1.2), (COC - 0.65, 0.2, 1.15), (COC - 0.7, -2.7, 1.2), (COC - 0.65, 0.2, 1.2), lens=30)
        elif name == "tareas":
            pon(jc, f0, COC + 1.75, 1.9, 0.2, "wow")
            corb(jc, f0)
            for k, c in enumerate(K["chs"]):
                vis(c, f0, False)
                vis(c, T(0.25 + k * 0.27), True)
            pl(f0, f1, (COC + 2.0, -1.3, 1.7), (COC + 2.25, 2.4, 1.5), (COC + 2.1, -0.7, 1.75), (COC + 2.35, 2.4, 1.6), lens=30)
        elif name == "cansado":
            pon(jc, f0, COC + 1.2, 0.0, 0.0, "sad")
            corb(jc, f0)
            key(jc.neck, "rotation_euler", f0, (0.3, -0.1, 0), interp="CONSTANT")
            cu(jc, f0, f1, COC + 1.2, 0.0, 0.0, d=1.9, side=0.2, push=0.2, dz=-0.15)
        elif name == "hechas":
            pon(jc, f0, COC + 1.45, 1.6, 0.2, "grin")
            corb(jc, f0)
            jc.arms(f0, "up", dur=5)
            for c in K["chs"]:
                vis(c, f0, True)
            pl(f0, f1, (COC + 1.75, -1.7, 1.65), (COC + 1.85, 2.2, 1.5), (COC + 1.8, -1.3, 1.7), (COC + 1.9, 2.2, 1.55), lens=30)
        elif name == "ultima":
            pl(f0, f1, (COC + 2.35, 0.9, 1.8), (COC + 2.55, 2.84, 1.65), (COC + 2.45, 1.1, 1.2), (COC + 2.55, 2.84, 1.05), lens=32)
        elif name == "zoom":
            pl(f0, f1, (COC + 2.45, 0.35, 1.1), (COC + 2.52, 2.84, 0.95), (COC + 2.5, 0.95, 0.9), (COC + 2.52, 2.84, 0.8), lens=30)
        elif name == "jugar":
            pl(f0, f1, (COC + 2.5, 0.85, 0.85), (COC + 2.52, 2.84, 0.78), (COC + 2.5, 1.12, 0.75), (COC + 2.52, 2.84, 0.72), lens=30)
        elif name == "jugar_jc":
            pon(jc, f0, COC + 1.6, 0.6, 0.1, "wow")
            corb(jc, f0)
            jc.face(T(0.4), "sad")
            cu(jc, f0, f1, COC + 1.6, 0.6, 0.1, d=1.75, side=0.15, push=0.25)
        # -------------------------------- la verdad
        elif name == "corre":
            jc.move(f0, f1, (COC - 0.25, 1.9, 0), (COC + 0.15, -1.9, 0), gait="run")
            jc.face(f0, "determined")
            corb(jc, f0)
            pl(f0, f1, (COC + 0.2, -4.4, 1.0), (COC - 0.1, 1.0, 1.3), (COC + 0.1, -4.7, 1.1), (COC + 0.1, -1.0, 1.3), lens=30)
        elif name == "reloj":
            AA.reloj_hora(Q["hh"], Q["mm"], f0, 7, 50)
            pl(f0, f1, (CUA + 0.4, 0.2, 2.1), (CUA, 2.8, 2.3), (CUA + 0.1, 1.0, 2.25), (CUA, 2.8, 2.3), lens=32)
        elif name in ("piso", "naves", "pide", "sabias", "tiempo", "hijos_si", "silencio", "apaga", "juegan1", "juegan2"):
            con(Q["blo"], f0)
            px, py = CUA + 1.05, 0.0
            jx, jy = CUA + 0.1, -0.35
            pyaw, jyaw = -0.35, 0.55
            sienta(papa, f0, px, py, pyaw, 0.0, "smile")
            con(cap[papa], f0)
            zp = 0.2 - 0.84 * 1.12
            con(n1, f0)
            con(n2, f0)
            for n_, p_ in ((n1, (px - 0.62, py - 0.95, 0.14)), (n2, (px - 0.15, py - 1.1, 0.14))):
                key(n_, "location", f0, p_, interp="CONSTANT")
                key(n_, "rotation_euler", f0, (0, 0, -0.4), interp="CONSTANT")
            if name == "piso":
                pose(papa, f0, "ruego")
                papa.look(f0, pitch=0.25, dur=2)
                pon(jc, f0, CUA - 0.55, -0.7, 0.9, "wow")
                corb(jc, f0)
                pl(f0, f1, (CUA + 0.2, -4.5, 1.7), (CUA + 0.3, 0, 1.0), (CUA + 0.2, -3.9, 1.6), (CUA + 0.3, 0, 1.0), lens=30)
            elif name == "naves":
                pose(papa, f0, "ruego")
                papa.look(f0, pitch=0.25, dur=2)
                pl(f0, f1, (px - 0.2, -3.5, 1.3), (px - 0.25, -0.6, 0.85), (px - 0.25, -3.0, 1.15), (px - 0.25, -0.6, 0.8), lens=30)
            elif name == "pide":
                for i in (0, 1):
                    brazo(papa, i, f0, (-1.35, 0, 0))
                key(n1, "location", f0, (px - 0.75, py - 0.95, 1.05), interp="CONSTANT")
                papa.face(f0, "smile")
                pl(f0, f1, (px - 0.55, -2.55, 1.55), (px - 0.05, 0, 1.28), (px - 0.5, -2.1, 1.5), (px - 0.05, 0, 1.3), lens=32)
            elif name == "apaga":
                pon(jc, f0, jx - 0.2, -0.9, 0.2, "determined")
                corb(jc, f0)
                brazo(jc, 1, f0, (-1.6, 0, -0.35))
                con(tel_j, f0)
                brazo(jc, 1, T(0.4), (-1.6, 0, -0.35))
                brazo(jc, 1, T(0.4), (0.7, -0.9, 0), dur=8)
                vis(tel_j, T(0.7), False)
                jc.face(T(0.4), "happy")
                cu(jc, f0, f1, jx - 0.2, -0.9, 0.2, d=2.3, side=0.4, push=0.4, lens=32, baja=0.2)
            elif name in ("juegan1", "juegan2"):
                sienta(jc, f0, jx - 0.05, jy, jyaw, 0.0, "happy")
                corb(jc, f0)
                papa.face(f0, "laugh")
                brazo(jc, 1, f0, (-1.35, 0, 0.1))
                brazo(papa, 0, f0, (-1.15, 0, 0))
                f = f0
                while f <= f1:
                    u = (f - f0) / 30 * 3.2
                    key(n1, "location", f, (CUA + 0.35 + 0.35 * math.cos(u), -1.05 + 0.15 * math.sin(u), 0.78 + 0.13 * math.sin(u * 1.3)), interp="LINEAR")
                    key(n1, "rotation_euler", f, (0, 0.5 * math.sin(u), u + PI), interp="LINEAR")
                    key(n2, "location", f, (CUA + 0.8 - 0.35 * math.cos(u), -1.0 - 0.15 * math.sin(u), 0.95 + 0.13 * math.cos(u * 1.2)), interp="LINEAR")
                    key(n2, "rotation_euler", f, (0, -0.5 * math.sin(u), u), interp="LINEAR")
                    f += 4
                if name == "juegan1":
                    pl(f0, f1, (CUA + 0.5, -3.6, 1.3), (CUA + 0.58, -0.1, 1.1), (CUA + 0.55, -3.0, 1.3), (CUA + 0.58, -0.1, 1.15), lens=30)
                else:
                    pl(f0, f1, (CUA - 0.6, -3.4, 2.4), (CUA + 0.55, -0.1, 1.05), (CUA + 1.2, -3.4, 2.2), (CUA + 0.55, -0.1, 1.1), lens=30)
            else:
                sienta(jc, f0, jx, jy, jyaw, 0.0, "sad")
                corb(jc, f0)
                zj = 0.1 - JCM.HIP * 0.82
                if name == "sabias":
                    cu(jc, f0, f1, jx, jy, jyaw, d=1.9, side=-0.45, push=0.3, z=zj, lens=36)
                elif name == "silencio":
                    jc.face(f0, "wow")
                    cu(jc, f0, f1, jx, jy, jyaw, d=1.7, side=-0.4, push=0.1, z=zj, lens=38)
                else:
                    papa.face(f0, "sheepish" if name == "tiempo" else "smile")
                    cu(papa, f0, f1, px, py, pyaw, d=2.1 if name == "tiempo" else 1.75, side=0.25, push=0.3, z=zp, lens=34)
        elif name == "proposito":  # recuerdo: la sonrisa que nadie vio
            pon(papa, f0, 0.5, 0.0, -0.05, "smile")
            papa.face(T(0.5), "proud")
            papa.look(f0, yaw=0.18, pitch=-0.08, dur=14)
            con(cap[papa], f0)
            pon(jc, f0, -0.95, 0.9, PI + 0.3, "proud")
            corb(jc, f0)
            pl(f0, f1, (0.35, -3.6, 1.95), (0.0, 0, 1.7), (0.35, -2.7, 2.05), (0.15, 0, 1.85), lens=32)
        # -------------------------------- la mañana siguiente
        elif name == "ocho":
            pon(jc, f0, -0.75, 0, yaw_to((-0.75, 0), (0.75, -2.4)), "smile")
            corb(jc, f0)
            pon(papa, f0, 0.72, 0, yaw_to((0.72, 0), (-0.75, -2.4)), "sad")
            con(cap[papa], f0)
            corb(jc, T(0.6), False)
            vuelo(T(0.6), T(1.2), (-0.75, -0.35, 1.4), (0.65, -0.4, 1.65), 0.6)
            corb(papa, T(1.2))
            vis(cap[papa], T(1.2), False)
            con(cap[jc], T(1.2))
            pl(f0, f1, (0.05, -4.3, 1.5), (0.05, 0, 1.45), (0.05, -3.6, 1.6), (0.05, 0, 1.5), lens=30)
        elif name in ("suena", "mira1"):
            pon(papa, f0, 0.1, 0, 0.0, "worried" if name == "suena" else "sad")
            corb(papa, f0)
            brazo(papa, 1, f0, (-1.12, 0, -0.10))
            con(tel_p, f0)
            papa.look(f0, pitch=0.28, yaw=-0.2, dur=5)
            if name == "suena":
                pl(f0, f1, (-0.5, -3.3, 1.9), (0.38, -0.2, 1.65), (-0.4, -2.9, 1.9), (0.38, -0.2, 1.7), lens=30)
            else:
                pl(f0, f1, (-0.5, -2.5, 1.9), (0.05, -0.1, 1.85), (-0.4, -2.1, 1.9), (0.05, -0.1, 1.9), lens=32)
        elif name == "mira2":
            pon(jc, f0, 0, 0, 0.1, "worried")
            con(cap[jc], f0)
            cu(jc, f0, f1, 0, 0, 0.1, d=2.0, side=0.2, push=0.3)
        elif name == "cinco4a":
            pon(papa, f0, 0.1, 0, 0.0, "grin")
            corb(papa, f0)
            papa.look(f0, yaw=-0.2, dur=8)
            cu(papa, f0, f1, 0.1, 0, 0.0, d=2.4, side=-0.25, push=0.7, baja=0.2, lens=34)
        elif name == "cinco4b":
            pon(jc, f0, 0, 0, 0.1, "wow")
            con(cap[jc], f0)
            jc.face(T(0.45), "happy")
            cu(jc, f0, f1, 0, 0, 0.1, d=1.9, side=0.15, push=0.45)
        elif name == "eco1":
            pon(papa, f0, 0.72, 0, yaw_to((0.72, 0), (-0.75, -2.4)), "grin")
            corb(papa, f0)
            pon(jc, f0, -0.75, 0, yaw_to((-0.75, 0), (0.75, -2.4)), "grin")
            con(cap[jc], f0)
            corb(papa, T(0.45), False)
            vuelo(T(0.45), T(1.0), (0.65, -0.4, 1.6), (-0.7, -0.4, 1.35), 0.6)
            corb(jc, T(1.0))
            vis(cap[jc], T(1.0), False)
            con(cap[papa], T(1.0))
            papa.face(T(1.0), "laugh")
            jc.arms(T(1.1), "up", dur=6)
            pl(f0, f1, (-0.05, -4.3, 1.5), (0.03, 0, 1.45), (0.03, -3.6, 1.6), (0.03, 0, 1.5), lens=30)
        elif name == "eco2":
            for a, x in ((papa, 0.7), (jc, -0.6)):
                a.move(f0, f1, (x, 2.6, 0), (x, -0.4, 0), gait="run")
                a.face(f0, "laugh")
            corb(jc, f0)
            con(cap[papa], f0)
            con(n1, f0)
            con(n2, f0)
            for n_, x, z in ((n1, -1.0, 1.35), (n2, 0.05, 2.35)):
                key(n_, "location", f0, (x, 1.8, z), interp="LINEAR")
                key(n_, "location", f1 - 1, (x * 0.8, -1.1, z + 0.1), interp="CONSTANT")
                key(n_, "rotation_euler", f0, (0, 0.2, 0), interp="CONSTANT")
            pl(f0, f1, (0.1, -4.0, 1.0), (0.05, 1.0, 1.4), (0.1, -4.2, 1.1), (0.05, 0, 1.45), lens=30)
        elif name == "ocho_veces":
            vis(K["hoja_jc"], f0, False)
            con(K["hoja_papa"], f0)
            pl(f0, f1, (COC - 2.0, 0.4, 1.45), (COC - 2.4, 2.0, 1.32), (COC - 2.35, 0.8, 1.35), (COC - 2.4, 2.0, 1.32), lens=32)
        else:
            raise ValueError("plano sin escena: " + name)

    # -------------------------------------------------- vida, gestos y boca
    for a in avs:
        vida(a, 0.55, f_end=END)
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    who = {"papa": papa, "jc": jc}
    for l in tl["lines"]:
        if l["speaker"] in who:
            who[l["speaker"]].talk(l["f0"] + 1, l["f1"] + 1, expr_after=None)
    for a in avs:
        a.blinks(1, END)
    RB.bake_all(END)
    return END
