"""Urâta 3D – marioneta-pâine veselă (Blender, EEVEE), randată pe fundal transparent pentru montajul Remotion.

  Blender -b --factory-startup --python blender/urata3d.py -- still <out_dir>
  Blender -b --factory-startup --python blender/urata3d.py -- anim <frames.json> <out_dir> <start> <end>

frames.json = starea marionetei pe fiecare cadru (exportată din video/src/timeline.ts, aceeași logică ca în clip).
"""
import json, math, os, sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["still", "/tmp/urata"]
MODE = argv[0]
RES = (900, 820)

# ---------------- scenă curată ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = RES
sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Punchy"
except Exception:
    pass
for k, v in (("taa_render_samples", 32), ("use_shadows", True), ("use_raytracing", True), ("use_gtao", True)):
    if hasattr(sc.eevee, k):
        setattr(sc.eevee, k, v)
world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.32, 0.34, 0.42, 1); bg.inputs["Strength"].default_value = 0.35

# ---------------- materiale ----------------
def mat(name, color, rough=0.5, coat=0.0, sss=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    if coat: p.inputs["Coat Weight"].default_value = coat
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.6, 0.3, 0.15)
    if emit:
        p.inputs["Emission Color"].default_value = (*color, 1); p.inputs["Emission Strength"].default_value = emit
    return m

