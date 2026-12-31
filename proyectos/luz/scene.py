"""LA LUZ DEL CARRO. Carretera de noche (360) con carro «antes»/«después», juzgado (460), celda (520) y sala (180). Pista: la misma vaca pasa siempre."""
import json, math, os, random
import bpy
import isla_hogar as HO
from isla_hogar import *  # noqa
from isla_direccion import Direccion, camara, PI, FAR
P = LK.plastic
HERE = os.path.dirname(os.path.abspath(__file__))
RO, JU, CE = 360, 460, 520
R2.OUTFITS["hijo_jc"] = dict(R2.OUTFITS["nico"], skin="#8d5a3b", shirt=("stripes", "#2eae5a", "#ffffff"), sleeve=("stripes", "#2eae5a", "#ffffff"),
                             hair=("curly", "#17100c"), pants=("shorts", "#ff9f1c"))
R2.OUTFITS["juez"] = dict(skin="#e8b07a", shirt=("jacket", "#23232e", "#ffffff", "#e8b923"), sleeve=("cuff", "#23232e"), pants=("formal", "#23232e"),
                          shoe="#1e1e1e", sole="#1e1e1e", hair=("curly", "#f4f4f4"), extras=[M._round_glasses, R2._mustache])


def haz_mat(c="#fff3b0", a=0.2):
    m = bpy.data.materials.new("haz")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, x = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeMixShader")
    t, e = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeEmission")
    h = c.lstrip("#")
    e.inputs[0].default_value = tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    e.inputs[1].default_value = 1.6
    x.inputs[0].default_value = a
    nt.links.new(t.outputs[0], x.inputs[1])
    nt.links.new(e.outputs[0], x.inputs[2])
    nt.links.new(x.outputs[0], o.inputs[0])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


def cono(name, r0, r1, h, parent, m):
    vs, fs, n = [], [], 32
    for r, z in ((r0, 0), (r1, -h)):
        vs += [(r * math.cos(2 * PI * k / n), r * math.sin(2 * PI * k / n), z) for k in range(n)]
    fs = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    return o


def carro(antes, despues):
    """Sin parabrisas: la cámara mira de frente, con el papá al volante y el niño atrás."""
    g = empty("carro", (RO, 0, 0))
    for par, c, c2 in ((antes, "#e8322e", "#b51f24"), (despues, "#2f7fe0", "#1d57a8")):
        q = empty("car_" + c, (0, 0, 0), par)
        q.parent = g
        par["pieza"] = 1
        b = empty("casco_" + c, (0, 0, 0), q)
        box("ca_cap", (2.9, 1.9, 0.62), (0, -1.9, 0.86), P(c, 0.25), b, bevel=0.14)
        box("ca_def", (3.0, 0.3, 0.3), (0, -2.86, 0.5), P("#dfe5ee", 0.3), b, bevel=0.08)
        for s in (-1, 1):
            box("ca_lad", (0.16, 3.9, 0.95), (1.42 * s, 1.0, 0.87), P(c, 0.25), b, bevel=0.06)
            box("ca_pil", (0.11, 0.13, 1.42), (1.33 * s, -0.78, 2.0), P(c, 0.25), b, rot=(-0.16, -0.05 * s, 0), bevel=0.03)
            box("ca_pi2", (0.11, 0.13, 1.35), (1.33 * s, 2.85, 2.0), P(c, 0.25), b, bevel=0.03)
            box("ca_esp", (0.34, 0.12, 0.26), (1.72 * s, -0.72, 1.5), P(c2, 0.3), b, bevel=0.05)
        box("ca_tec", (2.8, 3.8, 0.13), (0, 1.05, 2.72), P(c, 0.25), b, bevel=0.06)
        box("ca_atr", (2.85, 0.16, 0.95), (0, 2.92, 0.87), P(c, 0.25), b, bevel=0.05)
        b.parent = par
    box("ci_t", (2.6, 3.6, 0.04), (0, 1.05, 2.63), P("#efe6d4", 0.8), g)
    box("ci_p", (2.7, 3.8, 0.1), (0, 1.0, 0.42), P("#2b2d38", 0.8), g)
    box("tab", (2.68, 0.46, 0.34), (0, -0.86, 1.2), P("#343746", 0.5), g, bevel=0.08)
    box("par", (0.7, 0.06, 0.17), (0.6, -1.07, 1.28), P("#14151c", 0.3), g, bevel=0.03)
    for k in range(3):
        cyl("par_r", 0.055, 0.02, (0.4 + 0.2 * k, -1.105, 1.28), C.glow(("#ffb347", "#5dffa0", "#ffb347")[k], 0.8), g, rot=(PI / 2, 0, 0), verts=20)
    box("rej", (1.5, 0.06, 0.3), (0, -2.87, 0.86), P("#23262f", 0.4), g, bevel=0.03)
    box("plac", (0.62, 0.04, 0.2), (0, -3.03, 0.5), "#ffe14d", g, bevel=0.01)
    C.text("plac_t", "JC 067", (0, -3.06, 0.5), 0.13, "#1b1530", g, depth=0.004)
    for s in (-1, 1):
        cyl("faro", 0.21, 0.1, (1.08 * s, -2.86, 0.9), C.glow("#fff6cf", 2.4), g, rot=(PI / 2, 0, 0), verts=30)
        torus("faro_a", 0.23, 0.035, (1.08 * s, -2.9, 0.9), "#dfe4ea", g, rot=(PI / 2, 0, 0), rough=0.25)
        for y in (-1.95, 2.2):
            cyl("rue", 0.46, 0.34, (1.36 * s, y, 0.44), P("#1b1c22", 0.7), g, rot=(0, PI / 2, 0), verts=34)
    for x, y, w in ((0.6, 0.42, 1.0), (0, 2.45, 2.5)):
        box("as_r", (w, 0.24, 1.15), (x, y, 1.25), P("#8a5a3c", 0.6), g, bevel=0.1, rot=(-0.12, 0, 0))
    box("as_a", (2.5, 0.9, 0.3), (0, 1.9, 0.75), P("#8a5a3c", 0.6), g, bevel=0.1)
    box("as_d", (1.0, 0.9, 0.3), (0.6, -0.05, 0.62), P("#8a5a3c", 0.6), g, bevel=0.1)
    vo = empty("volante", (0.6, -0.78, 1.5), g)
    vo.rotation_euler = (PI / 2 - 0.35, 0, 0)
    torus("vo_a", 0.33, 0.042, (0, 0, 0), "#17181f", vo, major=40, minor=12)
    for a in (0, 2.1, 4.2):
        box("vo_r", (0.32, 0.06, 0.04), (0.16 * math.cos(a), 0.16 * math.sin(a), 0), "#17181f", vo, rot=(0, 0, a))
    return g, vo


