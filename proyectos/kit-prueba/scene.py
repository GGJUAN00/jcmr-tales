"""Prueba del kit nuevo (personajes Roblox v2 + escenarios de ciudad). Un fotograma por plano:
1 calle y edificio · 3 portería · 5 ascensor · 7 Bodega de lo Perdido · 9 elenco de la temporada."""
import math
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_roblox as RB


def build(talk):
    reset()
    END = 10
    sky = LK.Sky()
    LK.post()
    cam = Cam(lens=26)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 2.8

    # ---------------- exterior: calle + edificio + ciudad
    st = C.street("calle", (0, -2, 0), length=90)
    st.rotation_euler = (0, 0, math.pi / 2)
    C.apartment_building("acacias", (0, 12, 0), floors=12)
    C.apartment_building("vecino", (17, 13, 0), floors=8, w=12, wall="#cfe0ea", accent="#6d8fb0")
    C.apartment_building("vecino2", (-17, 13, 0), floors=10, w=12, wall="#f0e3d0", accent="#c98b3a")
    C.skyline("ciudad", (0, 30, 0), radius=75)
    for i, x in enumerate((-12, -5, 5, 12)):
        C.tree(f"arbol{i}", (x, 3.4, 0.13), seed=i)
    for i, x in enumerate((-9, 1.5, 9)):
        C.street_lamp(f"farol{i}", (x, 2.7, 0.13), yaw=math.pi)
    C.bench("banca", (-7.5, 5.6, 0.13))
    C.hydrant("hidrante", (3.4, 2.8, 0.13))
    C.trash_can("caneca", (-3.6, 2.9, 0.13))
    C.traffic_light("semaforo", (14, 2.6, 0.13), yaw=math.pi)
    for i, (x, y, yaw, col) in enumerate(((-6, -4, math.pi / 2, "#e8322e"), (8, -0.2, -math.pi / 2, "#2f6fdc"), (20, -4, math.pi / 2, "#ffd23f"))):
        C.car(f"carro{i}", (x, y, 0), yaw, col)
    ground = box("pasto", (400, 400, 0.1), (0, 0, -0.12), LK.grass(), None)

    # ---------------- interiores
    LOB = (300, 0, 0)
    C.lobby("porteria", LOB)
    ELE = (400, 0, 0)
    C.elevator_interior("ascensor", ELE)
    WH = (600, 0, 0)
    _, reloj = C.lost_warehouse("bodega", WH)
    C.coco("coco", (WH[0] + 4, 40, 8.6))

    # ---------------- elenco
    sami = R2.make("sami")
    lina = R2.make("lina", scale=0.8)
    efra = R2.make("efrain", scale=1.05, name="Efrain")
    martin, nico, vale = R2.make("martin"), R2.make("nico"), R2.make("vale")
    extras = [R2.make_extra(i, (-400, -400, 0)) for i in range(3)]
    side = 0.13

    # 1 · calle
    sami.place(1, (-2.2, 4.0, side), yaw=-0.5)
    lina.place(1, (-1.2, 4.5, side), yaw=-0.3)
    efra.place(1, (0.6, 6.0, side), yaw=-0.1)
    for i, ex in enumerate(extras):
        ex.place(1, (-9 + i * 7.5, 4.6 + (i % 2) * 0.8, side), yaw=math.pi / 2 if i % 2 else -math.pi / 2)
    sami.face(1, "wow")
    lina.face(1, "sad")
    efra.face(1, "determined")
    cam.shot(1, 3, (-4.6, 0.4, 1.45), (-0.9, 5.0, 1.9), lens0=24)

    # 3 · portería
    efra.place(3, (LOB[0] - 1.0, -0.3, 0), yaw=0.9)
    sami.place(3, (LOB[0] + 0.4, -1.4, 0), yaw=-1.15)
    efra.face(3, "angry")
    sami.face(3, "worried")
    cam.shot(3, 5, (LOB[0] + 1.0, -7.0, 2.0), (LOB[0] + 0.0, 1.0, 1.5), lens0=22)

    # 5 · ascensor
    sami.place(5, (ELE[0] - 0.2, 0.05, 0), yaw=math.pi / 2)
    sami.face(5, "determined")
    sami.arms(4, "reach", dur=1)
    sami.arms(6, "rest", dur=1)
    cam.shot(5, 7, (ELE[0] - 0.35, -2.7, 1.55), (ELE[0] + 0.75, -0.55, 1.3), lens0=28)

    # 7 · bodega
    sami.place(7, (WH[0] - 0.5, 5.0, 0.1), yaw=math.pi)
    sami.face(7, "wow")
    cam.shot(7, 9, (WH[0] + 1.8, -4.0, 1.6), (WH[0] + 2.5, 30, 8.0), lens0=20)

    # 9 · elenco
    cast = [sami, lina, efra, martin, nico, vale]
    for i, a in enumerate(cast):
        a.place(9, (-3.6 + i * 1.45, 4.3, side), yaw=-0.12 * (i - 2.5))
        a.face(9, ["happy", "grin", "smile", "proud", "laugh", "happy"][i])
    for a in (martin, nico, vale):
        for f in (1, 3, 5, 7):
            a.place(f, (-400, -400, 0))
    cam.shot(9, 11, (0.0, -3.4, 1.55), (0.0, 4.3, 1.3), lens0=30)

    RB.bake_all(END)
    return END
