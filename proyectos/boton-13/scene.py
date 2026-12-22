"""El botón trece y medio — escena (storyboard con tiempos estimados; se ajusta a las voces reales después).
Sets: calle y edificio (0,0) · portería (300,0) · ascensor 13½ (400,0) · ascensor 14½ (420,0) · cuarto (500,0)
      · cocina (520,0) · almacén de lo perdido (600,0) · exterior del hueco del ascensor (800,0)"""
import json, math, os
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_roblox as RB

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
LOB, ELE, ELE2, BED, KIT, WH, EXT = (300, 0, 0), (400, 0, 0), (420, 0, 0), (500, 0, 0), (520, 0, 0), (600, 0, 0), (800, 0, 0)

# planos: (inicio s, fin s, nombre) — tiempos estimados del guion (guion.json)
SHOTS = [
    (0.0, 4.8, "ff_cima"), (4.8, 9.85, "ff_manos"), (9.85, 12.5, "boton_macro"), (12.5, 16.6, "edificio"),
    (16.6, 20.4, "panel_13"), (20.4, 26.0, "efrain_regla"), (26.0, 31.3, "foto_desenfocada"), (31.3, 37.4, "lina_llora"),
    (37.4, 41.1, "lina_cu"), (41.1, 41.9, "busca_cama"), (41.9, 42.6, "busca_lavadora"), (42.6, 43.4, "busca_nevera"),
    (43.4, 49.0, "ventana"), (49.0, 50.6, "oprime"), (50.6, 53.8, "cabina_quieta"), (53.8, 56.2, "de_lado"),
    (56.2, 62.6, "almacen"), (62.6, 68.1, "rio_controles"), (68.1, 71.1, "reloj60"), (71.1, 73.2, "corre"),
    (73.2, 76.4, "avalancha"), (76.4, 79.4, "trepa"), (79.4, 81.5, "coco_cima"), (81.5, 88.4, "tomas_revela"),
    (88.4, 91.4, "tomas_habla"), (91.4, 92.7, "reloj30"), (92.7, 103.3, "tomas_habla2"), (103.3, 107.1, "pregunta"),
    (107.1, 108.7, "tomas_hermano"), (108.7, 111.0, "efrain_nombre"), (111.0, 114.1, "mano"), (114.1, 121.0, "no_fue_culpa"),
    (121.0, 126.8, "salto"), (126.8, 132.0, "noche_cuarto"), (132.0, 135.4, "manana_porteria"), (135.4, 138.0, "foto_cu"),
    (138.0, 141.5, "dile"), (141.5, 148.9, "efrain_llora"), (148.9, 153.7, "cronometro"), (153.7, 163.7, "desayuno"),
    (163.7, 169.9, "guino"), (169.9, 177.2, "catorce"),
]