def vaca(name, parent=None, loc=(0, 0, 0)):
    """Mira a la cámara; con gafas de sol, imposible confundirla."""
    g = empty(name, loc, parent)
    b, n = P("#fbfaf6", 0.7), P("#1d1b22", 0.7)
    box("va_c", (1.55, 0.72, 0.82), (0, 0, 1.0), b, g, bevel=0.16)
    for x, z, s in ((-0.45, 1.16, 0.24), (0.12, 0.95, 0.28), (0.5, 1.22, 0.2), (-0.15, 1.3, 0.16)):
        sphere("va_m", s, (x, -0.33, z), n, g, scale=(1.15, 0.2, 0.85), seg=20)
    for x in (-0.58, 0.55):
        for y in (-0.22, 0.22):
            cyl("va_p", 0.1, 0.64, (x, y, 0.32), b, g, verts=18)
            cyl("va_z", 0.115, 0.14, (x, y, 0.07), n, g, verts=18)
    sphere("va_u", 0.2, (-0.3, -0.05, 0.6), P("#ff9fb4", 0.5), g, scale=(1.2, 1, 0.7), seg=18)
    cyl("va_t", 0.025, 0.6, (-0.86, 0, 1.0), b, g, rot=(0, 0.35, 0), verts=10)
    sphere("va_tp", 0.08, (-0.96, 0, 0.7), n, g, seg=12)
    h = empty(name + "_cab", (0.88, -0.26, 1.5), g)
    box("vc", (0.5, 0.46, 0.56), (0, 0, 0), b, h, bevel=0.14)
    sphere("vc_m", 0.15, (-0.15, -0.2, 0.15), n, h, scale=(1, 0.4, 1.2), seg=18)
    box("vc_h", (0.5, 0.26, 0.28), (0, -0.24, -0.24), P("#ffb3c1", 0.55), h, bevel=0.1)
    for s in (-1, 1):
        sphere("vc_n", 0.035, (0.11 * s, -0.375, -0.2), P("#c7617a", 0.6), h, scale=(1, 0.4, 1.3), seg=12)
        sphere("vc_o", 0.13, (0.36 * s, 0.02, 0.14), b, h, scale=(1.3, 0.4, 0.7), seg=16)
        cyl("vc_c", 0.045, 0.2, (0.19 * s, 0.02, 0.36), P("#e8d6a8", 0.5), h, rot=(0, 0.3 * s, 0), verts=14)
        box("vc_g", (0.23, 0.05, 0.16), (0.125 * s, -0.26, 0.07), P("#0c0c12", 0.08), h, bevel=0.03)
    box("vc_gp", (0.1, 0.04, 0.035), (0, -0.265, 0.12), P("#0c0c12", 0.08), h)
    torus("vc_co", 0.24, 0.03, (0, 0.12, -0.36), "#e8322e", h)
    sphere("vc_ca", 0.085, (0, -0.16, -0.46), C.metal("#ffcf4a", 0.22), h, seg=18)
    return g, h


def set_noche():
    LK_ = empty("mundo", (RO, 0, 0))
    box("tierra", (160, 200, 0.1), (RO, 40, -0.06), P("#1f4a3c", 0.95))
    box("via", (7.6, 200, 0.04), (RO, 40, 0.0), P("#3a3f55", 0.85))
    for s in (-1, 1):
        box("via_b", (0.14, 200, 0.05), (RO + 3.5 * s, 40, 0.005), P("#f4f1e6", 0.7))
    for k in range(34):
        box("raya", (0.2, 1.7, 0.05), (-2.2, -26 + 3.6 * k, 0.006), P("#ffd23f", 0.6), LK_)
    rr = random.Random(7)
    for k in range(40):
        s = 1 if k % 2 else -1
        if s == 1 and -9.5 < -24 + 2.6 * k < 3:
            continue
        x, y, e = s * rr.uniform(5.2, 11), -24 + 2.6 * k + rr.uniform(-0.6, 0.6), rr.uniform(0.85, 1.35)
        cyl("pi_t", 0.14 * e, 1.0 * e, (x, y, 0.5 * e), P("#4a3226", 0.9), LK_, verts=10)
        for j in range(3):
            bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=(1.05 - 0.26 * j) * e, radius2=0.03, depth=1.25 * e, location=(x, y, (1.35 + 0.75 * j) * e))
            o = bpy.context.object
            o.name = "pi_c"
            o.data.materials.append(P(("#24705a", "#2c8064", "#1f6350")[(k + j) % 3], 0.85))
            o.parent = LK_
    for k in range(9):                                                  # cercas y postes
        for s in (-1, 1):
            if s == 1 and k in (1, 2):
                continue
            box("cer", (0.1, 0.1, 0.8), (4.3 * s, -20 + 8 * k, 0.4), P("#c9b896", 0.8), LK_)
    box("cie", (190, 0.1, 170), (RO, 76, 60), C.glow("#16205e", 0.75))
    for k in range(90):
        sphere("est", rr.uniform(0.08, 0.2), (RO + rr.uniform(-34, 34), 74, rr.uniform(6, 48)), C.glow("#fff6cf", 2.4), seg=8)
    sphere("lun", 3.4, (RO - 8.5, 73, 25), C.glow("#fff2c4", 1.5), seg=40)
    for x, y, h in ((-18, 70, 9), (4, 71, 12), (22, 70, 8)):
        sphere("mon", 14, (RO + x, y, -4), P("#1a3560", 0.95), scale=(1.4, 0.2, h / 10), seg=36)
    ar = C.area_light("noc_l", (RO - 4, -6.5, 7), 6.0, 520, "#8fb0ff", rot=(0.8, 0, -0.45))
    C.area_light("noc_c", (RO + 3.5, 6.5, 6), 4.0, 300, "#7f9bff", rot=(-0.85, 0, 0.4))
    return LK_


