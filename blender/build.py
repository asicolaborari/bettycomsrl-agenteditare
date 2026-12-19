"""
Betty-Com TikTok - construiește toată animația într-un .blend.
  Blender -b --factory-startup --python blender/build.py
Fiecare capitol e un decor separat (la X diferit), cu camera lui; markerii schimbă camerele.
Timpii vin din audio/words_tight.json (vocea ElevenLabs strânsă).
"""
import bpy, json, math, os, random
from mathutils import Vector
from bpy_extras import anim_utils

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
END_T = 42.6
random.seed(7)
FONT_B = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
FONT_R = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
ENV = json.load(open(os.path.join(ROOT, "audio/env.json")))


def F(t):
    return int(round(t * FPS)) + 1


# ---------------------------------------------------------------- scena
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, F(END_T)
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Punchy"
except Exception:
    pass
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
for k, v in (("taa_render_samples", 48), ("use_shadows", True), ("motion_blur_steps", 2),
             ("use_raytracing", True), ("use_gtao", True)):
    try:
        setattr(sc.eevee, k, v)
    except Exception:
        pass
world = bpy.data.worlds.new("W")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.75, 0.82, 0.95, 1)
bg.inputs[1].default_value = 0.18
FONT_U = "/System/Library/Fonts/Supplemental/Verdana Bold.ttf"

# ---------------------------------------------------------------- materiale
MATS = {}


def mat(name, color, rough=0.6, emit=0.0, metal=0.0, ecol=None):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*(ecol or color), 1)
        p.inputs["Emission Strength"].default_value = emit
    MATS[name] = m
    return m


