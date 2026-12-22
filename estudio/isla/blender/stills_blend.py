"""Storyboard desde el .blend ya armado (sin volver a construir la escena).
blender -b proyecto.blend --gpu-backend opengl -P isla/blender/stills_blend.py -- <carpeta> 10,200,450"""
import os, sys
import bpy
out, fr = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.render.use_motion_blur = False
sc.render.use_overwrite = True
for f in [int(x) for x in fr.split(",")]:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f"{f:04d}.jpg")
    bpy.ops.render.render(write_still=True)
    print(f"[isla] still {f}", flush=True)
