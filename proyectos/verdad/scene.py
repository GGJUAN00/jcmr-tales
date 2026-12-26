"""En este pueblo, en Nochebuena nadie puede mentir — escena (de noche).
Set único: sala de la abuela (0,0) con la mesa de la cena, chimenea, árbol, sofá y reloj de pared.
Ley: quien miente, se le prende la nariz (esfera roja que brilla). La abuela esconde la suya bajo la bufanda."""
import json, math, os, random
import bpy
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_sombra as S
import isla_navidad as NV
import isla_abuela as AA  # noqa (registra el traje de la abuela)
import isla_abuelos as AB  # noqa
import isla_risa as RI
import isla_roblox as RB
import isla_mascota as M
from isla_vida import vida, gestos, postura, camara_viva

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
SHOTS = [
    (0.0, 2.0, "hook_tio"), (2.0, 4.16, "mesa"), (4.16, 6.96, "ley"), (6.96, 10.67, "regalo"),
    (10.67, 13.42, "sueter"), (13.42, 15.61, "tio_si"), (15.61, 19.05, "papa"), (19.05, 23.26, "martin"),
    (23.26, 28.94, "bufanda"), (28.94, 32.92, "abuela_nada"), (32.92, 36.12, "pregunta"), (36.12, 41.67, "dilema"),
    (41.67, 45.93, "respuesta"), (45.93, 47.5, "nariz_ok"), (47.5, 50.64, "doce"), (50.64, 55.73, "reveal"),
    (55.73, 59.25, "regalos"), (59.25, 63.69, "abuela_guino"), (63.69, 66.57, "foto"), (66.57, 69.87, "abrazo"),
    (69.87, 73.1, "nariz_no"), (73.1, 75.42, "reloj25"), (75.42, 79.68, "loop"),
]
YX, YMX, YY = math.pi / 2, -math.pi / 2, math.pi
SOFA_Z = 0.645 - 0.84
HR = 0.31                                    # radio de la cabeza
TIO, TIA, PAPA = (-1.0, 1.1), (0.0, 1.15), (1.0, 1.1)
JC_MESA = (1.95, -0.3)
ABU_SOFA = (-2.4, 2.55)
RELOJ = (-2.3, 3.75, 2.55)


def yaw_to(p, q):
    return math.atan2(q[0] - p[0], -(q[1] - p[1]))


def head_z(a):
    return 2 * 0.84 + 0.32  # centro de la cabeza (escala 1)


def nariz(av, color="#ff0a0a"):
    """Nariz-foco: esfera roja brillante en la cara; escala 0 = apagada."""
    n = sphere(av.name + "_nariz", 0.075, (0, -(HR + 0.03), -0.04), mat(color, 0.3, emit=2.6), av.head, seg=14)
    key(n, "scale", 1, (0, 0, 0), interp="CONSTANT")
    return n


def prender(n, f, on=True):
    if on:
        key(n, "scale", f, (0, 0, 0), interp="CONSTANT")
        key(n, "scale", f + 1, (1.5, 1.5, 1.5))
        key(n, "scale", f + 5, (1, 1, 1), interp="CONSTANT")
    else:
        key(n, "scale", f, (1, 1, 1))
        key(n, "scale", f + 4, (0, 0, 0), interp="CONSTANT")


