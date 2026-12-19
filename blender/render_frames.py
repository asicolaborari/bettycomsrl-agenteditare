"""Blender -b blender/bettycom.blend --python blender/render_frames.py -- <out_dir> <scale%> <samples> f1 f2 ..."""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
out, pct, smp, frames = a[0], int(a[1]), int(a[2]), [int(x) for x in a[3:]]
sc = bpy.context.scene
sc.render.resolution_percentage = pct
sc.eevee.taa_render_samples = smp
sc.render.image_settings.file_format = "PNG"
os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
