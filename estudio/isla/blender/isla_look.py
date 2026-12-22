"""Isla Guacamaya: materiales procedurales, cielo, luz y posprocesado.
Todo se genera con nodos (sin texturas descargadas)."""
import bpy, math
from isla_lib import rgb, scene, key

_cache = {}


# ---------------------------------------------------------------- utilidades de nodos
def _new(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf


def _coord(nt, scale=1.0, stretch=(1, 1, 1)):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale * stretch[0], scale * stretch[1], scale * stretch[2])
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def _noise(nt, vec, scale, detail=4.0, rough=0.55, dims="3D"):
    n = nt.nodes.new("ShaderNodeTexNoise")
    try:
        n.noise_dimensions = dims
    except Exception:
        pass
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    nt.links.new(vec, n.inputs["Vector"])
    return n


def _ramp(nt, fac, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    els = r.color_ramp.elements
    while len(els) > 1:
        els.remove(els[-1])
    for i, (pos, col) in enumerate(stops):
        e = els[0] if i == 0 else els.new(pos)
        e.position = pos
        e.color = (*rgb(col), 1)
    nt.links.new(fac, r.inputs["Fac"])
    return r.outputs["Color"]


def _bump(nt, bsdf, height, strength=0.3, distance=0.05):
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = distance
    nt.links.new(height, b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])


def _set(bsdf, rough=0.6, spec=0.5, coat=0.0):
    bsdf.inputs["Roughness"].default_value = rough
    for nm in ("Specular IOR Level", "Specular"):
        if nm in bsdf.inputs:
            bsdf.inputs[nm].default_value = spec
            break
    if coat and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.15


def cached(fn):
    def w(*a, **k):
        kk = (fn.__name__, a, tuple(sorted(k.items())))
        if kk not in _cache:
            _cache[kk] = fn(*a, **k)
        return _cache[kk]
    return w


# ---------------------------------------------------------------- materiales
@cached
def sand(c1="#f6e6c0", c2="#e3cc9c", wet=False):
    m, nt, b = _new("arena")
    v = _coord(nt, 1.0)
    n = _noise(nt, v, 0.35, 6)
    col = _ramp(nt, n.outputs["Fac"], [(0.35, c1), (0.7, c2)] if not wet else [(0.35, "#d8b77a"), (0.7, "#c49d5e")])
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    nt.links.new(col, b.inputs["Base Color"])
    g = _noise(nt, v, 60, 2)
    _bump(nt, b, g.outputs["Fac"], 0.18 if not wet else 0.08, 0.02)
    _set(b, 0.95 if not wet else 0.45, 0.3)
    m.diffuse_color = (*rgb(c1), 1)
    return m


@cached
def water(deep="#0e86c4", shallow="#26c3e0", speed=1.0):
    """Agua con oleaje animado (la textura cambia sola con el tiempo)."""
    m, nt, b = _new("agua")
    v = _coord(nt, 1.0, (1, 1, 1))
    n = _noise(nt, v, 0.08, 3, dims="4D")
    col = _ramp(nt, n.outputs["Fac"], [(0.4, deep), (0.62, shallow)])
    nt.links.new(col, b.inputs["Base Color"])
    w = _noise(nt, v, 0.9, 5, 0.6, dims="4D")
    _bump(nt, b, w.outputs["Fac"], 0.45, 0.15)
    _set(b, 0.04, 0.8, coat=0.4)
    # el tiempo mueve la textura
    for node in (n, w):
        sock = node.inputs["W"]
        sock.default_value = 0
        sock.keyframe_insert("default_value", frame=1)
        sock.default_value = 3.0 * speed
        sock.keyframe_insert("default_value", frame=1300)
    _linear_all(m.node_tree)
    m.diffuse_color = (*rgb(deep), 1)
    return m


def _linear_all(idb):
    from isla_lib import _fcurves
    for fc in _fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        try:
            fc.extrapolation = "LINEAR"
        except Exception:
            pass


@cached
def grass(c1="#7ccf4a", c2="#3f9a32"):
    m, nt, b = _new("pasto")
    v = _coord(nt, 1.0)
    n = _noise(nt, v, 0.25, 6)
    col = _ramp(nt, n.outputs["Fac"], [(0.3, c1), (0.5, "#5cb83c"), (0.72, c2)])
    nt.links.new(col, b.inputs["Base Color"])
    g = _noise(nt, v, 40, 3)
    _bump(nt, b, g.outputs["Fac"], 0.25, 0.03)
    _set(b, 0.9, 0.3)
    m.diffuse_color = (*rgb(c1), 1)
    return m