def crust_mat():
    m = bpy.data.materials.new("Crust"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB")
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.5; mr.inputs["From Max"].default_value = 2.1
    L.new(sep.outputs["Z"], mr.inputs["Value"]); L.new(mr.outputs["Result"], ramp.inputs["Fac"])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.88, 0.48, 0.13, 1)
    e[1].position, e[1].color = 1.0, (0.30, 0.12, 0.03, 1)
    mid = e.new(0.5); mid.color = (0.62, 0.28, 0.06, 1)
    # pete de coacere
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 6; noise.inputs["Detail"].default_value = 6
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 0.35
    L.new(ramp.outputs["Color"], mix.inputs[6]); L.new(noise.outputs["Color"], mix.inputs[7])
    L.new(mix.outputs[2], p.inputs["Base Color"])
    # relief de crustă
    vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 14
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 30; n2.inputs["Detail"].default_value = 8
    add = N.new("ShaderNodeMath"); add.operation = "ADD"
    L.new(vor.outputs["Distance"], add.inputs[0]); L.new(n2.outputs["Fac"], add.inputs[1])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.05
    L.new(add.outputs[0], bump.inputs["Height"]); L.new(bump.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.48
    p.inputs["Coat Weight"].default_value = 0.45; p.inputs["Coat Roughness"].default_value = 0.25
    p.inputs["Subsurface Weight"].default_value = 0.08
    return m

M = {
    "crust": crust_mat(),
    "crumb": mat("Crumb", (0.98, 0.86, 0.62), 0.8),
    "flour": mat("Flour", (1, 0.98, 0.94), 0.9),
    "eye": mat("EyeWhite", (1, 1, 1), 0.12, coat=0.6),
    "iris": mat("Iris", (0.22, 0.12, 0.05), 0.2, coat=0.8),
    "pupil": mat("Pupil", (0.01, 0.01, 0.01), 0.1, coat=1),
    "hl": mat("Highlight", (1, 1, 1), 0.1, emit=4),
    "brow": mat("Brow", (0.18, 0.08, 0.03), 0.5),
    "mouth": mat("Mouth", (0.28, 0.03, 0.05), 0.4),
    "tongue": mat("Tongue", (0.95, 0.38, 0.42), 0.35, coat=0.4),
    "teeth": mat("Teeth", (1, 1, 0.97), 0.25, coat=0.5),
    "cheek": mat("Cheek", (1.0, 0.42, 0.38), 0.6),
    "glove": mat("Glove", (0.97, 0.97, 0.97), 0.45, coat=0.3),
    "arm": mat("Arm", (0.72, 0.36, 0.10), 0.45, sss=0.05),
    "shoe": mat("Shoe", (0.86, 0.06, 0.08), 0.3, coat=0.6),
    "sole": mat("Sole", (0.98, 0.98, 0.98), 0.6),
    "hat": mat("Hat", (1, 1, 1), 0.7, sss=0.1),
    "band": mat("HatBand", (0.86, 0.06, 0.08), 0.45),
}

def assign(o, m):
    o.data.materials.clear(); o.data.materials.append(m)

def smooth(o, lvl=2):
    for poly in o.data.polygons: poly.use_smooth = True
    if lvl:
        mod = o.modifiers.new("sub", "SUBSURF"); mod.levels = lvl; mod.render_levels = lvl

def sphere(name, loc, r, scale=(1, 1, 1), m=None, parent=None, seg=32, sub=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    if m: assign(o, m)
    smooth(o, sub)
    if parent: setp(o, parent)
    return o

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc
    if parent: setp(o, parent)
    return o

def setp(o, parent):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted(); o.matrix_world = mw

def shrink(o, target, off):
    s = o.modifiers.new("sw", "SHRINKWRAP"); s.target = target; s.wrap_method = "NEAREST_SURFACEPOINT"; s.offset = off
    s.wrap_mode = "OUTSIDE_SURFACE"

# ---------------- personajul ----------------
ROOT = empty("Root", (0, 0, 0))
RIG = empty("Rig", (0, 0, 0), ROOT)  # tot personajul (pentru squash/tilt)
CZ, SX, SY, SZ = 1.22, 1.12, 0.85, 0.92

bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(0, 0, 0))
body = bpy.context.object; body.name = "Body"
for v in body.data.vertices:
    x, y, z = v.co
    z = z * SZ + CZ
    if z < 0.55: z = 0.55 + (z - 0.55) * 0.25  # baza turtită, ca o pâine pe vatră
    # puțin mai lată la bază, „urâtă” și boțită
    k = 1 + 0.08 * max(0, (1.3 - z))
    wob = 1 + 0.025 * math.sin(x * 7 + z * 5) * math.cos(y * 6)
    v.co = (x * SX * k * wob, y * SY * k * wob, z)
assign(body, M["crust"]); smooth(body, 2); setp(body, RIG)

def surf(x, z, out=0.0):
    """punct pe fața din față (−Y) a corpului, la x,z"""
    zz = (z - CZ) / SZ
    k = 1 + 0.08 * max(0, (1.3 - z))
    rr = max(0.0, 1 - zz * zz - (x / (SX * k)) ** 2)
    return Vector((x, -SY * k * math.sqrt(rr) - out, z))

def top(x, y):
    zz = math.sqrt(max(0.0, 1 - x * x - (y / SY) ** 2))
    return Vector((x, y, CZ + SZ * zz))

# crestăturile de sus, cu miez
# făină
import random
rnd = random.Random(4)
for i in range(70):
    a = rnd.random() * math.tau; r = math.sqrt(rnd.random()) * 0.85
    p = top(r * math.cos(a), r * math.sin(a) * SY)
    sphere(f"Fl{i}", p, 0.018 + rnd.random() * 0.02, (1, 1, 0.45), M["flour"], RIG, seg=8, sub=0)

# ochi (empty pe fiecare ochi: clipit = scale Z; privire = mută irisul)
EYES, IRIS = [], []
for side in (-1, 1):
    ex, ez = 0.34 * side, 1.43
    p = surf(ex, ez, -0.06)
    E = empty(f"Eye{side}", p, RIG); EYES.append(E)
    w = sphere(f"EyeW{side}", p, 0.25, (1, 0.62, 1.18), M["eye"], E)
    I = empty(f"IrisE{side}", p + Vector((0, -0.14, 0)), E); IRIS.append(I)
    sphere(f"Iris{side}", p + Vector((0, -0.135, -0.02)), 0.15, (1, 0.35, 1.08), M["iris"], I)
    sphere(f"Pup{side}", p + Vector((0, -0.175, -0.02)), 0.09, (1, 0.3, 1.08), M["pupil"], I)
    sphere(f"Hl{side}", p + Vector((0.05, -0.205, 0.06)), 0.04, (1, 0.5, 1), M["hl"], I, seg=12)
    sphere(f"Hl2{side}", p + Vector((-0.05, -0.2, -0.08)), 0.018, (1, 0.5, 1), M["hl"], I, seg=8)

# sprâncene
BROWS = []
for side in (-1, 1):
    p = surf(0.34 * side, 1.78, 0.02)
    B = empty(f"BrowE{side}", p, RIG); BROWS.append(B)
    cu = bpy.data.curves.new(f"Brow{side}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.045; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
    for j, (dx, dz) in enumerate(((-0.17, -0.03), (0, 0.04), (0.17, -0.02))):
        bp = sp.bezier_points[j]; bp.co = (p.x + dx * side, p.y, p.z + dz); bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(f"Brow{side}", cu); sc.collection.objects.link(o); assign(o, M["brow"]); setp(o, B)

# gura: zâmbet deschis (D), limbă, dinți – lipite pe corp cu shrinkwrap
def disc(name, verts_fn, m, off, parent):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts_fn()]
    bm.faces.new(vs); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); assign(o, m)
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 3; sub.subdivision_type = "SIMPLE"
    shrink(o, body, off); setp(o, parent)
    return o

