"""Si pones cara fea a tu regalo, se escapa — escena.
Sets: sala navideña de la abuela (0,0) · calle nevada (200,0) · Bosque de los Regalos Rechazados (400,0) · playa (600,0)"""
import json, math, os, random
import bpy
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_mascota as M
import isla_sombra as S
import isla_navidad as NV
import isla_roblox as RB
from isla_vida import vida, gestos, postura, camara_viva, mecer, polvo

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
CALLE, BOSQUE, PLAYA = (200, 0, 0), (400, 0, 0), (600, 0, 0)
SHOTS = [
    (0.0, 1.6, "hook"), (1.6, 4.6, "regla_calle"), (4.6, 7.4, "abuela_regala"), (7.4, 9.2, "cara_fea"), (9.2, 10.5, "cobra_vida"),
    (10.5, 13.3, "atrapalo"), (13.3, 16.8, "sonrisa"), (16.8, 19.0, "perro_no"), (19.0, 20.0, "escapa_piernas"),
    (20.0, 22.3, "arbol"), (22.3, 24.7, "adorno"), (24.7, 26.6, "bolsillo"), (26.6, 28.2, "guino"),
    (28.2, 31.3, "ventana"), (31.3, 34.3, "estampida"), (34.3, 37.3, "estampida2"), (37.3, 40.4, "martin"),
    (40.4, 42.9, "bosque"), (42.9, 44.8, "entendi"), (44.8, 46.9, "me_lo_pongo"), (46.9, 48.3, "abrazo"),
    (48.3, 50.5, "bolsillo2"), (50.5, 52.8, "nota"), (52.8, 55.3, "abuela_nota"), (55.3, 57.7, "consola"),
    (57.7, 61.3, "prueba"), (61.3, 65.2, "perro_cree"), (65.2, 69.1, "verano"), (69.1, 72.9, "martin_loop"), (72.9, 77.61, "loop"),
]
YX, YMX, YY = math.pi / 2, -math.pi / 2, math.pi
SOFA_Z = 0.645 - 0.84   # raíz de alguien sentado en el sofá


def yaw_to(p, q):
    return math.atan2(q[0] - p[0], -(q[1] - p[1]))


