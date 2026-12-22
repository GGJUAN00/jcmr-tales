"""Posiciones en frames concretos, leyendo un .blend ya armado (rápido).
blender -b X.blend -P isla/blender/probe_blend.py -- Tico,bruma,cam 160,1061,1273
"""
import sys, bpy
a = sys.argv[sys.argv.index("--") + 1:]
names, frames = a[0].split(","), [int(x) for x in a[1].split(",")]
sc = bpy.context.scene
for f in frames:
    sc.frame_set(f)
    row = []
    for n in names:
        o = bpy.data.objects.get(n)
        if not o:
            row.append(f"{n}=?")
            continue
        p = o.matrix_world.translation
        s = o.scale
        row.append(f"{n}=({p.x:.1f},{p.y:.1f},{p.z:.1f}) s{s.x:.2f}")
    print(f"[probe] {f}: " + "  ".join(row))
