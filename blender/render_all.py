"""Blender -b blender/bettycom.blend --python blender/render_all.py -- <samples> [start end]"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
sc = bpy.context.scene
sc.eevee.taa_render_samples = int(a[0])
if len(a) > 2:
    sc.frame_start, sc.frame_end = int(a[1]), int(a[2])
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.render.use_overwrite = False
sc.render.use_placeholder = True
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sc.render.filepath = os.path.join(root, "render/frames/f####")
bpy.ops.render.render(animation=True)