MOUTH = empty("MouthE", surf(0, 1.08, 0.02), RIG)
mc = surf(0, 1.08, 0.02)
def dshape(w, h, z0=0.0, n=28):
    pts = [(mc.x - w + 2 * w * i / 8, mc.y, mc.z + z0 + 0.03 * math.sin(math.pi * i / 8)) for i in range(9)]
    pts += [(mc.x + w * math.cos(math.pi * i / n), mc.y, mc.z + z0 - h * math.sin(math.pi * i / n)) for i in range(1, n)]
    return pts
disc("Mouth", lambda: dshape(0.30, 0.30), M["mouth"], 0.012, MOUTH)
disc("Tongue", lambda: [(mc.x + 0.16 * math.cos(math.tau * i / 24), mc.y, mc.z - 0.2 + 0.08 * math.sin(math.tau * i / 24)) for i in range(24)], M["tongue"], 0.02, MOUTH)
disc("Teeth", lambda: [(mc.x - 0.24, mc.y, mc.z + 0.02), (mc.x + 0.24, mc.y, mc.z + 0.02), (mc.x + 0.21, mc.y, mc.z - 0.05), (mc.x - 0.21, mc.y, mc.z - 0.05)], M["teeth"], 0.025, MOUTH)
for side in (-1, 1):
    c = surf(0.62 * side, 1.12, 0.0)
    disc(f"Cheek{side}", lambda c=c: [(c.x + 0.13 * math.cos(math.tau * i / 20), c.y, c.z + 0.07 * math.sin(math.tau * i / 20)) for i in range(20)], M["cheek"], 0.012, RIG)

# crestăturile de pe creștet: „lentile” de miez lipite pe crustă
for i, (x, y, ang) in enumerate(((-0.48, -0.3, 0.5), (0.0, -0.38, 0.35), (0.48, -0.3, 0.2))):
    c0 = top(x, y)
    def lens(c0=c0, ang=ang):
        pts = []
        for k in range(32):
            u = math.tau * k / 32
            lx, ly = 0.24 * math.cos(u), 0.06 * math.sin(u) * (1 + 0.3 * math.cos(u))
            pts.append((c0.x + lx * math.cos(ang) - ly * math.sin(ang), c0.y + lx * math.sin(ang) + ly * math.cos(ang), c0.z + 0.05))
        return pts
    disc(f"Cut{i}", lens, M["crumb"], 0.008, RIG)
# boneta de brutar, ușor înclinată
HAT = empty("Hat", top(0.1, 0.2) + Vector((0, 0, -0.1)), RIG)
HAT.rotation_euler = (math.radians(8), math.radians(14), 0); HAT.scale = (0.85, 0.85, 0.85)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.42, depth=0.28, location=HAT.location + Vector((0, 0, 0.14)))
band = bpy.context.object; assign(band, M["hat"]); smooth(band, 1); setp(band, HAT)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.43, depth=0.07, location=HAT.location + Vector((0, 0, 0.05)))
rb = bpy.context.object; assign(rb, M["band"]); smooth(rb, 1); setp(rb, HAT)
for i, (dx, dy, dz, r) in enumerate(((0, 0, 0.5, 0.36), (-0.25, 0.05, 0.42, 0.26), (0.25, -0.02, 0.44, 0.27), (0.05, 0.2, 0.45, 0.27), (0, -0.2, 0.43, 0.26), (0, 0, 0.68, 0.24))):
    sphere(f"Puff{i}", HAT.location + Vector((dx, dy, dz)), r, (1, 1, 0.9), M["hat"], HAT)

