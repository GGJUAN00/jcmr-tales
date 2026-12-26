"""En este mundo, reírse cuesta dinero — escena.
Sets: Banco de la Risa por dentro (0,0) · plaza del Concurso de Seriedad (100,0) · calle del pueblo de al lado (200,0)"""
import json, math, os, random
import bpy
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_feria as FE
import isla_sombra as S
import isla_abuela as A
import isla_risa as RI
import isla_roblox as RB
from isla_vida import vida, gestos, postura, camara_viva, mecer, flotar, titilar, polvo, rebote

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
BANCO, PLAZA, CALLE = (0, 0, 0), (100, 0, 0), (200, 0, 0)
ST = 0.7  # altura de la tarima
SHOTS = [
    (0.0, 0.9, "hook_jc"), (0.9, 1.8, "hook_vecino"), (1.8, 3.2, "hook_pueblo"), (3.2, 5.7, "deuda_jc"), (5.7, 8.1, "ricos"),
    (8.1, 10.4, "monoculos"), (10.4, 12.2, "cajera"), (12.2, 14.5, "mostrador"), (14.5, 17.3, "concurso"), (17.3, 19.5, "jc_sube"),
    (19.5, 20.8, "serio_entra"), (20.8, 23.6, "serio_cu"), (23.6, 25.2, "sombrero_alto"), (25.2, 26.9, "rendija"), (26.9, 28.6, "vale"),
    (28.6, 30.5, "vale_tristes"), (30.5, 31.7, "ronda1"), (31.7, 33.4, "perro"), (33.4, 35.1, "jc_aguanta"), (35.1, 36.5, "cara_globo"),
    (36.5, 37.9, "ronda2"), (37.9, 39.6, "estornudo"), (39.6, 40.6, "jc_escapa"), (40.6, 42.6, "cling_mil"), (42.6, 44.0, "ronda_final"),
    (44.0, 45.2, "cosquillas"), (45.2, 47.0, "pato"), (47.0, 48.4, "estatua"), (48.4, 50.4, "concentra"), (50.4, 53.4, "ridicula"),
    (53.4, 54.6, "serio_tiembla"), (54.6, 57.8, "serio_estalla"), (57.8, 59.7, "pueblo_shock"), (59.7, 61.2, "sombrero_cae"),
    (61.2, 64.9, "frasco"), (64.9, 67.2, "lluvia"), (67.2, 68.6, "banco_lleno"), (68.6, 70.4, "banco_revienta"), (70.4, 72.4, "no_vale"),
    (72.4, 75.0, "gratis"), (75.0, 77.8, "pueblo_rie"), (77.8, 80.7, "serio_rie"), (80.7, 82.2, "vale_pregunta"), (82.2, 83.4, "cero"),
    (83.4, 85.3, "pueblo_lado"), (85.3, 86.6, "jc_rie"), (86.6, 88.66, "cling_final"),
]
YAW_X = math.pi / 2     # mirando hacia +X
YAW_MX = -math.pi / 2   # mirando hacia -X
YAW_Y = math.pi         # mirando hacia +Y (de espaldas a la cámara en -Y)
JC_ST = (98.5, 5.5, ST)      # JC en la tarima
SE_ST = (101.6, 5.5, ST)     # Don Serio en la tarima
VALE_P = (98.9, 1.4, 0)      # Vale en el público


def yaw_to(p, q):
    return math.atan2(q[0] - p[0], -(q[1] - p[1]))