@cached
def dirt():
    m, nt, b = _new("tierra")
    v = _coord(nt, 1.0)
    n = _noise(nt, v, 0.4, 6)
    col = _ramp(nt, n.outputs["Fac"], [(0.35, "#d9b27a"), (0.7, "#b98a55")])
    nt.links.new(col, b.inputs["Base Color"])
    _bump(nt, b, _noise(nt, v, 30, 3).outputs["Fac"], 0.25, 0.03)
    _set(b, 0.95, 0.2)
    return m


@cached
def wood(c1="#b27440", c2="#7e4c27", scale=2.5):
    m, nt, b = _new("madera")
    v = _coord(nt, 1.0, (scale, 0.4, 0.4))
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 4.0
    wv.inputs["Distortion"].default_value = 4.0
    wv.inputs["Detail"].default_value = 3.0
    nt.links.new(v, wv.inputs["Vector"])
    col = _ramp(nt, wv.outputs["Fac"], [(0.15, c1), (0.5, c1), (0.95, c2)])
    nt.links.new(col, b.inputs["Base Color"])
    _bump(nt, b, wv.outputs["Fac"], 0.25, 0.02)
    _set(b, 0.75, 0.35)
    m.diffuse_color = (*rgb(c1), 1)
    return m


@cached
def cobble():
    m, nt, b = _new("empedrado")
    v = _coord(nt, 1.0)
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    try:
        vo.feature = "DISTANCE_TO_EDGE"
    except Exception:
        pass
    vo.inputs["Scale"].default_value = 1.6
    nt.links.new(v, vo.inputs["Vector"])
    n = _noise(nt, v, 0.6, 4)
    stones = _ramp(nt, n.outputs["Fac"], [(0.3, "#d8c8ae"), (0.7, "#b7a387")])
    gap = _ramp(nt, vo.outputs["Distance"], [(0.02, "#6e6253"), (0.08, "#ffffff")])
    mix = nt.nodes.new("ShaderNodeVectorMath")
    mix.operation = "MULTIPLY"
    nt.links.new(stones, mix.inputs[0])
    nt.links.new(gap, mix.inputs[1])
    nt.links.new(mix.outputs[0], b.inputs["Base Color"])
    _bump(nt, b, vo.outputs["Distance"], 0.6, 0.06)
    _set(b, 0.85, 0.3)
    m.diffuse_color = (*rgb("#c9b89c"), 1)
    return m


@cached
def stucco(color):
    m, nt, b = _new("estuco")
    v = _coord(nt, 1.0)
    n = _noise(nt, v, 1.2, 5)
    c2 = "#%02x%02x%02x" % tuple(max(0, int(int(color.lstrip("#")[i:i + 2], 16) * 0.88)) for i in (0, 2, 4))
    col = _ramp(nt, n.outputs["Fac"], [(0.3, color), (0.75, c2)])
    nt.links.new(col, b.inputs["Base Color"])
    _bump(nt, b, _noise(nt, v, 14, 3).outputs["Fac"], 0.12, 0.02)
    _set(b, 0.85, 0.3)
    m.diffuse_color = (*rgb(color), 1)
    return m


@cached
def tiles():
    m, nt, b = _new("tejas")
    v = _coord(nt, 1.0, (0.2, 2.5, 1))
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 1.0
    nt.links.new(v, wv.inputs["Vector"])
    col = _ramp(nt, wv.outputs["Fac"], [(0.2, "#c8552f"), (0.8, "#9c3b22")])
    nt.links.new(col, b.inputs["Base Color"])
    _bump(nt, b, wv.outputs["Fac"], 0.5, 0.05)
    _set(b, 0.7, 0.35)
    return m


@cached
def rock(c="#9a9a92"):
    m, nt, b = _new("roca")
    v = _coord(nt, 1.0)
    n = _noise(nt, v, 1.5, 6)
    col = _ramp(nt, n.outputs["Fac"], [(0.3, c), (0.7, "#6f6e68")])
    nt.links.new(col, b.inputs["Base Color"])
    _bump(nt, b, n.outputs["Fac"], 0.5, 0.1)
    _set(b, 0.9, 0.3)
    return m


@cached
def bark(c1="#8a6544", c2="#5e432c"):
    m, nt, b = _new("corteza")
    v = _coord(nt, 1.0, (3, 3, 0.4))
    n = _noise(nt, v, 1.0, 6)
    col = _ramp(nt, n.outputs["Fac"], [(0.35, c1), (0.65, c2)])
    nt.links.new(col, b.inputs["Base Color"])
    _bump(nt, b, n.outputs["Fac"], 0.7, 0.08)
    _set(b, 0.9, 0.25)
    m.diffuse_color = (*rgb(c1), 1)
    return m