# picioare + adidași roșii
for side in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.085, depth=0.45, location=(0.36 * side, 0, 0.3))
    lg = bpy.context.object; assign(lg, M["arm"]); smooth(lg, 1); setp(lg, RIG)
    sphere(f"Shoe{side}", (0.38 * side, -0.1, 0.1), 0.2, (0.95, 1.4, 0.6), M["shoe"], RIG)
    sphere(f"Sole{side}", (0.38 * side, -0.1, 0.035), 0.21, (0.97, 1.42, 0.22), M["sole"], RIG)

# brațe: curbe bezier (umăr – cot – mână) + mănuși
ARMS, HANDS = [], []
for side in (-1, 1):
    cu = bpy.data.curves.new(f"Arm{side}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.095; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
    for bp in sp.bezier_points: bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(f"Arm{side}", cu); sc.collection.objects.link(o); assign(o, M["arm"]); o.parent = RIG
    ARMS.append(sp)
    H = empty(f"Hand{side}", (0, 0, 0), RIG)
    sphere(f"Glove{side}", (0, 0, 0), 0.17, (1, 0.8, 1.05), M["glove"], H)
    sphere(f"Thumb{side}", (0.1 * side * -1, -0.08, 0.1), 0.07, (1, 1, 1.3), M["glove"], H)
    sphere(f"Cuff{side}", (0, 0, -0.0), 0.12, (1.25, 1.25, 0.5), M["glove"], H)
    HANDS.append(H)

SHOULDER = [Vector((-0.93, -0.05, 0.98)), Vector((0.93, -0.05, 0.98))]
# mâinile pe poze (x spre dreapta ecranului, z în sus, y spre cameră negativ)
POSE = {
    "idle": [(-1.12, -0.15, 0.62), (1.12, -0.15, 0.62)],
    "shrug": [(-1.45, -0.35, 1.3), (1.45, -0.35, 1.3)],
    "point": [(-1.12, -0.15, 0.62), (1.95, -0.45, 1.25)],
    "wave": [(-1.12, -0.15, 0.62), (1.35, -0.3, 2.15)],
    "up": [(-1.3, -0.3, 2.3), (1.3, -0.3, 2.3)],
    "think": [(-1.12, -0.15, 0.62), (0.32, -1.0, 0.95)],
}
ELB = {
    "idle": [(-1.2, -0.05, 0.85), (1.2, -0.05, 0.85)],
    "shrug": [(-1.4, -0.1, 0.7), (1.4, -0.1, 0.7)],
    "point": [(-1.2, -0.05, 0.85), (1.45, -0.25, 1.05)],
    "wave": [(-1.2, -0.05, 0.85), (1.55, -0.1, 1.35)],
    "up": [(-1.45, -0.1, 1.55), (1.45, -0.1, 1.55)],
    "think": [(-1.2, -0.05, 0.85), (0.95, -0.85, 0.55)],
}

def lerp3(a, b, p): return Vector(a).lerp(Vector(b), p)

def apply_state(s, t):
    fr, to, p = s["from"], s["to"], s["p"]
    for i in range(2):
        hd = lerp3(POSE[fr][i], POSE[to][i], p)
        el = lerp3(ELB[fr][i], ELB[to][i], p)
        if to == "wave" and i == 1:
            hd = hd + Vector((math.sin(s["wave"]) * 0.22 * p, 0, math.cos(s["wave"]) * 0.05 * p))
        pts = ARMS[i].bezier_points
        pts[0].co, pts[1].co, pts[2].co = SHOULDER[i], el, hd
        HANDS[i].location = hd
        HANDS[i].rotation_euler = (0, 0, 0)
    # ochi
    bl = s["blink"]
    for E in EYES: E.scale = (1, 1, max(0.08, 1 - 0.92 * bl))
    lx, ly = s["look"]
    for I in IRIS: I.location = I.location  # bază
    for k, I in enumerate(IRIS):
        I.matrix_parent_inverse.identity()
        base = EYES[k].location
        I.location = Vector((lx * 0.08, -0.14, -ly * 0.07))
    # sprâncene: sus la mirare, încruntare = rotire spre interior
    b = s["brow"]
    for k, B in enumerate(BROWS):
        side = -1 if k == 0 else 1
        B.location.z = BROW_Z[k] + max(0, b) * 0.12 + min(0, b) * 0.05
        B.rotation_euler = (0, -side * min(0, b) * 0.35 * -1, 0)
    # gura: deschisă după voce, mereu un zâmbet
    m = s["mouth"]
    MOUTH.scale = (1 + 0.08 * m, 1, 0.42 + 0.75 * m)
    # corpul: respirație, mică înclinare la poze
    RIG.rotation_euler = (0, math.radians({"shrug": -4, "point": 5, "think": -6, "up": 0}.get(to, 0) * p), 0)
    breathe = 1 + 0.012 * math.sin(t * 2.6)
    RIG.scale = (1 / breathe ** 0.5, 1 / breathe ** 0.5, breathe)

# empties-urile ochilor/sprâncenelor au părinte RIG: le reținem pozițiile de bază
for I in IRIS:
    pass
BROW_Z = [B.location.z for B in BROWS]
# irisul: îl facem local în ochi (părinte direct, fără inverse) ca să-l putem muta simplu
for k, I in enumerate(IRIS):
    mw = I.matrix_world.copy()
    I.parent = EYES[k]; I.matrix_parent_inverse.identity()
    I.location = Vector((0, -0.14, 0))
    for ch in I.children:
        cw = ch.matrix_world.copy()

# ---------------- lumini și cameră ----------------
def area(name, loc, energy, color, size, target=(0, 0, 1.3)):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    dirv = Vector(target) - Vector(loc); o.rotation_euler = dirv.to_track_quat("-Z", "Y").to_euler()
    return o
area("Key", (-3.2, -4.2, 4.6), 700, (1.0, 0.9, 0.78), 3.0)
area("Fill", (4.2, -3.6, 1.8), 180, (0.75, 0.85, 1.0), 4.0)
area("RimGold", (2.8, 3.2, 3.8), 1300, (1.0, 0.78, 0.45), 2.0)
area("RimCool", (-3.0, 3.0, 2.8), 700, (0.6, 0.75, 1.0), 2.0)
area("Top", (0, -0.5, 6), 250, (1, 0.95, 0.9), 2.5)

cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 72
cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -9.6, 1.9)
cam.rotation_euler = (Vector((0.12, 0, 1.4)) - cam.location).to_track_quat("-Z", "Y").to_euler()

