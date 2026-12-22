"""Vida: movimiento continuo para que el video se sienta animado y no como imágenes fijas.

Todo se suma ENCIMA de las claves que ya existan (modificadores de ruido de Blender), así que
place / move / arms / look / talk siguen funcionando igual y no hay que reescribir las escenas.

    from isla_vida import vida, gestos, camara_viva, mecer, titilar
    for a in cast: vida(a)                       # respiración, balanceo, cabeza que mira, brazos sueltos
    gestos(sami, [(f0, f1), ...])                # manos y cabeza se mueven mientras habla
    camara_viva(cam)                             # cámara en mano suave + empuje lento en planos quietos
    mecer(lampara, 0.06); titilar(luz.data, 0.15)

Llamar DESPUÉS de crear todas las claves de la escena (al final de build).
"""
import random

import bpy

from isla_lib import _fcurves, key

_SEED = random.Random(7)
GAIN = 2.4  # el ruido de Blender rinde ~1/4 de "strength"; esto lleva los valores a amplitudes visibles


def _fc(obj, path, index):
    """La curva de obj.path[index]; si no existe, la crea con una clave en el frame 1 (valor actual)."""
    for fc in _fcurves(obj):
        if fc.data_path == path and fc.array_index == index:
            return fc
    try:
        obj.keyframe_insert(data_path=path, frame=1, index=index)
    except TypeError:  # propiedad simple (no es arreglo), p. ej. la energía de una luz
        obj.keyframe_insert(data_path=path, frame=1)
    for fc in _fcurves(obj):
        if fc.data_path == path and fc.array_index == index:
            return fc
    return None


