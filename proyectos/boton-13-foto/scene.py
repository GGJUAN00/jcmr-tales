"""Foto vieja del portarretrato: Efraín y Tomás de niños dentro del ascensor (se renderiza una vez y se usa como imagen)."""
import math
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_roblox as RB


def build(talk):
    reset()
    LK.Sky()
    cam = Cam(lens=26)
    C.elevator_interior("asc", (0, 0, 0))
    ninho = dict(R2.OUTFITS["tomas"], shirt=("stripes", "#9aa7b8", "#e6e0d2"), sleeve=("stripes", "#9aa7b8", "#e6e0d2"),
                 pants=("shorts", "#4a4f5a"), hair=("buzz", "#2a1a12"), skin="#a86b45", extras=[])
    efr = R2.RobloxAvatar2("EfrainNino", ninho, loc=(-0.45, 0.35, 0), yaw=0.15, scale=0.85)
    tom = R2.make("tomas", (0.45, 0.35, 0), yaw=-0.15, scale=0.8, name="TomasFoto")
    efr.face(1, "happy")
    tom.face(1, "grin")
    for sh in (efr.shoulders[1],):
        sh.rotation_euler = (0, -1.2, 0)   # abrazo
    for sh in (tom.shoulders[0],):
        sh.rotation_euler = (0, 1.2, 0)
    cam.shot(1, 3, (0.0, -1.75, 1.5), (0.0, 0.35, 1.45), lens0=30)
    scene().view_settings.exposure = -0.3
    RB.bake_all(3)
    return 2