@cached
def leaf(c1="#45b33a", c2="#2b8a2a"):
    m, nt, b = _new("hojas")
    v = _coord(nt, 1.0)
    n = _noise(nt, v, 2.0, 4)
    col = _ramp(nt, n.outputs["Fac"], [(0.35, c1), (0.7, c2)])
    nt.links.new(col, b.inputs["Base Color"])
    _bump(nt, b, _noise(nt, v, 8, 3).outputs["Fac"], 0.3, 0.05)
    _set(b, 0.6, 0.4)
    if "Subsurface Weight" in b.inputs:
        b.inputs["Subsurface Weight"].default_value = 0.1
    m.diffuse_color = (*rgb(c1), 1)
    return m


@cached
def plastic(color, rough=0.35):
    """Plástico de juguete para personajes."""
    m, nt, b = _new("plastico")
    b.inputs["Base Color"].default_value = (*rgb(color), 1)
    _set(b, rough, 0.55, coat=0.25)
    m.diffuse_color = (*rgb(color), 1)
    return m


@cached
def stripes(c1, c2, scale=9.0, axis="Z", rough=0.45):
    """Tela a rayas (camisas, toldos). axis = dirección en que se repiten las rayas."""
    m, nt, b = _new("rayas")
    v = _coord(nt, 1.0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(v, sep.inputs[0])
    mt = nt.nodes.new("ShaderNodeMath")
    mt.operation = "MULTIPLY"
    mt.inputs[1].default_value = scale
    nt.links.new(sep.outputs[axis], mt.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    nt.links.new(mt.outputs[0], fr.inputs[0])
    col = _ramp(nt, fr.outputs[0], [(0.0, c1), (0.5, c2)])
    r = [n for n in nt.nodes if n.bl_idname == "ShaderNodeValToRGB"][-1]
    r.color_ramp.interpolation = "CONSTANT"
    nt.links.new(col, b.inputs["Base Color"])
    _set(b, rough, 0.5, coat=0.15)
    m.diffuse_color = (*rgb(c1), 1)
    return m


@cached
def checker(c1, c2, scale=8.0, rough=0.5):
    """Tela a cuadros (delantales, manteles)."""
    m, nt, b = _new("cuadros")
    v = _coord(nt, 1.0)
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = (*rgb(c1), 1)
    ck.inputs["Color2"].default_value = (*rgb(c2), 1)
    nt.links.new(v, ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], b.inputs["Base Color"])
    _set(b, rough, 0.4)
    m.diffuse_color = (*rgb(c1), 1)
    return m


@cached
def flagstone(scale=0.9):
    """Piso de lajas irregulares con juntas (plazas y calles)."""
    m, nt, b = _new("lajas")
    v = _coord(nt, 1.0)
    edge = nt.nodes.new("ShaderNodeTexVoronoi")
    try:
        edge.feature = "DISTANCE_TO_EDGE"
    except Exception:
        pass
    edge.inputs["Scale"].default_value = scale
    nt.links.new(v, edge.inputs["Vector"])
    cell = nt.nodes.new("ShaderNodeTexVoronoi")
    cell.inputs["Scale"].default_value = scale
    nt.links.new(v, cell.inputs["Vector"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(cell.outputs["Color"], bw.inputs["Color"])
    stone = _ramp(nt, bw.outputs["Val"], [(0.2, "#bdb5a8"), (0.5, "#d3ccbf"), (0.8, "#a9a094")])
    n = _noise(nt, v, 3.0, 5)
    dirtc = _ramp(nt, n.outputs["Fac"], [(0.35, "#ffffff"), (0.75, "#e4ddd0")])
    gap = _ramp(nt, edge.outputs["Distance"], [(0.015, "#7c7468"), (0.045, "#ffffff")])
    mul1 = nt.nodes.new("ShaderNodeVectorMath")
    mul1.operation = "MULTIPLY"
    nt.links.new(stone, mul1.inputs[0])
    nt.links.new(gap, mul1.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeVectorMath")
    mul2.operation = "MULTIPLY"
    nt.links.new(mul1.outputs[0], mul2.inputs[0])
    nt.links.new(dirtc, mul2.inputs[1])
    nt.links.new(mul2.outputs[0], b.inputs["Base Color"])
    _bump(nt, b, edge.outputs["Distance"], 0.8, 0.05)
    _set(b, 0.8, 0.35)
    m.diffuse_color = (*rgb("#c8c0b2"), 1)
    return m


@cached
def cloud():
    m, nt, b = _new("nube")
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Emission Color"].default_value = (*rgb("#eaf6ff"), 1)
    b.inputs["Emission Strength"].default_value = 0.35
    _set(b, 1.0, 0.0)
    return m


def apply(obj, m):
    if obj.data and hasattr(obj.data, "materials"):
        obj.data.materials.clear()
        obj.data.materials.append(m)
    return obj


# ---------------------------------------------------------------- cielo, luz y neblina
class Sky:
    def __init__(self, zenith="#2f86ea", horizon="#d4f1ff", haze=0.0):
        w = bpy.data.worlds.new("cielo")
        scene().world = w
        try:
            w.use_nodes = True
        except Exception:
            pass
        nt = w.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out = nt.nodes.new("ShaderNodeOutputWorld")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        self.ramp = nt.nodes.new("ShaderNodeValToRGB")
        els = self.ramp.color_ramp.elements
        els[0].position, els[0].color = 0.5, (*rgb(horizon), 1)
        els[1].position, els[1].color = 0.64, (*rgb(zenith), 1)
        nt.links.new(sep.outputs["Z"], self.ramp.inputs["Fac"])
        # la luz ambiente es un color parejo (el degradado solo se ve de fondo)
        lp = nt.nodes.new("ShaderNodeLightPath")
        amb = nt.nodes.new("ShaderNodeBackground")
        self.amb = amb
        amb.inputs["Color"].default_value = (*rgb("#a8d8ff"), 1)
        amb.inputs["Strength"].default_value = 0.75
        sky = nt.nodes.new("ShaderNodeBackground")
        sky.inputs["Strength"].default_value = 1.0
        nt.links.new(self.ramp.outputs["Color"], sky.inputs["Color"])
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
        nt.links.new(amb.outputs["Background"], mix.inputs[1])
        nt.links.new(sky.outputs["Background"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        if haze:
            vol = nt.nodes.new("ShaderNodeVolumeScatter")
            vol.inputs["Density"].default_value = haze
            vol.inputs["Color"].default_value = (*rgb("#d6efff"), 1)
            nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
            self.vol = vol
        else:
            self.vol = None

        # sol cálido + relleno frío sin sombra
        ld = bpy.data.lights.new("sol", "SUN")
        ld.energy = 4.2
        ld.angle = math.radians(3)
        ld.color = rgb("#fff1d6")
        self.sun = bpy.data.objects.new("sol", ld)
        scene().collection.objects.link(self.sun)
        self.sun.rotation_euler = (math.radians(48), math.radians(12), math.radians(35))
        fd = bpy.data.lights.new("relleno", "SUN")
        fd.energy = 0.7
        fd.color = rgb("#bfe0ff")
        try:
            fd.use_shadow = False
        except Exception:
            pass
        fill = bpy.data.objects.new("relleno", fd)
        scene().collection.objects.link(fill)
        fill.rotation_euler = (math.radians(60), 0, math.radians(215))

    def sunset(self, f0, f1):
        ld = self.sun.data
        key(ld, "color", f0)
        key(ld, "color", f1, rgb("#ffcf9a"))
        key(ld, "energy", f0)
        key(ld, "energy", f1, 3.6)
        key(self.sun, "rotation_euler", f0)
        key(self.sun, "rotation_euler", f1, (math.radians(72), math.radians(12), math.radians(35)))
        els = self.ramp.color_ramp.elements
        for e, col in ((els[0], "#ffd2a8"), (els[1], "#6f8fe0")):
            e.keyframe_insert("color", frame=f0)
            e.color = (*rgb(col), 1)
            e.keyframe_insert("color", frame=f1)
        s = self.amb.inputs["Color"]
        s.keyframe_insert("default_value", frame=f0)
        s.default_value = (*rgb("#ffd9c0"), 1)
        s.keyframe_insert("default_value", frame=f1)


# ---------------------------------------------------------------- posprocesado (brillo suave)
def post(bloom=0.35):
    sc = scene()
    try:
        ng = bpy.data.node_groups.new("post", "CompositorNodeTree")
        sc.compositing_node_group = ng
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        out = ng.nodes.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        for nm, val in (("Type", "Bloom"), ("Quality", "Medium")):
            if nm in gl.inputs:
                try:
                    gl.inputs[nm].default_value = val
                except Exception:
                    pass
        for nm, val in (("Threshold", 0.85), ("Strength", bloom), ("Size", 0.6)):
            if nm in gl.inputs:
                gl.inputs[nm].default_value = val
        ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ng.links.new(gl.outputs["Image"], out.inputs[0])
        return True
    except Exception as e:
        print("[isla] posprocesado no disponible:", e)
        return False
