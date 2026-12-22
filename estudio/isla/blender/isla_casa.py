"""Casa y patio de JC (salidos de «Mi papá es mi hijo hoy») para reutilizar en otros videos: PATIO, COCINA, CUARTO, TIENDA y utilería."""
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