def foot_px():
    co = world_to_camera_view(sc, cam, Vector((0, 0, 0)))
    return {"x": co.x * RES[0], "y": (1 - co.y) * RES[1], "w": RES[0], "h": RES[1]}

def render(path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

if MODE == "still":
    out = argv[1]; os.makedirs(out, exist_ok=True)
    base = {"from": "idle", "to": "idle", "p": 1, "mouth": 0.0, "blink": 0, "brow": 0, "look": [0, 0], "wave": 0}
    tests = [("idle", 0.0, 0, [0, 0]), ("up", 0.8, 1, [0, -0.3]), ("shrug", 0.5, 1, [0.3, 0]), ("point", 0.6, 0, [0.9, -0.1]), ("think", 0.1, -0.7, [0.5, -0.7]), ("wave", 0.9, 0.8, [0, 0])]
    for i, (pose, m, b, lk) in enumerate(tests):
        s = dict(base, to=pose, **{"from": pose}, mouth=m, brow=b, look=lk, wave=1.0)
        apply_state(s, 0.3)
        render(os.path.join(out, f"pose_{i}_{pose}.png"))
    json.dump(foot_px(), open(os.path.join(out, "foot.json"), "w"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "urata3d.blend"))
elif MODE == "anim":
    frames = json.load(open(argv[1])); out = argv[2]; a, b = int(argv[3]), int(argv[4])
    os.makedirs(out, exist_ok=True)
    json.dump(foot_px(), open(os.path.join(out, "foot.json"), "w"))
    for f in range(a, min(b, len(frames))):
        p = os.path.join(out, f"{f:04d}.png")
        if os.path.exists(p): continue
        apply_state(frames[f], f / 30)
        render(p)
