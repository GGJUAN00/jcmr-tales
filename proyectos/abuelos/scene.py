"""En este mundo, los abuelos son los más rápidos — escena.
Sets: pista de la Gran Carrera (0,0) · calle donde JC entrena (200,0)"""
import json, math, os, random
import bpy
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_feria as FE
import isla_sombra as S
import isla_risa as RI
import isla_abuelos as AB
import isla_roblox as RB
from isla_vida import vida, gestos, postura, camara_viva, mecer, flotar, titilar, polvo, rebote

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
PISTA, CALLE = (0, 0, 0), (200, 0, 0)
SHOTS = [
    (0.0, 0.9, "hook_rosa"), (0.9, 1.8, "hook_jc"), (1.8, 3.5, "hook_abuelos"), (3.5, 6.4, "jc_doce"), (6.4, 8.9, "bebes"),
    (8.9, 11.7, "relampagos"), (11.7, 14.3, "rosa_intro"), (14.3, 16.9, "rosa_trofeos"), (16.9, 19.4, "rosa_pequeno"),
    (19.4, 22.4, "pesas"), (22.4, 23.7, "no_sirvio"), (23.7, 26.4, "baston"), (26.4, 30.4, "clima"), (30.4, 33.2, "vale_burla"),
    (33.2, 36.4, "cartel"), (36.4, 37.9, "locutor"), (37.9, 40.2, "salida"), (40.2, 41.8, "rosa_sale"), (41.8, 44.8, "vuelta"),
    (44.8, 47.8, "entendi"), (47.8, 50.9, "mas_lento"), (50.9, 52.7, "camina"), (52.7, 53.7, "cordones"), (53.7, 55.0, "tia"),
    (55.0, 57.7, "reloj_259"), (57.7, 59.2, "reloj_300"), (59.2, 60.8, "locutor_conf"), (60.8, 62.9, "dormidos"),
    (62.9, 64.9, "medio_paso"), (64.9, 67.8, "meta"), (67.8, 69.9, "empate"), (69.9, 71.9, "medalla"), (71.9, 74.9, "rosa_despierta"),
    (74.9, 76.7, "guino"), (76.7, 78.0, "sabia"), (78.0, 80.0, "siestas"), (80.0, 83.5, "bebe_final"),
]
YAW_X = math.pi / 2
YAW_MX = -math.pi / 2
YAW_Y = math.pi
SAL = -14.4   # línea de salida (los corredores miran a +Y)
META = 18.0
TIA = (6.2, -1.0, 1.0)


def yaw_to(p, q):
    return math.atan2(q[0] - p[0], -(q[1] - p[1]))


