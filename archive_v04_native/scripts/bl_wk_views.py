# -*- coding: utf-8 -*-
"""Blender 5.x: renders the ANSORI site worker documentation views from the OBJ states exported by Revit.

blender -b --factory-startup --python bl_wk_views.py -- [all|test]
Writes <PD>/renders/*.png. Geometry is exactly the Revit family geometry (exported per state by wk_product.py).
"""
import bpy, os, sys, math
from mathutils import Vector

PD = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027\06_product\ANSORI_Site_Worker_Revit_Family"
OBJ = os.path.join(PD, "obj")
OUT = os.path.join(PD, "renders")
LOG = os.path.join(PD, "bl_views.log")


def log(*a):
    with open(LOG, "a") as fh:
        fh.write(" ".join(str(x) for x in a) + "\n")


def srgb(c):
    return tuple(((x / 255.0 + 0.055) / 1.055) ** 2.4 if x / 255.0 > 0.04045 else x / 255.0 / 12.92 for x in c)


MATS = {  # colour, metallic, roughness, alpha, emission
    "WK_Skin": ((222, 178, 140), 0.0, 0.55, 1.0, 0), "WK_Hair": ((28, 24, 22), 0.0, 0.6, 1.0, 0), "WK_Eye": ((20, 18, 18), 0.0, 0.2, 1.0, 0),
    "WK_Jacket_Navy": ((38, 50, 74), 0.0, 0.85, 1.0, 0), "WK_Trousers_Navy": ((34, 42, 60), 0.0, 0.85, 1.0, 0),
    "WK_Boot_Leather": ((52, 38, 28), 0.0, 0.5, 1.0, 0), "WK_Sole_Rubber": ((24, 24, 24), 0.0, 0.8, 1.0, 0),
    "WK_Glove_Grey": ((150, 150, 140), 0.0, 0.9, 1.0, 0),
    "WK_Vest_YellowGreen": ((196, 230, 0), 0.0, 0.7, 1.0, 0.15), "WK_Vest_Orange": ((255, 110, 0), 0.0, 0.7, 1.0, 0.15),
    "WK_Vest_Red": ((226, 32, 40), 0.0, 0.7, 1.0, 0.1), "WK_Reflective_Silver": ((200, 204, 210), 0.6, 0.25, 1.0, 0),
    "WK_Print_Black": ((20, 20, 22), 0.0, 0.6, 1.0, 0), "WK_Print_White": ((245, 245, 245), 0.0, 0.6, 1.0, 0),
    "WK_Helmet_Yellow": ((250, 200, 0), 0.1, 0.25, 1.0, 0), "WK_Helmet_White": ((240, 240, 236), 0.1, 0.25, 1.0, 0),
    "WK_Helmet_Harness": ((30, 30, 32), 0.0, 0.6, 1.0, 0), "WK_Belt_Black": ((22, 22, 24), 0.0, 0.5, 1.0, 0),
    "WK_Buckle_Steel": ((160, 162, 166), 1.0, 0.3, 1.0, 0), "WK_Baton_Light": ((255, 40, 20), 0.0, 0.2, 0.85, 4.0),
    "WK_Baton_Handle": ((30, 30, 30), 0.0, 0.5, 1.0, 0), "WK_Flag_Red": ((210, 20, 30), 0.0, 0.8, 1.0, 0),
    "WK_Flag_Pole": ((180, 182, 186), 0.9, 0.3, 1.0, 0), "WK_Whistle": ((255, 140, 0), 0.0, 0.4, 1.0, 0),
    "WK_Radio_Black": ((26, 26, 28), 0.0, 0.5, 1.0, 0),
    "WL_Ansori_Yellow": ((245, 180, 0), 0.15, 0.32, 1.0, 0),
    "WL_Charcoal": ((45, 47, 51), 0.35, 0.45, 1.0, 0),
    "WL_Axle_Charcoal": ((52, 53, 56), 0.5, 0.45, 1.0, 0),
    "WL_Brand_Charcoal": ((24, 25, 27), 0.2, 0.4, 1.0, 0),
    "WL_Glass_Tinted": ((38, 52, 62), 0.0, 0.04, 0.5, 0),
    "WL_Tyre_Rubber": ((26, 26, 28), 0.0, 0.85, 1.0, 0),
    "WL_Hose_Rubber": ((16, 16, 17), 0.0, 0.7, 1.0, 0),
    "WL_Rubber_Seal": ((14, 14, 15), 0.0, 0.8, 1.0, 0),
    "WL_Cylinder_Steel": ((128, 132, 138), 0.7, 0.35, 1.0, 0),
    "WL_Chrome": ((228, 231, 235), 1.0, 0.06, 1.0, 0),
    "WL_Pin_Steel": ((98, 101, 106), 0.85, 0.35, 1.0, 0),
    "WL_Exhaust_DarkSteel": ((58, 56, 54), 0.7, 0.5, 1.0, 0),
    "WL_Light_Lens": ((245, 245, 235), 0.0, 0.1, 1.0, 1.5),
    "WL_Light_Amber": ((255, 150, 0), 0.0, 0.2, 1.0, 1.5),
    "WL_Light_Red": ((200, 20, 20), 0.0, 0.2, 1.0, 1.0),
    "WL_Mirror": ((190, 200, 210), 1.0, 0.03, 1.0, 0),
    "WL_Seat_Fabric": ((32, 33, 36), 0.0, 0.9, 1.0, 0),
    "WL_Antislip": ((72, 74, 78), 0.5, 0.8, 1.0, 0),
    "WL_Wear_Steel": ((82, 84, 88), 0.8, 0.45, 1.0, 0),
    "WL_Engine_Grey": ((92, 96, 102), 0.5, 0.5, 1.0, 0),
    "WL_Radiator_Core": ((60, 62, 64), 0.5, 0.6, 1.0, 0),
}
LOADER_OBJ = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027\06_product\ANSORI_HL960_Wheel_Loader_Revit_Family\obj\default.obj"


