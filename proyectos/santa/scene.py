"""En este pueblo, Santa sale por sorteo — escena (de noche).
Sets: sala de la abuela (0,0) · plaza/calle nevada con tarima del sorteo y torre del reloj (200,0) · sala de Martín (800,0)
· tejado con chimenea (1000,0)"""
import json, math, os, random
import bpy
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_sombra as S
import isla_navidad as NV
import isla_santa as SA
import isla_abuelos as AB
import isla_risa as RI
import isla_roblox as RB
from isla_vida import vida, gestos, postura, camara_viva, mecer, polvo

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
PLAZA, SALA_M, TEJADO = (200, 0, 0), (800, 0, 0), (1000, 0, 0)
SHOTS = [
    (0.0, 1.4, "hook_papel"), (1.4, 3.4, "plaza"), (3.4, 5.5, "jc_toco"), (5.5, 9.2, "alcalde"), (9.2, 11.8, "multitud"),
    (11.8, 14.2, "botas1"), (14.2, 18.2, "traje"), (18.2, 20.6, "sin_renos"), (20.6, 23.8, "perro"), (23.8, 26.0, "chimenea"),
    (26.0, 27.9, "atorado"), (27.9, 31.3, "martin_crocs"), (31.3, 33.4, "trineo_calle"), (33.4, 35.5, "reloj_1158"),
    (35.5, 39.0, "casa_abuela"), (39.0, 42.7, "botas2"), (42.7, 47.1, "abuela_santa"), (47.1, 49.7, "papelitos"),
    (49.7, 52.4, "abuela_rie"), (52.4, 56.4, "truco"), (56.4, 61.2, "todos"), (61.2, 64.6, "reloj_1159"),
    (64.6, 68.6, "martin_sabia"), (68.6, 73.42, "loop"),
]
YX, YMX, YY = math.pi / 2, -math.pi / 2, math.pi
SOFA_Z = 0.645 - 0.84
TAR = (200.0, 12.0)          # tarima del sorteo (frente hacia -Y, arriba z 0.8)
TOMB = (201.6, 12.0, 0.8)    # tómbola sobre la tarima
TORRE = (200.0, 30.0, 0)


def yaw_to(p, q):
    return math.atan2(q[0] - p[0], -(q[1] - p[1]))


