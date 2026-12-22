"""Episodio largo: Don Bruma Se Come Los Colores (~2:28, vertical). 87 planos, cada uno empieza en una palabra
de la narración (narration_plan.json). Personajes estilo Roblox, gris que avanza y vuelve, noche, lluvia, desfile."""
import json, math, os, random
from mathutils import Vector
from isla_lib import *  # noqa
from isla_world import build_island
from isla_fx import DonBruma, Fan, GraySpread, fog_puffs, confetti
import isla_fx2 as FX
import isla_roblox as RB
import isla_look as LK

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(open(os.path.join(HERE, "narration_plan.json"), encoding="utf-8"))
WT = [w["start"] for w in PLAN["words"]]
FAR = (-400, -400, 0)


def W(i):
    """frame de Blender donde empieza la palabra i (un poco antes, para que el corte llegue con la palabra)"""
    return F(max(0.0, WT[i] - 0.08))


def build(talk):
    reset()
    END = F(PLAN["duration"] + 1.2)
    rr = random.Random(21)
    cam = Cam(lens=32)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 2.2

    Wd = build_island(END + 30)
    sky = Wd["sky"]
    looks = FX.Looks(sky)
    Wd["crate"].hide_render = True
    for m in Wd["mangoes"]:
        m.hide_render = True
    vend = Wd["vendors"]

    # ---------------- elenco (todos empiezan fuera de escena)
    tico = RB.make_tico(FAR)
    mora = RB.make_mora(FAR)
    pacho = RB.make_pacho(FAR)
    abuela = RB.make_abuela(FAR)
    fishers = [RB.make_fisher(i, FAR) for i in range(3)]
    kids = [RB.make_kid(i, FAR) for i in range(5)]
    chigui = Capybara("Chigui", loc=FAR)
    db = DonBruma("bruma", (45, 9, 12))
    db.root.scale = (3.5, 3.5, 3.5)
    people = [tico, mora, pacho, abuela] + fishers + kids

    # utilería
    demo_table = FX.prop_table("mesa_demo", FAR)
    demo_mango = sphere("mango_demo", 0.32, (0, 0, 1.3), "#ffa21f", demo_table, scale=(1, 0.85, 0.85), seg=18, rough=0.35)
    box("mango_hoja", (0.08, 0.24, 0.02), (0.05, 0.08, 0.3), "#3faa3a", demo_mango, rot=(0.6, 0, 0))
    perch = empty("percha", FAR)
    cyl("percha_poste", 0.08, 2.0, (0, 0, 1.0), LK.wood("#8a5630", "#6b4022"), perch, verts=8)
    box("percha_palo", (1.0, 0.1, 0.1), (0, 0, 2.0), LK.wood("#8a5630", "#6b4022"), perch)
    parrot = Macaw("guaca_demo", (0, 0, 0), scale=1.3)
    parrot.root.parent = perch
    parrot.root.location = (0, 0, 2.05)
    chair = FX.rocking_chair("mecedora", FAR)
    stove, lid_pot = FX.stove_pot("fogon", FAR)
    sign = FX.silence_sign("letrero", FAR)
    props_table = FX.prop_table("mesa_objetos", FAR)
    p_bells = FX.bells("obj_cascabeles", props_table, (-0.7, 0, 1.08))
    p_lid = FX.pot_lid("obj_tapa", props_table, (-0.2, 0, 1.03), rot=(0, 0, 0))
    p_whistle = FX.whistle("obj_pito", props_table, (0.35, 0, 1.08))
    p_harm = FX.harmonica("obj_armonica", props_table, (0.8, 0, 1.06))
    plate = cyl("plato", 0.45, 0.05, (0, -0.1, 1.03), "#f5f0e6", props_table, verts=24)
    arepas = [cyl(f"arepa{k}", 0.2, 0.07, (-0.18 + k * 0.18, -0.1 + (k % 2) * 0.12, 1.1 + 0.05 * (k % 2)), "#f4d58a", props_table, verts=16)
              for k in range(3)]
    for o in [plate] + arepas:
        o.scale = (0, 0, 0)
    for o in (p_bells, p_lid, p_whistle, p_harm):
        o.scale = (0, 0, 0)
    hide_stack = empty("escondite", FAR)
    for k, (x, z) in enumerate(((0, 0.4), (0.15, 1.2))):
        box(f"caja_esc{k}", (1.4, 1.0, 0.8), (x, 0, z), LK.wood("#b27440", "#7e4c27"), hide_stack, bevel=0.04, rot=(0, 0, 0.1 * k))
    palm_p = empty("palma_pacho", (30, -8.5, 0))
    for i in range(8):
        cyl("palma_tronco", 0.28 - i * 0.01, 0.9, (0, 0, 0.45 + i * 0.88), LK.bark("#a5835a", "#715538"), palm_p, verts=12, smooth=True)
    for k in range(8):
        piv = empty("palma_hoja", (0, 0, 7.1), palm_p)
        piv.rotation_euler = (0, 0, k * math.pi / 4)
        box("hoja", (0.6, 2.6, 0.05), (0, -1.2, -0.3), LK.leaf("#58c444", "#2f8f2e"), piv, rot=(-0.4, 0, 0))
    fan = Fan("ventilador", FAR)
    torches = [FX.Torch(f"antorcha{i}", FAR) for i in range(3)]
    # objetos en las manos de Tico (se ven solo cuando toca)
    hand = tico.shoulders[1]
    t_bells = FX.bells("Tico_cascabeles", hand, (0, -0.25, -0.8))
    t_lid = FX.pot_lid("Tico_tapa", tico.shoulders[0], (0, -0.35, -0.75), rot=(math.pi / 2, 0, 0))
    t_whistle = FX.whistle("Tico_pito", tico.head, (0, -0.42, -0.1))
    t_harm = FX.harmonica("Tico_armonica", tico.head, (0, -0.4, -0.12))
    t_baton = FX.baton("Tico_batuta", hand, (0, -0.25, -0.85))
    for o in (t_bells, t_lid, t_whistle, t_harm, t_baton):
        o.scale = (0, 0, 0)
    parade_lids = []

    gray = GraySpread((45, 8, 8), ["Tico", "Chigui", "bruma", "conf", "obj_", "gota", "nota", "onda", "antorcha"])
    gray.apply(sky)  # los materiales que ya existen reciben el gris; lo que se cree después conserva su color

    # todo empieza fuera de escena y escondido (si no, aparecería desde el primer fotograma)
    for a in people:
        key(a.root, "location", 1, FAR, interp="CONSTANT")
    key(chigui.root, "location", 1, FAR, interp="CONSTANT")
    for o in (demo_table, perch, chair, stove, sign, props_table, hide_stack, fan.root) + tuple(t.root for t in torches):
        key(o, "location", 1, FAR, interp="CONSTANT")
    for o in (t_bells, t_lid, t_whistle, t_harm, t_baton, plate, *arepas):
        key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
    for i, v in enumerate(vend):  # los vendedores empiezan en su puesto
        key(v.root, "location", 1, (31.5 + i * 7, 5.9, 0), interp="CONSTANT")
        key(v.root, "rotation_euler", 1, 0.0, index=2, interp="CONSTANT")

    # ---------------- ayudas
    def put(a, f, loc, yaw=0.0):
        key(a.root, "location", f, loc, interp="CONSTANT")
        key(a.root, "rotation_euler", f, yaw, index=2, interp="CONSTANT")

    def obj_at(o, f, loc, yaw=None):
        key(o, "location", f, loc, interp="CONSTANT")
        if yaw is not None:
            key(o, "rotation_euler", f, yaw, index=2, interp="CONSTANT")

    db_track = []  # (frame, loc, scale, yaw, llega_suave)

    def dbat(f, loc, s=3.5, yaw=0.0, interp="CONSTANT"):
        """Pose de Don Bruma. interp="BEZIER": llega deslizándose desde la pose anterior; "CONSTANT": corte seco."""
        db_track.append((f, tuple(loc), s, yaw, interp != "CONSTANT"))

    def bake_db():
        track = sorted({f: (f, l, s, y, m) for f, l, s, y, m in db_track}.values())
        for i, (f, l, s, y, m) in enumerate(track):
            nxt_smooth = i + 1 < len(track) and track[i + 1][4]
            mode = "BEZIER" if nxt_smooth else "CONSTANT"
            key(db.root, "location", f, l, interp=mode)
            key(db.root, "scale", f, (s, s, s), interp=mode)
            key(db.root, "rotation_euler", f, (0, 0, y), interp=mode)

    def show(o, f, s=1.0):
        key(o, "scale", f, (s, s, s), interp="CONSTANT")

    def hide(o, f):
        key(o, "scale", f, (0, 0, 0), interp="CONSTANT")

    def park_all(f, keep=()):
        for a in people:
            if a not in keep:
                put(a, f, FAR)

    def hands_to_mouth(a, f):
        for sh in a.shoulders:
            key(sh, "rotation_euler", f, interp="BEZIER")
            key(sh, "rotation_euler", f + 6, (-2.55, 0.25 * (1 if sh is a.shoulders[0] else -1), 0))

    def arms_rest(a, f):
        a.arms(f, "rest", dur=3)

    def look_day(f):
        looks.at(f, "day")
        gray.state(f, (45, 8, 8), r1=-5, r2=-5, sky=1.0)

    def look_gray(f, name="gray"):
        looks.at(f, name)
        gray.state(f, (45, 8, 8), r1=400, r2=-5, sky=0.3)

    shots = []

    def shot(word):
        def deco(fn):
            shots.append((word, fn))
            return fn
        return deco

    # ======================================================== 1. EL MUNDO
    @shot(0)
    def _(f0, f1):  # aérea: Don Bruma llega del mar
        look_day(f0)
        gray.state(f0, wd=4.0)
        dbat(f0, (5, 70, 20), 8)
        dbat(f1 - 1, (8, 48, 17), 8, interp="BEZIER")
        db.face(f0, "hum")
        cam.shot(f0, f1, (22, -62, 42), (28, 18, 2), (22, -54, 38), (26, 22, 4))

    @shot(10)
    def _(f0, f1):  # sale del mar
        dbat(f0, (5, 42, -2.5), 6)
        dbat(f0 + 24, (5, 41, 8.5), 6, interp="BEZIER")
        dbat(f1 - 1, (5, 40, 9.5), 6, interp="BEZIER")
        db.face(f0, "hum")
        cam.shot(f0, f1, (9.5, 11.5, 1.4), (5, 40, 6.5), (9.3, 13.0, 1.5), (5, 40, 7.5))

    @shot(17)
    def _(f0, f1):  # el mercado pierde color
        dbat(f0, (45, 9, 12), 3.5)
        db.face(f0, "evil")
        gray.state(f0, (45, 8, 8), r1=-3, r2=-5, sky=1.0, wd=4.0)
        gray.state(f1 - 1, (45, 8, 8), r1=55, sky=0.45, interp="BEZIER")
        for i, v in enumerate(vend):
            v.face(f0 + i * 4, "wow")
        cam.shot(f0, f1, (45, -17, 3.5), (45, 5, 5.5), (45, -14, 3.3), (45, 5, 5.5))

    @shot(22)
    def _(f0, f1):  # toca un mango
        look_day(f0)
        obj_at(demo_table, f0, (40, -3, 0))
        gray.state(f0, (40, -3, 1.3), r1=-5, r2=-5, sky=1.0, wd=0.3)
        fog = [sphere(f"dedo_niebla{k}", 0.35 - k * 0.07, (0, 0, 0), "#9aa0aa", seg=12) for k in range(3)]
        for k, o in enumerate(fog):
            o["keep"] = 1
            key(o, "location", f0, (42.6 + k * 0.5, -3.1, 1.55 + k * 0.1), interp="BEZIER")
            key(o, "location", f1 + 20, (40.35 + k * 0.45, -3.1, 1.45 + k * 0.1), interp="BEZIER")
            hide(o, f0 - 1)
            show(o, f0)
            hide(o, f1 + 21)
        cam.shot(f0, f1, (39.6, -5.2, 1.7), (40, -3, 1.3), (39.7, -4.7, 1.6), (40, -3, 1.3))

    @shot(26)
    def _(f0, f1):  # el mango queda gris
        gray.state(f0, (40, -3, 1.3), r1=-0.3, wd=0.3)
        gray.state(f0 + 14, (40, -3, 1.3), r1=0.75, interp="BEZIER")
        cam.shot(f0, f1, (39.75, -4.3, 1.5), (40, -3, 1.3), (39.85, -3.95, 1.45), (40, -3, 1.3))

    @shot(31)
    def _(f0, f1):  # toca una guacamaya
        obj_at(demo_table, f0, FAR)
        obj_at(perch, f0, (8, -6, 0))
        gray.state(f0, (8, -6, 2.4), r1=-5, wd=0.3)
        parrot.flap(f0 + 5, f0 + 25, speed=3, amp=0.6)
        cam.shot(f0, f1, (8.6, -8.4, 2.6), (8, -6, 2.5), (8.5, -7.8, 2.6), (8, -6, 2.5))

    @shot(34)
    def _(f0, f1):  # la guacamaya queda gris
        gray.state(f0, (8, -6, 2.5), r1=-0.3, wd=0.3)
        gray.state(f0 + 16, (8, -6, 2.5), r1=1.25, interp="BEZIER")
        cam.shot(f0, f1, (8.3, -7.6, 2.55), (8, -6, 2.55), (8.25, -7.2, 2.55), (8, -6, 2.55))

    @shot(39)
    def _(f0, f1):  # toca a mi abuela
        obj_at(perch, f0, FAR)
        obj_at(chair, f0, (33.5, 9.6, 0))
        put(abuela, f0, (33.5, 9.55, 0.45))
        abuela.face(f0, "proud")
        for hp in abuela.hips:
            key(hp, "rotation_euler", f0, -1.4, index=0, interp="CONSTANT")
        gray.state(f0, (33.5, 9.5, 1.5), r1=-5, wd=0.5)
        for k in range(0, f1 - f0 + 60, 16):
            key(chair, "rotation_euler", f0 + k, 0.06 * (1 if (k // 16) % 2 else -1), index=0, interp="BEZIER")
            key(abuela.root, "rotation_euler", f0 + k, 0.06 * (1 if (k // 16) % 2 else -1), index=0, interp="BEZIER")
        cam.shot(f0, f1, (33.5, 5.3, 1.9), (33.5, 9.5, 1.6), (33.5, 6.1, 1.85), (33.5, 9.5, 1.6))

    @shot(43)
    def _(f0, f1):  # ...y ni se da cuenta
        gray.state(f0, (33.5, 9.5, 1.5), r1=-0.5, wd=0.5)
        gray.state(f0 + 18, (33.5, 9.5, 1.5), r1=1.9, interp="BEZIER")
        abuela.face(f0 + 20, "happy")
        cam.shot(f0, f1, (34.4, 6.4, 1.8), (33.5, 9.5, 1.7), (34.2, 6.9, 1.8), (33.5, 9.5, 1.7))

    @shot(50)
    def _(f0, f1):  # una regla (letrero)
        obj_at(chair, f0, FAR)
        put(abuela, f0, FAR)
        gray.state(f0, (45, 8, 8), r1=-5, wd=4.0)
        obj_at(sign, f0, (27.5, -4.0, 0), 0.25)
        cam.shot(f0, f1, (27.0, -8.6, 2.4), (27.5, -4.0, 2.6), (27.2, -6.7, 2.55), (27.5, -4.0, 2.6))

    @shot(55)
    def _(f0, f1):  # nadie hace ruido
        obj_at(sign, f0, FAR)
        looks.at(f0, "gray")
        dbat(f0, (45, 9, 12), 3.5)
        db.face(f0, "evil")
        gray.state(f0, (45, 8, 8), r1=26, r2=-5, sky=0.55)
        for i, k in enumerate(kids[:4]):
            put(k, f0, (41 + i * 2.2, -2.5 + (i % 2) * 0.8, 0), 0.0)
            hands_to_mouth(k, f0 + 2)
            k.face(f0, "worried")
        for v in vend:
            hands_to_mouth(v, f0 + 4)
        cam.shot(f0, f1, (45, -11, 2.4), (45, 1, 3.0), (45, -9.8, 2.5), (45, 1, 3.2))

    @shot(62)
    def _(f0, f1):  # ni un grito
        kids[0].face(f0, eyes="wide", mouth="flat")
        cam.shot(f0, f1, (41.0, -5.0, 1.95), (41, -2.5, 1.95), (41.0, -4.6, 1.95), (41, -2.5, 1.95))

    @shot(65)
    def _(f0, f1):  # ni un pito
        put(fishers[0], f0, (47.5, -3.2, 0), 0.4)
        fishers[0].face(f0, "worried")
        w = FX.whistle("pito_escondido", fishers[0].shoulders[1], (0, 0.2, -0.85))
        key(fishers[0].shoulders[1], "rotation_euler", f0, (0.9, 0, 0), interp="CONSTANT")
        fishers[0].look(f0 + 4, yaw=0.5, dur=6)
        fishers[0].look(f0 + 14, yaw=-0.5, dur=6)
        cam.shot(f0, f1, (49.5, -5.6, 1.9), (47.5, -3.2, 1.6), (49.2, -5.1, 1.9), (47.5, -3.2, 1.6))

    @shot(68)
    def _(f0, f1):  # nada: calle en silencio
        put(fishers[0], f0, FAR)
        fog_puffs((45, -1, 0.8), f0, f0 + 10, f1 + 10, f1 + 20, n=8, spread=6)
        cam.shot(f0, f1, (38, -6.5, 0.45), (52, 0, 1.0), (38.6, -6.5, 0.5), (52, 0, 1.0))

    @shot(69)
    def _(f0, f1):  # el ruido lo pone bravo
        park_all(f0)
        db.face(f0, "angry")
        db.laugh(f0 + 6, f0 + 30, 0.05)
        cam.shot(f0, f1, (45, -1.0, 12.4), (45, 9, 12.2), (45, 0.6, 12.4), (45, 9, 12.2))

    @shot(76)
    def _(f0, f1):  # lo raro
        looks.at(f0, "gray")
        db.face(f0, "evil")
        cam.shot(f0, f1, (45, -2.5, 12.6), (45, 9, 12.6), (45, 0.8, 12.55), (45, 9, 12.55))

    @shot(81)
    def _(f0, f1):  # siempre llega tarareando
        db.face(f0, "hum")
        FX.notes("nota_a", (45, 5.0, 10.9), f0, f1 + 20, n=8, color="#ffffff", drift=(-2.5, -1.5, 2.2), size=1.4)
        cam.shot(f0, f1, (36.5, -2.5, 9.8), (44, 8, 11.6), (37.5, -1.5, 10.1), (44, 8, 11.6))

    @shot(86)
    def _(f0, f1):  # bajito
        FX.notes("nota_b", (45, 5.4, 10.95), f0, f1 + 10, n=4, color="#ffffff", drift=(-0.6, -0.8, 0.9), size=0.6)
        cam.shot(f0, f1, (45.2, 2.6, 11.2), (45, 6, 11.05), (45.2, 3.0, 11.2), (45, 6, 11.05))

    @shot(87)
    def _(f0, f1):  # no se sabe la canción
        db.face(f0 + 8, "confused")
        db.look(f0 + 8, 0.05, 0.03)
        cam.shot(f0, f1, (45, -1.6, 12.0), (45, 9, 12.2), (45, -0.6, 12.0), (45, 9, 12.2))

    # ======================================================== 2. TICO
    @shot(95)
    def _(f0, f1):  # yo me llamo Tico
        look_day(f0)
        dbat(f0, (45, 200, -60), 0.01)
        put(tico, f0, (44, -2.5, 0), 0.0)
        tico.face(f0, "happy")
        key(tico.shoulders[1], "rotation_euler", f0 + 2, (0, 0, 0))
        for k in range(4):
            key(tico.shoulders[1], "rotation_euler", f0 + 6 + k * 5, (0, -2.6 - 0.35 * (k % 2), 0), interp="BEZIER")
        key(tico.shoulders[1], "rotation_euler", f1 - 2, (0, 0, 0))
        cam.shot(f0, f1, (44, -7.2, 1.85), (44, -2.5, 1.75), (44, -6.2, 1.8), (44, -2.5, 1.75))

    @shot(99)
    def _(f0, f1):  # el morral más ruidoso
        put(tico, f0, (42, -2.5, 0), -math.pi / 2)
        tico.move(f0, f1, (42, -2.5, 0), (45.5, -2.5, 0), gait="walk", face=False)
        key(tico.root, "rotation_euler", f0, -math.pi / 2 + math.pi, index=2, interp="CONSTANT")
        tico.face(f0, "proud")
        cam.shot(f0, f1, (42.2, -6.6, 1.7), (43.2, -2.5, 1.5), (44.6, -6.6, 1.7), (45.4, -2.5, 1.5), ease="LINEAR")

    @shot(108)
    def _(f0, f1):  # mesa: cascabeles, tapa, pito, armónica
        park_all(f0)
        obj_at(props_table, f0, (44, -6.5, 0))
        for o, w in ((p_bells, 108), (p_lid, 110), (p_whistle, 114), (p_harm, 118)):
            FX.pop_in(o, W(w) + 2)
        cam.shot(f0, f1, (44, -8.0, 3.7), (44, -6.45, 1.0), (44, -7.6, 3.35), (44, -6.45, 1.0))

    @shot(121)
    def _(f0, f1):  # cuando camino, sueno
        obj_at(props_table, f0, FAR)
        put(tico, f0, (44, 1.5, 0), 0.0)
        tico.move(f0, f1, (44, 1.5, 0), (44, -1.8, 0), gait="walk")
        tico.face(f0, "happy")
        vend[2].look(f0 + 6, yaw=-0.6, dur=8)
        FX.rings("onda_cam", (44.3, 0.7, 1.5), f0 + 12, n=2, color="#ffd23f", big=1.5)
        cam.shot(f0, f1, (44, -6.5, 1.7), (44, 0, 1.5), (44, -6.2, 1.7), (44, -1, 1.5))

    @shot(124)
    def _(f0, f1):  # cuando corro, sueno más
        put(tico, f0, (37, -1.8, 0), math.pi / 2)
        tico.move(f0, f1, (37, -1.8, 0), (47, -1.8, 0), gait="run")
        tico.face(f0, "laugh")
        FX.rings("onda_corre", (39, -1.5, 1.6), f0 + 6, n=3, color="#ffd23f", big=2.0)
        cam.follow(f0, f1, tico.root, offset=(1.8, -6.0, 1.3), look_offset=(0.4, 0, 1.35))

    @shot(128)
    def _(f0, f1):  # cuando me escondo...
        obj_at(hide_stack, f0, (45, -3.4, 0))
        put(tico, f0, (45.1, -2.55, -0.35), 0.0)
        tico.face(f0, "sheepish")
        put(kids[1], f0, (47.6, -4.4, 0), 0.6)
        hands_to_mouth(kids[1], f0)
        kids[1].face(f0, eyes="closed", mouth="smile")
        cam.shot(f0, f1, (44.2, -8.6, 1.6), (44.2, -3.4, 1.5), (44.3, -7.9, 1.6), (44.4, -3.4, 1.5))

    @shot(131)
    def _(f0, f1):  # ...también sueno
        arms_rest(kids[1], f0)
        kids[1].face(f0, "laugh")
        kids[1].arms(f0 + 2, "point", dur=4)
        key(kids[1].root, "rotation_euler", f0, 1.0, index=2, interp="CONSTANT")
        FX.rings("onda_esc", (45.6, -2.4, 1.9), f0, n=3, color="#ffd23f", big=1.6)
        tico.face(f0 + 6, "sheepish")
        cam.shot(f0, f1, (42.6, -7.6, 1.8), (44.0, -3.3, 1.5), (42.8, -7.1, 1.8), (44.0, -3.3, 1.5))

    @shot(133)
    def _(f0, f1):  # Pacho me puso Cascabel
        obj_at(hide_stack, f0, FAR)
        put(kids[1], f0, FAR)
        put(tico, f0, (44, -3.6, 0), math.pi)
        put(pacho, f0, (44.3, -0.6, 0), 0.0)
        pacho.face(f0, "laugh")
        pacho.arms(f0 + 2, "point", dur=4)
        key(pacho.root, "rotation_euler", f0 + 2, 0.15, index=0, interp="BEZIER")
        cam.shot(f0, f1, (42.7, -6.6, 1.7), (44.4, -0.6, 2.4), (42.9, -6.0, 1.7), (44.4, -0.6, 2.5))

    @shot(139)
    def _(f0, f1):  # todo el colegio
        put(tico, f0, (44, -3.4, 0), 0.0)
        tico.face(f0, "sheepish")
        tico.arms(f0 + 4, "out", dur=6)
        for i, k in enumerate(kids):
            a = -0.9 + i * 0.45
            put(k, f0, (44 + math.sin(a) * 3.6, -0.4 + math.cos(a) * 1.0, 0), -a * 0.5)
            arms_rest(k, f0)
            k.face(f0 + i * 2, "laugh")
            k.arms(f0 + 3 + i, "point", dur=4)
        put(pacho, f0, (44.2, 0.4, 0), 0.0)
        cam.shot(f0, f1, (44, -9.4, 2.3), (44, -1.4, 1.7), (44, -8.6, 2.2), (44, -1.4, 1.7))

    @shot(146)
    def _(f0, f1):  # mi abuela siempre dice
        park_all(f0, keep=(tico, abuela))
        obj_at(chair, f0, (33.5, 9.6, 0))
        put(abuela, f0, (33.5, 9.55, 0.45))
        put(tico, f0, (35.0, 8.7, 0), -0.5)
        tico.face(f0, "happy")
        abuela.face(f0, "proud")
        cam.shot(f0, f1, (34.1, 5.0, 1.85), (34.1, 9.2, 1.55), (34.1, 5.7, 1.8), (34.1, 9.2, 1.55))

    @shot(152)
    def _(f0, f1):  # lo que suena, encuentra el camino
        abuela.face(f0, "smile")
        abuela.arms(f0 + 2, "point", dur=6)
        cam.shot(f0, f1, (33.4, 7.45, 2.2), (33.5, 9.5, 2.2), (33.45, 7.8, 2.2), (33.5, 9.5, 2.2))  # cabeza completa en cuadro

    @shot(158)
    def _(f0, f1):  # la olla de los frijoles
        obj_at(stove, f0, (31.8, 9.3, 0))
        FX.rattle(lid_pot, f0, f1 + 10, rr)
        put(tico, f0, (33.0, 8.4, 0), -0.6)
        tico.face(f0 + 10, eyes="determined", mouth="flat")
        fog_puffs((31.8, 9.3, 1.9), f0, f0 + 12, f1, f1 + 12, n=4, spread=0.4)
        cam.shot(f0, f1, (33.4, 5.4, 1.9), (32.4, 9.0, 1.4), (33.3, 6.0, 1.85), (32.4, 9.0, 1.4))

    # ======================================================== 3. NO SE FUE
    @shot(168)
    def _(f0, f1):  # este año, Don Bruma llegó
        park_all(f0)
        obj_at(chair, f0, FAR)
        obj_at(stove, f0, FAR)
        looks.at(f0, "gray")
        gray.state(f0, (45, 8, 8), r1=-5, r2=-5, sky=0.6)
        dbat(f0, (12, 95, 20), 7.5)
        dbat(f1 - 1, (14, 55, 17), 7.5, interp="BEZIER")
        db.face(f0, "evil")
        cam.shot(f0, f1, (12, 2, 3.5), (13, 40, 12), (12, 6, 3.6), (13, 40, 13))

    @shot(174)
    def _(f0, f1):  # y no se fue
        look_gray(f0)
        dbat(f0, (45, 9, 12), 3.5)
        db.face(f0, "evil")
        cam.shot(f0, f1, (45, -17, 3.2), (45, 5, 6.5), (45, -15.5, 3.2), (45, 5, 6.5))

    for w_, lk, dz in ((178, "gray_am", 0), (180, "gray", 0.6), (182, "gray_pm", 1.2)):
        def mk(lk=lk, dz=dz):
            def _(f0, f1):  # un día, dos días, tres días
                looks.at(f0, lk)
                dbat(f0, (45 + dz, 9, 12 + dz * 0.3), 3.5)
                cam.shot(f0, f1, (56, -13, 3.0), (44.6, 7, 8.0))  # Don Bruma completo y centrado sobre el mercado
            return _
        shots.append((w_, mk()))

    @shot(184)
    def _(f0, f1):  # gris el mercado
        looks.at(f0, "gray")
        for i, v in enumerate(vend):
            v.face(f0, "sad")
        cam.shot(f0, f1, (34, -1.6, 1.9), (36, 4.6, 1.6), (40, -1.6, 1.9), (42, 4.6, 1.6), ease="LINEAR")

    @shot(187)
    def _(f0, f1):  # gris el río
        key(chigui.root, "location", f0, (65.4, -6, 0), interp="CONSTANT")
        key(chigui.root, "rotation_euler", f0, math.pi / 2 + 0.3, index=2, interp="CONSTANT")
        cam.shot(f0, f1, (61.5, -10.2, 1.5), (68, -4, 0.6), (62.2, -9.6, 1.5), (68, -4, 0.6))

    @shot(190)
    def _(f0, f1):  # grises hasta las arepas
        key(chigui.root, "location", f0, FAR, interp="CONSTANT")
        obj_at(props_table, f0, (44, -6.5, 0))
        for o in (p_bells, p_lid, p_whistle, p_harm):
            hide(o, f0)
        for o in [plate] + arepas:
            show(o, f0)
        put(vend[1], f0, (44, -5.2, 0), math.pi)
        vend[1].face(f0, "sad")
        cam.shot(f0, f1, (44, -8.2, 2.5), (44, -6.6, 1.05), (44, -7.8, 2.3), (44, -6.6, 1.05))

    @shot(194)
    def _(f0, f1):  # las guacamayas daban vueltas
        obj_at(props_table, f0, FAR)
        put(vend[1], f0, (31.5 + 7, 5.9, 0), 0.0)
        birds = FX.flock(Macaw, "bandada_gris", (84, 2), 4.5, 10.5, 6, f0 - 10, f1 + 10, turns=0.8)
        for b in birds:
            key(b.root, "scale", f0 - 11, (0, 0, 0), interp="CONSTANT")
            key(b.root, "scale", f0 - 10, (2.4, 2.4, 2.4), interp="CONSTANT")
            key(b.root, "scale", f1 + 11, (0, 0, 0), interp="CONSTANT")
        fog_puffs((84, 6, 11), f0, f0 + 10, f1, f1 + 10, n=10, spread=8)
        cam.shot(f0, f1, (82.5, -9.5, 1.6), (84, 3, 9.8), (83.0, -8.5, 1.7), (84, 3, 10.4))

    @shot(204)
    def _(f0, f1):  # Mora sacó su ventilador gigante
        obj_at(fan.root, f0, (49.5, -4.2, 0), 0.0)
        fan.root.scale = (1, 1, 1)
        key(fan.root, "location", f0, (49.5, -4.2, 0), interp="LINEAR")
        key(fan.root, "location", f1 - 1, (47.6, -2.6, 0), interp="CONSTANT")
        put(mora, f0, (50.4, -4.6, 0), 0.9)
        mora.move(f0, f1, (50.4, -4.6, 0), (48.5, -3.0, 0), gait="walk")
        mora.face(f0, "determined")
        mora.arms(f0, "reach", dur=4)
        cam.shot(f0, f1, (44.6, -8.2, 1.7), (48.4, -3.4, 1.6), (45.0, -7.6, 1.7), (48.0, -3.0, 1.6))

    @shot(209)
    def _(f0, f1):  # se le enredó en las aspas
        fan.spin(f0, f1 - 12, 5.0)
        c = Vector((47.6, -1.2, 2.2))
        dbat(f0, (47.6, 3, 5.5), 1.5)
        for k in range(9):
            a = k / 8 * 2 * math.pi * 1.5
            key(db.root, "location", int(f0 + 4 + k * (f1 - f0 - 16) / 8), c + Vector((math.cos(a) * 1.3, 0.6 + math.sin(a) * 0.3, math.sin(a) * 1.0)), interp="BEZIER")
        key(db.root, "rotation_euler", f0 + 4, 0.0, index=1, interp="LINEAR")
        key(db.root, "rotation_euler", f1 - 12, 4 * math.pi, index=1, interp="CONSTANT")
        key(db.root, "rotation_euler", f1 - 11, 0.0, index=1, interp="CONSTANT")
        db.face(f0 + 4, "wow")
        fog_puffs((47.6, -1.4, 2.2), f1 - 14, f1 - 6, f1 + 20, f1 + 30, n=6, spread=1.0)
        put(mora, f0, (49.9, -3.2, 0), -1.85)
        mora.arms(f0, "rest", dur=2)
        mora.face(f0 + 10, "wow")
        mora.arms(f1 - 12, "out", dur=4)
        cam.shot(f0, f1, (47.4, -10.2, 2.6), (48.9, -2.0, 2.2), (47.6, -9.3, 2.5), (48.9, -2.0, 2.2))

    @shot(217)
    def _(f0, f1):  # NOCHE: los pescadores prenden antorchas
        put(mora, f0, FAR)
        obj_at(fan.root, f0, FAR)
        looks.at(f0, "night")
        dbat(f0, (2, 34, 11), 5)
        db.face(f0, "evil")
        for i, (t, p) in enumerate(zip(torches, ((0, 14.5, 0), (3.2, 16, 0), (-3.0, 16.2, 0)))):
            obj_at(t.root, f0, p)
            t.ignite(f0 + 6 + i * 10)
            t.flicker(f0 + 14 + i * 10, f1 + 30, rr)
        for i, (fi, p) in enumerate(zip(fishers, ((0.9, 13.6, 0), (4.1, 15.2, 0), (-2.0, 15.3, 0)))):
            put(fi, f0, p, math.pi + 0.3 * (i - 1))
            fi.face(f0, "determined")
            fi.arms(f0 + 4 + i * 10, "reach", dur=6)
        cam.shot(f0, f1, (0.8, 6.2, 1.8), (0.8, 15, 2.4), (0.8, 7.2, 1.85), (0.8, 15, 2.5))

    @shot(221)
    def _(f0, f1):  # se tragó la luz
        dbat(f0, (2, 30, 10), 5)
        dbat(f0 + 26, (1, 18, 4.5), 5, interp="BEZIER")
        db.face(f0, "evil")
        for i, t in enumerate(torches):
            t.die(f0 + 16 + i * 6, f0 + 24 + i * 6)
        for fi in fishers:
            fi.face(f0 + 20, "wow")
            fi.arms(f0 + 20, "out", dur=4)
        cam.shot(f0, f1, (1.0, 3.6, 2.6), (1.0, 16, 4.0), (1.0, 4.4, 2.6), (1.0, 16, 4.0))

    @shot(227)
    def _(f0, f1):  # Pacho sube a la palma
        for fi in fishers:
            put(fi, f0, FAR)
        for t in torches:
            obj_at(t.root, f0, FAR)
        look_gray(f0)
        dbat(f0, (40, 6, 11), 3.5)
        db.face(f0, "evil")
        put(pacho, f0, (30, -8.95, 0.3), 0.0)
        key(pacho.root, "location", f0, (30, -8.95, 0.3), interp="LINEAR")
        key(pacho.root, "location", f1 - 1, (30, -8.95, 3.3), interp="CONSTANT")
        pacho.arms(f0, "reach", dur=2)
        pacho.face(f0, "determined")
        for k in range(0, f1 - f0, 8):
            key(pacho.shoulders[0], "rotation_euler", f0 + k, (-2.4 if (k // 8) % 2 else -1.6, 0, 0), interp="BEZIER")
            key(pacho.shoulders[1], "rotation_euler", f0 + k, (-1.6 if (k // 8) % 2 else -2.4, 0, 0), interp="BEZIER")
        cam.shot(f0, f1, (27.0, -13.5, 1.0), (30, -8.5, 3.6), (27.4, -12.8, 1.2), (30, -8.5, 4.4))

    @shot(236)
    def _(f0, f1):  # ¡VETE!
        put(pacho, f0, (30.32, -8.02, 3.3), math.pi * 0.815)  # del lado de la palma que mira a Don Bruma, sin atravesar el tronco
        pacho.face(f0, "shout")
        pacho.arms(f0, "rest", dur=1)
        key(pacho.shoulders[1], "rotation_euler", f0 + 1, (-2.8, -0.3, 0), interp="CONSTANT")
        cam.shake(f0, f0 + 12, 0.06)
        cam.shot(f0, f1, (33.9, -7.0, 6.0), (30.3, -8.1, 5.0), (33.5, -7.2, 5.9), (30.3, -8.1, 5.0))

    @shot(237)
    def _(f0, f1):  # y Don Bruma...
        put(pacho, f0, FAR)
        dbat(f0, (45, 9, 12), 3.5)
        db.face(f0 + 4, "sad")
        cam.shot(f0, f1, (45, -0.2, 12.2), (45, 9, 12.1), (45, 0.6, 12.2), (45, 9, 12.1))

    @shot(240)
    def _(f0, f1):  # se puso a llover
        FX.rain("gota_lluvia", (45, 5, 0), (26, 16), 10.5, f0, W(252), n=320)
        cam.shot(f0, f1, (45, -15, 2.6), (45, 4, 5.5), (45, -14, 2.6), (45, 4, 5.8))

    @shot(244)
    def _(f0, f1):  # despacito
        db.tear(f0 + 4, 1)
        db.tear(f0 + 18, -1)
        cam.shot(f0, f1, (45.3, 2.6, 11.6), (45, 9, 11.5), (45.3, 3.1, 11.6), (45, 9, 11.5))

    @shot(245)
    def _(f0, f1):  # llorar sin hacer ruido: Tico bajo la lluvia
        put(tico, f0, (44, -2.5, 0), math.pi)
        tico.face(f0, "sad")
        tico.look(f0, pitch=0.5, dur=4)
        cam.shot(f0, f1, (43.0, -5.6, 0.85), (44.5, -1.0, 3.6), (43.2, -5.1, 0.9), (44.5, -1.0, 3.8))

    # ======================================================== 4. EL GIRO
    @shot(252)
    def _(f0, f1):  # ahí entendí
        put(tico, f0, (44, -2.5, 0), 0.0)
        tico.look(f0, pitch=0.0, dur=1)
        tico.face(f0 + 3, "wow")
        cam.shot(f0, f1, (44, -4.25, 2.15), (44, -2.5, 2.12), (44, -3.75, 2.13), (44, -2.5, 2.12))

    @shot(254)
    def _(f0, f1):  # no tarareaba para asustar
        put(tico, f0, FAR)
        db.face(f0, "hum")
        FX.notes("nota_c", (45, 5.0, 10.9), f0, f1 + 20, n=7, color="#ffffff", drift=(-2.2, -1.2, 2.4), size=1.4, seed=7)
        cam.shot(f0, f1, (37.5, -2.0, 10.0), (44, 8, 11.6), (38.5, -1.0, 10.2), (44, 8, 11.6))

    @shot(260)
    def _(f0, f1):  # tarareaba para llamar
        dbat(f0, (45, 9, 12), 3.5, yaw=0.0)
        dbat(f1 - 1, (45, 9, 12), 3.5, yaw=-0.7, interp="BEZIER")
        db.face(f0, "lost")
        FX.notes("nota_d", (46, 6.5, 11.5), f0, f1 + 20, n=7, color="#ffffff", drift=(6, 7, 2.0), size=1.4, seed=9)
        cam.shot(f0, f1, (33, 0, 10.5), (46, 9, 11.8), (34, 0.5, 10.6), (46, 9, 11.8))

    @shot(263)
    def _(f0, f1):  # estaba perdido
        dbat(f0, (45, 9, 12), 3.5, yaw=-0.3)
        db.face(f0, "lost")
        db.look(f0, -0.06, 0.0)
        db.look(f0 + 15, 0.06, 0.0)
        cam.shot(f0, f1, (25, -48, 38), (45, 9, 9), (26, -45, 37), (45, 9, 9))

    @shot(265)
    def _(f0, f1):  # toda la isla le había hecho silencio
        dbat(f0, (45, 9, 12), 3.5)
        for i, k in enumerate(kids[:4]):
            put(k, f0, (41 + i * 2.2, -2.5 + (i % 2) * 0.8, 0), 0.0)
            hands_to_mouth(k, f0 + 2)
            k.face(f0, "worried")
        for v in vend:
            v.face(f0, "worried")
        put(abuela, f0, (35.5, -2.8, 0), 0.3)
        for hp in abuela.hips:
            key(hp, "rotation_euler", f0, 0.0, index=0, interp="CONSTANT")
        key(abuela.root, "rotation_euler", f0, 0.0, index=0, interp="CONSTANT")
        hands_to_mouth(abuela, f0 + 3)
        cam.shot(f0, f1, (38, -9.5, 1.9), (44, 0, 2.0), (39, -9.0, 1.9), (45, 0, 2.0))

    @shot(273)
    def _(f0, f1):  # lo que suena, encuentra el camino
        park_all(f0, keep=(tico,))
        put(tico, f0, (44, -2.5, 0), 0.0)
        tico.face(f0, "determined")
        cam.shot(f0, f1, (44, -5.4, 1.95), (44, -2.5, 2.0), (44, -4.7, 1.98), (44, -2.5, 2.0))

    @shot(279)
    def _(f0, f1):  # me puse el morral
        tico.arms(f0, "rest", dur=2)
        for k in range(3):
            key(tico.shoulders[0], "rotation_euler", f0 + 2 + k * 8, (-1.2 if k % 2 == 0 else -0.4, 0.4, 0), interp="BEZIER")
            key(tico.shoulders[1], "rotation_euler", f0 + 2 + k * 8, (-1.2 if k % 2 == 0 else -0.4, -0.4, 0), interp="BEZIER")
        tico.arms(f1 - 4, "rest", dur=3)
        cam.shot(f0, f1, (45.6, -5.6, 1.8), (44, -2.5, 1.6), (45.2, -5.2, 1.8), (44, -2.5, 1.6))

    @shot(283)
    def _(f0, f1):  # y caminé hacia la playa
        put(tico, f0, (38, -1.5, 0), -math.pi / 2)
        tico.move(f0, f1, (38, -1.5, 0), (33, -1.5, 0), gait="walk")
        cam.shot(f0, f1, (42.5, -2.2, 2.2), (36, -1.5, 3.5), (39.5, -2.2, 2.3), (32, -1.5, 4.0))

    @shot(288)
    def _(f0, f1):  # clin
        put(tico, f0, (30, -2.5, 0), 0.0)
        show(t_bells, f0)
        key(tico.shoulders[1], "rotation_euler", f0, (-1.3, 0, 0), interp="CONSTANT")
        for k in range(4):
            key(t_bells, "rotation_euler", f0 + k * 3, (0, 0.4 * (1 if k % 2 else -1), 0), interp="BEZIER")
        FX.rings("onda_clin", (30.25, -3.45, 1.6), f0 + 2, n=1, color="#ffd23f", big=0.9)
        cam.shot(f0, f1, (29.6, -5.0, 1.8), (30.3, -3.3, 1.55), (29.7, -4.7, 1.75), (30.3, -3.3, 1.55))

    @shot(289)
    def _(f0, f1):  # nada
        hide(t_bells, f0)
        db.face(f0, "lost")
        cam.shot(f0, f1, (29, -11, 2.0), (40, 6, 10), (29.2, -10.6, 2.0), (40, 6, 10))

    @shot(290)
    def _(f0, f1):  # saqué la tapa de olla
        tico.arms(f0, "rest", dur=1)
        tico.face(f0, "determined")
        key(tico.shoulders[0], "rotation_euler", f0 + 2, (-1.35, 0.2, 0))
        FX.pop_in(t_lid, f0 + 4)
        cam.shot(f0, f1, (30, -6.0, 1.8), (30, -2.5, 1.6), (30, -5.5, 1.8), (30, -2.5, 1.6))

    def clang(f0, f1, campos, camtgt, dist):
        key(tico.shoulders[1], "rotation_euler", f0, (-0.6, 0, 0), interp="BEZIER")
        key(tico.shoulders[1], "rotation_euler", f0 + 4, (-1.75, -0.45, 0), interp="BEZIER")
        key(tico.shoulders[1], "rotation_euler", f0 + 9, (-0.9, 0, 0), interp="BEZIER")
        FX.rings(f"onda_clang{f0}", (29.8, -3.3, 1.6), f0 + 4, n=3, color="#ffffff", big=2.6)
        cam.shake(f0 + 4, f0 + 12, 0.05)
        cam.shot(f0, f1, campos, camtgt, None, None)

    shots.append((295, lambda f0, f1: clang(f0, f1, (30.0, -6.4, 1.7), (30, -2.5, 1.6), 0)))
    shots.append((296, lambda f0, f1: clang(f0, f1, (27.6, -5.2, 0.9), (30, -2.5, 2.0), 0)))
    shots.append((297, lambda f0, f1: clang(f0, f1, (30.4, -4.4, 1.9), (30, -2.7, 1.7), 0)))

    @shot(298)
    def _(f0, f1):  # Don Bruma se movió
        dbat(f0, (45, 9, 12), 3.5)
        dbat(f0 + 18, (41, 6.5, 11.5), 3.5, yaw=0.25, interp="BEZIER")
        db.face(f0 + 4, "wow")
        cam.shot(f0, f1, (28.4, -6.4, 1.3), (40, 6, 9.5), (28.6, -6.2, 1.3), (40, 6, 9.8))

    @shot(302)
    def _(f0, f1):  # un poquito
        dbat(f0, (41, 6.5, 11.5), 3.5, yaw=0.25)
        dbat(f1 - 1, (40.5, 6.0, 11.4), 3.5, yaw=0.28, interp="BEZIER")
        db.look(f0, -0.05, -0.04)
        cam.shot(f0, f1, (39.4, -1.6, 11.2), (40.6, 6, 11.3), (39.5, -1.2, 11.2), (40.6, 6, 11.3))

    @shot(304)
    def _(f0, f1):  # soplé el pito con todas mis fuerzas
        hide(t_lid, f0)
        tico.arms(f0, "rest", dur=1)
        show(t_whistle, f0 + 4)
        tico.face(f0, eyes="determined", mouth="o")
        key(tico.head, "scale", f0 + 4, (1, 1, 1), interp="BEZIER")
        key(tico.head, "scale", f1 - 2, (1.12, 1.05, 1.02), interp="BEZIER")
        cam.shot(f0, f1, (30, -4.3, 2.15), (30, -2.5, 2.1), (30, -3.8, 2.13), (30, -2.5, 2.1))

    @shot(311)
    def _(f0, f1):  # ¡PRIIIII!
        key(tico.head, "scale", f0, (1, 1, 1), interp="CONSTANT")
        tico.face(f0, eyes="closed", mouth="o")
        FX.rings("onda_pito", (30, -3.4, 2.2), f0, n=5, color="#fff3a0", big=6.0, rot=(math.pi / 2 - 0.4, 0, 0))
        cam.shake(f0, f0 + 20, 0.08)
        dbat(f0, (40.5, 6.0, 11.4), 3.5, yaw=0.28)
        db.face(f0 + 8, "wow")
        cam.shot(f0, f1, (26.5, -7.4, 0.9), (34, 1.5, 6.0), (26.8, -7.0, 0.95), (34, 1.5, 6.0))

    @shot(312)
    def _(f0, f1):  # y Don Bruma me siguió
        hide(t_whistle, f0)
        tico.face(f0, "happy")
        put(tico, f0, (25, -1.0, 0), -2.4)
        tico.move(f0, f1, (25, -1.0, 0), (19, 8.0, 0), gait="walk")
        dbat(f0, (33, 3, 10), 3.0, yaw=0.5)
        dbat(f1 - 1, (25.5, 9, 9), 3.0, yaw=0.6, interp="BEZIER")
        db.face(f0, "wow")
        cam.shot(f0, f1, (7, -11, 6.0), (24, 5, 6), (7.5, -10, 6.0), (22, 7, 6))

    @shot(317)
    def _(f0, f1):  # paso a paso
        put(tico, f0, (18.5, 8.8, 0), -2.4)
        tico.move(f0, f1, (18.5, 8.8, 0), (15.5, 13.0, 0), gait="walk")
        cam.follow(f0, f1, tico.root, offset=(1.6, -1.6, 0.45), look_offset=(0, 0, 0.35))

    @shot(320)
    def _(f0, f1):  # hasta el mar
        put(tico, f0, (12, 17.5, 0), -2.6)
        tico.move(f0, f1, (12, 17.5, 0), (10, 21.0, 0), gait="walk")
        dbat(f0, (16, 18, 8.5), 3.0, yaw=0.5)
        dbat(f1 - 1, (11, 25, 7.5), 3.0, yaw=0.0, interp="BEZIER")
        cam.shot(f0, f1, (9.0, 7.0, 3.6), (10.5, 24, 4.5), (9.2, 9.0, 3.4), (10.5, 25, 5.0))

    # ======================================================== colores de vuelta
    @shot(323)
    def _(f0, f1):  # los colores vuelven a caer como gotas
        put(tico, f0, (10, 21, 0), math.pi)
        dbat(f0, (11, 26, 7.5), 3.0)
        db.face(f0, "happy")
        gray.state(f0, (24, 2, 2), r1=400, r2=0, sky=0.35)
        gray.state(f1 - 1, (24, 2, 2), r2=36, sky=0.8, interp="BEZIER")
        FX.color_drops("gota", (24, 2), (30, 20), 9, f0, f1, n=110)
        looks.at(f0, "day")
        cam.shot(f0, f1, (7.5, -2.5, 3.2), (32, 1, 3.4), (8.5, -2.4, 3.3), (32, 1, 3.4))

    @shot(334)
    def _(f0, f1):  # rojo en las guacamayas
        birds = FX.flock(Macaw, "bandada_roja", (18, 6), 3.6, 7.0, 6, f0 - 6, f1 + 8, turns=0.7, seed=8)
        for b in birds:
            b.root.scale = (2.2, 2.2, 2.2)
        for b in birds:
            key(b.root, "scale", f0 - 7, (0, 0, 0), interp="CONSTANT")
            key(b.root, "scale", f0 - 6, (2.2, 2.2, 2.2), interp="CONSTANT")
            key(b.root, "scale", f1 + 9, (0, 0, 0), interp="CONSTANT")
        gray.state(f0, (18, 6, 7), r1=400, r2=0, sky=0.8)
        gray.state(f0 + 22, (18, 6, 7), r2=12, interp="BEZIER")
        cam.shot(f0, f1, (17, -4.5, 4.5), (18, 6, 7), (17.3, -3.6, 4.6), (18, 6, 7))

    @shot(338)
    def _(f0, f1):  # amarillo en los mangos
        gray.state(f0, (31.5, 4.45, 1.3), r1=400, r2=0)
        gray.state(f0 + 20, (31.5, 4.45, 1.3), r2=6.5, interp="BEZIER")
        cam.shot(f0, f1, (31.5, 0.2, 2.7), (31.5, 4.45, 1.4), (31.5, 0.8, 2.6), (31.5, 4.45, 1.4))

    @shot(342)
    def _(f0, f1):  # verde en la Ceiba
        gray.state(f0, (84, 7, 8), r1=400, r2=0)
        gray.state(f0 + 22, (84, 7, 8), r2=22, sky=1.0, interp="BEZIER")
        cam.shot(f0, f1, (84, -13, 3.2), (84, 5, 8.0), (84, -11.5, 3.4), (84, 5, 8.2))

    # ======================================================== en la orilla
    @shot(346)
    def _(f0, f1):  # tarareó su canción a medias
        looks.at(f0, "sunset")
        gray.state(f0, (24, 2, 2), r1=-5, r2=-5, sky=1.0)
        put(tico, f0, (10, 21, 0), math.pi)
        tico.face(f0, "smile")
        dbat(f0, (10.5, 30, 6.5), 2.6)
        db.face(f0, "hum")
        FX.notes("nota_e", (10.5, 27.6, 5.7), f0 + 6, f1 + 10, n=6, color="#ffffff", drift=(-1.5, -1.0, 1.8), size=1.2, seed=11)
        cam.shot(f0, f1, (2.5, 17.0, 2.4), (9.5, 26, 4.2), (3.2, 17.6, 2.4), (9.5, 26, 4.2))

    @shot(356)
    def _(f0, f1):  # saqué la armónica
        show(t_harm, f0 + 6)
        tico.face(f0, "determined")
        tico.arms(f0, "reach", dur=6)
        cam.shot(f0, f1, (10, 23.2, 2.0), (10, 21, 1.95), (10, 22.9, 2.0), (10, 21, 1.95))

    @shot(360)
    def _(f0, f1):  # y toqué el final
        tico.face(f0, eyes="closed", mouth="hum")
        FX.notes("nota_f", (10, 21.6, 2.4), f0, f1 + 12, n=6, color="#ffd23f", drift=(0.6, 4.0, 2.5), size=1.0, seed=12)
        cam.shot(f0, f1, (7.8, 22.6, 2.1), (10, 21.4, 2.1), (8.1, 22.5, 2.1), (10, 21.4, 2.1))

    @shot(364)
    def _(f0, f1):  # la cantó completa
        db.face(f0, "sing")
        db.laugh(f0 + 4, f1, 0.04)
        db.wave_arms(f0 + 4, f1, 14, 0.5)
        FX.notes("nota_g", (10.5, 27.6, 5.9), f0, f1 + 10, n=10, color="#ffd23f", drift=(-1.0, -2.0, 2.6), size=1.6, seed=13)
        cam.shot(f0, f1, (10.5, 22.8, 3.2), (10.5, 30, 6.2), (10.5, 23.6, 3.4), (10.5, 30, 6.2))

    @shot(369)
    def _(f0, f1):  # y se fue
        hide(t_harm, f0)
        tico.face(f0, "happy")
        tico.arms(f0, "rest", dur=1)
        tico.arms(f0 + 3, "up", dur=5)
        dbat(f0, (10.5, 30, 6.5), 2.6)
        dbat(f1 - 1, (14, 95, 22), 2.6, interp="BEZIER")
        db.face(f0, "happy")
        db.wave_arms(f0, f1 + 20, 12, 0.6)
        cam.shot(f0, f1, (10, 14.5, 2.2), (10.5, 40, 8), (10, 15.5, 2.3), (11, 50, 10))

    # ======================================================== el desfile
    @shot(372)
    def _(f0, f1):  # desfile de ruido
        looks.at(f0, "day")
        dbat(f0, (40, 140, 30), 1.5)
        crowd = [tico, mora, pacho] + kids + fishers
        rr2 = random.Random(4)
        for i, a in enumerate(crowd):
            row, col = divmod(i, 4)
            x0 = 52 + row * 2.2 + rr2.uniform(-0.3, 0.3)
            y0 = -3.2 + col * 1.3
            put(a, f0, (x0, y0, 0), -math.pi / 2)
            a.move(f0, f1 + 40, (x0, y0, 0), (x0 - 9, y0, 0), gait="walk")
            a.face(f0, "laugh" if i % 2 else "happy")
            a.cheer(f0 + 4 + i, f1 + 40)
        put(abuela, f0, (40.5, 3.0, 0), -0.4)
        abuela.face(f0, "happy")
        abuela.cheer(f0 + 4, f1 + 40)
        for v in vend:
            v.face(f0, "happy")
            v.cheer(f0 + 6, f1 + 40)
        confetti("conf_a", f0 + 10, (46, -1, 4), n=120, power=0.8)
        cam.shot(f0, f1, (41.5, -6.8, 2.2), (49, -1, 2.0), (40.5, -6.4, 2.2), (46, -1, 2.0), ease="LINEAR")

    @shot(387)
    def _(f0, f1):  # ollas, pitos y cascabeles
        for i, k in enumerate(kids[:3]):
            l = FX.pot_lid(f"conf_tapa{i}", k.shoulders[1], (0, -0.3, -0.8), rot=(math.pi / 2, 0, 0))
            FX.rings(f"onda_desf{i}", (46.5 - i * 1.3, -1.6, 2.2), f0 + 4 + i * 5, n=2, color="#ffffff", big=1.6)
        confetti("conf_b", f0 + 2, (44, -1.5, 3.5), n=90, power=0.6)
        cam.shot(f0, f1, (46.5, -6.5, 1.6), (46, -1.5, 1.8), (46.0, -6.0, 1.6), (45.5, -1.5, 1.8), ease="LINEAR")

    @shot(391)
    def _(f0, f1):  # ya nadie me dice Cascabel
        put(tico, f0, (44.6, -2.2, 0), -0.7)
        put(pacho, f0, (45.9, -1.2, 0), 2.4)
        tico.face(f0, "happy")
        pacho.face(f0, "happy")
        tico.arms(f0, "rest", dur=1)
        pacho.arms(f0, "rest", dur=1)
        key(tico.shoulders[1], "rotation_euler", f0 + 8, (-2.6, -0.2, 0))
        key(pacho.shoulders[0], "rotation_euler", f0 + 8, (-2.6, 0.2, 0))
        confetti("conf_c", f0 + 10, (45.2, -1.7, 3.0), n=60, power=0.5)
        cam.shot(f0, f1, (43.2, -6.0, 1.9), (45.2, -1.7, 2.0), (43.6, -5.4, 1.9), (45.2, -1.7, 2.0))

    @shot(396)
    def _(f0, f1):  # ahora me dicen Director
        put(tico, f0, (44, -2.4, 0), 0.0)
        put(pacho, f0, (45.6, -0.4, 0), 0.0)
        tico.face(f0, "proud")
        show(t_baton, f0 + 2)
        for k in range(0, f1 - f0 + 30, 7):
            key(tico.shoulders[1], "rotation_euler", f0 + k, (-2.3 if (k // 7) % 2 else -1.4, -0.3, 0), interp="BEZIER")
        dbat(f0, (36, 70, 22), 1.4)
        db.face(f0, "happy")
        db.wave_arms(f0, f1 + 30, 12, 0.6)
        confetti("conf_d", f0 + 18, (44, -1, 4.5), n=120, power=0.7)
        cam.shot(f0, f1 + 30, (44, -6.6, 0.95), (44, -1.5, 2.4), (44, -5.6, 1.0), (44, -1.5, 2.5))

    # ---------------- ejecutar los planos en orden
    shots.sort(key=lambda s: s[0])
    for k, (w, fn) in enumerate(shots):
        f0 = W(w)
        f1 = W(shots[k + 1][0]) if k + 1 < len(shots) else END
        fn(f0, f1)

    # vida en todo el video: Don Bruma flota, todos parpadean
    db.bob(1, END, 0.18, 44)
    db.blinks(1, END)
    for a in people + vend:
        a.blinks(1, END)
    chigui.blinks(1, END)

    bake_db()
    gray.finish()
    looks.finish()
    RB.bake_all(END)
    return END
