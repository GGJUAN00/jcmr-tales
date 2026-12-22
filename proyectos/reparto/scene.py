"""Hoja de personajes Roblox: el elenco con distintas expresiones."""
import math
from isla_lib import *  # noqa
import isla_look as L
import isla_roblox as RB


def build(talk):
    reset()
    sky = L.Sky()
    box("piso", (60, 60, 0.2), (0, 0, -0.1), L.flagstone())
    box("pared", (60, 1, 12), (0, 6, 6), L.stucco("#8ecbff"))
    cam = Cam(lens=50)
    cast = [RB.make_tico(), RB.make_mora(), RB.make_pacho(), RB.make_abuela(), RB.make_fisher(0), RB.make_kid(0), RB.make_vendor(3), RB.make_kid(1)]
    exprs = ["happy", "determined", "laugh", "neutral", "wow", "sad", "angry", "worried"]
    for i, a in enumerate(cast):
        a.root.location = (-5.6 + i * 1.6, 0, 0)
        a.face(1, exprs[i])
    RB.bake_all(3)
    cam.shot(1, 3, (0, -15, 2.0), (0, 0, 1.5))
    scene().render.resolution_x = 1600
    return 2