def head_z(p, s=1.0):
    return p[2] + 2.0 * s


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
    sun = sky.sun
    sun.data.energy = 4.4
    sun.rotation_euler = tuple(math.radians(v) for v in (42, 10, 35))
    T = F

    # ---------------- escenarios
    bi = RI.banco_interior("banco", BANCO)
    pz = RI.plaza("plaza", PLAZA)
    FE.calle_poderes("calle", CALLE)
    letrero = RI.letrero_pueblo("letrero_lado", (193.4, 3.2, 0), yaw=YAW_X - 0.35)
    for k in range(3):
        FE.globo(f"globo_calle{k}", (193.0 + k * 0.35, 6.0, 0.2), ("#ff4f7b", "#4fd1ff", "#ffd23f")[k], seed=k)
    reloj = bi["reloj"]
    A.pendulo(reloj[3], 1, END, amp=0.18, period=30)
    A.girar(bi["ventilador"], 1, END, 0.5)
    polvo("polvo_banco", (0, 0, 2.0), size=(10, 7, 3), n=40)
    polvo("polvo_plaza", (100, 2, 2.5), size=(16, 12, 4), n=40, color=(1.0, 0.95, 0.75))
    _, ronda = RI.tablero("tablero_ronda", (95.4, 7.0, 2.7), "RONDA", ["1", "2", "FINAL"], size=0.8)
    box("tablero_ronda_poste", (0.15, 0.15, 2.3), (95.4, 7.15, 1.15), "#14141b")
    RI.mostrar(ronda, 1, None)
    RI.mostrar(ronda, T(30.5), "1")
    RI.mostrar(ronda, T(36.5), "2")
    RI.mostrar(ronda, T(42.6), "FINAL")
    gr_g, gr = RI.tablero("tablero_gratis", (89.9, -4.1, 1.7), "REÍRSE:", ["GRATIS"], rot=(math.pi / 2, 0, math.pi / 2), col="#3ee07a", size=0.8)
    key(gr_g, "scale", 1, (0, 0, 0), interp="CONSTANT")
    key(gr_g, "scale", T(72.4), (1, 1, 1), interp="CONSTANT")
    RI.mostrar(gr, 1, "GRATIS")
    cascara = RI.cascara("cascara", (98.1, 4.55, ST + 0.01))
    pato = RI.pato_peluca("pato", FAR)
    perro = S.perro("perro", FAR)
    perro.wag(1, END, speed=4)
    lluvia = RI.lluvia_monedas("lluvia", (100, 1.5), (18, 14), T(65.0), T(67.4), n=160)
    RI.chorro_monedas("chorro_banco", (87.6, -2.0, 1.4), (1, 0), T(68.7), T(70.6), n=130, dist=9.0)
    RI.chorro_monedas("chorro_serio", (SE_ST[0], SE_ST[1] - 0.2, ST + 2.2), (0, -1), T(56.0), T(58.2), n=40, dist=4.0, seed=12)
    monton = sphere("monton_monedas", 1.5, (89.2, -2.0, -0.55), RI.mat(RI.GOLD, 0.25, metal=0.85), scale=(1.0, 1.4, 0.75), seg=24)
    key(monton, "scale", 1, (0, 0, 0), interp="CONSTANT")
    key(monton, "scale", T(69.2), (0.3, 0.4, 0.2))
    key(monton, "scale", T(70.6), (1.0, 1.4, 0.75), interp="CONSTANT")
    # monedas del ¡cling!
    pop_hook = RI.moneda_pop("cling_hook", T(0.0), (100.75, -2.25, 2.3), up=0.55)
    pop_vecino = RI.moneda_pop("cling_vecino", T(1.25), (103.6, -1.0, 2.45), up=0.9)
    pop_mil = RI.moneda_pop("cling_mil", T(40.65), (JC_ST[0], JC_ST[1] - 0.2, ST + 2.5), up=1.1)
    pop_final = RI.moneda_pop("cling_final", T(87.2), (194.6, -0.4, 2.5), up=0.9, keep=True)
    RI.confeti("confeti", (97.9, 4.3, ST + 1.9), T(38.6), n=80)

    # ---------------- elenco
    jc = R2.make_jc(FAR)
    vale = R2.make("vale_pom", FAR, name="Vale")
    serio = R2.make("serio", FAR, scale=1.12, name="DonSerio")
    cajera = R2.make("cajera", FAR, name="DonaCuenta")
    maestra = R2.make("maestra", FAR, name="Maestra")
    ricos = [RI.make_rico(i, FAR) for i in range(5)]
    gente = [R2.make_extra(i, FAR) for i in range(10)]
    juez = R2.make_extra(20, FAR)
    plumas = [RI.pluma(f"pluma{k}", gente[k].shoulders[1], (0, -0.05, -0.8)) for k in range(2)]
    for p_ in plumas:
        p_.rotation_euler = (-1.2, 0, 0)
    sello = box("sello", (0.18, 0.18, 0.3), (0, -0.05, -0.95), RI.L.plastic("#8e1c2b", 0.4), cajera.shoulders[1], bevel=0.03)
    lengua = box("jc_lengua", (0.14, 0.06, 0.16), (0.04, -0.33, -0.16), "#ff6b8b", jc.head, bevel=0.03)
    key(lengua, "scale", 1, (0, 0, 0), interp="CONSTANT")
    jar = RI.JARS["DonSerio_frasco"]

    todos = (jc, vale, serio, cajera, maestra, juez) + tuple(ricos) + tuple(gente)
    BASE = {a: tuple(a.root.scale) for a in todos}
    for a in todos:
        a.hide_parts = None

    def park(f, keep=()):
        for a in todos:
            if a not in keep:
                a.place(f, FAR)
        key(perro.root, "location", f, FAR, interp="CONSTANT")
        key(pato.root, "location", f, FAR, interp="CONSTANT")

    def rest(f):
        for a in todos:
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=1, interp="CONSTANT")
            key(a.root, "scale", f, BASE[a], interp="CONSTANT")
            key(a.head, "scale", f, (1, 1, 1), interp="CONSTANT")
            key(a.head, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            a.arms(f, "rest", dur=0)
            postura(a, f - 1, "neutral", dur=1)

    def publico(f, f1, n=10, y0=0.6, faces=("neutral",), cheer=False, around=PLAZA[0]):
        rr = random.Random(f)
        for k, g_ in enumerate(gente[:n]):
            x = around - 4.2 + (k % 5) * 2.05 + rr.uniform(-0.25, 0.25)
            y = y0 - (k // 5) * 1.6 + rr.uniform(-0.2, 0.2)
            g_.place(f, (x, y, 0), yaw=YAW_Y + rr.uniform(-0.3, 0.3))
            g_.face(f, faces[k % len(faces)])
            if cheer:
                g_.cheer(f + rr.randint(0, 6), f1)

    def tarima(f, jc_face="determined", se_face="neutral"):
        jc.place(f, JC_ST, yaw=0.15)
        serio.place(f, SE_ST, yaw=-0.15)
        jc.face(f, jc_face)
        serio.face(f, se_face)
        key(serio.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")

    fr = {name: (F(t0), F(t1)) for t0, t1, name in SHOTS}
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    lines = {l["id"]: (l["f0"] + 1, l["f1"] + 1) for l in tl["lines"]}

    # tableros
    RI.mostrar(bi["tablero"], 1, "999")
    RI.mostrar(pz["tablero"], 1, "999")
    RI.mostrar(pz["tablero"], T(41.7), "1000")
    RI.mostrar(pz["tablero"], T(82.4), "0")
    # sombrero y frasco de Don Serio
    key(serio.hat, "location", 1, (0, 0, 0.31), interp="CONSTANT")
    key(serio.hat, "rotation_euler", 1, (0, 0, 0), interp="CONSTANT")
    key(serio.hat, "location", T(59.9), (0, 0, 0.31))
    key(serio.hat, "location", T(60.25), (0.35, -0.25, 1.0))
    key(serio.hat, "location", T(60.9), (1.3, -0.7, -1.75), interp="CONSTANT")
    key(serio.hat, "rotation_euler", T(59.9), (0, 0, 0))
    key(serio.hat, "rotation_euler", T(60.9), (0.4, 1.55, 0.3), interp="CONSTANT")
    key(jar["tapa"], "location", 1, (0, 0, 1.02), interp="CONSTANT")
    key(jar["tapa"], "location", T(62.2), (0, 0, 1.02))
    key(jar["tapa"], "location", T(62.6), (0.2, -0.1, 2.2))
    key(jar["tapa"], "rotation_euler", T(62.2), (0, 0, 0))
    key(jar["tapa"], "rotation_euler", T(62.9), (2.5, 0.6, 0), interp="CONSTANT")
    key(jar["tapa"], "location", T(63.2), (0.9, -0.3, 0.6), interp="CONSTANT")
    rr = random.Random(5)
    for k, b in enumerate(jar["burbujas"]):
        p0 = tuple(b.location)
        fs = T(62.3) + k * 2
        key(b, "location", 1, p0, interp="CONSTANT")
        key(b, "location", fs, p0)
        key(b, "location", fs + 30, (p0[0] * 6 + rr.uniform(-1, 1), p0[1] * 6 + rr.uniform(-1, 1), 2.6 + rr.uniform(0, 1.5)))
        key(b, "scale", fs + 22, (1, 1, 1))
        key(b, "scale", fs + 30, (0, 0, 0), interp="CONSTANT")
    # puertas del banco
    for door, s_ in ((pz["puerta_i"], 1), (pz["puerta_d"], -1)):
        key(door, "rotation_euler", 1, (0, 0, 0), interp="CONSTANT")
        key(door, "rotation_euler", T(68.65), (0, 0, 0))
        key(door, "rotation_euler", T(68.85), (0, 0, 1.7 * s_))
    key(lengua, "scale", T(50.9), (0, 0, 0))
    key(lengua, "scale", T(51.05), (1, 1, 1))
    key(lengua, "scale", T(53.4), (0, 0, 0), interp="CONSTANT")
    titilar  # noqa

    rest(1)
    for name, (f0, f1) in fr.items():
        park(f0)
        rest(f0)

        # ============================== GANCHO (plaza)
        if name == "hook_jc":  # fotograma 0: JC carcajeándose y la moneda que le cobra
            jc.place(f0, (100.6, -2.0, 0), yaw=-0.1)
            jc.face(1, "laugh")
            jc.face(f0, "laugh")
            key(jc.root, "rotation_euler", f0, -0.12, index=0)
            key(jc.root, "rotation_euler", f0 + 8, 0.1, index=0)
            key(jc.root, "rotation_euler", f0 + 16, -0.08, index=0)
            jc.arms(f0, "out", dur=4)
            publico(f0, f1, n=6, y0=1.2, faces=("wow", "worried"))
            cam.shot(f0, f1, (100.25, -4.6, 2.05), (100.55, -2.0, 2.15), (100.3, -4.3, 2.08), None, lens0=40)
        elif name == "hook_vecino":
            g_ = gente[6]
            g_.place(f0, (103.6, -0.9, 0), yaw=-0.2)
            g_.face(f0, "laugh")
            g_.arms(f0, "up", dur=4)
            g_.face(T(1.3), "wow")
            g_.arms(T(1.35), "stop", dur=5)
            publico(f0, f1, n=5, y0=2.0)
            cam.shot(f0, f1, (102.5, -3.6, 1.9), (103.6, -0.9, 2.0), (102.7, -3.3, 1.95), None, lens0=34)
        elif name == "hook_pueblo":  # todos aguantando la risa
            for k, g_ in enumerate(gente[:8]):
                g_.place(f0, (96.5 + (k % 4) * 2.1, -1.0 + (k // 4) * 2.2, 0), yaw=random.Random(k).uniform(-0.5, 0.5))
                g_.face(f0, "hum")
                g_.arms(f0 + k, "reach", dur=6)
                g_.look(f0 + 4 + k, yaw=0.4 * (-1) ** k, dur=8)
            cam.shot(f0, f1, (96.3, -4.6, 2.0), (98.6, -0.3, 1.9), (96.9, -4.4, 2.0), (99.3, -0.2, 1.9), lens0=26)
        # ============================== EL BANCO
        elif name == "deuda_jc":
            jc.place(f0, (-3.9, 1.0, 0), yaw=0.25)
            jc.face(f0, "sad")
            postura(jc, f0 + 2, "cansado", dur=10)
            jc.look(T(3.9), yaw=0.9, pitch=0.3, dur=8)
            jc.look(T(4.6), yaw=0.0, pitch=0.0, dur=6)
            jc.face(T(4.7), "sheepish")
            cam.shot(f0, f1, (-3.1, -2.6, 2.1), (-4.3, 2.2, 2.55), (-3.2, -1.9, 2.1), (-4.4, 2.6, 2.6), lens0=26)
        elif name == "ricos":
            for k, r_ in enumerate(ricos):
                p = (-4.6 + k * 1.5, -2.0 + (k % 2) * 0.35, 0)
                r_.move(f0, f1, p, (p[0] + 0.5, p[1], 0), gait="walk")
                r_.face(f0, "determined")
                key(r_.root, "rotation_euler", f0, 0.0, index=2, interp="CONSTANT")
            cam.shot(f0, f1, (-4.8, -6.0, 2.0), (-3.5, -2.0, 2.0), (-1.0, -6.0, 2.0), (-0.5, -2.0, 2.0), lens0=30)
        elif name == "monoculos":  # los tres se acomodan el monóculo a la vez
            for k, r_ in enumerate(ricos[:3]):
                r_.place(f0, (-1.6 + k * 1.3, -2.0, 0), yaw=0.0)
                r_.face(f0, "determined")
                sh = r_.shoulders[1]
                key(sh, "rotation_euler", T(8.3), (0, 0, 0))
                key(sh, "rotation_euler", T(8.6), (-2.6, 0.6, 0))
                key(sh, "rotation_euler", T(9.6), (-2.6, 0.6, 0))
                key(sh, "rotation_euler", T(10.0), (0, 0, 0))
                r_.look(T(8.5), pitch=0.15, dur=4)
            cam.shot(f0, f1, (-0.3, -5.4, 2.1), (-0.3, -2.0, 2.05), (-0.3, -4.6, 2.1), None, lens0=30)
        elif name == "cajera":
            cajera.place(f0, (0.0, 2.4, 0), yaw=0.0)
            cajera.face(f0, "determined")
            cajera.arms(f0, "up", dur=8)
            cajera.arms(T(10.95), "reach", dur=3)
            cajera.look(T(11.1), pitch=-0.25, dur=4)
            cam.shot(f0, f1, (0.4, -0.9, 2.1), (0.0, 2.4, 2.05), (0.3, -0.5, 2.1), None, lens0=32)
            cam.shake(T(11.0), T(11.2), 0.025)
        elif name == "mostrador":
            jc.place(f0, (0.1, 0.45, 0), yaw=YAW_Y)
            cajera.place(f0, (0.0, 2.4, 0), yaw=0.0)
            cajera.face(f0, "neutral")
            cajera.look(f0 + 6, pitch=-0.2, dur=8)
            jc.look(T(13.0), yaw=0.6, pitch=0.2, dur=8)
            jc.face(T(13.2), "worried")
            cam.shot(f0, f1, (-1.8, -2.6, 2.4), (0.0, 2.2, 2.0), (-1.4, -2.2, 2.4), (-2.4, 4.4, 2.6), lens0=24)
        # ============================== EL CONCURSO
        elif name == "concurso":
            publico(f0, f1, n=10, y0=1.0, faces=("happy", "neutral", "wow"), cheer=True)
            juez.place(f0, (106.6, 3.0, 0), yaw=0.0)
            cam.shot(f0, f1, (100.0, -9.0, 3.2), (100.0, 6.0, 3.6), (100.0, -6.2, 2.7), (100.0, 6.0, 3.8), lens0=22)
        elif name == "jc_sube":
            jc.move(f0, T(18.5), (96.4, 2.6, 0), (96.9, 4.6, ST), gait="walk")
            jc.move(T(18.5), f1, (96.9, 4.6, ST), JC_ST, gait="walk")
            jc.face(f0, "determined")
            postura(jc, T(18.6), "decidido", dur=10)
            publico(f0, f1, n=5, y0=0.8)
            cam.follow(f0, f1, jc.root, (-0.9, -3.0, 1.5), look_offset=(0.3, 0.6, 1.7), step=6)
        elif name == "serio_entra":
            serio.move(f0, f1, (104.6, 6.6, ST), SE_ST, gait="walk")
            serio.face(f0, "determined")
            jc.place(f0, JC_ST, yaw=0.6)
            jc.face(f0, "worried")
            cam.shot(f0, f1, (102.6, 0.8, 1.6), (102.6, 6.0, 2.6), (102.1, 1.2, 1.6), (101.8, 5.6, 2.7), lens0=24)
        elif name == "serio_cu":
            serio.place(f0, SE_ST, yaw=-0.25)
            serio.face(f0, "determined")
            serio.look(T(21.5), yaw=-0.25, pitch=0.12, dur=10)
            z = head_z(SE_ST, 1.12)
            cam.shot(f0, f1, (SE_ST[0] - 0.7, SE_ST[1] - 3.0, z + 0.05), (SE_ST[0], SE_ST[1], z + 0.1),
                     (SE_ST[0] - 0.55, SE_ST[1] - 2.5, z + 0.05), None, lens0=40)
        elif name == "sombrero_alto":  # la pista: ese sombrero altísimo
            serio.place(f0, SE_ST, yaw=-0.1)
            serio.face(f0, "determined")
            cam.shot(f0, f1, (SE_ST[0] - 0.6, SE_ST[1] - 2.3, ST + 1.2), (SE_ST[0], SE_ST[1], ST + 2.0),
                     (SE_ST[0] - 0.6, SE_ST[1] - 2.3, ST + 1.4), (SE_ST[0], SE_ST[1], ST + 3.6), lens0=20)
        elif name == "rendija":  # algo brilla dentro del sombrero
            serio.place(f0, SE_ST, yaw=0.0)
            serio.face(f0, "determined")
            z = ST + 2.0 * 1.12 + 0.31 * 1.12 + 0.25
            cam.shot(f0, f1, (SE_ST[0] + 0.25, SE_ST[1] - 1.6, z + 0.05), (SE_ST[0], SE_ST[1] - 0.3, z),
                     (SE_ST[0] + 0.15, SE_ST[1] - 1.15, z + 0.03), None, lens0=40)
        elif name == "vale":
            vale.place(f0, VALE_P, yaw=YAW_Y + 0.35)
            vale.face(f0, "happy")
            vale.cheer(f0, f1)
            vale.jump(f0 + 6, 0.5, 12)
            vale.turn(T(27.6), T(28.0), -0.45)
            publico(f0, f1, n=5, y0=3.2, faces=("neutral",))
            cam.shot(f0, f1, (97.6, -2.4, 2.0), (98.9, 1.4, 2.0), (97.9, -2.0, 2.0), None, lens0=32)
        elif name == "vale_tristes":
            vale.place(f0, VALE_P, yaw=-0.45)
            vale.face(f0, "sad")
            postura(vale, f0 + 3, "triste", dur=8)
            vale.arms(f0 + 4, "reach", dur=6)
            vale.face(T(29.8), "grin")
            vale.arms(T(29.9), "up", dur=5)
            cam.shot(f0, f1, (98.0, -1.3, 2.0), (98.9, 1.4, 2.0), (98.15, -0.9, 2.0), None, lens0=36)
        # ============================== RONDAS
        elif name == "ronda1":
            juez.place(f0, (94.6, 4.6, 0), yaw=-2.4)
            juez.face(f0, "determined")
            juez.arms(f0, "point", dur=6)
            cam.shot(f0, f1, (93.4, 1.4, 2.2), (95.4, 6.8, 2.5), (93.6, 1.9, 2.25), None, lens0=28)
        elif name == "perro":
            tarima(f0, "determined", "determined")
            key(perro.root, "location", f0, (95.8, 4.5, ST))
            key(perro.root, "rotation_euler", f0, (0, 0, YAW_MX), interp="CONSTANT")
            key(perro.root, "location", T(32.6), (98.05, 4.55, ST))
            perro.trot(f0, T(32.6))
            key(perro.root, "rotation_euler", T(32.6), (0, 0, YAW_MX))
            key(perro.root, "rotation_euler", T(32.9), (0, -2.2, YAW_MX + 2.0))
            key(perro.root, "location", T(32.9), (98.9, 4.5, ST + 0.6))
            key(perro.root, "location", T(33.25), (99.6, 4.4, ST + 0.15))
            key(perro.root, "rotation_euler", T(33.25), (0, -3.1, YAW_MX + 3.3), interp="CONSTANT")
            jc.look(T(32.5), yaw=0.5, pitch=-0.3, dur=4)
            cam.shot(f0, f1, (97.4, 0.8, 1.3), (97.4, 4.6, 1.2), (98.3, 0.9, 1.3), (99.0, 4.6, 1.2), lens0=26)
        elif name == "jc_aguanta":
            tarima(f0, "hum", "determined")
            postura(jc, f0, "miedo", dur=6)
            key(jc.root, "rotation_euler", f0, 0.0, index=1)
            for k in range(6):
                key(jc.root, "rotation_euler", f0 + 4 + k * 4, 0.04 * (-1) ** k, index=1)
            z = head_z(JC_ST)
            cam.shot(f0, f1, (JC_ST[0] + 0.3, JC_ST[1] - 2.6, z), (JC_ST[0], JC_ST[1], z),
                     (JC_ST[0] + 0.2, JC_ST[1] - 2.0, z), None, lens0=40)
        elif name == "cara_globo":  # se le infla la cara
            tarima(f0, "hum", "determined")
            key(jc.head, "scale", T(35.2), (1, 1, 1))
            key(jc.head, "scale", T(35.55), (1.85, 1.6, 1.3))
            key(jc.head, "scale", T(36.0), (1.7, 1.5, 1.22))
            key(jc.head, "scale", f1 - 1, (1.85, 1.6, 1.3), interp="CONSTANT")
            z = head_z(JC_ST)
            cam.shot(f0, f1, (JC_ST[0] - 0.1, JC_ST[1] - 3.6, z - 0.3), (JC_ST[0], JC_ST[1], z - 0.2),
                     (JC_ST[0] - 0.1, JC_ST[1] - 3.2, z - 0.25), None, lens0=34)
        elif name == "ronda2":
            juez.place(f0, (94.6, 4.6, 0), yaw=-2.4)
            juez.arms(f0, "point", dur=6)
            maestra.move(f0, f1, (95.8, 4.6, ST), (97.4, 4.5, ST), gait="walk")
            maestra.face(f0, "neutral")
            tarima(f0, "hum")
            cam.shot(f0, f1, (99.5, -3.0, 2.2), (98.6, 5.0, 1.8), (99.0, -2.6, 2.2), (98.4, 5.0, 1.8), lens0=26)
        elif name == "estornudo":
            tarima(f0, "hum")
            maestra.place(f0, (97.4, 4.5, ST), yaw=yaw_to((97.4, 4.5), (JC_ST[0], JC_ST[1])) - 0.6)
            maestra.face(f0, "wow")
            key(maestra.root, "rotation_euler", T(38.3), 0.0, index=0)
            key(maestra.root, "rotation_euler", T(38.55), -0.25, index=0)
            key(maestra.root, "rotation_euler", T(38.7), 0.35, index=0)
            key(maestra.root, "rotation_euler", T(39.2), 0.0, index=0)
            maestra.face(T(38.6), "sleep")
            maestra.face(T(39.1), "sheepish")
            jc.face(T(39.0), "wow")
            cam.shot(f0, f1, (100.2, 2.0, 2.3), (97.9, 4.8, 2.3), (99.9, 2.3, 2.3), None, lens0=26)
            cam.shake(T(38.6), T(38.9), 0.03)
        elif name == "jc_escapa":
            tarima(f0, "hum")
            jc.face(T(40.2), "laugh")
            jc.arms(T(40.25), "out", dur=3)
            key(jc.root, "rotation_euler", T(40.25), 0.0, index=0)
            key(jc.root, "rotation_euler", T(40.4), -0.18, index=0)
            z = head_z(JC_ST)
            cam.shot(f0, f1, (JC_ST[0], JC_ST[1] - 2.2, z), (JC_ST[0], JC_ST[1], z), (JC_ST[0], JC_ST[1] - 1.9, z), None, lens0=38)
        elif name == "cling_mil":
            tarima(f0, "sheepish", "determined")
            jc.look(T(41.2), yaw=-0.6, pitch=0.25, dur=6)
            serio.look(f0, yaw=0.5, dur=6)
            cam.shot(f0, f1, (100.8, 0.4, 2.6), (101.6, 6.2, 2.6), (101.6, 1.0, 2.5), (103.6, 7.0, 2.6), lens0=24)
        elif name == "ronda_final":
            juez.place(f0, (94.6, 4.6, 0), yaw=-2.4)
            juez.arms(f0, "point", dur=6)
            tarima(f0, "determined", "determined")
            for k, g_ in enumerate(gente):
                p = (95.5 + (k % 5) * 2.2, -4.0 - (k // 5) * 1.2, 0)
                g_.move(f0, f1, p, (p[0] * 0.9 + 100 * 0.1, 2.4 - (k // 5) * 0.9, 0), gait="run")
                g_.face(f0, "grin")
            cam.shot(f0, f1, (100.0, -10.0, 4.0), (100.0, 3.0, 1.4), (100.0, -8.8, 3.6), None, lens0=22)
        elif name == "cosquillas":
            tarima(f0, "hum")
            for k, g_ in enumerate(gente[:2]):
                p = (JC_ST[0] - 0.95 + k * 1.9, JC_ST[1] - 0.2, ST)
                g_.place(f0, p, yaw=yaw_to(p, JC_ST))
                g_.face(f0, "grin")
                sh = g_.shoulders[1]
                for j in range(6):
                    key(sh, "rotation_euler", f0 + j * 5, (-1.3 + 0.35 * (j % 2), 0, 0))
            z = head_z(JC_ST)
            cam.shot(f0, f1, (JC_ST[0] + 0.4, JC_ST[1] - 3.2, z - 0.3), (JC_ST[0], JC_ST[1], z - 0.5),
                     (JC_ST[0] + 0.2, JC_ST[1] - 2.8, z - 0.3), None, lens0=30)
        elif name == "pato":
            tarima(f0, "hum")
            pato.waddle(f0, f1 - 2, (96.2, 4.4, ST), (99.4, 4.4, ST))
            key(pato.root, "rotation_euler", f0, (0, 0, YAW_X), interp="CONSTANT")
            pato.waddle  # noqa
            cam.shot(f0, f1, (97.0, 1.0, 1.2), (97.6, 4.4, 1.0), (98.6, 1.0, 1.2), (99.2, 4.4, 1.0), lens0=26)
        elif name == "estatua":  # ni me moví: la cámara gira alrededor
            tarima(f0, "determined")
            for k, g_ in enumerate(gente[:6]):
                g_.place(f0, (96.0 + k * 1.5, 2.8, 0), yaw=YAW_Y)
                g_.face(f0, "laugh")
                g_.cheer(f0, f1)
            z = head_z(JC_ST)
            cam.shot(f0, f1, (JC_ST[0] - 2.4, JC_ST[1] - 2.4, z - 0.2), (JC_ST[0], JC_ST[1], z - 0.4),
                     (JC_ST[0] + 2.2, JC_ST[1] - 2.6, z - 0.2), None, lens0=30)
        elif name == "concentra":
            tarima(f0, "determined")
            postura(jc, f0, "decidido", dur=10)
            jc.face(T(49.3), "angry")
            z = head_z(JC_ST)
            cam.shot(f0, f1, (JC_ST[0], JC_ST[1] - 3.0, z), (JC_ST[0], JC_ST[1], z), (JC_ST[0], JC_ST[1] - 1.7, z), None, lens0=40)
        elif name == "ridicula":  # LA cara
            tarima(f0, "angry", "determined")
            jc.face(T(50.9), "wow")
            key(jc.head, "scale", T(50.85), (1, 1, 1))
            key(jc.head, "scale", T(51.0), (0.72, 1.0, 1.55))
            key(jc.head, "rotation_euler", T(50.85), (0, 0, 0))
            key(jc.head, "rotation_euler", T(51.0), (0, 0.5, 0))
            jc.arms(T(50.9), "out", dur=3)
            key(jc.hips[0], "rotation_euler", T(50.9), (0, 0, 0))
            key(jc.hips[0], "rotation_euler", T(51.05), (-0.9, 0, 0.4))
            key(jc.root, "rotation_euler", T(50.9), 0.0, index=1)
            key(jc.root, "rotation_euler", T(51.05), -0.15, index=1)
            z = head_z(JC_ST)
            cam.shot(f0, T(50.9), (JC_ST[0], JC_ST[1] - 1.9, z), (JC_ST[0], JC_ST[1], z), (JC_ST[0], JC_ST[1] - 1.75, z), None, lens0=40)
            cam.shot(T(50.9), f1, (JC_ST[0] + 0.1, JC_ST[1] - 2.7, z - 0.25), (JC_ST[0], JC_ST[1], z - 0.3),
                     (JC_ST[0] + 0.1, JC_ST[1] - 2.4, z - 0.25), None, lens0=32)
            cam.shake(T(50.9), T(51.1), 0.03)
        # ============================== EL GIRO
        elif name == "serio_tiembla":
            tarima(f0, "wow", "determined")
            serio.face(T(54.0), "hum")
            key(serio.root, "rotation_euler", f0, 0.0, index=1)
            for k in range(8):
                key(serio.root, "rotation_euler", f0 + 2 + k * 3, 0.025 * (-1) ** k, index=1)
            z = head_z(SE_ST, 1.12)
            cam.shot(f0, f1, (SE_ST[0] - 0.4, SE_ST[1] - 2.2, z), (SE_ST[0], SE_ST[1], z + 0.05), (SE_ST[0] - 0.3, SE_ST[1] - 1.9, z), None, lens0=40)
        elif name == "serio_estalla":
            tarima(f0, "wow", "hum")
            serio.face(T(55.8), "laugh")
            serio.arms(T(55.9), "out", dur=4)
            f = T(55.9)
            k = 0
            while f < f1:
                key(serio.root, "rotation_euler", f, 0.32 if k % 2 else 0.12, index=0)
                f += 4
                k += 1
            serio.talk(lines["d02"][0], lines["d02"][1], expr_after="laugh")
            cam.shot(f0, f1, (SE_ST[0] - 1.6, SE_ST[1] - 4.2, ST + 2.0), (SE_ST[0] - 0.2, SE_ST[1], ST + 2.0),
                     (SE_ST[0] - 1.2, SE_ST[1] - 3.3, ST + 1.9), None, lens0=28)
            cam.shake(T(56.0), T(57.6), 0.02)
        elif name == "pueblo_shock":
            tarima(f0, "wow", "laugh")
            for k, g_ in enumerate(gente):
                g_.place(f0, (96.0 + (k % 5) * 2.0, 2.6 - (k // 5) * 1.6, 0), yaw=YAW_Y + random.Random(k).uniform(-0.3, 0.3))
                g_.face(f0, "wow")
                g_.arms(f0 + k, "stop", dur=5)
            vale.place(f0, (100.0, 1.4, 0), yaw=YAW_Y)
            vale.face(f0, "wow")
            f = f0
            k = 0
            while f < f1:
                key(serio.root, "rotation_euler", f, 0.3 if k % 2 else 0.1, index=0)
                f += 4
                k += 1
            cam.shot(f0, f1, (100.0, -2.2, 3.0), (100.6, 6.0, 2.0), (100.0, -1.4, 2.8), None, lens0=22)
        elif name == "sombrero_cae":
            serio.place(f0, SE_ST, yaw=-0.1)
            serio.face(f0, "laugh")
            key(serio.root, "rotation_euler", f0, 0.3, index=0)
            key(serio.root, "rotation_euler", T(60.0), 0.5, index=0)
            cam.shot(f0, f1, (SE_ST[0] - 1.0, SE_ST[1] - 3.6, ST + 2.6), (SE_ST[0], SE_ST[1], ST + 2.6),
                     (SE_ST[0] - 0.9, SE_ST[1] - 3.3, ST + 2.4), (SE_ST[0] + 0.4, SE_ST[1] - 0.2, ST + 1.8), lens0=26)
        elif name == "frasco":  # 40 años de risas guardadas
            serio.place(f0, SE_ST, yaw=0.0)
            serio.face(f0, "laugh")
            key(serio.root, "rotation_euler", f0, 0.0, index=0)
            z = ST + 2.0 * 1.12 + 0.35 * 1.12 + 0.5
            cam.shot(f0, f1, (SE_ST[0] + 0.3, SE_ST[1] - 3.0, z + 0.2), (SE_ST[0], SE_ST[1], z),
                     (SE_ST[0] + 0.15, SE_ST[1] - 2.0, z + 0.1), (SE_ST[0], SE_ST[1], z + 0.4), lens0=34)
        # ============================== LLUEVEN MONEDAS
        elif name == "lluvia":
            tarima(f0, "wow", "laugh")
            jc.arms(T(65.8), "up", dur=6)
            jc.face(T(65.9), "laugh")
            publico(f0, f1, n=10, y0=1.6, faces=("wow", "laugh"), cheer=True)
            vale.place(f0, (100.2, 2.4, 0), yaw=YAW_Y)
            vale.cheer(f0, f1)
            cam.shot(f0, f1, (100.0, -6.0, 1.0), (100.0, 2.0, 3.0), (100.0, -5.2, 1.2), (100.0, 2.0, 2.4), lens0=20)
        elif name == "banco_lleno":
            for k in range(3):
                gente[k].place(f0, (91.0 + k * 0.9, -4.0 + k * 0.6, 0), yaw=YAW_MX + 0.4)
                gente[k].face(f0, "wow")
            cam.shot(f0, f1, (96.4, -0.6, 2.4), (87.6, -2.0, 3.8), (95.6, -0.9, 2.3), (87.6, -2.0, 4.0), lens0=24)
            cam.shake(T(67.8), T(68.6), 0.02)
        elif name == "banco_revienta":
            for k in range(3):
                g_ = gente[k]
                p = (91.0 + k * 0.9, -4.0 + k * 0.6, 0)
                g_.move(f0 + 6, f1, p, (p[0] + 4.0, p[1] - 2.0, 0), gait="run")
                g_.face(f0, "wow")
            cam.shot(f0, f1, (94.6, -0.2, 1.4), (87.8, -2.0, 1.6), (95.2, 0.4, 1.3), None, lens0=22)
            cam.shake(T(68.7), T(69.3), 0.05)
        elif name == "no_vale":
            jc.place(f0, (99.4, -0.4, 0), yaw=-0.25)
            vale.place(f0, (100.6, -0.2, 0), yaw=0.25)
            jc.face(f0, "laugh")
            vale.face(f0, "laugh")
            jc.arms(f0, "up", dur=5)
            vale.cheer(f0, f1)
            cam.shot(f0, f1, (100.0, -4.0, 1.3), (100.0, -0.3, 1.8), (100.0, -3.4, 1.5), None, lens0=26)
        elif name == "gratis":
            cajera.place(f0, (89.3, -2.0, -0.6), yaw=YAW_X)
            cajera.face(f0, "sheepish")
            cajera.arms(f0 + 4, "point", dur=6)
            cam.shot(f0, f1, (94.2, -3.0, 1.9), (89.6, -3.0, 1.7), (93.7, -3.0, 1.9), None, lens0=24)
        # ============================== TODOS SE RÍEN
        elif name == "pueblo_rie":
            publico(f0, f1, n=10, y0=1.2, faces=("laugh", "happy"), cheer=True)
            for k, r_ in enumerate(ricos[:3]):
                r_.place(f0, (96.2 + k * 3.6, 3.0, 0), yaw=YAW_Y + 0.2)
                r_.face(f0, "laugh")
                r_.cheer(f0, f1)
            cam.shot(f0, f1, (100.0, 7.2, 3.4), (100.0, 0.0, 1.4), (101.2, 7.2, 3.2), (100.4, 0.0, 1.4), lens0=22)
        elif name == "serio_rie":
            serio.place(f0, (101.2, 4.4, ST), yaw=-0.3)
            serio.face(f0, "laugh")
            serio.arms(f0, "out", dur=4)
            key(serio.root, "rotation_euler", f0, -0.4, index=1)
            f = f0
            k = 0
            while f < f1:
                key(serio.root, "rotation_euler", f, 0.25 if k % 2 else 0.05, index=0)
                f += 5
                k += 1
            jc.place(f0, (99.3, 4.6, ST), yaw=0.5)
            jc.face(f0, "laugh")
            cam.shot(f0, f1, (100.4, 0.8, 2.0), (101.0, 4.4, 2.3), (100.7, 1.2, 2.0), None, lens0=28)
        elif name == "vale_pregunta":
            jc.place(f0, (99.4, -0.4, 0), yaw=0.55)
            vale.place(f0, (100.6, -0.5, 0), yaw=-0.75)
            jc.face(f0, "happy")
            vale.face(f0, "neutral")
            cam.shot(f0, f1, (100.1, -3.6, 2.0), (100.0, -0.4, 2.0), (100.1, -3.2, 2.0), None, lens0=30)
        elif name == "cero":
            jc.place(f0, (102.6, 5.6, ST), yaw=-0.2)
            jc.face(f0, "proud")
            postura(jc, f0, "alegre", dur=8)
            cam.shot(f0, f1, (102.2, 1.6, 2.4), (103.6, 6.6, 2.6), (102.4, 2.1, 2.5), None, lens0=26)
        # ============================== EL PUEBLO DE AL LADO (bucle)
        elif name == "pueblo_lado":
            jc.move(f0, f1, (194.4, -6.0, 0), (194.5, -1.2, 0), gait="walk")
            jc.face(f0, "proud")
            cam.follow(f0, f1, jc.root, (3.2, -2.4, 1.6), look_offset=(-0.3, 1.6, 1.6), step=6)
        elif name == "jc_rie":
            jc.place(f0, (194.6, -0.6, 0), yaw=YAW_X - 0.3)
            jc.face(f0, "smile")
            jc.face(T(85.55), "laugh")
            key(jc.root, "rotation_euler", T(85.6), 0.0, index=0)
            key(jc.root, "rotation_euler", T(85.8), -0.15, index=0)
            key(jc.root, "rotation_euler", T(86.2), 0.08, index=0)
            cam.shot(f0, f1, (197.6, -1.6, 2.0), (194.6, -0.6, 2.0), (197.2, -1.4, 2.0), None, lens0=34)
        elif name == "cling_final":
            jc.place(f0, (194.6, -0.4, 0), yaw=YAW_X - 0.2)
            jc.face(f0, "laugh")
            jc.face(T(87.35), "wow")
            jc.arms(T(87.35), "stop", dur=4)
            jc.look(T(87.5), yaw=0.35, pitch=0.2, dur=6)
            cam.shot(f0, f1, (197.4, -1.1, 2.05), (194.6, -0.4, 2.15), (197.0, -1.0, 2.08), None, lens0=40)

    # ---------------- vida, gestos y boca
    for a in (jc, vale, serio, cajera, maestra, juez):
        vida(a, 0.8, f_end=END)
    for ex in ricos + gente:
        vida(ex, 0.6, f_end=END)
    who = {"v": vale, "d": serio, "c": cajera}
    for lid, (a0, a1) in lines.items():
        a = who.get(lid[0])
        if a is None:
            continue
        if lid == "d02":
            continue
        a.talk(a0, a1, expr_after={"v": "happy", "d": "determined", "c": "neutral"}[lid[0]])
        gestos(a, [(a0, a1)], energy=1.0 if lid[0] == "v" else 0.6)
    for a in todos:
        a.blinks(1, END)
    RB.bake_all(END)
    return END
