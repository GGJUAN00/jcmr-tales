"""Renderiza desde un .blend ya armado (sin reconstruir la escena).

blender -b isla/projects/X/X.blend -P isla/blender/render_blend.py -- --out <carpeta> [--preview] [--frames 1-250] [--step 53] [--samples 24]
No repite fotogramas que ya existen (se puede retomar después de un corte).
"""
import sys, os, time
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d


sc = bpy.context.scene
out = os.path.abspath(arg("--out"))
os.makedirs(out, exist_ok=True)
preview = "--preview" in argv
sc.render.resolution_x = 540 if preview else 1080
sc.render.resolution_y = 960 if preview else 1920
sc.render.resolution_percentage = int(arg("--pct", 100))
try:
    sc.eevee.taa_render_samples = int(arg("--samples", 12 if preview else 24))
except Exception:
    pass
if arg("--frames"):
    a, b = arg("--frames").split("-")
    sc.frame_start, sc.frame_end = int(a), int(b)
sc.frame_step = int(arg("--step", 1))
if "--full" not in argv:
    # ajuste rápido probado: ~25 % menos tiempo, diferencia invisible (PSNR 44 dB)
    for _a, _v in (("shadow_ray_count", 1), ("shadow_step_count", 4), ("fast_gi_step_count", 4),
                   ("fast_gi_resolution", "4"), ("shadow_resolution_scale", 0.5)):
        try:
            setattr(sc.eevee, _a, _v)
        except Exception:
            pass
if "--no-mblur" in argv:
    sc.render.use_motion_blur = False
if "--no-rt" in argv:
    try:
        sc.eevee.use_raytracing = False
    except Exception:
        pass
sc.render.filepath = out.rstrip("/\\") + "/"
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 90
sc.render.use_overwrite = False
if "--persist" in argv:
    sc.render.use_persistent_data = True  # conserva la escena en memoria entre fotogramas
sc.render.use_placeholder = False
t0 = time.time()
bpy.ops.render.render(animation=True)
print(f"[isla] listo {sc.frame_start}-{sc.frame_end} paso {sc.frame_step} en {time.time() - t0:.0f} s -> {out}")
