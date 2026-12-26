"""En este pueblo, todos ven tu barra de vergüenza — escena (Navidad, de noche).
Sets: sala de la abuela con la cena (0,0) + cielo nocturno con fuegos artificiales (SKY).
Ley: encima de cada cabeza flota una barra de vergüenza; si llega a 100 %, sales disparado al cielo."""
import json, math, os, random
import bpy
from mathutils import Vector
from isla_lib import *  # noqa
import isla_look as LK
import isla_city as C
import isla_rbx2 as R2
import isla_navidad as NV
import isla_abuela as AA  # noqa (registra el traje de la abuela)
import isla_abuelos as AB  # noqa
import isla_risa as RI
import isla_roblox as RB
import isla_mascota as M
import isla_feria as FE  # noqa (registra a Sofi)
from isla_vida import vida, gestos, postura, camara_viva

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (-900, -900, 0)
SHOTS = [
    (0.0, 3.36, "hook"), (3.36, 6.67, "ley"), (6.67, 9.43, "mi_barra"), (9.43, 14.47, "martin"),
    (14.47, 16.52, "tia"), (16.52, 18.99, "jc995"), (18.99, 22.24, "album"), (22.24, 24.65, "horno"),
    (24.65, 29.5, "puerta"), (29.5, 31.92, "sofi"), (31.92, 36.28, "balbucea"), (36.28, 38.65, "cien"),
    (38.65, 42.2, "sofi_sube"), (42.2, 47.06, "cielo"), (47.06, 49.72, "cero"), (49.72, 52.98, "abuela_grita"),
    (52.98, 56.75, "loop"),
]
HR = 0.31
HZ = 2 * 0.84 + 0.32                       # centro de la cabeza (escala 1)
TIO, TIA, PAPA = (-1.0, 1.1), (0.0, 1.15), (1.0, 1.1)
JC_MESA = (1.95, -0.3)
ABU = (-1.95, -0.25)                        # la abuela, en la cabecera izquierda
PUERTA = (4.95, -1.6)                       # puerta en la pared derecha (+X)
HORNO = (-4.55, -1.8)
SKY = (0.0, 400.0, 60.0)
ROJO = "#ff1744"


def yaw_to(p, q):
    return math.atan2(q[0] - p[0], -(q[1] - p[1]))