def make_mat(name, spec):
    col, met, rough, alpha, em = spec
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = srgb(col) + (1.0,)
    b.inputs["Metallic"].default_value = met
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if em:
        try:
            b.inputs["Emission Color"].default_value = srgb(col) + (1.0,)
            b.inputs["Emission Strength"].default_value = em
        except Exception:
            pass
    if alpha < 1:
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return m


def setup():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
    sc.render.image_settings.file_format = "PNG"
    try:
        sc.eevee.taa_render_samples = 64
        sc.eevee.use_raytracing = True
        sc.eevee.use_shadows = True
    except Exception as e:
        log("eevee opts", e)
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Punchy"
    except Exception as e:
        log("view", e)
    w = bpy.data.worlds.new("Sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    try:
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky.sky_type = "MULTIPLE_SCATTERING"
        sky.sun_elevation = math.radians(40)
        sky.sun_rotation = math.radians(-40 + 90)
        try:
            sky.sun_disc = False
        except Exception:
            pass
        nt.links.new(sky.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 0.22
    except Exception as e:
        log("sky", e)
        bg.inputs[0].default_value = srgb((170, 200, 230)) + (1,)
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy = 3.2
    sd.angle = math.radians(2.0)
    sun = bpy.data.objects.new("Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(45), 0, math.radians(-40))
    # fill light from the opposite side so the shaded faces keep detail
    fd = bpy.data.lights.new("Fill", "SUN")
    fd.energy = 0.8
    fill = bpy.data.objects.new("Fill", fd)
    sc.collection.objects.link(fill)
    fill.rotation_euler = (math.radians(60), 0, math.radians(140))
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, -0.005))
    g = bpy.context.active_object
    g.name = "Ground"
    gm = bpy.data.materials.new("Ground")
    gm.use_nodes = True
    gb = gm.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Base Color"].default_value = srgb((190, 188, 180)) + (1,)
    gb.inputs["Roughness"].default_value = 0.95
    g.data.materials.append(gm)
    cd = bpy.data.cameras.new("Cam")
    cd.clip_end = 5000
    cam = bpy.data.objects.new("Cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    mats = dict((n, make_mat(n, s)) for n, s in MATS.items())
    st = bpy.data.worlds.new("Studio")
    st.use_nodes = True
    st.node_tree.nodes["Background"].inputs[0].default_value = (1.0, 1.0, 1.0, 1)
    st.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    STUDIO.update(sky=w, studio=st, ground=gm)
    return sc, cam, g, mats


STUDIO = {}


STATES = {}


def _import(path, mats):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=path, forward_axis="Y", up_axis="Z")
    objs = [o for o in bpy.data.objects if o not in before]
    for o in objs:
        for s in o.material_slots:
            base = s.material.name.split(".")[0] if s.material else ""
            if base in mats:
                s.material = mats[base]
            else:
                log("unmapped material", base)
        try:
            # the OBJ writes every triangle with its own vertices: weld them so smooth shading can work
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
            bm.to_mesh(o.data)
            bm.free()
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
            o.select_set(False)
        except Exception as e:
            log("smooth", e)
    return objs


def _place(objs, dx, dy, rz=0.0):
    for o in objs:
        o.rotation_euler[2] += math.radians(rz)
        o.location.x += dx
        o.location.y += dy
    bpy.context.view_layer.update()


def load_state(name, mats):
    if name == "lineup":
        objs = []
        for k, dx in ((1, -0.85), (2, 0.0), (3, 0.85)):
            o = _import(os.path.join(OBJ, "role_%d.obj" % k), mats)
            _place(o, dx, 0.0)
            objs += o
    elif name == "scale":
        objs = _import(LOADER_OBJ, mats)
        o = _import(os.path.join(OBJ, "role_2.obj"), mats)
        _place(o, 6.2, -1.6, -70.0)
        objs += o
    else:
        objs = _import(os.path.join(OBJ, name + ".obj"), mats)
    STATES[name] = objs
    return objs


def show(name):
    for n, objs in STATES.items():
        for o in objs:
            v = n != name
            o.hide_render = v
            o.hide_viewport = v


def bbox(name):
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in STATES[name]:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector((min(mn[i], w[i]) for i in range(3)))
            mx = Vector((max(mx[i], w[i]) for i in range(3)))
    return mn, mx


def aim(cam, loc, tgt, up=None):
    cam.location = Vector(loc)
    d = Vector(tgt) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", up or "Y").to_euler()


def ortho(sc, cam, name, direction):
    """direction: unit vector from the target towards the camera."""
    mn, mx = bbox(name)
    c = (mn + mx) / 2
    size = mx - mn
    dvec = Vector(direction).normalized()
    # extents seen in the image plane
    if abs(dvec.z) > 0.9:
        w, h = size.x, size.y
    elif abs(dvec.x) > 0.9:
        w, h = size.y, size.z
    else:
        w, h = size.x, size.z
    aspect = sc.render.resolution_x / float(sc.render.resolution_y)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(w, h * aspect) * 1.12
    dist = 300
    loc = c + dvec * dist
    if abs(dvec.z) > 0.9:
        cam.location = loc
        # top: x to the right, y up the image; bottom: mirrored so the front still points right
        cam.rotation_euler = (0, 0, 0) if dvec.z > 0 else (math.pi, 0, 0)
    else:
        aim(cam, loc, c, "Y")


def persp(sc, cam, name, az, el, lens=35, pad=1.06, tgt=None):
    """Perspective camera on direction (az, el) that fits the state's bounding box corners in the frame."""
    mn, mx = bbox(name)
    c = (mn + mx) / 2 if tgt is None else Vector(tgt)
    cam.data.type = "PERSP"
    cam.data.lens = lens
    th = math.tan(math.atan(36.0 / 2 / lens))
    tv = th * sc.render.resolution_y / sc.render.resolution_x
    a, e = math.radians(az), math.radians(el)
    back = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    fwd = -back
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(fwd).normalized()
    if tgt is None:
        corners = [Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
    else:
        corners = [c + Vector((dx, dy, dz)) for dx in (-pad * 4, pad * 4) for dy in (-pad * 3, pad * 3) for dz in (-pad * 2, pad * 2)]
    dist = 1.0
    for p in corners:
        v = p - c
        x, y, z = v.dot(right), v.dot(up), v.dot(fwd)
        dist = max(dist, z + abs(x) * pad / th, z + abs(y) * pad / tv)
    aim(cam, c + back * dist, c)


def shot(sc, path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    log("rendered", os.path.basename(path))


VIEWS = [  # file, state, kind, args   (worker faces -Y; +X = worker's left)
    ("view_01_lineup_front.png", "lineup", "persp", dict(az=-90, el=6, lens=55)),
    ("view_02_lineup_back.png", "lineup", "persp", dict(az=90, el=6, lens=55)),
    ("view_03_lineup_iso.png", "lineup", "persp", dict(az=-55, el=14, lens=50)),
    ("role1_01_front.png", "role_1", "ortho", (0, -1, 0)),
    ("role1_02_back.png", "role_1", "ortho", (0, 1, 0)),
    ("role1_03_side.png", "role_1", "ortho", (1, 0, 0)),
    ("role1_04_iso.png", "role_1", "persp", dict(az=-60, el=12, lens=60)),
    ("role2_01_front.png", "role_2", "ortho", (0, -1, 0)),
    ("role2_02_back.png", "role_2", "ortho", (0, 1, 0)),
    ("role2_03_side.png", "role_2", "ortho", (-1, 0, 0)),
    ("role2_04_iso.png", "role_2", "persp", dict(az=-120, el=12, lens=60)),
    ("role3_01_front.png", "role_3", "ortho", (0, -1, 0)),
    ("role3_02_back.png", "role_3", "ortho", (0, 1, 0)),
    ("role3_03_side.png", "role_3", "ortho", (-1, 0, 0)),
    ("role3_04_iso.png", "role_3", "persp", dict(az=-120, el=12, lens=60)),
    ("detail_01_head_helmet.png", "role_2", "persp", dict(az=-70, el=8, lens=80, pad=0.12, tgt=(0.0, 0.03, 1.66))),
    ("detail_02_vest_back_guide.png", "role_2", "persp", dict(az=95, el=8, lens=70, pad=0.25, tgt=(0.0, 0.1, 1.17))),
    ("detail_03_vest_back_signal.png", "role_3", "persp", dict(az=85, el=8, lens=70, pad=0.25, tgt=(0.0, 0.1, 1.17))),
    ("detail_04_baton_hand.png", "role_2", "persp", dict(az=-120, el=10, lens=70, pad=0.25, tgt=(-0.42, -0.06, 1.75))),
    ("detail_05_flag_hand.png", "role_3", "persp", dict(az=-110, el=12, lens=60, pad=0.35, tgt=(-0.30, -0.04, 2.15))),
    ("detail_06_boots.png", "role_1", "persp", dict(az=-60, el=18, lens=70, pad=0.2, tgt=(0.0, 0.0, 0.12))),
    ("scale_01_guide_with_loader.png", "scale", "persp", dict(az=-60, el=16, lens=35)),
]


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["test"]
    which = args[0]
    sc, cam, ground, mats = setup()
    views = VIEWS if which == "all" else [v for v in VIEWS if v[0].startswith(which)]
    for st in sorted(set(v[1] for v in views)):
        load_state(st, mats)
    log("loaded", len(STATES))
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    for fn, st, kind, a in views:
        show(st)
        ground.hide_render = (kind == "ortho" and a[2] < 0) or kind == "persp_white"
        sc.render.film_transparent = False
        white = kind == "persp_white"
        sc.world = STUDIO["studio"] if white else STUDIO["sky"]
        gb = STUDIO["ground"].node_tree.nodes.get("Principled BSDF")
        gb.inputs["Base Color"].default_value = (0.92, 0.92, 0.92, 1) if white else srgb((190, 188, 180)) + (1,)
        if kind == "ortho":
            ortho(sc, cam, st, a)
        else:
            persp(sc, cam, st, **a)
        shot(sc, os.path.join(OUT, fn))
    log("DONE", which)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        log("FAILED", e, traceback.format_exc())