def build(talk):
    reset()
    END = F(SHOTS[-1][1])
    sky = LK.Sky(zenith="#3a8fe8", horizon="#d4f1ff")
    LK.post()
    cam = Cam(lens=30)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 3.5
    camara_viva(cam)
    sky.sun.data.energy = 4.4
    sky.sun.rotation_euler = tuple(math.radians(v) for v in (42, 10, 35))
    T = F

    # ---------------- escenarios
    pz = AB.pista("pista", PISTA)
    torre, horas = AB.torre_reloj("torre", (-6.5, 24.0, 0), ["2:57", "2:59", "3:00"])
    cartel = AB.cartel_siesta("cartel_siesta", (-5.6, -8.0, 0), yaw=0.35)
    FE.calle_poderes("calle", CALLE)
    polvo("polvo_pista", (0, 0, 2.0), size=(14, 30, 4), n=50, color=(1.0, 0.95, 0.8))
    S.mostrar(horas, 1, "2:57")
    S.mostrar(horas, T(55.0), "2:59")
    S.mostrar(horas, T(58.0), "3:00")
    cinta = pz["cinta"]
    key(cinta, "scale", 1, (1, 1, 1), interp="CONSTANT")
    key(cinta, "scale", T(68.9), (1, 1, 1))
    key(cinta, "scale", T(69.05), (0.0, 1, 1), interp="CONSTANT")

    # ---------------- elenco
    jc = R2.make_jc(FAR)
    rosa = R2.make("rosa", FAR, scale=0.86, name="Rosa")
    vale = R2.make("vale_pom", FAR, name="Vale")
    loc = R2.make("locutor", FAR, name="Locutor")
    bebes = [R2.make("bebe", FAR, scale=0.45, name=f"Bebe{i}") for i in range(2)]
    bebe = bebes[0]
    abuelos = [AB.make_abuelo(i, FAR) for i in range(7)]
    gente = [R2.make_extra(i, FAR) for i in range(8)]
    tia = R2.make_extra(30, FAR)
    disfraz = AB.disfraz_abuelo(jc)
    AB.mostrar_objs(disfraz, 1, False)
    AB.mostrar_objs(disfraz, T(23.7), True)
    AB.mostrar_objs(disfraz, T(33.2), False)
    pesa = AB.pesa("pesa", (0, -0.15, 3.25), jc.root)
    key(pesa, "scale", 1, (0, 0, 0), interp="CONSTANT")
    key(pesa, "scale", T(19.4), (1, 1, 1), interp="CONSTANT")
    key(pesa, "scale", T(23.7), (0, 0, 0), interp="CONSTANT")
    key(pesa, "location", T(19.4), (0, -0.15, 3.25), interp="CONSTANT")
    key(pesa, "location", T(22.5), (0, -0.15, 3.25))
    key(pesa, "location", T(22.75), (0, -0.55, 0.22), interp="CONSTANT")
    med_rosa = [AB.medalla(f"med_rosa{k}", rosa.torso, (0.0, -0.24 - k * 0.02, 0.1 - k * 0.12)) for k in range(3)]
    for m_ in med_rosa:
        key(m_, "scale", T(11.7), (1, 1, 1), interp="CONSTANT")
        key(m_, "scale", T(19.4), (0, 0, 0), interp="CONSTANT")
    med_jc = AB.medalla("med_jc", jc.torso)
    med_bebe = AB.medalla("med_bebe", bebe.torso)
    for m_ in (med_jc, med_bebe):
        key(m_, "scale", T(70.5), (0, 0, 0))
        key(m_, "scale", T(70.8), (1.2, 1.2, 1.2))
        key(m_, "scale", T(71.0), (1, 1, 1))
    est_rosa = AB.estela("estela_rosa", rosa, 1, END)
    for o in est_rosa:  # solo cuando corre como rayo
        key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
    RAYO = [(0.0, 0.9), (8.9, 11.0), (40.2, 41.8), (41.8, 44.8), (47.8, 50.9)]
    for a0, a1 in RAYO:
        for o in est_rosa:
            key(o, "scale", T(a0), (1, 1, 1), interp="CONSTANT")
            key(o, "scale", T(a1), (0, 0, 0), interp="CONSTANT")
    est_ab = [AB.estela(f"estela_ab{i}", abuelos[i], 1, END, color=("#ffd23f", "#4fd1ff", "#7CFF4F")[i % 3], n=4) for i in range(4)]
    for lst in est_ab:
        for o in lst:
            key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
        for a0, a1 in [(1.8, 3.5), (8.9, 11.7), (47.8, 50.9), (55.0, 57.7)]:
            for o in lst:
                key(o, "scale", T(a0), (1, 1, 1), interp="CONSTANT")
                key(o, "scale", T(a1), (0, 0, 0), interp="CONSTANT")
    Z = [AB.zzz(f"zzz{i}", a.head, T(61.0) + i * 3, T(83.5)) for i, a in enumerate([rosa] + abuelos[:4])]
    zjc = AB.zzz("zzz_jc", jc.head, T(78.3), T(80.0))

    todos = (jc, rosa, vale, loc, tia) + tuple(bebes) + tuple(abuelos) + tuple(gente)
    BASE = {a: tuple(a.root.scale) for a in todos}

    def park(f):
        for a in todos:
            a.place(f, FAR)

    def rest(f):
        for a in todos:
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=1, interp="CONSTANT")
            key(a.root, "scale", f, BASE[a], interp="CONSTANT")
            a.arms(f, "rest", dur=0)
            postura(a, f - 1, "neutral", dur=1)

    def gradas(f, f1, cheer=True, faces=("happy", "laugh", "wow")):
        for k, g_ in enumerate(gente):
            x = 5.3 + (k % 4) * 1.0
            y = -4.0 + (k // 4) * 3.5 + (k % 2) * 1.1
            g_.place(f, (x, y, 0.5 * (k % 4 + 1)), yaw=YAW_MX + random.Random(k).uniform(-0.3, 0.3))
            g_.face(f, faces[k % len(faces)])
            if cheer:
                g_.cheer(f + k, f1)

    def gatear(b, f0, f1, p0, p1, yaw):
        """El bebé gatea despacito (cuerpo inclinado hacia delante)."""
        s = BASE[b][0]
        key(b.root, "location", f0, (p0[0], p0[1], 0.32 * s / 0.45), interp="LINEAR")
        key(b.root, "location", f1 - 1, (p1[0], p1[1], 0.32 * s / 0.45), interp="CONSTANT")
        key(b.root, "rotation_euler", f0, yaw, index=2, interp="CONSTANT")
        f, k = f0, 0
        while f < f1:
            key(b.root, "rotation_euler", f, 1.2 + (0.06 if k % 2 else -0.04), index=0)
            for i, sh in enumerate(b.shoulders):
                key(sh, "rotation_euler", f, (-1.2 + (0.35 if (k + i) % 2 else -0.35), 0, 0))
            for i, hp in enumerate(b.hips):
                key(hp, "rotation_euler", f, (1.3 + (0.3 if (k + i) % 2 else -0.3), 0, 0))
            f += 10
            k += 1
        b.face(f0, "happy")

    def dormido(a, f, lean=0.12, pierna=0):
        a.face(f, "sleep")
        key(a.root, "rotation_euler", f, lean, index=0, interp="CONSTANT")
        key(a.hips[pierna], "rotation_euler", f, (-0.7, 0, 0), interp="CONSTANT")
        key(a.hips[1 - pierna], "rotation_euler", f, (0.35, 0, 0), interp="CONSTANT")
        L_, R_ = a.shoulders
        key(L_, "rotation_euler", f, (0.6, 0, 0), interp="CONSTANT")
        key(R_, "rotation_euler", f, (-0.6, 0, 0), interp="CONSTANT")

    fr = {name: (F(t0), F(t1)) for t0, t1, name in SHOTS}
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    lines = {l["id"]: (l["f0"] + 1, l["f1"] + 1) for l in tl["lines"]}

    rest(1)
    for name, (f0, f1) in fr.items():
        park(f0)
        rest(f0)

        if name == "hook_rosa":  # fotograma 0: Doña Rosa viene como un rayo hacia la cámara
            rosa.move(f0, f1, (0.3, 3.0, 0), (0.4, -4.2, 0), gait="run")
            rosa.face(1, "grin")
            rosa.face(f0, "grin")
            key(rosa.root, "rotation_euler", f0, 0.3, index=0, interp="CONSTANT")
            rosa.arms(f0, "reach", dur=2)
            cam.shot(f0, f1, (0.7, -7.6, 1.7), (0.3, 2.4, 1.8), (0.7, -7.9, 1.7), (0.4, -3.6, 1.8), lens0=42, lens1=30)
            cam.shake(f0, f1, 0.03)
        elif name == "hook_jc":
            jc.place(f0, (-0.8, SAL, 0), yaw=0.25)
            jc.face(f0, "sad")
            postura(jc, f0, "cansado", dur=6)
            key(jc.root, "rotation_euler", f0 + 2, 0.35, index=0)
            cam.shot(f0, f1, (-0.4, SAL - 2.4, 1.6), (-0.8, SAL, 1.6), (-0.45, SAL - 2.1, 1.6), None, lens0=36)
        elif name == "hook_abuelos":
            for k, a in enumerate(abuelos[:5]):
                x = -1.8 + k * 0.9
                a.move(f0 + k * 2, f1, (x, 12.0 - k, 0), (x, -14.0 - k, 0), gait="run")
                a.face(f0, "grin")
                key(a.root, "rotation_euler", f0, 0.25, index=0, interp="CONSTANT")
            cam.shot(f0, f1, (4.4, -3.0, 1.0), (0.0, 1.0, 1.6), (4.5, -3.6, 1.0), (0.0, -1.0, 1.5), lens0=22)
        elif name == "jc_doce":
            jc.place(f0, (-1.2, -11.0, 0), yaw=0.1)
            jc.face(f0, "determined")
            jc.face(T(5.1), "sad")
            abuelos[0].move(T(4.2), T(4.7), (0.8, -4.0, 0), (0.9, -20.0, 0), gait="run")
            jc.look(T(4.3), yaw=0.7, dur=4)
            jc.look(T(5.0), yaw=0.0, dur=6)
            cam.shake(T(4.4), T(4.7), 0.03)
            cam.shot(f0, f1, (-0.8, -13.6, 2.0), (-1.2, -11.0, 2.05), (-0.85, -13.2, 2.0), None, lens0=36)
        elif name == "bebes":
            for k, b in enumerate(bebes):
                gatear(b, f0, f1, (-8.0 + k * 1.3, -4.0 - k * 0.6, 0), (-8.0 + k * 1.3, -4.25 - k * 0.6, 0), 0.0)
            cam.shot(f0, f1, (-6.9, -7.4, 0.95), (-7.3, -4.3, 0.45), (-6.95, -7.0, 0.9), None, lens0=26)
        elif name == "relampagos":
            for k, a in enumerate(abuelos[:3]):
                a.move(f0 + k * 4, f0 + k * 4 + 12, (-1.2 + k * 1.2, 10.0, 0), (-1.2 + k * 1.2, -18.0, 0), gait="run")
            a = abuelos[3]  # se detiene, se acomoda los lentes y se va
            a.move(f0, T(9.7), (1.4, 14.0, 0), (1.4, -3.0, 0), gait="run")
            a.place(T(9.7), (1.4, -3.0, 0), yaw=0.0)
            a.face(T(9.7), "smile")
            a.arms(T(9.8), "point", dur=5)
            a.arms(T(10.8), "rest", dur=3)
            a.move(T(11.0), f1, (1.4, -3.0, 0), (1.6, -20.0, 0), gait="run")
            cam.shot(f0, f1, (1.8, -6.2, 1.9), (1.4, -3.0, 1.9), (1.85, -6.0, 1.9), None, lens0=30)
        elif name == "rosa_intro":
            rosa.place(f0, (6.0, -12.0, 1.0), yaw=-0.15)
            rosa.face(f0, "proud")
            rosa.arms(f0 + 6, "up", dur=8)
            cam.shot(f0, f1, (5.5, -15.2, 2.9), (6.0, -12.0, 2.55), (5.6, -14.6, 2.85), None, lens0=36)
        elif name == "rosa_trofeos":
            rosa.place(f0, (6.0, -12.0, 1.0), yaw=-0.1)
            rosa.face(f0, "happy")
            rosa.cheer(f0, f1)
            for k, g_ in enumerate(gente[:4]):
                g_.place(f0, ((2.4, 3.2, 8.8, 9.6)[k], -14.5 + (k % 2) * 0.8, 0), yaw=YAW_Y)
                g_.cheer(f0 + k, f1)
            cam.shot(f0, f1, (4.4, -18.0, 2.6), (6.0, -12.6, 1.8), (4.0, -19.2, 3.2), (6.0, -12.6, 1.9), lens0=26)
        elif name == "rosa_pequeno":
            jc.place(f0, (-0.4, SAL + 1.0, 0), yaw=-0.5)
            rosa.place(f0, (0.6, SAL + 1.2, 0), yaw=yaw_to((0.6, SAL + 1.2), (-0.4, SAL + 1.0)) + 0.4)
            rosa.face(f0, "smile")
            jc.face(f0, "sheepish")
            rosa.arms(T(18.0), "reach", dur=6)
            cam.shot(f0, f1, (0.3, SAL - 2.6, 1.9), (0.1, SAL + 1.1, 1.8), (0.3, SAL - 2.2, 1.9), None, lens0=30)
        # ============================== ENTRENAMIENTO (calle)
        elif name == "pesas":
            jc.place(f0, (194.4, 0.0, 0), yaw=YAW_X - 0.3)
            jc.face(f0, "determined")
            jc.arms(f0, "up", dur=4)
            jc.face(T(21.4), "worried")
            key(jc.root, "rotation_euler", f0, 0.0, index=1)
            for k in range(10):
                key(jc.root, "rotation_euler", T(20.6) + k * 3, 0.05 * (-1) ** k, index=1)
            cam.shot(f0, f1, (197.6, -1.0, 1.6), (194.4, 0.0, 2.3), (197.2, -0.9, 1.7), None, lens0=26)
        elif name == "no_sirvio":
            jc.place(f0, (194.4, 0.0, 0), yaw=YAW_X - 0.3)
            jc.arms(f0, "up", dur=0)
            jc.face(f0, "worried")
            jc.arms(T(22.55), "out", dur=3)
            jc.face(T(22.6), "wow")
            key(jc.root, "scale", T(22.6), (1, 1, 1))
            key(jc.root, "scale", T(22.75), (1.15, 1.15, 0.8))
            key(jc.root, "scale", T(23.05), (1, 1, 1))
            cam.shot(f0, f1, (197.2, -0.9, 1.7), (194.4, 0.0, 1.8), (197.0, -0.8, 1.7), None, lens0=26)
            cam.shake(T(22.7), T(22.95), 0.04)
        elif name == "baston":
            jc.move(f0, f1, (194.3, -7.0, 0), (194.3, -3.4, 0), gait="walk")
            jc.face(f0, "determined")
            postura(jc, f0, "cansado", dur=6)
            key(jc.root, "rotation_euler", f0 + 6, 0.3, index=0, interp="CONSTANT")
            cam.follow(f0, f1, jc.root, (2.8, -2.4, 1.6), look_offset=(0.0, 0.6, 1.6), step=6)
        elif name == "clima":
            jc.place(f0, (194.3, -2.4, 0), yaw=YAW_X - 0.6)
            jc.face(f0, "angry")
            jc.look(f0 + 4, pitch=0.45, dur=6)
            sh = jc.shoulders[1]
            for k in range(8):
                key(sh, "rotation_euler", f0 + 6 + k * 6, (-2.6 + (0.3 if k % 2 else -0.2), -0.2, 0))
            vale.move(T(29.4), f1, (195.5, 3.0, 0), (195.0, 0.2, 0), gait="walk")
            cam.shot(f0, f1, (196.2, -4.8, 0.9), (194.3, -2.4, 2.2), (196.4, -4.4, 1.0), None, lens0=24)
        elif name == "vale_burla":
            vale.place(f0, (195.4, -1.0, 0), yaw=yaw_to((195.4, -1.0), (194.3, -2.4)))
            vale.face(f0, "laugh")
            vale.arms(f0 + 2, "point", dur=5)
            key(vale.root, "rotation_euler", f0 + 8, 0.12, index=0)
            key(vale.root, "rotation_euler", f0 + 16, -0.05, index=0)
            key(vale.root, "rotation_euler", f0 + 24, 0.12, index=0)
            jc.place(f0, (194.3, -2.4, 0), yaw=YAW_X - 0.6)
            jc.face(f0, "sheepish")
            cam.shot(f0, f1, (196.8, -4.8, 2.0), (194.9, -1.7, 1.9), (196.6, -4.4, 2.0), None, lens0=28)
        # ============================== LA CARRERA
        elif name == "cartel":  # la pista
            cam.shot(f0, f1, (-6.8, -11.6, 2.3), (-5.6, -8.0, 2.35), (-6.4, -10.6, 2.35), (-5.6, -8.0, 2.4), lens0=30)
            for k, g_ in enumerate(gente[:3]):
                g_.move(f0, f1, (-3.0 + k * 0.8, -12.0, 0), (-3.0 + k * 0.8, -6.0, 0), gait="walk")
        elif name == "locutor":
            loc.place(f0, (-4.6, 0.0, 1.3), yaw=YAW_X - 0.4)
            loc.face(f0, "shout")
            loc.arms(f0, "reach", dur=4)
            cam.shot(f0, f1, (-1.8, -2.6, 2.4), (-4.6, 0.0, 3.0), (-2.1, -2.3, 2.5), None, lens0=30)
        elif name == "salida":
            run = [jc, rosa] + abuelos[:4] + [bebe]
            for k, a in enumerate(run):
                x = -2.0 + k * 0.62
                if a is bebe:
                    gatear(bebe, f0, f1, (x, SAL, 0), (x, SAL + 0.05, 0), YAW_Y)
                    continue
                a.place(f0, (x, SAL, 0), yaw=YAW_Y)
                a.face(f0, "determined")
                postura(a, f0 + 2, "decidido", dur=8)
            cam.shot(f0, f1, (0.4, SAL + 5.0, 1.4), (-0.2, SAL, 1.5), (0.4, SAL + 4.2, 1.45), None, lens0=24)
        elif name == "rosa_sale":
            rosa.move(f0, f0 + 8, (-1.4, SAL, 0), (-1.0, 30.0, 0), gait="run")
            jc.move(f0 + 4, f1, (-2.0, SAL, 0), (-2.0, SAL + 1.4, 0), gait="run")
            jc.face(f0, "wow")
            for k, a in enumerate(abuelos[:4]):
                a.move(f0 + k * 2, f0 + k * 2 + 10, (-0.8 + k * 0.6, SAL, 0), (-0.8 + k * 0.6, 30.0, 0), gait="run")
            cam.shot(f0, f1, (-2.6, SAL - 4.4, 1.9), (-1.2, SAL + 6.0, 1.4), (-2.6, SAL - 4.0, 1.9), None, lens0=24)
            cam.shake(f0, f0 + 10, 0.04)
        elif name == "vuelta":
            jc.move(f0, f1, (-1.8, SAL + 2.0, 0), (-1.8, SAL + 4.4, 0), gait="run")
            jc.face(f0, "determined")
            rosa.move(T(42.8), T(43.7), (0.4, SAL - 4.0, 0), (0.4, SAL + 14.0, 0), gait="run")
            rosa.face(T(42.8), "grin")
            jc.face(T(43.3), "wow")
            cam.shot(f0, f1, (3.0, SAL + 1.0, 1.4), (-1.8, SAL + 3.0, 1.7), (3.0, SAL + 2.6, 1.4), (-1.8, SAL + 4.4, 1.7), lens0=26)
        elif name == "entendi":
            jc.place(f0, (-1.8, SAL + 4.6, 0), yaw=YAW_Y - 0.2)
            jc.place(f0, (-1.8, SAL + 4.6, 0), yaw=0.2)
            jc.face(f0, "worried")
            jc.look(T(45.4), yaw=-0.4, pitch=0.3, dur=8)
            jc.face(T(46.4), "determined")
            jc.look(T(47.0), yaw=0.0, dur=6)
            cam.shot(f0, f1, (-1.5, SAL + 2.2, 2.0), (-1.8, SAL + 4.6, 2.05), (-1.6, SAL + 2.7, 2.0), None, lens0=40)
        elif name == "mas_lento":
            jc.move(f0, f1, (-1.8, SAL + 4.6, 0), (-1.8, SAL + 5.4, 0), gait="walk")
            jc.face(T(48.7), "grin")
            for k, a in enumerate(abuelos[:4]):
                a.move(f0 + k * 5, f0 + k * 5 + 10, (0.2 + k * 0.5, SAL - 8, 0), (0.2 + k * 0.5, SAL + 28, 0), gait="run")
            rosa.move(f0 + 30, f0 + 40, (-0.6, SAL - 8, 0), (-0.6, SAL + 28, 0), gait="run")
            cam.shot(f0, f1, (-4.6, SAL + 3.0, 1.8), (-1.8, SAL + 5.0, 1.8), (-3.4, SAL + 8.8, 1.8), (-1.8, SAL + 5.4, 1.8), lens0=26)
        elif name == "camina":
            jc.move(f0, f1, (-1.8, SAL + 5.4, 0), (-1.8, SAL + 6.2, 0), gait="walk")
            jc.face(f0, "proud")
            sh0, sh1 = jc.shoulders
            key(sh0, "rotation_euler", f0, (0.8, 0, 0))
            key(sh1, "rotation_euler", f0, (0.8, 0, 0))
            cam.shot(f0, f1, (-1.6, SAL + 9.2, 1.9), (-1.8, SAL + 5.8, 1.7), (-1.6, SAL + 9.0, 1.9), None, lens0=30)
        elif name == "cordones":
            jc.place(f0, (-1.8, SAL + 6.2, -0.55), yaw=0.3)
            jc.face(f0, "smile")
            key(jc.hips[0], "rotation_euler", f0, (-1.5, 0, 0), interp="CONSTANT")
            key(jc.hips[1], "rotation_euler", f0, (1.2, 0, 0), interp="CONSTANT")
            jc.arms(f0, "reach", dur=3)
            jc.look(f0, pitch=-0.5, dur=4)
            cam.shot(f0, f1, (-0.6, SAL + 3.2, 1.6), (-1.8, SAL + 6.2, 1.0), (-0.7, SAL + 3.5, 1.6), None, lens0=28)
        elif name == "tia":
            jc.place(f0, (-1.8, SAL + 6.4, 0), yaw=YAW_X - 0.9)
            jc.face(f0, "happy")
            jc.arms(f0 + 2, "point", dur=4)
            tia.place(f0, TIA, yaw=YAW_MX + 0.3)
            tia.face(f0, "happy")
            tia.arms(f0 + 6, "point", dur=4)
            gradas(f0, f1, cheer=False, faces=("neutral",))
            cam.shot(f0, f1, (-3.8, SAL + 4.0, 2.2), (2.0, SAL + 8.4, 1.7), (-3.6, SAL + 4.3, 2.2), None, lens0=24)
        elif name == "reloj_259":
            for k, a in enumerate(abuelos[:3]):
                a.move(f0 + k * 8, f0 + k * 8 + 22, (-1.0 + k, 8.0, 0), (-1.0 + k, 30.0, 0), gait="run")
                a.face(f0, "sleep")
            cam.shot(f0, f1, (-4.8, 14.6, 2.4), (-6.5, 22.75, 7.0), (-4.9, 15.4, 2.6), (-6.5, 22.75, 7.2), lens0=30)
        elif name == "reloj_300":
            cam.shot(f0, f1, (-6.2, 18.6, 6.8), (-6.5, 22.75, 7.4), (-6.25, 19.2, 6.9), None, lens0=34)
            cam.shake(T(57.8), T(58.0), 0.02)
        elif name == "locutor_conf":
            loc.place(f0, (-4.6, 0.0, 1.3), yaw=YAW_X - 0.4)
            loc.face(f0, "wow")
            loc.look(f0 + 6, yaw=-0.5, pitch=0.3, dur=8)
            cam.shot(f0, f1, (-2.4, -2.0, 2.6), (-4.6, 0.0, 3.0), (-2.6, -1.8, 2.6), None, lens0=32)
        elif name == "dormidos":
            pos = [(0.4, 2.0), (-0.9, 4.5), (1.2, 6.0), (-0.3, 8.4), (0.9, 10.5)]
            for k, a in enumerate([rosa] + abuelos[:4]):
                a.place(f0, (pos[k][0], pos[k][1], 0), yaw=YAW_Y + random.Random(k).uniform(-0.2, 0.2))
                dormido(a, f0, lean=0.18 if k % 2 else 0.08, pierna=k % 2)
            cam.shot(f0, f1, (3.6, -2.6, 2.6), (0.0, 5.0, 1.4), (3.2, -1.6, 2.4), None, lens0=24)
        elif name == "medio_paso":
            a = abuelos[0]
            a.place(f0, (-0.9, 4.5, 0), yaw=0.2)
            dormido(a, f0, lean=0.12, pierna=0)
            key(a.root, "rotation_euler", f0, 0.05, index=1)
            key(a.root, "rotation_euler", f0 + 20, -0.05, index=1)
            key(a.root, "rotation_euler", f0 + 40, 0.05, index=1)
            cam.shot(f0, f1, (-0.4, 1.9, 1.9), (-0.9, 4.5, 2.0), (-0.5, 2.3, 1.95), None, lens0=36)
        elif name == "meta":
            pos = [(0.4, 13.0), (-1.0, 14.6), (1.3, 15.6), (-0.3, 11.2), (0.9, 16.6)]
            for k, a in enumerate([rosa] + abuelos[:4]):
                a.place(f0, (pos[k][0], pos[k][1], 0), yaw=YAW_Y)
                dormido(a, f0, lean=0.15, pierna=k % 2)
            jc.move(f0, f1, (-1.4, 10.0, 0), (-1.4, 15.6, 0), gait="walk")
            jc.face(f0, "happy")
            gatear(bebe, f0, f1, (-0.6, 10.6, 0), (-0.6, 15.9, 0), YAW_Y)
            cam.shot(f0, f1, (-1.0, 19.6, 1.6), (-1.0, 12.0, 1.2), (-1.0, 19.0, 1.6), (-1.0, 15.0, 1.2), lens0=26)
        elif name == "empate":
            jc.move(f0, f1, (-1.4, 15.8, 0), (-1.4, 19.6, 0), gait="walk")
            jc.face(f0, "laugh")
            jc.arms(T(68.9), "up", dur=4)
            gatear(bebe, f0, f1, (-0.6, 16.0, 0), (-0.6, 19.6, 0), YAW_Y)
            gradas(f0, f1, cheer=True)
            cam.shot(f0, f1, (2.6, 20.6, 1.3), (-1.0, 18.0, 1.4), (2.4, 21.2, 1.3), None, lens0=24)
        elif name == "medalla":
            jc.place(f0, (-1.6, 20.2, 0), yaw=0.3)
            jc.face(f0, "laugh")
            jc.arms(f0, "up", dur=4)
            bebe.place(f0, (-0.5, 20.0, 0), yaw=0.0)
            bebe.face(f0, "happy")
            bebe.arms(f0, "up", dur=4)
            vale.place(f0, (0.9, 21.2, 0), yaw=-0.5)
            vale.face(f0, "laugh")
            vale.cheer(f0, f1)
            vale.jump(f0 + 4, 0.5, 12)
            cam.shot(f0, f1, (-0.6, 16.6, 1.6), (-0.6, 20.4, 1.6), (-0.6, 17.2, 1.6), None, lens0=26)
        elif name == "rosa_despierta":
            rosa.place(f0, (0.4, 13.0, 0), yaw=0.3)
            dormido(rosa, f0, lean=0.15, pierna=0)
            rosa.face(T(72.9), "wow")
            key(rosa.root, "rotation_euler", T(72.9), 0.15, index=0)
            key(rosa.root, "rotation_euler", T(73.3), 0.0, index=0)
            for hp in rosa.hips:
                key(hp, "rotation_euler", T(73.0), (0, 0, 0))
            rosa.turn(T(73.6), T(74.2), 0.6)
            rosa.face(T(74.2), "smile")
            cam.shot(f0, f1, (-1.4, 9.8, 1.6), (0.4, 13.0, 1.6), (-1.2, 10.4, 1.6), None, lens0=30)
        elif name == "guino":
            rosa.place(f0, (0.4, 13.0, 0), yaw=0.6)
            rosa.face(f0, "smile")
            rosa.face(T(75.45), "sleep")
            rosa.face(T(75.75), "grin")
            z = 2.0 * 0.86
            cam.shot(f0, f1, (2.0, 11.6, z + 0.05), (0.4, 13.0, z), (1.75, 11.85, z + 0.05), None, lens0=40)
        elif name == "sabia":
            jc.place(f0, (-1.6, 20.2, 0), yaw=-0.4)
            jc.face(f0, "smile")
            cam.shot(f0, f1, (-2.6, 17.9, 2.0), (-1.6, 20.2, 2.0), (-2.5, 18.2, 2.0), None, lens0=36)
        elif name == "siestas":
            jc.place(f0, (-6.5, 6.0, 0.35), yaw=YAW_X)
            key(jc.root, "rotation_euler", f0, -1.45, index=0, interp="CONSTANT")
            jc.face(f0, "sleep")
            for k, a in enumerate(abuelos[:3]):
                a.place(f0, (-8.0 - k * 1.3, 4.0 + k * 1.6, 0.35), yaw=YAW_X + k)
                key(a.root, "rotation_euler", f0, -1.45, index=0, interp="CONSTANT")
                a.face(f0, "sleep")
            cam.shot(f0, f1, (-6.2, 4.6, 3.8), (-6.6, 6.2, 0.3), (-6.25, 4.8, 3.6), None, lens0=30)
        elif name == "bebe_final":  # bucle: el bebé gatea hacia la cámara
            gatear(bebe, f0, f1, (0.0, -6.0, 0), (0.0, -6.5, 0), 0.0)
            bebe.face(f0, "grin")
            cam.shot(f0, f1, (0.0, -8.4, 0.55), (0.0, -6.2, 0.55), (0.0, -8.1, 0.55), None, lens0=30)

    # ---------------- vida, gestos y boca
    for a in (jc, rosa, vale, loc, tia):
        vida(a, 0.8, f_end=END)
    for ex in abuelos + gente + bebes:
        vida(ex, 0.6, f_end=END)
    who = {"r": (rosa, "smile"), "v": (vale, "happy"), "l": (loc, "happy")}
    for lid, (a0, a1) in lines.items():
        if lid[0] not in who:
            continue
        a, after = who[lid[0]]
        a.talk(a0, a1, expr_after=after)
        gestos(a, [(a0, a1)], energy=1.0)
    for a in todos:
        a.blinks(1, END)
    RB.bake_all(END)
    return END