def _noise(obj, path, index, strength, scale, f0=None, f1=None, blend=8, phase=None, depth=0):
    """Ruido suave centrado en 0 sumado a la animación existente. scale = frames por oscilación aprox."""
    fc = _fc(obj, path, index)
    if fc is None or strength <= 0:
        return None
    m = fc.modifiers.new("NOISE")
    m.blend_type = "REPLACE"  # REPLACE en Blender = valor + (ruido - 0.5) * fuerza: centrado, no reemplaza la curva
    m.strength = strength * GAIN
    m.scale = scale
    m.phase = _SEED.uniform(0, 100) if phase is None else phase
    m.depth = depth
    if f0 is not None and f1 is not None:
        m.use_restricted_range = True
        m.frame_start, m.frame_end = f0, f1
        m.blend_in = m.blend_out = min(blend, max(1, (f1 - f0) // 3))
    return m


def vida(av, energy=1.0, f_end=None):
    """Idle continuo de un RobloxAvatar: respira, se balancea, mira alrededor y los brazos no quedan rígidos."""
    e = energy
    _noise(av.neck, "rotation_euler", 2, 0.30 * e, 75)   # mira a los lados
    _noise(av.neck, "rotation_euler", 0, 0.12 * e, 55)   # sube y baja la mirada
    _noise(av.neck, "rotation_euler", 1, 0.06 * e, 90)   # ladea la cabeza
    _noise(av.torso, "scale", 2, 0.035 * e, 28)          # respiración
    _noise(av.torso, "scale", 0, 0.02 * e, 28)
    _noise(av.root, "rotation_euler", 2, 0.07 * e, 95)   # se reacomoda
    _noise(av.root, "rotation_euler", 1, 0.025 * e, 70)  # carga el peso de un pie al otro
    for sh in av.shoulders:
        _noise(sh, "rotation_euler", 0, 0.16 * e, 50)    # brazos que se mecen
        _noise(sh, "rotation_euler", 1, 0.07 * e, 65)
    if f_end and hasattr(av, "blinks"):
        try:
            av.blinks(1, f_end)
        except Exception:
            pass


def gestos(av, ranges, energy=1.0):
    """Mientras el personaje habla: manos que acompañan y cabeza que asiente. ranges = [(f0, f1), ...]."""
    e = energy
    for f0, f1 in ranges:
        if f1 - f0 < 8:
            continue
        L, R = av.shoulders
        main = R if _SEED.random() < 0.65 else L          # una mano protagonista, la otra acompaña
        _noise(main, "rotation_euler", 0, 0.9 * e, 14, f0, f1)
        _noise(main, "rotation_euler", 1, 0.35 * e, 18, f0, f1)
        other = L if main is R else R
        _noise(other, "rotation_euler", 0, 0.35 * e, 20, f0, f1)
        _noise(av.neck, "rotation_euler", 0, 0.22 * e, 11, f0, f1)  # asiente
        _noise(av.neck, "rotation_euler", 2, 0.18 * e, 16, f0, f1)
        _noise(av.root, "rotation_euler", 2, 0.08 * e, 22, f0, f1)


# Lenguaje corporal: el cuerpo cuenta la emoción antes que la cara (se lee aunque el personaje esté lejos).
# neck = (inclinar abajo +, ladear); hombros = (adelante -, abrir ±); torso = inclinar adelante +
POSTURAS = {
    "neutral":   dict(neck=(0.0, 0.0), L=(0, 0, 0), R=(0, 0, 0), lean=0.0),
    "triste":    dict(neck=(0.38, 0.08), L=(-0.12, 0.05, 0), R=(-0.12, -0.05, 0), lean=0.10),
    "miedo":     dict(neck=(-0.12, 0.0), L=(-1.35, 0.45, 0), R=(-1.35, -0.45, 0), lean=-0.08),
    "alegre":    dict(neck=(-0.15, 0.0), L=(0, 0.55, 0), R=(0, -0.55, 0), lean=-0.05),
    "enojado":   dict(neck=(0.2, 0.0), L=(0.25, 0.15, 0), R=(0.25, -0.15, 0), lean=0.12),
    "sorpresa":  dict(neck=(-0.25, 0.0), L=(-0.4, 0.9, 0), R=(-0.4, -0.9, 0), lean=-0.10),
    "pensativo": dict(neck=(0.12, 0.18), L=(0, 0, 0), R=(-1.75, -0.35, 0), lean=0.03),
    "decidido":  dict(neck=(-0.05, 0.0), L=(0.1, 0.12, 0), R=(0.1, -0.12, 0), lean=0.06),
    "cansado":   dict(neck=(0.3, -0.1), L=(0.05, 0.02, 0), R=(0.05, -0.02, 0), lean=0.14),
}


def postura(av, f, emocion, dur=8):
    """Lleva el cuerpo a una postura de emoción en `dur` fotogramas (con anticipación suave del BEZIER).
    Se combina con vida(): el ruido sigue encima, así nunca queda congelado."""
    p = POSTURAS[emocion]
    for i, v in enumerate(p["neck"]):
        key(av.neck, "rotation_euler", f, index=i)
        key(av.neck, "rotation_euler", f + dur, v, index=i)
    L, R = av.shoulders
    for sh, val in ((L, p["L"]), (R, p["R"])):
        key(sh, "rotation_euler", f)
        key(sh, "rotation_euler", f + dur, val)
    key(av.root, "rotation_euler", f, index=0)
    key(av.root, "rotation_euler", f + dur, p["lean"], index=0)
    face = {"triste": "sad", "miedo": "worried", "alegre": "happy", "enojado": "angry", "sorpresa": "wow",
            "pensativo": "worried", "decidido": "determined", "cansado": "sad", "neutral": "neutral"}[emocion]
    try:
        av.face(f, face)
    except Exception:
        pass


def rebote(obj, f, amp=0.25, dur=10):
    """Squash & stretch al aparecer, caer o ser tocado: aplasta, estira y se asienta (objetos y props)."""
    s0 = tuple(obj.scale)
    key(obj, "scale", f, s0)
    key(obj, "scale", f + dur * 0.25, (s0[0] * (1 + amp), s0[1] * (1 + amp), s0[2] * (1 - amp)))
    key(obj, "scale", f + dur * 0.55, (s0[0] * (1 - amp * 0.5), s0[1] * (1 - amp * 0.5), s0[2] * (1 + amp * 0.6)))
    key(obj, "scale", f + dur, s0)


def camara_viva(cam, amp=0.035, push=0.06):
    """Cámara en mano muy suave en todo el video y, en los planos quietos, un empuje lento hacia el sujeto.
    push: fracción de la distancia que avanza en un plano sin movimiento (se aplica a los planos creados después)."""
    _noise(cam.shaker, "location", 0, amp, 70)
    _noise(cam.shaker, "location", 2, amp * 0.8, 55)
    _noise(cam.shaker, "location", 1, amp * 0.5, 80)
    # sin ruido de rotación en el shaker: está en el origen del mundo y giraría la cámara varios metros
    if push and not getattr(cam, "_viva", False):
        orig = cam.shot

        def shot(f0, f1, pos0, tgt0, pos1=None, tgt1=None, lens0=None, lens1=None, ease="BEZIER"):
            if pos1 is None and tgt1 is None:
                p0, t0 = list(pos0), list(tgt0)
                pos1 = tuple(p + (t - p) * push for p, t in zip(p0, t0))
            return orig(f0, f1, pos0, tgt0, pos1, tgt1, lens0, lens1, ease)

        cam.shot = shot
        cam._viva = True


def mecer(obj, amp=0.05, scale=60):
    """Objeto que se mece (lámparas colgantes, carteles, plantas, peluches)."""
    _noise(obj, "rotation_euler", 0, amp, scale)
    _noise(obj, "rotation_euler", 1, amp, scale * 1.3)


def flotar(obj, amp=0.08, scale=50):
    """Objeto que flota o respira arriba y abajo (magia, brillos, cosas suspendidas)."""
    _noise(obj, "location", 2, amp, scale)


def titilar(light_data, rel=0.15, scale=6):
    """Luz que parpadea un poco (fluorescentes, velas, letreros). rel = fracción de la energía actual."""
    _noise(light_data, "energy", 0, light_data.energy * rel, scale)


def polvo(name, center, size=(6, 6, 3), n=40, f_end=250, color=(1.0, 0.95, 0.85)):
    """Motas de polvo que flotan en la luz: dan vida a interiores sin costo de render apreciable."""
    from isla_lib import sphere
    rr = random.Random(name)
    objs = []
    for i in range(n):
        loc = tuple(c + rr.uniform(-s / 2, s / 2) for c, s in zip(center, size))
        o = sphere(f"{name}_{i}", 0.012, loc, "#fff4dd", emit=2.0, seg=6)
        _noise(o, "location", 0, 0.25, rr.uniform(80, 140))
        _noise(o, "location", 1, 0.25, rr.uniform(80, 140))
        _noise(o, "location", 2, 0.18, rr.uniform(90, 160))
        objs.append(o)
    return objs
