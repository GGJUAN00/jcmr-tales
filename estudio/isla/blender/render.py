"""Arma la escena de un proyecto y la renderiza.

blender -b -P isla/blender/render.py -- --project isla/projects/piloto [--preview] [--frames 1-120] [--stills 10,200,450] [--save]
  --preview   540x960 y menos muestras (rápido)
  --frames    solo ese rango
  --stills    solo esos frames, a <proyecto>/stills/ (para el storyboard)
  --save      guarda además el .blend para abrirlo en Blender y revisar a mano
Los frames salen en public/isla/<proyecto>/frames/ (o frames_preview/).
"""
import sys, os, json, importlib.util, time

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import isla_lib as lib  # noqa: E402
import bpy  # noqa: E402

proj = os.path.abspath(arg("--project"))
name = os.path.basename(proj)
studio = os.path.abspath(os.path.join(HERE, "..", ".."))
preview = "--preview" in argv

talk = {}
tl_path = os.path.join(proj, "timeline.json")
if os.path.exists(tl_path):
    tl = json.load(open(tl_path, encoding="utf-8"))
    for ln in tl.get("lines", []):
        talk.setdefault(ln["speaker"], []).append((ln["f0"] + 1, ln["f1"] + 1))
else:
    story = json.load(open(os.path.join(proj, "story.json"), encoding="utf-8"))
    for ln in story["lines"]:
        f0 = lib.F(ln["at"])
        talk.setdefault(ln["speaker"], []).append((f0, f0 + int(len(ln["text"]) / 14 * lib.FPS)))

import isla_cara  # noqa: E402
isla_cara.cargar_voz(proj, lib.FPS)

spec = importlib.util.spec_from_file_location("scene", os.path.join(proj, "scene.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
t0 = time.time()
end = mod.build(talk)
print(f"[isla] escena armada en {time.time() - t0:.1f} s; {end} frames")

out = os.path.join(studio, "public", "isla", name, "frames_preview" if preview else "frames")
lib.setup_render(out, end, preview=preview)
sc = bpy.context.scene
sc.render.use_overwrite = False  # retomar: no repite fotogramas ya hechos
if arg("--res"):
    sc.render.resolution_x, sc.render.resolution_y = [int(v) for v in arg("--res").split("x")]
if arg("--samples"):
    sc.eevee.taa_render_samples = int(arg("--samples"))
if "--save" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(proj, name + ".blend"))

if "--build-only" in argv:
    print("[isla] escena guardada; no se renderiza nada")
elif arg("--stills"):
    if "--blur" not in argv:
        sc.render.use_motion_blur = False  # un fotograma suelto no debe mezclarse con el plano vecino
    sd = os.path.join(proj, "stills")
    os.makedirs(sd, exist_ok=True)
    for f in [int(x) for x in arg("--stills").split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(sd, f"{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
        print(f"[isla] still {f}")
else:
    if arg("--frames"):
        a, b = arg("--frames").split("-")
        sc.frame_start, sc.frame_end = int(a), int(b)
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    n = sc.frame_end - sc.frame_start + 1
    print(f"[isla] {n} frames en {time.time() - t0:.0f} s ({(time.time() - t0) / n:.2f} s/frame) -> {out}")
