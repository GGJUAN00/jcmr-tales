"""Mi mascota crece con cada mentira — escena.
Sets: callejón de la tienda (0,0) · interior de la tienda (100,0) · salón (200,0) · patio (300,0) · casa (400,0) · calle (500,0)"""
import json, math, os, random
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_roblox as RB
import isla_mascota as M
from isla_vida import vida, gestos, postura, camara_viva, mecer, flotar, titilar, polvo, rebote

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
EXT, INT, SAL, PAT, CAS, CAL = (0, 0, 0), (100, 0, 0), (200, 0, 0), (300, 0, 0), (400, 0, 0), (500, 0, 0)

# planos: (inicio s, fin s, nombre) — ajustados a las voces reales (story.json)
SHOTS = [
    (0.0, 2.0, "ff_gigante"), (2.0, 3.7, "ff_martin"), (3.7, 6.4, "ff_tablero"), (6.4, 10.0, "eso_creia"),
    (10.0, 12.6, "salon_solo"), (12.6, 14.1, "cero_amigos"), (14.1, 16.3, "calle"), (16.3, 19.0, "tienda_ext"),
    (19.0, 21.6, "tienda_int"), (21.6, 25.4, "senora_cu"), (25.4, 27.4, "regla"), (27.4, 29.8, "caja"),
    (29.8, 34.6, "chispa_mano"), (34.6, 38.0, "cocina"), (38.0, 42.5, "bolso_cu"), (42.5, 47.3, "salon_leo"),
    (47.3, 49.9, "miente"), (49.9, 53.1, "pop_gato"), (53.1, 55.3, "leo_pregunta"), (55.3, 58.7, "pop_perro"),
    (58.7, 63.0, "pop_pop"), (63.0, 65.2, "estornudo"), (65.2, 68.0, "patio_grito"), (68.0, 70.9, "dragon_cancha"),
    (70.9, 73.6, "martin_corre"), (73.6, 77.9, "revela"), (77.9, 82.6, "chispa_detras"), (82.6, 86.4, "leo_debajo"),
    (86.4, 92.4, "leo_confiesa"), (92.4, 95.5, "reloj3"), (95.5, 97.6, "peligro"), (97.6, 100.9, "banca"),
    (100.9, 106.6, "confiesa"), (106.6, 109.5, "mano"), (109.5, 111.6, "leo_respira"), (111.6, 118.9, "leo_confiesa2"),
    (118.9, 122.6, "azul_cae"), (122.6, 124.5, "timbre"), (124.5, 128.6, "patio_dragones"), (128.6, 131.8, "casa_noche"),
    (131.8, 136.6, "mama_consejo"), (136.6, 139.1, "martin_pregunta"), (139.1, 142.3, "mama_nunca"), (142.3, 146.31, "bolso_final"),
]

# líneas que Martín dice en escena (el narrador es él contando, pero estas las dice frente a los demás)
MARTIN_DICE = {"n07", "n09", "n10", "n20", "n25"}


