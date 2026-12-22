"""Mi superpoder es rebobinar 3 segundos — escena.
Sets: casa (0,0) · calle de los poderes (100,0) · feria al atardecer (200,0)"""
import json, math, os, random
import bpy
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_feria as FE
import isla_fx as FX
from isla_vida import vida, gestos, postura, camara_viva, mecer, flotar, titilar, polvo, rebote

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
CASA, CALLE, FER = (0, 0, 0), (100, 0, 0), (200, 0, 0)
SHOTS = [
    (0.0, 4.0, "hook_jugo"), (4.0, 6.4, "solo_tres"), (6.4, 10.2, "ciudad"), (10.2, 11.5, "sofi_pasa"), (11.5, 14.0, "dani_auto"),
    (14.0, 18.4, "dani_burla"), (18.4, 22.1, "jugo"), (22.1, 24.8, "control"), (24.8, 28.8, "chiste"),
    (28.8, 31.3, "feria"), (31.3, 33.3, "traba"), (33.3, 36.4, "cruje"), (36.4, 37.5, "suelta"), (37.5, 39.7, "dani_dentro"),
    (39.7, 41.0, "voy"), (41.0, 43.3, "despega"), (43.3, 47.0, "no_llega"), (47.0, 50.4, "rebobina"), (50.4, 55.6, "bucle"),
    (55.6, 59.8, "veinte"), (59.8, 62.8, "cuarenta"), (62.8, 66.3, "atrapa"), (66.3, 71.6, "cuantas"), (71.6, 75.9, "chistes"),
    (75.9, 83.76, "final"),
]
FACE_E = (0.0)
YAW_X = math.pi / 2     # mirando hacia +X
YAW_MX = -math.pi / 2   # mirando hacia -X
SEAT = (200.0, 8.55)    # x, y de la canasta de Dani (arriba de la rueda)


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

    def light(f, exp, sun, sun_col, a, col, hor, zen):
        vs.exposure = exp
        vs.keyframe_insert("exposure", frame=f)
        sky.sun.data.energy = sun
        sky.sun.data.keyframe_insert("energy", frame=f)
        sky.sun.data.color = rgb(sun_col)
        sky.sun.data.keyframe_insert("color", frame=f)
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

    dia = lambda f: light(f, 0.0, 4.2, "#fff1d6", 0.8, "#a8d8ff", "#d4f1ff", "#3a8fe8")
    tarde = lambda f: light(f, 0.05, 3.2, "#ffb27a", 0.65, "#ffc9a8", "#ffb27a", "#5a3f9e")

    # ---------------- escenarios
    casa = FE.casa("casa", CASA)
    FE.calle_poderes("calle", CALLE)
    fer = FE.feria("feria", FER)
    noria = fer["noria"]
    for k, fo in enumerate(fer["focos"][::3]):
        flotar(fo, 0.02, 40 + k % 7)
    polvo("polvo_casa", (CASA[0] - 1, CASA[1] + 1, 1.5), size=(6, 4, 2.4), n=35)
    polvo("polvo_feria", (FER[0], FER[1] + 2, 3), size=(18, 14, 6), n=60, color=(1.0, 0.85, 0.6))
    vaso, charco = FE.vaso("vaso", (CASA[0] - 1.15, CASA[1] + 0.45, casa["mesa_z"]))
    ctrl = FE.control_remoto("control", (CASA[0] + 1.42, CASA[1] + 2.3, 0.84))
    auto = C.car("auto_dani", FAR, yaw=YAW_X, color="#ffd23f", seed=4)
    auto.scale = (0.72, 0.72, 0.72)

    # ---------------- elenco
    mateo = R2.make("mateo", FAR, name="Mateo")
    dani = R2.make("dani", FAR, name="Dani")
    sofi = R2.make("sofi", FAR, name="Sofi")
    dani_c = R2.make("dani", (0, 0, 0), scale=0.78, name="DaniC")
    dani_c.root.parent = noria.hero
    key(dani_c.root, "scale", 1, (0.78, 0.78, 0.78), interp="CONSTANT")
    key(dani_c.root, "location", 1, (0, 0.05, -2.05), interp="CONSTANT")
    cast = (mateo, dani, sofi)
    extras = [R2.make_extra(i, FAR) for i in range(14)]

    def crowd(i):  # el público a los lados de la plaza: el centro queda libre para la cámara
        side = -1 if i % 2 else 1
        j = i // 2
        return (FER[0] + side * (4.3 + (j % 4) * 1.5), FER[1] - 4.5 + (j // 4) * 3.0 + 0.6 * (j % 2), 0)

    def park(f, keep=()):
        for a in cast + tuple(extras):
            if a not in keep:
                a.place(f, FAR)
        if auto not in keep:
            key(auto, "location", f, FAR, interp="CONSTANT")

    def legs_rest(f):
        for a in cast:
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")

    def flash(f):  # Mateo rebobina: la pulsera destella
        FE.pulsera_brilla(mateo, f)

    def vaso_cae(f0, dur=10):
        key(vaso, "rotation_euler", f0, (0, 0, 0))
        key(vaso, "rotation_euler", f0 + dur, (0, 1.45, 0))
        key(charco, "scale", f0 + dur - 3, (0.001, 0.001, 1))
        key(charco, "scale", f0 + dur + 6, (1, 0.8, 1))

    def vaso_rebobina(f0, dur=8):
        key(charco, "scale", f0, (1, 0.8, 1))
        key(charco, "scale", f0 + dur - 3, (0.001, 0.001, 1))
        key(vaso, "rotation_euler", f0, (0, 1.45, 0))
        key(vaso, "rotation_euler", f0 + dur, (0, -0.06, 0))
        key(vaso, "rotation_euler", f0 + dur + 5, (0, 0, 0))

    def volar(av, f, horizontal=True):
        key(av.root, "rotation_euler", f, 1.25 if horizontal else -0.12, index=0, interp="BEZIER")
        av.arms(f, "up", dur=4)

    # --- la canasta de Dani: la rueda gira, se traba, la canasta cruje y se suelta
    hero = noria.hero
    noria.spin(1, F(31.6), -2 * math.pi * 0.95, -0.22)
    noria.spin(F(31.6), F(32.6), -0.22, 0.0)
    key(noria.wheel, "rotation_euler", F(32.8), (0, 0.035, 0))
    key(noria.wheel, "rotation_euler", F(33.2), (0, 0.0, 0))
    top = noria.seat_world(0, 0.0)          # pivote de la canasta arriba
    TOPS = (top[0] + 0.15, top[1], top[2] - 0.35)  # después de soltarse: cuelga torcida
    for k, f in enumerate(range(F(33.4), F(36.5), 9)):  # se mece y cruje
        key(hero, "rotation_euler", f, (0, 0.07 * (1 if k % 2 else -1), 0))
    key(hero, "location", F(36.5), top, interp="BEZIER")
    key(hero, "location", F(36.75), TOPS, interp="BEZIER")
    key(hero, "rotation_euler", F(36.5), (0, 0.0, 0))
    key(hero, "rotation_euler", F(36.75), (0, 0.55, 0))
    key(hero, "rotation_euler", F(37.2), (0, 0.42, 0))
    key(hero, "rotation_euler", F(37.7), (0, 0.5, 0))

    def caer(f0, f1, z1=4.5, z0=None):
        z0 = z0 if z0 is not None else TOPS[2]
        n = 6
        for i in range(n + 1):
            s = i / n
            key(hero, "location", f0 + int((f1 - f0) * s), (TOPS[0], TOPS[1], z0 - (z0 - z1) * s * s), interp="LINEAR")

    def subir(f0, f1, z0=4.5):  # rebobinar la caída
        key(hero, "location", f0, (TOPS[0], TOPS[1], z0), interp="BEZIER")
        key(hero, "location", f1, TOPS, interp="BEZIER")

    fr = {name: (F(t0), F(t1)) for t0, t1, name in SHOTS}
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "timeline.json")) else None
    lines = {l["id"]: (l["f0"] + 1, l["f1"] + 1) for l in (tl["lines"] if tl else [])}
    T = F

    legs_rest(1)
    key(charco, "scale", 1, (0.001, 0.001, 1), interp="CONSTANT")
    for name, (f0, f1) in fr.items():
        park(f0)
        legs_rest(f0)
        for a in cast:
            a.arms(f0, "rest", dur=0)
            postura(a, f0 - 1, "neutral", dur=1)
        if f0 >= F(28.8) and f0 < F(75.9):
            tarde(f0)
            for i, ex in enumerate(extras):  # el público de la feria
                ex.place(f0, crowd(i), yaw=math.pi + 0.25 * math.sin(i * 1.7))
        else:
            dia(f0)

        if name == "hook_jugo":
            mateo.place(f0, (-1.0, 1.35, 0), yaw=0.0)
            mateo.face(f0, "wow")
            key(vaso, "rotation_euler", f0, (0, 0.55, 0))  # primer fotograma: el vaso ya se está cayendo
            key(vaso, "rotation_euler", T(0.8), (0, 1.45, 0))
            key(charco, "scale", f0, (0.2, 0.15, 1))
            key(charco, "scale", T(1.0), (1, 0.8, 1))
            mateo.arms(T(1.1), "point", dur=5)
            flash(T(1.35))
            vaso_rebobina(T(1.4), dur=12)
            mateo.face(T(2.2), "proud")
            mateo.arms(T(2.7), "rest", dur=8)
            cam.shot(f0, f1, (-0.7, -1.45, 1.7), (-1.08, 0.9, 1.45), (-0.8, -1.05, 1.62), (-1.05, 0.95, 1.4), lens0=28)
        elif name == "solo_tres":
            mateo.place(f0, (-1.0, 1.35, 0), yaw=0.0)
            mateo.face(f0, "sheepish")
            mateo.arms(f0 + 2, "out", dur=8)
            postura(mateo, f0 + 2, "cansado", dur=10)
            cam.shot(f0, f1, (-1.0, -1.3, 1.85), (-1.0, 1.35, 1.7), (-1.0, -0.9, 1.88), None, lens0=32)
        elif name == "ciudad":
            mateo.place(f0, (CALLE[0] - 1.0, -6.0, 0), yaw=0.0)
            mateo.move(f0, f1, (CALLE[0] - 1.0, -2.0, 0), (CALLE[0] - 1.0, -6.0, 0), gait="walk")
            dani.place(f0, (CALLE[0] + 1.6, -6.0, 0), yaw=0.0)
            key(auto, "location", f0, (CALLE[0] + 1.6, -8.2, 0), interp="CONSTANT")
            sofi.place(f0, (CALLE[0] - 6, 6, 6), yaw=math.atan2(11, 20))
            volar(sofi, f0)
            sofi.move(T(8.2), T(10.2), (CALLE[0] - 6, 10, 6.5), (CALLE[0] + 6, -14, 4.0), gait=None)
            FE.capa_vuela(sofi, f0, f1)
            for i, ex in enumerate(extras[:8]):
                side = -1 if i % 2 else 1
                y0 = -14 + i * 4.5
                ex.move(f0, f1, (CALLE[0] + side * 6.3, y0, 0), (CALLE[0] + side * 6.3, y0 + (3 if i % 3 else -3), 0), gait="walk")
            cam.shot(f0, f1, (CALLE[0] + 3.0, -27, 6.5), (CALLE[0], -2, 2.2), (CALLE[0] + 1.8, -17, 4.0), (CALLE[0], -3, 2.6), lens0=26)
        elif name == "sofi_pasa":
            sofi.place(f0, (CALLE[0] + 2.5, -3.0, 3.2), yaw=YAW_MX)
            volar(sofi, f0)
            sofi.move(f0, f1, (CALLE[0] + 3.5, -3.0, 3.4), (CALLE[0] - 3.5, -3.6, 3.9), gait=None)
            sofi.face(f0, "happy")
            FE.capa_vuela(sofi, f0, f1, amp=1.2)
            cam.follow(f0, f1, sofi.root, (0.4, -4.2, -0.6), look_offset=(0, 0, 0.3), step=4)
        elif name == "dani_auto":
            dani.place(f0, (CALLE[0] + 1.6, -6.0, 0), yaw=0.0)
            dani.face(f0, "determined")
            key(auto, "location", f0, (CALLE[0] + 1.6, -7.5, 0), interp="BEZIER")
            dani.arms(f0 + 4, "up", dur=10)
            key(auto, "location", T(11.9), (CALLE[0] + 1.6, -7.4, 0.2), interp="BEZIER")
            key(auto, "location", T(12.7), (CALLE[0] + 1.6, -6.0, 2.45), interp="BEZIER")
            key(auto, "rotation_euler", T(12.7), (0.0, 0.05, YAW_X))
            key(auto, "rotation_euler", T(13.3), (0.0, -0.05, YAW_X))
            dani.face(T(12.8), "happy")
            cam.shot(f0, f1, (CALLE[0] + 0.6, -11.8, 0.55), (CALLE[0] + 1.6, -6.0, 2.1), (CALLE[0] + 0.9, -11.0, 0.65), None, lens0=24)
        elif name == "dani_burla":
            mateo.place(f0, (CALLE[0] - 0.2, -6.1, 0), yaw=YAW_X)
            dani.place(f0, (CALLE[0] + 1.6, -6.0, 0), yaw=0.0)
            dani.arms(f0, "up", dur=0)
            key(auto, "location", f0, (CALLE[0] + 1.6, -6.0, 2.45), interp="BEZIER")
            key(auto, "location", T(15.0), (CALLE[0] + 1.6, -3.4, 0), interp="BEZIER")
            key(auto, "rotation_euler", f0, (0, 0, YAW_X), interp="CONSTANT")
            dani.arms(T(14.6), "rest", dur=10)
            dani.turn(T(14.8), T(15.2), YAW_MX)
            dani.face(T(14.0), "laugh")
            dani.arms(T(15.6), "point", dur=6)
            mateo.face(T(16.8), "sad")
            postura(mateo, T(17.0), "triste", dur=10)
            cam.shot(f0, f1, (CALLE[0] + 0.7, -12.6, 1.8), (CALLE[0] + 0.7, -6.0, 1.6), (CALLE[0] + 0.7, -11.6, 1.8), None, lens0=24)
        elif name == "jugo":
            mateo.place(f0, (-1.0, 1.35, 0), yaw=0.0)
            mateo.face(f0, "sad")
            key(vaso, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
            vaso_cae(T(20.9), dur=10)
            flash(T(21.3))
            vaso_rebobina(T(21.35), dur=9)
            mateo.face(T(21.8), "proud")
            cam.shot(f0, f1, (0.7, -1.3, 1.75), (-1.05, 0.9, 1.35), (0.5, -1.0, 1.72), None, lens0=30)
        elif name == "control":
            mateo.place(f0, (2.35, 1.55, 0), yaw=YAW_MX)
            mateo.face(f0, "neutral")
            key(ctrl, "location", f0, (1.42, 2.3, 0.84), interp="BEZIER")
            key(ctrl, "location", T(23.1), (1.5, 2.15, 0.84), interp="BEZIER")
            key(ctrl, "location", T(23.5), (1.62, 1.9, 0.02), interp="LINEAR")
            key(ctrl, "rotation_euler", T(23.5), (0.3, 1.2, 0.4))
            flash(T(23.6))
            key(ctrl, "location", T(23.95), (1.5, 2.15, 0.84), interp="BEZIER")
            key(ctrl, "rotation_euler", T(23.95), (0, 0, 0))
            mateo.arms(T(23.9), "reach", dur=6)
            key(ctrl, "location", T(24.3), (1.95, 1.3, 1.05), interp="BEZIER")
            mateo.face(T(24.2), "proud")
            cam.shot(f0, f1, (0.7, -1.0, 1.55), (1.95, 1.8, 1.15), (0.8, -0.7, 1.52), None, lens0=26)
        elif name == "chiste":
            mateo.place(f0, (-1.0, 1.35, 0), yaw=0.0)
            dani.place(f0, (-2.25, 0.45, 0), yaw=YAW_X)
            sofi.place(f0, (0.25, 0.45, 0), yaw=YAW_MX)
            mateo.face(f0, "laugh")
            gestos(mateo, [(f0, T(26.3)), (T(26.6), T(27.6))], energy=1.0)
            dani.face(f0, "neutral")
            sofi.face(f0, "neutral")
            flash(T(26.35))
            mateo.face(T(26.6), "laugh")
            mateo.face(T(27.7), "sheepish")
            dani.look(T(27.8), yaw=0.4, dur=8)
            cam.shot(f0, f1, (-1.0, -3.0, 1.75), (-1.0, 0.7, 1.35), (-1.0, -2.6, 1.72), None, lens0=20)
        elif name == "feria":
            for i, ex in enumerate(extras):
                a = i * 0.45
                ex.place(f0, crowd(i), yaw=math.pi + 0.3 * math.sin(i))
            mateo.place(f0, (FER[0] - 2.0, -6.5, 0), yaw=math.pi)
            dani.place(f0, (FER[0] - 0.6, -6.2, 0), yaw=math.pi)
            sofi.place(f0, (FER[0] + 0.8, -6.6, 0), yaw=math.pi)
            mateo.move(f0, f1, (FER[0] - 2.0, -8.5, 0), (FER[0] - 2.0, -6.0, 0), gait="walk")
            dani.move(f0, f1, (FER[0] - 0.6, -8.3, 0), (FER[0] - 0.6, -5.8, 0), gait="walk")
            sofi.move(f0, f1, (FER[0] + 0.8, -8.6, 0), (FER[0] + 0.8, -6.1, 0), gait="walk")
            cam.shot(f0, f1, (FER[0] + 2.5, -15.5, 1.2), (FER[0], 4, 7.0), (FER[0] + 1.5, -19.0, 2.2), (FER[0], 5, 8.0), lens0=22)
        elif name == "traba":
            for i, ex in enumerate(extras):
                ex.place(f0, crowd(i), yaw=math.pi)
                ex.look(T(32.7), pitch=-0.45, dur=6)
            cam.shot(f0, f1, (FER[0] + 1.2, 2.8, 0.7), (FER[0], 9.0, 11.0), (FER[0] + 1.0, 3.4, 0.8), (FER[0], 9.0, 12.5), lens0=20)
            cam.shake(T(32.6), T(33.2), 0.05)
        elif name == "cruje":
            dani_c.face(f0, "worried")
            cam.shot(f0, f1, (SEAT[0] + 3.4, SEAT[1] - 4.6, 15.9), (SEAT[0], SEAT[1], 15.2), (SEAT[0] + 2.6, SEAT[1] - 3.7, 15.7), None, lens0=30)
        elif name == "suelta":
            dani_c.face(f0, "wow")
            dani_c.arms(T(36.6), "up", dur=4)
            cam.shot(f0, f1, (SEAT[0] + 3.8, SEAT[1] - 5.4, 15.3), (SEAT[0], SEAT[1], 14.9), None, None, lens0=28)
            cam.shake(T(36.5), T(37.3), 0.06)
        elif name == "dani_dentro":
            dani_c.face(f0, "worried")
            dani_c.arms(f0, "stop", dur=6)
            cam.shot(f0, f1, (TOPS[0] + 0.9, TOPS[1] - 2.6, TOPS[2] - 0.75), (TOPS[0] + 0.1, TOPS[1], TOPS[2] - 1.0), (TOPS[0] + 0.7, TOPS[1] - 2.1, TOPS[2] - 0.8), None, lens0=34)
        elif name == "voy":
            sofi.place(f0, (FER[0] + 1.8, 2.0, 0), yaw=0.0)
            sofi.face(f0, "determined")
            sofi.look(f0, pitch=-0.4, dur=4)
            postura(sofi, f0 + 2, "decidido", dur=6)
            sofi.talk(*lines.get("s01", (T(39.9), T(40.6))))
            key(sofi.root, "location", T(40.5), (FER[0] + 1.8, 2.0, 0), interp="BEZIER")
            key(sofi.root, "location", f1, (FER[0] + 1.8, 2.2, 1.4), interp="BEZIER")
            sofi.arms(T(40.4), "up", dur=5)
            FE.capa_vuela(sofi, T(40.5), f1 + 2, amp=0.6)
            cam.shot(f0, f1, (FER[0] + 1.6, -1.2, 0.75), (FER[0] + 1.8, 2.0, 1.9), None, None, lens0=28)
        elif name == "despega":
            sofi.place(f0, (FER[0] + 1.8, 2.2, 1.4), yaw=0.0)
            volar(sofi, f0, horizontal=False)
            sofi.face(f0, "determined")
            key(sofi.root, "location", f0, (FER[0] + 1.8, 2.2, 1.4), interp="BEZIER")
            key(sofi.root, "location", f1, (FER[0] + 3.2, 6.8, 8.5), interp="BEZIER")
            FE.capa_vuela(sofi, f0, f1, amp=1.1)
            cam.follow(f0, f1, sofi.root, (0.6, -5.2, -1.6), look_offset=(0, 0, 1.6), step=4)
        elif name == "no_llega":
            sofi.place(f0, (FER[0] + 3.2, 6.8, 8.5), yaw=YAW_MX)
            volar(sofi, f0, horizontal=False)
            sofi.face(f0, "determined")
            key(sofi.root, "location", f0, (FER[0] + 3.2, 6.8, 8.5), interp="BEZIER")
            key(sofi.root, "location", f1, (FER[0] + 2.1, 7.6, 10.2), interp="BEZIER")
            sofi.arms(T(44.4), "reach", dur=6)
            FE.capa_vuela(sofi, f0, f1)
            key(hero, "location", f0, TOPS, interp="CONSTANT")
            caer(T(43.8), T(46.8))
            dani_c.face(T(43.8), "wow")
            sofi.face(T(45.4), "worried")
            cam.shot(f0, f1, (FER[0] + 2.4, -7.0, 3.4), (FER[0] + 0.8, 7.5, 9.0), (FER[0] + 2.2, -6.0, 3.5), (FER[0] + 0.8, 7.5, 8.0), lens0=24)
            cam.shake(T(46.2), T(47.0), 0.05)
        elif name == "rebobina":
            mateo.place(f0, (FER[0] - 1.8, 1.0, 0), yaw=0.0)
            mateo.face(f0, "determined")
            mateo.look(f0, pitch=-0.35, dur=4)
            postura(mateo, f0 + 2, "decidido", dur=6)
            mateo.arms(T(47.5), "point", dur=4)
            flash(T(47.7))
            key(hero, "location", f0, (TOPS[0], TOPS[1], 4.5), interp="CONSTANT")
            subir(T(47.75), T(48.5))
            mateo.face(T(48.5), "shout")
            mateo.arms(T(48.5), "reach", dur=5)
            mateo.face(T(49.9), "determined")
            cam.shot(f0, f1, (FER[0] - 1.6, -2.9, 1.2), (FER[0] - 1.8, 1.0, 2.3), (FER[0] - 1.65, -2.4, 1.3), None, lens0=30)
        elif name == "bucle":
            sofi.place(f0, (FER[0] + 3.0, 6.8, 8.0), yaw=YAW_MX)
            volar(sofi, f0, horizontal=False)
            FE.capa_vuela(sofi, f0, f1)
            loops = [(50.5, 51.4, 203.0, 8.0), (51.6, 52.5, 202.3, 9.0), (52.7, 53.6, 201.6, 10.0), (53.8, 54.7, 201.0, 10.8)]
            for k, (a, b, sx, sz) in enumerate(loops):
                key(sofi.root, "location", T(a), (sx, 7.2, sz), interp="BEZIER")
                caer(T(a), T(b - 0.2), z1=7.0)
                flash(T(b - 0.2))
                subir(T(b - 0.15), T(b), z0=7.0)
            key(sofi.root, "location", f1, (200.8, 7.6, 11.2), interp="BEZIER")
            key(hero, "location", T(54.8), TOPS, interp="CONSTANT")
            cam.shot(f0, f1, (FER[0] + 6.5, -6.0, 3.5), (FER[0] + 1.2, 7.5, 11.0), (FER[0] + 6.0, -5.2, 3.8), None, lens0=24)
        elif name in ("veinte", "cuarenta"):
            mateo.place(f0, (FER[0] - 1.8, 1.0, 0), yaw=0.0)
            mateo.face(f0, "determined")
            mateo.look(f0, pitch=-0.3, dur=2)
            mateo.arms(f0, "point", dur=0)
            beats = (55.7, 57.1, 58.3, 59.0) if name == "veinte" else (60.4, 61.3, 62.2)
            for t in beats:
                flash(T(t))
            mateo.face(T(58.2) if name == "veinte" else f0, "worried")
            if name == "veinte":
                cam.shot(f0, f1, (FER[0] - 1.75, -0.6, 2.1), (FER[0] - 1.8, 1.0, 2.0), (FER[0] - 1.76, -0.25, 2.08), None, lens0=36)
                cam.shake(T(58.0), f1, 0.012, every=2)
            else:
                cam.shot(f0, f1, (FER[0] - 1.78, -0.1, 2.06), (FER[0] - 1.8, 1.0, 2.0), (FER[0] - 1.79, 0.2, 2.05), None, lens0=42)
                cam.shake(f0, f1, 0.018, every=2)
        elif name == "atrapa":
            for i, ex in enumerate(extras):
                ex.place(f0, crowd(i), yaw=math.pi)
                ex.look(f0, pitch=-0.4, dur=1)
                ex.arms(T(65.0) + i % 4, "up", dur=6)
            sofi.place(f0, (200.6, 7.8, 9.0), yaw=0.0)
            volar(sofi, f0, horizontal=False)
            sofi.face(f0, "determined")
            FE.capa_vuela(sofi, f0, f1)
            key(hero, "location", f0, TOPS, interp="CONSTANT")
            caer(T(63.0), T(64.8), z1=11.4)
            key(sofi.root, "location", T(63.2), (200.6, 7.8, 9.0), interp="BEZIER")
            key(sofi.root, "location", T(64.8), (TOPS[0], TOPS[1] + 0.05, 11.4 - 1.73 - 2.75), interp="BEZIER")
            key(hero, "rotation_euler", T(64.8), (0, 0.5, 0))
            key(hero, "rotation_euler", T(65.6), (0, 0.0, 0))
            key(hero, "location", f1, (TOPS[0], TOPS[1], 9.0), interp="BEZIER")
            key(sofi.root, "location", f1, (TOPS[0], TOPS[1] + 0.05, 9.0 - 1.73 - 2.75), interp="BEZIER")
            sofi.face(T(65.0), "happy")
            dani_c.face(T(65.2), "happy")
            FX.confetti("confeti", T(65.0), (TOPS[0], TOPS[1] - 0.5, 10.5), n=120, power=0.8)
            cam.shot(f0, f1, (FER[0] + 2.6, 3.0, 9.6), (FER[0] + 0.15, 8.5, 9.6), (FER[0] + 3.2, 2.2, 8.4), (FER[0] + 0.15, 8.5, 7.6), lens0=28)
        elif name in ("cuantas", "chistes"):
            key(dani_c.root, "scale", f0, (0.0001,) * 3, interp="CONSTANT")
            key(hero, "location", f0, (FER[0] + 1.3, 3.4, 1.73), interp="CONSTANT")
            for i, ex in enumerate(extras):  # el público, detrás de ellos
                ex.place(f0, (FER[0] + (-7 + (i % 7) * 2.3), 5.0 + (i // 7) * 1.8, 0), yaw=0.2 * math.sin(i))
            key(hero, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
            mateo.place(f0, (FER[0] - 1.25, 1.3, 0), yaw=YAW_X - 0.25)
            dani.place(f0, (FER[0] + 0.25, 1.4, 0), yaw=YAW_MX + 0.25)
            sofi.place(f0, (FER[0] + 1.6, 2.3, 0), yaw=YAW_MX + 0.6)
            if name == "cuantas":
                mateo.face(f0, "sad")
                postura(mateo, f0, "cansado", dur=1)
                dani.face(f0, "wow")
                mateo.talk(*lines.get("n10", (T(69.4), T(70.4))))
                mateo.face(T(70.6), "proud")
                cam.shot(f0, f1, (FER[0] - 0.5, -2.6, 1.75), (FER[0] - 0.5, 1.4, 1.55), (FER[0] - 0.5, -2.0, 1.75), None, lens0=30)
            else:
                dani.face(f0, "laugh")
                dani.arms(f0 + 4, "out", dur=8)
                mateo.face(T(72.5), "happy")
                sofi.face(f0, "smile")
                postura(sofi, f0 + 6, "alegre", dur=8)
                cam.shot(f0, f1, (FER[0] - 0.1, -1.6, 1.85), (FER[0] - 0.4, 1.4, 1.65), (FER[0] - 0.2, -1.2, 1.85), None, lens0=32)
        elif name == "final":
            key(dani_c.root, "scale", f0, (0.0001,) * 3, interp="CONSTANT")
            key(vaso, "rotation_euler", f0, (0, 0, 0), interp="CONSTANT")
            mateo.place(f0, (-1.0, 1.35, 0), yaw=-0.5)
            dani.place(f0, (-2.25, 0.45, 0), yaw=YAW_X)
            sofi.place(f0, (0.25, 0.45, 0), yaw=YAW_MX)
            dani.face(f0, "grin")
            dani.arms(T(78.9), "point", dur=6)
            mateo.face(f0, "sheepish")
            sofi.face(f0, "smile")
            flash(T(81.0))
            dani.arms(T(81.1), "rest", dur=4)
            key(dani.root, "location", T(81.1), (-2.25, 0.45, 0), interp="BEZIER")
            key(dani.root, "location", T(81.6), (-2.75, 0.45, 0), interp="BEZIER")
            dani.face(T(81.1), "wow")
            mateo.turn(T(81.4), T(81.9), 0.0)
            mateo.face(T(81.9), "grin")
            mateo.face(T(82.7), "proud")
            cam.shot(f0, T(81.8), (-0.9, -2.9, 1.7), (-1.2, 0.8, 1.4), (-0.95, -2.5, 1.7), None, lens0=22)
            cam.shot(T(81.8), f1, (-0.95, -0.7, 1.98), (-1.0, 1.35, 1.95), (-0.97, -0.35, 1.98), None, lens0=34)

    # ---------------- vida, gestos y boca
    for a in cast + (dani_c,):
        vida(a, 0.8, f_end=END)
    for ex in extras:
        vida(ex, 0.6)
    for lid, (a0, a1) in lines.items():
        if lid[0] == "d":
            dani.talk(a0, a1, expr_after="laugh" if lid == "d03" else "neutral")
            gestos(dani, [(a0, a1)], energy=0.9)
        elif lid[0] == "s":
            sofi.talk(a0, a1, expr_after="determined")

    for idb in (scene(), scene().world.node_tree):  # cambios de luz: cortes secos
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