def helicoptero(name, c):
    g = empty(name, FAR)
    g["s0"] = 1.0
    sphere(name + "_c", 0.62, (0, 0, 0), P(c, 0.3), g, scale=(1.0, 1.35, 0.9), seg=30)
    sphere(name + "_v", 0.5, (0, -0.42, 0.06), P("#9fe3ff", 0.08), g, scale=(0.95, 0.95, 0.8), seg=26)
    box(name + "_t", (0.16, 1.5, 0.18), (0, 1.3, 0.16), P(c, 0.3), g, bevel=0.05)
    box(name + "_f", (0.08, 0.34, 0.5), (0, 1.95, 0.38), P("#ffd23f", 0.4), g, bevel=0.03)
    cyl(name + "_m", 0.05, 0.3, (0, 0, 0.66), "#23262f", g, verts=12)
    r = empty(name + "_r", (0, 0, 0.8), g)
    for a in (0, PI / 2):
        box(name + "_p", (2.9, 0.15, 0.03), (0, 0, 0), P("#23262f", 0.5), r, rot=(0, 0, a))
    for s in (-1, 1):
        cyl(name + "_e", 0.035, 1.5, (0.42 * s, 0, -0.72), "#dfe4ea", g, rot=(PI / 2, 0, 0), verts=12)
    sphere(name + "_l", 0.15, (0, -0.55, -0.48), C.glow("#ffffff", 4.0), g, seg=16)
    h = empty(name + "_haz", (0, -0.55, -0.5), g)
    cono(name + "_cn", 0.13, 1.3, 6.5, h, HAZ[0])
    return g, r, h


HAZ = []


def set_juzgado():
    g = C.room("juz", (JU, 0, 0), (9, 8, 6.4), wall="#c99a62", floor=LK.wood("#8a5a34", "#5e3a20", 2.0), wainscot="#6b4024")
    C.area_light("juz_fr", (JU + 0.8, -3.6, 4.6), 4.0, 210, "#ffe6c2", rot=(0.85, 0, 0.15))
    for s in (-1, 1):
        cyl("jz_c", 0.32, 6.2, (3.2 * s, 3.3, 3.1), P("#f1e6cf", 0.6), g, verts=30)
    box("jz_b", (4.4, 1.1, 2.7), (0, 1.9, 1.35), LK.wood("#7a4624", "#4d2a14", 2.0), g, bevel=0.05)
    box("jz_t", (4.7, 1.3, 0.14), (0, 1.9, 2.75), LK.wood("#9c5f2b", "#6b3c1a", 2.0), g, bevel=0.03)
    for s in (-1, 0, 1):
        box("jz_p", (1.1, 0.06, 1.7), (1.4 * s, 1.33, 1.35), LK.wood("#94572c", "#6b3c1a", 2.0), g, bevel=0.04)
    cyl("jz_e", 0.42, 0.06, (0, 1.28, 1.5), C.metal("#ffcf4a", 0.22), g, rot=(PI / 2, 0, 0), verts=36)
    sphere("jz_bo", 0.17, (0, 1.22, 1.55), C.glow("#fff0a0", 1.6), g, scale=(1, 0.4, 1), seg=20)
    box("jz_ro", (0.14, 0.08, 0.13), (0, 1.22, 1.35), P("#8a94a6", 0.3), g, bevel=0.02)
    cyl("jz_ta", 0.24, 0.08, (0.95, 1.65, 2.86), LK.wood("#4d2a14", "#33190b", 2.0), g, verts=28)
    box("jz_pi", (9, 5, 0.1), (0, -6.5, -0.05), LK.wood("#8a5a34", "#5e3a20", 2.0), g)
    ma = empty("mazo", (0.95, 1.65, 3.5), g)
    cyl("mz_c", 0.17, 0.5, (0, 0, 0), LK.wood("#7a4624", "#4d2a14", 2.0), ma, rot=(0, PI / 2, 0), verts=26)
    for s in (-1, 1):
        torus("mz_a", 0.17, 0.025, (0.17 * s, 0, 0), "#ffcf4a", ma, rot=(0, PI / 2, 0))
    cyl("mz_m", 0.04, 0.9, (0, 0.45, 0), LK.wood("#9c5f2b", "#6b3c1a", 2.0), ma, rot=(PI / 2, 0, 0), verts=14)
    return ma


def set_celda():
    g = C.room("cel", (CE, 0, 0), (6, 5, 4.0), wall="#8d97ad", floor=C.floor_tiles("#7d879c", "#697388"), wainscot="#5b6479")
    C.area_light("cel_fr", (CE, -4.4, 3.4), 3.0, 120, "#fff0d8", rot=(0.95, 0, 0))
    for k in range(8):
        cyl("ce_b", 0.05, 4.0, (-2.45 + 0.7 * k, -1.5, 2.0), C.metal("#c3c8cf", 0.25), g, verts=16)
    for z in (0.35, 2.6):
        box("ce_h", (5.4, 0.09, 0.12), (0, -1.5, z), C.metal("#c3c8cf", 0.25), g)
    box("ce_v", (1.0, 0.1, 0.7), (0.9, 2.38, 3.0), C.glow("#2a3a8a", 0.8), g)
    for k in range(4):
        cyl("ce_vb", 0.03, 0.7, (0.6 + 0.2 * k, 2.3, 3.0), "#4a5060", g, verts=10)
    for k in range(5):
        for j in range(3):
            for q in range(5):
                box("ce_r", (0.025, 0.02, 0.24), (-1.7 + 0.42 * j + 0.06 * q, 2.37, 2.95 - 0.36 * k), "#f4f7fb", g, rot=(0, 1.0 if q == 4 else 0, 0))
    box("ce_pi", (6, 5, 0.1), (0, -5, -0.05), P("#737d92", 0.6), g)
    b = empty("foco", (0.7, -0.3, 0.0), g)                             # el compañero de celda
    sphere("fo_v", 0.42, (0, 0, 1.12), C.glow("#ffe98a", 0.9), b, seg=34)
    cyl("fo_c", 0.24, 0.34, (0, 0, 0.66), C.metal("#aab2c0", 0.3), b, verts=26)
    for z in (0.56, 0.66, 0.76):
        torus("fo_r", 0.245, 0.025, (0, 0, z), "#8a94a6", b)
    for s in (-1, 1):
        sphere("fo_o", 0.09, (0.14 * s, -0.38, 1.18), "#ffffff", b, scale=(1, 0.5, 1.15), seg=18)
        sphere("fo_p", 0.045, (0.14 * s, -0.43, 1.16), "#14141b", b, scale=(1, 0.5, 1.1), seg=14)
        box("fo_ce", (0.15, 0.03, 0.035), (0.14 * s, -0.4, 1.33), P("#5a3a10", 0.6), b, rot=(0, 0.4 * s, 0), bevel=0.01)
        cyl("fo_l", 0.06, 0.5, (0.12 * s, 0, 0.25), "#23262f", b, verts=14)
    torus("fo_b", 0.09, 0.018, (0, -0.4, 0.93), "#5a3a10", b, rot=(PI / 2, 0, 0))
    cyl("fo_g", 0.3, 0.17, (0, 0.02, 1.56), P("#f4f7fb", 0.7), b, verts=28)
    for z in (1.52, 1.6):
        torus("fo_gr", 0.3, 0.02, (0, 0.02, z), "#23262f", b)
    return b