def build(talk):
    reset()
    END = F(SHOTS[-1][1])
    sky = LK.Sky()
    LK.post()
    cam = Cam(lens=30)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 2.8
    camara_viva(cam)
    vs = scene().view_settings
    amb = sky.amb.inputs["Strength"]

    def light(f, exp, sun, a):
        vs.exposure = exp
        vs.keyframe_insert("exposure", frame=f)
        key(sky.sun.data, "energy", f, sun, interp="CONSTANT")
        amb.default_value = a
        amb.keyframe_insert("default_value", frame=f)

    day = lambda f: light(f, 0.15, 4.2, 0.75)
    backlit = lambda f: light(f, -1.6, 0.3, 1.6)       # gigante a contraluz: no se ve de qué color es
    dusk = lambda f: light(f, -0.3, 1.2, 0.35)
    night = lambda f: light(f, -1.2, 0.1, 0.06)

    # ---------------- escenarios
    M.tienda_exterior("callejon", EXT)
    lamp_ext = bpy.data.objects["callejon_farol"]
    mecer(lamp_ext, 0.12, 40)
    _, jars, caja, tapa = M.tienda_interior("tienda", INT)
    for j in jars[::3]:
        flotar(j, 0.05, 35)
    polvo("polvo_tienda", (INT[0], INT[1] + 0.5, 1.8), size=(7, 5, 2.6), n=50)
    _, bor, desks = M.salon("salon", SAL)
    polvo("polvo_salon", (SAL[0] - 2, SAL[1], 2.0), size=(6, 8, 2.5), n=40)
    _, nums, flag, benches = M.patio("patio", PAT)
    mecer(flag, 0.25, 18)
    _, lamp_casa = M.casa("casa", CAS)
    mecer(lamp_casa, 0.04, 70)
    st = C.street("calle", (CAL[0], -2, 0), length=90)
    st.rotation_euler = (0, 0, math.pi / 2)
    C.apartment_building("cal_ed1", (CAL[0] - 8, 12, 0), floors=8, w=14)
    C.apartment_building("cal_ed2", (CAL[0] + 9, 13, 0), floors=6, w=12, wall="#cfe0ea", accent="#6d8fb0")
    C.skyline("ciudad", (CAL[0], 30, 0), radius=75)
    for i, x in enumerate((-10, -3, 4, 11)):
        C.tree(f"cal_arbol{i}", (CAL[0] + x, 3.4, 0.13), seed=i)
    box("pasto", (2000, 400, 0.1), (300, 0, -0.14), LK.grass(), None)

    bolso_mesa = M.bolso("bolso", (CAS[0] + 0.5, 0.75, 0.84))
    llav = M.llavero("llavero", FAR)

    # ---------------- elenco
    martin = R2.make("martin", FAR, name="Martin")
    leo = R2.make("leo", FAR, name="Leo")
    mama = R2.make("mama", FAR, name="Mama")
    senora = R2.make("senora", FAR, scale=0.82, name="Senora")
    profe = R2.make_extra(40, FAR)
    cast = (martin, leo, mama, senora, profe)
    chispa = M.Dragon("chispa", loc=FAR, scale=0.07)
    azul = M.Dragon("azul", body="#3a7bd5", belly="#9cd3ff", horn="#e8f4ff", loc=FAR, scale=6.5)
    minis = [M.Dragon(f"mini{i}", body=c, belly="#ffe9b0", loc=FAR, scale=0.5)
             for i, c in enumerate(("#9b5de5", "#00bb7a", "#f15bb5", "#fee440", "#00bbf9"))]
    dragons = [chispa, azul] + minis
    # compañeros: fijos en el salón y en el patio
    rr = random.Random(4)
    clase = []
    for i, (x, y) in enumerate(desks):
        if (round(x, 2), round(y, 2)) in ((-1.2, -0.2), (1.2, -0.2), (-1.2, 1.8)):
            continue
        if rr.random() < 0.75:
            clase.append(R2.make_extra(i, (SAL[0] + x, SAL[1] + y - 0.65, 0), yaw=math.pi + rr.uniform(-0.3, 0.3)))
    yard, yard_home = [], []
    for i in range(12):
        a = i / 12 * 2 * math.pi
        h = (PAT[0] + 5.5 * math.cos(a), PAT[1] - 3 + 2.5 * math.sin(a), 0)
        yw = rr.uniform(-0.6, 0.6)
        yard.append(R2.make_extra(20 + i, h, yaw=yw))
        yard_home.append((h, yw))

    def park(f, keep=()):
        for a in cast:
            if a not in keep:
                a.place(f, FAR)
        for d in dragons:
            if d not in keep:
                d.place(f, FAR)

    def board(f, v):
        for k, o in nums.items():
            s = 1.0 if k == v else 0.0
            key(o, "scale", f, (s, s, s), interp="CONSTANT")

    def obj_at(o, f, loc, rot=None, scale=None):
        key(o, "location", f, loc, interp="CONSTANT")
        if rot is not None:
            key(o, "rotation_euler", f, rot, interp="CONSTANT")
        if scale is not None:
            key(o, "scale", f, scale, interp="CONSTANT")

    def run_away(f0, f1, people, center, dist=7.0):
        for p in people:
            scene().frame_set(f0)
            p0 = p.root.location.copy()
            d = (p0 - Vector((center[0], center[1], 0)))
            d.z = 0
            d = d.normalized() if d.length > 0.01 else Vector((1, 0, 0))
            p.move(f0, f1, tuple(p0), tuple(p0 + d * dist), gait="run")

    board(1, "04:00")
    for a in cast:
        a.arms(1, "rest", dur=0)
    for d in dragons:
        d.place(1, FAR)
    obj_at(llav, 1, FAR)
    key(tapa, "location", 1, (0, 0, 0.3), interp="CONSTANT")
    key(bor, "scale", 1, (1, 1, 1), interp="CONSTANT")

    fr = {name: (F(t0), F(t1)) for t0, t1, name in SHOTS}
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "timeline.json")) else None
    lines = {l["id"]: (l["f0"] + 1, l["f1"] + 1) for l in (tl["lines"] if tl else [])}
    if not lines:  # sin timeline todavía: tiempos del story.json
        st_ = json.load(open(os.path.join(HERE, "story.json"), encoding="utf-8"))
        for l in st_["lines"]:
            lines[l["id"]] = (F(l["at"]), F(l["at"]) + int(len(l["text"]) / 14 * FPS))
    T = lambda s: F(s)  # segundo -> fotograma

    MX, MY = SAL[0] - 1.2, SAL[1] - 0.2 - 0.65   # Martín de pie frente a su pupitre
    MAR_YAW, LEO_YAW = 2.21, -0.93                # se miran de frente (Martín hacia +X+Y, Leo hacia -X-Y)
    for name, (f0, f1) in fr.items():
        park(f0)
        day(f0)
        for p, (h, yw) in zip(yard, yard_home):
            p.place(f0, h, yaw=yw)
        for a in cast:
            a.arms(f0, "rest", dur=0)
            postura(a, f0 - 1, "neutral", dur=1)
        if name == "ff_gigante":
            azul.place(f0, (PAT[0], PAT[1] + 12, 0), yaw=0.0, scale=6.5)
            martin.place(f0, (PAT[0] + 1.0, PAT[1] - 6, 0), yaw=math.pi)
            cam.shot(f0, f1, (PAT[0] + 1.8, PAT[1] - 10.8, 0.9), (PAT[0] + 0.5, PAT[1] + 12, 4.5), (PAT[0] + 1.6, PAT[1] - 10.2, 0.88), None, lens0=28)
        elif name == "ff_martin":
            azul.place(f0, (PAT[0], PAT[1] + 12, 0), yaw=0.0, scale=6.5)
            martin.place(f0, (PAT[0] + 1.0, PAT[1] - 6, 0), yaw=0.2)
            postura(martin, f0, "miedo", dur=6)
            run_away(f0, f1, yard[:6], (PAT[0], PAT[1] + 10), 6)
            cam.shot(f0, f1, (PAT[0] + 1.9, PAT[1] - 9.8, 1.8), (PAT[0] + 1.0, PAT[1] - 6, 1.9), (PAT[0] + 1.8, PAT[1] - 9.2, 1.8), None, lens0=35)
        elif name == "ff_tablero":
            board(f0, "04:00")
            cam.shot(f0, f1, (PAT[0] + 8.5, PAT[1] + 20, 7.0), (PAT[0] + 8.5, PAT[1] + 28.6, 7.6), (PAT[0] + 8.5, PAT[1] + 22.5, 7.4), None, lens0=35)
        elif name == "eso_creia":
            martin.place(f0, (PAT[0] + 1.0, PAT[1] - 6, 0), yaw=math.pi)
            martin.turn(f0 + 8, f0 + 22, 0.0)
            postura(martin, f0 + 20, "pensativo", dur=10)
            martin.face(f0 + 20, "sheepish")
            cam.shot(f0, f1, (PAT[0] + 1.0, PAT[1] - 9.5, 2.0), (PAT[0] + 1.0, PAT[1] - 6, 2.0), (PAT[0] + 1.0, PAT[1] - 8.6, 2.0), None, lens0=35)
        elif name == "salon_solo":
            martin.place(f0, (MX, MY, 0), yaw=math.pi)
            postura(martin, f0, "triste", dur=10)
            cam.shot(f0, f1, (MX + 0.2, MY + 3.6, 2.3), (MX, MY, 1.5), (MX + 0.15, MY + 3.2, 2.2), None, lens0=30)
        elif name == "cero_amigos":
            martin.place(f0, (MX, MY, 0), yaw=math.pi)
            postura(martin, f0, "triste", dur=1)
            cam.shot(f0, f1, (MX + 0.4, MY + 2.0, 1.95), (MX, MY, 1.9), None, None, lens0=40)
        elif name == "calle":
            martin.place(f0, (CAL[0] - 6, 1.0, 0), yaw=-math.pi / 2)
            martin.move(f0, f1, (CAL[0] - 6, 1.0, 0), (CAL[0] + 1, 1.0, 0))
            mochila_cal = None
            cam.follow(f0, f1, martin.root, (-0.6, -7.5, 1.7), look_offset=(0.8, 0, 1.3))
        elif name == "tienda_ext":
            dusk(f0)
            martin.place(f0, (EXT[0] - 0.8, EXT[1] + 2, 0), yaw=math.pi)
            martin.move(f0, f0 + 45, (EXT[0] - 0.8, EXT[1] + 2, 0), (EXT[0] - 0.3, EXT[1] + 6.5, 0))
            postura(martin, f0 + 45, "sorpresa", dur=8)
            cam.shot(f0, f1, (EXT[0] + 1.2, EXT[1] - 3.5, 1.3), (EXT[0], EXT[1] + 9, 2.6), (EXT[0] + 0.8, EXT[1] - 1.5, 1.4), None, lens0=22)
        elif name == "tienda_int":
            senora.place(f0, (INT[0], INT[1] + 2.0, 0), yaw=0.0)
            martin.place(f0, (INT[0] + 0.3, INT[1] - 1.8, 0), yaw=math.pi)
            martin.move(f0, f0 + 40, (INT[0] + 0.3, INT[1] - 1.8, 0), (INT[0] + 0.2, INT[1] - 0.4, 0))
            senora.look(f0, yaw=0.6, dur=1)
            senora.look(f0 + 20, yaw=0.0, dur=30)
            cam.shot(f0, f1, (INT[0] - 3.0, INT[1] - 2.9, 2.0), (INT[0] + 0.1, INT[1] + 0.8, 1.4), (INT[0] - 2.4, INT[1] - 2.6, 1.9), None, lens0=22)
        elif name == "senora_cu":
            senora.place(f0, (INT[0], INT[1] + 2.0, 0), yaw=0.0)
            senora.face(f0, "smile")
            cam.shot(f0, f1, (INT[0] + 0.35, INT[1] + 0.55, 1.75), (INT[0], INT[1] + 2.0, 1.72), None, None, lens0=40)
        elif name == "regla":
            martin.place(f0, (INT[0] + 0.2, INT[1] - 0.4, 0), yaw=math.pi)
            senora.place(f0, (INT[0], INT[1] + 2.0, 0), yaw=0.0)
            postura(martin, f0, "pensativo", dur=10)
            cam.shot(f0, f1, (INT[0] - 0.3, INT[1] + 1.3, 2.1), (INT[0] + 0.2, INT[1] - 0.4, 2.0), None, None, lens0=40)
        elif name == "caja":
            senora.place(f0, (INT[0], INT[1] + 2.0, 0), yaw=0.0)
            chispa.place(f0, (INT[0], INT[1] + 1.0, 1.42), yaw=0.0, scale=0.001)
            key(tapa, "location", f0 + 25, (0, 0, 0.3), interp="BEZIER")
            key(tapa, "location", f0 + 31, (0.25, -0.2, 0.75), interp="BEZIER")
            key(tapa, "location", f0 + 45, (0.5, -0.5, -0.12), interp="CONSTANT")
            chispa.grow(f0 + 28, 0.07, dur=8)
            cam.shot(f0, f1, (INT[0] + 0.0, INT[1] - 0.6, 1.5), (INT[0], INT[1] + 1.0, 1.25), (INT[0] + 0.0, INT[1] - 0.2, 1.45), None, lens0=50)
        elif name == "chispa_mano":
            martin.place(f0, (INT[0] + 0.2, INT[1] - 0.4, 0), yaw=0.0)
            martin.arms(f0, "reach", dur=0)
            martin.face(f0, "happy")
            chispa.place(f0, (INT[0] + 0.45, INT[1] - 1.35, 1.62), yaw=0.0, scale=0.07)
            chispa.flap(f0 + 30, f0 + 70)
            cam.shot(f0, f1, (INT[0] + 0.7, INT[1] - 2.9, 1.9), (INT[0] + 0.3, INT[1] - 1.2, 1.75), (INT[0] + 0.6, INT[1] - 2.5, 1.85), None, lens0=40)
        elif name == "cocina":
            dusk(f0)
            mama.place(f0, (CAS[0] + 1.3, CAS[1] + 1.7, 0), yaw=-0.9)
            martin.place(f0, (CAS[0] - 1.0, CAS[1] - 0.3, 0), yaw=math.pi - 0.6)
            chispa.place(f0, (CAS[0] - 0.3, CAS[1] + 0.4, 0.84), yaw=0.6, scale=0.07)
            postura(mama, f0 + 15, "alegre", dur=10)
            mama.face(f0 + 25, "smile")
            cam.shot(f0, f1, (CAS[0] - 0.4, CAS[1] - 3.2, 1.9), (CAS[0] + 0.2, CAS[1] + 0.8, 1.3), (CAS[0] - 0.2, CAS[1] - 2.8, 1.9), None, lens0=26)
        elif name == "bolso_cu":
            dusk(f0)
            mama.place(f0, (CAS[0] + 1.3, CAS[1] + 1.7, 0), yaw=-0.9)
            mama.face(f0, "smile")
            rebote(bolso_mesa, T(41.3), amp=0.09, dur=8)
            cam.shot(f0, f1, (CAS[0] + 0.3, CAS[1] - 0.4, 1.2), (CAS[0] + 0.5, CAS[1] + 0.75, 1.05), (CAS[0] + 0.4, CAS[1] - 0.1, 1.15), None, lens0=45)
        elif name == "salon_leo":
            martin.place(f0, (MX, MY, 0), yaw=math.pi)
            leo.place(f0, (MX + 1.2, MY + 3.2, 0), yaw=0.0)
            leo.move(f0, f0 + 55, (MX + 1.2, MY + 3.2, 0), (MX + 1.2, MY + 0.9, 0))
            leo.turn(f0 + 55, f0 + 65, LEO_YAW)
            martin.turn(f0 + 35, f0 + 50, MAR_YAW)
            postura(leo, f0 + 60, "decidido", dur=10)
            chispa.place(f0, (MX + 0.25, MY + 0.65, 0.8), yaw=math.pi, scale=0.07)
            cam.shot(f0, f1, (MX - 1.6, MY + 4.4, 3.2), (MX + 0.6, MY + 0.6, 1.3), (MX - 1.3, MY + 4.0, 3.0), None, lens0=24)
        elif name == "miente":
            martin.place(f0, (MX, MY, 0), yaw=MAR_YAW)
            leo.place(f0, (MX + 1.2, MY + 0.9, 0), yaw=LEO_YAW)
            martin.face(f0, "sheepish")
            chispa.place(f0, (MX + 0.25, MY + 0.65, 0.8), yaw=math.pi, scale=0.07)
            cam.shot(f0, f1, (MX + 0.4, MY + 2.2, 2.2), (MX, MY, 2.0), None, None, lens0=40)
        elif name == "pop_gato":
            martin.place(f0, (MX, MY, 0), yaw=MAR_YAW)
            leo.place(f0, (MX + 1.2, MY + 0.9, 0), yaw=LEO_YAW)
            chispa.place(f0, (MX + 0.25, MY + 0.65, 0.8), yaw=math.pi + 0.5, scale=0.07)
            chispa.grow(T(50.0), 0.25)
            postura(leo, T(50.3), "sorpresa", dur=6)
            postura(martin, T(50.3), "sorpresa", dur=6)
            cam.shot(f0, f1, (MX + 0.3, MY + 2.0, 1.9), (MX + 0.25, MY + 0.65, 0.95), (MX + 0.3, MY + 2.3, 2.0), (MX + 0.25, MY + 0.65, 1.15), lens0=35)
        elif name == "leo_pregunta":
            martin.place(f0, (MX, MY, 0), yaw=MAR_YAW)
            leo.place(f0, (MX + 1.2, MY + 0.9, 0), yaw=LEO_YAW)
            leo.face(f0, "grin")
            cam.shot(f0, f1, (MX - 0.9, MY + 0.3, 2.2), (MX + 1.2, MY + 0.9, 2.05), None, None, lens0=40)
        elif name == "pop_perro":
            martin.place(f0, (MX, MY, 0), yaw=MAR_YAW)
            leo.place(f0, (MX + 1.2, MY + 0.9, 0), yaw=LEO_YAW)
            martin.face(f0, "grin")
            chispa.place(f0, (MX + 0.25, MY + 0.65, 0.8), yaw=math.pi + 0.5, scale=0.25)
            chispa.grow(T(56.5), 0.45)
            for c in clase[:4]:
                postura(c, T(56.7), "sorpresa", dur=6)
            cam.shot(f0, f1, (MX + 0.3, MY + 2.5, 1.95), (MX + 0.25, MY + 0.65, 1.15), (MX + 0.3, MY + 2.9, 2.05), (MX + 0.25, MY + 0.65, 1.3), lens0=30)
        elif name == "pop_pop":
            martin.place(f0, (MX, MY, 0), yaw=MAR_YAW)
            leo.place(f0, (MX + 1.2, MY + 0.9, 0), yaw=LEO_YAW)
            martin.face(f0, "grin")
            chispa.place(f0, (MX, MY + 1.6, 0), yaw=math.pi + 0.4, scale=0.45)
            chispa.grow(T(61.9), 0.6, dur=8)
            chispa.grow(T(62.4), 0.8, dur=8)
            postura(leo, T(62.0), "sorpresa", dur=6)
            leo.face(T(62.0), "wow")
            for c in clase:
                postura(c, T(62.1), "sorpresa", dur=6)
            cam.shot(f0, f1, (MX + 3.4, MY + 4.2, 3.0), (MX + 0.3, MY + 0.8, 1.2), (MX + 3.7, MY + 4.4, 3.2), None, lens0=22)
        elif name == "estornudo":
            profe.place(f0, (SAL[0] + 3.4, SAL[1] + 3.0, 0), yaw=-0.6)
            chispa.place(f0, (SAL[0] + 1.4, SAL[1] + 2.6, 0), yaw=math.pi / 2, scale=0.8)
            chispa.sneeze(T(63.7))
            postura(profe, T(63.8), "sorpresa", dur=6)
            profe.face(T(63.8), "wow")
            key(chispa.head, "rotation_euler", T(64.3), (0.0, 0, 0), interp="BEZIER")
            key(chispa.head, "rotation_euler", T(64.6), (0.6, 0, -0.3), interp="BEZIER")
            key(chispa.head, "rotation_euler", T(65.0), (0.0, 0, 0), interp="BEZIER")
            key(bor, "scale", T(64.6), (1, 1, 1), interp="CONSTANT")
            key(bor, "scale", T(64.7), (0, 0, 0), interp="CONSTANT")
            cam.shot(f0, f1, (SAL[0] + 4.6, SAL[1] + 1.4, 1.9), (SAL[0] + 2.2, SAL[1] + 3.0, 1.0), (SAL[0] + 4.3, SAL[1] + 1.6, 1.9), None, lens0=26)
        elif name == "patio_grito":
            run_away(f0, f1, yard, (PAT[0], PAT[1] + 10), 5)
            for p in yard:
                p.face(f0, "shout")
                postura(p, f0, "miedo", dur=6)
            cam.shot(f0, f1, (PAT[0] - 1.8, PAT[1] - 16.5, 1.1), (PAT[0], PAT[1] + 2, 1.9), (PAT[0] - 1.5, PAT[1] - 15.8, 1.15), None, lens0=44)
            cam.shake(f0, f1, 0.05)
        elif name == "dragon_cancha":
            azul.place(f0, (PAT[0], PAT[1] + 12, 0), yaw=0.0, scale=6.5)
            cam.shot(f0, f1, (PAT[0] - 4, PAT[1] - 14, 1.2), (PAT[0], PAT[1] + 12, 6.0), (PAT[0] - 3, PAT[1] - 13, 1.0), None, lens0=26)
        elif name == "martin_corre":
            martin.place(f0, (PAT[0] - 6, PAT[1] - 8, 0), yaw=math.pi)
            martin.move(f0, f1, (PAT[0] - 6, PAT[1] - 8, 0), (PAT[0] - 2.5, PAT[1] + 1, 0), gait="run")
            azul.place(f0, (PAT[0], PAT[1] + 12, 0), yaw=0.0, scale=6.5)
            cam.follow(f0, f1, martin.root, (2.0, -5.0, 1.6), look_offset=(0, 6, 3.0))
        elif name == "revela":
            azul.place(f0, (PAT[0], PAT[1] + 12, 0), yaw=0.0, scale=6.5)
            martin.place(f0, (PAT[0] - 2.5, PAT[1] + 1, 0), yaw=math.pi)
            postura(martin, T(74.6), "sorpresa", dur=8)
            cam.shot(f0, f1, (PAT[0] - 11, PAT[1] - 2, 4), (PAT[0], PAT[1] + 12, 8), (PAT[0] + 6, PAT[1] - 6, 3), (PAT[0], PAT[1] + 12, 9), lens0=22)
        elif name == "chispa_detras":
            azul.place(f0, (PAT[0], PAT[1] + 12, 0), yaw=0.0, scale=6.5)
            chispa.place(f0, (PAT[0] + 3.4, PAT[1] + 8.6, 0), yaw=-0.3, scale=0.6)
            chispa.tremble(f0, f1, 0.04)
            chispa.sad(f0, dur=6)
            cam.shot(f0, f1, (PAT[0] + 4.8, PAT[1] + 4.4, 1.0), (PAT[0] + 3.4, PAT[1] + 8.6, 0.9), (PAT[0] + 4.6, PAT[1] + 5.0, 1.0), None, lens0=35)
        elif name == "leo_debajo":
            azul.place(f0, (PAT[0], PAT[1] + 12, 0), yaw=0.0, scale=6.5)
            azul.sad(f0, dur=20)
            leo.place(f0, (PAT[0] - 0.6, PAT[1] + 7.0, 0), yaw=0.2)
            postura(leo, f0, "triste", dur=8)
            mo = M.mochila("mochila_leo", (PAT[0] - 1.2, PAT[1] + 6.8, 0), "#d62828", open_=True)
            key(mo, "scale", 1, (0, 0, 0), interp="CONSTANT")
            key(mo, "scale", f0, (1, 1, 1), interp="CONSTANT")
            key(mo, "scale", f1, (0, 0, 0), interp="CONSTANT")
            cam.shot(f0, f1, (PAT[0] - 1.0, PAT[1] - 1.0, 4.5), (PAT[0] - 0.6, PAT[1] + 7.0, 1.4), (PAT[0] - 0.9, PAT[1] + 2.0, 2.4), None, lens0=26)
        elif name == "leo_confiesa":
            azul.place(f0, (PAT[0], PAT[1] + 12, 0), yaw=0.0, scale=6.5)
            leo.place(f0, (PAT[0] - 0.6, PAT[1] + 7.0, 0), yaw=0.2)
            postura(leo, f0, "triste", dur=1)
            leo.face(f0, "sad")
            cam.shot(f0, f1, (PAT[0] - 1.25, PAT[1] + 3.8, 2.0), (PAT[0] - 0.6, PAT[1] + 7.0, 1.9), (PAT[0] - 1.15, PAT[1] + 4.1, 2.0), None, lens0=38)
        elif name == "reloj3":
            board(f0, "03:00")
            cam.shot(f0, f1, (PAT[0] + 8.5, PAT[1] + 22.5, 7.4), (PAT[0] + 8.5, PAT[1] + 28.6, 7.6), (PAT[0] + 8.5, PAT[1] + 24.5, 7.5), None, lens0=35)
        elif name == "peligro":
            azul.place(f0, (PAT[0], PAT[1] + 12, 0), yaw=0.0, scale=6.5)
            azul.tremble(f0, f1, 0.08)
            cam.shot(f0, f1, (PAT[0] + 9, PAT[1] + 2, 0.6), (PAT[0], PAT[1] + 18, 10), (PAT[0] + 8, PAT[1] + 3, 0.6), None, lens0=18)
            cam.shake(f0, f1, 0.04)
        elif name == "banca":
            bx, by = benches[1]
            martin.place(f0, (bx + 1.2, by, 0), yaw=math.pi / 2)
            martin.jump(T(98.4), height=0.6, dur=12)
            key(martin.root, "location", T(98.4) + 12, (bx, by, 0.48), interp="CONSTANT")
            postura(martin, T(99.9), "decidido", dur=8)
            cam.shot(f0, f1, (bx + 5.0, by - 2.4, 1.4), (bx + 0.5, by, 1.8), (bx + 4.4, by - 2.0, 1.5), None, lens0=26)
        elif name == "confiesa":
            bx, by = benches[1]
            martin.place(f0, (bx, by, 0.48), yaw=math.pi / 2)
            postura(martin, f0, "decidido", dur=1)
            chispa.place(f0, (bx + 1.3, by - 0.3, 0), yaw=-math.pi / 2, scale=0.6)
            chispa.shrink(T(102.0), 0.42)
            chispa.shrink(T(103.7), 0.26)
            chispa.shrink(T(105.6), 0.12)
            for p in yard[:7]:
                pass
            cam.shot(f0, f1, (bx + 4.2, by - 2.2, 1.6), (bx + 0.6, by - 0.4, 1.7), (bx + 3.6, by - 1.8, 1.7), None, lens0=28)
        elif name == "mano":
            bx, by = benches[1]
            martin.place(f0, (bx, by, 0.48), yaw=math.pi / 2)
            martin.arms(f0, "reach", dur=0)
            martin.face(f0, "happy")
            chispa.place(f0, (bx + 0.95, by, 2.1), yaw=-math.pi / 2, scale=0.07)
            chispa.flap(f0 + 10, f1)
            cam.shot(f0, f1, (bx + 2.4, by + 1.0, 2.4), (bx + 0.95, by, 2.15), (bx + 2.2, by + 0.9, 2.35), None, lens0=40)
        elif name == "leo_respira":
            leo.place(f0, (PAT[0] - 0.6, PAT[1] + 7.0, 0), yaw=0.2)
            postura(leo, f0 + 10, "decidido", dur=14)
            cam.shot(f0, f1, (PAT[0] - 1.0, PAT[1] + 4.8, 2.0), (PAT[0] - 0.6, PAT[1] + 7.0, 2.05), None, None, lens0=40)
        elif name == "leo_confiesa2":
            azul.place(f0, (PAT[0], PAT[1] + 12, 0), yaw=0.0, scale=6.5)
            azul.sad(f0, dur=1)
            leo.place(f0, (PAT[0] - 0.6, PAT[1] + 7.0, 0), yaw=0.2)
            leo.face(f0, "sad")
            leo.face(T(117.8), "sheepish")
            azul.calm(T(117.6), dur=12)
            cam.shot(f0, f1, (PAT[0] - 3.0, PAT[1] + 1.6, 1.9), (PAT[0] - 0.6, PAT[1] + 7.0, 2.6), (PAT[0] - 2.4, PAT[1] + 2.6, 2.0), None, lens0=28)
        elif name == "azul_cae":
            azul.place(f0, (PAT[0], PAT[1] + 12, 0), yaw=0.0, scale=6.5)
            leo.place(f0, (PAT[0] - 0.6, PAT[1] + 7.0, 0), yaw=0.2)
            leo.arms(T(120.6), "reach", dur=6)
            key(azul.root, "location", T(119.6), (PAT[0], PAT[1] + 12, 0), interp="BEZIER")
            key(azul.root, "location", T(120.2), (PAT[0], PAT[1] + 10, 9), interp="BEZIER")
            azul.shrink(T(119.6), 0.05, dur=16)
            key(azul.root, "location", T(121.8), (PAT[0] - 0.6, PAT[1] + 6.2, 1.62), interp="CONSTANT")
            M.puff("puf_azul", T(120.2), (PAT[0], PAT[1] + 10, 9), size=2.5, n=16, color="#cfe7ff", seed=5)
            cam.shot(f0, f1, (PAT[0] - 1.6, PAT[1] + 1.5, 1.8), (PAT[0] - 0.3, PAT[1] + 9, 5.0), (PAT[0] - 1.3, PAT[1] + 3.2, 1.8), (PAT[0] - 0.6, PAT[1] + 6.4, 1.8), lens0=24)
        elif name == "timbre":
            board(f0, "00:00")
            for p in yard:
                p.face(f0, "happy")
            cam.shot(f0, f1, (PAT[0] + 8.5, PAT[1] + 22.5, 7.4), (PAT[0] + 8.5, PAT[1] + 28.6, 7.6), (PAT[0] + 8.5, PAT[1] + 23.5, 7.4), None, lens0=35)
            cam.shake(f0, f0 + 20, 0.03)
        elif name == "patio_dragones":
            for i, d in enumerate(minis):
                a = i / len(minis) * 2 * math.pi
                d.place(f0, (PAT[0] + 4 * math.cos(a), PAT[1] - 2 + 3 * math.sin(a), 0), yaw=rr.uniform(-1, 1), scale=1.4)
                d.shrink(f0 + 15 + i * 12, 0.15)
            for p in yard:
                p.face(f0, "laugh")
                postura(p, f0 + 5, "alegre", dur=8)
            martin.place(f0, (PAT[0] - 1.0, PAT[1] - 4.0, 0), yaw=0.3)
            leo.place(f0, (PAT[0] + 0.4, PAT[1] - 4.2, 0), yaw=-0.3)
            martin.face(f0, "laugh")
            leo.face(f0, "laugh")
            cam.shot(f0, f1, (PAT[0] - 3.5, PAT[1] - 10.5, 2.0), (PAT[0], PAT[1] - 2.5, 1.7), (PAT[0] + 3.5, PAT[1] - 10.5, 2.0), None, lens0=24)
        elif name == "casa_noche":
            night(f0)
            mama.place(f0, (CAS[0] + 1.3, CAS[1] + 1.7, 0), yaw=-0.9)
            martin.place(f0, (CAS[0] - 1.0, CAS[1] - 0.3, 0), yaw=math.pi - 0.6)
            chispa.place(f0, (CAS[0] - 0.3, CAS[1] + 0.4, 0.84), yaw=0.6, scale=0.07)
            cam.shot(f0, f1, (CAS[0] + 1.6, CAS[1] - 3.0, 2.0), (CAS[0], CAS[1] + 0.6, 1.4), (CAS[0] + 1.3, CAS[1] - 2.6, 2.0), None, lens0=26)
        elif name == "mama_consejo":
            night(f0)
            mama.place(f0, (CAS[0] + 1.3, CAS[1] + 1.7, 0), yaw=-0.9)
            mama.face(f0, "smile")
            cam.shot(f0, f1, (CAS[0] + 0.3, CAS[1] - 0.2, 2.05), (CAS[0] + 1.3, CAS[1] + 1.7, 2.05), None, None, lens0=40)
        elif name == "martin_pregunta":
            night(f0)
            martin.place(f0, (CAS[0] - 1.0, CAS[1] - 0.3, 0), yaw=math.pi - 0.6)
            martin.face(f0, "sheepish")
            postura(martin, f0, "pensativo", dur=8)
            cam.shot(f0, f1, (CAS[0] + 0.4, CAS[1] + 0.9, 2.05), (CAS[0] - 1.0, CAS[1] - 0.3, 2.0), None, None, lens0=40)
        elif name == "mama_nunca":
            night(f0)
            mama.place(f0, (CAS[0] + 1.3, CAS[1] + 1.7, 0), yaw=-0.9)
            mama.face(T(139.3), "laugh")
            mama.face(T(140.9), "sheepish")
            postura(mama, T(140.9), "sorpresa", dur=5)
            cam.shot(f0, f1, (CAS[0] + 0.4, CAS[1] - 0.4, 2.05), (CAS[0] + 1.3, CAS[1] + 1.7, 2.05), (CAS[0] + 0.6, CAS[1] + 0.1, 2.05), None, lens0=40)
        elif name == "bolso_final":
            night(f0)
            rebote(bolso_mesa, T(143.8), amp=0.18, dur=10)
            M.puff("puf_bolso", T(143.9), (CAS[0] + 0.5, CAS[1] + 0.62, 1.2), size=0.25, n=8, color="#ffb3c7", seed=9)
            cam.shot(f0, f1, (CAS[0] + 0.5, CAS[1] - 0.9, 1.3), (CAS[0] + 0.5, CAS[1] + 0.75, 1.05), (CAS[0] + 0.5, CAS[1] - 0.25, 1.15), None, lens0=40)

    # ---------------- vida, gestos y boca
    for a in cast:
        vida(a, 0.8, f_end=END)
    for c in clase + yard:
        vida(c, 0.5)
    for d in dragons:
        d.vida(1.0)
        d.blinks(1, END, seed=hash(d.name) % 100)
    spk_av = {"leo": leo, "senora": senora, "mama": mama}
    for lid, (a0, a1) in lines.items():
        if lid[0] == "l":
            av = leo
        elif lid[0] == "s":
            av = senora
        elif lid[0] == "m":
            av = mama
        elif lid in MARTIN_DICE:
            av = martin
        else:
            continue
        av.talk(a0, a1)
        gestos(av, [(a0, a1)], energy=0.9)

    for idb in (scene(), scene().world.node_tree):  # cambios de luz: cortes secos
        for fc in __import__("isla_lib")._fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    with open(os.path.join(HERE, "board_frames.txt"), "w") as fh:
        fh.write(",".join(str((f0 + f1) // 2) for f0, f1 in fr.values()))
    RB.bake_all(END)
    return END
