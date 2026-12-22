"""Hoja de modelo de JC. blender -b --factory-startup --gpu-backend opengl -P isla/personajes/jc/hoja.py -- <carpeta> [vistas|caras|poses] [--save]"""
import sys, os, math
A = sys.argv[sys.argv.index("--") + 1:]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "blender"))
import bpy
from mathutils import Vector
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
import isla_lib as lib, isla_look as L, isla_jc as JC
out, modo = os.path.abspath(A[0]), A[1]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = e
        break
    except Exception:
        pass
sc.eevee.taa_render_samples = 48
for k, v in (("use_gtao", True), ("use_fast_gi", True), ("fast_gi_distance", 1.2), ("shadow_ray_count", 3), ("shadow_step_count", 8), ("shadow_resolution_scale", 1.0)):
    try: setattr(sc.eevee, k, v)
    except Exception: pass
for k in ("use_shadows", "use_raytracing"):
    if hasattr(sc.eevee, k):
        setattr(sc.eevee, k, True)
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w
try: w.use_nodes = True
except Exception: pass
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.30, 0.32, 0.38, 1); bg.inputs[1].default_value = 0.45
lib.box("piso", (30, 30, 0.1), (0, 0, -0.05), "#6f6864" if "--dia" not in A else "#8fd46a"); fondo = None if modo == "vistas" else lib.box("fondo", (30, 0.2, 14), (0, 6, 5), "#4a4a55" if "--dia" not in A else "#6cc4ff")
def luz(loc, e, s, c=(1, 1, 1)):
    d = bpy.data.lights.new("l", "AREA"); d.energy, d.size, d.color = e, s, c
    o = lib.link(bpy.data.objects.new("l", d)); o.location = loc
    o.rotation_euler = (Vector((0, 0, 1.3)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
luz((-2.6, -3.4, 4.6), 300, 1.1, (1, .95, .87)); luz((3.6, -2.6, 2.2), 45, 2.5, (.72, .84, 1)); luz((2.4, 3.2, 3.6), 170, 2.4, (1, .97, .92)); luz((-3.0, 2.6, 2.6), 90, 2.4, (.7, .82, 1))
jc = JC.make_jc()
cd = bpy.data.cameras.new("c"); cam = lib.link(bpy.data.objects.new("c", cd)); sc.camera = cam
def cam_a(yaw, dist, z, zc, lens=50):
    p = Vector((math.sin(yaw) * dist, -math.cos(yaw) * dist, zc)); cam.location = p; cd.lens = lens
    cam.rotation_euler = (Vector((0, 0, z)) - p).to_track_quat("-Z", "Y").to_euler()
def foto(n, f=1):
    sc.frame_set(f); sc.render.filepath = os.path.join(out, n + ".png"); bpy.ops.render.render(write_still=True)
sc.render.resolution_x, sc.render.resolution_y = 480, 860
if modo == "vistas":
    jc.bake(3)
    for n, y in (("1_frente", 0), ("2_tres_cuartos", -0.62), ("3_lado", -1.45), ("4_atras", 3.14), ("5_otro_lado", 1.35)):
        cam_a(y, 4.6, 1.22, 1.55); foto(n)
if modo == "caras":
    sc.render.resolution_y = 480
    ex = ["neutral", "happy", "laugh", "wow", "worried", "determined", "angry", "shout", "sad", "grin", "sleep", "hum"]
    for i, e in enumerate(ex): jc.face(1 + i * 10, e)
    jc.bake(140); cam_a(-0.22, 1.9, 2.02, 2.05)
    for i, e in enumerate(ex): foto(f"{i:02d}_{e}", 6 + i * 10)
if modo == "poses":
    for i, p in enumerate(["rest", "up", "out", "reach", "point"]): jc.arms(1 + i * 20, p, dur=1)
    jc.cycle(101, 140, run=True); [[lib.key(h, "rotation_euler", f, 0.0, index=0) for f in (1, 95)] for h in jc.hips]; jc.bake(140); cam_a(-0.5, 7.0, 1.3, 1.8)
    for i, p in enumerate(["rest", "up", "out", "reach", "point"]): foto(f"{i}_{p}", 10 + i * 20)
    foto("5_correr", 112)
if "--4k" in A: sc.render.resolution_percentage = 200
if modo == "retrato":
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1500; jc.face(1, "smile"); jc.bake(3); cam_a(-0.38, 3.9, 1.28, 1.6); foto("JC"); cam_a(-0.95, 3.9, 1.28, 1.6); foto("JC_perfil"); cam_a(0, 3.9, 1.28, 1.6); foto("JC_frente"); cam_a(-0.25, 2.1, 1.98, 2.02); foto("JC_cara")
if "--save" in A: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "JC.blend"))
