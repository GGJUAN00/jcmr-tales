import bpy
"""Las 3 reglas de la casa de mi abuela — escena.
Sets: sala (0,0) · pasillo (100,0) · cuarto de las pantuflas (200,0) · dormitorio (300,0) · debajo de la cama (400,0)"""
import json, math, os, random
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_roblox as RB
import isla_abuela as A
from isla_vida import vida, gestos, postura, camara_viva, mecer, flotar, titilar, polvo, rebote

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
SAL, PAS, CUA, DOR, BAJ = (0, 0, 0), (100, 0, 0), (200, 0, 0), (300, 0, 0), (400, 0, 0)

# planos: (inicio s, fin s, nombre) — ajustados a las voces (story.json)
SHOTS = [
    (0.0, 3.0, "hook_linterna"), (3.0, 6.0, "hook_puerta"), (6.0, 10.1, "regla1"), (10.1, 15.0, "regla2"),
    (15.0, 20.1, "regla3"), (20.1, 22.8, "llaves"), (22.8, 25.4, "ocho50"), (25.4, 29.2, "toc"),
    (29.2, 33.4, "silueta"), (33.4, 36.0, "tomi_no"), (36.0, 39.1, "llaves_flash"), (39.1, 44.6, "puerta_final"),
    (44.6, 47.0, "asoma"), (47.0, 50.3, "conga"), (50.3, 53.7, "corre"), (53.7, 57.8, "bajo_cama"),
    (57.8, 60.8, "abuela_bajo"), (60.8, 64.3, "con_pan"), (64.3, 71.0, "secreto"), (71.0, 73.0, "nueve"),
    (73.0, 76.3, "dormir"), (76.3, 79.2, "par_mira"), (79.2, 83.8, "regla4"), (83.8, 89.03, "manana"),
]


