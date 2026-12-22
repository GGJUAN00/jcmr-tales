"""Herramientas de dirección que usan todos los videos con JC nuevo: colocar, posar, sentar, primer plano, nubecita…
d = Direccion(SH, cam, avatares, jcs, utileria, siempre)   # siempre: [(objeto, posición)] que se restaura en cada plano"""
import math
import bpy
from isla_lib import *  # noqa
from isla_lib import _fcurves as FC
import isla_look as LK
import isla_city as C
import isla_jc as JCM
import isla_roblox as RB
from isla_casa import vis
from isla_vida import vida, camara_viva
FAR = (-900, -900, 0)
PI = math.pi

POSES = {"reach": ((-1.45, 0, 0),) * 2, "out": ((0, 1.3, 0), (0, -1.3, 0)), "jarras": ((0.25, 0.55, 0), (0.25, -0.55, 0)), "duda": ((-0.5, 1.0, 0), (-0.5, -1.0, 0)),
         "carga": ((-1.15, 0, 0.4), (-1.15, 0, -0.4)), "vee": ((0, 2.3, 0), (0, -2.3, 0)), "hoja": ((-1.5, 0, 0), (-1.5, 0, 0)), "rezo": ((-1.1, 0, 0.5), (-1.1, 0, -0.5))}


def camara(lens=30):
    """Cámara del estudio con enfoque, vida y luz de cara."""
    cam = Cam(lens=lens)
    cd = cam.cam.data
    cd.dof.use_dof, cd.dof.focus_object, cd.dof.aperture_fstop = True, cam.target, 4.0
    camara_viva(cam, amp=0.025)
    ld = bpy.data.lights.new("luz_cara", "AREA")
    ld.energy, ld.size, ld.color, ld.use_shadow = 20, 1.6, (1.0, 0.95, 0.88), False
    lc = link(bpy.data.objects.new("luz_cara", ld))
    lc.parent, lc.location = cam.cam, (-0.5, 0.7, 0)
    return cam


