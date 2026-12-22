"""Piloto: ¡Este cofre se mueve SOLO! (41 s, vertical).
La función build() arma el mundo y anima los planos. talk = {speaker: [(f0, f1), ...]} viene de la línea de tiempo.
"""
import math
from isla_lib import *  # noqa
from isla_world import build_island
import isla_look as LK


def build(talk):
    reset()
    END = F(41) - 1
    cam = Cam(lens=32)
    cam.cam.data.dof.use_dof = True
    cam.cam.data.dof.focus_object = cam.target
    cam.cam.data.dof.aperture_fstop = 2.0

    # ---------------- mundo
    W = build_island(END + 30)
    L = W["sky"]
    vendors, crate, mangoes, nest = W["vendors"], W["crate"], W["mangoes"], W["nest"]

    # ---------------- personajes
    tico = Avatar("Tico", LK.plastic("#2f6fdc"), LK.plastic("#24324f"), loc=(-9, -6, 0), shorts=True, shoes="#ff7b1c")
    tshirt_star(tico)
    cap(tico, LK.plastic("#ff7b1c"))
    backpack(tico, LK.plastic("#ff7b1c"))
    mora = Avatar("Mora", LK.plastic("#ffe066"), LK.plastic("#5b3fa8"), skin="#c98b5a", loc=(-11, -7, 0), shoes="#e8322e", brow="#2a1a12")
    overalls(mora, LK.plastic("#7d5fd6"))
    glasses(mora)
    hair_bob(mora, "#2a1a12")
    toolbelt(mora)
    chigui = Capybara("Chigui", loc=(75, 30, -0.45))
    chest = Chest("cofre", (0, 0, 0.45))
    chick = Macaw("pichon", (0, 0, -0.2), scale=0.85)
    mom = Macaw("mama", (84, 3.4, 9.45), scale=1.9)
    feather = box("pluma", (0.16, 0.03, 0.62), (84, 3.4, 9.9), "#ffd54a", emit=1.6, rough=0.3, metal=0.4)
    chick.root.parent = None

    for a in [tico, mora] + vendors:
        a.blinks(1, END)
    chigui.blinks(1, END)
    for i, v in enumerate(vendors):
        v.look(F(10 + i * 0.7), yaw=-0.5, dur=8)

    # 1 (0-3 s): el cofre salta solo
    f0, f1 = F(0), F(3)
    chest.place(f0, (0, 0, 0.45))
    chick.place(f0, (0, 0, -5))
    cam.shot(f0, f1, (1.7, -3.4, 0.55), (0, 0, 0.55), (1.0, -2.4, 0.55), (0, 0, 0.6))
    chest.hop(F(0.5), height=0.5)
    chest.hop(F(1.65), height=0.7)
    cam.shake(F(0.5), F(0.5) + 10, 0.05)
    cam.shake(F(1.65), F(1.65) + 12, 0.07)

    # 2 (3-7 s): Tico corre, Mora lo sigue
    f0, f1 = F(3), F(7)
    tico.face(f0, "happy")
    tico.move(F(3.0), F(4.5), (-7.5, -5.5, 0), (-1.4, -1.6, 0), gait="run")
    tico.arms(F(4.5), "reach", dur=8)
    mora.face(f0, "worried")
    mora.move(F(3.3), F(6.0), (-11.5, -2.0, 0), (-4.6, 0.9, 0), gait="walk")
    mora.arms(F(5.0), "stop", dur=6)
    cam.shot(f0, f1, (-9.5, -8.6, 2.7), (-0.5, 0, 0.9), (-5.2, -5.6, 2.3), (0, 0, 0.8))

    # 3 (7-10 s): el cofre escapa
    f0, f1 = F(7), F(10)
    chest.hop(F(7.15), height=1.2, dur=12)
    chest.bounce_along(F(7.6), F(10), (0, 0, 0.45), (12, -1, 0.45), hops=4, height=0.8)
    tico.face(F(7.2), "wow")
    tico.arms(F(7.2), "out", dur=4)
    tico.jump(F(7.2), height=0.4, dur=10)
    mora.face(F(7.3), "wow")
    cam.shot(f0, f1, (-3, -10.5, 3.0), (0, 0, 1.0), (2, -11.5, 3.6), (9, -1, 0.6))

    # 4a (10-13.5 s): persecución por el mercado (cámara lateral)
    f0, f1 = F(10), F(13.5)
    chest.place(f0, (31, 1.2, 0.45))
    chest.bounce_along(f0, f1, (31, 1.2, 0.45), (49.5, 1.2, 0.45), hops=5, height=0.8)
    tico.place(f0, (27, 0, 0), yaw=math.pi / 2)
    tico.face(f0, "determined")
    tico.arms(f0, "rest", dur=2)
    tico.move(f0, F(17.0), (27, 0, 0), (64.8, 0, 0), gait="run")
    mora.place(f0, (23.5, 0.8, 0), yaw=math.pi / 2)
    mora.face(f0, "determined")
    mora.arms(f0, "rest", dur=2)
    mora.move(f0, F(17.0), (23.5, 0.8, 0), (58, 0.8, 0), gait="run")
    cam.follow(f0, f1, tico.root, offset=(2.4, -6.4, 1.15), look_offset=(2.4, 0, 1.55))

    # 4b (13.5-17 s): salto sobre la caja de mangos y el río
    f0, f1 = F(13.5), F(17)
    chest.bounce_along(f0, F(16.4), (49.5, 1.2, 0.45), (66.2, 0.6, 0.45), hops=6, height=0.8)
    chest.bounce_along(F(16.4), F(17.0), (66.2, 0.6, 0.45), (69.8, 0.2, -0.05), hops=1, height=1.2)
    tico.jump(F(13.3), height=1.5, dur=14)
    for i, m in enumerate(mangoes):
        key(m, "location", F(13.45))
        p = m.location.copy()
        key(m, "location", F(13.9), (p.x + 0.4 - (i % 3) * 0.4, p.y - 1.2 - i * 0.2, 0.17))
    cam.follow(f0, f1, tico.root, offset=(5.0, -5.2, 1.3), look_offset=(0.5, 0, 1.5), step=5)

    # 5 (17-20 s): ¡splash! y la cara de Tico
    f0, fcut, f1 = F(17), F(18), F(20)
    splash("spl", F(17.05), (69.8, 0, 0.2), n=16, power=1.2)
    key(chest.root, "rotation_euler", F(17.0), (0, 0, 0.35), interp="CONSTANT")
    key(chest.root, "location", F(17.6), (69.8, 0.2, -0.1))
    key(chest.root, "location", F(18.4), (69.8, 0.3, 0.0))
    key(chest.root, "location", F(19.4), (69.8, 0.4, -0.08))
    tico.face(F(17.0), "wow")
    tico.arms(F(17.0), "reach", dur=5)
    cam.shot(f0, fcut, (64.2, -5.5, 5.2), (69.4, 0, 0.3), (64.8, -4.8, 4.6), (69.6, 0, 0.3))
    cam.shot(fcut, f1, (68.6, -1.6, 2.25), (64.8, 0, 2.05), (68.0, -1.3, 2.2), (64.8, 0, 2.05))

    # 6 (20-24 s): Chigüi al rescate
    f0, f1 = F(20), F(24)
    chigui.place(f0, (70.2, 11, -0.45), yaw=0.0)
    chigui.move(F(20.2), F(21.8), (70.2, 11, -0.45), (70.2, 1.6, -0.45))
    key(chigui.root, "rotation_euler", F(21.8), interp="BEZIER", index=2)
    key(chigui.root, "rotation_euler", F(22.2), -math.pi / 2, index=2)
    key(chigui.root, "location", F(22.2), (71.6, -1.0, -0.45))
    chigui.move(F(22.3), F(23.9), (71.6, -1.0, -0.45), (66.4, -0.95, -0.1))
    key(chest.root, "location", F(22.3), (69.8, 0.4, -0.05))
    key(chest.root, "location", F(23.9), (64.2, 0.1, 0.45))
    key(chest.root, "rotation_euler", F(22.3), index=1)
    key(chest.root, "rotation_euler", F(23.9), 0.0, index=1)
    tico.place(f0, (63.2, -0.9, 0), yaw=math.pi / 2)
    cam.shot(f0, F(22.3), (68.8, -7.5, 1.3), (69.5, 3, 0.3), (69.6, -6.8, 1.9), (70.2, 0.4, 0.1))
    cam.shot(F(22.3), f1, (69.6, -6.8, 1.9), (70.2, 0.4, 0.1), (66.0, -6.6, 2.2), (65.6, 0.0, 0.3), ease="LINEAR")

    # 7 (24-29 s): Mora abre el cofre; adentro hay un pichón
    f0, fcut, f1 = F(24), F(26.8), F(29)
    chest.place(f0, (64.2, 0.1, 0.45), rot=(0, 0, 0))
    chick.place(f0, (64.2, 0.1, 0.0), yaw=0.0)
    mora.place(f0, (65.5, 0.9, 0), yaw=math.atan2(-1.3, 0.8))
    mora.face(f0, "neutral")
    tico.place(f0, (62.9, 0.9, 0), yaw=math.atan2(1.3, 0.8))
    tico.face(f0, "worried")
    chigui.place(f0, (64.3, 2.3, 0), yaw=0.0)
    mora.arms(F(25.3), "reach", dur=10)
    chest.open(F(25.6), F(27.2))
    key(chick.root, "location", F(27.2), (64.2, 0.1, 0.0), interp="BEZIER")
    key(chick.root, "location", F(27.6), (64.2, 0.1, 0.62))
    chick.flap(F(27.4), F(28.0), speed=3, amp=0.6)
    tico.face(F(27.5), "happy")
    mora.face(F(27.6), "happy")
    cam.shot(f0, fcut, (64.2, -7.2, 2.7), (64.2, 0.2, 1.1), (64.2, -5.9, 2.4), (64.2, 0.2, 1.0))
    cam.shot(fcut, f1, (64.2, -2.5, 2.5), (64.2, 0.15, 0.55), (64.2, -2.0, 2.15), (64.2, 0.15, 0.6))

    # 8 (29-35 s): el pichón vuela a su nido
    f0, f1 = F(29), F(35)
    pts = [(64.2, 0.1, 0.62), (68, 0.5, 2.5), (72, 1.5, 4.8), (77, 2.5, 7.0), (81, 3.2, 8.8), (84.6, 3.4, 9.5)]
    for i, p in enumerate(pts):
        key(chick.root, "location", int(F(29.3) + (F(33.4) - F(29.3)) * i / (len(pts) - 1)), p, interp="LINEAR")
    key(chick.root, "rotation_euler", F(29.3), -math.pi / 2 - 0.3, index=2, interp="CONSTANT")
    key(chick.root, "rotation_euler", F(33.4), 0.0, index=2, interp="CONSTANT")
    chick.flap(F(29.3), F(33.5), speed=3, amp=1.2)
    mom.flap(F(33.4), F(34.6), speed=4, amp=0.9)
    cam.follow(F(29), F(33.4), chick.root, offset=(-4.5, -11, 0.6), look_offset=(0, 0, 0.2), step=4)
    cam.shot(F(33.4), f1, (82.2, -4.5, 9.6), (84.3, 3.4, 9.8), (82.6, -3.2, 9.7), (84.3, 3.4, 9.8))

    # 9 (35-41 s): la pluma dorada y la celebración
    f0, f1 = F(35), F(41)
    tico.place(f0, (82.5, -1.6, 0), yaw=0.0)
    mora.place(f0, (80.7, -1.9, 0), yaw=0.15)
    chigui.place(f0, (84.5, -2.1, 0), yaw=-0.1)
    tico.face(f0, "wow")
    mora.face(f0, "happy")
    pts = [(84.2, 3.4, 9.9), (83.4, 1.8, 7.6), (83.1, 0.3, 5.6), (82.7, -0.8, 3.7), (82.55, -1.9, 2.15)]
    for i, p in enumerate(pts):
        key(feather, "location", int(F(35.0) + (F(36.2) - F(35.0)) * i / (len(pts) - 1)), p, interp="BEZIER")
        key(feather, "rotation_euler", int(F(35.0) + (F(36.2) - F(35.0)) * i / (len(pts) - 1)), (0.5 * (-1) ** i, 0, 0.3 * i), interp="BEZIER")
    sparkle("brillo", F(35.0), F(41), feather, n=8)
    tico.arms(F(35.6), "reach", dur=6)
    tico.cheer(F(36.6), F(40.5))
    mora.cheer(F(36.8), F(40.5))
    key(feather, "location", F(36.6), interp="CONSTANT")
    for k in range(4):
        key(chigui.root, "location", F(36.8 + k * 0.7), (84.5, -2.1, 0), interp="BEZIER")
        key(chigui.root, "location", F(37.15 + k * 0.7), (84.5, -2.1, 0.6), interp="BEZIER")
    key(chigui.root, "location", F(39.6), (84.5, -2.1, 0), interp="BEZIER")
    L.sunset(F(35), F(40.5))
    cam.shot(f0, f1, (82.4, -8.0, 2.4), (82.5, -1.5, 2.1), (81.0, -17.5, 5.2), (83, 1, 4.2), ease="BEZIER")

    # bocas: cada línea con la expresión que queda al terminar
    after = {"tico": ["happy", "wow", "happy"], "mora": ["worried", "happy"]}
    for sp, av in (("tico", tico), ("mora", mora)):
        for i, (a, b) in enumerate(talk.get(sp, [])):
            av.talk(a, b, after[sp][min(i, len(after[sp]) - 1)])
    return END