def build(talk):
    reset()
    END = F(SHOTS[-1][1])
    T = F
    sky = LK.Sky(zenith="#0b1a3a", horizon="#34508a")
    LK.post(bloom=0.6)
    cam = Cam(lens=30)
    cd = cam.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = cam.target
    cd.dof.aperture_fstop = 2.8
    camara_viva(cam)
    sky.sun.data.energy = 0.6
    sky.sun.data.color = (0.65, 0.75, 1.0)

    # ---------------- sala y cena
    sala = NV.sala_navidad("sala", (0, 0, 0), noche=True)
    C.point_light("luz_mesa", (0.0, 0.2, 2.9), 180, "#ffd9a0", 1.2)
    C.point_light("luz_relleno", (0.5, -3.0, 2.4), 60, "#ffe9c8", 2.0)
    C.point_light("luz_puerta", (3.6, -1.6, 2.6), 50, "#ffe9c8", 1.0)
    C.point_light("luz_horno", (-3.4, 2.2, 2.6), 40, "#ffe9c8", 1.0)
    mesa = empty("mesa", (0, 0, 0))
    madera = LK.wood("#7a4b2a", "#4a2814", 2.0)
    box("mesa_tabla", (3.0, 1.3, 0.08), (0, 0, 0.78), madera, mesa, bevel=0.02)
    box("mesa_mantel", (3.1, 1.4, 0.02), (0, 0, 0.83), LK.checker("#c8202e", "#f4ead2", 6.0, 0.9), mesa)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("mesa_pata", (0.1, 0.1, 0.76), (1.35 * sx, 0.55 * sy, 0.38), madera, mesa)
    for k, x in enumerate((-1.0, 0.0, 1.0)):
        cyl(f"plato{k}", 0.2, 0.03, (x, 0.35, 0.86), LK.plastic("#ffffff", 0.3), mesa, verts=20)
    sphere("pavo", 0.3, (0.0, -0.15, 1.0), LK.plastic("#b5652b", 0.5), mesa, scale=(1.3, 1.0, 0.7), seg=16)
    cyl("pavo_bandeja", 0.42, 0.03, (0.0, -0.15, 0.86), LK.plastic("#e8b923", 0.3), mesa, verts=24)
    cyl("pastel", 0.22, 0.25, (-0.9, -0.25, 0.97), LK.plastic("#f7e1c8", 0.5), mesa, verts=20)
    cyl("pastel_top", 0.23, 0.04, (-0.9, -0.25, 1.1), LK.plastic("#e8322e", 0.4), mesa, verts=20)
    for k in range(3):
        cyl(f"vela{k}", 0.04, 0.3, (-0.4 + k * 0.4, 0.1, 1.0), LK.plastic("#ffffff", 0.4), mesa, verts=10)
        sphere(f"llama{k}", 0.03, (-0.4 + k * 0.4, 0.1, 1.18), C.glow("#ffb347", 6.0), mesa, seg=8)

    # puerta (pared +X): marco, hoja que se abre hacia adentro y la noche nevada detrás
    px, py = PUERTA
    blanco = LK.plastic("#ffffff", 0.4)
    box("puerta_noche", (0.02, 1.2, 2.3), (px + 0.02, py, 1.15), C.glow("#14244f", 0.8))
    for k in range(14):
        rr = random.Random(k)
        sphere(f"puerta_copo{k}", 0.025, (px + 0.0, py + rr.uniform(-0.55, 0.55), rr.uniform(0.2, 2.2)), C.glow("#ffffff", 2.0), seg=6)
    box("puerta_marco_a", (0.14, 0.12, 2.4), (px - 0.03, py - 0.66, 1.2), blanco)
    box("puerta_marco_b", (0.14, 0.12, 2.4), (px - 0.03, py + 0.66, 1.2), blanco)
    box("puerta_marco_c", (0.14, 1.44, 0.14), (px - 0.03, py, 2.4), blanco)
    bisagra = empty("puerta_bisagra", (px - 0.06, py - 0.6, 0))
    hoja = box("puerta_hoja", (0.08, 1.2, 2.3), (0, 0.6, 1.15), LK.wood("#8a2f2f", "#5a1a1a", 1.5), bisagra, bevel=0.02)
    sphere("puerta_pomo", 0.05, (-0.07, 1.05, 1.1), mat("#e8b923", 0.2, metal=0.8), bisagra, seg=10)
    corona = empty("corona", (-0.06, 0.6, 1.75), bisagra)
    for k in range(10):
        a = k / 10 * math.tau
        sphere(f"corona{k}", 0.07, (0, 0.18 * math.cos(a), 0.18 * math.sin(a)), LK.plastic("#1f7a3d", 0.7), corona, seg=8)
    key(bisagra, "rotation_euler", 1, (0, 0, 0), interp="CONSTANT")

    # horno (pared del fondo, a la izquierda)
    hx, hy = HORNO
    hg = empty("horno", (hx, hy, 0))
    hg.rotation_euler = (0, 0, math.pi / 2)
    box("horno_cuerpo", (1.0, 0.8, 1.0), (0, 0, 0.5), LK.plastic("#e9e6df", 0.4), hg, bevel=0.04)
    box("horno_tope", (1.0, 0.8, 0.06), (0, 0, 1.03), mat("#2c3036", 0.4, metal=0.5), hg)
    for k in range(4):
        cyl(f"horno_perilla{k}", 0.04, 0.04, (-0.3 + k * 0.2, -0.41, 0.9), "#2c3036", hg, rot=(math.pi / 2, 0, 0), verts=10)
    tapa = empty("horno_tapa", (0, -0.41, 0.15), hg)
    box("horno_puerta", (0.86, 0.05, 0.6), (0, 0, 0.3), LK.plastic("#d8d4cc", 0.4), tapa, bevel=0.02)
    box("horno_vidrio", (0.6, 0.02, 0.32), (0, -0.03, 0.32), C.glow("#ff8a2b", 1.2), tapa)
    box("horno_manija", (0.6, 0.05, 0.04), (0, -0.06, 0.55), mat("#c3c8cf", 0.3, metal=0.8), tapa)
    key(tapa, "rotation_euler", 1, (0, 0, 0), interp="CONSTANT")
    key(tapa, "rotation_euler", T(22.3), (0, 0, 0))
    key(tapa, "rotation_euler", T(22.6), (-1.45, 0, 0))
    key(tapa, "rotation_euler", T(23.05), (-1.45, 0, 0))
    key(tapa, "rotation_euler", T(23.25), (0, 0, 0), interp="CONSTANT")

    # ---------------- cielo nocturno (estrellas, luna, fuegos)
    sx_, sy_, sz_ = SKY
    rs = random.Random(7)
    for k in range(160):
        a, e = rs.uniform(0, math.tau), rs.uniform(-0.6, 1.4)
        d = 38
        sphere(f"estrella{k}", rs.uniform(0.06, 0.16), (sx_ + d * math.cos(a) * math.cos(e), sy_ + d * math.sin(a) * math.cos(e), sz_ + d * math.sin(e)),
               C.glow("#fff6d8", rs.uniform(2.0, 5.0)), seg=6)
    sphere("luna", 3.0, (sx_ - 10, sy_ + 30, sz_ + 9), C.glow("#fff4cf", 2.2), seg=24)
    C.point_light("luz_cielo", (sx_ + 0.5, sy_ - 3.0, sz_ + 2.4), 260, "#ffd9e6", 1.5)
    C.point_light("luz_cielo2", (sx_ - 2.5, sy_ - 1.0, sz_ + 0.5), 90, "#9fb8ff", 1.5)
    # pueblo nevado abajo (casitas con ventanas encendidas)
    for k in range(26):
        x, y = rs.uniform(-22, 22), rs.uniform(-4, 30)
        cx, cy, cz = sx_ + x, sy_ + y, sz_ - 26
        box(f"casa{k}", (1.6, 1.6, 1.4), (cx, cy, cz), LK.plastic("#5a4a6a", 0.8))
        box(f"casa_techo{k}", (1.8, 1.8, 0.3), (cx, cy, cz + 0.85), LK.plastic("#f7fbff", 0.7))
        box(f"casa_luz{k}", (0.5, 0.05, 0.4), (cx, cy - 0.81, cz), C.glow("#ffcf6b", 4.0))

    def fuego(name, c, f, color, n=34, r=3.6, seed=0):
        rr = random.Random(seed)
        m = C.glow(color, 9.0)
        for i in range(n):
            a, e = rr.uniform(0, math.tau), rr.uniform(-1.2, 1.2)
            dv = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e) * 0.4, math.sin(e))) * r * rr.uniform(0.75, 1.1)
            o = sphere(f"{name}_{i}", 0.26, c, m, seg=6)
            key(o, "scale", 1, (0, 0, 0), interp="CONSTANT")
            key(o, "scale", f, (1, 1, 1))
            key(o, "location", f, Vector(c))
            key(o, "location", f + 16, Vector(c) + dv)
            key(o, "location", f + 30, Vector(c) + dv + Vector((0, 0, -0.8)))
            key(o, "scale", f + 22, (0.8, 0.8, 0.8))
            key(o, "scale", f + 32, (0, 0, 0), interp="CONSTANT")

    cols = ("#ff4f7b", "#ffd23f", "#4fd1ff", "#06d6a0", "#c86bff", "#ff8a2b")
    for k, (t, dx, dz) in enumerate(((44.1, -5, 5), (44.9, 6, 7), (45.8, -2, 9), (47.5, 3, 4.5), (47.9, -6, 6.5),
                                       (48.3, 1, 8), (48.9, 7, 3.5), (50.0, -4, 7.5))):
        fuego(f"fuego{k}", (sx_ + dx, sy_ + 9, sz_ + dz), T(t), cols[k % len(cols)], seed=k)

    # ---------------- elenco
    jc = R2.make_jc(FAR)
    abuela = R2.make("abuela", FAR, scale=0.95, name="Abuela")
    martin = R2.make("martin", FAR, name="Martin")
    tio = R2.make("efrain", FAR, name="Tio")
    tia = R2.make("maestra", FAR, name="Tia")
    papa = R2.make("tomas", FAR, name="Papa")
    primo = R2.make_extra(44, FAR)
    R2.OUTFITS["sofi_casa"] = dict(R2.OUTFITS["sofi"], extras=[])
    sofi = R2.make("sofi_casa", FAR, name="Sofi")
    avs = (jc, abuela, martin, tio, tia, papa, primo, sofi)
    BASE = {a: tuple(a.root.scale) for a in avs}
    for a in (tio, papa, jc):
        for o in NV.sueter_puesto(a):
            key(o, "scale", 1, (1, 1, 1), interp="CONSTANT")

    # ---------------- barras de vergüenza (sobre cada cabeza)
    def barra(av, nivel0, numero=False, valores=()):
        g = empty(av.name + "_barra", (0, 0, 0.66), av.head)
        box(av.name + "_barra_borde", (0.9, 0.04, 0.2), (0, 0.01, 0), C.glow("#ffffff", 0.5), g, bevel=0.02)
        box(av.name + "_barra_fondo", (0.82, 0.05, 0.13), (0, -0.005, 0), "#1a1a2e", g)
        piv = empty(av.name + "_barra_piv", (-0.4, -0.03, 0), g)
        box(av.name + "_barra_relleno", (0.8, 0.04, 0.11), (0.4, 0, 0), C.glow(ROJO, 1.3), piv)
        key(piv, "scale", 1, (max(nivel0, 0.001), 1, 1), interp="CONSTANT")
        nums = {}
        if numero:
            box(av.name + "_pct_placa", (0.5, 0.03, 0.22), (0, -0.01, 0.22), "#1a1a2e", g, bevel=0.03)
            for v in valores:
                t = C.text(f"{av.name}_pct_{v}", v, (0, -0.04, 0.22), 0.17, "#ffd23f", g, emit=1.5)
                t.scale = (0, 0, 0)
                key(t, "scale", 1, (0, 0, 0), interp="CONSTANT")
                nums[v] = t
        return g, piv, nums

    def nivel(piv, f, v, dur=8):
        key(piv, "scale", f, None)
        key(piv, "scale", f + dur, (max(v, 0.001), 1, 1))

    def num(nums, f, which):
        for k, t in nums.items():
            key(t, "scale", f, (1, 1, 1) if k == which else (0, 0, 0), interp="CONSTANT")

    def parpadea(g, f0, f1, every=8, amp=1.12):
        f, s = f0, 1
        while f < f1:
            key(g, "scale", f, (amp, amp, amp) if s > 0 else (1, 1, 1), interp="CONSTANT")
            s, f = -s, f + every // 2
        key(g, "scale", f1, (1, 1, 1), interp="CONSTANT")

    JV = ("95%", "99%", "99,5%", "99,8%", "99,9%", "100%", "0%")
    bj, pj, nj = barra(jc, 0.95, True, JV)
    bs, ps, ns = barra(sofi, 0.99, True, ("99%", "100%", "0%"))
    bm, pm, nm = barra(martin, 0.8, True, ("80%", "100%"))
    bp, pp, npri = barra(primo, 0.6, True, ("60%", "100%"))
    for a, v in ((abuela, 0.05), (tio, 0.2), (tia, 0.3), (papa, 0.15)):
        barra(a, v)
    # nivel de JC a lo largo de la historia
    num(nj, 1, "95%")
    nivel(pj, 6, 0.99, dur=10)
    num(nj, 14, "99%")
    nivel(pj, T(16.55), 0.995, dur=6)
    num(nj, T(16.55), "99,5%")
    nivel(pj, T(32.4), 0.998, dur=6)
    num(nj, T(32.4), "99,8%")
    nivel(pj, T(34.6), 0.999, dur=6)
    num(nj, T(34.6), "99,9%")
    nivel(pj, T(36.3), 1.0, dur=4)
    num(nj, T(36.3), "100%")
    nivel(pj, T(47.1), 0.0, dur=14)
    num(nj, T(47.5), "0%")
    nivel(pj, T(53.0), 0.0, dur=1)          # loop: vuelve a subir con las fotos
    nivel(pj, T(55.2), 0.99, dur=14)
    num(nj, T(53.0), "0%")
    num(nj, T(55.4), "95%")
    num(nj, T(56.0), "99%")
    parpadea(bj, 6, T(9.4))
    parpadea(bj, T(16.55), T(19.0), every=6)
    parpadea(bj, T(31.9), T(37.2), every=6, amp=1.16)
    parpadea(bj, T(55.6), END, every=6)
    # Sofi: 99 % desde que llega (pista), 100 % y despega, 0 % en el cielo
    num(ns, 1, "99%")
    parpadea(bs, T(27.0), T(32.0), every=10, amp=1.08)
    parpadea(bs, T(39.5), T(41.6), every=6, amp=1.16)
    nivel(ps, T(40.4), 1.0, dur=6)
    num(ns, T(40.6), "100%")
    nivel(ps, T(47.1), 0.0, dur=14)
    num(ns, T(47.5), "0%")
    # Martín y el primo
    num(nm, 1, "80%")
    nivel(pm, T(11.0), 1.0, dur=10)
    num(nm, T(11.4), "100%")
    num(npri, 1, "60%")
    nivel(pp, T(4.3), 1.0, dur=10)
    num(npri, T(4.6), "100%")

    def despega(a, f, loc, h=14.0, dur=22, giro=True):
        """¡FIUUU! sale disparado hacia el cielo."""
        x, y, z = loc
        key(a.root, "location", f, (x, y, z), interp="BEZIER")
        key(a.root, "location", f + 3, (x, y, z - 0.15), interp="BEZIER")
        key(a.root, "location", f + dur, (x, y, z + h), interp="CONSTANT")
        if giro:
            key(a.root, "rotation_euler", f + 2, None, index=2)
            key(a.root, "rotation_euler", f + dur, a.root.rotation_euler[2] + 4 * math.pi, index=2)
        a.arms(f + 2, "up", dur=3)
        a.face(f + 2, "wow")
        M.puff(f"puff_{a.name}_{f}", f + 3, (x, y, z + 0.3), size=0.55, n=9, color="#ffffff", seed=f)

    # álbum de fotos en pañal
    album = empty("album", (0, -0.55, 1.3), abuela.root)
    box("album_tapa", (0.62, 0.06, 0.46), (0, 0, 0), LK.plastic("#7ec8f0", 0.5), album, bevel=0.02)
    box("album_foto", (0.36, 0.02, 0.28), (0, -0.04, 0), LK.plastic("#fff4cf", 0.5), album)
    box("album_bebe", (0.14, 0.02, 0.14), (0, -0.05, 0.02), LK.plastic("#7a4a2e", 0.5), album)
    box("album_panal", (0.16, 0.02, 0.07), (0, -0.052, -0.08), LK.plastic("#ffffff", 0.5), album)
    key(album, "scale", 1, (0, 0, 0), interp="CONSTANT")
    key(album, "scale", T(18.99), (1.1, 1.1, 1.1), interp="CONSTANT")
    key(album, "scale", T(22.24), (0, 0, 0), interp="CONSTANT")
    key(album, "scale", T(53.0) + 2, (1.1, 1.1, 1.1), interp="CONSTANT")
    album_jc = empty("album_jc", (0, -0.5, 1.2), jc.root)
    box("albumjc_tapa", (0.62, 0.06, 0.46), (0, 0, 0), LK.plastic("#7ec8f0", 0.5), album_jc, bevel=0.02)
    key(album_jc, "scale", 1, (0, 0, 0), interp="CONSTANT")
    key(album_jc, "scale", T(22.24), (1.1, 1.1, 1.1), interp="CONSTANT")
    key(album_jc, "scale", T(22.85), (0, 0, 0), interp="CONSTANT")
    # pila de álbumes nuevos (remate)
    pila = empty("pila", (0, -0.5, 1.05), abuela.root)
    for k in range(4):
        box(f"pila{k}", (0.55, 0.42, 0.08), (0, 0, k * 0.09), LK.plastic(("#7ec8f0", "#ff7eb6", "#ffd23f", "#06d6a0")[k], 0.5), pila, bevel=0.01)
    key(pila, "scale", 1, (0, 0, 0), interp="CONSTANT")
    key(pila, "scale", T(49.72), (1, 1, 1), interp="CONSTANT")
    key(pila, "scale", T(52.98), (0, 0, 0), interp="CONSTANT")
    # plato de Martín
    plato_m = empty("plato_m", (0, -0.25, -0.8), martin.shoulders[1])
    cyl("plato_m_base", 0.28, 0.03, (0, 0, 0), LK.plastic("#ffffff", 0.3), plato_m, verts=20)
    for k in range(5):
        sphere(f"comida_m{k}", 0.12 - k * 0.01, (0.05 * math.cos(k), 0.05 * math.sin(k), 0.08 + k * 0.08),
               LK.plastic(("#b5652b", "#e8b923", "#2eae5a", "#e8322e", "#f7e1c8")[k], 0.5), plato_m, seg=10)

    def park(f):
        for a in avs:
            a.place(f, FAR)

    def rest(f):
        for a in avs:
            for hp in a.hips:
                key(hp, "rotation_euler", f, (0, 0, 0), interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=0, interp="CONSTANT")
            key(a.root, "rotation_euler", f, 0.0, index=1, interp="CONSTANT")
            key(a.root, "scale", f, BASE[a], interp="CONSTANT")
            a.arms(f, "rest", dur=0)
            postura(a, f - 1, "neutral", dur=1)

    def familia(f, faces=("happy", "happy", "happy")):
        tio.place(f, (TIO[0], TIO[1], 0), yaw=0.15)
        tia.place(f, (TIA[0], TIA[1], 0), yaw=0.0)
        papa.place(f, (PAPA[0], PAPA[1], 0), yaw=-0.15)
        for a, fc in zip((tio, tia, papa), faces):
            a.face(f, fc)

    def abuela_mesa(f, face="smile"):
        abuela.place(f, (ABU[0], ABU[1], 0), yaw=yaw_to(ABU, (0, 0.3)))
        abuela.face(f, face)

    def jc_mesa(f, face="neutral", yaw=None):
        jc.place(f, (JC_MESA[0], JC_MESA[1], 0), yaw=yaw if yaw is not None else yaw_to(JC_MESA, (0, 0.6)))
        jc.face(f, face)

    def cara(a, loc, d=1.5, side=0.25, dz=0.05, lens=40, f0=None, f1=None, push=0.25, z0=0.0, ver_barra=False):
        """Primer plano de `a` (parado en loc, mirando a -Y). ver_barra sube el encuadre para incluir la barra."""
        hz = z0 + HZ * BASE[a][0] + (0.28 if ver_barra else 0.0)
        p0 = (loc[0] + side, loc[1] - d, hz + dz)
        p1 = (loc[0] + side * 0.8, loc[1] - d + push, hz + dz)
        tg = (loc[0], loc[1], hz - 0.04)
        cam.shot(f0, f1, p0, tg, p1, tg, lens0=lens)

    fr = {name: (F(t0), F(t1)) for t0, t1, name in SHOTS}
    tl = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
    lines = {l["id"]: (l["f0"] + 1, l["f1"] + 1) for l in tl["lines"]}

    rest(1)
    for name, (f0, f1) in fr.items():
        park(f0)
        rest(f0)

        if name in ("hook", "loop"):  # JC en primer plano, su barra al 95 → 99 % parpadeando
            familia(f0, faces=("laugh", "happy", "laugh"))
            abuela_mesa(f0, "happy")
            jc_mesa(f0, "wow", yaw=yaw_to(JC_MESA, (1.2, -2.0)))
            jc.look(f0 + 10, yaw=0.35, dur=6)
            jc.look(f0 + 40, yaw=-0.25, dur=8)
            if name == "loop":
                abuela.place(f0, (1.0, -1.0, 0), yaw=yaw_to((1.0, -1.0), JC_MESA))
                abuela.arms(f0 + 2, "reach", dur=6)
                abuela.face(f0, "laugh")
            cara(jc, JC_MESA, d=2.1, side=-0.35, lens=32, f0=f0, f1=f1, push=0.45, ver_barra=True)
        elif name == "ley":  # demostración: al primo le llega a 100 y ¡FIUUU!
            familia(f0, faces=("laugh", "laugh", "laugh"))
            abuela_mesa(f0, "laugh")
            jc_mesa(f0, "wow")
            primo.place(f0, (0.6, -0.9, 0), yaw=yaw_to((0.6, -0.9), (1.6, -4.4)))
            primo.face(f0, "sheepish")
            despega(primo, T(4.9), (0.6, -0.9, 0))
            cam.shot(f0, f1, (1.6, -4.4, 1.9), (0.3, 0.0, 1.9), (1.3, -3.9, 2.0), (0.4, 0.0, 2.6), lens0=24, lens1=22)
        elif name == "mi_barra":  # JC de frente, la cámara sube a su barra al 99 %
            familia(f0, faces=("happy", "laugh", "happy"))
            jc_mesa(f0, "worried", yaw=yaw_to(JC_MESA, (1.6, -2.4)))
            hz = HZ
            cam.shot(f0, f1, (1.45, -2.4, hz - 0.1), (JC_MESA[0], JC_MESA[1], hz), (1.5, -2.0, hz + 0.3), (JC_MESA[0], JC_MESA[1], hz + 0.45), lens0=32, lens1=38)
        elif name == "martin":  # Martín llega con su plato, se tropieza con el árbol… ¡adiós!
            ax, ay = sala["arbol"]
            m0, m1 = (4.1, 0.9, 0), (3.4, -0.7, 0)
            martin.move(f0, T(10.9), m0, m1, gait="walk")
            martin.face(f0, "happy")
            martin.arms(f0, "reach", dur=0)
            key(martin.root, "rotation_euler", T(10.9), 0.0, index=0)
            key(martin.root, "rotation_euler", T(11.15), 0.55, index=0)
            key(martin.root, "rotation_euler", T(11.6), 0.2, index=0)
            martin.face(T(10.95), "wow")
            martin.face(T(11.6), "sheepish")
            despega(martin, T(12.2), m1)
            key(sala["estrella"], "rotation_euler", T(11.0), None, index=2)
            key(sala["estrella"], "rotation_euler", T(12.4), sala["estrella"].rotation_euler[2] + 6.28, index=2)
            jc_mesa(f0, "wow", yaw=yaw_to(JC_MESA, m1))
            fc = T(12.62)  # en cuanto sale del cuadro: corte a JC (nada de sala vacía)
            cam.shot(f0, fc, (2.5, -3.7, 1.6), (3.6, -0.2, 1.7), (2.6, -3.4, 1.5), (3.4, -0.7, 3.0), lens0=28, lens1=24)
            jc_mesa(fc, "wow", yaw=yaw_to(JC_MESA, (1.6, -2.4)))
            jc.arms(fc + 4, "reach", dur=5)
            jc.arms(f1 - 1, "reach", dur=0)
            cara(jc, JC_MESA, d=2.6, side=-0.2, lens=32, f0=fc, f1=f1, push=0.25, dz=0.0, ver_barra=True)
            # el plato de Martín cae del cielo y JC lo atrapa
            dx, dy = 1.6 - JC_MESA[0], -2.4 - JC_MESA[1]
            dl = math.hypot(dx, dy)
            px_, py_ = JC_MESA[0] + 0.62 * dx / dl, JC_MESA[1] + 0.62 * dy / dl
            plato_c = empty("plato_cae", (px_, py_, 5.0))
            cyl("plato_c_base", 0.28, 0.03, (0, 0, 0), LK.plastic("#ffffff", 0.3), plato_c, verts=20)
            for k in range(5):
                sphere(f"comida_c{k}", 0.12 - k * 0.01, (0.05 * math.cos(k), 0.05 * math.sin(k), 0.08 + k * 0.08),
                       LK.plastic(("#b5652b", "#e8b923", "#2eae5a", "#e8322e", "#f7e1c8")[k], 0.5), plato_c, seg=10)
            key(plato_c, "scale", 1, (0, 0, 0), interp="CONSTANT")
            key(plato_c, "scale", fc, (1, 1, 1), interp="CONSTANT")
            key(plato_c, "scale", f1, (0, 0, 0), interp="CONSTANT")
            fp = T(13.3)
            key(plato_c, "location", fp - 12, (px_, py_, 5.0), interp="LINEAR")
            key(plato_c, "location", fp, (px_, py_, 1.28), interp="BEZIER")
            key(plato_c, "location", fp + 4, (px_, py_, 1.42), interp="BEZIER")
            key(plato_c, "location", fp + 9, (px_, py_, 1.32), interp="BEZIER")
            jc.face(fp + 5, "happy")
        elif name == "tia":  # «¿Y la novia, JC?»
            familia(f0, faces=("laugh", "grin", "laugh"))
            tia.place(f0, (TIA[0], TIA[1] - 0.1, 0), yaw=yaw_to(TIA, (1.6, -1.2)))
            tia.arms(f0 + 4, "point", dur=6)
            cara(tia, TIA, d=1.55, side=0.45, lens=36, f0=f0, f1=f1, push=0.3, ver_barra=False)
        elif name == "jc995":  # primerísimo plano: 99,5 %
            jc_mesa(f0, "worried", yaw=yaw_to(JC_MESA, (1.6, -2.4)))
            jc.face(T(17.2), "wow")
            cara(jc, JC_MESA, d=2.0, side=-0.25, lens=36, f0=f0, f1=f1, push=0.3, dz=0.12, ver_barra=True)
            cam.shake(T(16.6), f1, 0.012)
        elif name == "album":  # la abuela saca el álbum en pañal
            familia(f0, faces=("laugh", "laugh", "laugh"))
            abuela.place(f0, (ABU[0], ABU[1], 0), yaw=yaw_to(ABU, (-0.4, -2.6)))
            abuela.face(f0, "laugh")
            abuela.arms(f0, "reach", dur=0)
            jc_mesa(f0, "wow")
            for a in (tio, papa):
                a.cheer(T(20.2), f1)
            cam.shot(f0, f1, (-1.2, -2.3, 1.75), (ABU[0], ABU[1], 1.6), (-1.35, -1.9, 1.75), (ABU[0], ABU[1], 1.75), lens0=30)
        elif name == "horno":  # JC lo esconde en el horno
            jc.move(f0, T(22.9), (-2.0, -0.2, 0), (hx + 0.9, hy + 0.55, 0), gait="run")
            jc.face(f0, "determined")
            jc.arms(f0, "reach", dur=0)
            jc.arms(T(22.9), "rest", dur=4)
            jc.face(T(23.3), "sheepish")
            key(jc.root, "rotation_euler", T(23.3), yaw_to((hx + 0.9, hy + 0.55), (-2.9, -4.3)), index=2)
            album_o = box("album_horno", (0.4, 0.5, 0.06), (hx + 0.1, hy, 0.35), LK.plastic("#7ec8f0", 0.5))
            key(album_o, "scale", 1, (0, 0, 0), interp="CONSTANT")
            key(album_o, "scale", T(22.85), (1, 1, 1), interp="CONSTANT")
            cam.shot(f0, f1, (-2.7, -4.3, 1.5), (-3.9, -1.5, 1.0), (-2.95, -4.0, 1.45), (-4.05, -1.6, 0.95), lens0=28)
        elif name == "puerta":  # toc toc… es Sofi
            jc.move(f0, T(26.5), (2.4, -0.3, 0), (3.6, -1.55, 0), gait="walk")
            jc.face(f0, "neutral")
            jc.face(T(27.4), "wow")
            sofi.place(f0, (px - 0.35, py, 0), yaw=yaw_to((px - 0.35, py), (3.0, -1.4)))
            sofi.face(f0, "happy")
            key(bisagra, "rotation_euler", T(26.8), (0, 0, 0))
            key(bisagra, "rotation_euler", T(27.3), (0, 0, -1.6))
            cam.shot(f0, f1, (2.2, -3.9, 1.8), (4.2, -1.4, 1.5), (2.7, -3.5, 1.9), (px - 0.35, py, 2.0), lens0=26, lens1=32)
        elif name == "sofi":  # «¡Feliz Navidad, JC!» (su barra al 99 % ya se ve: PISTA)
            key(bisagra, "rotation_euler", f0, (0, 0, -1.6), interp="CONSTANT")
            sofi.place(f0, (px - 0.35, py, 0), yaw=yaw_to((px - 0.35, py), (3.2, -1.9)))
            sofi.face(f0, "happy")
            sofi.arms(f0 + 3, "up", dur=5)
            sofi.arms(f0 + 30, "rest", dur=6)
            jc.place(f0, (3.6, -1.55, 0), yaw=yaw_to((3.6, -1.55), (px, py)))
            sl = (px - 0.35, py)
            cam.shot(f0, f1, (3.0, -2.9, 2.3), (sl[0], sl[1], 2.3), (3.15, -2.6, 2.3), (sl[0], sl[1], 2.35), lens0=32)
        elif name == "balbucea":  # «Fe… feliz… ¡Navidad de pañal!»
            key(bisagra, "rotation_euler", f0, (0, 0, -1.6), interp="CONSTANT")
            jl = (3.6, -1.55)
            jc.place(f0, (jl[0], jl[1], 0), yaw=yaw_to(jl, (2.4, -3.4)))
            jc.face(f0, "worried")
            jc.face(T(34.2), "sheepish")
            sofi.place(f0, (px - 0.35, py, 0), yaw=yaw_to((px - 0.35, py), jl))
            sofi.face(f0, "smile")
            ang = yaw_to(jl, (px - 0.35, py)) - 0.5
            fx, fy = math.sin(ang), -math.cos(ang)
            hz = HZ + 0.25
            cam.shot(f0, f1, (2.5, -3.35, hz), (jl[0], jl[1], hz), (2.75, -3.0, hz), (jl[0], jl[1], hz), lens0=34)
            cam.shake(T(32.4), f1, 0.012)
        elif name == "cien":  # 100 % → ¡FIUUU! JC sale disparado
            key(bisagra, "rotation_euler", f0, (0, 0, -1.6), interp="CONSTANT")
            jl = (3.6, -1.55)
            jc.place(f0, (jl[0], jl[1], 0), yaw=yaw_to(jl, (2.0, -3.4)))
            jc.face(f0, "wow")
            despega(jc, T(37.2), (jl[0], jl[1], 0), giro=False)
            sofi.place(f0, (px - 0.35, py, 0), yaw=yaw_to((px - 0.35, py), jl))
            sofi.face(f0, "wow")
            sofi.look(T(37.4), pitch=-0.5, dur=6)
            cam.shot(f0, f1, (2.4, -4.0, 1.5), (4.0, -1.55, 1.8), (2.45, -3.8, 1.4), (3.8, -1.55, 2.4), lens0=26)
            key(cam.target, "location", T(37.2), None)
            key(cam.target, "location", T(37.8), (3.7, -1.55, 4.5))
        elif name == "sofi_sube":  # la barra de Sofi también estaba en 99 → 100 → ¡FIUUU!
            key(bisagra, "rotation_euler", f0, (0, 0, -1.6), interp="CONSTANT")
            sl = (px - 0.35, py)
            sofi.place(f0, (sl[0], sl[1], 0), yaw=yaw_to(sl, (3.0, -2.6)))
            sofi.face(f0, "wow")
            sofi.face(T(40.5), "sheepish")
            despega(sofi, T(41.6), (sl[0], sl[1], 0), giro=False)
            hz = HZ + 0.3
            cam.shot(f0, f1, (2.85, -3.15, hz + 0.1), (sl[0], sl[1], hz + 0.05), (2.95, -2.9, hz + 0.15), (sl[0], sl[1], hz + 0.15), lens0=32)
            key(cam.target, "location", T(41.6), None)
            key(cam.target, "location", T(41.6) + 8, (sl[0], sl[1], hz + 2.2))
        elif name in ("cielo", "cero"):  # en el cielo, entre fuegos artificiales
            jl = (sx_ - 0.45, sy_, sz_)
            sl = (sx_ + 0.45, sy_, sz_ + 0.05)
            jc.place(f0, jl, yaw=-0.35)
            sofi.place(f0, sl, yaw=0.35)
            for a, base, ph in ((jc, jl, 0), (sofi, sl, 8)):
                for k in range(0, f1 - f0 + 30, 30):
                    if name == "cielo" and a is sofi and k + ph < 24:
                        continue
                    key(a.root, "location", f0 + k + ph, (base[0], base[1], base[2] + (0.12 if (k // 30) % 2 else 0)))
                for hp in a.hips:
                    key(hp, "rotation_euler", f0, (-0.25, 0, 0), interp="CONSTANT")
            if name == "cielo":
                key(sofi.root, "location", f0, (sl[0], sl[1], sl[2] - 7.0))
                key(sofi.root, "location", f0 + 20, sl)
                sofi.arms(f0, "up", dur=0)
                sofi.arms(f0 + 22, "out", dur=6)
                jc.face(f0, "wow")
                jc.face(T(43.4), "happy")
                sofi.face(f0, "laugh")
                jc.arms(f0, "out", dur=0)
                cam.shot(f0, f1, (sx_ + 2.0, sy_ - 4.4, sz_ + 1.0), (sx_, sy_, sz_ + 1.7),
                         (sx_ + 1.2, sy_ - 3.6, sz_ + 1.6), (sx_, sy_, sz_ + 1.8), lens0=28, lens1=30)
            else:
                jc.face(f0, "happy")
                sofi.face(f0, "happy")
                jc.look(f0 + 10, yaw=-0.4, dur=8)
                sofi.look(f0 + 14, yaw=0.4, dur=8)
                cam.shot(f0, f1, (sx_ - 0.5, sy_ - 3.6, sz_ + 2.2), (sx_, sy_, sz_ + 2.1), (sx_ + 0.3, sy_ - 3.2, sz_ + 2.3), (sx_, sy_, sz_ + 2.2), lens0=30)
        elif name == "abuela_grita":  # «¡Bajen, que traje más fotos!» (desde abajo, con la pila de álbumes)
            key(bisagra, "rotation_euler", f0, (0, 0, -1.6), interp="CONSTANT")
            al = (3.4, -1.6)
            abuela.place(f0, (al[0], al[1], 0), yaw=yaw_to(al, (2.6, -3.0)))
            abuela.face(f0, "laugh")
            abuela.look(f0, pitch=-0.4, dur=4)
            abuela.arms(f0, "reach", dur=0)
            cam.shot(f0, f1, (2.6, -3.6, 1.0), (al[0], al[1], 2.0), (2.65, -3.3, 0.95), (al[0], al[1], 2.1), lens0=24)

    # ---------------- vida, gestos y boca
    for a in avs:
        vida(a, 0.7, f_end=END)
    who = {"a": abuela, "t": tia, "j": jc, "s": sofi}
    for lid, (a0, a1) in lines.items():
        if lid[0] not in who:
            continue
        a = who[lid[0]]
        a.talk(a0, a1, expr_after=None)
        gestos(a, [(a0, a1)], energy=1.0)
    for a in avs:
        a.blinks(1, END)
    RB.bake_all(END)
    return END
