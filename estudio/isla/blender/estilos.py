"""Prueba estilos de render sobre un .blend ya armado, sin tocar el original.
blender -b X.blend --gpu-backend opengl -P isla/blender/estilos.py -- <carpeta> 66,792 base,juguete,plastilina,comic,cine,fieltro
aplicar(estilo) sirve también para el render final (render_blend.py --estilo)."""
import bpy, math, os, sys, time


def _principled(m):
    return [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"] if m.node_tree else []


def _val(b, nombre, v):
    s = b.inputs.get(nombre)
    if s and not s.is_linked:
        s.default_value = v


def _brilla(b):
    s, e = b.inputs.get("Emission Strength"), b.inputs.get("Alpha")
    return (s and (s.is_linked or s.default_value > .3)) or (e and (e.is_linked or e.default_value < .99)) or \
        b.inputs["Transmission Weight"].default_value > .2


def _relieve(m, b, capas, fuerza, dist):
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    alt = None
    for esc, det, peso in capas:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = esc, det
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        x = nt.nodes.new("ShaderNodeMath"); x.operation = "MULTIPLY"; x.inputs[1].default_value = peso
        nt.links.new(n.outputs[0], x.inputs[0])
        if alt:
            y = nt.nodes.new("ShaderNodeMath")
            nt.links.new(alt, y.inputs[0]); nt.links.new(x.outputs[0], y.inputs[1]); alt = y.outputs[0]
        else:
            alt = x.outputs[0]
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = fuerza, dist
    nt.links.new(alt, bp.inputs["Height"])
    if b.inputs["Normal"].is_linked:
        nt.links.new(b.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return alt


def juguete(m, b):
    """Vinilo de coleccion: luz que entra un poco en el material y capa de barniz."""
    _val(b, "Roughness", .45); _val(b, "Coat Weight", .25); _val(b, "Coat Roughness", .3)
    _val(b, "Subsurface Weight", .15); _val(b, "Subsurface Scale", .05)


def plastilina(m, b):
    _val(b, "Roughness", .62); _val(b, "Coat Weight", .12); _val(b, "Coat Roughness", .45)
    _val(b, "Subsurface Weight", .25); _val(b, "Subsurface Scale", .05)
    _relieve(m, b, ((3.0, 1, 1), (11, 2, .42), (45, 2, .10)), 1.0, .11)


def fieltro(m, b):
    _val(b, "Roughness", 1); _val(b, "Coat Weight", 0); _val(b, "Specular IOR Level", .1)
    _val(b, "Sheen Weight", .8); _val(b, "Sheen Roughness", .45)
    _relieve(m, b, ((70, 6, 1), (220, 3, .5)), .8, .02)


def comic(m, b):
    """Tres tonos de luz planos, como un dibujo."""
    nt = m.node_tree
    sal = [l.to_socket for l in b.outputs[0].links]
    _val(b, "Roughness", .9); _val(b, "Specular IOR Level", 0); _val(b, "Coat Weight", 0)
    col = b.inputs["Base Color"]
    luz = nt.nodes.new("ShaderNodeBsdfDiffuse"); luz.inputs["Color"].default_value = (.8, .8, .8, 1)
    a = nt.nodes.new("ShaderNodeShaderToRGB"); nt.links.new(luz.outputs[0], a.inputs[0])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0, (.40, .36, .55, 1)
    e[1].position, e[1].color = .20, (.80, .76, .84, 1)
    x = e.new(.48); x.color = (1.08, 1.06, 1.0, 1)
    nt.links.new(a.outputs[0], r.inputs["Fac"])
    mz = nt.nodes.new("ShaderNodeMix"); mz.data_type = "RGBA"; mz.blend_type = "MULTIPLY"; mz.inputs["Factor"].default_value = 1
    ent = [s for s in mz.inputs if s.type == "RGBA"]
    if col.is_linked:
        nt.links.new(col.links[0].from_socket, ent[0])
    else:
        ent[0].default_value = col.default_value
    nt.links.new(r.outputs["Color"], ent[1])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new([s for s in mz.outputs if s.type == "RGBA"][0], em.inputs["Color"])
    for s in sal:
        nt.links.new(em.outputs[0], s)


def _contorno(grosor=.022):
    k = bpy.data.materials.new("contorno")
    k.use_nodes = True
    nt = k.node_tree
    nt.nodes.clear()
    o, e = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (.018, .012, .03, 1)
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    k.use_backface_culling = True
    k.use_backface_culling_shadow = True
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH" or not ob.data.materials or min(ob.dimensions) < .1 or max(ob.dimensions) > 4:
            continue
        ms = [s.material for s in ob.material_slots if s.material]
        if any(_brilla(b) for m in ms for b in _principled(m)) or any(x.type == "SOLIDIFY" for x in ob.modifiers):
            continue
        if ob.data.users > 1 and "contorno" in [m.name for m in ms]:
            pass
        else:
            ob.data.materials.append(k)
        s = ob.modifiers.new("contorno", "SOLIDIFY")
        s.thickness, s.offset, s.use_flip_normals, s.use_rim = grosor, 1, True, False
        s.material_offset = len(ob.material_slots)


def _cine():
    """Luz de cine: contraluz, contraste AgX suave y fondo desenfocado."""
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Standard"  # AgX lava los colores del canal
    sc.view_settings.use_curve_mapping = True
    c = sc.view_settings.curve_mapping
    k = c.curves[3]
    k.points.new(.25, .205); k.points.new(.72, .745)
    c.update()
    for l in bpy.data.lights:
        if l.type == "AREA":
            l.color = (1, .86, .68)
    d = bpy.data.lights.new("contraluz", "AREA"); d.energy, d.size, d.color = 45, .8, (.62, .8, 1)
    d.specular_factor = .35
    d.use_shadow = True
    o = bpy.data.objects.new("contraluz", d); sc.collection.objects.link(o)
    return o


def _enfoca(contraluz=None, f=2.0):
    """Enfoca al personaje que ocupa el centro del plano."""
    sc = bpy.context.scene
    cam = sc.camera
    dg = bpy.context.evaluated_depsgraph_get()
    from mathutils import Vector
    o, q = cam.matrix_world.translation, cam.matrix_world.to_quaternion()
    ds = []
    for x in (-.06, 0, .06):
        for y in (-.1, 0, .1, .2):
            ok, p, *_ = sc.ray_cast(dg, o, q @ Vector((x, y, -1)).normalized())
            if ok:
                ds.append((p - o).length)
    d = sorted(ds)[len(ds) // 3] if ds else 5
    c = cam.data
    c.dof.use_dof, c.dof.focus_object, c.dof.focus_distance, c.dof.aperture_fstop = True, None, d, f
    if contraluz:
        p = o + (q @ Vector((.25, .35, -1))) * (d + 1.2)
        contraluz.location = p
        contraluz.rotation_euler = ((o + (q @ Vector((0, 0, -1))) * d) - p).to_track_quat("-Z", "Y").to_euler()


def aplicar(estilo):
    if estilo in ("base", ""):
        return None
    fn = {"juguete": juguete, "plastilina": plastilina, "comic": comic, "fieltro": fieltro}.get(estilo)
    if fn:
        for m in list(bpy.data.materials):
            for b in _principled(m):
                if not _brilla(b):
                    try:
                        fn(m, b)
                    except Exception as e:
                        print("[estilo]", m.name, e)
    if estilo == "comic":
        _contorno()
    return _cine() if estilo in ("cine", "juguete") else None


if __name__ == "__main__":
    out, fr, est = sys.argv[sys.argv.index("--") + 1:][:3]
    src = bpy.data.filepath
    os.makedirs(out, exist_ok=True)
    for e in est.split(","):
        bpy.ops.wm.open_mainfile(filepath=src)
        sc = bpy.context.scene
        sc.render.use_motion_blur = False
        sc.render.use_overwrite = True
        sc.render.resolution_percentage = 60
        sc.render.image_settings.file_format = "JPEG"
        luz = aplicar(e)
        for f in map(int, fr.split(",")):
            sc.frame_set(f)
            if e in ("cine", "juguete"):
                _enfoca(luz)
            sc.render.filepath = os.path.join(out, f"{e}_{f:04d}.jpg")
            t = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[estilo] {e} {f} {time.time() - t:.1f}s", flush=True)
