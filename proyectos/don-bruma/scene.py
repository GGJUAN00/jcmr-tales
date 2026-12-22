"""Short: ¡Don Bruma se robó los colores! (42 s, vertical). Todo pasa en el mercado.
talk = {speaker: [(f0, f1), ...]} viene de la línea de tiempo (frames de Blender)."""
import math
from mathutils import Vector
from isla_lib import *  # noqa
from isla_world import build_island
from isla_fx import DonBruma, Fan, GraySpread, fog_puffs, confetti, mango, peel
import isla_look as LK


def build(talk):
    reset()
    END = F(42) - 1
    cam = Cam(lens=32)
    cam.cam.data.dof.use_dof = True
    cam.cam.data.dof.focus_object = cam.target
    cam.cam.data.dof.aperture_fstop = 2.0

    W = build_island(END + 30)
    W["crate"].hide_render = True
    for m in W["mangoes"]:
        m.hide_render = True

    # ---------------- personajes (de frente a Don Bruma, que está sobre el puesto 3)
    yT = math.atan2(1.3, -5.8)
    yM = math.atan2(-1.3, -5.9)
    tico = Avatar("Tico", LK.plastic("#2f6fdc"), LK.plastic("#24324f"), loc=(44.2, -2.3, 0), yaw=yT, shorts=True, shoes="#ff7b1c")
    tshirt_star(tico)
    cap(tico, LK.plastic("#ff7b1c"))
    backpack(tico, LK.plastic("#ff7b1c"))
    mora = Avatar("Mora", LK.plastic("#ffe066"), LK.plastic("#5b3fa8"), skin="#c98b5a", loc=(46.8, -2.4, 0), yaw=yM, shoes="#e8322e", brow="#2a1a12")
    overalls(mora, LK.plastic("#7d5fd6"))
    glasses(mora)
    hair_bob(mora, "#2a1a12")
    toolbelt(mora)
    chigui = Capybara("Chigui", loc=(42.9, -2.6, 0), yaw=math.atan2(2.6, -4.8))
    DB = (45.5, 2.2, 3.6)
    bruma = DonBruma("bruma", (45.5, 6.8, -1.5))
    fan = Fan("fan", (47.9, -1.0, 0), yaw=0.0)
    fan.root.scale = (0, 0, 0)
    tmango = mango("mango_t", (44.6, -2.2, 1.0))
    tmango.scale = (0, 0, 0)
    cas = peel("cascara", (47.4, 0.4, 0.0))
    cas.scale = (0, 0, 0)
    fmango = mango("mango_final", (44.55, -2.05, 1.6))
    fmango.scale = (0, 0, 0)

    for a in [tico, mora] + W["vendors"]:
        a.blinks(1, END)
    chigui.blinks(1, END)
    bruma.blinks(1, END)
    for i, v in enumerate(W["vendors"]):
        v.face(F(2 + i * 0.3), "wow")
        v.look(F(2 + i * 0.3), yaw=0.3 * (i - 2), pitch=-0.25, dur=8)
        v.face(F(23 + i * 0.2), "happy")

    # ---------------- el gris (se aplica al final, cuando todo existe)
    gray = GraySpread(DB, ["Tico", "Mora", "Chigui", "bruma", "fan", "conf", "mango_t", "mango_final", "cascara"])
    fog_puffs((45.5, 6, 2.5), F(1.0), F(5.0), F(22.4), F(23.6), n=14, spread=10)

    # A (0-3 s): Don Bruma sube detrás del puesto y el mercado empieza a perder color
    f0, f1 = F(0), F(3)
    key(bruma.root, "location", F(0.2), (45.5, 6.8, -1.5))
    key(bruma.root, "location", F(1.3), (45.5, 6.6, 3.8), interp="BEZIER")
    key(bruma.root, "location", F(2.6), DB, interp="BEZIER")
    bruma.face(F(0), "evil")
    bruma.bob(F(2.6), F(20), 0.15, 40)
    tico.face(F(0.8), "wow")
    mora.face(F(1.0), "wow")
    cam.shot(f0, f1, (45.5, -12.5, 1.9), (45.5, 3.5, 3.2), (45.5, -10.2, 2.1), (45.5, 3.5, 3.3))

    # B (3-6.5 s): risa de villano en primer plano
    f0, f1 = F(3), F(6.5)
    bruma.laugh(F(3.3), F(4.2), 0.09)
    bruma.wave_arms(F(3.3), F(6.4), 12, 0.55)
    cam.shot(f0, f1, (45.5, -3.6, 3.3), (45.5, 2.2, 3.7), (45.5, -2.5, 3.45), (45.5, 2.2, 3.7))

    # C (6.5-9.2 s): Mora tiene una idea y aparece el ventilador
    f0, f1 = F(6.5), F(9.2)
    mora.face(F(6.9), "determined")
    mora.arms(F(7.1), "point", dur=5)
    key(fan.root, "scale", F(7.55), (0, 0, 0), interp="BEZIER")
    key(fan.root, "scale", F(7.8), (1.15, 1.15, 1.15), interp="BEZIER")
    key(fan.root, "scale", F(7.95), (1, 1, 1))
    mora.arms(F(8.3), "rest", dur=6)
    cam.shot(f0, f1, (45.5, 2.6, 2.6), (45.4, -2.4, 1.7), (45.5, 1.8, 2.5), (45.4, -2.4, 1.7), lens0=26)
    key(cam.cam.data, "lens", F(9.2), 32, interp="CONSTANT")

    # D (9.2-12.6 s): el ventilador sopla, Don Bruma da vueltas... y vuelve más gordo
    f0, f1 = F(9.2), F(12.6)
    fan.spin(F(9.2), F(12.6), 5.0)
    c = Vector((47.9, 1.6, 2.6))
    pts = []
    for k in range(9):
        a = k / 8 * 2 * math.pi * 1.5
        pts.append(c + Vector((math.cos(a) * 1.6, 0.8 + math.sin(a) * 0.4, math.sin(a) * 1.2)))
    key(bruma.root, "location", F(9.4), DB, interp="BEZIER")
    for k, p in enumerate(pts):
        key(bruma.root, "location", int(F(9.8) + k * (F(11.3) - F(9.8)) / 8), p, interp="BEZIER")
    key(bruma.root, "rotation_euler", F(9.8), 0.0, index=1, interp="LINEAR")
    key(bruma.root, "rotation_euler", F(11.3), 4 * math.pi, index=1, interp="CONSTANT")
    key(bruma.root, "rotation_euler", F(11.3) + 1, 0.0, index=1, interp="CONSTANT")
    bruma.face(F(9.9), "wow")
    key(bruma.root, "location", F(11.9), DB, interp="BEZIER")
    key(bruma.root, "scale", F(11.9), (1, 1, 1), interp="BEZIER")
    key(bruma.root, "scale", F(12.35), (1.75, 1.75, 1.75), interp="BEZIER")
    key(bruma.root, "scale", F(12.5), (1.6, 1.6, 1.6))
    bruma.face(F(12.3), "laugh")
    bruma.laugh(F(12.4), F(14.2), 0.06)
    tico.face(F(12.4), "worried")
    mora.face(F(12.4), "worried")
    mora.look(F(10.0), yaw=0.4, dur=6)
    cam.shot(f0, f1, (52.6, -5.0, 2.3), (47.4, 0.9, 2.4), (52.0, -4.4, 2.4), (47.3, 1.0, 2.5))

    # E1 (12.6-14.4 s): contrapicado: Don Bruma gigante
    f0, f1 = F(12.6), F(14.4)
    cam.shot(f0, f1, (45.5, -4.2, 1.3), (45.5, 2.2, 4.6), (45.5, -3.5, 1.3), (45.5, 2.2, 4.8))

    # E2 (14.4-17.2 s): Tico saca un mango y se lo lanza
    f0, f1 = F(14.4), F(17.2)
    tico.face(F(14.4), "determined")
    key(tmango, "scale", F(14.6), (0, 0, 0))
    key(tmango, "scale", F(14.8), (1, 1, 1))
    key(tmango, "location", F(14.6), (44.75, -2.35, 1.0))
    tico.arms(F(14.6), "rest", dur=2)
    key(tico.shoulders[1], "rotation_euler", F(14.7), (0.9, 0, 0))
    key(tico.shoulders[1], "rotation_euler", F(15.15), (-2.4, 0, 0))
    key(tico.shoulders[1], "rotation_euler", F(15.6), (0, 0, 0))
    key(tmango, "location", F(14.95), (44.75, -2.1, 2.6), interp="LINEAR")
    mid = (45.1, 0.4, 5.2)
    key(tmango, "location", F(15.2), (44.8, -1.9, 2.9), interp="BEZIER")
    key(tmango, "location", F(15.7), mid, interp="BEZIER")
    key(tmango, "location", F(16.2), (45.5, 1.0, 3.4), interp="BEZIER")
    key(tmango, "rotation_euler", F(15.2), (0, 0, 0), interp="LINEAR")
    key(tmango, "rotation_euler", F(16.2), (6, 3, 0), interp="LINEAR")
    key(tmango, "scale", F(16.25), (1, 1, 1))
    key(tmango, "scale", F(16.3), (0, 0, 0), interp="CONSTANT")
    bruma.face(F(16.2), "wow")
    key(bruma.root, "scale", F(16.2), (1.6, 1.6, 1.6))
    key(bruma.root, "scale", F(16.8), (1.1, 1.1, 1.1), interp="BEZIER")
    cam.shot(f0, f1, (41.9, -4.8, 2.3), (45.3, 1.6, 3.2), (42.2, -4.3, 2.4), (45.4, 1.8, 3.3))

    # F (17.2-20.5 s): primer plano: Don Bruma prueba el mango y escupe la cáscara
    f0, f1 = F(17.2), F(20.5)
    f = F(17.4)
    while f < F(19.2):
        key(bruma.mouth, "scale", f, (0.7, 1, 0.25), interp="LINEAR")
        key(bruma.mouth, "scale", f + 5, (0.8, 1, 0.65), interp="LINEAR")
        f += 10
    bruma.face(F(19.2), "happy")
    bruma.look(F(17.6), 0, 0.05)
    key(bruma.root, "scale", F(19.2), (1.1, 1.1, 1.1))
    key(cas, "scale", F(19.3), (0, 0, 0), interp="CONSTANT")
    key(cas, "scale", F(19.35), (1, 1, 1))
    key(cas, "location", F(19.35), (45.5, 1.1, 3.2), interp="BEZIER")
    key(cas, "location", F(19.6), (46.6, 1.2, 3.4), interp="BEZIER")
    key(cas, "location", F(20.1), (47.4, 0.4, 0.0), interp="BEZIER")
    key(cas, "rotation_euler", F(19.35), (0, 0, 0))
    key(cas, "rotation_euler", F(20.1), (0, 0, 5.0))
    cam.shot(f0, f1, (45.5, -2.1, 3.65), (45.5, 2.2, 3.7), (45.5, -1.4, 3.7), (45.5, 2.2, 3.75))

    # G (20.5-25.5 s): a... a... ¡ACHÍS!  Confeti y los colores vuelven en una onda
    f0, f1 = F(20.5), F(25.5)
    sneeze = F(22.39)
    key(bruma.root, "scale", F(20.5), (1.1, 1.1, 1.1))
    key(bruma.root, "scale", F(21.4), (1.35, 1.35, 1.45), interp="BEZIER")
    key(bruma.root, "scale", F(21.9), (1.3, 1.3, 1.35), interp="BEZIER")
    key(bruma.root, "scale", F(22.3), (1.65, 1.65, 1.8), interp="BEZIER")
    key(bruma.root, "scale", sneeze + 3, (0.85, 0.85, 0.8), interp="BEZIER")
    key(bruma.root, "scale", sneeze + 12, (1.0, 1.0, 1.0), interp="BEZIER")
    key(bruma.root, "location", sneeze, DB)
    key(bruma.root, "location", sneeze + 4, (45.5, 3.4, 3.8), interp="BEZIER")
    key(bruma.root, "location", sneeze + 20, DB, interp="BEZIER")
    bruma.face(F(21.3), "wow")
    bruma.face(sneeze, "laugh")
    bruma.face(sneeze + 25, "happy")
    confetti("conf", sneeze, (45.5, 1.0, 3.5), n=170, power=1.0)
    gray.restore(sneeze, sneeze + 40, 95)
    cam.shake(sneeze, sneeze + 14, 0.12)
    tico.face(sneeze + 4, "happy")
    mora.face(sneeze + 4, "happy")
    tico.cheer(sneeze + 10, F(25.4))
    mora.cheer(sneeze + 12, F(25.4))
    cam.shot(f0, f1, (45.5, -6.4, 3.3), (45.5, 2.0, 2.9), (45.5, -7.8, 3.5), (45.5, 2.0, 2.8))

    # H (25.5-30.5 s): mercado de colores; Don Bruma feliz no ve la cáscara... ¡y se resbala!
    f0, f1 = F(25.5), F(30.5)
    tico.arms(f0, "rest", dur=4)
    mora.arms(f0, "rest", dur=4)
    key(fan.root, "scale", F(17.0), (1, 1, 1))
    key(fan.root, "scale", F(17.1), (0, 0, 0), interp="CONSTANT")
    key(bruma.root, "location", F(26.2), DB, interp="BEZIER")
    key(bruma.root, "location", F(29.4), (47.4, 0.5, 1.25), interp="BEZIER")
    key(bruma.root, "rotation_euler", F(29.5), (0, 0, 0), interp="BEZIER")
    key(bruma.root, "rotation_euler", F(29.7), (0.4, -1.2, 0), interp="BEZIER")
    bruma.face(F(29.55), "wow")
    key(cas, "location", F(29.5), (47.4, 0.4, 0.0), interp="BEZIER")
    key(cas, "location", F(29.9), (48.6, -0.6, 0.0), interp="BEZIER")
    tico.face(F(29.6), "wow")
    mora.face(F(29.6), "wow")
    cam.shot(f0, f1, (52.4, -5.2, 2.0), (47.0, 1.0, 2.0), (51.8, -4.7, 1.8), (47.3, 0.6, 1.4))

    # I (30.5-35 s): sale volando girando hacia el mar
    f0, f1 = F(30.5), F(35)
    path = [(47.4, 0.5, 1.25), (46.5, 6, 6), (44, 20, 14), (40, 45, 24), (36, 80, 32)]
    for k, p in enumerate(path):
        key(bruma.root, "location", int(F(29.75) + k * (F(34.8) - F(29.75)) / 4), p, interp="BEZIER")
    key(bruma.root, "rotation_euler", F(29.75), (0.4, -1.2, 0), interp="LINEAR")
    key(bruma.root, "rotation_euler", F(34.8), (6.0, -14.0, 2.0), interp="LINEAR")
    bruma.face(F(30.6), "laugh")
    cam.shot(f0, f1, (48.4, -0.6, 1.1), (46.5, 6, 6), (48.2, -0.2, 1.2), (38, 70, 30))

    # J (35-42 s): Tico, Mora y Chigüi a cámara; Tico guarda un mango
    f0, f1 = F(35), F(42)
    tico.place(f0, (44.4, -2.3, 0), yaw=0.15)
    mora.place(f0, (46.2, -2.4, 0), yaw=-0.15)
    chigui.place(f0, (45.3, -1.0, 0), yaw=0.0)
    tico.face(f0, "happy")
    mora.face(f0, "happy")
    tico.arms(f0, "rest", dur=2)
    mora.arms(f0, "rest", dur=2)
    tico.arms(F(40.1), "point", dur=6)
    key(fmango, "scale", F(40.2), (0, 0, 0))
    key(fmango, "scale", F(40.45), (1.2, 1.2, 1.2))
    key(fmango, "location", F(40.2), (44.5, -2.6, 1.6))
    key(fmango, "location", F(40.45), (44.62, -2.75, 2.35))
    mora.arms(F(39.2), "out", dur=8)
    cam.shot(f0, f1, (45.3, -8.4, 2.0), (45.3, -2.3, 1.9), (45.3, -6.9, 1.95), (45.3, -2.3, 1.9))

    # bocas
    after = {"tico": ["happy"], "mora": ["determined"]}
    for sp, av in (("tico", tico), ("mora", mora)):
        for i, (a, b) in enumerate(talk.get(sp, [])):
            av.talk(a, b, after[sp][min(i, len(after[sp]) - 1)])
    big_after = ["evil", "laugh", "laugh"]
    for i, (a, b) in enumerate(talk.get("bruma", [])):
        if i == 1:  # "Mmm... a... a... ACHÍS": la boca la anima el estornudo
            continue
        bruma.talk(a, b, big_after[min(i, 2)], big=1.2)

    # el gris avanza desde el principio (después de crear todo)
    gray.apply(W["sky"])
    gray.grow(F(0.6), F(8.5), 75)
    W["sky"].amb.inputs["Strength"].default_value = 0.8
    return END