def build(talk):
    reset()
    END = F(SHOTS[-1][1])
    sky = LK.Sky(zenith="#0b1a3a", horizon="#34508a")
    LK.post(bloom=0.6)
    cam = Cam(lens=30)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 2.8
    camara_viva(cam)
    sky.sun.data.energy = 0.6
    sky.sun.data.color = (0.65, 0.75, 1.0)
    T = F

    # ---------------- escenario
    sala = NV.sala_navidad("sala", (0, 0, 0), noche=True)
    C.point_light("luz_mesa", (0.0, 0.2, 2.9), 180, "#ffd9a0", 1.2)
    C.point_light("luz_relleno", (0.5, -3.0, 2.4), 60, "#ffe9c8", 2.0)
    mesa = empty("mesa", (0, 0, 0))
    madera = LK.wood("#7a4b2a", "#4a2814", 2.0)
    box("mesa_tabla", (3.0, 1.3, 0.08), (0, 0, 0.78), madera, mesa, bevel=0.02)
    box("mesa_mantel", (3.1, 1.4, 0.02), (0, 0, 0.83), LK.checker("#c8202e", "#f4ead2", 6.0, 0.9), mesa)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("mesa_pata", (0.1, 0.1, 0.76), (1.35 * sx, 0.55 * sy, 0.38), madera, mesa)
    for k, x in enumerate((-1.0, 0.0, 1.0)):
        cyl(f"plato{k}", 0.2, 0.03, (x, 0.35, 0.86), LK.plastic("#ffffff", 0.3), mesa, verts=20)
    sphere("pavo", 0.3, (0.0, -0.15, 1.0), LK.plastic("#b5652b", 0.5), mesa, scale=(1.3, 1.0, 0.7), seg=16)
    cyl("pavo_bandeja", 0.42, 0.03, (0.0, -0.15, 0.86), LK.plastic("#e8b923", 0.3), mesa, verts=24)
    cyl("pastel", 0.22, 0.25, (-0.9, -0.25, 0.97), LK.plastic("#f7e1c8", 0.5), mesa, verts=20)
    cyl("pastel_top", 0.23, 0.04, (-0.9, -0.25, 1.1), LK.plastic("#e8322e", 0.4), mesa, verts=20)
    cyl("plato_galletas", 0.22, 0.03, (1.05, -0.3, 0.86), LK.plastic("#2f6fdc", 0.3), mesa, verts=20)
    galletas = []
    for k in range(4):  # desaparecen: papá se las comió
        g = cyl(f"galleta{k}", 0.07, 0.025, (1.0 + 0.09 * (k % 2), -0.33 + 0.08 * (k // 2), 0.89 + 0.01 * k), LK.plastic("#c98b4a", 0.7), mesa, verts=12)
        galletas.append(g)
        key(g, "scale", 1, (1, 1, 1), interp="CONSTANT")
        key(g, "scale", T(15.6), (0, 0, 0), interp="CONSTANT")
    for k in range(3):
        cyl(f"vela{k}", 0.04, 0.3, (-0.4 + k * 0.4, 0.1, 1.0), LK.plastic("#ffffff", 0.4), mesa, verts=10)
        sphere(f"llama{k}", 0.03, (-0.4 + k * 0.4, 0.1, 1.18), C.glow("#ffb347", 6.0), mesa, seg=8)
    # reloj de pared (digital, rojo)
    rel, horas = S.reloj("reloj", RELOJ, ["11:58", "11:59", "12:00", "12:01"], title="HORA", size=0.5)
    for o in rel.children:
        if "_poste" in o.name:
            o.scale = (0, 0, 0)
    S.mostrar(horas, 1, "11:58")
    S.mostrar(horas, T(40.0), "11:59")
    S.mostrar(horas, T(47.5), "12:00")
    S.mostrar(horas, T(73.1), "12:01")
    # regalos extra que aparecen bajo el árbol al final
    ax, ay = sala["arbol"]
    extra = []
    rr = random.Random(21)
    for k in range(9):
        a = k / 9 * math.tau
        o = NV.caja_regalo(f"regalo_extra{k}", (ax + 1.6 * math.cos(a) * 0.8, ay - 0.6 + 0.7 * math.sin(a), 0),
                           size=(rr.uniform(0.3, 0.55), rr.uniform(0.3, 0.55), rr.uniform(0.25, 0.5)),
                           color=rr.choice(("#2f6fdc", "#e8322e", "#2eae5a", "#9b5de5", "#ffd23f")), cinta="#ffffff", rot=rr.uniform(-0.5, 0.5))
        extra.append(o)
        key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
        key(o, "scale", T(55.6) + k, (1.2, 1.2, 1.2))
        key(o, "scale", T(55.6) + k + 5, (1, 1, 1))

    # ---------------- elenco
    jc = R2.make_jc(FAR)
    abuela = R2.make("abuela", FAR, scale=0.95, name="Abuela")
    martin = R2.make("martin", FAR, name="Martin")
    tio = R2.make("efrain", FAR, name="Tio")
    tia = R2.make("maestra", FAR, name="Tia")
    papa = R2.make("tomas", FAR, name="Papa")
    primo = R2.make_extra(44, FAR)
    avs = (jc, abuela, martin, tio, tia, papa, primo)
    N = {a: nariz(a) for a in avs}
    # suéteres feos (desde que la tía los reparte)
    for a in (tio, papa, jc):
        for o in NV.sueter_puesto(a):
            key(o, "scale", T(11.4), (1, 1, 1), interp="CONSTANT")
    # bufanda de la abuela (tapa la nariz) — PISTA
    buf = empty("bufanda", (0, 0, -0.1), abuela.head)
    tm = NV.tejido("#c8202e", "#2eae5a")
    box("bufanda_vuelta", (0.88, 0.88, 0.38), (0, 0, 0), tm, buf, bevel=0.08)
    box("bufanda_cola", (0.18, 0.06, 0.55), (0.16, -0.44, -0.38), tm, buf, bevel=0.03)
    key(buf, "scale", 1, (1, 1, 1), interp="CONSTANT")
    key(buf, "scale", T(51.9), (1, 1, 1))
    key(buf, "location", T(51.9), (0, 0, -0.1))
    key(buf, "location", T(52.3), (0.5, -0.6, 0.4))
    key(buf, "scale", T(52.3), (0, 0, 0), interp="CONSTANT")
    # nariz de la abuela: prendida toda la noche (escondida), se apaga despacio después de las 12
    na = N[abuela]
    key(na, "scale", 1, (1, 1, 1), interp="CONSTANT")
    key(na, "scale", T(52.3), (1.6, 1.6, 1.6))
    key(na, "scale", T(52.6), (1.2, 1.2, 1.2))
    key(na, "scale", T(62.0), (1.2, 1.2, 1.2))
    key(na, "scale", T(63.0), (0, 0, 0), interp="CONSTANT")
    # caja del regalo de JC (detrás de la espalda) y la foto
    caja = NV.caja_regalo("regalo_jc", (0, 0.36, 1.05), size=(0.42, 0.22, 0.36), color="#9b5de5", cinta="#ffd23f", parent=jc.root)
    key(caja, "scale", 1, (1, 1, 1), interp="CONSTANT")
    key(caja, "scale", T(63.69), (0, 0, 0), interp="CONSTANT")
    foto = empty("foto", (0, -0.25, -0.8), jc.shoulders[1])
    box("foto_marco", (0.5, 0.06, 0.4), (0, 0, 0), madera, foto, bevel=0.02)
    box("foto_fondo", (0.42, 0.02, 0.32), (0, -0.03, 0), LK.plastic("#a8d8ff", 0.4), foto)
    box("foto_jc", (0.1, 0.02, 0.12), (-0.08, -0.045, -0.02), LK.plastic("#7a4a2e", 0.5), foto)
    box("foto_abu", (0.1, 0.02, 0.12), (0.08, -0.045, -0.02), LK.plastic("#e0a77e", 0.5), foto)
    box("foto_pelo", (0.11, 0.02, 0.04), (0.08, -0.046, 0.05), LK.plastic("#ececec", 0.5), foto)
    foto.rotation_euler = (1.45, 0, 0)
    foto.rotation_mode = "ZXY"
    foto.rotation_euler = (1.45, 0, 1.7)
    key(foto, "scale", 1, (0, 0, 0), interp="CONSTANT")
    key(foto, "scale", T(63.69), (1.5, 1.5, 1.5), interp="CONSTANT")
    key(foto, "scale", T(66.57), (0, 0, 0), interp="CONSTANT")
    # migas en la cara de papá
    migas = empty("migas", (0, -(HR + 0.01), -0.12), papa.head)
    rm = random.Random(4)
    for k in range(9):
        box(f"miga{k}", (0.035, 0.03, 0.03), (rm.uniform(-0.18, 0.18), 0, rm.uniform(-0.12, 0.18)), LK.plastic("#c98b4a", 0.8), migas)
    key(migas, "scale", 1, (0, 0, 0), interp="CONSTANT")
    key(migas, "scale", T(15.6), (1, 1, 1), interp="CONSTANT")
    key(migas, "scale", T(23.3), (0, 0, 0), interp="CONSTANT")
    # plato gigante de Martín
    plato_m = empty("plato_m", (0, -0.25, -0.8), martin.shoulders[1])
    cyl("plato_m_base", 0.28, 0.03, (0, 0, 0), LK.plastic("#ffffff", 0.3), plato_m, verts=20)
    for k in range(6):
        sphere(f"comida_m{k}", 0.12 - k * 0.01, (0.05 * math.cos(k), 0.05 * math.sin(k), 0.08 + k * 0.08),
               LK.plastic(("#b5652b", "#e8b923", "#2eae5a", "#e8322e", "#f7e1c8", "#c98b4a")[k], 0.5), plato_m, seg=10)
    RI.confeti("confeti_doce", (0.0, 0.5, 3.0), T(47.6), n=90)
    M.puff("puff_buf", T(52.0), (ABU_SOFA[0] + 0.1, ABU_SOFA[1] - 0.4, 1.5), size=0.5, n=8, color="#ffffff")

    BASE = {a: tuple(a.root.scale) for a in avs}

    def park(f):
        for a in avs:
            a.place(f, FAR)

    def rest(f):
        for a in avs:
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=1, interp="CONSTANT")
            key(a.root, "scale", f, BASE[a], interp="CONSTANT")
            a.arms(f, "rest", dur=0)
            postura(a, f - 1, "neutral", dur=1)

    def sentar(a, f, loc, yaw):
        a.place(f, loc, yaw=yaw)
        for hp in a.hips:
            key(hp, "rotation_euler", f, (-1.5, 0, 0), interp="CONSTANT")

    def familia(f, faces=("happy", "happy", "happy")):
        tio.place(f, (TIO[0], TIO[1], 0), yaw=0.15)
        tia.place(f, (TIA[0], TIA[1], 0), yaw=0.0)
        papa.place(f, (PAPA[0], PAPA[1], 0), yaw=-0.15)
        for a, fc in zip((tio, tia, papa), faces):
            a.face(f, fc)

    def abuela_sofa(f, face="smile"):
        sentar(abuela, f, (ABU_SOFA[0], ABU_SOFA[1], SOFA_Z), 0.25)
        abuela.face(f, face)

    def jc_mesa(f, face="neutral", yaw=None):
        jc.place(f, (JC_MESA[0], JC_MESA[1], 0), yaw=yaw if yaw is not None else yaw_to(JC_MESA, (0, 0.6)))
        jc.face(f, face)

    def cara(a, loc, d=1.5, side=0.25, dz=0.05, lens=40, f0=None, f1=None, push=0.25):
        """Primer plano de la cara de `a` (parado en loc, mirando a -Y)."""
        hz = head_z(a) * BASE[a][0]
        p0 = (loc[0] + side, loc[1] - d, hz + dz)
        p1 = (loc[0] + side * 0.8, loc[1] - d + push, hz + dz)
        tg = (loc[0], loc[1], hz - 0.04)
        cam.shot(f0, f1, p0, tg, p1, tg, lens0=lens)

    fr = {name: (F(t0), F(t1)) for t0, t1, name in SHOTS}
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    lines = {l["id"]: (l["f0"] + 1, l["f1"] + 1) for l in tl["lines"]}

    rest(1)
    for name, (f0, f1) in fr.items():
        park(f0)
        rest(f0)
        for a in avs:
            if a is not abuela:
                key(N[a], "scale", f0, (0, 0, 0), interp="CONSTANT")

        if name in ("hook_tio", "loop"):  # ¡DING! la nariz del tío se prende (primer fotograma = acción)
            familia(f0, faces=("grin", "wow", "laugh"))
            jc_mesa(f0, "wow")
            prender(N[tio], f0 + 8)
            tio.face(f0 + 8, "sheepish")
            cara(tio, TIO, d=1.25, side=0.2, lens=36, f0=f0, f1=f1, push=0.35)
        elif name == "mesa":
            familia(f0, faces=("happy", "happy", "laugh"))
            jc_mesa(f0, "happy")
            abuela_sofa(f0)
            primo.place(f0, (-1.9, -0.2, 0), yaw=yaw_to((-1.9, -0.2), (0, 0.4)))
            primo.face(f0, "happy")
            cam.shot(f0, f1, (2.6, -4.2, 2.6), (0.0, 0.6, 1.3), (1.8, -3.6, 2.4), (-0.3, 0.8, 1.3), lens0=24)
        elif name == "ley":  # demostración: el primo dice que le gusta el brócoli… ¡DING!
            primo.place(f0, (-1.9, -0.2, 0), yaw=0.3)
            primo.face(f0, "grin")
            familia(f0, faces=("laugh", "laugh", "laugh"))
            prender(N[primo], T(5.4))
            primo.face(T(5.4), "worried")
            cara(primo, (-1.9, -0.2), d=1.3, side=-0.25, lens=34, f0=f0, f1=f1, push=0.3)
        elif name == "regalo":  # MISIÓN: JC esconde la caja; la abuela al fondo con su bufanda
            jc.move(f0, T(9.6), (2.6, -1.6, 0), (1.95, -0.3, 0), gait="walk")
            jc.face(f0, "worried")
            jc.look(f0 + 20, yaw=0.6, dur=8)
            jc.look(f0 + 60, yaw=-0.6, dur=8)
            abuela_sofa(f0, "smile")
            familia(f0)
            cam.shot(f0, f1, (3.9, -4.4, 2.3), (2.3, -1.2, 1.3), (3.3, -3.3, 2.2), (1.95, -0.3, 1.3), lens0=28)
        elif name == "sueter":
            familia(f0, faces=("grin", "happy", "grin"))
            tia.arms(f0 + 4, "out", dur=6)
            jc_mesa(f0, "sheepish")
            cam.shot(f0, f1, (0.4, -2.2, 2.2), (0.0, 1.15, 1.7), (0.3, -1.7, 2.15), (0.0, 1.15, 1.8), lens0=30)
        elif name == "tio_si":  # MENTIRA #1
            familia(f0, faces=("grin", "happy", "laugh"))
            prender(N[tio], T(14.6))
            tio.face(T(14.6), "sheepish")
            tia.face(T(14.8), "angry")
            cam.shot(f0, f1, (-0.4, -1.6, 2.15), (-0.5, 1.1, 1.95), (-0.55, -1.2, 2.1), (-0.6, 1.1, 1.95), lens0=32)
        elif name == "papa":  # MENTIRA #2 — migas hasta en las cejas
            familia(f0, faces=("laugh", "happy", "determined"))
            papa.arms(f0 + 6, "stop", dur=5)
            prender(N[papa], T(18.3))
            papa.face(T(18.3), "sheepish")
            cara(papa, PAPA, d=1.7, side=0.3, lens=36, f0=f0, f1=f1, push=0.3)
        elif name == "martin":  # MENTIRA #3 — llega con un plato gigante
            martin.move(f0, T(20.6), (-3.4, -1.3, 0), (-2.1, -0.4, 0), gait="walk")
            martin.face(f0, "happy")
            martin.arms(f0, "reach", dur=0)
            key(martin.root, "rotation_euler", T(20.6), (0, 0, yaw_to((-3.4, -1.3), (-2.1, -0.4))))
            key(martin.root, "rotation_euler", T(21.1), (0, 0, -0.35))
            prender(N[martin], T(22.5))
            martin.face(T(22.5), "sheepish")
            familia(f0, faces=("laugh", "laugh", "laugh"))
            cam.shot(f0, f1, (-1.2, -3.2, 2.0), (-2.7, -0.9, 1.5), (-1.5, -2.6, 1.95), (-2.1, -0.4, 1.5), lens0=28)
        elif name == "bufanda":  # PISTA: la única con bufanda… junto a la chimenea
            abuela_sofa(f0, "smile")
            abuela.look(f0 + 30, yaw=0.4, dur=10)
            hz = SOFA_Z + head_z(abuela) * 0.95
            cam.shot(f0, f1, (-0.4, 0.2, 2.0), (ABU_SOFA[0], ABU_SOFA[1], hz - 0.1), (-1.3, 1.25, hz + 0.1), (ABU_SOFA[0], ABU_SOFA[1], hz - 0.05), lens0=28, lens1=40)
        elif name == "abuela_nada":
            abuela_sofa(f0, "smile")
            abuela.face(T(31.2), "grin")
            abuela.look(T(31.2), yaw=-0.35, dur=6)
            hz = SOFA_Z + head_z(abuela) * 0.95
            cam.shot(f0, f1, (-1.75, 1.15, hz + 0.05), (ABU_SOFA[0], ABU_SOFA[1], hz - 0.05), (-1.85, 1.35, hz + 0.05), None, lens0=40)
        elif name == "pregunta":  # sobre el hombro de JC: la abuela pregunta; reloj 11:58 al fondo
            abuela_sofa(f0, "wow")
            jc.place(f0, (-1.2, 1.4, 0), yaw=yaw_to((-1.2, 1.4), ABU_SOFA))
            jc.face(f0, "worried")
            hz = SOFA_Z + head_z(abuela) * 0.95
            cam.shot(f0, f1, (-1.55, -0.9, 1.9), (-1.9, 2.1, 1.45), (-1.6, -0.5, 1.85), (-1.95, 2.2, 1.45), lens0=26)
        elif name == "dilema":  # JC suda: imagina su nariz prendida… y la sorpresa arruinada
            jc.place(f0, (-1.2, 1.4, 0), yaw=yaw_to((-1.2, 1.4), (-0.7, 0.0)))
            jc.face(f0, "worried")
            abuela_sofa(f0, "wow")
            for t in (37.0, 37.6):
                key(N[jc], "scale", T(t), (1, 1, 1), interp="CONSTANT")
                key(N[jc], "scale", T(t) + 6, (0, 0, 0), interp="CONSTANT")
            jc.look(T(39.0), yaw=0.5, dur=6)
            jc.look(T(40.3), yaw=-0.2, dur=6)
            ang = yaw_to((-1.2, 1.4), ABU_SOFA)
            fx, fy = math.sin(ang), -math.cos(ang)
            hz = head_z(jc)
            c0 = (-0.75, 0.0, hz + 0.1)
            c1 = (-0.85, 0.3, hz + 0.05)
            cam.shot(f0, f1, c0, (-1.2, 1.4, hz - 0.05), c1, (-1.2, 1.4, hz - 0.05), lens0=34, lens1=40)
            cam.shake(T(39.0), f1, 0.01)
        elif name == "respuesta":
            jc.place(f0, (-1.2, 1.4, 0), yaw=yaw_to((-1.2, 1.4), ABU_SOFA))
            jc.face(f0, "sheepish")
            abuela_sofa(f0, "smile")
            abuela.face(T(44.5), "grin")
            cam.shot(f0, f1, (-2.5, 3.0, 2.5), (-1.2, 1.4, 1.85), (-2.4, 2.9, 2.45), (-1.2, 1.4, 1.9), lens0=30)
        elif name == "nariz_ok":  # alivio: su nariz NO se prendió
            jc.place(f0, (-1.2, 1.4, 0), yaw=yaw_to((-1.2, 1.4), (-0.7, 0.0)))
            jc.face(f0, "wow")
            jc.face(f0 + 18, "happy")
            ang = yaw_to((-1.2, 1.4), ABU_SOFA)
            fx, fy = math.sin(ang), -math.cos(ang)
            hz = head_z(jc)
            cam.shot(f0, f1, (-0.7, -0.1, hz + 0.05), (-1.2, 1.4, hz - 0.08), (-0.8, 0.15, hz + 0.03), None, lens0=36)
        elif name == "doce":  # reloj 12:00, confeti, todos celebran
            familia(f0, faces=("laugh", "laugh", "laugh"))
            for a in (tio, tia, papa):
                a.cheer(f0, f1)
            jc.place(f0, (-1.2, 1.4, 0), yaw=yaw_to((-1.2, 1.4), (0, 0)))
            jc.cheer(f0, f1)
            martin.place(f0, (-2.1, -0.4, 0), yaw=0.3)
            martin.cheer(f0, f1)
            abuela_sofa(f0, "happy")
            cam.shot(f0, f1, (RELOJ[0] + 0.4, RELOJ[1] - 1.6, RELOJ[2]), (RELOJ[0], RELOJ[1], RELOJ[2]),
                     (1.6, -3.4, 2.4), (-0.6, 1.2, 1.6), lens0=34, lens1=24)
        elif name == "reveal":  # GIRO: se quita la bufanda… nariz prendida toda la noche
            abuela_sofa(f0, "grin")
            abuela.arms(T(51.6), "up", dur=6)
            abuela.arms(T(52.4), "rest", dur=6)
            abuela.face(T(52.3), "laugh")
            jc.place(f0, (-1.2, 1.4, 0), yaw=yaw_to((-1.2, 1.4), ABU_SOFA))
            jc.face(T(52.4), "wow")
            hz = SOFA_Z + head_z(abuela) * 0.95
            cam.shot(f0, f1, (-1.3, 0.5, hz + 0.15), (ABU_SOFA[0], ABU_SOFA[1], hz - 0.15), (-1.7, 1.25, hz + 0.05), (ABU_SOFA[0], ABU_SOFA[1], hz - 0.08), lens0=30, lens1=38)
        elif name == "regalos":  # bajo el árbol: regalos para todos
            jc.place(f0, (1.6, 0.6, 0), yaw=yaw_to((1.6, 0.6), (ax, ay)))
            jc.face(f0, "wow")
            martin.place(f0, (2.2, 0.2, 0), yaw=yaw_to((2.2, 0.2), (ax, ay)))
            martin.face(f0, "laugh")
            martin.cheer(T(57.0), f1)
            tio.place(f0, (3.9, 0.4, 0), yaw=yaw_to((3.9, 0.4), (ax, ay)))
            tio.face(f0, "happy")
            cam.shot(f0, f1, (1.4, -2.6, 2.4), (ax, ay - 0.6, 0.6), (1.9, -2.0, 2.0), (ax, ay - 0.4, 0.8), lens0=26)
        elif name == "abuela_guino":
            abuela_sofa(f0, "laugh")
            abuela.face(T(61.0), "grin")
            abuela.face(T(61.4), "sleep")
            abuela.face(T(61.7), "grin")
            hz = SOFA_Z + head_z(abuela) * 0.95
            cam.shot(f0, f1, (-1.55, 0.85, hz + 0.1), (ABU_SOFA[0], ABU_SOFA[1], hz - 0.1), (-1.7, 1.1, hz + 0.05), None, lens0=36)
        elif name == "foto":  # el regalo de JC: una foto de los dos
            jc.place(f0, (-1.6, 2.35, 0), yaw=yaw_to((-1.6, 2.35), ABU_SOFA))
            jc.face(f0, "smile")
            jc.arms(f0, "reach", dur=0)
            abuela_sofa(f0, "wow")
            abuela.face(T(65.2), "smile")
            ang = yaw_to((-1.5, 1.6), ABU_SOFA)
            fx, fy = math.sin(ang), -math.cos(ang)
            px, py = -1.5 + fx * 0.55, 1.6 + fy * 0.55
            cam.shot(f0, f1, (-2.0, -0.6, 1.95), (-1.95, 2.35, 1.3), (-2.05, -0.25, 1.9), (-1.95, 2.35, 1.3), lens0=30)
        elif name == "abrazo":
            sentar(abuela, f0, (ABU_SOFA[0], ABU_SOFA[1], SOFA_Z), 0.25)
            abuela.face(f0, "smile")
            abuela.arms(f0, "reach", dur=6)
            jc.place(f0, (-1.6, 2.35, 0), yaw=yaw_to((-1.6, 2.35), ABU_SOFA))
            jc.face(f0, "smile")
            jc.arms(f0, "reach", dur=6)
            hz = SOFA_Z + head_z(abuela) * 0.95
            cam.shot(f0, f1, (-1.7, -0.4, 1.9), (-2.05, 2.45, 1.45), (-1.8, 0.0, 1.85), (-2.05, 2.45, 1.45), lens0=30)
        elif name == "nariz_no":  # su nariz no se prendió…
            abuela_sofa(f0, "smile")
            hz = SOFA_Z + head_z(abuela) * 0.95
            cam.shot(f0, f1, (-1.75, 1.15, hz + 0.05), (ABU_SOFA[0], ABU_SOFA[1], hz - 0.08), (-1.85, 1.35, hz + 0.03), None, lens0=38)
        elif name == "reloj25":  # …aunque ya era veinticinco
            familia(f0, faces=("happy", "happy", "happy"))
            abuela_sofa(f0, "grin")
            cam.shot(f0, f1, (RELOJ[0] + 0.5, RELOJ[1] - 2.0, RELOJ[2] - 0.2), (RELOJ[0], RELOJ[1], RELOJ[2]),
                     (RELOJ[0] + 0.3, RELOJ[1] - 1.4, RELOJ[2]), (RELOJ[0], RELOJ[1], RELOJ[2]), lens0=32)

    # ---------------- vida, gestos y boca
    for a in avs:
        vida(a, 0.7, f_end=END)
    who = {"a": abuela, "m": martin, "t": tia, "p": papa, "j": jc}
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
