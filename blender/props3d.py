"""Produsele Betty în 3D (pâine, cozonac, amandină, ecler, savarină, cartof), randate transparent, aceleași lumini ca Urâta.

  Blender -b --factory-startup --python blender/props3d.py -- <out_dir>
"""
import math, os, random, sys
import bpy, bmesh
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/props3d"
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = sc.render.resolution_y = 700
sc.render.film_transparent = True
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Punchy"
except Exception:
    pass
for k, v in (("taa_render_samples", 48), ("use_raytracing", True), ("use_gtao", True)):
    if hasattr(sc.eevee, k): setattr(sc.eevee, k, v)
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.34, 0.42, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

def mat(name, color, rough=0.5, coat=0.0, bump=0.0, scale=20.0, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1); p.inputs["Roughness"].default_value = rough
    if coat: p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = 0.15
    if sss: p.inputs["Subsurface Weight"].default_value = sss
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 8
        b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = 0.05
        nt.links.new(n.outputs["Fac"], b.inputs["Height"]); nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    return m

def ramp_mat(name, c_bot, c_top, zmin, zmax, rough=0.45, coat=0.4, bump=0.3):
    m = mat(name, c_bot, rough, coat, bump, 18)
    nt = m.node_tree; N = nt.nodes; p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); mr = N.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.15; mr.inputs["From Max"].default_value = 0.95  # coordonate Generated (0..1 pe obiect)
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*c_bot, 1); r.color_ramp.elements[1].color = (*c_top, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    return m

def stripes_mat(name, c1, c2, scale, axis="Z", rings=False):
    m = mat(name, c1, 0.6)
    nt = m.node_tree; N = nt.nodes; p = N["Principled BSDF"]
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "RINGS" if rings else "BANDS"
    if not rings: wv.bands_direction = axis
    else: wv.rings_direction = "Y"
    wv.inputs["Scale"].default_value = scale; wv.inputs["Distortion"].default_value = 0.0 if rings else 0
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"
    r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].position = 0.5; r.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(wv.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    return m

def put(o, m, sub=2):
    o.data.materials.clear(); o.data.materials.append(m)
    for poly in o.data.polygons: poly.use_smooth = True
    if sub:
        s = o.modifiers.new("sub", "SUBSURF"); s.levels = s.render_levels = sub
    return o

def sph(loc, r, scale, m, sub=1, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object; o.scale = scale; return put(o, m, sub)

def box(loc, size, m, bevel=0.1, sub=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3
    return put(o, m, sub)

def flatten_bottom(o, z0, k=0.25):
    for v in o.data.vertices:
        z = (o.matrix_world @ v.co).z
        if z < z0:
            v.co.z = (z0 + (z - z0) * k - o.location.z) / o.scale.z

def shrink(o, target, off):
    s = o.modifiers.new("sw", "SHRINKWRAP"); s.target = target; s.wrap_method = "NEAREST_SURFACEPOINT"; s.offset = off

def poly(name, pts, m, target, off):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); vs = [bm.verts.new(p) for p in pts]; bm.faces.new(vs); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    s = o.modifiers.new("sub", "SUBSURF"); s.levels = s.render_levels = 3; s.subdivision_type = "SIMPLE"
    shrink(o, target, off); return o

CRUMB = mat("Crumb", (0.98, 0.86, 0.62), 0.8)
FLOUR = mat("Flour", (1, 0.98, 0.94), 0.9)
CREAM = mat("Cream", (1, 0.98, 0.93), 0.35, coat=0.3, sss=0.2)
CHERRY = mat("Cherry", (0.75, 0.02, 0.06), 0.1, coat=1)
CHOC = mat("Choc", (0.16, 0.06, 0.02), 0.2, coat=0.9, bump=0.05, scale=4)
rnd = random.Random(2)

def build_paine():
    o = sph((0, 0, 0.5), 1, (1.45, 0.78, 0.62), ramp_mat("Paine", (0.85, 0.45, 0.12), (0.36, 0.14, 0.03), 0.1, 1.0, coat=0.25), 2, 48)
    bpy.ops.object.transform_apply(scale=True); flatten_bottom(o, 0.12)
    for i, x in enumerate((-0.75, 0, 0.75)):
        c = Vector((x, -0.12, 1.15))
        pts = [(c.x + 0.3 * math.cos(u) * math.cos(0.5) - 0.07 * math.sin(u) * math.sin(0.5), c.y + 0.3 * math.cos(u) * math.sin(0.5) + 0.07 * math.sin(u) * math.cos(0.5), c.z) for u in [math.tau * k / 32 for k in range(32)]]
        poly(f"cut{i}", pts, CRUMB, o, 0.01)
    for i in range(50):
        x, y = rnd.uniform(-1.1, 1.1), rnd.uniform(-0.5, 0.5)
        if (x / 1.3) ** 2 + (y / 0.7) ** 2 < 1: sph((x, y, 0.5 + 0.62 * math.sqrt(max(0, 1 - (x / 1.45) ** 2 - (y / 0.78) ** 2)) + 0.01), 0.025, (1, 1, 0.4), FLOUR, 0, 8)

def build_cozonac():
    b = box((0, 0, 0.55), (2.2, 1.0, 1.0), ramp_mat("Coz", (0.6, 0.27, 0.06), (0.3, 0.1, 0.02), 0.3, 1.1, 0.25, 0.8, 0.15), 0.25)
    top = sph((0, 0, 1.02), 1, (1.12, 0.52, 0.3), ramp_mat("CozTop", (0.45, 0.18, 0.04), (0.25, 0.08, 0.02), 0.9, 1.3, 0.25, 0.9, 0.2), 2)
    for i in range(30):
        sph((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.35, 0.35), 1.28 + rnd.uniform(0, 0.03)), 0.03, (1, 1, 0.5), mat("Sugar", (1, 1, 1), 0.3), 0, 8)
    # felia cu nucă, în față
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.48, depth=0.12, location=(0.65, -0.95, 0.5), rotation=(math.radians(90), 0, math.radians(12)))
    sl = put(bpy.context.object, stripes_mat("Swirl", (0.98, 0.86, 0.6), (0.33, 0.15, 0.05), 2.2, rings=True), 1)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.48, minor_radius=0.07, location=(0.65, -0.95, 0.5), rotation=(math.radians(90), 0, math.radians(12)))
    put(bpy.context.object, ramp_mat("Rim", (0.5, 0.22, 0.05), (0.35, 0.14, 0.03), 0, 1), 1)

