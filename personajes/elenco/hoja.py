"""Hoja de todo el elenco secundario. blender -b --factory-startup --gpu-backend opengl -P isla/personajes/elenco/hoja.py -- <carpeta> elenco|caras|cuerpos [claves,separadas,por,coma]"""
import sys, os, math
A = sys.argv[sys.argv.index("--") + 1:]
AQ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQ, "..", "..", "blender"))
import bpy
from mathutils import Vector
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
import isla_lib as lib, isla_look as L, isla_rbx2 as R2
import isla_abuela, isla_abuelos, isla_feria, isla_mascota, isla_risa, isla_pelo  # noqa: registran atuendos
R2.OUTFITS["papa_jc"] = dict(skin="#8d5a3b", shirt=("polo", "#f7f9ff", "#cfd8ea", "#8fa3c8"), sleeve=("cuff", "#f7f9ff"), pants=("formal", "#1d3a8a"), shoe="#3b2414", sole="#1e1e1e", hair=("buzz", "#17100c"),
                             extras=[lambda av: isla_pelo.bigote(av, "#17100c", ancho=0.105, grueso=0.016, z=-0.092, fino=True)])
out, modo = os.path.abspath(A[0]), A[1]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in sc.render.bl_rna.properties["engine"].enum_items] or True else sc.render.engine
sc.eevee.taa_render_samples = 24
for k, v in (("use_shadows", True), ("use_raytracing", True), ("use_fast_gi", True), ("shadow_ray_count", 2)):
    try: setattr(sc.eevee, k, v)
    except Exception: pass
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w
try: w.use_nodes = True
except Exception: pass
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.36, 0.38, 0.44, 1); bg.inputs[1].default_value = 0.6
claves = [k for k in (A[2].split(",") if len(A) > 2 else R2.OUTFITS) if k != "jc"]
cd = bpy.data.cameras.new("c"); cam = lib.link(bpy.data.objects.new("c", cd)); sc.camera = cam
def luz(loc, e, s, c, tgt):
    d = bpy.data.lights.new("l", "AREA"); d.energy, d.size, d.color = e, s, c
    o = lib.link(bpy.data.objects.new("l", d)); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
lz = [luz((-2.4, -3.2, 4.2), 260, 1.1, (1, .95, .88), (0, 0, 1.6)), luz((3.2, -2.6, 2.2), 60, 2.5, (.75, .85, 1), (0, 0, 1.6)), luz((1.6, 3, 3.8), 160, 2, (1, .97, .92), (0, 0, 1.6))]
lib.box("piso", (30, 30, 0.1), (0, 0, -0.05), "#9ad67a"); lib.box("fondo", (30, 0.2, 14), (0, 6, 5), "#7cc8f7")
def foto(n, f, yaw, dist, z, zc, lens=50):
    p = Vector((math.sin(yaw) * dist, -math.cos(yaw) * dist, zc)); cam.location = p; cd.lens = lens
    cam.rotation_euler = (Vector((0, 0, z)) - p).to_track_quat("-Z", "Y").to_euler()
    sc.frame_set(f); sc.render.filepath = os.path.join(out, n + ".png"); bpy.ops.render.render(write_still=True)
EX = ["neutral", "happy", "laugh", "wow", "worried", "angry", "shout", "sad", "sheepish", "sleep"]
avs = {}
for i, k in enumerate(claves):
    a = R2.make(k, (0, 0, 0), 0.0)
    a.root.location = (0, 0, 0); avs[k] = a
    if modo == "caras":
        for j, e in enumerate(EX): a.face(1 + j * 12, e)
    a.bake(125)
def solo(k):
    for q, a in avs.items():
        for o in [a.root] + list(a.root.children_recursive): o.hide_render = q != k
sc.render.resolution_x, sc.render.resolution_y = (360, 420) if modo != "cuerpos" else (360, 640)
for i, k in enumerate(claves):
    solo(k)
    if modo == "elenco":
        foto(f"{i:02d}_{k}_a", 6, -0.42, 2.25, 2.02, 2.12); foto(f"{i:02d}_{k}_b", 6, 2.4, 2.6, 1.98, 2.2)
    elif modo == "cuerpos":
        foto(f"{i:02d}_{k}", 6, -0.45, 5.2, 1.22, 1.7)
    else:
        for j, e in enumerate(EX): foto(f"{i:02d}_{k}_{j}", 9 + j * 12, -0.25, 1.75, 2.02, 2.05)