class Direccion:
    def __init__(self, SH, cam, avs, jcs, props, siempre=()):
        self.SH, self.cam, self.avs, self.jcs, self.siempre = SH, cam, avs, jcs, siempre
        self.BASE = {a: tuple(a.root.scale) for a in avs}
        self.HZ = {a: (2.04 if a in jcs else 2.0) * self.BASE[a][0] for a in avs}
        self.hum = []
        for j in range(3):
            g = empty(f"humo{j}", FAR)
            g["s0"] = 1.0
            for k in range(12):
                a = k * PI / 6
                sphere("hu", 0.16, (0.42 * math.cos(a), 0.12 * math.sin(3 * a), 0.55 * math.sin(a)), LK.plastic("#ffffff", 0.9), g, seg=10)
            for k in range(8):
                a = k * PI / 4 + 0.3
                box("hu_e", (0.07,) * 3, (0.72 * math.cos(a), -0.1, 0.85 * math.sin(a)), C.glow("#ffd84d", 1.6), g, rot=(0.7, 0.7, 0))
            self.hum.append(g)
        self.props = props + self.hum

    def limpiar(self, f):
        for a in self.avs:
            a.place(f, FAR, yaw=0.0)
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            for i in (0, 1):
                key(a.root, "rotation_euler", f, 0.0, index=i, interp="CONSTANT")
            key(a.root, "scale", f, self.BASE[a], interp="CONSTANT")
            for sh in a.shoulders:
                key(sh, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.neck, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
        for p in self.props:
            vis(p, f, False)
        for o, v in self.siempre:
            key(o, "location", f, v, interp="CONSTANT")

    def con(self, o, f, loc=None):
        if loc:
            key(o, "location", f, loc, interp="CONSTANT")
        vis(o, f, True)

    def pon(self, a, f, x, y, yaw=0.0, face=None, z=0.0):
        a.place(f, (x, y, z), yaw=yaw)
        if face:
            a.face(f, face)

    def brazo(self, a, i, f, rot, dur=0):
        sh = a.shoulders[i]
        if dur:
            key(sh, "rotation_euler", f)
        key(sh, "rotation_euler", f + dur, rot, interp="BEZIER" if dur else "CONSTANT")

    def pose(self, a, f, p):
        for i in (0, 1):
            self.brazo(a, i, f, POSES[p][i])

    def sienta(self, a, f, x, y, yaw, asiento=0.0, face=None):
        k = self.BASE[a][0]
        self.pon(a, f, x, y, yaw, face, z=asiento - (JCM.HIP if a in self.jcs else 0.84) * k + (0.1 if a in self.jcs else 0.2 * k))
        for hp in a.hips:
            key(hp, "rotation_euler", f, (-1.5, 0, 0), interp="CONSTANT")

    def agita(self, a, f0, f1, idx=(0, 1), amp=0.6, base=-1.6, paso=4):
        f, s = f0, 1
        while f < f1:
            for i in idx:
                key(a.shoulders[i], "rotation_euler", f, (base + amp * s * (1 if i else -1), 0, 0))
            s, f = -s, f + paso

    def salta(self, o, f0, f1, h=0.2, z=0.0, paso=9, fase=0):
        f = f0 + fase
        while f + paso <= f1:
            for df, v in ((0, z), (paso // 2, z + h), (paso, z)):
                key(o, "location", f + df, v, index=2)
            f += paso

    def brota(self, a, f0, f):
        b = self.BASE[a][0]
        key(a.root, "scale", f0, (0, 0, 0), interp="CONSTANT")
        for df, s in ((0, 0.25), (4, 1.16), (7, 0.95), (10, 1.0)):
            w = b * (2 - s if s > 1 else s)
            key(a.root, "scale", f + df, (w, w, b * s), interp="LINEAR")

    def borra(self, a, f):
        b = self.BASE[a][0]
        key(a.root, "scale", f, (b, b, b), interp="LINEAR")
        key(a.root, "scale", f + 5, (0, 0, 0), interp="CONSTANT")

    def puf(self, f, x, y, z=0.95, j=0, s=1.0):
        g = self.hum[j % 3]
        key(g, "location", f, (x, y, z), interp="CONSTANT")
        key(g, "scale", f - 1, (0, 0, 0), interp="CONSTANT")
        for df, v in ((0, 0.4), (3, 1.0), (7, 1.35), (11, 0.0)):
            key(g, "scale", f + df, (v * s,) * 3, interp="LINEAR" if df < 11 else "CONSTANT")

    def cu(self, a, f0, f1, x, y, yaw, d=1.9, side=0.25, dz=0.0, lens=36, push=0.3, z=0.0, baja=0.14):
        hz = self.HZ[a] + z
        fx, fy, rx, ry = math.sin(yaw), -math.cos(yaw), math.cos(yaw), math.sin(yaw)
        p = lambda q: (x + fx * q + rx * side, y + fy * q + ry * side, hz + dz)
        self.cam.shot(f0, f1, p(d), (x, y, hz - baja), p(d - push), (x, y, hz - baja), lens0=lens)

    def pl(self, f0, f1, p0, t0, p1=None, t1=None, lens=30, lens1=None):
        self.cam.shot(f0, f1, p0, t0, p1, t1, lens0=lens, lens1=lens1)

    def z_sentado(self, a, asiento):
        k = self.BASE[a][0]
        return asiento - (JCM.HIP if a in self.jcs else 0.84) * k + (0.1 if a in self.jcs else 0.2 * k)

    def cierra(self, END, talk_por_linea, lineas, cuartos=(), extras=()):
        """Deja quietos los gestos al final de cada plano, añade vida, voz y parpadeos, y oculta lo que no sale."""
        ini = [q for q, _, _ in self.SH] + [END + 1]
        for o in [x for a in self.avs for x in (a.root, a.neck, *a.shoulders, *a.hips)] + list(self.props) + list(extras):
            for fc in FC(o):
                kps = fc.keyframe_points
                xs, j = [kp.co.x for kp in kps], 0
                for q in ini:
                    while j < len(xs) and xs[j] < q - 0.5:
                        j += 1
                    if j:
                        kps[j - 1].interpolation = "CONSTANT"
                fc.update()
        for a in self.avs:
            vida(a, 0.55, f_end=END)
        for l in lineas:
            a = talk_por_linea.get(l["id"]) or talk_por_linea.get(l["speaker"])
            if a:
                a.talk(l["f0"] + 1, l["f1"] + 1, expr_after=None)
        for a in self.avs:
            a.blinks(1, END)
        RB.bake_all(END)
        from isla_ligero import ocultar_por_plano, ocultar_escenarios, una_lampara
        ocultar_por_plano(self.SH, self.avs, self.props)
        for n in cuartos:
            una_lampara(n)
        ocultar_escenarios(self.SH, self.cam)