def build_amandina():
    box((0, 0, 0.55), (1.3, 0.9, 1.05), stripes_mat("Layers", (0.2, 0.07, 0.02), (0.95, 0.8, 0.55), 2.6, "Z"), 0.08)
    box((0, 0, 1.09), (1.34, 0.94, 0.14), CHOC, 0.06)
    for i, (x, y, r) in enumerate(((0, 0, 0.22), (0, 0, 0.17), (0, 0, 0.11))):
        sph((x, y, 1.25 + i * 0.12), r, (1, 1, 0.75), CREAM, 2)
    sph((0, 0, 1.68), 0.11, (1, 1, 1), CHERRY, 1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.015, depth=0.3, location=(0.05, 0, 1.86), rotation=(0, 0.4, 0))
    put(bpy.context.object, mat("Stem", (0.2, 0.35, 0.1), 0.5), 0)

def build_ecler():
    o = sph((0, 0, 0.35), 1, (1.6, 0.44, 0.4), ramp_mat("Ecl", (0.88, 0.5, 0.15), (0.62, 0.3, 0.07), 0.05, 0.7, 0.5, 0.3, 0.4), 2, 48)
    g = sph((0, 0, 0.66), 1, (1.5, 0.4, 0.15), CHOC, 2, 48)
    for i in range(5):
        sph((-0.9 + i * 0.45, -0.05, 0.8), 0.07, (1, 1, 0.6), CREAM, 1)

def build_savarina():
    bpy.ops.mesh.primitive_torus_add(major_radius=0.75, minor_radius=0.38, location=(0, 0, 0.38))
    t = put(bpy.context.object, ramp_mat("Sav", (0.8, 0.4, 0.08), (0.5, 0.2, 0.03), 0, 0.8, 0.25, 1.0, 0.25), 2); t.scale = (1, 1, 0.9)
    for i, (r, z) in enumerate(((0.62, 0.55), (0.5, 0.82), (0.36, 1.05), (0.22, 1.24))):
        sph((0, 0, z), r, (1, 1, 0.7), CREAM, 2)
    sph((0, 0, 1.42), 0.14, (1, 1, 1), CHERRY, 1)

def build_cartof():
    o = sph((0, 0, 0.45), 1, (1.0, 0.75, 0.55), mat("Cartof", (0.48, 0.28, 0.1), 0.7, bump=0.5, scale=8), 3, 32)
    d = o.modifiers.new("disp", "DISPLACE"); tx = bpy.data.textures.new("n", "CLOUDS"); tx.noise_scale = 0.6; d.texture = tx; d.strength = 0.15
    for i in range(7):
        a = rnd.uniform(0, math.tau); z = rnd.uniform(0.2, 0.75)
        sph((math.cos(a) * 0.95, math.sin(a) * 0.7, z), 0.04, (1, 1, 0.6), mat("Eye", (0.45, 0.3, 0.12), 0.8), 0, 8)

def lights():
    for name, loc, e, col, size in (("Key", (-3.2, -4.2, 4.6), 700, (1, 0.9, 0.78), 3), ("Fill", (4.2, -3.6, 1.8), 180, (0.75, 0.85, 1), 4),
                                     ("RimGold", (2.8, 3.2, 3.8), 1300, (1, 0.78, 0.45), 2), ("RimCool", (-3, 3, 2.8), 700, (0.6, 0.75, 1), 2), ("Top", (0, -0.5, 6), 250, (1, 0.95, 0.9), 2.5)):
        d = bpy.data.lights.new(name, "AREA"); d.energy = e; d.color = col; d.size = size
        o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((0, 0, 0.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

for name, fn in (("paine", build_paine), ("cozonac", build_cozonac), ("amandina", build_amandina), ("ecler", build_ecler), ("savarina", build_savarina), ("cartof", build_cartof)):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    lights(); fn()
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2; ext = max(hi.x - lo.x, hi.z - lo.z + 0.5 * (hi.y - lo.y))
    cd = bpy.data.cameras.new("C"); cd.type = "ORTHO"; cd.ortho_scale = ext * 1.18
    cam = bpy.data.objects.new("C", cd); bpy.context.collection.objects.link(cam); sc.camera = cam
    cam.location = c + Vector((0, -8, 4.2)); cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, f"{name}.png")
    bpy.ops.render.render(write_still=True)