def build(talk):
    reset()
    END = F(SHOTS[-1][1])
    sky = LK.Sky(zenith="#0b1a3a", horizon="#34508a")
    LK.post(bloom=0.5)
    cam = Cam(lens=30)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 3.2
    camara_viva(cam)
    sky.sun.data.energy = 0.9
    sky.sun.data.color = (0.65, 0.75, 1.0)
    sky.sun.rotation_euler = tuple(math.radians(v) for v in (55, 10, 30))
    T = F

    # ---------------- escenarios
    sala = NV.sala_navidad("sala", (0, 0, 0), noche=True)
    NV.sala_navidad("salam", SALA_M, noche=True, wall="#d6e8ff")
    NV.calle_nevada("calle", PLAZA)
    SA.tarima_sorteo("tarima", (TAR[0], TAR[1], 0))
    tomb, tambor = SA.tombola("tombola", TOMB)
    for k in range(int(END / 6)):
        key(tambor, "rotation_euler", 1 + k * 6, (k * 0.5, 0, 0), interp="LINEAR")
    torre, horas = AB.torre_reloj("torre", TORRE, ["11:58", "11:59", "12:00"])
    S.mostrar(horas, 1, "11:58")
    S.mostrar(horas, T(61.2), "11:59")
    tej = SA.tejado("tejado", TEJADO)
    NV.copos("nieve_plaza", (200, 6, 0), (16, 26, 8), 1, END, n=180)
    NV.copos("nieve_tejado", (1000, 0, 4.5), (14, 14, 6), 1, END, n=120, seed=7)
    botas = SA.botas_rojas("botas_chimenea", (0.95, 2.95, 0), yaw=-0.3)
    # caja de papelitos (todos dicen JC) en la mesa de la abuela
    caja_p = empty("caja_papelitos", (-2.4, 1.15, 0.4))
    box("caja_p_fondo", (0.7, 0.5, 0.22), (0, 0, 0.11), LK.plastic("#c8202e", 0.5), caja_p, bevel=0.02)
    rr = random.Random(11)
    for k in range(14):
        p = SA.papelito(f"papelito{k}", (rr.uniform(-0.45, 0.45), rr.uniform(-0.35, 0.2), 0.24 + rr.uniform(0, 0.12)), caja_p, size=0.6)
        p.rotation_euler = (rr.uniform(-1.3, -0.9), rr.uniform(-0.3, 0.3), rr.uniform(-0.4, 0.4))
    papel = SA.papelito("papel_jc", FAR, size=1.0)
    foco = C.point_light("foco_jc", (200.3, 3.0, 5.0), 0.0, "#fff2c0", 0.6)
    try:
        foco.data.energy = 0.0
        foco.data.keyframe_insert("energy", frame=1)
        for a0, a1 in ((3.4, 11.8),):
            foco.data.energy = 0.0
            foco.data.keyframe_insert("energy", frame=T(a0) - 1)
            foco.data.energy = 900.0
            foco.data.keyframe_insert("energy", frame=T(a0) + 2)
            foco.data.keyframe_insert("energy", frame=T(a1) - 1)
            foco.data.energy = 0.0
            foco.data.keyframe_insert("energy", frame=T(a1))
    except Exception:
        pass

    # ---------------- elenco
    R2.OUTFITS["abuela_botas"] = dict(R2.OUTFITS["abuela"], shoe="#c8202e", sole="#f7f7f2")
    jc = R2.make_jc(FAR)
    abuela = R2.make("abuela_botas", FAR, scale=0.95, name="Abuela")
    martin = R2.make("martin", FAR, name="Martin")
    alcalde = R2.make("efrain", FAR, name="Efrain")
    gente = [R2.make_extra(i + 40, FAR) for i in range(9)]
    perro = S.perro("perro", FAR, color="#c98b5a")
    SA.cuernos_carton(perro)
    trineo = SA.trineo("trineo", FAR)
    traje = SA.traje_gigante(jc)
    for o in traje:
        key(o, "scale", T(14.2), (1, 1, 1), interp="CONSTANT")
        key(o, "scale", T(68.6), (0, 0, 0), interp="CONSTANT")
    traje_ab = SA.traje_abuela(abuela)
    for o in traje_ab:
        key(o, "scale", T(42.7), (1, 1, 1), interp="CONSTANT")
        key(o, "scale", T(68.6), (0, 0, 0), interp="CONSTANT")
    papel_mano = SA.papelito("papel_mano", (0, -0.2, -0.75), alcalde.shoulders[1], size=0.7)
    key(papel_mano, "scale", 1, (0, 0, 0), interp="CONSTANT")
    for a0, a1 in ((5.5, 9.2), (68.6, 73.42)):
        key(papel_mano, "scale", T(a0), (1, 1, 1), interp="CONSTANT")
        key(papel_mano, "scale", T(a1), (0, 0, 0), interp="CONSTANT")
    taza = cyl("taza_abuela", 0.08, 0.16, (0, -0.15, -0.78), LK.plastic("#ffffff", 0.3), abuela.shoulders[1], verts=14)
    key(taza, "scale", 1, (0, 0, 0), interp="CONSTANT")
    key(taza, "scale", T(42.7), (1, 1, 1), interp="CONSTANT")
    key(taza, "scale", T(52.4), (0, 0, 0), interp="CONSTANT")
    RI.confeti("confeti_1159", (200.0, 22.0, 3.0), T(62.0), n=90)
    import isla_mascota as M
    M.puff("hollin", T(36.6), (0.0, 3.2, 0.6), size=0.8, n=12, color="#4a4a52")
    M.puff("hollin2", T(26.1), (1000.8, 1.2, 6.8), size=0.6, n=8, color="#4a4a52")

    avs = (jc, abuela, martin, alcalde) + tuple(gente)
    BASE = {a: tuple(a.root.scale) for a in avs}

    def park(f):
        for a in avs:
            a.place(f, FAR)
        key(perro.root, "location", f, FAR, interp="CONSTANT")
        key(trineo, "location", f, FAR, interp="CONSTANT")
        key(papel, "location", f, FAR, interp="CONSTANT")

    def rest(f):
        for a in avs:
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=1, interp="CONSTANT")
            key(a.root, "scale", f, BASE[a], interp="CONSTANT")
            a.arms(f, "rest", dur=0)
            postura(a, f - 1, "neutral", dur=1)
        for lg in perro.legs:
            key(lg, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
        key(perro.head, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
        SA.gorro_tapa(jc, f, tapa=False)

    def sentar(a, f, loc, yaw):
        a.place(f, loc, yaw=yaw)
        for hp in a.hips:
            key(hp, "rotation_euler", f, (-1.5, 0, 0), interp="CONSTANT")

    def publico(f, f1, faces=("happy", "wow", "laugh"), mirar=None, aplaudir=False):
        for k, g_ in enumerate(gente):
            x = 197.6 + (k % 5) * 1.15 + random.Random(k).uniform(-0.2, 0.2)
            y = 4.2 + (k // 5) * 1.6 + random.Random(k + 3).uniform(-0.3, 0.3)
            tgt = mirar or TAR
            g_.place(f, (x, y, 0), yaw=yaw_to((x, y), tgt))
            g_.face(f, faces[k % len(faces)])
            if aplaudir:
                g_.cheer(f + k, f1)

    def convoy(f0, f1, p0, p1):
        """Perro-reno tirando del trineo con JC sentado."""
        yaw = math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
        fx, fy = math.sin(yaw), -math.cos(yaw)
        key(trineo, "rotation_euler", f0, (0, 0, yaw), interp="CONSTANT")
        key(trineo, "location", f0, p0, interp="LINEAR")
        key(trineo, "location", f1 - 1, p1, interp="CONSTANT")
        d0 = (p0[0] + fx * 3.0, p0[1] + fy * 3.0, 0)
        d1 = (p1[0] + fx * 3.0, p1[1] + fy * 3.0, 0)
        key(perro.root, "rotation_euler", f0, (0, 0, yaw), interp="CONSTANT")
        key(perro.root, "location", f0, d0, interp="LINEAR")
        key(perro.root, "location", f1 - 1, d1, interp="CONSTANT")
        perro.trot(f0, f1, speed=3)
        j0 = (p0[0] - fx * 0.1, p0[1] - fy * 0.1, 0.25)
        j1 = (p1[0] - fx * 0.1, p1[1] - fy * 0.1, 0.25)
        jc.place(f0, j0, yaw=yaw)
        key(jc.root, "location", f0, j0, interp="LINEAR")
        key(jc.root, "location", f1 - 1, j1, interp="CONSTANT")
        for hp in jc.hips:
            key(hp, "rotation_euler", f0, (-1.5, 0, 0), interp="CONSTANT")

    fr = {name: (F(t0), F(t1)) for t0, t1, name in SHOTS}
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    lines = {l["id"]: (l["f0"] + 1, l["f1"] + 1) for l in tl["lines"]}

    rest(1)
    for name, (f0, f1) in fr.items():
        park(f0)
        rest(f0)

        if name in ("hook_papel", "loop"):  # el papelito con "JC" sale volando de la tómbola hacia la cámara
            p0 = (TOMB[0], TOMB[1] - 0.2, 2.3)
            p1 = (200.7, 3.2, 3.05)
            key(papel, "location", f0, p0)
            key(papel, "location", f1 - 2, p1)
            key(papel, "rotation_euler", f0, (0, 0, 4.0))
            key(papel, "rotation_euler", f1 - 2, (0, 0, 0))
            key(papel, "scale", f0, (1.0, 1.0, 1.0))
            key(papel, "scale", f1 - 2, (1.1, 1.1, 1.1))
            alcalde.place(f0, (TAR[0] + 0.3, TAR[1] - 0.3, 0.8), yaw=-0.2)
            alcalde.face(f0, "wow")
            alcalde.arms(f0, "up", dur=3)
            publico(f0, f1, faces=("wow",))
            if name == "loop":
                alcalde.face(f0, "laugh")
            cam.shot(f0, f1, (200.75, 1.9, 3.3), (TOMB[0] - 0.4, TOMB[1], 2.2), (200.72, 2.0, 3.25), (200.7, 3.2, 3.05), lens0=28, lens1=30)
        elif name == "plaza":
            publico(f0, f1, faces=("happy", "wow", "neutral"))
            alcalde.place(f0, (TAR[0] + 0.3, TAR[1] - 0.3, 0.8), yaw=-0.2)
            alcalde.face(f0, "happy")
            alcalde.arms(f0, "out", dur=5)
            jc.place(f0, (200.3, 6.0, 0), yaw=YY)
            abuela.place(f0, (198.6, 6.6, 0), yaw=YY + 0.2)
            cam.shot(f0, f1, (203.6, 0.6, 3.6), (200.0, 9.0, 1.6), (203.0, 1.6, 3.2), (200.0, 9.5, 1.6), lens0=22)
        elif name == "jc_toco":
            publico(f0, f1, faces=("wow",), mirar=(200.3, 2.6))
            jc.place(f0, (200.3, 2.6, 0), yaw=-0.1)
            jc.face(f0, "wow")
            jc.arms(f0 + 6, "out", dur=4)
            key(jc.root, "rotation_euler", f0 + 6, 0.0, index=0)
            key(jc.root, "rotation_euler", f0 + 12, -0.12, index=0)
            cam.shot(f0, f1, (200.45, 0.0, 2.0), (200.3, 2.6, 1.95), (200.42, 0.3, 2.0), None, lens0=36)
        elif name == "alcalde":
            alcalde.place(f0, (TAR[0] + 0.3, TAR[1] - 0.3, 0.8), yaw=-0.15)
            alcalde.face(f0, "happy")
            alcalde.arms(f0, "reach", dur=3)
            z = 0.8 + 2.0
            cam.shot(f0, f1, (TAR[0] - 0.2, TAR[1] - 3.4, z - 0.4), (TAR[0] + 0.3, TAR[1] - 0.3, z - 0.2), (TAR[0] - 0.1, TAR[1] - 2.9, z - 0.35), None, lens0=32)
        elif name == "multitud":
            publico(f0, f1, faces=("laugh", "happy"), mirar=(200.3, 2.6), aplaudir=True)
            jc.place(f0, (200.3, 2.6, 0), yaw=-0.1)
            jc.face(f0, "sheepish")
            jc.look(f0 + 10, yaw=0.5, dur=8)
            jc.look(f0 + 40, yaw=-0.4, dur=8)
            cam.shot(f0, f1, (200.9, -1.6, 2.6), (200.3, 4.2, 1.6), (200.8, -1.1, 2.5), None, lens0=24)
        elif name == "botas1":  # PISTA 1: las botas rojas de la abuela… y su guiño
            abuela.place(f0, (198.6, 6.6, 0), yaw=-0.3)
            abuela.face(f0, "smile")
            abuela.cheer(f0, f1)
            abuela.face(T(13.4), "sleep")
            abuela.face(T(13.65), "grin")
            z = 2.0 * 0.95
            cam.shot(f0, f1, (199.0, 4.4, 0.45), (198.6, 6.6, 0.3), (199.0, 4.2, 1.5), (198.6, 6.6, z - 0.2), lens0=28)
        elif name == "traje":
            jc.place(f0, (200.5, 2.0, 0), yaw=-0.15)
            jc.face(f0, "worried")
            jc.arms(f0, "out", dur=4)
            SA.gorro_tapa(jc, T(15.8), tapa=False)
            SA.gorro_tapa(jc, T(16.1), tapa=True)
            jc.face(T(16.1), "sheepish")
            cam.shot(f0, f1, (200.9, -1.4, 1.9), (200.5, 2.0, 1.7), (200.8, -0.9, 1.9), None, lens0=30)
        elif name == "sin_renos":
            key(trineo, "location", f0, (200.0, 3.0, 0), interp="CONSTANT")
            key(trineo, "rotation_euler", f0, (0, 0, 0.0), interp="CONSTANT")
            jc.place(f0, (201.4, 3.6, 0), yaw=YMX + 0.4)
            jc.face(f0, "worried")
            jc.look(f0 + 10, yaw=0.5, dur=8)
            cam.shot(f0, f1, (198.6, -1.6, 1.4), (200.2, 2.0, 0.6), (198.9, -1.2, 1.35), None, lens0=26)
        elif name == "perro":
            key(trineo, "location", f0, (200.0, 3.0, 0), interp="CONSTANT")
            key(perro.root, "location", f0, (203.5, 0.6, 0), interp="LINEAR")
            key(perro.root, "rotation_euler", f0, (0, 0, YMX), interp="CONSTANT")
            key(perro.root, "location", f0 + 40, (200.0, 0.4, 0), interp="CONSTANT")
            key(perro.root, "rotation_euler", f0 + 40, (0, 0, 0.0), interp="CONSTANT")
            perro.trot(f0, f0 + 40, speed=3)
            key(perro.head, "rotation_euler", f0 + 50, (0, 0.3, 0))
            key(perro.head, "rotation_euler", f0 + 70, (0, -0.3, 0))
            jc.place(f0, (201.4, 3.6, 0), yaw=YMX + 0.4)
            jc.face(f0, "worried")
            jc.face(T(22.4), "sheepish")
            cam.shot(f0, f1, (201.4, -2.2, 1.0), (201.0, 0.6, 0.7), (200.9, -2.0, 0.9), (200.2, 0.6, 0.7), lens0=28)
        elif name == "chimenea":
            cx, cy, cz = tej["chimenea"]
            jc.move(f0, T(25.0), (cx, cy - 2.6, 5.0), (cx, cy - 0.9, 5.0), gait="walk")
            jc.face(f0, "determined")
            key(jc.root, "location", T(25.0), (cx, cy - 0.9, 5.0))
            key(jc.root, "location", T(25.5), (cx, cy - 0.2, 7.2))
            key(jc.root, "location", T(25.95), (cx, cy, 6.2))
            jc.arms(T(25.0), "up", dur=3)
            cam.shot(f0, f1, (cx + 3.4, cy - 4.4, 6.4), (cx, cy - 0.8, 6.0), (cx + 3.0, cy - 4.0, 6.6), (cx, cy, 6.4), lens0=26)
        elif name == "atorado":  # solo se ven las piernas con Crocs pataleando fuera de la chimenea
            cx, cy, cz = tej["chimenea"]
            jc.place(f0, (cx, cy, cz + 1.55 + 0.84 + 0.25), yaw=0.0)
            key(jc.root, "rotation_euler", f0, math.pi, index=0, interp="CONSTANT")
            for k in range(0, f1 - f0, 4):
                key(jc.hips[0], "rotation_euler", f0 + k, ((0.5 if k % 8 else -0.5), 0, 0))
                key(jc.hips[1], "rotation_euler", f0 + k, ((-0.5 if k % 8 else 0.5), 0, 0))
            cam.shot(f0, f1, (cx + 1.6, cy - 3.4, 7.2), (cx, cy, 7.4), (cx + 1.4, cy - 3.0, 7.3), None, lens0=30)
            cam.shake(f0, f1, 0.015)
        elif name == "martin_crocs":  # desde dentro de la casa de Martín: las Crocs cuelgan en la chimenea
            mx, my = SALA_M[0], SALA_M[1]
            jc.place(f0, (mx, my + 3.2, 0.12), yaw=0.0)
            for o in [jc.torso, jc.neck] + list(jc.shoulders) + list(traje):  # solo asoman las piernas
                key(o, "scale", f0, (0, 0, 0), interp="CONSTANT")
                key(o, "scale", f1, (1, 1, 1), interp="CONSTANT")
            for k in range(0, f1 - f0, 5):
                key(jc.hips[0], "rotation_euler", f0 + k, ((0.4 if k % 10 else -0.3), 0, 0))
                key(jc.hips[1], "rotation_euler", f0 + k, ((-0.3 if k % 10 else 0.4), 0, 0))
            martin.place(f0, (mx - 1.3, my + 1.9, 0), yaw=yaw_to((mx - 1.3, my + 1.9), (mx, my + 3.6)))
            martin.face(f0, "wow")
            martin.arms(f0 + 20, "point", dur=4)
            cam.shot(f0, f1, (mx + 1.2, my - 1.6, 1.6), (mx - 0.7, my + 2.9, 1.0), (mx + 1.0, my - 1.2, 1.55), None, lens0=26)
        elif name == "trineo_calle":
            convoy(f0, f1, (200.0, 14.0, 0), (200.0, -2.0, 0))
            jc.face(f0, "shout")
            jc.arms(f0, "up", dur=3)
            cam.shot(f0, f1, (201.6, -6.0, 1.2), (200.0, 4.0, 1.0), (201.4, -6.6, 1.1), (200.0, 0.0, 0.9), lens0=28)
            cam.shake(f0, f1, 0.02)
        elif name == "reloj_1158":
            convoy(f0, f1, (200.0, 26.0, 0), (200.0, 20.0, 0))
            jc.face(f0, "worried")
            cam.shot(f0, f1, (201.2, 16.0, 2.2), (200.0, 28.75, 6.4), (201.0, 16.8, 2.6), (200.0, 28.75, 7.2), lens0=28)
        elif name == "casa_abuela":  # cae por la chimenea de la abuela, entre hollín
            jc.place(f0, (0.0, 3.75, 1.4), yaw=0.0)
            key(jc.root, "location", T(36.4), (0.0, 3.75, 1.4))
            key(jc.root, "location", T(36.6), (0.0, 3.7, 0.0))
            jc.move(T(37.2), f1, (0.0, 3.4, 0), (0.1, 2.1, 0), gait="walk")
            jc.face(f0, "wow")
            jc.face(T(37.0), "worried")
            cam.shot(f0, f1, (0.6, -1.4, 1.6), (0.0, 3.0, 1.1), (0.5, -1.0, 1.6), None, lens0=28)
        elif name == "botas2":  # PISTA 2 / revelación: botas rojas con nieve junto a la chimenea
            jc.place(f0, (0.1, 2.1, 0), yaw=yaw_to((0.1, 2.1), (0.95, 2.95)))
            jc.face(f0, "wow")
            jc.look(f0, pitch=-0.4, dur=6)
            cam.shot(f0, f1, (1.4, 1.3, 1.0), (0.95, 2.95, 0.25), (1.2, 1.9, 0.6), (0.95, 2.95, 0.25), lens0=30)
        elif name == "abuela_santa":
            sentar(abuela, f0, (-2.4, 2.55, SOFA_Z), 0.2)
            abuela.face(f0, "smile")
            abuela.arms(f0, "reach", dur=0)
            jc.place(f0, (-0.6, 1.4, 0), yaw=yaw_to((-0.6, 1.4), (-2.4, 2.55)))
            jc.face(f0, "wow")
            z = SOFA_Z + 2.0 * 0.95
            cam.shot(f0, f1, (-1.5, 0.1, z + 0.2), (-2.3, 2.5, z - 0.2), (-1.65, 0.45, z + 0.15), None, lens0=30)
        elif name == "papelitos":  # todos los papelitos dicen "JC"
            cam.shot(f0, f1, (-2.25, 0.35, 1.25), (-2.4, 1.1, 0.55), (-2.3, 0.55, 1.15), None, lens0=34)
        elif name == "abuela_rie":
            sentar(abuela, f0, (-2.4, 2.55, SOFA_Z), 0.2)
            abuela.face(f0, "laugh")
            jc.place(f0, (-0.6, 1.4, 0), yaw=yaw_to((-0.6, 1.4), (-2.4, 2.55)))
            jc.face(f0, "sheepish")
            jc.face(T(51.2), "laugh")
            cam.shot(f0, f1, (-1.9, 0.2, 1.75), (-2.35, 2.5, 1.45), (-1.95, 0.45, 1.7), None, lens0=30)
        elif name == "truco":
            abuela.place(f0, (-1.4, 1.8, 0), yaw=yaw_to((-1.4, 1.8), (-0.6, 1.0)))
            abuela.face(f0, "grin")
            abuela.arms(T(54.6), "point", dur=4)
            jc.place(f0, (-0.4, 1.0, 0), yaw=yaw_to((-0.4, 1.0), (-1.4, 1.8)))
            jc.face(f0, "happy")
            cam.shot(f0, f1, (-2.9, -1.0, 1.8), (-0.9, 1.4, 1.5), (-2.7, -0.8, 1.8), None, lens0=26)
        elif name == "todos":  # nunca repartas solo: todo el pueblo ayuda
            convoy(f0, f1, (200.0, 12.0, 0), (200.0, 2.0, 0))
            jc.face(f0, "laugh")
            jc.arms(f0, "up", dur=3)
            abuela.place(f0, (198.4, 6.0, 0), yaw=YX)
            abuela.face(f0, "happy")
            abuela.cheer(f0, f1)
            martin.place(f0, (201.8, 5.0, 0), yaw=YMX)
            martin.face(f0, "laugh")
            martin.cheer(f0, f1)
            alcalde.place(f0, (202.0, 8.5, 0), yaw=YMX)
            alcalde.face(f0, "happy")
            alcalde.cheer(f0, f1)
            for k, g_ in enumerate(gente[:6]):
                x = 197.8 if k % 2 else 202.2
                y = 1.5 + k * 1.6
                g_.place(f0, (x, y, 0), yaw=(YX if x < 200 else YMX))
                g_.face(f0, "happy")
                g_.arms(f0 + k * 3, "reach", dur=4)
                g_.arms(f0 + k * 3 + 20, "up", dur=4)
            cam.shot(f0, f1, (203.4, -3.4, 3.2), (200.0, 6.0, 1.2), (202.6, -2.6, 2.6), (200.0, 4.0, 1.2), lens0=24)
        elif name == "reloj_1159":
            for k, g_ in enumerate(gente):
                x = 197.8 + (k % 5) * 1.1
                y = 21.0 + (k // 5) * 1.5
                g_.place(f0, (x, y, 0), yaw=yaw_to((x, y), (200, 28)))
                g_.face(f0, "laugh")
                g_.cheer(f0 + k, f1)
            jc.place(f0, (199.0, 19.4, 0), yaw=YY - 0.2)
            jc.cheer(f0, f1)
            abuela.place(f0, (197.9, 19.9, 0), yaw=YY + 0.2)
            abuela.cheer(f0, f1)
            cam.shot(f0, f1, (201.9, 16.2, 1.6), (200.0, 28.75, 6.8), (201.7, 17.0, 1.8), (200.0, 28.75, 7.4), lens0=24)
        elif name == "martin_sabia":
            jc.place(f0, (200.6, 3.0, 0), yaw=-0.3)
            jc.face(f0, "sheepish")
            martin.place(f0, (199.4, 2.4, 0), yaw=yaw_to((199.4, 2.4), (200.6, 3.0)))
            martin.face(f0, "laugh")
            martin.arms(f0 + 4, "point", dur=4)
            martin.jump(T(65.6), 0.4, 12)
            cam.shot(f0, f1, (199.0, -0.7, 1.6), (199.9, 2.7, 1.5), (199.1, -1.0, 1.75), (199.9, 2.7, 1.6), lens0=28)

    # ---------------- vida, gestos y boca
    for a in (jc, abuela, martin, alcalde):
        vida(a, 0.8, f_end=END)
    for ex in gente:
        vida(ex, 0.6, f_end=END)
    perro.wag(1, END, speed=4)
    who = {"a": abuela, "m": martin, "l": alcalde}
    for lid, (a0, a1) in lines.items():
        if lid[0] not in who:
            continue
        a = who[lid[0]]
        a.talk(a0, a1, expr_after=None)
        gestos(a, [(a0, a1)], energy=1.0)
    for a in avs:
        a.blinks(1, END)
    RB.bake_all(END)
    return END
