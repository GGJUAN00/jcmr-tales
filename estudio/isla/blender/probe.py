"""Imprime posiciones de objetos en ciertos frames, para depurar una escena sin renderizar.
blender -b -P isla/blender/probe.py -- --project isla/projects/piloto --objs cofre,Tico,cam --frames 300,350,450
"""
import sys, os, json, importlib.util
argv = sys.argv[sys.argv.index("--") + 1:]
a = lambda n: argv[argv.index(n) + 1]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import isla_lib as lib  # noqa
import bpy  # noqa
proj = os.path.abspath(a("--project"))
spec = importlib.util.spec_from_file_location("scene", os.path.join(proj, "scene.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
mod.build({})
for f in [int(x) for x in a("--frames").split(",")]:
    bpy.context.scene.frame_set(f)
    row = []
    for n in a("--objs").split(","):
        p = bpy.data.objects[n].matrix_world.translation
        row.append(f"{n}=({p.x:.1f},{p.y:.1f},{p.z:.1f})")
    print(f"[probe] {f}: " + "  ".join(row))
