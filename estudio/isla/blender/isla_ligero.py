"""Oculta del render, plano por plano, lo que está guardado fuera de escena (personajes en FAR, utilería a escala 0).
No cambia la imagen: esas piezas no se ven; solo evita que Blender las prepare en cada fotograma."""
from isla_lib import _fcurves


def _curva(o, path, i):
    for fc in _fcurves(o):
        if fc.data_path == path and fc.array_index == i:
            return fc


def ocultar_por_plano(SH, avatares, utileria):
    n = 0
    grupos = [(a.root, _curva(a.root, "location", 0), lambda v: v < -500) for a in avatares]
    grupos += [(p, _curva(p, "scale", 2), lambda v: abs(v) < 1e-4) for p in utileria]
    todo = []
    for raiz, fc, fuera in grupos:
        if fc is None:
            continue
        est = [all(fuera(fc.evaluate(f)) for f in range(f0, f1)) for f0, f1, _ in SH]
        todo.append((raiz, est))
    # una pieza (p. ej. la flor en la mano de JC) se oculta si está guardada ella o cualquiera de sus padres
    from collections import defaultdict
    por = defaultdict(list)
    for raiz, est in todo:
        for o in [raiz] + list(raiz.children_recursive):
            if o.type != "EMPTY" or o.instance_type == "COLLECTION" or raiz.name.startswith("g"):
                por[o].append(est)
    for o, ests in por.items():
        fin = [any(e[k] for e in ests) for k in range(len(SH))]
        prev = None
        for (f0, _, _), h in zip(SH, fin):
            if h != prev:
                o.hide_render = h
                o.keyframe_insert("hide_render", frame=f0)
                prev = h
        for fc in _fcurves(o):
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
        n += 1
    print(f"[isla] ligero por plano: {n} piezas")


def una_lampara(nombre):
    """C.room() pone dos lámparas de techo iguales; las junta en una alargada con la misma potencia total (una sola sombra suave)."""
    import bpy
    a, b = bpy.data.objects[nombre], bpy.data.objects[nombre + ".001"]
    sep = abs(a.location.x - b.location.x)
    a.location.x = (a.location.x + b.location.x) / 2
    a.data.shape = "RECTANGLE"
    a.data.size, a.data.size_y = sep + a.data.size, a.data.size
    a.data.energy = (a.data.energy + b.data.energy) * 0.85      # centrada pega más de frente en las caras
    bpy.data.objects.remove(b, do_unlink=True)


def ocultar_escenarios(SH, cam, paso=60, medio=50):
    """Cada escenario está a 'paso' metros del siguiente: en cada plano solo se calculan las piezas del escenario donde está la cámara."""
    import bpy
    bpy.context.view_layer.update()
    fc = _curva(cam.cam, "location", 0)
    donde = [round(fc.evaluate(f0 + 1) / paso) for f0, _, _ in SH]
    n = 0
    for o in bpy.context.scene.objects:
        if o.type not in {"MESH", "CURVE", "FONT", "LIGHT"} or o.hide_render or any(c.data_path == "hide_render" for c in _fcurves(o)):
            continue
        if o.type == "LIGHT" and (o.data.type == "SUN" or o.parent):
            continue
        r = o
        while r.parent:
            r = r.parent
        if _curva(r, "location", 0) or r.name == "cam_shaker":
            continue                                   # personajes y utilería que viaja: ya los trata ocultar_por_plano
        x = o.matrix_world.translation.x
        if x < -500 or max(o.dimensions) > 2.2 * medio:     # cielo y suelos enormes se quedan siempre
            continue
        k, prev = round(x / paso), None
        for (f0, _, _), d in zip(SH, donde):
            h = d != k
            if h != prev:
                o.hide_render = h
                o.keyframe_insert("hide_render", frame=f0)
                prev = h
        for c in _fcurves(o):
            if c.data_path == "hide_render":
                for kp in c.keyframe_points:
                    kp.interpolation = "CONSTANT"
        n += 1
    print(f"[isla] ligero por escenario: {n} piezas; cámara por escenario {sorted(set(donde))}")