def build(talk):
    reset()
    END = F(SHOTS[-1][1])
    sky = LK.Sky(zenith="#0d1430", horizon="#1d2b5a")
    LK.post()
    cam = Cam(lens=30)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 2.8
    camara_viva(cam)
    vs = scene().view_settings
    amb = sky.amb.inputs["Strength"]
    ambc = sky.amb.inputs["Color"]

    def light(f, exp, sun, a, col):
        vs.exposure = exp
        vs.keyframe_insert("exposure", frame=f)
        key(sky.sun.data, "energy", f, sun, interp="CONSTANT")
        amb.default_value = a
        amb.keyframe_insert("default_value", frame=f)
        ambc.default_value = (*rgb(col), 1)
        ambc.keyframe_insert("default_value", frame=f)

    night = lambda f: light(f, 0.0, 0.0, 0.35, "#3a4a8a")
    dark = lambda f: light(f, -0.3, 0.0, 0.12, "#2a3570")
    morning = lambda f: light(f, 0.2, 3.5, 0.9, "#cfe6ff")

    # ---------------- escenarios
    sala = A.sala("sala", SAL)
    pas = A.pasillo("pasillo", PAS)
    cua = A.cuarto_pantuflas("cuarto", CUA)
    dor = A.dormitorio("dorm", DOR)
    baj = A.bajo_cama("bajo", BAJ)
    FB = baj["piso"]  # altura del piso "debajo de la cama"
    polvo("polvo_pasillo", (PAS[0], PAS[1], 1.6), size=(2.6, 12, 2.4), n=40)
    polvo("polvo_bajo", (BAJ[0], BAJ[1] + 0.5, FB + 0.5), size=(5, 4, 0.9), n=40, color=(0.9, 0.9, 1.0))
    sil = sala["silueta"]
    _, hh_s, mm_s, pend_s = sala["reloj"]
    _, hh_d, mm_d, pend_d = dor["reloj"]
    A.pendulo(pend_s, 1, END)
    A.pendulo(pend_d, 1, END, amp=0.12, period=24)
    A.girar(cua["disco"], 1, END, 0.55)
    A.girar(cua["bola"], 1, END, 0.12)
    mecer(sala["lampara"], 0.015, 90)
    for k, b in enumerate(cua["bulbs"]):
        flotar(b, 0.015, 30 + k % 5)
    for k, lo in enumerate(cua["luces"]):
        titilar(lo.data, 0.35, 8 + k * 3)
    pan_obj = A.pan("pan", FAR)

    # ---------------- elenco
    tomi = R2.make("tomi", FAR, name="Tomi")
    abuela = R2.make("abuela", FAR, scale=0.92, name="Abuela")
    cast = (tomi, abuela)
    rosa = A.Pantuflas("par_rosa", "#ffb3d1", loc=FAR, big_eyes=True, scale=1.25)
    otras = [A.Pantuflas(f"par{i}", c, loc=FAR) for i, c in enumerate(("#bfe3ff", "#fff2a8", "#c8f7c5", "#e2ccff", "#ffd8b0"))]
    pares = [rosa] + otras
    chin = C.point_light("luz_barbilla", FAR, 0.0, "#fff1c2", 0.15)

    def park(f, keep=()):
        for a in cast:
            if a not in keep:
                a.place(f, FAR)
        for p in pares:
            if p not in keep:
                p.place(f, FAR)
        key(pan_obj, "location", f, FAR, interp="CONSTANT")
        key(chin, "location", f, FAR, interp="CONSTANT")

    def sil_show(f, on):
        s = 1.0 if on else 0.0001
        key(sil, "scale", f, (s, s, s), interp="CONSTANT")

    def fiesta(f, e):
        for lo in pas["luces_fiesta"]:
            lo.data.energy = e
            lo.data.keyframe_insert("energy", frame=f)

    for a in cast:
        a.arms(1, "rest", dur=0)
    A.linterna_on(tomi, 1, False)
    sil_show(1, False)
    fiesta(1, 0.0)
    key(pas["bisagra"], "rotation_euler", 1, (0, 0, 0), interp="CONSTANT")
    A.reloj_hora(hh_s, mm_s, 1, 8, 50)
    A.reloj_hora(hh_d, mm_d, 1, 8, 59)
    for p in pares:
        p.place(1, FAR)
    key(rosa.root, "scale", 1, (1.25, 1.25, 1.25), interp="CONSTANT")

    fr = {name: (F(t0), F(t1)) for t0, t1, name in SHOTS}
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "timeline.json")) else None
    lines = {l["id"]: (l["f0"] + 1, l["f1"] + 1) for l in (tl["lines"] if tl else [])}
    T = lambda s: F(s)

    def legs_rest(f):
        for a in cast:
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")

    legs_rest(1)
    for name, (f0, f1) in fr.items():
        park(f0)
        legs_rest(f0)
        night(f0)
        for a in cast:
            a.arms(f0, "rest", dur=0)
            postura(a, f0 - 1, "neutral", dur=1)
        A.linterna_on(tomi, f0, False)
        key(rosa.root, "scale", f0, (1.25, 1.25, 1.25), interp="CONSTANT")
        sil_show(f0, False)
        fiesta(f0, 0.0)

        if name == "hook_linterna":
            dark(f0)
            tomi.place(f0, (DOR[0] - 1.6, DOR[1] + 0.6, 0), yaw=0.15)
            tomi.arms(f0, "reach", dur=0)
            A.linterna_on(tomi, f0 + 4, True, 25)
            key(chin, "location", f0, (DOR[0] - 1.62, DOR[1] + 0.05, 1.45), interp="CONSTANT")
            chin.data.energy = 0.0
            chin.data.keyframe_insert("energy", frame=f0)
            chin.data.energy = 9.0
            chin.data.keyframe_insert("energy", frame=f0 + 4)
            tomi.face(f0, "grin")
            cam.shot(f0, f1, (DOR[0] - 1.45, DOR[1] - 1.9, 1.95), (DOR[0] - 1.6, DOR[1] + 0.6, 1.8), (DOR[0] - 1.5, DOR[1] - 1.4, 1.95), None, lens0=40)
        elif name == "hook_puerta":
            dark(f0)
            fiesta(f0, 25.0)
            cam.shot(f0, f1, (PAS[0] + 0.2, PAS[1] - 1.0, 0.35), (PAS[0], PAS[1] + 6.9, 0.5), (PAS[0] + 0.1, PAS[1] + 2.2, 0.3), None, lens0=28)
        elif name == "regla1":
            abuela.place(f0, (PAS[0] + 0.3, PAS[1] - 1.5, 0), yaw=0.35)
            abuela.face(f0, "determined")
            abuela.arms(f0 + 6, "point", dur=8)
            abuela.look(f0 + 6, yaw=0.6, dur=8)
            cam.shot(f0, f1, (PAS[0] - 0.4, PAS[1] - 5.6, 1.9), (PAS[0] + 0.1, PAS[1] + 1.0, 1.7), (PAS[0] - 0.3, PAS[1] - 4.8, 1.85), None, lens0=26)
        elif name == "regla2":
            abuela.place(f0, (SAL[0] + 1.3, SAL[1] + 2.3, 0), yaw=-0.35)
            tomi.place(f0, (SAL[0] - 1.8, SAL[1] + 1.0, 0), yaw=1.97)
            abuela.face(f0, "determined")
            tomi.face(f0, "worried")
            for k in range(3):  # toca tres veces en el aire mientras explica
                fk = T(12.0) + k * 8
                abuela.arms(fk, "stop", dur=3)
                abuela.arms(fk + 4, "rest", dur=3)
            cam.shot(f0, f1, (SAL[0] - 2.2, SAL[1] - 2.0, 1.8), (SAL[0] + 0.5, SAL[1] + 2.0, 1.5), (SAL[0] - 1.8, SAL[1] - 1.5, 1.8), None, lens0=28)
        elif name == "regla3":
            tomi.place(f0, (DOR[0] - 0.35, DOR[1] - 0.1, 0), yaw=-0.4)
            abuela.place(f0, (DOR[0] + 1.25, DOR[1] + 0.1, 0), yaw=0.6)
            abuela.face(f0, "smile")
            abuela.arms(f0 + 4, "point", dur=8)
            tomi.face(f0, "sad")
            postura(tomi, T(17.5), "cansado", dur=10)
            A.reloj_hora(hh_d, mm_d, f0, 9, 0)
            cam.shot(f0, f1, (DOR[0] + 0.45, DOR[1] - 3.2, 1.65), (DOR[0] + 0.45, DOR[1] + 0.4, 1.35), (DOR[0] + 0.45, DOR[1] - 3.35, 1.65), None, lens0=22)
        elif name in ("llaves", "llaves_flash"):
            abuela.place(f0, (SAL[0] + 1.6, SAL[1] + 1.8, 0), yaw=-0.2)
            abuela.face(f0, "smile")
            if name == "llaves":
                mecer(abuela.llaves, 0.0, 10)
                key(abuela.llaves, "rotation_euler", f0, (0, 0.25, 0))
                key(abuela.llaves, "rotation_euler", f0 + 10, (0, -0.2, 0))
                key(abuela.llaves, "rotation_euler", f0 + 20, (0, 0.12, 0))
                key(abuela.llaves, "rotation_euler", f0 + 32, (0, 0, 0))
                cam.shot(f0, f1, (SAL[0] + 1.5, SAL[1] + 0.1, 1.75), (SAL[0] + 1.6, SAL[1] + 1.8, 1.6), (SAL[0] + 1.52, SAL[1] + 0.4, 1.72), None, lens0=35)
            else:
                light(f0, 0.35, 0.0, 0.5, "#ffd9a0")  # recuerdo: más cálido
                cam.shot(f0, f1, (SAL[0] + 1.52, SAL[1] + 0.25, 1.7), (SAL[0] + 1.6, SAL[1] + 1.8, 1.55), (SAL[0] + 1.55, SAL[1] + 0.5, 1.68), None, lens0=32)
        elif name == "ocho50":
            tomi.place(f0, (SAL[0] - 1.5, SAL[1] + 1.15, 0), yaw=0.0)
            tomi.face(f0, "neutral")
            tomi.look(f0 + 20, yaw=-0.6, pitch=0.0, dur=12)
            cam.shot(f0, f1, (SAL[0] - 1.25, SAL[1] - 1.5, 2.2), (SAL[0] - 1.2, SAL[1] + 3.3, 2.1), (SAL[0] - 1.35, SAL[1] - 2.6, 1.9), (SAL[0] - 1.4, SAL[1] + 1.2, 1.6), lens0=32)
        elif name == "toc":
            dark(f0)
            sil_show(T(26.6), True)
            arm = sala["sil_brazo"]
            for k, t in enumerate((27.2, 27.85, 28.5)):  # tres golpes con el sonido
                fk = T(t)
                key(arm, "rotation_euler", fk - 3, (0, 0, 0))
                key(arm, "rotation_euler", fk, (0, 0.35, 0))
                key(arm, "rotation_euler", fk + 3, (0, 0, 0))
                key(sala["puerta"], "location", fk - 1, (2.4, 3.3, 0), interp="CONSTANT")
                key(sala["puerta"], "location", fk, (2.4, 3.32, 0), interp="CONSTANT")
                key(sala["puerta"], "location", fk + 2, (2.4, 3.3, 0), interp="CONSTANT")
            tomi.place(f0, (SAL[0] - 0.7, SAL[1] + 0.2, 0), yaw=2.32)
            postura(tomi, T(27.3), "miedo", dur=6)
            cam.shot(f0, f1, (SAL[0] - 1.1, SAL[1] - 2.6, 1.7), (SAL[0] + 2.4, SAL[1] + 3.3, 1.5), (SAL[0] - 0.8, SAL[1] - 1.9, 1.7), None, lens0=30)
            cam.shake(T(27.2), T(28.9), 0.02)
        elif name == "silueta":
            dark(f0)
            sil_show(f0, True)
            key(sil, "rotation_euler", f0, (0, 0.0, 0))
            key(sil, "rotation_euler", T(30.5), (0, 0.12, 0))  # ladea la cabeza, demasiado dulce
            key(sil, "rotation_euler", T(32.5), (0, 0.08, 0))
            tomi.place(f0, (SAL[0] + 0.9, SAL[1] + 1.6, 0), yaw=2.42)
            postura(tomi, f0, "miedo", dur=1)
            cam.shot(f0, f1, (SAL[0] + 1.3, SAL[1] - 0.4, 2.0), (SAL[0] + 2.4, SAL[1] + 3.3, 2.0), (SAL[0] + 1.55, SAL[1] + 0.5, 2.0), None, lens0=35)
        elif name == "tomi_no":
            dark(f0)
            tomi.place(f0, (SAL[0] + 1.5, SAL[1] + 0.9, 0), yaw=-0.25)
            tomi.face(f0, "worried")
            postura(tomi, f0, "miedo", dur=1)
            for k, yw in enumerate((-0.35, 0.35, -0.3, 0.3, 0.0)):  # niega con la cabeza
                tomi.look(T(34.6) + k * 5, yaw=yw, dur=4)
            cam.shot(f0, f1, (SAL[0] + 1.25, SAL[1] - 0.95, 2.05), (SAL[0] + 1.5, SAL[1] + 0.9, 1.98), None, None, lens0=42)
        elif name == "puerta_final":
            dark(f0)
            tomi.place(f0, (PAS[0] + 0.55, PAS[1] + 1.2, 0), yaw=math.pi)
            tomi.arms(f0, "reach", dur=0)
            A.linterna_on(tomi, f0, True, 35)
            key(pas["bisagra"], "rotation_euler", T(41.3), (0, 0, 0), interp="BEZIER")
            key(pas["bisagra"], "rotation_euler", T(43.9), (0, 0, 1.7), interp="CONSTANT")
            fiesta(f0, 10.0)
            for lo in pas["luces_fiesta"]:
                lo.data.energy = 260.0
                lo.data.keyframe_insert("energy", frame=T(42.2))
            postura(tomi, T(43.3), "sorpresa", dur=6)
            cam.shot(f0, f1, (PAS[0] - 0.35, PAS[1] - 2.6, 1.3), (PAS[0], PAS[1] + 6.9, 1.3), (PAS[0] - 0.2, PAS[1] - 0.8, 1.35), None, lens0=26)
        elif name == "asoma":
            dark(f0)
            key(pas["bisagra"], "rotation_euler", f0, (0, 0, 1.7), interp="CONSTANT")
            for lo in pas["luces_fiesta"]:
                lo.data.energy = 45.0
                lo.data.keyframe_insert("energy", frame=f0)
            tomi.place(f0, (PAS[0] + 0.1, PAS[1] + 6.2, 0), yaw=math.pi)
            tomi.face(f0, "wow")
            postura(tomi, f0, "sorpresa", dur=1)
            cam.shot(f0, f1, (PAS[0] - 0.15, PAS[1] + 7.65, 2.0), (PAS[0] + 0.1, PAS[1] + 6.2, 1.95), (PAS[0] - 0.05, PAS[1] + 7.8, 2.0), None, lens0=24)
        elif name == "conga":
            for k, p in enumerate(pares):
                a = -0.5 + k * 0.42
                p.place(f0, (CUA[0] - 1.6 + k * 0.62, CUA[1] + 0.5 + 0.25 * math.sin(k), 0), yaw=-math.pi / 2)
                p.dance(f0, f1, beat=8, seed=k)
                p.blinks(f0, f1, seed=k)
            cam.shot(f0, f1, (CUA[0] - 1.6, CUA[1] - 1.1, 0.42), (CUA[0] - 0.4, CUA[1] + 0.5, 0.18), (CUA[0] + 1.3, CUA[1] - 1.0, 0.45), (CUA[0] + 0.7, CUA[1] + 0.5, 0.18), lens0=38)
        elif name == "corre":
            dark(f0)
            fiesta(f0, 260.0)
            key(pas["bisagra"], "rotation_euler", f0, (0, 0, 1.7), interp="CONSTANT")
            tomi.place(f0, (PAS[0], PAS[1] + 5.0, 0), yaw=0.0)
            tomi.move(f0, f1, (PAS[0], PAS[1] + 5.0, 0), (PAS[0] - 0.5, PAS[1] - 3.8, 0), gait="run")
            tomi.face(f0, "shout")
            postura(tomi, f0, "miedo", dur=1)
            cam.follow(f0, f1, tomi.root, (0.3, -3.6, 1.7), look_offset=(0, 0, 1.5))
        elif name == "bajo_cama":
            tomi.place(f0, (BAJ[0] + 2.6, BAJ[1] + 0.2, 0), yaw=math.pi / 2)
            tomi.move(f0, f0 + 16, (BAJ[0] + 2.6, BAJ[1] + 0.2, 0), (BAJ[0] + 0.4, BAJ[1] + 0.2, 0), gait="walk")
            tomi.turn(f0 + 16, f0 + 22, 0.0)
            tomi.arms(f0 + 16, "reach", dur=6)
            A.linterna_on(tomi, T(55.0), True, 90)
            tomi.face(f0, "worried")
            abuela.place(f0, (BAJ[0] - 0.75, BAJ[1] + 0.35, 0), yaw=-0.3)
            abuela.face(f0, "neutral")
            tomi.turn(T(56.1), T(56.5), -1.7)  # gira la linterna hacia ella
            tomi.face(T(56.6), "wow")
            cam.shot(f0, f1, (BAJ[0] + 0.1, BAJ[1] - 2.6, FB + 0.45), (BAJ[0] - 0.1, BAJ[1] + 0.3, FB + 0.45), (BAJ[0] - 0.1, BAJ[1] - 2.2, FB + 0.42), None, lens0=26)
        elif name in ("abuela_bajo", "regla4"):
            night(f0)
            abuela.place(f0, (BAJ[0] - 0.75, BAJ[1] + 0.35, 0), yaw=-0.3 if name == "abuela_bajo" else 0.1)
            tomi.place(f0, (BAJ[0] + 0.4, BAJ[1] + 0.2, 0), yaw=-1.7)
            tomi.arms(f0, "reach", dur=0)
            A.linterna_on(tomi, f0, True, 90)
            abuela.face(f0, "smile" if name == "abuela_bajo" else "determined")
            if name == "regla4":
                abuela.face(T(82.6), "proud")  # guiño final
            cam.shot(f0, f1, (BAJ[0] - 0.4, BAJ[1] - 1.45, FB + 0.62), (BAJ[0] - 0.75, BAJ[1] + 0.35, FB + 0.55), (BAJ[0] - 0.5, BAJ[1] - 1.2, FB + 0.6), None, lens0=40)
        elif name == "con_pan":
            abuela.place(f0, (BAJ[0] - 0.75, BAJ[1] + 0.35, 0), yaw=-0.1)
            tomi.place(f0, (BAJ[0] + 0.45, BAJ[1] + 0.2, 0), yaw=-1.4)
            tomi.arms(f0, "reach", dur=0)
            A.linterna_on(tomi, f0, True, 90)
            key(pan_obj, "location", f0, (BAJ[0] - 0.5, BAJ[1] - 0.15, FB), interp="CONSTANT")
            key(pan_obj, "rotation_euler", f0, (0, 0, 0.3), interp="CONSTANT")
            rebote(pan_obj, T(62.7), amp=0.2, dur=10)
            abuela.face(f0, "happy")
            tomi.face(T(62.2), "sheepish")
            cam.shot(f0, f1, (BAJ[0] - 0.1, BAJ[1] - 2.3, FB + 0.55), (BAJ[0] - 0.15, BAJ[1] + 0.3, FB + 0.5), (BAJ[0] - 0.15, BAJ[1] - 1.9, FB + 0.55), None, lens0=30)
        elif name == "secreto":
            night(f0)
            abuela.place(f0, (BAJ[0] - 0.6, BAJ[1] + 0.2, 0), yaw=0.75)
            tomi.place(f0, (BAJ[0] + 0.55, BAJ[1] + 0.1, 0), yaw=-0.75)
            abuela.face(f0, "smile")
            for k, p in enumerate(otras[:4]):  # pasan pantuflas por la rendija
                fs = T(64.6) + k * 33
                p.place(fs - 1, (BAJ[0] + 3.2, BAJ[1] + 3.6 + 0.3 * (k % 2), FB))
                p.hop_along(fs, fs + 100, (BAJ[0] + 3.2, BAJ[1] + 3.6 + 0.3 * (k % 2), FB), (BAJ[0] - 3.2, BAJ[1] + 3.6 + 0.3 * (k % 2), FB), hops=9, height=0.15)
            cam.shot(f0, f1, (BAJ[0], BAJ[1] - 2.0, FB + 0.5), (BAJ[0], BAJ[1] + 0.4, FB + 0.42), (BAJ[0], BAJ[1] - 1.8, FB + 0.48), None, lens0=22)
        elif name == "nueve":
            dark(f0)
            A.reloj_hora(hh_d, mm_d, f0, 8, 59)
            A.reloj_hora(hh_d, mm_d, T(71.3), 9, 0)
            cam.shot(f0, f1, (DOR[0] - 0.62, DOR[1] + 1.75, 0.78), (DOR[0] - 0.75, DOR[1] + 2.42, 0.68), (DOR[0] - 0.66, DOR[1] + 1.95, 0.74), None, lens0=40)
        elif name == "dormir":
            dark(f0)
            A.reloj_hora(hh_d, mm_d, f0, 9, 0)
            for k, p in enumerate(pares):
                home = (DOR[0] - 0.4 + k * 0.33, DOR[1] + 0.25 - 0.05 * (k % 2), 0)
                start = (DOR[0] - 3.2, DOR[1] - 0.9 - 0.2 * k, 0)
                fs = f0 + k * 7
                p.place(f0, start, yaw=-math.pi / 2)
                p.hop_along(fs, fs + 42, start, home, hops=6, height=0.14)
                p.look(fs + 44, 0.0, dur=6)
                if p is not rosa:
                    p.eyes(fs + 54, 0.0, dur=6)
            rosa.look(T(75.6), 0.0, dur=6)
            cam.shot(f0, f1, (DOR[0] - 1.2, DOR[1] - 2.6, 1.0), (DOR[0] + 0.2, DOR[1] + 0.4, 0.3), (DOR[0] - 0.4, DOR[1] - 2.2, 0.85), None, lens0=26)
        elif name == "par_mira":
            night(f0)
            rosa.place(f0, (BAJ[0] + 0.2, BAJ[1] + 3.1, FB), yaw=0.6)
            key(chin, "location", f0, (BAJ[0] + 0.2, BAJ[1] + 1.9, FB + 0.45), interp="CONSTANT")
            chin.data.energy = 14.0
            chin.data.keyframe_insert("energy", frame=f0)
            pel = bpy.data.objects.get("bajo_pelusa.011")
            if pel:
                for fk, hid in ((1, False), (f0, True), (f1, False)):
                    pel.hide_render = hid
                    pel.keyframe_insert("hide_render", frame=fk)
            rosa.look(T(76.9), 0.0, dur=10)
            rosa.blink(T(77.6))
            cam.shot(f0, f1, (BAJ[0] + 0.1, BAJ[1] - 0.6, FB + 0.22), (BAJ[0] + 0.2, BAJ[1] + 3.1, FB + 0.15), (BAJ[0] + 0.15, BAJ[1] + 0.6, FB + 0.2), None, lens0=45)
        elif name == "manana":
            morning(f0)
            key(dor["luna"], "scale", f0, (0, 0, 0), interp="CONSTANT")
            key(dor["ventana"], "scale", f0, (1, 1, 1), interp="CONSTANT")
            tomi.place(f0, (DOR[0] - 0.9, DOR[1] + 0.2, 0), yaw=0.2)
            tomi.face(f0, "sleep")
            tomi.arms(f0 + 6, "up", dur=16)  # se estira
            tomi.arms(T(86.0), "rest", dur=10)
            tomi.face(T(86.2), "wow")
            postura(tomi, T(86.4), "sorpresa", dur=8)
            # las pantuflas rosadas puestas en los pies
            rosa.place(f0, (DOR[0] - 0.9, DOR[1] + 0.12, 0), yaw=0.2)
            key(rosa.root, "scale", f0, (1.55, 1.55, 1.55), interp="CONSTANT")
            rosa.blink(T(87.7))
            cam.shot(f0, f1, (DOR[0] - 0.55, DOR[1] - 2.0, 2.05), (DOR[0] - 0.9, DOR[1] + 0.2, 1.95), None, None, lens0=34)
            cam.shot(T(85.9), f1, (DOR[0] - 0.6, DOR[1] - 1.5, 0.9), (DOR[0] - 0.9, DOR[1] + 0.15, 0.2), (DOR[0] - 0.65, DOR[1] - 1.1, 0.6), None, lens0=34)

    # el sol de la mañana solo en el último plano; de noche la luna
    key(dor["luna"], "scale", 1, (1, 1, 1), interp="CONSTANT")

    # ---------------- vida, gestos y boca
    for a in cast:
        vida(a, 0.8, f_end=END)
    for p in pares:
        p.blinks(1, END, seed=hash(p.name) % 50)
    spk = {"abuela": abuela}
    for lid, (a0, a1) in lines.items():
        if lid[0] == "a":
            abuela.talk(a0, a1)
            gestos(abuela, [(a0, a1)], energy=0.7)
        elif lid == "n01":
            tomi.talk(a0, a1)
    # la silueta "habla": cabecea suave mientras suena su voz
    if "v01" in lines:
        a0, a1 = lines["v01"]
        f = a0
        while f < a1:
            key(sil, "location", f, (0, -0.075, 0.98))
            key(sil, "location", f + 6, (0, -0.075, 1.0))
            f += 12

    for idb in (scene(), scene().world.node_tree):  # cambios de luz: cortes secos
        for fc in __import__("isla_lib")._fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    with open(os.path.join(HERE, "board_frames.txt"), "w") as fh:
        fh.write(",".join(str((f0 + f1) // 2) for f0, f1 in fr.values()))
    RB.bake_all(END)
    return END