def build(talk):
    reset()
    J = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    SH = [(F(a), F(b), n) for a, b, n in J["shots"]]
    END = F(J["duration"])
    LK.Sky(zenith="#0d1550", horizon="#2b3a86")
    LK.post(bloom=0.35)
    cam = camara()
    HAZ.append(haz_mat())
    c_an, c_de = empty("c_an"), empty("c_de")
    s_an, s_de = empty("s_an"), empty("s_de")
    for q in (c_an, c_de, s_an, s_de):
        q["s0"] = 1.0
    car, vol = carro(c_an, c_de)
    c_an.parent = c_de.parent = car
    mundo = set_noche()
    HO.set_sala(s_an, s_de)
    mazo = set_juzgado()
    foco = set_celda()
    va, vac = vaca("vaca")
    va["s0"] = 1.25
    # la luz prohibida
    on, off = empty("lam_on", (-0.18, 0.55, 2.5), car), empty("lam_off", (-0.18, 0.55, 2.5), car)
    for q, m in ((on, C.glow("#fff0a8", 4.5)), (off, P("#c9ccd6", 0.3))):
        q["s0"] = 1.0
        box("la_b", (0.62, 0.36, 0.08), (0, 0, 0.05), P("#dfe5ee", 0.4), q, bevel=0.03)
        sphere("la_v", 0.2, (0, 0, 0), m, q, scale=(1.2, 0.75, 0.5), seg=24)
    ld = bpy.data.lights.new("luz_carro", "POINT")
    ld.energy, ld.shadow_soft_size, ld.color = 0, 0.35, (1.0, 0.86, 0.55)
    lo = link(bpy.data.objects.new("luz_carro", ld))
    lo.parent, lo.location = car, (-0.1, -0.25, 2.42)
    al = bpy.data.lights.new("alarma", "AREA")
    al.energy, al.size, al.color = 0, 5, (1.0, 0.1, 0.1)
    ao = link(bpy.data.objects.new("alarma", al))
    ao.location, ao.rotation_euler = (RO, -6, 5), (0.85, 0, 0)

    jc = JCM.JCAvatar("JC", FAR, 0.0, 0.82, False)
    barba, JCM._barba = JCM._barba, lambda *a: None
    jn = JCM.JCAvatar("JCN", FAR, 0.0, 0.62, False)
    JCM._barba = barba
    pa = R2.make("papa_jc", FAR, scale=0.95, name="Papa")
    hi = R2.make("hijo_jc", FAR, scale=0.62, name="Hijo")
    ju = R2.make("juez", FAR, scale=1.25, name="Juez")
    avs = (jc, jn, pa, hi, ju)

    helis = [helicoptero(f"heli{k}", c) for k, c in enumerate(("#2f6fdc", "#23262f", "#e8322e"))]
    sir = []
    for k in range(2):
        g = empty(f"sirena{k}", FAR)
        g["s0"] = 1.0
        cyl("si_p", 0.07, 2.2, (0, 0, 1.1), "#dfe4ea", g, verts=14)
        cyl("si_b", 0.3, 0.14, (0, 0, 2.25), P("#23262f", 0.4), g, verts=24)
        sphere("si_c", 0.27, (0, 0, 2.38), C.glow("#ff2436", 3.0), g, scale=(1, 1, 1.15), seg=22)
        r = empty("si_r", (0, 0, 2.45), g)
        for w in (-1, 1):
            box("si_h", (0.5, 0.04, 0.14), (0.6 * w, 0, 0), C.glow("#ff5a66", 2.4), r, bevel=0.02)
        sir.append((g, r))
    gotas = []
    for k in range(3):
        g = empty(f"sudor{k}", FAR)
        g["s0"] = 1.0
        sphere("su", 0.055, (0, 0, 0), P("#5cc8ff", 0.06), g, scale=(0.8, 0.8, 1.35), seg=16)
        gotas.append(g)
    zap = empty("zapato", FAR)
    zap["s0"] = 1.0
    r_ = P("#e8262c", 0.4)
    sphere("za_p", 0.16, (0, -0.12, 0.04), r_, zap, scale=(1.0, 1.15, 0.75), seg=26)
    box("za_c", (0.26, 0.3, 0.13), (0, 0.1, 0.0), r_, zap, bevel=0.05)
    torus("za_b", 0.12, 0.028, (0, 0.1, 0.09), "#c4141c", zap)
    box("za_s", (0.29, 0.52, 0.05), (0, -0.02, -0.08), "#ffffff", zap, bevel=0.02)
    mapa = empty("mapa", FAR)
    mapa["s0"] = 1.0
    for k in range(4):
        box("mp", (0.3, 0.012, 0.72), (-0.435 + 0.29 * k, 0, 0), P(("#fff3cf", "#f3e2b0")[k % 2], 0.8), mapa, rot=(0, 0, 0.22 * (1 if k % 2 else -1)))
    C.text("mp_t", "MAPA", (0, 0.05, -0.2), 0.2, "#c4142a", mapa, depth=0.003).rotation_euler = (PI / 2, PI, PI)
    C.text("mp_u", "MAPA", (0, -0.06, -0.16), 0.21, "#c4142a", mapa, depth=0.004)
    mapa_t = bpy.data.objects.get("mp_u")
    if mapa_t:
        mapa_t.rotation_euler = (mapa_t.rotation_euler[0], PI, mapa_t.rotation_euler[2])   # de cabeza
    for a, b, c in ((-0.45, 0.2, 0.5), (-0.1, 0.12, -0.6), (0.3, 0.22, 0.4)):
        box("mp_l", (0.36, 0.006, 0.03), (a, -0.055, b), "#2f6fdc", mapa, rot=(0, c, 0))
    cor = empty("corona", FAR)
    cor["s0"] = 1.0
    oro = C.glow("#ffb92e", 0.75)
    cyl("co_a", 0.32, 0.16, (0, 0, 0), oro, cor, verts=36)
    for k in range(8):
        a = k * PI / 4
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.1, radius2=0.01, depth=0.26, location=(0.27 * math.cos(a), 0.27 * math.sin(a), 0.18))
        o = bpy.context.object
        o.data.materials.append(oro)
        o.parent = cor
        sphere("co_j", 0.04, (0.27 * math.cos(a), 0.27 * math.sin(a), 0.33), C.glow("#ff4f7b", 1.4), cor, seg=12)
    chis = []
    for k in range(5):
        g = empty(f"chispa{k}", FAR)
        g["s0"] = 1.0
        for w in (0, PI / 2, PI / 4, -PI / 4):
            box("ch", (0.2 if w in (0, PI / 2) else 0.11, 0.02, 0.03), (0, 0, 0), C.glow("#ffe98a", 3.0), g, rot=(0, w, 0))
        chis.append(g)

    props = [c_an, c_de, s_an, s_de, va, on, off, zap, mapa, cor] + [h[0] for h in helis] + [s[0] for s in sir] + gotas + chis
    d = Direccion(SH, cam, avs, (jc, jn), props)
    pon, con, brazo, pose, pl, cu = d.pon, d.con, d.brazo, d.pose, d.pl, d.cu
    X = lambda x: RO + x
    DX, DY = 0.6, 0.05                                                   # conductor
    NX, NY = -0.62, 1.25                                                 # niño atrás

    def luz(f, v):
        key(ld, "energy", f, 46.0 if v else 0.0, interp="CONSTANT")
        for q, w in ((on, v), (off, not v)):
            vis(q, f, w)

    def rueda(f0, f1, v=9.0, bote=0.02):
        """El mundo corre hacia atrás y el carro vibra."""
        key(mundo, "location", f0, (RO, 0, 0), interp="LINEAR")
        key(mundo, "location", f1 - 1, (RO, v * (f1 - f0) / 30, 0), interp="LINEAR")
        for q in range(f0, f1, 3):
            key(car, "location", q, (RO, 0, bote * (1 if (q // 3) % 2 else 0)), interp="LINEAR")

    def pasa_vaca(f0, f1, y0=2.0, y1=9.0, x=-3.6):
        con(va, f0, (X(x), y0, 0))
        key(va, "location", f0, (X(x), y0, 0), interp="LINEAR")
        key(va, "location", f1 - 1, (X(x - 0.2), y1, 0), interp="LINEAR")
        key(va, "rotation_euler", f0, (0, 0, 0.25), interp="CONSTANT")
        key(vac, "rotation_euler", f0, (0, 0, 0.5), interp="LINEAR")
        key(vac, "rotation_euler", f1 - 1, (0, 0, -0.1), interp="LINEAR")

    def maneja(a, f0, face):
        as_ = 0.8 if a is pa else 1.05
        d.sienta(a, f0, X(DX), DY, 0.0, as_, face)
        for i, w in ((0, 1), (1, -1)):
            brazo(a, i, f0, (-1.25, 0, 0.12 * w))

    def atras(a, f0, face):
        d.sienta(a, f0, X(NX), NY, 0.12, 1.12 if a is jn else 1.0, face)

    def hz(a):
        return {pa: 0.8 + (2.0 - 0.84) * 0.95 + 0.19, jc: 1.05 + (2.04 - JCM.HIP) * 0.82 + 0.1, jn: 1.12 + (2.04 - JCM.HIP) * 0.62 + 0.1, hi: 1.0 + (2.0 - 0.84) * 0.62 + 0.12}[a]

    def suda(g, f, x, y, z, dur=16):
        key(g, "location", f, (x, y, z), interp="LINEAR")
        key(g, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        key(g, "scale", f, (0.4,) * 3, interp="LINEAR")
        key(g, "scale", f + 5, (1.1,) * 3, interp="LINEAR")
        key(g, "location", f + 5, (x, y, z - 0.02), interp="LINEAR")
        key(g, "location", f + dur, (x + 0.02, y, z - 0.42), interp="LINEAR")
        key(g, "scale", f + dur, (0, 0, 0), interp="CONSTANT")

    def brota(g, f, s=1.0):
        key(g, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        for df, v in ((0, 0.3), (3, 1.3), (6, 0.92), (9, 1.0)):
            key(g, "scale", f + df, (v * s,) * 3, interp="LINEAR")

    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    DE = ("ahora", "vaca", "tresveces", "fin")
    CARRO = ("uno", "prende", "apoca", "suda", "frena", "heli", "carcel", "zapato", "ilegal", "existe", "conluz", "perdido", "creias") + DE
    for f0, f1, name in SH:
        d.limpiar(f0)
        T = lambda t: f0 + round(t * 30)
        key(al, "energy", f0, 0.0, interp="CONSTANT")
        key(vol, "rotation_euler", f0, (PI / 2 - 0.35, 0, 0), interp="CONSTANT")
        key(foco, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        key(car, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
        if name in CARRO:
            con(c_de if name in DE else c_an, f0)
            luz(f0, name in ("uno", "apoca", "suda", "frena", "heli", "carcel", "zapato", "conluz", "perdido", "creias", "fin"))
            rueda(f0, f1)
        if name in ("uno", "fin"):                                      # el mismo grito, veinte años después
            a, h = (pa, jn) if name == "uno" else (jc, hi)
            maneja(a, f0, "shout")
            a.look(f0, yaw=-0.35, dur=1)
            brazo(a, 0, f0, (-2.75, 0.15, 0))
            for q in range(6):
                key(a.shoulders[0], "rotation_euler", f0 + 4 * q, (-2.75, 0.15 + 0.22 * (q % 2), 0), interp="BEZIER")
            atras(h, f0, "wow" if h is jn else "smile")
            h.look(f0, yaw=0.25, pitch=-0.1, dur=1)
            brazo(h, 1, f0, (-2.7, 0, 0.1))
            pasa_vaca(f0, f1, 3.5, 11.0)
            if name == "fin":
                luz(T(0.62), False)
                hi.face(T(0.66), "laugh")
                jc.look(T(0.7), yaw=0.0, dur=3)
                jc.face(T(0.72), "sheepish")
            pl(f0, f1, (X(0.15), -4.7, 2.05), (X(0.04), 0.3, 1.78), (X(0.1), -4.0, 2.0), (X(0.02), 0.3, 1.8), lens=27)
        elif name == "prende":
            maneja(pa, f0, "neutral")
            atras(jn, f0, "worried")
            jn.look(f0, pitch=0.3, dur=1)
            jn.look(T(0.25), pitch=-0.3, yaw=0.15, dur=4)
            brazo(jn, 1, T(0.2), (-2.8, 0, -0.1), dur=7)
            luz(T(0.55), True)
            jn.face(T(0.6), "smile")
            pa.face(T(0.75), "wow")
            jn.face(T(1.05), "worried")
            pl(f0, f1, (X(-0.35), -2.9, 2.0), (X(-0.4), 1.0, 1.85), (X(-0.3), -2.4, 1.95), (X(-0.3), 1.0, 1.92), lens=27)
        elif name == "apoca":
            maneja(pa, f0, "panico")
            atras(jn, f0, "wow")
            for q in range(f0, f1, 4):
                key(al, "energy", q, 1500.0 if (q // 4) % 2 else 200.0, interp="LINEAR")
                key(car, "rotation_euler", q, (0, 0.03 * (1 if (q // 4) % 2 else -1), 0), interp="LINEAR")
            for k, (g, r) in enumerate(sir):
                s = 1 if k else -1
                con(g, f0, (X(2.05 * s), -1.2, -2.6))
                key(g, "location", f0, (X(2.05 * s), -1.2, -2.6), interp="BEZIER")
                key(g, "location", T(0.3), (X(2.05 * s), -1.2, 0.25), interp="BEZIER")
                key(g, "location", T(0.42), (X(2.05 * s), -1.2, 0), interp="BEZIER")
                key(r, "rotation_euler", f0, (0, 0, 0), interp="LINEAR")
                key(r, "rotation_euler", f1 - 1, (0, 0, 9.0 * s), interp="LINEAR")
            pl(f0, f1, (X(0.5), -7.2, 1.5), (X(0), 0, 1.75), (X(0.3), -8.6, 1.3), (X(0), 0, 2.0), lens=26)
        elif name in ("suda", "frena"):
            maneja(pa, f0, "worried" if name == "suda" else "panico")
            atras(jn, f0, "wow")
            z = hz(pa)
            if name == "suda":
                pa.look(f0, yaw=-0.3, dur=1)
                pa.look(T(0.4), yaw=0.3, dur=5)
                for k, (t, sx) in enumerate(((0.02, 0.36), (0.25, -0.36), (0.5, 0.35))):
                    suda(gotas[k], T(t) + 1, X(DX) + sx, DY - 0.36, z - 0.1, 14)
                pl(f0, f1, (X(DX - 0.1), -2.9, 1.95), (X(DX - 0.05), 0, z - 0.28), (X(DX - 0.05), -2.4, 1.95), (X(DX), 0, z - 0.24), lens=27)
            else:
                for a, amp in ((pa, 0.32), (jn, 0.4)):
                    for df, v in ((0, 0.0), (4, amp), (11, -0.06), (16, 0)):
                        key(a.root, "rotation_euler", f0 + df, v, index=0, interp="BEZIER")
                for df, v in ((0, 0.0), (4, 0.07), (11, -0.02), (17, 0)):
                    key(car, "rotation_euler", f0 + df, (v, 0, 0), interp="BEZIER")
                pl(f0, f1, (X(0.1), -4.4, 2.0), (X(0.05), 0.3, 1.75), (X(0.05), -3.4, 1.9), (X(0.05), 0.3, 1.75), lens=26)
        elif name == "heli":
            maneja(pa, f0, "panico")
            atras(jn, f0, "wow")
            for k, (g, r, h) in enumerate(helis):
                x, y, z = ((-1.75, 1.5, 5.9), (0.1, 3.4, 7.3), (1.9, 1.7, 6.2))[k]
                con(g, f0, (X(x), y, z))
                key(g, "location", f0, (X(x * 2.0), y + 2, z + 3.5), interp="BEZIER")
                key(g, "location", T(0.4), (X(x), y, z), interp="BEZIER")
                key(g, "location", f1 - 1, (X(x + 0.15), y - 0.2, z - 0.15), interp="BEZIER")
                key(g, "rotation_euler", f0, (0.1, 0.12 * (1 - k), 0.35 * (1 - k)), interp="CONSTANT")
                key(r, "rotation_euler", f0, (0, 0, 0), interp="LINEAR")
                key(r, "rotation_euler", f1 - 1, (0, 0, 40.0), interp="LINEAR")
                for q in range(3):
                    key(h, "rotation_euler", f0 + 14 * q, (-0.1, (0.18 if q % 2 else -0.12) - 0.2 * (1 - k), 0), interp="BEZIER")
            pl(f0, f1, (X(0.4), -8.4, 1.2), (X(0), 0.8, 3.7), (X(0.2), -7.6, 1.1), (X(0), 0.8, 3.7), lens=22)
        elif name == "carcel":
            maneja(pa, f0, "panico")
            atras(jn, f0, "wow")
            jn.look(f0, yaw=0.4, dur=1)
            for i, w in ((0, 1), (1, -1)):
                brazo(pa, i, f0, (-2.75, 0, -0.35 * w))
            for q in range(f0, f1, 3):
                key(pa.root, "rotation_euler", q, 0.035 * (1 if (q // 3) % 2 else -1), index=1, interp="LINEAR")
            pl(f0, f1, (X(0.3), -3.7, 2.0), (X(0.32), 0.2, 1.82), (X(0.35), -3.0, 2.0), (X(0.36), 0.2, 1.86), lens=27)
        elif name == "zapato":
            atras(jn, f0, "sheepish")
            maneja(pa, f0, "angry")
            brazo(jn, 0, f0, (-1.2, 0.3, 0))
            brazo(jn, 1, f0, (-1.2, -0.3, 0))
            z = 1.62
            con(zap, f0, (X(NX), NY - 0.62, z))
            for df, zz in ((0, 1.0), (7, 1.72), (11, 1.58), (14, z)):
                key(zap, "location", f0 + df, (X(NX), NY - 0.62, zz), interp="BEZIER")
            key(zap, "scale", f0, (1.15,) * 3, interp="CONSTANT")
            key(zap, "rotation_euler", f0, (0.25, 0, -0.5), interp="LINEAR")
            key(zap, "rotation_euler", f1 - 1, (0.25, 0, 0.7), interp="LINEAR")
            pasa_vaca(f0, f1, 3.0, 12.0)
            jn.face(T(0.9), "grin")
            pl(f0, f1, (X(-0.5), -2.9, 2.05), (X(-0.5), 1.0, 1.85), (X(-0.5), -2.4, 2.0), (X(-0.52), 1.0, 1.86), lens=27)
        elif name == "ilegal":
            atras(jn, f0, "worried")
            maneja(pa, f0, "angry")
            jn.look(f0, yaw=0.3, dur=1)
            z = hz(jn)
            pl(f0, f1, (X(NX + 0.12), -1.2, z), (X(NX), 1.2, z - 0.24), (X(NX + 0.08), -0.85, z), (X(NX), 1.2, z - 0.22), lens=27)
        elif name == "existe":
            maneja(pa, f0, "angry")
            pa.look(f0, yaw=-0.5, dur=1)
            pa.look(T(0.9), yaw=0.0, dur=10)
            z = hz(pa)
            pl(f0, f1, (X(DX - 0.15), -2.5, z - 0.1), (X(DX), 0, z - 0.26), (X(DX), -1.75, z - 0.15), (X(DX), 0, z - 0.24), lens=28)
        elif name in ("cabeza", "juez"):
            pon(ju, f0, JU, 2.75, 0.0, "angry", z=1.35)
            zt = 3.5
            if name == "cabeza":
                pon(jn, f0, JU + 0.05, -1.5, PI, "wow")
                pon(jn, f0, JU + 0.05, -1.5, 0.15, "panico")
                jn.look(T(1.0), yaw=0.5, pitch=-0.3, dur=8)
                con(zap, f0, (JU + 0.05, -2.02, 0.78))
                brazo(jn, 0, f0, (-1.1, 0, 0.4))
                brazo(jn, 1, f0, (-1.1, 0, -0.4))
                ju.look(f0, pitch=0.35, dur=1)
                key(mazo, "location", f0, (0.95, 1.65, 3.5), interp="CONSTANT")
                key(mazo, "rotation_euler", f0, (-0.4, 0, 0), interp="CONSTANT")
                pl(f0, f1, (JU + 0.25, -6.0, 0.9), (JU, 0.5, 1.9), (JU + 0.15, -5.3, 0.75), (JU, 0.5, 2.0), lens=24)
            else:
                ju.look(f0, pitch=0.15, dur=1)
                ju.face(f0, "shout")
                brazo(ju, 1, f0, (-1.6, 0, 0))
                key(mazo, "location", f0, (0.95, 1.65, 3.7), interp="LINEAR")
                for df, zz, rx in ((0, 3.75, -0.55), (7, 3.1, 0.0), (12, 3.7, -0.5), (18, 3.75, -0.55), (22, 3.1, 0.0), (28, 3.6, -0.45), (40, 3.62, -0.45)):
                    if f0 + df < f1:
                        key(mazo, "location", f0 + df, (0.95, 1.65, zz), interp="LINEAR")
                        key(mazo, "rotation_euler", f0 + df, (rx, 0, 0), interp="LINEAR")
                pl(f0, f1, (JU + 0.2, -1.7, 3.4), (JU + 0.18, 2.5, 3.4), (JU + 0.15, -1.1, 3.4), (JU + 0.12, 2.5, 3.45), lens=26)
        elif name == "celda":
            pon(jn, f0, CE - 0.7, -0.75, 0.1, "sad")
            brazo(jn, 0, f0, (-1.35, 0, 0.15))
            brazo(jn, 1, f0, (-1.35, 0, -0.15))
            jn.look(T(0.55), yaw=0.6, dur=6)
            jn.face(T(0.7), "worried")
            for q in range(4):
                key(foco, "rotation_euler", f0 + 10 * q, (0, 0.1 * (1 if q % 2 else -1), -0.3), interp="BEZIER")
            pl(f0, f1, (CE + 0.2, -5.0, 1.4), (CE + 0.05, 0, 1.05), (CE + 0.1, -4.3, 1.35), (CE + 0.05, 0, 1.05), lens=26)
        elif name in ("veinte", "pregunta", "no"):
            con(s_de, f0)
            L = lambda x: SA + x
            px, jx = L(-0.42), L(0.88)
            d.sienta(pa, f0, px, 0.45, 0.12, 0.54, "smile")
            d.sienta(jc, f0, jx, 0.45, -0.15, 0.58, "smile")
            if name == "veinte":
                jc.look(f0, yaw=0.0, dur=1)
                jc.look(T(1.2), yaw=-0.5, dur=10)
                jc.face(T(1.6), "worried")
                pa.look(T(1.9), yaw=0.4, dur=8)
                pl(f0, f1, (L(0.3), -4.7, 1.7), (L(0.24), 0, 1.12), (L(0.26), -3.9, 1.6), (L(0.24), 0, 1.16), lens=26)
            elif name == "pregunta":
                jc.look(f0, yaw=-0.45, dur=1)
                jc.face(f0, "worried")
                pa.look(f0, yaw=0.4, dur=1)
                brazo(jc, 0, T(0.4), (-1.1, 0.4, 0), dur=6)
                brazo(jc, 0, T(1.6), (-0.4, 0.15, 0), dur=8)
                pa.face(T(1.3), "sheepish")
                pl(f0, f1, (L(0.62), -3.1, 1.55), (L(0.62), 0.3, 1.28), (L(0.55), -2.7, 1.5), (L(0.58), 0.3, 1.3), lens=27)
            else:
                pa.face(f0, "laugh")
                pa.look(f0, yaw=0.3, dur=1)
                pa.look(T(1.3), yaw=0.0, pitch=0.12, dur=8)
                pa.face(T(1.35), "sheepish")
                pl(f0, f1, (L(-0.25), -3.0, 1.6), (L(-0.3), 0.3, 1.35), (L(-0.32), -2.45, 1.6), (L(-0.38), 0.3, 1.4), lens=27)
        elif name in ("conluz", "perdido"):                              # recuerdo: lo que él escondía
            maneja(pa, f0, "worried")
            atras(jn, f0, "smile")
            jn.look(f0, yaw=0.3, dur=1)
            z = hz(pa)
            for i, w in ((0, 1), (1, -1)):
                brazo(pa, i, f0, (-1.35, 0.1 * w, 0))
            con(mapa, f0, (X(DX), -1.12, 1.45))
            key(mapa, "rotation_euler", f0, (-0.2, 0, 0), interp="LINEAR")
            if name == "conluz":
                luz(f0, False)
                luz(T(0.75), True)
                pa.look(f0, pitch=0.2, dur=1)
                pa.face(T(0.8), "panico")
                pa.look(T(0.8), pitch=0.0, dur=3)
                for q in range(5):
                    key(mapa, "rotation_euler", T(1.0) + 6 * q, (-0.2, 0.22 * (1 if q % 2 else -1), 0), interp="BEZIER")
                pasa_vaca(f0, f1, 3.0, 13.0)
                pl(f0, f1, (X(0.15), -4.4, 2.1), (X(0.12), 0.2, 1.74), (X(0.2), -3.7, 2.05), (X(0.2), 0.2, 1.76), lens=27)
            else:
                pa.look(f0, yaw=0.35, dur=1)
                pa.look(T(0.45), yaw=-0.35, dur=5)
                suda(gotas[0], f0 + 2, X(DX) + 0.36, DY - 0.36, z - 0.1)
                suda(gotas[1], f0 + 9, X(DX) - 0.36, DY - 0.36, z - 0.1)
                pl(f0, f1, (X(DX), -2.6, 2.1), (X(DX), 0, z - 0.3), (X(DX), -2.25, 2.1), (X(DX), 0, z - 0.28), lens=27)
        elif name == "creias":                                           # y así lo veía el niño
            maneja(pa, f0, "proud")
            atras(jn, f0, "happy")
            jn.look(f0, yaw=0.4, pitch=-0.08, dur=1)
            z = hz(pa)
            con(cor, f0, (X(DX), DY + 0.02, z + 0.25))
            brota(cor, T(0.4), 1.0)
            for k, (x, zz) in enumerate(((0.05, 2.1), (1.12, 2.0), (0.12, 1.55), (1.1, 1.6), (-0.1, 1.85))):
                con(chis[k], f0, (X(x), -0.5, zz))
                for q in range(f0, f1 - 1, 9):
                    v = 1.0 if ((q - f0) // 9 + k) % 2 else 0.15
                    key(chis[k], "scale", q, (v,) * 3, interp="BEZIER")
            pl(f0, f1, (X(0.0), -4.2, 2.1), (X(0.05), 0.4, 1.85), (X(0.05), -3.5, 2.05), (X(0.05), 0.4, 1.87), lens=27)
        elif name == "ahora":
            maneja(jc, f0, "proud")
            atras(hi, f0, "neutral")
            hi.look(T(0.5), yaw=-0.9, dur=8)
            pasa_vaca(f0, f1, 2.5, 11.0)
            pl(f0, f1, (X(0.6), -7.6, 1.7), (X(0), 0, 1.55), (X(0.2), -5.2, 1.9), (X(0), 0, 1.7), lens=26)
        elif name == "vaca":
            maneja(jc, f0, "smile")
            atras(hi, f0, "neutral")
            hi.look(f0, yaw=-0.8, dur=1)
            hi.look(T(0.5), yaw=0.35, dur=6)
            jc.face(T(0.9), "worried")
            pl(f0, f1, (X(-0.25), -3.6, 2.05), (X(-0.2), 0.6, 1.76), (X(-0.3), -3.0, 2.0), (X(-0.25), 0.6, 1.76), lens=27)
        elif name == "tresveces":                                        # la vaca los sigue con la cabeza
            x = 4.2
            con(va, f0, (X(x), -1.0, 0))
            key(va, "rotation_euler", f0, (0, 0, -0.1), interp="CONSTANT")
            key(mundo, "location", f0, (RO, 0, 0), interp="CONSTANT")
            key(mundo, "location", f1 - 1, (RO, 0, 0), interp="CONSTANT")
            maneja(jc, f0, "worried")
            atras(hi, f0, "neutral")
            for q in range(f0, f1, 3):
                key(car, "location", q, (RO, 14.0 - 15.0 * (q - f0) / max(1, f1 - f0), 0), interp="LINEAR")
            for a, (ax, ay, az) in ((jc, (X(DX), DY, 0)), (hi, (X(NX), NY, 0))):
                z0 = a.root.location.z
                as_ = 1.05 if a is jc else 1.0
                zz = d.z_sentado(a, as_)
                for q in range(f0, f1, 3):
                    key(a.root, "location", q, (ax, ay + 14.0 - 15.0 * (q - f0) / max(1, f1 - f0), zz), interp="LINEAR")
            key(vac, "rotation_euler", f0, (0, 0, -0.9), interp="BEZIER")
            key(vac, "rotation_euler", f1 - 1, (0, 0, -0.1), interp="BEZIER")
            for q in range(f0, f1 - 1, 8):
                key(vac, "location", q, (0.88, -0.26, 1.5 + 0.03 * ((q - f0) // 8 % 2)), interp="BEZIER")
            pl(f0, f1, (X(5.3), -6.4, 1.7), (X(3.75), 0, 1.35), (X(5.2), -5.6, 1.65), (X(4.0), 0, 1.4), lens=26)
        else:
            raise ValueError("plano sin escena: " + name)

    quien = {"papa": pa, "nino": jn, "jc": jc, "juez": ju, "hijo": hi}
    d.cierra(END, quien, tl["lines"], ("sal_luz", "juz_luz", "cel_luz"), (mundo, car, vol, vac, mazo, foco) + tuple(h[1] for h in helis) + tuple(h[2] for h in helis) + tuple(s[1] for s in sir))
    return END