def build(talk):
    reset()
    END = F(SHOTS[-1][1])
    sky = LK.Sky(zenith="#5b9be0", horizon="#e6f2ff")
    LK.post()
    cam = Cam(lens=30)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 3.2
    camara_viva(cam)
    sky.sun.data.energy = 3.6
    sky.sun.rotation_euler = tuple(math.radians(v) for v in (48, 10, 30))
    T = F

    # ---------------- escenarios
    sala = NV.sala_navidad("sala", (0, 0, 0))
    NV.calle_nevada("calle", CALLE)
    bos = NV.bosque_rechazados("bosque", BOSQUE)
    NV.copos("nieve_calle", (200, 2, 0), (16, 26, 7), 1, END, n=170)
    NV.copos("nieve_bosque", (400, -1, 0), (14, 16, 7), 1, END, n=140, seed=9)
    polvo("polvo_sala", (0, 1, 1.6), size=(8, 6, 3), n=40, f_end=END)
    # playa de verano
    box("playa_arena", (80, 80, 0.1), (600, 0, -0.06), LK.sand(), None)
    box("playa_mar", (80, 30, 0.05), (600, 30, 0.0), LK.water(), None)
    for k, (x, y) in enumerate(((594, 6), (607, 8), (612, -2), (589, -3))):
        palm(f"palma{k}", (x, y, 0), h=6.0, seed=k)
    sombrilla = empty("sombrilla", (603.5, 3.0, 0))
    cyl("sombrilla_palo", 0.05, 2.4, (0, 0, 1.2), "#ffffff", sombrilla)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=1.6, depth=0.6, location=(603.5, 3.0, 2.5))
    sm = bpy.context.active_object
    sm.data.materials.append(LK.stripes("#e8322e", "#ffffff", 6.0, "Z"))
    sol = sphere("sol", 2.0, (590, 60, 22), C.glow("#fff2a0", 6.0), None, seg=16)
    # fuego vivo
    for k in range(int(END / 8)):
        key(sala["fuego"], "scale", 1 + k * 8, (1.4 + random.Random(k).uniform(-0.15, 0.15), 0.6, 1.0 + random.Random(k + 50).uniform(-0.2, 0.25)))
    mecer(sala["estrella"], 0.05, 50)

    # ---------------- elenco
    jc = R2.make_jc(FAR)
    abuela = R2.make("abuela", FAR, scale=0.95, name="Abuela")
    martin = R2.make("martin", FAR, name="Martin")
    vecino = R2.make_extra(12, FAR)
    playeros = [R2.make_extra(20 + i, FAR) for i in range(3)]
    perro = S.perro("perro", FAR, color="#c98b5a")
    sueter = NV.Sueter("sueter", FAR, scale=0.75)
    sueter.mood(1, "cerrado")
    tipos = ["calcetines", "colonia", "libro", "corbata", "#9b5de5", "#2eae5a", "#e8322e", "#ffd23f"]
    vivos = [NV.RegaloVivo(f"rv{i}", t, FAR) for i, t in enumerate(tipos)]
    medias = NV.RegaloVivo("medias_martin", "calcetines", FAR, scale=0.9)
    caja = NV.caja_abierta("caja_abuela", FAR)
    caja_m = NV.caja_abierta("caja_martin", FAR, color="#2f6fdc")
    puesto = NV.sueter_puesto(jc)
    NV.mostrar(puesto, T(47.45), True)
    cons = NV.consola("consola", jc.shoulders[1])
    nota = NV.nota("nota", jc.shoulders[0])
    key(cons, "scale", T(49.3), (1, 1, 1), interp="CONSTANT")
    key(cons, "scale", T(61.3), (0, 0, 0), interp="CONSTANT")
    key(nota, "scale", T(50.0), (1, 1, 1), interp="CONSTANT")
    key(nota, "scale", T(50.5), (0, 0, 0), interp="CONSTANT")
    key(nota, "scale", T(52.8), (0, 0, 0), interp="CONSTANT")
    notag = NV.nota("nota_grande", None, loc=FAR)
    notag.rotation_euler = (0, 0, 0)
    key(notag, "scale", T(50.5), (2.2, 2.2, 2.2), interp="CONSTANT")
    key(notag, "scale", T(52.8), (0, 0, 0), interp="CONSTANT")
    M.puff("pop_abrazo", T(47.45), (400.2, -3.3, 1.3), size=0.9, n=12, color="#ffd23f")
    M.puff("pop_vida", T(9.35), (0.2, 0.4, 1.0), size=0.5, n=8)
    gotas = []
    for k in range(4):
        gt = sphere(f"sudor{k}", 0.04, (0.2 - k * 0.12, -0.3, 0.2), C.glow("#9fd8ff", 1.2), jc.head, scale=(1, 1, 1.5), seg=8)
        key(gt, "scale", 1, (0, 0, 0), interp="CONSTANT")
        key(gt, "scale", T(65.2), (1, 1, 1.5), interp="CONSTANT")
        key(gt, "scale", T(69.1), (0, 0, 0), interp="CONSTANT")
        for c in range(5):
            f = T(65.2) + c * 18 + k * 5
            key(gt, "location", f, (0.2 - k * 0.12, -0.3, 0.2), interp="LINEAR")
            key(gt, "location", f + 16, (0.22 - k * 0.12, -0.33, -0.15), interp="CONSTANT")

    avs = (jc, abuela, martin, vecino) + tuple(playeros)
    criaturas = [sueter, medias] + vivos
    BASE = {a: tuple(a.root.scale) for a in avs}

    def park(f):
        for a in avs:
            a.place(f, FAR)
        for c in criaturas:
            c.place(f, FAR)
        key(perro.root, "location", f, FAR, interp="CONSTANT")
        for o in (caja.parent if False else caja, caja_m):
            key(o, "location", f, FAR, interp="CONSTANT")

    def rest(f):
        for a in avs:
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=1, interp="CONSTANT")
            key(a.root, "scale", f, BASE[a], interp="CONSTANT")
            a.arms(f, "rest", dur=0)
            postura(a, f - 1, "neutral", dur=1)
        for c in criaturas:
            key(c.body, "location", f, (0, 0, c.body_z), interp="CONSTANT")
            key(c.body, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(c.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")
            for lg in c.legs:
                key(lg, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
        for lg in perro.legs:
            key(lg, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
        key(perro.head, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")

    def patas(c, f, on):
        for lg in c.legs:
            key(lg, "scale", f, (1, 1, 1) if on else (0, 0, 0), interp="CONSTANT")

    def sentar(a, f, loc, yaw):
        a.place(f, (loc[0], loc[1], loc[2]), yaw=yaw)
        for hp in a.hips:
            key(hp, "rotation_euler", f, (-1.5, 0, 0), interp="CONSTANT")

    def agachar(a, f, loc, yaw):
        a.place(f, (loc[0], loc[1], -0.42), yaw=yaw)
        key(a.hips[0], "rotation_euler", f, (-1.5, 0, 0), interp="CONSTANT")
        key(a.hips[1], "rotation_euler", f, (1.2, 0, 0), interp="CONSTANT")

    def tropel(f0, f1, y0, y1, x=200.0, spread=1.0):
        """Todos los regalos (y el suéter) corriendo por la calle."""
        run = [sueter] + vivos
        for k, c in enumerate(run):
            dx = (k % 3 - 1) * 1.1 * spread + random.Random(k).uniform(-0.2, 0.2)
            dy = (k // 3) * 1.3 + random.Random(k + 9).uniform(0, 0.6)
            patas(c, f0, True)
            c.mood(f0, "susto" if k % 2 else "neutral")
            c.run(f0 + k, f1, (x + dx, y0 + dy, 0), (x + dx, y1 + dy, 0), step=5)
        sueter.wave_arms(f0, f1)

    fr = {name: (F(t0), F(t1)) for t0, t1, name in SHOTS}
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    lines = {l["id"]: (l["f0"] + 1, l["f1"] + 1) for l in tl["lines"]}

    rest(1)
    for name, (f0, f1) in fr.items():
        park(f0)
        rest(f0)

        if name == "hook":  # fotograma 0: el suéter corre hacia la cámara, JC detrás gritando
            patas(sueter, 1, True)
            patas(sueter, f0, True)
            sueter.mood(1, "susto")
            sueter.mood(f0, "susto")
            sueter.run(f0, f1, (0.4, 0.6, 0), (0.25, -1.75, 0), step=4)
            sueter.wave_arms(f0, f1, step=4)
            jc.move(f0, f1, (0.7, 2.4, 0), (0.6, 0.9, 0), gait="run")
            jc.face(1, "shout")
            jc.face(f0, "shout")
            jc.arms(f0, "reach", dur=2)
            cam.shot(f0, f1, (0.2, -3.0, 0.7), (0.35, 0.2, 0.85), (0.2, -3.3, 0.65), (0.3, -1.0, 0.8), lens0=26, lens1=24)
            cam.shake(f0, f1, 0.025)
        elif name == "regla_calle":
            r = vivos[4]
            patas(r, f0, True)
            r.mood(f0, "susto")
            r.run(f0, f1, (200.4, 9.0, 0), (200.2, -1.5, 0), step=5)
            vecino.move(f0 + 8, f1, (200.9, 11.0, 0), (200.7, 1.0, 0), gait="run")
            vecino.face(f0, "angry")
            vecino.arms(f0 + 8, "reach", dur=3)
            cam.shot(f0, f1, (200.9, -3.6, 0.8), (200.4, 3.0, 0.8), (200.8, -4.2, 0.75), (200.3, 0.0, 0.6), lens0=30)
        elif name == "abuela_regala":
            abuela.place(f0, (1.0, 0.7, 0), yaw=yaw_to((1.0, 0.7), (-0.4, 0.4)))
            abuela.face(f0, "happy")
            abuela.arms(f0, "out", dur=4)
            jc.place(f0, (-0.4, 0.4, 0), yaw=YX - 0.35)
            jc.face(f0, "smile")
            jc.face(T(6.0), "worried")
            jc.arms(f0, "reach", dur=4)
            sueter.place(f0, (0.25, -0.05, 0.75), yaw=-0.25)
            patas(sueter, f0, False)
            sueter.mood(f0, "cerrado")
            sueter.arms(f0, "colgado")
            key(caja, "location", f0, (0.4, 0.9, 0), interp="CONSTANT")
            cam.shot(f0, f1, (0.4, -3.1, 1.75), (0.2, 0.4, 1.45), (0.35, -2.6, 1.75), None, lens0=30)
        elif name == "cara_fea":
            jc.place(f0, (-0.4, 0.4, 0), yaw=YX - 0.35)
            jc.face(f0, "angry")
            jc.arms(f0, "reach", dur=0)
            key(jc.root, "rotation_euler", f0, 0.0, index=0)
            key(jc.root, "rotation_euler", f0 + 10, -0.14, index=0)
            sueter.place(f0, (0.25, -0.05, 0.75), yaw=-0.25)
            patas(sueter, f0, False)
            sueter.mood(f0, "cerrado")
            sueter.arms(f0, "colgado")
            cam.shot(f0, f1, (0.9, -1.4, 2.05), (-0.4, 0.4, 2.0), (0.8, -1.2, 2.05), None, lens0=38)
        elif name == "cobra_vida":
            jc.place(f0, (-0.4, 0.4, 0), yaw=YX - 0.35)
            jc.face(f0, "wow")
            jc.arms(f0, "out", dur=3)
            sueter.place(f0, (0.25, -0.05, 0.75), yaw=-0.25)
            sueter.mood(f0, "cerrado")
            sueter.mood(f0 + 3, "susto")
            patas(sueter, f0, False)
            for lg in sueter.legs:
                key(lg, "scale", f0 + 4, (0, 0, 0))
                key(lg, "scale", f0 + 9, (1, 1, 1))
            key(sueter.root, "location", f0 + 9, (0.25, -0.05, 0.75))
            key(sueter.root, "location", f0 + 15, (0.9, -0.6, 0.9))
            key(sueter.root, "location", f0 + 21, (1.3, -0.9, 0.0))
            sueter.wave_arms(f0 + 9, f1, step=4)
            cam.shot(f0, f1, (0.6, -3.0, 1.5), (0.4, 0.0, 1.1), (0.7, -3.3, 1.5), None, lens0=28)
            cam.shake(f0 + 4, f0 + 12, 0.02)
        elif name == "atrapalo":
            abuela.place(f0, (1.6, 1.3, 0), yaw=yaw_to((1.6, 1.3), (-1.0, -0.3)))
            abuela.face(f0, "wow")
            abuela.arms(f0 + 4, "point", dur=4)
            patas(sueter, f0, True)
            sueter.mood(f0, "susto")
            m_ = f0 + (f1 - f0) // 2
            sueter.run(f0, m_, (1.6, -1.0, 0), (-1.0, -0.8, 0), step=4)
            sueter.run(m_, f1, (-1.0, -0.8, 0), (-3.4, 0.6, 0), step=4)
            sueter.wave_arms(f0, f1, step=4)
            jc.move(f0 + 10, f1, (1.8, -0.6, 0), (-1.6, -0.6, 0), gait="run")
            jc.face(f0, "shout")
            jc.arms(f0 + 10, "reach", dur=3)
            cam.shot(f0, f1, (0.6, -4.6, 2.5), (0.3, 0.2, 0.9), (0.0, -4.5, 2.4), (-1.6, 0.2, 0.9), lens0=22)
        elif name == "sonrisa":
            patas(sueter, f0, True)
            sueter.place(f0, (-3.9, 1.0, 0), yaw=yaw_to((-3.9, 1.0), (-2.4, 0.8)) - 0.6)
            sueter.mood(f0, "susto")
            sueter.mood(T(14.7), "sospecha")
            sueter.arms(f0, "rest")
            sueter.arms(T(15.6), "out")
            jc.place(f0, (-2.4, 0.8, 0), yaw=yaw_to((-2.4, 0.8), (-3.9, 1.0)) + 0.75)
            jc.face(f0, "determined")
            jc.face(T(14.4), "grin")
            jc.arms(T(14.4), "out", dur=4)
            key(jc.root, "rotation_euler", T(14.4), 0.0, index=0)
            key(jc.root, "rotation_euler", T(14.8), 0.2, index=0)
            cam.shot(f0, f1, (-3.0, -2.0, 1.45), (-3.1, 0.9, 1.3), (-3.1, -1.6, 1.42), None, lens0=26)
        elif name == "perro_no":
            sentar(abuela, f0, (-2.55, 2.55, SOFA_Z), 0.2)
            abuela.face(f0, "smile")
            key(perro.root, "location", f0, (-1.55, 2.45, 0.42), interp="CONSTANT")
            key(perro.root, "rotation_euler", f0, (0, 0, 0.0), interp="CONSTANT")
            key(perro.head, "rotation_euler", f0 + 12, (0, 0.35, 0))
            key(perro.head, "rotation_euler", f0 + 40, (0, -0.2, 0))
            cam.shot(f0, f1, (-1.9, -0.6, 1.55), (-2.0, 2.4, 1.2), (-1.95, -0.2, 1.5), None, lens0=28)
        elif name == "escapa_piernas":
            jc.place(f0, (-2.4, 0.8, 0), yaw=yaw_to((-2.4, 0.8), (-3.9, 1.0)))
            jc.face(f0, "grin")
            jc.face(f0 + 8, "wow")
            jc.turn(f0 + 10, f1, YMX + math.pi)
            patas(sueter, f0, True)
            sueter.mood(f0, "feliz")
            sueter.run(f0 + 2, f1, (-3.9, 1.0, 0), (-0.4, -0.2, 0), step=4)
            cam.shot(f0, f1, (-1.0, -2.6, 1.25), (-2.4, 0.7, 0.9), (-0.8, -2.5, 1.2), (-1.4, 0.3, 0.9), lens0=26)
        elif name == "arbol":
            jc.move(f0, f1 - 10, (0.8, -0.4, 0), (2.0, 0.5, 0), gait="walk")
            jc.face(f0, "determined")
            jc.look(f0 + 20, yaw=0.4, dur=8)
            jc.look(f0 + 45, yaw=-0.3, dur=8)
            sueter.place(f0, (2.55, 1.35, 1.25), yaw=-0.5)
            patas(sueter, f0, False)
            key(sueter.root, "scale", f0, (0.42, 0.42, 0.42), interp="CONSTANT")
            sueter.mood(f0, "neutral")
            sueter.arms(f0, "colgado")
            cam.shot(f0, f1, (3.9, -1.6, 1.8), (2.4, 1.2, 1.5), (3.7, -1.2, 1.8), None, lens0=26)
        elif name == "adorno":
            jc.place(f0, (1.85, 0.6, 0), yaw=yaw_to((1.85, 0.6), (2.55, 1.35)))
            jc.face(f0, "worried")
            jc.look(f0 + 10, pitch=-0.15, dur=6)
            sueter.place(f0, (2.55, 1.35, 1.25), yaw=-0.5)
            patas(sueter, f0, False)
            key(sueter.root, "scale", f0, (0.42, 0.42, 0.42), interp="CONSTANT")
            sueter.mood(f0, "neutral")
            sueter.arms(f0, "colgado")
            sueter.jitter(f0, f1, amp=0.04)
            sueter.look(f0 + 20, dx=-0.03)
            cam.shot(f0, f1, (3.55, 0.05, 1.75), (2.25, 1.1, 1.65), (3.4, 0.2, 1.72), None, lens0=28)
        elif name == "bolsillo":
            sueter.place(f0, (2.55, 1.35, 1.25), yaw=-0.5)
            patas(sueter, f0, False)
            key(sueter.root, "scale", f0, (0.42, 0.42, 0.42), interp="CONSTANT")
            sueter.mood(f0, "neutral")
            sueter.arms(f0, "colgado")
            sueter.bulto_mueve(f0 + 6, f1)
            th = -0.5
            lx, ly, lz = 0.28 * 0.42, -0.2 * 0.42, (0.42 + 0.22) * 0.42
            px = 2.55 + lx * math.cos(th) - ly * math.sin(th)
            py = 1.35 + lx * math.sin(th) + ly * math.cos(th)
            pz = 1.25 + lz
            dx, dy = math.sin(th), -math.cos(th)
            cam.shot(f0, f1, (px + dx * 0.9, py + dy * 0.9, pz + 0.12), (px, py, pz), (px + dx * 0.7, py + dy * 0.7, pz + 0.1), None, lens0=40)
        elif name == "guino":
            sentar(abuela, f0, (-2.2, 2.55, SOFA_Z), 0.15)
            abuela.face(f0, "smile")
            abuela.face(T(27.2), "sleep")
            abuela.face(T(27.5), "grin")
            z = SOFA_Z + 2.0 * 0.95
            cam.shot(f0, f1, (-2.0, 0.9, z + 0.05), (-2.2, 2.55, z - 0.1), (-2.02, 1.1, z + 0.05), None, lens0=34)
        elif name == "ventana":
            patas(sueter, f0, True)
            sueter.mood(f0, "susto")
            sueter.run(f0, T(29.6), (-1.6, 0.2, 0), (-4.3, 0.8, 0), step=4)
            key(sueter.root, "location", T(29.6), (-4.3, 0.8, 0))
            key(sueter.root, "location", T(30.0), (-4.8, 0.8, 1.6))
            key(sueter.root, "location", T(30.3), (-5.6, 0.8, 1.1))
            key(sueter.root, "scale", T(30.3), (0.75, 0.75, 0.75), interp="CONSTANT")
            key(sueter.root, "scale", T(30.35), (0, 0, 0), interp="CONSTANT")
            jc.move(f0 + 8, T(30.4), (-0.6, -0.2, 0), (-3.7, 0.7, 0), gait="run")
            jc.place(T(30.4), (-3.7, 0.7, 0), yaw=YMX)
            jc.face(f0, "shout")
            jc.arms(T(30.4), "out", dur=3)
            jc.face(T(30.4), "wow")
            cam.shot(f0, f1, (-0.8, -2.0, 1.8), (-3.6, 0.6, 1.3), (-1.2, -1.6, 1.8), (-4.2, 0.8, 1.4), lens0=24)
        elif name == "estampida":
            tropel(f0, f1, 5.5, -3.8)
            cam.shot(f0, f1, (200.3, -6.0, 0.55), (200.0, 3.0, 0.7), (200.3, -6.6, 0.5), (200.0, -2.0, 0.6), lens0=42)
            cam.shake(f0, f1, 0.02)
        elif name == "estampida2":
            tropel(f0, f1, -3.0, -16.0)
            cam.shot(f0, f1, (202.4, -2.5, 1.0), (200.0, -4.0, 0.6), (202.4, -11.0, 1.0), (200.0, -12.5, 0.6), lens0=26)
        elif name == "martin":
            medias.place(f0, FAR)
            patas(medias, f0, True)
            medias.mood(f0, "susto")
            medias.run(f0, f1, (195.5, -5.6, 0), (199.0, -11.5, 0), step=4)
            martin.move(f0 + 6, f1, (193.6, -4.2, 0), (197.0, -9.0, 0), gait="run")
            martin.face(f0, "shout")
            martin.arms(f0 + 6, "reach", dur=3)
            cam.shot(f0, f1, (198.6, -11.0, 1.5), (195.4, -5.8, 1.3), (198.8, -11.8, 1.5), (196.9, -8.6, 1.2), lens0=26)
        elif name == "bosque":
            jc.move(f0, f1, (400.0, -8.6, 0), (400.0, -6.4, 0), gait="walk")
            jc.face(f0, "wow")
            patas(sueter, f0, True)
            sueter.place(f0, (400.7, -1.9, 0), yaw=0.0)
            sueter.mood(f0, "triste")
            sueter.arms(f0, "colgado")
            for k, c in enumerate(vivos[:4]):
                a = 1.2 + k * 0.5
                patas(c, f0, True)
                c.place(f0, (400 + 2.4 * math.cos(a), 1.5 + 2.4 * math.sin(a) - 2.5, 0), yaw=yaw_to((400 + 2.4 * math.cos(a), 1.5 + 2.4 * math.sin(a) - 2.5), (400, 1.5)))
                c.mood(f0, "triste")
            cam.shot(f0, f1, (399.6, -11.4, 2.4), (400.8, -2.8, 1.5), (399.7, -10.6, 2.35), None, lens0=24)
        elif name == "entendi":
            jc.place(f0, (400.2, -3.4, 0), yaw=YY)
            jc.face(f0, "worried")
            jc.look(f0 + 10, pitch=-0.3, dur=6)
            patas(sueter, f0, True)
            sueter.place(f0, (400.4, -1.8, 0), yaw=0.0)
            sueter.mood(f0, "triste")
            sueter.arms(f0, "colgado")
            sueter.bulto_mueve(f0 + 15, f1)
            cam.shot(f0, f1, (398.4, -3.7, 1.75), (400.4, -1.9, 0.95), (398.6, -3.5, 1.72), None, lens0=30)
        elif name == "me_lo_pongo":
            agachar(jc, f0, (400.2, -3.4), YY)
            jc.face(f0, "smile")
            jc.arms(f0 + 10, "out", dur=6)
            patas(sueter, f0, True)
            sueter.place(f0, (400.4, -1.8, 0), yaw=yaw_to((400.4, -1.8), (400.2, -3.4)))
            sueter.mood(f0, "triste")
            sueter.mood(T(46.0), "susto")
            cam.shot(f0, f1, (400.75, -1.2, 1.25), (400.2, -3.4, 1.35), (400.7, -1.45, 1.25), None, lens0=32)
        elif name == "abrazo":
            agachar(jc, f0, (400.2, -3.4), YY)
            jc.arms(f0, "out", dur=0)
            jc.face(f0, "smile")
            patas(sueter, f0, True)
            sueter.mood(f0, "feliz")
            sueter.arms(f0, "abrazo")
            key(sueter.root, "location", f0, (400.4, -1.8, 0))
            key(sueter.root, "location", T(47.2), (400.3, -2.6, 0.9))
            key(sueter.root, "location", T(47.42), (400.2, -3.3, 0.8))
            key(sueter.root, "scale", T(47.42), (0.75, 0.75, 0.75), interp="CONSTANT")
            key(sueter.root, "scale", T(47.45), (0, 0, 0), interp="CONSTANT")
            jc.place(T(47.6), (400.2, -3.4, 0), yaw=0.4)
            for hp in jc.hips:
                key(hp, "rotation_euler", T(47.6), (0, 0, 0), interp="CONSTANT")
            jc.face(T(47.6), "laugh")
            jc.arms(T(47.6), "up", dur=4)
            for c in vivos[:4]:
                c.place(f0, FAR)
            cam.shot(f0, f1, (402.6, -4.8, 1.7), (400.3, -2.6, 1.2), (402.3, -4.5, 1.7), None, lens0=26)
        elif name == "bolsillo2":
            jc.place(f0, (400.2, -3.4, 0), yaw=0.0)
            jc.face(f0, "wow")
            jc.arms(f0, "rest", dur=0)
            sh = jc.shoulders[1]
            key(sh, "rotation_euler", f0 + 4, (-0.9, 0, 0.6))
            key(sh, "rotation_euler", T(49.2), (-0.6, 0, 0.5))
            jc.arms(T(49.3), "reach", dur=5)
            jc.face(T(49.4), "laugh")
            cam.shot(f0, f1, (400.3, -5.7, 1.9), (400.2, -3.4, 1.6), (400.3, -5.3, 1.9), None, lens0=32)
        elif name == "nota":
            jc.place(f0, (400.2, -3.4, 0), yaw=0.0)
            jc.face(f0, "smile")
            jc.arms(f0, "reach", dur=0)
            sh = jc.shoulders[0]

            key(notag, "location", f0, (400.0, -4.2, 1.15), interp="CONSTANT")
            key(notag, "rotation_euler", f0, (0, 0.06, 0))
            key(notag, "rotation_euler", f1 - 1, (0, -0.06, 0))
            cam.shot(f0, f1, (400.05, -6.0, 1.75), (400.0, -4.2, 1.55), (400.05, -5.7, 1.72), None, lens0=40)
        elif name == "abuela_nota":
            abuela.place(f0, (0.0, 2.5, 0), yaw=0.1)
            abuela.face(f0, "smile")
            abuela.face(T(54.3), "sleep")
            abuela.face(T(54.55), "grin")
            z = 2.0 * 0.95
            cam.shot(f0, f1, (0.35, 0.7, z + 0.1), (0.0, 2.5, z - 0.05), (0.3, 0.95, z + 0.08), None, lens0=36)
        elif name == "consola":
            jc.place(f0, (400.2, -3.4, 0), yaw=0.15)
            jc.face(f0, "laugh")
            jc.arms(f0, "reach", dur=3)
            jc.jump(f0 + 8, 0.5, 14)
            jc.jump(f0 + 34, 0.4, 12)
            for k, c in enumerate(vivos[:5]):
                a = -0.6 + k * 0.5
                patas(c, f0, True)
                c.place(f0, (400.2 + 2.2 * math.sin(a), -3.4 + 2.0 * math.cos(a), 0), yaw=yaw_to((400.2 + 2.2 * math.sin(a), -3.4 + 2.0 * math.cos(a)), (400.2, -3.4)))
                c.mood(f0, "feliz")
                key(c.body, "location", f0 + k * 3, (0, 0, c.body_z))
                key(c.body, "location", f0 + k * 3 + 8, (0, 0, c.body_z + 0.3))
                key(c.body, "location", f0 + k * 3 + 16, (0, 0, c.body_z))
            cam.shot(f0, f1, (400.9, -6.2, 1.05), (400.2, -3.4, 1.9), (400.8, -5.8, 1.0), None, lens0=26)
        elif name == "prueba":
            jc.place(f0, (400.2, -3.4, 0), yaw=0.2)
            jc.face(f0, "happy")
            jc.cheer(f0, f1)
            for k, c in enumerate(vivos):
                patas(c, f0, True)
                c.mood(f0, "feliz")
                a = k / len(vivos) * math.tau
                p0 = (400 + 3.0 * math.cos(a), 1.0 + 3.0 * math.sin(a), 0)
                p1 = (400 + 3.0 * math.cos(a + 1.2), 1.0 + 3.0 * math.sin(a + 1.2), 0)
                c.run(f0, f1, p0, p1, step=6)
            cam.shot(f0, f1, (397.0, -8.8, 3.8), (400.0, -0.5, 0.8), (397.6, -8.0, 3.0), (400.0, -0.8, 0.9), lens0=24)
        elif name == "perro_cree":
            agachar(jc, f0, (1.3, 0.5), YMX)
            jc.arms(f0, "rest", dur=0)
            jc.face(f0, "smile")
            jc.face(T(62.3), "grin")
            jc.face(T(64.2), "sheepish")
            key(perro.root, "location", f0, (0.25, 0.45, 0), interp="CONSTANT")
            key(perro.root, "rotation_euler", f0, (0, 0, YX), interp="CONSTANT")
            key(perro.head, "rotation_euler", T(62.6), (0, 0, 0))
            key(perro.head, "rotation_euler", T(63.0), (0, 0.3, 0))
            key(perro.head, "rotation_euler", T(63.8), (0, 0.3, 0))
            key(perro.head, "rotation_euler", T(64.1), (0, 0, 1.1))
            cam.shot(f0, f1, (-0.7, -1.7, 1.15), (0.8, 0.45, 0.9), (-0.6, -1.45, 1.1), None, lens0=28)
        elif name == "verano":
            jc.move(f0, f1, (600.3, 2.5, 0), (600.3, -1.0, 0), gait="walk")
            jc.face(f0, "sheepish")
            postura(jc, f0, "cansado", dur=8)
            for k, p in enumerate(playeros):
                p.place(f0, (598.0 + k * 2.6, 4.0 + (k % 2) * 1.5, 0), yaw=yaw_to((598.0 + k * 2.6, 4.0), (600.3, 0)))
                p.face(f0, "laugh")
                p.arms(f0 + 10, "point", dur=4)
            cam.shot(f0, f1, (600.9, -4.2, 1.7), (600.3, 1.0, 1.7), (600.8, -4.6, 1.7), (600.3, -0.6, 1.7), lens0=28)
        elif name == "martin_loop":
            martin.place(f0, (195.0, -4.4, 0), yaw=0.15)
            martin.face(f0, "happy")
            martin.arms(f0, "reach", dur=4)
            martin.face(T(70.0), "angry")
            key(martin.root, "rotation_euler", T(70.0), 0.0, index=0)
            key(martin.root, "rotation_euler", T(70.4), -0.12, index=0)
            medias.place(f0, (195.05, -5.15, 0.75), yaw=0.15)
            patas(medias, f0, False)
            medias.mood(f0, "cerrado")
            medias.mood(T(71.9), "susto")
            for lg in medias.legs:
                key(lg, "scale", T(71.95), (0, 0, 0))
                key(lg, "scale", T(72.2), (1, 1, 1))
            key(medias.root, "location", T(72.0), (195.05, -5.15, 0.75))
            key(medias.root, "location", T(72.4), (195.2, -5.9, 0.0))
            key(caja_m, "location", f0, (194.6, -4.9, 0), interp="CONSTANT")
            martin.face(T(72.0), "wow")
            cam.shot(f0, f1, (196.4, -7.4, 1.75), (195.1, -4.7, 1.55), (196.1, -6.9, 1.75), None, lens0=30)
        elif name == "loop":  # bucle: las medias corren hacia la cámara, como el suéter al principio
            patas(medias, f0, True)
            medias.mood(f0, "susto")
            medias.run(f0, f1, (195.3, -6.0, 0), (195.25, -11.2, 0), step=4)
            martin.move(f0 + 12, f1, (195.6, -4.6, 0), (195.5, -8.8, 0), gait="run")
            martin.face(f0, "shout")
            martin.arms(f0 + 12, "reach", dur=3)
            cam.shot(f0, f1, (195.25, -12.4, 0.45), (195.3, -7.0, 0.55), (195.25, -12.7, 0.42), (195.3, -10.0, 0.5), lens0=36)
            cam.shake(f0, f1, 0.02)

    # ---------------- vida, gestos y boca
    for a in (jc, abuela, martin):
        vida(a, 0.8, f_end=END)
    for ex in [vecino] + playeros:
        vida(ex, 0.6, f_end=END)
    perro.wag(1, END, speed=4)
    who = {"a": (abuela, "smile"), "m": (martin, "angry"), "j": (jc, "happy")}
    for lid, (a0, a1) in lines.items():
        if lid[0] not in who:
            continue
        a, after = who[lid[0]]
        a.talk(a0, a1, expr_after=None)
        gestos(a, [(a0, a1)], energy=1.0)
    for a in avs:
        a.blinks(1, END)
    RB.bake_all(END)
    return END