def build(talk):
    reset()
    END = F(SHOTS[-1][1])
    sky = LK.Sky()
    LK.post()
    cam = Cam(lens=30)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 2.4

    vs = scene().view_settings

    def day(f):
        vs.exposure = 0.15
        vs.keyframe_insert("exposure", frame=f)
        key(sky.sun.data, "energy", f, 4.2, interp="CONSTANT")
        s = sky.amb.inputs["Strength"]
        s.default_value = 0.75
        s.keyframe_insert("default_value", frame=f)

    def night(f):
        vs.exposure = -1.9
        vs.keyframe_insert("exposure", frame=f)
        key(sky.sun.data, "energy", f, 0.15, interp="CONSTANT")
        s = sky.amb.inputs["Strength"]
        s.default_value = 0.08
        s.keyframe_insert("default_value", frame=f)

    # ---------------- escenarios
    st = C.street("calle", (0, -2, 0), length=90)
    st.rotation_euler = (0, 0, math.pi / 2)
    C.apartment_building("acacias", (0, 12, 0), floors=14)
    C.apartment_building("vecino", (17, 13, 0), floors=9, w=12, wall="#cfe0ea", accent="#6d8fb0")
    C.apartment_building("vecino2", (-17, 13, 0), floors=11, w=12, wall="#f0e3d0", accent="#c98b3a")
    C.skyline("ciudad", (0, 30, 0), radius=75)
    for i, x in enumerate((-12, -5, 5, 12)):
        C.tree(f"arbol{i}", (x, 3.4, 0.13), seed=i)
    for i, x in enumerate((-9, 1.5, 9)):
        C.street_lamp(f"farol{i}", (x, 2.7, 0.13), yaw=math.pi)
    for i, (x, y, yaw, col) in enumerate(((-6, -4, math.pi / 2, "#e8322e"), (8, -0.2, -math.pi / 2, "#2f6fdc"))):
        C.car(f"carro{i}", (x, y, 0), yaw, col)
    box("pasto", (500, 500, 0.1), (0, 0, -0.12), LK.grass(), None)

    lobby = C.lobby("porteria", LOB)
    photo = C.photo_frame("foto", (LOB[0] - 3.0, -0.95, 1.165), rot=(0, 0, math.pi), image=os.path.join(HERE, "foto_hermanos.jpg"))
    sw = C.stopwatch("cronometro", FAR)
    brk = C.breakfast("desayuno", (LOB[0] - 2.2, -0.75, 1.17))
    C.elevator_interior("ascensor", ELE)
    C.elevator_interior("ascensor2", ELE2)
    # el segundo panel dice 14½: se reemplaza el texto del botón especial
    for o in bpy.data.objects:
        if o.name.startswith("ascensor2_botones_t") and o.type == "FONT" and o.data.body == "13½":
            o.data.body = "14½"
    C.bedroom("cuarto", BED)
    C.kitchen_corner("cocina", KIT)
    wh, n60 = C.lost_warehouse("bodega", WH)
    clock = bpy.data.objects["bodega_reloj"]
    nums = {60: n60}
    for v in (50, 40, 30, 20, 10, 3):
        nums[v] = C.text(f"bodega_reloj_{v}", str(v), (0, -0.35, 0), 3.6, "#d63a2f", clock, emit=1.5, depth=0.1)
        nums[v].scale = (0, 0, 0)
    door = C.elevator_doors("bodega_puertas", (WH[0], -5.2, 0))
    door.rotation_euler = (0, 0, math.pi)
    # cima plana en la montaña de peluches: se quitan los peluches del centro y se pone un cojín grande
    TOP = 8.4
    cx, cy = WH[0] + 4.0, 40.0
    for o in list(bpy.data.objects):
        if o.name.startswith("bodega_cosa") and (o.location.x - 4.0) ** 2 + (o.location.y - 40.0) ** 2 < 2.4 ** 2 and o.location.z > TOP - 1.2:
            bpy.data.objects.remove(o)
    sphere("cima_cojin", 1.0, (cx, cy, TOP - 0.35), "#f4b6cf", scale=(2.5, 2.2, 0.4), seg=24, rough=0.95)
    coco_w = C.coco("coco_bodega", (cx, cy, TOP))
    coco_b = C.coco("coco_cuarto", FAR)
    # exterior del hueco: edificio + cabina que se va de lado
    C.apartment_building("hueco", (EXT[0], 12, 0), floors=14)
    cabin = C.elevator_cabin_outside("cabina", (EXT[0] + 8.5, 6.6, 31))

    # ---------------- elenco
    sami = R2.make("sami", FAR)
    lina = R2.make("lina", FAR, scale=0.8)
    efra = R2.make("efrain", FAR, scale=1.05, name="Efrain")
    tomas = R2.make("tomas", FAR, scale=0.92, name="Tomas")
    cast = (sami, lina, efra, tomas)

    def park(f, keep=()):
        for a in cast:
            if a not in keep:
                a.place(f, FAR)

    def show_num(f, v):
        for k, o in nums.items():
            s = 1.0 if k == v else 0.0
            key(o, "scale", f, (s, s, s), interp="CONSTANT")

    def tears(f0, f1, who):
        for sx in (-1, 1):
            t = sphere(f"lagrima{sx}_{f0}", 0.022, (0.13 * sx, -0.325, -0.06), "#9fdcff", who.head, rough=0.05, seg=10)
            key(t, "scale", f0 - 1, (0, 0, 0), interp="CONSTANT")
            key(t, "scale", f0, (1, 1, 1.4), interp="CONSTANT")
            key(t, "scale", f1, (0, 0, 0), interp="CONSTANT")

    def obj_at(o, f, loc, rot=None):
        key(o, "location", f, loc, interp="CONSTANT")
        if rot is not None:
            key(o, "rotation_euler", f, rot, interp="CONSTANT")

    def lie(a, f, loc):
        a.place(f, loc, yaw=0.0)
        key(a.root, "rotation_euler", f, -math.pi / 2, index=0, interp="CONSTANT")

    def stand(a, f):
        key(a.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")

    for a in cast:
        stand(a, 1)
        for hp in a.hips:  # piernas en reposo desde el inicio (si no, toman la pose del primer paso de carrera)
            key(hp, "rotation_euler", 1, 0.0, index=0, interp="CONSTANT")
    obj_at(coco_b, 1, FAR)
    obj_at(sw, 1, FAR)
    key(brk, "scale", 1, (0, 0, 0), interp="CONSTANT")
    show_num(1, 60)

    fr = {name: (F(t0), F(t1)) for t0, t1, name in SHOTS}

    ALIAS = {"panel_13": "boton_macro", "tomas_habla2": "tomas_habla", "dile": "manana_porteria"}
    for shot_name, (f0, f1) in fr.items():
        name = ALIAS.get(shot_name, shot_name)
        park(f0)
        day(f0)
        for a in cast:
            a.arms(f0, "rest", dur=0)
            if a is not lina or name not in ("lina_llora", "lina_cu"):
                for hp in a.hips:
                    key(hp, "rotation_euler", f0, 0.0, index=0, interp="CONSTANT")
        if name == "ff_cima":
            show_num(f0, 10)
            sami.place(f0, (WH[0] + 3.3, 40.0, TOP), yaw=0.15)
            tomas.place(f0, (WH[0] + 4.9, 40.1, TOP), yaw=-0.25)
            obj_at(coco_w, f0, (WH[0] + 2.55, 39.75, TOP + 0.95))
            sami.face(f0, "determined")
            tomas.face(f0, "worried")
            sami.arms(f0 - 1, "out", dur=1)
            cam.shot(f0, f1, (WH[0] + 4.1, 34.5, TOP + 0.7), (WH[0] + 4.1, 40.0, TOP + 1.5), (WH[0] + 4.1, 35.3, TOP + 0.8), (WH[0] + 4.1, 40.0, TOP + 1.5), lens0=26)
        elif name == "ff_manos":
            sami.place(f0, (WH[0] + 3.3, 40.0, TOP), yaw=0.15)
            tomas.place(f0, (WH[0] + 4.9, 40.1, TOP), yaw=-0.25)
            sami.arms(f0 - 1, "out", dur=1)
            tomas.arms(f0 - 1, "out", dur=1)
            cam.shot(f0, f1, (WH[0] + 4.1, 37.9, TOP + 1.6), (WH[0] + 4.1, 40.05, TOP + 1.55), (WH[0] + 4.1, 38.3, TOP + 1.6), None, lens0=35)
        elif name == "ventana":
            sami.place(f0, (BED[0] - 0.5, 2.3, 0), yaw=math.pi)
            sami.face(f0, "determined")
            night(f0)
            cam.shot(f0, f1, (BED[0] + 2.4, 0.2, 1.7), (BED[0] - 0.2, 2.6, 1.85), (BED[0] + 2.1, 0.5, 1.7), None, lens0=26)
        elif name == "cabina_quieta":
            sami.place(f0, (ELE[0] + 0.0, 0.1, 0), yaw=0.2)
            sami.face(f0, "wow")
            night(f0)
            cam.shot(f0, f1, (ELE[0] + 0.0, -2.9, 1.5), (ELE[0] + 0.0, 0.0, 1.45), None, None, lens0=26)
            cam.shake(f0 + 30, f1, 0.03)
        elif name == "rio_controles":
            cam.shot(f0, f1, (WH[0] - 3.0, 2.0, 1.2), (WH[0] + 4.0, 30.0, 0.5), (WH[0] - 2.0, 5.0, 1.0), (WH[0] + 6.0, 34.0, 1.5), lens0=22)
        elif name == "corre":
            show_num(f0, 50)
            sami.place(f0, (WH[0] - 1.0, 4.0, 0.1), yaw=math.pi - 0.3)
            sami.move(f0, f1, (WH[0] - 1.0, 4.0, 0.1), (WH[0] - 3.5, 9.0, 0.1), gait="run")
            sami.face(f0, "determined")
            cam.shot(f0, f1, (WH[0] + 1.5, -1.5, 1.6), (WH[0] - 1.5, 5.5, 1.3), (WH[0] + 0.5, 1.0, 1.6), (WH[0] - 3.5, 9.0, 1.3), lens0=26)
        elif name == "coco_cima":
            show_num(f0, 40)
            obj_at(coco_w, f0, (WH[0] + 4.0, 40.0, TOP))
            cam.shot(f0, f1, (WH[0] + 4.0, 37.6, TOP + 1.0), (WH[0] + 4.0, 40.0, TOP + 0.7), (WH[0] + 4.0, 38.2, TOP + 0.9), None, lens0=40)
        elif name == "reloj30":
            show_num(f0, 30)
            cam.shot(f0, f1, (WH[0], 66, 15), (WH[0], 83.6, 15), None, None, lens0=40)
        elif name == "pregunta":
            show_num(f0, 20)
            sami.place(f0, (WH[0] + 3.4, 39.0, TOP), yaw=math.pi + 0.6)
            sami.face(f0, "worried")
            cam.shot(f0, f1, (WH[0] + 4.4, 41.2, TOP + 2.0), (WH[0] + 3.4, 39.0, TOP + 1.95), (WH[0] + 4.3, 41.0, TOP + 2.0), None, lens0=40)
        elif name == "mano":
            show_num(f0, 10)
            sami.place(f0, (WH[0] + 3.3, 39.6, TOP), yaw=math.pi + 0.9)
            sami.arms(f0 - 1, "reach", dur=1)
            sami.face(f0, "determined")
            obj_at(coco_w, f0, (WH[0] + 2.7, 39.2, TOP + 0.45))
            tomas.place(f0, (WH[0] + 4.6, 40.6, TOP), yaw=-0.4)
            tomas.face(f0, "sad")
            for k in range(3):
                tomas.look(f0 + 20 + k * 14, yaw=0.35 if k % 2 == 0 else -0.35, dur=7)
            tomas.look(f0 + 64, yaw=0.0, dur=6)
            cam.shot(f0, f1, (WH[0] + 6.4, 37.8, TOP + 1.6), (WH[0] + 4.0, 40.1, TOP + 1.5), None, None, lens0=30)
        elif name == "boton_macro":
            cam.shot(f0, f1, (ELE[0] + 0.45, -0.45, 1.62), (ELE[0] + 1.04, -0.45, 1.59), (ELE[0] + 0.55, -0.45, 1.61), None, lens0=50)
        elif name == "edificio":
            cam.shot(f0, f1, (-4.0, -7.0, 1.2), (0, 12, 14), (-3.0, -6.0, 1.4), (0, 12, 18), lens0=20)
        elif name == "efrain_regla":
            efra.place(f0, (LOB[0] - 2.5, 0.2, 0), yaw=0.0)
            efra.face(f0, "determined")
            cam.shot(f0, f1, (LOB[0] - 2.2, -3.4, 1.55), (LOB[0] - 2.5, 0.2, 1.75), (LOB[0] - 2.25, -3.0, 1.55), None, lens0=35)
        elif name == "foto_desenfocada":
            efra.place(f0, (LOB[0] - 2.8, 0.15, 0), yaw=-0.2)
            efra.face(f0, "sad")
            cam.shot(f0, f1, (LOB[0] - 2.45, -2.6, 1.6), (LOB[0] - 2.85, 0.1, 1.85), None, None, lens0=38)
        elif name == "lina_llora":
            lina.place(f0, (BED[0] - 1.8, 0.3, -0.05), yaw=0.0)
            for hp in lina.hips:
                key(hp, "rotation_euler", f0, -1.45, index=0, interp="CONSTANT")
            lina.face(f0, "sad")
            tears(f0, f1 + 140, lina)
            sami.place(f0, (BED[0] - 0.2, 0.6, 0), yaw=-math.pi / 2)
            sami.face(f0, "worried")
            night(f0)
            cam.shot(f0, f1, (BED[0] - 0.4, -2.8, 1.5), (BED[0] - 1.3, 0.5, 1.2), (BED[0] - 0.5, -2.5, 1.5), None, lens0=28)
        elif name == "lina_cu":
            lina.place(f0, (BED[0] - 1.8, 0.3, -0.05), yaw=0.0)
            for hp in lina.hips:
                key(hp, "rotation_euler", f0, -1.45, index=0, interp="CONSTANT")
            lina.face(f0, "sad")
            night(f0)
            cam.shot(f0, f1, (BED[0] - 1.8, -1.4, 1.5), (BED[0] - 1.8, 0.3, 1.5), (BED[0] - 1.8, -1.2, 1.5), None, lens0=40)
        elif name == "busca_cama":
            sami.place(f0, (BED[0] + 1.8, -0.5, 0), yaw=math.pi)
            key(sami.root, "rotation_euler", f0, 1.1, index=0, interp="CONSTANT")
            key(sami.root, "location", f0, (BED[0] + 1.8, -0.4, -0.2), interp="CONSTANT")
            sami.face(f0, "determined")
            night(f0)
            cam.shot(f0, f1, (BED[0] + 3.2, -2.2, 0.6), (BED[0] + 1.8, 0.4, 0.4), None, None, lens0=28)
        elif name == "busca_lavadora":
            sami.place(f0, (KIT[0] - 1.8, 1.0, 0), yaw=math.pi)
            sami.arms(f0 - 1, "reach", dur=1)
            night(f0)
            cam.shot(f0, f1, (KIT[0] - 0.6, -1.4, 1.4), (KIT[0] - 1.8, 1.8, 0.9), None, None, lens0=30)
        elif name == "busca_nevera":
            sami.place(f0, (KIT[0] + 1.3, 0.9, 0), yaw=math.pi + 0.3)
            sami.face(f0, "wow")
            night(f0)
            cam.shot(f0, f1, (KIT[0] + 0.0, -1.8, 1.5), (KIT[0] + 1.4, 1.6, 1.2), None, None, lens0=28)
        elif name == "oprime":
            sami.place(f0, (ELE[0] + 0.05, -0.25, 0), yaw=math.pi / 2)
            sami.arms(f0 - 1, "reach", dur=1)
            sami.face(f0, "determined")
            night(f0)
            cam.shot(f0, f1, (ELE[0] - 0.35, -2.6, 1.55), (ELE[0] + 0.85, -0.55, 1.3), None, None, lens0=30)
        elif name == "de_lado":
            night(f0)
            vs.exposure = -0.4
            vs.keyframe_insert("exposure", frame=f0)
            key(cabin, "location", f0, (EXT[0] + 2.0, 6.6, 31), interp="LINEAR")
            key(cabin, "location", f1, (EXT[0] + 10.0, 6.6, 31), interp="CONSTANT")
            cam.shot(f0, f1, (EXT[0] + 7, -7, 27), (EXT[0] + 7, 6, 31.5), None, None, lens0=30)
        elif name == "almacen":
            sami.place(f0, (WH[0] - 0.3, 1.5, 0.1), yaw=math.pi)
            sami.face(f0, "wow")
            cam.shot(f0, f1, (WH[0] + 0.8, -2.5, 2.0), (WH[0] + 1.0, 30, 8.0), (WH[0] + 0.8, -3.8, 2.6), (WH[0] + 1.0, 30, 9.0), lens0=18)
        elif name == "reloj60":
            show_num(f0, 60)
            cam.shot(f0, f1, (WH[0], 60, 15), (WH[0], 83.6, 15), (WH[0], 62, 15), None, lens0=35)
        elif name == "avalancha":
            show_num(f0, 50)
            sami.place(f0, (WH[0] - 6.0, 9.0, 0.1), yaw=math.pi * 0.85)
            sami.face(f0, "wow")
            sami.arms(f0 - 1, "up", dur=1)
            cam.shot(f0, f1, (WH[0] - 4.0, 3.5, 1.4), (WH[0] - 7.5, 12.5, 3.0), None, None, lens0=24)
        elif name == "trepa":
            show_num(f0, 40)
            sami.place(f0, (WH[0] + 1.5, 34.5, 3.2), yaw=math.pi)
            key(sami.root, "rotation_euler", f0, -0.5, index=0, interp="CONSTANT")
            sami.arms(f0 - 1, "up", dur=1)
            cam.shot(f0, f1, (WH[0] - 1.0, 29.0, 1.8), (WH[0] + 2.0, 37.5, 5.0), None, None, lens0=24)
        elif name == "tomas_revela":
            tomas.place(f0, (WH[0] + 4.3, 40.4, TOP), yaw=-0.2)
            obj_at(coco_w, f0, (WH[0] + 4.15, 39.8, TOP + 0.75))
            tomas.arms(f0 - 1, "reach", dur=1)
            tomas.face(f0, "sad")
            sami.place(f0, (WH[0] + 2.6, 38.4, TOP - 0.5), yaw=math.pi + 0.5)
            cam.shot(f0, f1, (WH[0] + 6.0, 36.2, TOP + 1.3), (WH[0] + 4.3, 40.3, TOP + 1.4), None, None, lens0=30)
        elif name in ("tomas_habla", "tomas_hermano"):
            show_num(f0, 30 if name == "tomas_habla" else 20)
            tomas.place(f0, (WH[0] + 4.3, 40.4, TOP), yaw=-0.2)
            obj_at(coco_w, f0, (WH[0] + 4.85, 40.1, TOP + 0.45))
            tomas.face(f0, "sad" if name == "tomas_habla" else "worried")
            cam.shot(f0, f1, (WH[0] + 3.7, 38.0, TOP + 1.75), (WH[0] + 4.3, 40.4, TOP + 1.75), (WH[0] + 3.75, 38.3, TOP + 1.75), None, lens0=40)
        elif name == "efrain_nombre":
            show_num(f0, 10)
            sami.place(f0, (WH[0] + 3.4, 39.0, TOP), yaw=math.pi + 0.6)
            sami.face(f0, "wow")
            cam.shot(f0, f1, (WH[0] + 4.4, 41.2, TOP + 2.0), (WH[0] + 3.4, 39.0, TOP + 1.95), (WH[0] + 4.3, 41.0, TOP + 2.0), None, lens0=40)
        elif name == "no_fue_culpa":
            show_num(f0, 10)
            tomas.place(f0, (WH[0] + 4.6, 40.6, TOP), yaw=-0.4)
            tomas.face(f0, "sad")
            sami.place(f0, (WH[0] + 2.9, 39.7, TOP), yaw=math.pi + 1.0)
            obj_at(coco_w, f0, (WH[0] + 2.6, 39.5, TOP + 0.5))
            cam.shot(f0, f1, (WH[0] + 2.5, 37.4, TOP + 1.9), (WH[0] + 4.4, 40.5, TOP + 1.7), None, None, lens0=30)
        elif name == "salto":
            show_num(f0, 3)
            sami.place(f0, (WH[0] + 0.0, -3.4, 0.7), yaw=0.0)
            sami.arms(f0 - 1, "reach", dur=1)
            sami.face(f0, "determined")
            key(sami.root, "rotation_euler", f0, 0.9, index=0, interp="CONSTANT")
            cam.shot(f0, f1, (WH[0] + 1.2, 1.5, 1.3), (WH[0] + 0.0, -4.6, 1.2), None, None, lens0=26)
        elif name == "noche_cuarto":
            lie(lina, f0, (BED[0] - 1.8, 0.2, 0.82))
            lina.face(f0, "sleep")
            obj_at(coco_b, f0, (BED[0] - 2.05, 0.75, 0.85))
            lie(sami, f0, (BED[0] + 1.8, 0.2, 0.82))
            sami.face(f0, "worried")
            night(f0)
            cam.shot(f0, f1, (BED[0], -1.6, 3.0), (BED[0], 1.0, 0.8), None, None, lens0=22)
        elif name == "manana_porteria":
            efra.place(f0, (LOB[0] - 2.8, 0.15, 0), yaw=-0.3)
            efra.face(f0, "sad")
            sami.place(f0, (LOB[0] - 2.1, -1.9, 0), yaw=-2.77)
            sami.face(f0, "worried")
            cam.shot(f0, f1, (LOB[0] - 0.2, -3.3, 2.0), (LOB[0] - 2.6, -0.2, 1.8), None, None, lens0=28)
        elif name == "foto_cu":
            cam.shot(f0, f1, (LOB[0] - 3.0, -0.25, 1.32), (LOB[0] - 3.0, -0.95, 1.28), (LOB[0] - 3.0, -0.4, 1.31), None, lens0=40)
        elif name == "efrain_llora":
            efra.place(f0, (LOB[0] - 2.8, 0.15, 0), yaw=-0.3)
            efra.face(f0, "sad")
            tears(f0, f1, efra)
            cam.shot(f0, f1, (LOB[0] - 2.25, -1.3, 2.05), (LOB[0] - 2.8, 0.15, 2.1), (LOB[0] - 2.3, -1.1, 2.05), None, lens0=50)
        elif name == "cronometro":
            efra.place(f0, (ELE[0] - 0.4, 0.2, 0), yaw=0.0)
            efra.face(f0, "determined")
            obj_at(sw, f0, (ELE[0] - 0.05, -0.15, 1.15))
            efra.arms(f0 - 1, "reach", dur=1)
            night(f0)
            cam.shot(f0, f1, (ELE[0] - 0.4, -2.8, 1.6), (ELE[0] - 0.3, 0.0, 1.55), None, None, lens0=30)
        elif name == "desayuno":
            key(brk, "scale", f0, (1, 1, 1), interp="CONSTANT")
            efra.place(f0, (LOB[0] - 2.8, 0.15, 0), yaw=0.15)
            tomas.place(f0, (LOB[0] - 1.6, 0.2, 0), yaw=-0.2)
            efra.face(f0, "happy")
            tomas.face(f0, "happy")
            cam.shot(f0, f1, (LOB[0] - 2.1, -4.6, 1.7), (LOB[0] - 2.2, 0.0, 1.5), (LOB[0] - 2.1, -4.0, 1.7), None, lens0=30)
        elif name == "guino":
            key(brk, "scale", f0, (1, 1, 1), interp="CONSTANT")
            efra.place(f0, (LOB[0] - 2.8, 0.15, 0), yaw=0.15)
            tomas.place(f0, (LOB[0] - 1.6, 0.2, 0), yaw=-0.2)
            efra.face(f0, "proud")
            efra.face(f1 - 25, "happy")
            cam.shot(f0, f1, (LOB[0] - 2.55, -1.6, 2.0), (LOB[0] - 2.8, 0.15, 2.1), None, None, lens0=45)
        elif name == "catorce":
            cam.shot(f0, f1, (ELE2[0] + 0.45, -0.45, 1.62), (ELE2[0] + 1.04, -0.45, 1.59), (ELE2[0] + 0.55, -0.45, 1.61), None, lens0=50)
        obj_at(door, f0, (WH[0], -5.2, 0) if name == "salto" else FAR)
        if name not in ("desayuno", "guino"):
            key(brk, "scale", f0, (0, 0, 0), interp="CONSTANT")
        if name not in ("noche_cuarto",):
            obj_at(coco_b, f0, FAR)
        if name != "cronometro":
            obj_at(sw, f0, FAR)
        for a in cast:
            if name not in ("busca_cama", "trepa", "salto", "noche_cuarto"):
                stand(a, f0)

    for idb in (scene(), scene().world.node_tree):  # cambios de luz día/noche: cortes secos
        for fc in __import__("isla_lib")._fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"

    with open(os.path.join(HERE, "board_frames.txt"), "w") as fh:
        fh.write(",".join(str((f0 + f1) // 2) for f0, f1 in fr.values()))
    for spk, av in (("tomas", tomas), ("efrain", efra), ("lina", lina)):
        for a0, a1 in talk.get(spk, []):
            av.talk(a0, a1)
    RB.bake_all(END)
    return END
