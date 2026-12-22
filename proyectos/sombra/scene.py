"""Mi sombra se fue de vacaciones — escena.
Sets: calle (0,0) · cuarto (100,0) · patio del colegio (200,0) · parque y puente (300,0) · estación (400,0) · techos (500,0)"""
import json, math, os, random
import bpy
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_feria as FE
import isla_mascota as M
import isla_sombra as S
from isla_vida import vida, gestos, postura, camara_viva, mecer, flotar, titilar, polvo, rebote

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
CALLE, CUARTO, PATIO, PARQUE, EST, TECHOS = (0, 0, 0), (100, 0, 0), (200, 0, 0), (300, 0, 0), (400, 0, 0), (500, 0, 0)
SHOTS = [
    (0.0, 2.6, "hook_bus"), (2.6, 4.4, "hook_reloj"), (4.4, 6.5, "hook_nico"), (6.5, 8.9, "cuarto"), (8.9, 11.9, "nota"),
    (11.9, 14.6, "escondidas"), (14.6, 17.3, "pili_copia"), (17.3, 19.8, "profe"), (19.8, 21.2, "directora"), (21.2, 23.1, "perro"),
    (23.1, 25.0, "pili_ayudo"), (25.0, 28.8, "nico_no"), (28.8, 32.5, "experta"), (32.5, 35.8, "parque"), (35.8, 37.0, "techos"),
    (37.0, 38.9, "puente"), (38.9, 41.0, "reloj_540"), (41.0, 44.3, "estacion"), (44.3, 46.7, "gafas"), (46.7, 48.5, "la_mia"),
    (48.5, 52.4, "sombrita"), (52.4, 55.1, "pili_ey"), (55.1, 57.2, "culpable"), (57.2, 61.0, "entendi"), (61.0, 63.3, "mira_pili"),
    (63.3, 65.6, "reloj_558"), (65.6, 67.0, "arranca"), (67.0, 69.6, "idea"), (69.6, 72.0, "baile_feo"), (72.0, 74.0, "pili_baila"),
    (74.0, 77.6, "bajan"), (77.6, 80.0, "seis"), (80.0, 84.6, "caminan"), (84.6, 88.84, "final"),
]
YAW_X = math.pi / 2     # mirando hacia +X
YAW_MX = -math.pi / 2   # mirando hacia -X
YAW_Y = math.pi         # mirando hacia +Y
BUS0 = (400.8, 2.0, 0.0)
DOOR = lambda by: (399.0, by - 4.0, 0.3)  # punto del andén frente a la puerta del bus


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
    cd.dof.aperture_fstop = 3.2
    camara_viva(cam)
    vs = scene().view_settings
    amb = sky.amb.inputs["Strength"]
    ambc = sky.amb.inputs["Color"]
    els = sky.ramp.color_ramp.elements
    sun = sky.sun

    def light(f, exp, energy, sun_col, a, col, hor, zen, rot):
        vs.exposure = exp
        vs.keyframe_insert("exposure", frame=f)
        sun.data.energy = energy
        sun.data.keyframe_insert("energy", frame=f)
        sun.data.color = rgb(sun_col)
        sun.data.keyframe_insert("color", frame=f)
        sun.rotation_euler = tuple(math.radians(v) for v in rot)
        sun.keyframe_insert("rotation_euler", frame=f)
        amb.default_value = a
        amb.keyframe_insert("default_value", frame=f)
        ambc.default_value = (*rgb(col), 1)
        ambc.keyframe_insert("default_value", frame=f)
        try:
            els[0].color = (*rgb(hor), 1)
            els[0].keyframe_insert("color", frame=f)
            els[1].color = (*rgb(zen), 1)
            els[1].keyframe_insert("color", frame=f)
        except Exception:
            pass

    dia = lambda f: light(f, 0.0, 4.4, "#fff1d6", 0.8, "#a8d8ff", "#d4f1ff", "#3a8fe8", (42, 10, 35))
    tarde = lambda f: light(f, 0.05, 3.4, "#ffc28a", 0.66, "#ffd2b0", "#ffc08a", "#5b7fd6", (60, 8, 20))
    ocaso = lambda f: light(f, 0.05, 6.5, "#ffa060", 0.32, "#ffb89a", "#ff9a5a", "#4b3f9e", (70, 0, 180))

    # ---------------- escenarios
    FE.calle_poderes("calle", CALLE)
    C.bedroom("cuarto", CUARTO)
    _, recreo, bandera, _b = M.patio("patio", PATIO)
    S.parque_puente("parque", PARQUE)
    tch, tops = S.techos("techos", TECHOS)
    box("techos_suelo", (120, 120, 0.1), (TECHOS[0] + 8, 0, -0.06), LK.grass("#7ccf4a", "#4fae3a"))
    for k in range(6):
        C.tree(f"techos_arbol{k}", (TECHOS[0] - 2 + k * 4.2, -7.5, 0), h=4.2, seed=k)
    S.estacion("est", EST)
    arbol_esc = C.tree("arbol_escondite", (206.0, 0.0, 0), h=3.4, s=1.25, seed=2)
    pelota = sphere("pelota", 0.22, (203.5, 5.5, 0.22), LK.plastic("#ff4f7b", 0.3), seg=16)
    nota = S.nota("nota", (CUARTO[0] + 1.8, 1.9, 0.77), rot=(0.1, 0, 0.15))
    reloj, horas = S.reloj("reloj", (395.5, -9.6, 3.0), ["5:40", "5:58", "6:00"])
    bus = S.Autobus("bus", BUS0)
    perro = S.perro("perro", FAR)
    huellas_p = S.huellas("huella_parque", (300.4, -16.0, 0.02), (300.5, -3.0, 0.02), n=16)
    huellas_r = S.huellas("huella_rio", (294.0, 4.4, 0.05), (301.5, 4.4, 0.05), n=10)
    polvo("polvo_cuarto", (CUARTO[0], 0.5, 1.4), size=(6, 4, 2.2), n=30)
    polvo("polvo_est", (EST[0] - 4, -4, 2.5), size=(14, 14, 4), n=50, color=(1.0, 0.82, 0.6))
    for k in range(4):
        FE.globo(f"globo_est{k}", (391.0 + k * 0.4, -12.5 + k * 0.3, 0.3), ("#ff4f7b", "#4fd1ff", "#ffd23f", "#06d6a0")[k])
    mecer(bandera, 0.12, 30)

    # ---------------- elenco
    nico = R2.make("nico", FAR, name="Nico")
    pili = R2.make("pili", FAR, scale=0.74, name="Pili")
    profe = R2.make("profe", FAR, name="Profe")
    dire = R2.make("directora", FAR, name="Directora")
    ninos = [R2.make_extra(i, FAR) for i in range(6)]
    for n_ in ninos:
        n_.root.scale = (0.85,) * 3
    s_nico = S.make_sombra("nico", "SombraNico", seed=1)
    s_pili = S.make_sombra("pili", "SombraPili", scale=0.74, duck=True, suitcase=False)
    sombras = [S.sombra_extra(i) for i in range(12)]
    en_bus = [S.sombra_extra(20 + i, scale=0.9) for i in range(6)]
    for k, sb in enumerate(en_bus):  # pasajeros que saludan por la ventana (van pegados al bus)
        sb.root.parent = bus.root
        sx, sy, sz = bus.seats[[0, 3, 5, 6, 9, 11][k]]
        sb.root.location = (sx * 1.25, sy, sz - 0.55)
        sb.root.rotation_euler = (0, 0, YAW_MX if sx < 0 else YAW_X)
        key(sb.root, "scale", 1, (0.9,) * 3, interp="CONSTANT")
    reales = [nico, pili, profe, dire] + ninos
    S.sin_sombra(reales, 1, on=False)
    perro_objs = [o for o in bpy.data.objects if o.name.startswith("perro") and o.type == "MESH"]
    for o in perro_objs:
        o.visible_shadow = False
        o.keyframe_insert("visible_shadow", frame=1)
    for name in ("nico", "pili"):
        pass
    cast = (nico, pili, profe, dire, s_nico, s_pili)
    todos = cast + tuple(ninos) + tuple(sombras)
    BASE = {a: tuple(a.root.scale) for a in todos}

    def park(f, keep=()):
        for a in todos:
            if a not in keep:
                a.place(f, FAR)
        key(perro.root, "location", f, FAR, interp="CONSTANT")

    def legs_rest(f):
        for a in todos:
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=1, interp="CONSTANT")
            key(a.root, "scale", f, BASE[a], interp="CONSTANT")

    def fila(f, by=2.0, start=0):
        """Las sombras hacen fila en el andén hacia la puerta del bus (mirando a +Y)."""
        for k, sb in enumerate(sombras):
            j = k + start
            x = 396.9 + (0.55 if j % 2 else 0.0)
            sb.place(f, (x, by - 6.9 - j * 1.05, 0.3), yaw=YAW_Y + (0.25 if j % 2 else -0.15))

    fr = {name: (F(t0), F(t1)) for t0, t1, name in SHOTS}
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "timeline.json")) else None
    lines = {l["id"]: (l["f0"] + 1, l["f1"] + 1) for l in (tl["lines"] if tl else [])}
    T = F

    S.aparecer(huellas_p, T(33.0), every=4)
    S.aparecer(huellas_r, T(37.0), every=3)
    key(nota, "location", 1, (CUARTO[0] + 1.8, 1.9, 0.77), interp="CONSTANT")
    key(bus.root, "location", 1, BUS0, interp="CONSTANT")
    key(bus.door, "scale", 1, (1, 1, 1), interp="CONSTANT")
    mostrar = S.mostrar

    legs_rest(1)
    for name, (f0, f1) in fr.items():
        park(f0)
        legs_rest(f0)
        for a in todos:
            a.arms(f0, "rest", dur=0)
            postura(a, f0 - 1, "neutral", dur=1)
        if name in ("hook_bus", "hook_reloj", "hook_nico") or f0 >= F(38.9) and f0 < F(77.6):
            tarde(f0)
        elif f0 >= F(77.6):
            ocaso(f0)
        else:
            dia(f0)

        if name == "hook_bus":  # flash-forward: mi sombra se va en el bus de vacaciones
            key(bus.root, "location", f0, BUS0, interp="CONSTANT")
            s_nico.place(f0, (398.4, -2.6, 0.3), yaw=yaw_to((398.4, -2.6), (394.6, -10.0)))
            s_nico.face(f0, "grin")
            S.saludar(s_nico, f0 + 3, f1)
            nico.place(f0, (394.6, -8.0, 0.3), yaw=yaw_to((394.6, -8.0), (394.2, -10.2)) + 0.45)
            nico.face(f0 + 1, "wow")
            nico.arms(f0 + 4, "out", dur=6)
            nico.look(f0 + 10, yaw=0.9, dur=10)
            fila(f0, start=3)
            cam.shot(f0, f1, (394.2, -10.2, 1.8), (397.0, -4.4, 1.7), (394.3, -9.8, 1.8), (397.1, -4.2, 1.7), lens0=22)
        elif name == "hook_reloj":
            mostrar(horas, f0, "5:58")
            cam.shot(f0, f1, (395.5, -12.6, 3.0), (395.5, -9.6, 2.95), (395.5, -11.9, 3.0), None, lens0=30)
            cam.shake(T(3.3), T(3.6), 0.02)
        elif name == "hook_nico":
            nico.place(f0, (395.0, -7.2, 0.3), yaw=0.0)
            nico.face(f0, "worried")
            postura(nico, f0 + 2, "miedo", dur=8)
            nico.look(T(5.2), yaw=0.35, dur=6)
            cam.shot(f0, f1, (395.05, -9.3, 2.35), (395.0, -7.2, 2.2), (395.05, -8.7, 2.33), None, lens0=34)
        elif name == "cuarto":
            nico.place(f0, (CUARTO[0] + 1.0, 1.1, 0), yaw=YAW_X - 0.3)
            nico.face(f0, "sleep")
            nico.face(T(7.0), "neutral")
            nico.look(T(7.3), yaw=-0.3, pitch=-0.35, dur=8)
            nico.face(T(7.8), "wow")
            nico.arms(T(8.0), "reach", dur=6)
            cam.shot(f0, f1, (CUARTO[0] - 1.0, -2.5, 1.95), (CUARTO[0] + 1.3, 1.3, 1.25), (CUARTO[0] - 0.7, -2.2, 1.9), None, lens0=22)
        elif name == "nota":
            key(nota, "location", f0, (CUARTO[0] + 1.8, 1.9, 0.77), interp="BEZIER")
            key(nota, "location", T(9.6), (CUARTO[0] + 1.45, 1.35, 1.35), interp="BEZIER")
            key(nota, "rotation_euler", f0, (0.1, 0, 0.15))
            key(nota, "rotation_euler", T(9.6), (1.25, 0, 0.0))
            key(nota, "location", f1, (CUARTO[0] + 1.45, 1.3, 1.38), interp="BEZIER")
            nico.place(f0, (CUARTO[0] + 1.45, 2.0, 0), yaw=0.0)
            nico.arms(f0, "reach", dur=0)
            nico.face(f0, "wow")
            cam.shot(f0, f1, (CUARTO[0] + 1.45, 0.3, 1.42), (CUARTO[0] + 1.45, 1.35, 1.34), (CUARTO[0] + 1.45, 0.45, 1.4), None, lens0=28)
        elif name == "escondidas":
            nico.place(f0, (206.0, 0.75, 0), yaw=0.15)
            nico.face(f0, "laugh")
            gestos(nico, [(f0, T(13.6))], energy=0.6)
            seeker = ninos[0]
            seeker.move(f0, f1, (203.0, -3.2, 0), (209.5, -3.4, 0), gait="walk")
            seeker.look(f0 + 6, yaw=0.6, dur=10)
            seeker.look(T(13.5), yaw=-0.6, dur=10)
            seeker.face(f0, "worried")
            for k, n_ in enumerate(ninos[1:4]):
                n_.place(f0, (199.5 + k * 2.2, 6.0 + k, 0), yaw=YAW_Y + k)
                n_.cycle(f0, f1, run=True)
            cam.shot(f0, f1, (209.8, -1.0, 1.75), (206.0, 0.2, 1.3), (209.4, -1.3, 1.7), None, lens0=28)
        elif name == "pili_copia":  # pista: Pili copia cada paso de Nico
            nico.place(f0, (206.0, 0.75, 0), yaw=0.15)
            pili.place(f0, (206.05, 1.65, 0), yaw=0.15)
            nico.face(f0, "laugh")
            pili.face(f0, "grin")
            for a, d in ((nico, 0), (pili, 6)):
                a.arms(f0 + 4 + d, "stop", dur=6)
                a.look(f0 + 10 + d, yaw=0.5, dur=6)
                a.arms(T(16.0) + d, "rest", dur=6)
            nico.turn(T(16.1), T(16.5), YAW_Y)
            nico.face(T(16.3), "wow")
            pili.face(T(16.4), "happy")
            cam.shot(f0, f1, (208.7, -1.0, 1.65), (206.0, 1.2, 1.25), (208.4, -0.8, 1.6), None, lens0=28)
        elif name == "profe":
            profe.move(f0, f1, (198.0, 3.8, 0), (202.2, 3.8, 0), gait="walk")
            profe.face(f0, "neutral")
            profe.look(T(18.4), pitch=-0.5, dur=8)
            profe.face(T(18.6), "wow")
            key(pelota, "location", f0, (203.2, 2.2, 0.22))
            key(pelota, "location", f1, (200.4, 2.6, 0.22))
            key(pelota, "rotation_euler", f0, (0, 0, 0))
            key(pelota, "rotation_euler", f1, (0, -9, 0))
            for k, n_ in enumerate(ninos[1:4]):
                n_.place(f0, (203.5 + k * 2.0, 8.5 + k * 1.3, 0), yaw=YAW_Y + k)
                n_.cycle(f0, f1, run=True)
            cam.shot(f0, f1, (203.4, 2.4, 0.6), (199.0, 3.8, 1.4), (204.2, 2.5, 0.65), (202.0, 3.8, 1.45), lens0=24)
        elif name == "directora":
            dire.place(f0, (203.0, 6.0, 0), yaw=0.0)
            dire.face(f0, "neutral")
            dire.look(f0 + 2, pitch=-0.55, dur=6)
            dire.face(T(20.4), "wow")
            dire.arms(T(20.4), "out", dur=6)
            cam.shot(f0, f1, (203.0, 3.2, 1.8), (203.0, 6.0, 1.6), (203.0, 3.5, 1.78), None, lens0=28)
        elif name == "perro":
            key(perro.root, "location", f0, (-5.6, -3.0, 0))
            key(perro.root, "rotation_euler", f0, (0, 0, math.pi), interp="CONSTANT")
            key(perro.root, "location", T(22.3), (-5.6, 0.4, 0), interp="BEZIER")
            perro.trot(f0, T(22.3))
            perro.wag(f0, T(22.3))
            key(perro.head, "rotation_euler", T(22.3), (0, 0, 0))
            key(perro.head, "rotation_euler", T(22.6), (-0.5, 0, 2.6))
            key(perro.tail, "rotation_euler", T(22.6), (0, 0, 0))
            cam.follow(f0, f1, perro.root, (1.1, 1.9, 0.45), look_offset=(0, 0.1, 0.55), step=4)
        elif name == "pili_ayudo":
            nico.place(f0, (-5.6, 3.2, 0), yaw=0.0)
            nico.move(f0, f0 + 12, (-5.6, 3.4, 0), (-5.6, 3.0, 0), gait="walk")
            nico.face(f0, "sad")
            key(pili.root, "location", f0, (-7.6, 2.0, 0), interp="BEZIER")
            key(pili.root, "rotation_euler", f0, YAW_Y - 0.6, index=2, interp="CONSTANT")
            key(pili.root, "location", f0 + 8, (-6.2, 2.0, 0.55), interp="BEZIER")
            key(pili.root, "location", f0 + 14, (-6.0, 2.0, 0), interp="BEZIER")
            pili.arms(f0 + 6, "up", dur=5)
            pili.face(f0, "happy")
            pili.arms(f0 + 20, "out", dur=6)
            nico.face(f0 + 14, "wow")
            cam.shot(f0, f1, (-4.0, -0.9, 1.35), (-5.8, 2.6, 1.15), (-4.2, -0.5, 1.33), None, lens0=28)
        elif name == "nico_no":
            nico.move(f0, f1, (-5.6, 9.6, 0), (-5.6, 5.4, 0), gait="walk")
            pili.move(f0 + 8, f1, (-5.6, 10.6, 0), (-5.6, 6.4, 0), gait="walk")
            nico.face(f0, "angry")
            pili.face(f0, "grin")
            gestos(nico, [(f0 + 4, T(28.4))], energy=1.1)
            cam.shot(f0, f1, (-2.5, 8.4, 1.5), (-5.7, 9.6, 1.2), (-2.5, 4.6, 1.5), (-5.7, 5.8, 1.2), lens0=24)
        elif name == "experta":
            pili.place(f0, (-5.6, -1.2, 0), yaw=0.0)
            nico.place(f0, (-6.7, 0.4, 0), yaw=-0.35)
            pili.face(f0, "proud")
            postura(pili, f0, "alegre", dur=6)
            pili.arms(T(29.1), "up", dur=6)
            pili.arms(T(30.2), "out", dur=6)
            pili.jump(T(29.0), height=0.35, dur=10)
            nico.face(f0, "sheepish")
            nico.look(T(31.0), yaw=-0.5, pitch=0.25, dur=10)
            cam.shot(f0, f1, (-5.1, -3.9, 1.05), (-5.75, -0.9, 1.05), (-5.2, -3.4, 1.05), None, lens0=30)
        elif name == "parque":
            pili.move(f0, f1, (300.45, -17.0, 0), (300.5, -5.0, 0), gait="walk")
            key(pili.root, "rotation_euler", f0 + 2, 0.32, index=0, interp="CONSTANT")
            pili.look(f0, pitch=-0.5, dur=4)
            pili.face(f0, "determined")
            nico.move(f0, f1, (300.2, -19.4, 0), (300.2, -7.6, 0), gait="walk")
            nico.face(f0, "wow")
            cam.follow(f0, f1, pili.root, (1.0, 3.6, 0.85), look_offset=(-0.1, -0.8, 0.6), step=6)
        elif name == "techos":
            z0, z1, z2 = tops[0][2] + 0.2, tops[1][2] + 0.2, tops[2][2] + 0.2
            path = [(T(35.8), 499.0, z0), (T(36.25), 502.2, z0), (T(36.45), 503.0, z1 + 0.9), (T(36.65), 504.0, z1), (T(37.0), 507.0, z1)]
            for a, d, yy in ((pili, 0, -0.6), (nico, -1.6, 0.6)):
                a.place(f0, (path[0][1] + d, yy, path[0][2]), yaw=YAW_X)
                for t, x, z in path:
                    key(a.root, "location", t, (x + d, yy, z), interp="BEZIER")
                a.cycle(f0, f1, run=True)
                a.face(f0, "determined")
            cam.follow(f0, f1, pili.root, (0.4, -4.0, 0.9), look_offset=(-0.6, 0.4, 0.9), step=3)
        elif name == "puente":
            pili.place(f0, (298.4, 4.45, 0), yaw=YAW_X)
            pili.move(f0, T(37.9), (298.4, 4.45, 0), (299.8, 4.45, 0), gait="walk")
            pili.arms(T(38.0), "point", dur=5)
            pili.face(f0, "happy")
            nico.move(f0, T(38.2), (296.8, 4.2, 0), (298.2, 4.2, 0), gait="walk")
            nico.face(f0, "wow")
            cam.shot(f0, f1, (293.4, 2.9, 1.45), (299.4, 4.5, 1.6), (293.9, 3.0, 1.45), (299.9, 4.5, 1.6), lens0=24)
        elif name == "reloj_540":
            mostrar(horas, f0, "5:40")
            fila(f0)
            nico.move(f0, f1, (394.0, -16.0, 0.3), (394.4, -11.8, 0.3), gait="run")
            pili.move(f0, f1, (395.0, -16.8, 0.3), (395.4, -12.4, 0.3), gait="run")
            cam.shot(f0, f1, (395.3, -13.4, 2.3), (395.5, -9.6, 3.0), (395.3, -13.0, 2.4), (395.5, -9.6, 2.95), lens0=26)
        elif name == "estacion":
            fila(f0)
            mostrar(horas, f0, "5:40")
            for k, sb in enumerate(sombras):
                sb.face(f0, "grin" if k % 3 else "happy")
            s_nico.place(f0, (397.3, -2.4, 0.3), yaw=YAW_Y)
            s_pili.place(f0, (396.6, -2.9, 0.3), yaw=YAW_Y)
            nico.place(f0, (394.0, -11.6, 0.3), yaw=YAW_Y - 0.3)
            pili.place(f0, (395.0, -12.0, 0.3), yaw=YAW_Y - 0.3)
            nico.face(f0, "wow")
            cam.shot(f0, f1, (392.2, -15.2, 3.4), (397.5, -4.0, 1.5), (392.6, -14.2, 3.1), (397.5, -3.6, 1.5), lens0=24)
        elif name == "gafas":
            fila(f0)
            for k, sb in enumerate(sombras[:5]):
                sb.face(f0, "grin" if k % 2 else "smile")
            sombras[1].arms(T(45.0), "reach", dur=6)
            sombras[1].arms(T(45.8), "rest", dur=6)
            sombras[2].look(T(45.2), yaw=0.6, dur=8)
            cam.shot(f0, f1, (395.0, -4.0, 1.75), (397.2, -8.2, 1.55), (395.3, -4.6, 1.72), (397.2, -8.4, 1.55), lens0=30)
        elif name == "la_mia":
            fila(f0)
            s_nico.place(f0, (397.3, -2.4, 0.3), yaw=yaw_to((397.3, -2.4), (395.6, -4.2)))
            s_nico.face(f0, "proud")
            s_nico.arms(T(47.2), "point", dur=5)
            s_nico.arms(T(48.0), "rest", dur=5)
            s_pili.place(f0, (396.6, -2.9, 0.3), yaw=yaw_to((396.6, -2.9), (395.6, -4.2)))
            cam.shot(f0, f1, (395.6, -4.2, 2.05), (397.3, -2.4, 1.95), (395.8, -3.9, 2.03), None, lens0=34)
        elif name == "sombrita":
            fila(f0)
            ys = yaw_to((396.6, -2.9), (395.5, -4.3))
            s_nico.place(f0, (397.3, -2.4, 0.3), yaw=yaw_to((397.3, -2.4), (395.6, -4.2)))
            s_nico.face(f0, "smile")
            s_pili.place(f0, (396.6, -2.9, 0.3), yaw=ys)
            s_pili.face(f0, "happy")
            S.bailar(s_pili, T(50.5), T(52.2), feo=False, yaw=ys)
            cam.shot(f0, f1, (395.6, -4.2, 2.0), (397.3, -2.4, 1.9), (395.5, -4.3, 1.6), (396.6, -2.9, 1.3), lens0=32, lens1=30)
        elif name == "pili_ey":
            fila(f0, start=1)
            s_pili.place(f0, (396.6, -2.9, 0.3), yaw=yaw_to((396.6, -2.9), (395.3, -5.0)))
            s_nico.place(f0, (397.3, -2.4, 0.3), yaw=YAW_Y + 0.9)
            pili.place(f0, (395.3, -5.0, 0.3), yaw=yaw_to((395.3, -5.0), (396.6, -2.9)))
            pili.face(f0, "shout")
            pili.arms(f0 + 2, "out", dur=4)
            pili.jump(T(52.5), height=0.3, dur=10)
            pili.face(T(54.2), "angry")
            cam.shot(f0, f1, (397.7, -2.7, 1.55), (395.3, -5.0, 1.05), (397.6, -2.85, 1.52), None, lens0=28)
        elif name == "culpable":
            fila(f0, start=1)
            s_pili.place(f0, (396.6, -2.9, 0.3), yaw=yaw_to((396.6, -2.9), (395.3, -5.0)))
            s_pili.face(f0, "sheepish")
            s_pili.arms(f0 + 4, "out", dur=6)
            s_pili.look(f0 + 10, yaw=0.4, pitch=-0.3, dur=8)
            s_nico.place(f0, (397.3, -2.4, 0.3), yaw=YAW_Y + 0.9)
            s_nico.face(f0, "wow")
            pili.place(f0, (395.3, -5.0, 0.3), yaw=yaw_to((395.3, -5.0), (396.6, -2.9)))
            cam.shot(f0, f1, (395.55, -4.7, 1.55), (396.6, -2.9, 1.4), (395.7, -4.45, 1.52), None, lens0=30)
        elif name == "entendi":
            nico.place(f0, (394.4, -5.6, 0.3), yaw=YAW_Y + 0.5)
            nico.face(f0, "worried")
            postura(nico, T(57.8), "pensativo", dur=10)
            nico.face(T(59.4), "sad")
            cam.shot(f0, f1, (393.25, -3.75, 2.2), (394.4, -5.6, 2.15), (393.4, -4.0, 2.18), None, lens0=36)
        elif name == "mira_pili":
            nico.place(f0, (394.4, -5.6, 0.3), yaw=YAW_Y + 0.5)
            pili.place(f0, (395.3, -5.0, 0.3), yaw=yaw_to((395.3, -5.0), (396.6, -2.9)))
            nico.turn(f0 + 4, f0 + 12, yaw_to((394.4, -5.6), (395.3, -5.0)))
            nico.look(f0 + 8, pitch=-0.3, dur=8)
            nico.face(f0 + 12, "smile")
            pili.face(f0, "angry")
            pili.turn(f0 + 10, f0 + 18, yaw_to((395.3, -5.0), (394.4, -5.6)))
            pili.face(f0 + 18, "wow")
            cam.shot(f0, f1, (393.4, -3.1, 1.65), (394.85, -5.3, 1.35), (393.55, -3.3, 1.63), None, lens0=28)
        elif name == "reloj_558":
            mostrar(horas, f0, "5:58")
            key(bus.door, "scale", T(64.6), (1, 1, 1))
            key(bus.door, "scale", T(64.9), (1, 0.05, 1))
            cam.shot(f0, f1, (395.5, -12.4, 3.0), (395.5, -9.6, 2.95), (395.5, -11.6, 3.0), None, lens0=30)
            cam.shake(T(64.6), T(65.0), 0.02)
        elif name == "arranca":
            key(bus.root, "location", f0, BUS0, interp="BEZIER")
            key(bus.root, "location", T(71.0), (BUS0[0], -3.0, 0), interp="BEZIER")
            for k, sb in enumerate(en_bus):
                S.saludar(sb, f0 + k * 2, f1)
                sb.face(f0, "happy")
            cam.shot(f0, f1, (397.6, -15.5, 2.1), (400.8, -3.0, 2.3), (397.8, -15.0, 2.1), None, lens0=26)
        elif name == "idea":
            nico.place(f0, (395.2, -4.4, 0.3), yaw=YAW_X - 0.4)
            nico.move(f0 + 6, f0 + 26, (395.2, -4.4, 0.3), (396.0, -4.8, 0.3), gait="walk")
            nico.face(f0, "determined")
            postura(nico, f0 + 2, "decidido", dur=8)
            pili.place(f0, (394.3, -4.0, 0.3), yaw=YAW_X)
            pili.face(f0, "worried")
            cam.shot(f0, f1, (397.2, -8.2, 0.95), (395.7, -4.6, 1.6), (397.1, -7.8, 1.0), None, lens0=26)
        elif name in ("baile_feo", "pili_baila"):
            nico.place(f0, (396.0, -4.8, 0.3), yaw=-0.23)
            pili.place(f0, (394.7, -4.4, 0.3), yaw=-0.35)
            S.bailar(nico, f0 + 2, f1, feo=True, seed=3, yaw=-0.23)
            nico.face(f0, "grin")
            if name == "baile_feo":
                pili.face(f0, "laugh")
                gestos(pili, [(f0, f1)], energy=1.2)
                cam.shot(f0, f1, (395.2, -8.9, 1.55), (395.6, -4.7, 1.3), (395.3, -8.5, 1.5), None, lens0=24)
            else:
                pili.face(f0, "happy")
                S.bailar(pili, f0 + 3, f1, feo=False, seed=5, yaw=-0.35)
                cam.shot(f0, f1, (394.5, -9.1, 1.3), (395.3, -4.6, 1.2), (394.6, -8.7, 1.3), None, lens0=22)
        elif name == "bajan":
            key(bus.root, "location", f0, (BUS0[0], -3.0, 0), interp="CONSTANT")
            key(bus.door, "scale", f0, (1, 1, 1), interp="CONSTANT")
            nico.place(f0, (396.0, -4.8, 0.3), yaw=-0.23)
            pili.place(f0, (394.7, -4.4, 0.3), yaw=-0.35)
            S.bailar(nico, f0, f1, feo=True, seed=7, yaw=-0.23)
            S.bailar(pili, f0, f1, feo=False, seed=8, yaw=-0.35)
            nico.face(f0, "laugh")
            pili.face(f0, "laugh")
            door = DOOR(-3.0)
            for k, sb in enumerate(sombras):
                t0 = f0 + 6 + k * 6
                tgt = (395.0 + (k % 4) * 1.15, -12.5 + (k // 4) * 1.6, 0.3)
                if tgt[0] > 397.8:
                    tgt = (tgt[0] - 4.6, tgt[1], 0.3)
                sb.place(f0, (door[0], door[1], 0.3) if k > 2 else tgt, yaw=YAW_MX)
                if k > 2:
                    sb.place(f0, FAR)
                    sb.place(t0, (door[0], door[1], 0.3), yaw=YAW_MX)
                    sb.move(t0, t0 + 12, (door[0], door[1], 0.3), tgt, gait="walk")
                    S.bailar(sb, t0 + 12, f1, feo=bool(k % 3 == 0), seed=k, yaw=-0.3)
                else:
                    S.bailar(sb, f0 + 3, f1, feo=False, seed=k, yaw=-0.3)
                sb.face(f0, "laugh" if k % 2 else "happy")
            s_nico.place(f0, (398.0, -9.6, 0.3), yaw=-0.5)
            s_pili.place(f0, (397.4, -10.4, 0.3), yaw=-0.5)
            S.bailar(s_nico, f0 + 8, f1, feo=True, seed=11, yaw=-0.5)
            S.bailar(s_pili, f0 + 10, f1, feo=False, seed=12, yaw=-0.5)
            s_nico.face(f0, "laugh")
            s_pili.face(f0, "laugh")
            for sb in en_bus:
                key(sb.root, "scale", f0, (0.0001,) * 3, interp="CONSTANT")
            cam.shot(f0, f1, (391.8, -17.2, 3.4), (396.6, -8.6, 1.3), (392.4, -16.4, 3.1), None, lens0=24)
        elif name == "seis":
            mostrar(horas, f0, "6:00")
            key(bus.root, "location", f0, (BUS0[0], -3.0, 0), interp="CONSTANT")
            nico.place(f0, (396.0, -4.8, 0.3), yaw=-0.23)
            pili.place(f0, (394.7, -4.4, 0.3), yaw=-0.35)
            nico.face(f0, "happy")
            pili.face(f0, "laugh")
            pili.arms(T(79.0), "up", dur=5)
            T6 = T(78.7)
            for k, sb in enumerate(sombras + [s_nico, s_pili]):
                tgt = (395.0 + (k % 4) * 1.15, -12.5 + (k // 4) * 1.6, 0.3)
                if tgt[0] > 397.8:
                    tgt = (tgt[0] - 4.6, tgt[1], 0.3)
                if sb is s_nico:
                    tgt = (398.0, -9.6, 0.3)
                if sb is s_pili:
                    tgt = (397.4, -10.4, 0.3)
                sb.place(f0, tgt, yaw=-0.4)
                sb.face(f0, "happy")
                sc = BASE[sb][0]
                key(sb.root, "scale", T6 + k % 4, (sc, sc, sc))
                key(sb.root, "scale", T6 + 6 + k % 4, (sc * 1.25, sc * 1.25, 0.02))
                key(sb.root, "scale", T6 + 9 + k % 4, (0.0001, 0.0001, 0.0001), interp="CONSTANT")
            S.sin_sombra(reales, T6 + 4, on=True)
            FE  # noqa
            cam.shot(f0, T(78.5), (395.5, -12.4, 3.0), (395.5, -9.6, 2.95), (395.5, -11.9, 3.0), None, lens0=30)
            cam.shot(T(78.5), f1, (391.6, -16.0, 2.6), (396.0, -8.6, 0.9), (391.9, -15.4, 2.5), None, lens0=26)
        elif name == "caminan":
            pili.move(f0, f1, (-5.4, -9.0, 0), (-5.4, -2.6, 0), gait="walk")
            nico.move(f0, f1, (-6.1, -10.6, 0), (-6.1, -4.4, 0), gait="walk")
            pili.face(f0, "happy")
            nico.face(f0, "smile")
            cam.follow(f0, f1, pili.root, (1.6, -4.6, 2.0), look_offset=(-0.5, 4.5, 0.0), step=6)
        elif name == "final":
            pili.move(f0, f1, (-5.4, -2.6, 0), (-5.4, 2.0, 0), gait="walk")
            nico.move(f0, f1, (-6.1, -4.4, 0), (-6.1, 0.2, 0), gait="walk")
            s_nico.place(f0, (-4.7, -8.6, 0), yaw=-0.25)
            key(s_nico.root, "scale", f0, (1.2, 1.2, 0.02))
            key(s_nico.root, "scale", f0 + 10, (1.0, 1.0, 1.0))
            s_nico.face(f0, "grin")
            s_nico.arms(T(85.6), "point", dur=6)
            s_nico.face(T(86.6), "smile")
            s_nico.arms(T(87.3), "rest", dur=6)
            s_nico.look(T(87.4), yaw=0.5, dur=8)
            cam.shot(f0, f1, (-4.5, -10.9, 2.0), (-4.7, -8.6, 1.95), (-4.52, -10.6, 1.98), None, lens0=34)

    # ---------------- vida, gestos y boca
    for a in (nico, pili, profe, dire, s_nico, s_pili):
        vida(a, 0.8, f_end=END)
    for ex in ninos + sombras + en_bus:
        vida(ex, 0.6, f_end=END)
    for lid, (a0, a1) in lines.items():
        if lid[0] == "p":
            pili.talk(a0, a1, expr_after="happy")
            gestos(pili, [(a0, a1)], energy=1.1)
        elif lid == "s01":
            s_nico.talk(a0, a1, expr_after="smile")

    for idb in (scene(), scene().world.node_tree, sun):  # cambios de luz: cortes secos
        for fc in __import__("isla_lib")._fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    for l in bpy.data.lights:
        try:
            for fc in __import__("isla_lib")._fcurves(l):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
        except Exception:
            pass
    return END