def bread_mat(name, dark=(0.28, 0.12, 0.04), light=(0.78, 0.45, 0.16), flour=0.0, scale=6.0):
    """Coajă cu variație de culoare, bump și făină presărată."""
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    N = nt.nodes
    p = N["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.72
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 8
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*dark, 1); ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].color = (*light, 1); ramp.color_ramp.elements[1].position = 0.68
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    col = ramp.outputs["Color"]
    if flour > 0:
        n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 40
        r2 = N.new("ShaderNodeValToRGB")
        r2.color_ramp.elements[0].position = 1 - flour
        r2.color_ramp.elements[1].position = 1 - flour + 0.08
        nt.links.new(n2.outputs["Fac"], r2.inputs["Fac"])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs["B"].default_value = (0.95, 0.92, 0.86, 1)
        nt.links.new(r2.outputs["Color"], mix.inputs["Factor"])
        nt.links.new(col, mix.inputs["A"])
        col = mix.outputs["Result"]
    nt.links.new(col, p.inputs["Base Color"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    n3 = N.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = 22
    nt.links.new(n3.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    MATS[name] = m
    return m


def img_mat(name, path):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.8
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


# ---------------------------------------------------------------- geometrie
def _finish(o, name, m, smooth=True, sub=0):
    o.name = name
    if m:
        o.data.materials.append(m)
    if smooth and o.type == "MESH":
        for pg in o.data.polygons:
            pg.use_smooth = True
    if sub:
        md = o.modifiers.new("sub", "SUBSURF"); md.levels = sub; md.render_levels = sub
    return o


def box(name, loc, size, m, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    _finish(o, name, m, smooth=False)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3
        for pg in o.data.polygons:
            pg.use_smooth = True
        try:
            o.data.set_sharp_from_angle(angle=math.radians(40))
        except Exception:
            pass
    return o


def sph(name, loc, scale, m, seg=32, sub=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.object
    o.scale = scale
    return _finish(o, name, m, sub=sub)


def cyl(name, loc, r, depth, m, rot=(0, 0, 0), verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    return _finish(o, name, m)


def cone(name, loc, r1, r2, depth, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    return _finish(bpy.context.object, name, m)


def torus(name, loc, R, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot,
                                     major_segments=48, minor_segments=16)
    return _finish(bpy.context.object, name, m)


def plane(name, loc, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = (size[0], size[1], 1)
    return _finish(o, name, m, smooth=False)


def text(name, body, loc, size, m, font=FONT_B, extrude=0.06, rot=(math.radians(90), 0, 0), align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = extrude * 0.25
    cu.align_x = align
    cu.align_y = "CENTER"
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(m)
    return o


def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return o


def light(name, kind, loc, power, color=(1, 0.85, 0.7), size=2.0, rot=(0, 0, 0)):
    d = bpy.data.lights.new(name, kind)
    d.energy = power
    d.color = color
    if kind == "AREA":
        d.size = size
    if kind in ("POINT", "SPOT"):
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    return o


def aim(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------- animație
def key(o, path, t, val, idx=None):
    """Cheie la timpul t (secunde). Bezier auto-clamped = ease in/out."""
    target = o
    if path in ("energy",):
        target = o.data
    setattr(target, path, val) if idx is None else getattr(target, path).__setitem__(idx, val)
    target.keyframe_insert(path, frame=F(t) if isinstance(t, float) or isinstance(t, int) else t,
                           index=-1 if idx is None else idx)


def keyf(o, path, frame, val):
    setattr(o, path, val)
    o.keyframe_insert(path, frame=frame)


def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    try:
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        return list(cb.fcurves) if cb else []
    except Exception:
        return list(getattr(ad.action, "fcurves", []))


def noise_mod(idb, path, strength, scale=8.0, idx=None, phase=None):
    for fc in fcurves(idb):
        if fc.data_path == path and (idx is None or fc.array_index == idx):
            m = fc.modifiers.new("NOISE")
            m.strength = strength
            m.scale = scale
            m.phase = phase if phase is not None else random.uniform(0, 100)


def hide_until(o, t_in, t_out=None, dur=0.22, s=1.0):
    """Pop: scara 0 -> s pe dur secunde, ease in/out (fără bounce)."""
    sv = o.scale.copy() if s == 1.0 else Vector((s, s, s))
    keyf(o, "scale", F(t_in), (0.001, 0.001, 0.001))
    keyf(o, "scale", F(t_in + dur), sv)
    if t_out is not None:
        keyf(o, "scale", F(t_out - dur), sv)
        keyf(o, "scale", F(t_out), (0.001, 0.001, 0.001))
    o.scale = (0.001, 0.001, 0.001)


def mat_emit_key(m, t, strength):
    p = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    p.default_value = strength
    p.keyframe_insert("default_value", frame=F(t))


# ---------------------------------------------------------------- camere și tăieturi
SHOTS = []


def shot(name, t0, t1, cam_from, cam_to, tgt_from, tgt_to, lens=40, dof=None):
    c = bpy.data.cameras.new(name)
    c.lens = lens
    c.clip_start, c.clip_end = 0.05, 70
    co = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(co)
    tg = empty(name + "_tgt", tgt_from)
    con = co.constraints.new("TRACK_TO"); con.target = tg
    con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    keyf(co, "location", F(t0), cam_from); keyf(co, "location", F(t1), cam_to)
    keyf(tg, "location", F(t0), tgt_from); keyf(tg, "location", F(t1), tgt_to)
    # mișcare liniară de cameră (stil diorama), fără ease
    for o in (co, tg):
        for fc in fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    if dof:
        c.dof.use_dof = True
        c.dof.focus_object = tg
        c.dof.aperture_fstop = dof
    mk = sc.timeline_markers.new(name, frame=F(t0))
    mk.camera = co
    SHOTS.append((name, t0, t1))
    return co


# ---------------------------------------------------------------- marioneta „Urâta”
M_BREAD = bread_mat("bread_hero", flour=0.18)
M_CRUMB = mat("crumb", (0.93, 0.8, 0.55), 0.9)
M_WHITE = mat("eye_white", (0.97, 0.97, 0.95), 0.25)
M_BLACK = mat("pupil", (0.01, 0.01, 0.01), 0.15)
M_BROW = mat("brow", (0.12, 0.05, 0.02), 0.6)
M_MOUTH = mat("mouth", (0.09, 0.01, 0.01), 0.4)
M_TONGUE = mat("tongue", (0.85, 0.3, 0.3), 0.5)
M_CHEEK = mat("cheek", (0.95, 0.4, 0.3), 0.8)


def puppet(name, loc, rot_z=0.0, s=1.0):
    """Pâine rustică cu ochi, sprâncene, gură care vorbește, mâini și picioare."""
    root = empty(name)
    parts = {}
    body = sph(name + "_body", (0, 0, 0.36), (0.62, 0.42, 0.34), M_BREAD, seg=48, sub=1)
    body.parent = root
    # fundul turtit
    for v in body.data.vertices:
        if v.co.z < -0.45:
            v.co.z = -0.45 + (v.co.z + 0.45) * 0.25
    # tăieturile de pe coajă (miez deschis la culoare)
    for i, x in enumerate((-0.28, 0.0, 0.28)):
        sc_ = sph(f"{name}_score{i}", (x, 0.02, 0.66), (0.09, 0.32, 0.035), M_CRUMB, seg=24)
        sc_.rotation_euler = (0, math.radians(-12), math.radians(8))
        sc_.parent = root
    # ochi
    for side, x in (("L", -0.17), ("R", 0.17)):
        e = sph(f"{name}_eye{side}", (x, -0.36, 0.5), (0.105, 0.07, 0.12), M_WHITE)
        e.parent = root
        pu = sph(f"{name}_pupil{side}", (x, -0.425, 0.49), (0.05, 0.03, 0.06), M_BLACK)
        pu.parent = root
        hl = sph(f"{name}_hl{side}", (x + 0.02, -0.455, 0.515), (0.015, 0.01, 0.015),
                 mat("hl", (1, 1, 1), 0.1, emit=2.0))
        hl.parent = root
        br = box(f"{name}_brow{side}", (x, -0.39, 0.66), (0.15, 0.04, 0.035), M_BROW, bevel=0.015)
        br.parent = root
        ck = sph(f"{name}_cheek{side}", (x * 1.45, -0.35, 0.36), (0.06, 0.02, 0.035), M_CHEEK)
        ck.parent = root
        parts["brow" + side] = br
        parts["pupil" + side] = pu
    mouth = sph(name + "_mouth", (0, -0.385, 0.33), (0.12, 0.05, 0.06), M_MOUTH)
    mouth.parent = root
    tongue = sph(name + "_tongue", (0, -0.40, 0.315), (0.05, 0.02, 0.02), M_TONGUE)
    tongue.parent = mouth
    tongue.location = (0, -0.3, -0.35)
    tongue.scale = (0.55, 0.5, 0.4)
    parts["mouth"] = mouth
    # brațe (pivot la umăr)
    for side, sx in (("L", -1), ("R", 1)):
        piv = empty(f"{name}_arm{side}", (sx * 0.56, -0.05, 0.38))
        piv.parent = root
        arm = cyl(f"{name}_armc{side}", (sx * 0.12, 0, -0.1), 0.035, 0.28, M_BREAD,
                  rot=(0, math.radians(sx * 50), 0))
        arm.parent = piv
        hand = sph(f"{name}_hand{side}", (sx * 0.23, 0, -0.2), (0.07, 0.07, 0.07), M_BREAD)
        hand.parent = piv
        parts["arm" + side] = piv
        leg = cyl(f"{name}_leg{side}", (sx * 0.2, 0, 0.02), 0.045, 0.16, M_BREAD)
        leg.parent = root
        foot = sph(f"{name}_foot{side}", (sx * 0.2, -0.05, -0.05), (0.09, 0.12, 0.05), M_BROW)
        foot.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    root.scale = (s, s, s)
    parts["root"] = root
    return parts


def talk(p, t0, t1):
    """Gura urmează energia vocii între t0 și t1; sprâncenele joacă ușor."""
    m = p["mouth"]
    base = m.scale.copy()
    for f in range(F(t0), F(t1) + 1):
        i = min(f - 1, len(ENV) - 1)
        e = ENV[i]
        m.scale = (base.x * (1 + 0.2 * e), base.y, base.z * (0.3 + 1.5 * e))
        m.keyframe_insert("scale", frame=f)
    m.scale = base
    for side in ("L", "R"):
        b = p["brow" + side]
        z0 = b.location.z
        keyf(b, "location", F(t0), (b.location.x, b.location.y, z0))
        keyf(b, "location", F(t1), (b.location.x, b.location.y, z0))
        noise_mod(b, "location", 0.03, scale=14, idx=2, phase=3.0)


def idle(p, t0, t1, amp=0.025):
    """Respirație și legănat ușor."""
    r = p["root"]
    keyf(r, "rotation_euler", F(t0), r.rotation_euler.copy())
    keyf(r, "rotation_euler", F(t1), r.rotation_euler.copy())
    noise_mod(r, "rotation_euler", amp, scale=25, idx=1)
    noise_mod(r, "rotation_euler", amp, scale=30, idx=2)


def arm_pose(p, side, t, angle_deg, dur=0.25, hold=None):
    a = p["arm" + side]
    sx = -1 if side == "L" else 1
    keyf(a, "rotation_euler", F(t), (0, 0, 0))
    keyf(a, "rotation_euler", F(t + dur), (0, math.radians(-sx * angle_deg), 0))
    if hold:
        keyf(a, "rotation_euler", F(t + dur + hold), (0, math.radians(-sx * angle_deg), 0))
        keyf(a, "rotation_euler", F(t + dur * 2 + hold), (0, 0, 0))


def brow_raise(p, t, dz=0.06, hold=0.6):
    for side in ("L", "R"):
        b = p["brow" + side]
        x, y, z = b.location
        keyf(b, "location", F(t), (x, y, z))
        keyf(b, "location", F(t + 0.12), (x, y, z + dz))
        keyf(b, "location", F(t + 0.12 + hold), (x, y, z + dz))
        keyf(b, "location", F(t + 0.3 + hold), (x, y, z))


# ---------------------------------------------------------------- produse
M_LOAF = bread_mat("loaf", flour=0.1)
M_COZ = bread_mat("cozonac", dark=(0.22, 0.08, 0.02), light=(0.55, 0.25, 0.06), scale=4)
M_CHOC = mat("choc", (0.09, 0.03, 0.015), 0.25)
M_CHOC2 = mat("choc_glaze", (0.16, 0.06, 0.025), 0.12)
M_CREAM = mat("cream", (0.98, 0.94, 0.85), 0.4)
M_CHERRY = mat("cherry", (0.6, 0.02, 0.04), 0.1)
M_ECL = bread_mat("ecler", dark=(0.45, 0.22, 0.07), light=(0.85, 0.55, 0.22))
M_SAV = bread_mat("savarina", dark=(0.5, 0.25, 0.06), light=(0.9, 0.6, 0.2), scale=3)


def product(kind, loc, s=1.0, name=None):
    name = name or f"{kind}_{random.randint(0, 1_000_000)}"
    root = empty(name, loc)
    if kind == "paine":
        b = sph(name + "_b", (0, 0, 0.13 * s), (0.32 * s, 0.2 * s, 0.15 * s), M_LOAF, sub=1); b.parent = root
        for i, x in enumerate((-0.12, 0.0, 0.12)):
            c = sph(f"{name}_s{i}", (x * s, 0, 0.27 * s), (0.04 * s, 0.15 * s, 0.015 * s), M_CRUMB)
            c.parent = root
    elif kind == "cozonac":
        b = box(name + "_b", (0, 0, 0.12 * s), (0.5 * s, 0.24 * s, 0.22 * s), M_COZ, bevel=0.06 * s)
        b.parent = root
        d = sph(name + "_d", (0, 0, 0.24 * s), (0.25 * s, 0.12 * s, 0.07 * s), M_COZ); d.parent = root
    elif kind == "amandina":
        b = box(name + "_b", (0, 0, 0.09 * s), (0.22 * s, 0.22 * s, 0.18 * s), M_CHOC, bevel=0.012 * s)
        b.parent = root
        g = box(name + "_g", (0, 0, 0.185 * s), (0.225 * s, 0.225 * s, 0.03 * s), M_CHOC2, bevel=0.01 * s)
        g.parent = root
        c = sph(name + "_c", (0, 0, 0.22 * s), (0.04 * s, 0.04 * s, 0.03 * s), M_CREAM); c.parent = root
    elif kind == "ecler":
        b = cyl(name + "_b", (0, 0, 0.06 * s), 0.06 * s, 0.32 * s, M_ECL, rot=(0, math.radians(90), 0))
        b.parent = root
        for sx in (-1, 1):
            e = sph(f"{name}_e{sx}", (sx * 0.16 * s, 0, 0.06 * s), (0.06 * s, 0.06 * s, 0.06 * s), M_ECL)
            e.parent = root
        t = box(name + "_t", (0, 0, 0.115 * s), (0.34 * s, 0.07 * s, 0.02 * s), M_CHOC2, bevel=0.009 * s)
        t.parent = root
    elif kind == "savarina":
        b = torus(name + "_b", (0, 0, 0.07 * s), 0.12 * s, 0.07 * s, M_SAV); b.parent = root
        c = sph(name + "_c", (0, 0, 0.13 * s), (0.11 * s, 0.11 * s, 0.09 * s), M_CREAM); c.parent = root
        ch = sph(name + "_ch", (0, 0, 0.23 * s), (0.035 * s, 0.035 * s, 0.035 * s), M_CHERRY); ch.parent = root
    return root


# ---------------------------------------------------------------- recuzită comună
M_WOOD = mat("wood", (0.42, 0.22, 0.09), 0.7)
M_WOOD2 = mat("wood_dark", (0.22, 0.1, 0.04), 0.7)
M_BRICK = mat("brick", (0.55, 0.2, 0.1), 0.85)
M_BRICK2 = mat("brick_dark", (0.35, 0.12, 0.06), 0.9)
M_FIRE = mat("fire", (1, 0.3, 0.03), 0.5, emit=5, ecol=(1, 0.28, 0.02))
M_FIRE2 = mat("fire_core", (1, 0.6, 0.1), 0.5, emit=7, ecol=(1, 0.55, 0.08))


def sky(name, cx, top=(0.35, 0.6, 0.95), bottom=(0.95, 0.85, 0.7), y=14, w=60, h=30):
    """Fundal de cer cu gradient (emisiv, ca să nu depindă de lumini)."""
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*bottom, 1); ramp.color_ramp.elements[0].position = 0.06
    ramp.color_ramp.elements[1].color = (*top, 1); ramp.color_ramp.elements[1].position = 0.32
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    plane(name, (cx, y, h / 2 - 2), (w, h), m, rot=(math.radians(90), 0, 0))
M_FLOUR = mat("flour", (0.97, 0.95, 0.9), 0.9)
M_SACK = mat("sack", (0.78, 0.68, 0.5), 0.95)
M_TAG = mat("tag", (0.97, 0.93, 0.82), 0.6)
M_RED = mat("red_text", (0.75, 0.08, 0.06), 0.4)
M_GOLD = mat("gold", (1.0, 0.62, 0.08), 0.3, emit=4, ecol=(1, 0.5, 0.05))
M_Q = mat("qmark", (1.0, 0.55, 0.1), 0.3, emit=2.5, ecol=(1, 0.5, 0.05))
M_FLOOR = mat("floor", (0.55, 0.38, 0.24), 0.8)
M_WALL = mat("wall", (0.85, 0.72, 0.55), 0.9)
M_METAL = mat("metal", (0.7, 0.72, 0.75), 0.3, metal=0.9)
M_BELT = mat("belt", (0.06, 0.06, 0.07), 0.6)
M_DARK = mat("dark", (0.05, 0.05, 0.06), 0.7)
M_SPARK = mat("spark", (1, 0.9, 0.5), 0.2, emit=12, ecol=(1, 0.85, 0.4))


def flour_dust(cx, cy, cz, n=40, spread=(2.5, 1.5, 1.5), t0=0, t1=END_T):
    for i in range(n):
        p = sph(f"dust_{cx}_{i}", (cx + random.uniform(-spread[0], spread[0]), cy + random.uniform(-spread[1], spread[1]),
                                   cz + random.uniform(0, spread[2])),
                (0.012, 0.012, 0.012), mat("dust", (1, 0.97, 0.9), 0.5, emit=0.6), seg=8)
        keyf(p, "location", F(t0), p.location.copy()); keyf(p, "location", F(t1), p.location.copy())
        noise_mod(p, "location", 0.25, scale=60)


def qmark(name, loc, t_in, size=0.9, t_out=None):
    q = text(name, "?", loc, size, M_Q, extrude=0.12)
    hide_until(q, t_in, t_out, dur=0.2)
    keyf(q, "rotation_euler", F(t_in), (math.radians(90), 0, math.radians(-12)))
    keyf(q, "rotation_euler", F(t_in + 1.5), (math.radians(90), 0, math.radians(12)))
    return q


def sparkle(loc, t, s=0.08):
    st = bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=loc)
    o = bpy.context.object
    o.name = f"spark_{loc[0]:.1f}_{t:.2f}"
    o.data.materials.append(M_SPARK)
    o.scale = (s, s, s * 2.2)
    keyf(o, "scale", F(t), (0.001, 0.001, 0.001))
    keyf(o, "scale", F(t + 0.15), (s, s, s * 2.2))
    keyf(o, "scale", F(t + 0.45), (0.001, 0.001, 0.001))
    keyf(o, "rotation_euler", F(t), (0, 0, 0)); keyf(o, "rotation_euler", F(t + 0.45), (0, math.radians(90), 0))
    return o


def room(cx, wall_col=M_WALL, floor_col=M_FLOOR, depth=8, w=14):
    plane(f"floor_{cx}", (cx, 0, 0), (w, depth * 2), floor_col)
    plane(f"wall_{cx}", (cx, depth * 0.55, 4), (w, 8), wall_col, rot=(math.radians(90), 0, 0))


# ================================================================ A. CUPTORUL (0 - 6.5 s)
AX = 0
room(AX)
# cuptor de cărămidă
box("oven_base", (AX, 1.6, 0.6), (3.2, 2.2, 1.2), M_BRICK, bevel=0.05)
sph("oven_dome", (AX, 1.6, 1.2), (1.6, 1.1, 1.2), M_BRICK, seg=48)
for i in range(14):
    a = math.radians(-90 + i * 180 / 13)
    box(f"brick_{i}", (AX + 0.62 * math.sin(a), 0.48, 1.2 + 0.62 * math.cos(a) * 0.9),
        (0.16, 0.12, 0.1), M_BRICK2, rot=(0, -a, 0), bevel=0.01)
sph("oven_mouth", (AX, 0.55, 1.2), (0.55, 0.12, 0.48), M_DARK)
for i in range(6):
    f_ = cone(f"flame_{i}", (AX - 0.3 + i * 0.12, 0.9, 1.0), 0.09, 0, 0.35 + random.uniform(0, 0.2),
              M_FIRE if i % 2 else M_FIRE2)
    keyf(f_, "scale", 1, (1, 1, 1)); keyf(f_, "scale", F(END_T), (1, 1, 1))
    noise_mod(f_, "scale", 0.35, scale=4, idx=2)
fire_l = light("A_fire", "POINT", (AX, 0.4, 1.15), 500, (1, 0.5, 0.15), 0.3)
keyf(fire_l.data, "energy", 1, 500); keyf(fire_l.data, "energy", F(END_T), 500)
noise_mod(fire_l.data, "energy", 160, scale=3)
chim = box("chimney", (AX + 0.9, 1.9, 2.6), (0.4, 0.4, 1.6), M_BRICK, bevel=0.02)
# lopata de lemn cu marioneta
peel = empty("peel")
box("peel_blade", (0, 0, 0), (0.9, 0.9, 0.04), M_WOOD, bevel=0.02).parent = peel
cyl("peel_handle", (0, -1.2, 0), 0.04, 1.6, M_WOOD, rot=(math.radians(90), 0, 0)).parent = peel
keyf(peel, "location", F(0.0), (AX, 0.75, 1.05))
keyf(peel, "location", F(1.1), (AX, -0.55, 0.95))
pA = puppet("pA", (AX, 0.75, 1.07), s=0.62)
keyf(pA["root"], "location", F(0.0), (AX, 0.75, 1.07))
keyf(pA["root"], "location", F(1.1), (AX, -0.55, 0.97))
talk(pA, 0.0, 6.5)
idle(pA, 1.1, 6.5)
brow_raise(pA, 3.1, 0.05, 0.7)
arm_pose(pA, "L", 5.15, 70, 0.2, hold=0.9)
arm_pose(pA, "R", 5.15, 70, 0.2, hold=0.9)
# eticheta „BETTY CEA URÂTĂ”
tag = empty("tag")
box("tag_card", (0, 0, 0), (0.95, 0.03, 0.36), M_TAG, bevel=0.02).parent = tag
t1_ = text("tag_t1", "BETTY", (0, -0.03, 0.07), 0.16, M_RED); t1_.parent = tag
t2_ = text("tag_t2", "CEA URÂTĂ", (0, -0.03, -0.09), 0.13, M_BROW); t2_.parent = tag
cyl("tag_string", (0, 0, 0.5), 0.005, 0.7, M_BROW).parent = tag
keyf(tag, "location", F(3.05), (AX + 0.05, -0.85, 3.2))
keyf(tag, "location", F(3.35), (AX + 0.05, -0.85, 1.75))
keyf(tag, "rotation_euler", F(3.35), (0, math.radians(-6), 0))
keyf(tag, "rotation_euler", F(4.2), (0, math.radians(4), 0))
keyf(tag, "rotation_euler", F(6.5), (0, math.radians(-3), 0))
qmark("qA", (AX + 0.75, -0.7, 1.85), 4.66, 0.6)
qmark("qA2", (AX - 0.75, -0.7, 1.7), 5.3, 0.4)
# rafturi cu pâini, saci de făină, sucitor
for side in (-1, 1):
    for lvl in range(3):
        box(f"shelf_{side}_{lvl}", (AX + side * 3.2, 2.5, 0.7 + lvl * 0.9), (1.8, 0.6, 0.06), M_WOOD2)
        for k in range(4):
            product(random.choice(["paine", "paine", "cozonac"]),
                    (AX + side * 3.2 - 0.6 + k * 0.4, 2.45, 0.73 + lvl * 0.9), 0.75)
for i, (x, y) in enumerate(((-1.9, -0.2), (-2.4, 0.4), (2.1, 0.0))):
    sph(f"sack_{i}", (AX + x, y, 0.45), (0.42, 0.36, 0.5), M_SACK, sub=1)
    sph(f"sackflour_{i}", (AX + x, y, 0.93), (0.3, 0.25, 0.08), M_FLOUR)
box("table_A", (AX + 1.4, -0.6, 0.45), (1.3, 0.8, 0.9), M_WOOD, bevel=0.03)
cyl("rolling_pin", (AX + 1.4, -0.6, 0.95), 0.06, 0.9, M_WOOD, rot=(0, math.radians(90), math.radians(15)))
sph("dough", (AX + 1.1, -0.7, 0.95), (0.22, 0.18, 0.08), M_CREAM, sub=1)
plane("flour_spill", (AX + 1.5, -0.55, 0.905), (0.7, 0.5), M_FLOUR)
flour_dust(AX, -0.5, 0.6, 50, t0=0, t1=6.6)
light("A_key", "AREA", (AX - 2.5, -3, 4), 900, (1, 0.85, 0.7), 3, rot=(math.radians(50), 0, math.radians(-35)))
light("A_rim", "AREA", (AX + 2.5, 1, 3.5), 400, (1, 0.6, 0.3), 2, rot=(math.radians(-40), 0, math.radians(150)))
shot("A1", 0.0, 3.05, (AX + 0.6, -5.2, 2.0), (AX + 0.2, -3.6, 1.6), (AX, 0.3, 1.2), (AX, -0.3, 1.15), 32, 2.8)
shot("A2", 3.05, 6.5, (AX - 0.2, -3.7, 1.5), (AX + 0.05, -3.25, 1.45), (AX, -0.6, 1.35), (AX, -0.6, 1.35), 40, 2.4)

# ================================================================ B. 1992 (6.5 - 16.1 s)
BX = 100
plane("B_floor", (BX, 0, 0), (40, 40), mat("grass", (0.32, 0.5, 0.2), 0.9))
plane("B_road", (BX, -1.2, 0.005), (40, 1.4), mat("road", (0.6, 0.55, 0.48), 0.9))
# calendarul
cal = empty("cal", (BX - 1.6, 0.4, 0))
box("cal_back", (0, 0, 1.6), (1.5, 0.1, 2.0), mat("cal_back", (0.85, 0.15, 0.12), 0.5), bevel=0.03).parent = cal
for i in range(2):
    cyl(f"cal_ring{i}", (-0.4 + i * 0.8, -0.08, 2.55), 0.05, 0.15, M_METAL, rot=(math.radians(90), 0, 0)).parent = cal
years = ["2026", "2015", "2008", "1999", "1992"]
for i, y in enumerate(years):
    pg = empty(f"page_{y}", (0, -0.06 - (len(years) - i) * 0.006, 2.45))
    pg.parent = cal
    pl = box(f"page_{y}_p", (0, 0, -0.85), (1.3, 0.01, 1.6), M_TAG); pl.parent = pg
    tx = text(f"page_{y}_t", y, (0, -0.02, -0.85), 0.42, M_RED if y == "1992" else M_BROW); tx.parent = pg
    if y != "1992":
        t_fly = 6.65 + i * 0.4
        keyf(pg, "rotation_euler", F(t_fly), (0, 0, 0))
        keyf(pg, "rotation_euler", F(t_fly + 0.35), (math.radians(-170), 0, math.radians(random.uniform(-20, 20))))
        keyf(pg, "location", F(t_fly), pg.location.copy())
        keyf(pg, "location", F(t_fly + 0.5), pg.location + Vector((random.uniform(-0.5, 0.5), -1.2, 0.8)))
        pl.scale = (1, 1, 1)
        keyf(pl, "scale", F(0), (1, 1, 1))
        keyf(pl, "scale", F(t_fly + 0.45), (1, 1, 1)); keyf(pl, "scale", F(t_fly + 0.55), (0.001, 0.001, 0.001))
        keyf(tx, "scale", F(0), (1, 1, 1))
        keyf(tx, "scale", F(t_fly + 0.45), (1, 1, 1)); keyf(tx, "scale", F(t_fly + 0.55), (0.001, 0.001, 0.001))
for k in range(6):
    sparkle((BX - 1.6 + random.uniform(-0.8, 0.8), 0.2, 1.6 + random.uniform(-0.8, 1.0)), 8.3 + k * 0.05, 0.06)
pB = puppet("pB", (BX - 0.55, -0.45, 0), rot_z=math.radians(-30), s=0.8)
talk(pB, 6.5, 16.1)
idle(pB, 6.5, 16.1)
keyf(pB["pupilL"], "location", F(6.5), pB["pupilL"].location.copy())
# brutăria mică din 1992
HX = BX + 1.6
box("house", (HX, 1.2, 0.9), (2.2, 1.8, 1.8), M_WALL, bevel=0.03)
roof = bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.9, depth=1.1, location=(HX, 1.2, 2.35),
                                       rotation=(0, 0, math.radians(45)))
_finish(bpy.context.object, "roof", mat("roof", (0.6, 0.2, 0.1), 0.7), smooth=False)
box("door", (HX - 0.4, 0.29, 0.55), (0.55, 0.05, 1.1), M_WOOD2, bevel=0.02)
box("window", (HX + 0.5, 0.29, 1.05), (0.65, 0.05, 0.55), mat("window_warm", (1, 0.8, 0.4), 0.3, emit=4))
for i in range(6):
    box(f"awn_{i}", (HX + 0.18 + i * 0.12, 0.15, 1.45), (0.12, 0.35, 0.04),
        M_RED if i % 2 == 0 else M_TAG, rot=(math.radians(-25), 0, 0))
box("house_chim", (HX + 0.6, 1.3, 2.7), (0.25, 0.25, 0.7), M_BRICK)
for i in range(5):
    puff = sph(f"puff_{i}", (HX + 0.6, 1.3, 3.1), (0.15, 0.15, 0.15), mat("smoke", (0.9, 0.9, 0.9), 1.0), sub=1)
    for k in range(4):
        tt = 6.5 + i * 0.5 + k * 2.4
        keyf(puff, "location", F(tt), (HX + 0.6, 1.3, 3.1))
        keyf(puff, "scale", F(tt), (0.08, 0.08, 0.08))
        keyf(puff, "location", F(tt + 2.3), (HX + 0.9 + random.uniform(0, 0.4), 1.4, 4.4))
        keyf(puff, "scale", F(tt + 2.3), (0.4, 0.4, 0.4))
sign = empty("sign", (HX, 0.22, 1.98))
box("sign_board", (0, 0, 0), (2.1, 0.08, 0.5), M_TAG, bevel=0.03).parent = sign
text("sign_t", "BETTY-COM", (0, -0.06, 0), 0.3, M_RED).parent = sign
hide_until(sign, 10.06, dur=0.25)
for k in range(10):
    sparkle((HX + random.uniform(-1.1, 1.1), 0.0, 1.9 + random.uniform(-0.4, 0.5)), 10.1 + k * 0.04, 0.05)
# fabrica uriașă, întunecată, în spate
FX = BX + 1.0
fac = empty("factory_dark", (FX, 9, 0))
M_FDARK = mat("fac_dark", (0.12, 0.12, 0.15), 0.8)
box("facd_body", (0, 0, 3), (12, 6, 6), M_FDARK).parent = fac
for i in range(6):
    r_ = bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=1.2, depth=6, location=(-5 + i * 2, 0, 6.5),
                                         rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; _finish(o, f"facd_saw{i}", M_FDARK, smooth=False); o.parent = fac
for i in range(3):
    cyl(f"facd_chim{i}", (3 + i * 1.2, 1.5, 8), 0.35, 4, M_FDARK).parent = fac
fac_win = mat("fac_win", (0.9, 0.75, 0.4), 0.4, emit=0.0, ecol=(1, 0.75, 0.35))
for i in range(8):
    box(f"facd_win{i}", (-4.9 + i * 1.4, -3.02, 3.5), (0.8, 0.05, 1.6), fac_win).parent = fac
mat_emit_key(fac_win, 6.5, 0.0)
mat_emit_key(fac_win, 15.2, 0.0)
mat_emit_key(fac_win, 16.0, 6.0)
qmark("qB", (FX, 5.6, 7.6), 15.55, 2.6)
sky("B_sky", BX, top=(0.4, 0.45, 0.75), bottom=(0.95, 0.7, 0.5), y=16, w=80, h=40)
light("B_sun_key", "AREA", (BX - 3, -4, 6), 1500, (1, 0.9, 0.75), 6, rot=(math.radians(45), 0, math.radians(-30)))
dusk = light("B_dusk", "AREA", (BX + 2, 3, 9), 2000, (0.6, 0.7, 1), 10, rot=(math.radians(20), 0, 0))
shot("B1", 6.5, 9.25, (BX - 1.1, -3.9, 1.6), (BX - 1.2, -3.3, 1.55), (BX - 1.2, 0.3, 1.35), (BX - 1.2, 0.3, 1.35), 36, 4)
shot("B2", 9.25, 11.0, (BX + 1.2, -4.2, 1.6), (BX + 1.5, -3.7, 1.7), (BX + 1.5, 0.6, 1.6), (BX + 1.6, 0.6, 1.7), 34, 4.5)
shot("B3", 11.0, 16.1, (BX + 0.4, -3.8, 1.2), (BX + 0.8, -9.5, 4.5), (BX + 1.2, 1.0, 1.2), (BX + 1.0, 6, 4.5), 30)

# ================================================================ C. FABRICA (16.1 - 28.4 s)
CX = 200
plane("C_floor", (CX, 0, 0), (40, 40), mat("fac_floor", (0.42, 0.42, 0.45), 0.5))
plane("C_wall", (CX, 9, 5), (40, 10), mat("fac_wall", (0.75, 0.7, 0.62), 0.9), rot=(math.radians(90), 0, 0))
# lămpile de tavan care se aprind pe rând
lamp_mats = []
for row in range(2):
    for i in range(8):
        x = CX - 7 + i * 2
        y = -1 + row * 4
        cone(f"lampshade_{row}_{i}", (x, y, 4.6), 0.5, 0.15, 0.4, M_DARK)
        lm = mat(f"lamp_{row}_{i}", (1, 0.9, 0.7), 0.3, emit=0.0, ecol=(1, 0.85, 0.6))
        sph(f"bulb_{row}_{i}", (x, y, 4.35), (0.18, 0.18, 0.12), lm)
        ton = 16.2 + i * 0.13 + row * 0.06
        mat_emit_key(lm, 16.1, 0.0); mat_emit_key(lm, ton, 0.0); mat_emit_key(lm, ton + 0.08, 30.0)
        pl_ = light(f"lamp_l_{row}_{i}", "SPOT", (x, y, 4.2), 0, (1, 0.85, 0.65), 0.4, rot=(0, 0, 0))
        pl_.data.spot_size = math.radians(80)
        keyf(pl_.data, "energy", F(16.1), 0); keyf(pl_.data, "energy", F(ton), 0)
        keyf(pl_.data, "energy", F(ton + 0.08), 450)
amb = light("C_amb", "AREA", (CX, -6, 6), 0, (1, 0.9, 0.8), 14, rot=(math.radians(50), 0, 0))
keyf(amb.data, "energy", F(16.1), 80); keyf(amb.data, "energy", F(17.5), 2500)
# mașini: malaxoare, cuptor tunel
for i, x in enumerate((-6, -3.5)):
    cyl(f"mixer_{i}", (CX + x, 4, 1.0), 0.8, 1.4, M_METAL)
    cyl(f"mixer_top{i}", (CX + x, 4, 1.85), 0.3, 0.6, M_METAL)
    arm_ = box(f"mixer_arm{i}", (CX + x, 4, 2.2), (0.15, 1.2, 0.15), M_METAL)
    keyf(arm_, "rotation_euler", F(16.1), (0, 0, 0)); keyf(arm_, "rotation_euler", F(28.4), (0, 0, math.radians(1400)))
tunnel = box("oven_tunnel", (CX + 3.5, 0.5, 1.4), (5, 1.8, 1.6), mat("tunnel", (0.75, 0.2, 0.12), 0.4, metal=0.3),
             bevel=0.08)
sph("tunnel_mouth", (CX + 0.98, 0.5, 1.15), (0.06, 0.65, 0.35), M_FIRE)
for i in range(4):
    box(f"tunnel_win{i}", (CX + 2 + i * 1.0, -0.42, 1.6), (0.5, 0.05, 0.4), M_FIRE2)
# banda
BELT_Y = 0.5
box("belt", (CX - 3, BELT_Y, 0.95), (12, 1.0, 0.08), M_BELT)
for i in range(24):
    cyl(f"roller_{i}", (CX - 9 + i * 0.5, BELT_Y, 0.88), 0.05, 1.02, M_METAL, rot=(math.radians(90), 0, 0))
for sx in (-1, 1):
    box(f"belt_rail{sx}", (CX - 3, BELT_Y + sx * 0.55, 1.02), (12, 0.05, 0.12), mat("rail_y", (1, 0.75, 0.1), 0.4))
for i in range(8):
    box(f"belt_leg{i}", (CX - 8.5 + i * 1.5, BELT_Y, 0.45), (0.1, 0.9, 0.9), M_METAL)
# produse pe bandă (ies din cuptor și curg spre stânga)
kinds = ["paine", "cozonac", "amandina", "ecler", "savarina"]
SPEED = 0.85  # m/s
for i in range(26):
    k = kinds[i % 5]
    pr = product(k, (CX + 1, BELT_Y, 1.0), 0.85)
    x0 = CX + 1.0 + i * 0.55
    t_a, t_b = 16.1, 28.4
    # pornește banda la 17.4 (după lumini)
    keyf(pr, "location", F(t_a), (x0, BELT_Y, 1.0))
    keyf(pr, "location", F(17.4), (x0, BELT_Y, 1.0))
    keyf(pr, "location", F(t_b), (x0 - SPEED * (t_b - 17.4), BELT_Y, 1.0))
    for fc in fcurves(pr):
        for kp in fc.keyframe_points[1:]:
            kp.interpolation = "LINEAR"
    pr.rotation_euler = (0, 0, random.uniform(-0.3, 0.3))
# produsele-erou care apar pe rând, pe cuvinte
hero_t = {"paine": 21.47, "cozonac": 21.99, "amandina": 22.72, "ecler": 23.51, "savarina": 24.15}
for j, k in enumerate(kinds):
    hp = product(k, (CX - 2.6 + j * 0.62, BELT_Y + 1.15, 1.42), 1.25, name=f"hero_{k}")
    ped = cyl(f"ped_{k}", (CX - 2.6 + j * 0.62, BELT_Y + 1.15, 0.7), 0.27, 1.42, mat("ped", (0.95, 0.85, 0.6), 0.4))
    hide_until(hp, hero_t[k], dur=0.2)
    hide_until(ped, hero_t[k] - 0.05, dur=0.18)
    keyf(hp, "rotation_euler", F(hero_t[k]), (0, 0, 0)); keyf(hp, "rotation_euler", F(25.0), (0, 0, math.radians(60)))
    for s_ in range(3):
        sparkle((CX - 2.6 + j * 0.62 + random.uniform(-0.3, 0.3), BELT_Y + 1.0, 1.7 + random.uniform(0, 0.4)),
                hero_t[k] + 0.05 * s_, 0.04)
big60 = text("big60", "60+", (CX - 1.3, BELT_Y + 1.2, 2.75), 1.0, M_GOLD, extrude=0.15)
hide_until(big60, 19.83, 21.4, dur=0.22)
prod_t = text("prod_t", "PRODUSE", (CX - 1.3, BELT_Y + 1.2, 2.1), 0.3, M_RED, extrude=0.05)
hide_until(prod_t, 20.28, 21.4, dur=0.2)
# marioneta pe bandă + regula
box("crate_C", (CX - 1.8, -0.9, 0.4), (0.9, 0.7, 0.8), M_WOOD, bevel=0.03)
pC = puppet("pC", (CX - 1.8, -0.95, 0.8), rot_z=0, s=0.6)
talk(pC, 16.1, 28.4)
idle(pC, 16.1, 28.4)
brow_raise(pC, 27.8, 0.05, 0.5)
book = empty("rulebook", (CX - 1.0, -0.9, 3.5))
box("book_cover", (0, 0, 0), (0.9, 0.16, 1.1), mat("book", (0.55, 0.08, 0.06), 0.5), bevel=0.03).parent = book
box("book_pages", (0.02, 0.0, 0), (0.86, 0.17, 1.05), M_TAG).parent = book
text("book_t", "REGULA", (0, -0.1, 0.25), 0.15, M_GOLD).parent = book
text("book_n", "Nr. 1", (0, -0.1, 0.02), 0.13, M_GOLD).parent = book
lock = torus("lock_ring", (0, -0.12, -0.3), 0.1, 0.025, M_GOLD, rot=(math.radians(90), 0, 0)); lock.parent = book
box("lock_body", (0, -0.12, -0.45), (0.22, 0.06, 0.18), M_GOLD, bevel=0.02).parent = book
keyf(book, "location", F(25.85), (CX - 0.95, -0.9, 3.6))
keyf(book, "location", F(26.3), (CX - 0.95, -0.9, 1.55))
hide_until(book, 25.85, dur=0.12)
keyf(book, "rotation_euler", F(26.3), (0, 0, math.radians(-8)))
keyf(book, "rotation_euler", F(28.4), (0, 0, math.radians(8)))
qmark("qC", (CX - 2.45, -1.0, 1.9), 27.8, 0.5)
flour_dust(CX - 2, 0, 1.0, 40, (4, 2, 2.5), t0=16.1, t1=28.4)
shot("C1", 16.1, 18.6, (CX - 4.5, -6.5, 2.2), (CX - 3.2, -5.6, 2.4), (CX - 1, 2, 2.2), (CX, 2, 2.6), 26)
shot("C2", 18.6, 25.0, (CX - 0.8, -4.6, 3.0), (CX - 1.6, -4.0, 2.7), (CX - 1.2, BELT_Y + 0.6, 1.5), (CX - 1.4, BELT_Y + 0.6, 1.45), 30, 5)
shot("C3", 25.0, 28.4, (CX - 1.2, -3.9, 1.5), (CX - 1.4, -3.4, 1.6), (CX - 1.4, -0.9, 1.4), (CX - 1.4, -0.9, 1.45), 34, 3.4)

# ================================================================ D. RĂSPUNSUL (28.4 - 38.2 s)
DX = 300
room(DX, wall_col=mat("wall_d", (0.92, 0.82, 0.62), 0.9), floor_col=M_WOOD)
# pergamentul care se derulează
scroll = empty("scroll", (DX, -0.3, 1.9))
parch = box("parch", (0, 0, 0), (2.4, 0.02, 1.25), mat("parch", (0.96, 0.88, 0.68), 0.8), bevel=0.01)
parch.parent = scroll
for sx in (-1, 1):
    cyl(f"scroll_rod{sx}", (sx * 1.22, 0, 0), 0.07, 1.45, M_WOOD2).parent = scroll
q1 = text("quote1", "„DOAR CE-I FIRESC", (0, -0.03, 0.22), 0.2, M_BROW, extrude=0.02); q1.parent = scroll
q2 = text("quote2", "SĂ FIE ÎN PÂINE”", (0, -0.03, -0.12), 0.2, M_RED, extrude=0.02); q2.parent = scroll
keyf(scroll, "scale", F(28.36), (0.05, 1, 1)); keyf(scroll, "scale", F(28.8), (1, 1, 1))
keyf(scroll, "scale", F(30.35), (1, 1, 1)); keyf(scroll, "scale", F(30.4), (0.001, 0.001, 0.001))
hide_until(q1, 28.55, dur=0.2); hide_until(q2, 29.2, dur=0.2)
pD = puppet("pD", (DX + 1.2, -0.9, 0), rot_z=math.radians(20), s=0.8)
talk(pD, 28.36, 38.2)
idle(pD, 28.36, 38.2)
keyf(pD["root"], "location", F(32.9), (DX + 1.2, -0.9, 0))
keyf(pD["root"], "location", F(32.97), (DX, -0.6, 0.8))
keyf(pD["root"], "rotation_euler", F(32.97), (0, 0, 0))
box("table_D", (DX, -0.6, 0.4), (2.2, 1.2, 0.8), M_WOOD, bevel=0.03)
plane("cloth_D", (DX, -0.6, 0.805), (2.0, 1.0), mat("cloth", (0.85, 0.15, 0.12), 0.9))
for i in range(6):
    rx = DX + [-0.72, -0.58, -0.45, 0.45, 0.58, 0.72][i]
    o = sph(f"rye_{i}", (rx, -0.45 + (i % 2) * 0.15, 1.25), (0.05, 0.05, 0.18),
            mat("rye", (0.75, 0.55, 0.25), 0.7), sub=1)
    o.rotation_euler = (random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), 0)
    stm = cyl(f"rye_st{i}", (o.location.x, o.location.y, 0.98), 0.01, 0.36, mat("rye", (0.75, 0.55, 0.25), 0.7))
    hide_until(o, 34.13 + i * 0.04, dur=0.18)
    hide_until(stm, 34.13 + i * 0.04, dur=0.18)
for i in range(5):
    o = sph(f"potato_{i}", (DX + [-0.68, -0.48, 0.0, 0.48, 0.68][i], -0.95 if i != 2 else -0.25, 0.88), (0.11, 0.08, 0.075),
            mat("potato", (0.7, 0.5, 0.28), 0.8), sub=1)
    hide_until(o, 34.95 + i * 0.05, dur=0.18)
for k in range(14):
    sparkle((DX + random.uniform(-0.6, 0.6), -0.9, 1.0 + random.uniform(0, 0.8)), 35.92 + k * 0.07, 0.05)
arm_pose(pD, "R", 36.5, 120, 0.25, hold=1.2)
brow_raise(pD, 37.2, 0.06, 0.6)
light("D_key", "AREA", (DX - 2.5, -4, 4), 1100, (1, 0.88, 0.72), 4, rot=(math.radians(50), 0, math.radians(-30)))
light("D_rim", "AREA", (DX + 2, 1.5, 3), 500, (1, 0.6, 0.3), 2, rot=(math.radians(-45), 0, math.radians(150)))
# câmpul de grâu
WX = 350
plane("W_ground", (WX, 0, 0), (40, 40), mat("soil", (0.4, 0.27, 0.13), 0.9))
M_WHEAT = mat("wheat", (0.85, 0.48, 0.08), 0.55)
for i in range(260):
    x = WX + random.uniform(-5, 5); y = random.uniform(-2, 8)
    h = random.uniform(0.9, 1.3)
    st = empty(f"wst_{i}", (x, y, 0))
    cyl(f"wstalk_{i}", (0, 0, h / 2), 0.012, h, M_WHEAT, verts=6).parent = st
    ear = sph(f"wear_{i}", (0, 0, h + 0.12), (0.05, 0.05, 0.17), M_WHEAT, seg=10)
    ear.parent = st
    keyf(st, "rotation_euler", F(30.3), (0, 0, 0)); keyf(st, "rotation_euler", F(31.6), (0, 0, 0))
    noise_mod(st, "rotation_euler", 0.12, scale=30, idx=1, phase=x * 0.7)
    noise_mod(st, "rotation_euler", 0.06, scale=25, idx=0, phase=y * 0.7)
light("W_sun", "AREA", (WX - 3, -3, 5), 1400, (1, 0.8, 0.55), 8, rot=(math.radians(60), 0, math.radians(-40)))
sky("W_sky", WX, top=(0.45, 0.62, 0.95), bottom=(1.0, 0.78, 0.45), y=10)
# vatra
VX = 400
room(VX, wall_col=M_BRICK2, floor_col=M_BRICK)
box("hearth", (VX, 0.6, 0.5), (3.0, 1.6, 1.0), M_BRICK, bevel=0.03)
box("hearth_stone", (VX, 0.5, 1.03), (2.6, 1.3, 0.06), mat("stone", (0.35, 0.33, 0.3), 0.8))
for i in range(5):
    product("paine", (VX - 0.9 + i * 0.45, 0.4, 1.06), 0.9)
for i in range(8):
    f_ = cone(f"vflame_{i}", (VX - 1.0 + i * 0.28, 1.15, 1.06), 0.12, 0, 0.5, M_FIRE if i % 2 else M_FIRE2)
    keyf(f_, "scale", F(31.5), (1, 1, 1)); keyf(f_, "scale", F(33), (1, 1, 1))
    noise_mod(f_, "scale", 0.4, scale=3, idx=2)
vl = light("V_fire", "POINT", (VX, 0.6, 1.6), 900, (1, 0.5, 0.15), 0.5)
keyf(vl.data, "energy", F(31.5), 900); keyf(vl.data, "energy", F(33), 900)
noise_mod(vl.data, "energy", 300, scale=3)
light("V_key", "AREA", (VX - 2, -4, 3), 400, (1, 0.8, 0.6), 3, rot=(math.radians(55), 0, math.radians(-25)))
shot("D1", 28.36, 30.4, (DX, -4.1, 1.95), (DX, -3.8, 1.92), (DX, -0.3, 1.9), (DX, -0.3, 1.9), 28)
shot("D2", 30.4, 31.55, (WX - 1.5, -4.5, 1.3), (WX + 0.5, -4.2, 1.4), (WX - 0.5, 2, 1.0), (WX + 1.0, 2, 1.0), 28)
shot("D3", 31.55, 32.95, (VX - 0.6, -2.5, 1.6), (VX + 0.4, -2.3, 1.5), (VX, 0.5, 1.2), (VX + 0.2, 0.5, 1.2), 32, 3)
shot("D4", 32.95, 35.85, (DX - 0.2, -3.3, 1.6), (DX, -2.9, 1.5), (DX, -0.6, 1.2), (DX, -0.6, 1.2), 30, 3.5)
shot("D5", 35.85, 38.2, (DX + 0.5, -2.8, 1.35), (DX + 0.2, -2.5, 1.4), (DX, -0.6, 1.25), (DX, -0.6, 1.25), 36, 3)

# ================================================================ E. CTA (38.2 - END)
EX = 500
plane("E_ground", (EX, 0, 0), (60, 60), mat("grass_e", (0.35, 0.55, 0.22), 0.9))
plane("E_lot", (EX, 0, 0.005), (16, 8), mat("lot", (0.6, 0.6, 0.62), 0.8))
fac2 = empty("factory_day", (EX, 4, 0))
M_FAC = mat("fac_day", (0.95, 0.93, 0.88), 0.7)
box("fac_body", (0, 0, 2.5), (11, 5, 5), M_FAC, bevel=0.05).parent = fac2
for i in range(5):
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=1.2, depth=5, location=(-4.4 + i * 2.2, 0, 5.5),
                                    rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; _finish(o, f"fac_saw{i}", mat("fac_roof", (0.7, 0.2, 0.12), 0.6), smooth=False)
    o.parent = fac2
box("fac_band", (0, -2.52, 4.2), (11, 0.05, 0.6), mat("fac_band", (0.75, 0.1, 0.08), 0.5)).parent = fac2
text("fac_name", "BETTY", (0, -2.6, 4.2), 0.48, M_TAG, extrude=0.05).parent = fac2
for i in range(6):
    box(f"fac_win{i}", (-4.2 + i * 1.7, -2.53, 2.2), (1.0, 0.05, 1.4), mat("fac_glass", (0.55, 0.75, 0.9), 0.1))
    bpy.context.object.parent = fac2
box("fac_door", (0, -2.53, 1.0), (2.0, 0.06, 2.0), M_METAL).parent = fac2
for i in range(2):
    cyl(f"fac_chim{i}", (3.5 + i * 1.3, 1, 6.5), 0.35, 3, M_BRICK).parent = fac2
for i in range(8):
    tr = empty(f"tree_{i}", (EX + random.choice([-1, 1]) * random.uniform(6.5, 9), random.uniform(-3, 5), 0))
    cyl(f"trunk_{i}", (0, 0, 0.6), 0.12, 1.2, M_WOOD2).parent = tr
    sph(f"crown_{i}", (0, 0, 1.6), (0.8, 0.8, 0.9), mat("leaf", (0.25, 0.5, 0.18), 0.8), sub=1).parent = tr
pin = empty("pin", (EX, 1.0, 9))
sph("pin_head", (0, 0, 1.0), (0.45, 0.45, 0.45), M_RED).parent = pin
cone("pin_tip", (0, 0, 0.45), 0.3, 0, 0.9, M_RED, rot=(math.radians(180), 0, 0)).parent = pin
sph("pin_dot", (0, -0.38, 1.05), (0.16, 0.08, 0.16), M_TAG).parent = pin
keyf(pin, "location", F(38.4), (EX, 1.0, 12)); keyf(pin, "location", F(38.85), (EX, 1.0, 6.2))
gal = text("galati", "GALAȚI", (EX, -2.0, 6.0), 0.9, M_TAG, extrude=0.08)
hide_until(gal, 38.95, dur=0.22)
light("E_sun", "AREA", (EX - 6, -10, 12), 9000, (1, 0.92, 0.8), 15, rot=(math.radians(50), 0, math.radians(-25)))
sky("E_sky", EX, y=16, w=80, h=40)
shot("E1", 38.2, 39.75, (EX - 1.6, -12.5, 2.6), (EX - 0.8, -11.0, 3.1), (EX, 2, 3.6), (EX, 2, 3.9), 30)

# cardul final (decor separat, ca un panou în fața camerei)
KX = 600
plane("K_bg", (KX, 1.5, 3), (12, 12), bread_mat("card_bg", dark=(0.85, 0.55, 0.25), light=(0.97, 0.78, 0.45), scale=1.5),
      rot=(math.radians(90), 0, 0))
card = empty("card", (KX, 0, 3))
box("card_panel", (0, 0.05, 0), (2.9, 0.08, 4.6), mat("card_panel", (0.99, 0.96, 0.9), 0.5), bevel=0.15).parent = card
logo = plane("card_logo", (0, -0.02, 1.35), (1.75, 1.75), img_mat("logo", os.path.join(ROOT, "assets/Betty_logo-300x300.png")),
             rot=(math.radians(90), 0, 0))
logo.parent = card
rows = [("Str. Lemnari 9, Galați", 0.15, "pin"), ("0755 114 040", -0.45, "tel"),
        ("bettycom.ro", -1.05, "web"), ("@bettycom_galati", -1.65, "ig")]
row_objs = []
M_ICON = mat("icon_red", (0.78, 0.1, 0.07), 0.4)
for i, (txt, z, ic) in enumerate(rows):
    r = empty(f"row_{ic}", (0, -0.03, z)); r.parent = card
    pill = box(f"row_{ic}_pill", (0, 0.02, 0), (2.55, 0.04, 0.46), mat("pill", (0.95, 0.88, 0.75), 0.6), bevel=0.2)
    pill.parent = r
    icon = sph(f"row_{ic}_icon", (-1.0, -0.03, 0), (0.15, 0.04, 0.15), M_ICON); icon.parent = r
    t_ = text(f"row_{ic}_t", txt, (-0.78, -0.05, 0), 0.155 if ic == "pin" else 0.2, M_BROW, font=FONT_U,
              extrude=0.012, align="LEFT")
    t_.parent = r
    row_objs.append(r)
cta = text("cta_t", "COMANDĂ ACUM", (0, -0.06, -2.05), 0.22, M_RED, extrude=0.02)
cta.parent = card
pK = puppet("pK", (KX + 1.15, -1.0, 0.35), rot_z=math.radians(-20), s=1.0)
idle(pK, 39.75, END_T)
arm_pose(pK, "R", 40.3, 130, 0.25, hold=0.25)
arm_pose(pK, "R", 41.05, 130, 0.25, hold=0.25)
# intrarea cardului: ease in/out, decalat, fără rotiri
T0 = 39.75
keyf(card, "location", F(T0), (KX, 0, -2.5)); keyf(card, "location", F(T0 + 0.55), (KX, 0, 3))
for i, r in enumerate(row_objs):
    ti = T0 + 0.45 + i * 0.16
    keyf(r, "location", F(ti), (0.6, -0.03, r.location.z)); keyf(r, "location", F(ti + 0.35), (0, -0.03, r.location.z))
    keyf(r, "scale", F(ti), (0.001, 0.001, 0.001)); keyf(r, "scale", F(ti + 0.3), (1, 1, 1))
keyf(cta, "scale", F(T0 + 1.2), (0.001, 0.001, 0.001)); keyf(cta, "scale", F(T0 + 1.5), (1, 1, 1))
keyf(logo, "scale", F(T0 + 0.3), (0.001, 0.001, 1)); keyf(logo, "scale", F(T0 + 0.65), (1.75, 1.75, 1))
for k in range(10):
    sparkle((KX + random.uniform(-1.3, 1.3), -0.3, 3 + random.uniform(-2, 2.3)), T0 + 0.7 + k * 0.08, 0.05)
light("K_key", "AREA", (KX - 2, -6, 5), 1800, (1, 0.93, 0.85), 6, rot=(math.radians(35), 0, math.radians(-15)))
light("K_fill", "AREA", (KX + 3, -5, 2), 600, (1, 0.8, 0.6), 4, rot=(math.radians(70), 0, math.radians(30)))
shot("K1", 39.75, END_T, (KX, -7.5, 2.9), (KX, -7.2, 2.9), (KX, 0, 2.75), (KX, 0, 2.75), 40)

# ---------------------------------------------------------------- salvare
json.dump([{"shot": n, "t0": a, "t1": b, "f0": F(a), "f1": F(b) - 1} for n, a, b in SHOTS],
          open(os.path.join(ROOT, "blender/shots.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender/bettycom.blend"))
print("BUILD OK", len(bpy.data.objects), "obiecte, cadre", sc.frame_end)
