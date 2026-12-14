"""Device pipeline (Blender 5.3, factory settings): build each worker role, save .blend, export the Revit mesh,
render the 360-degree stills and turntable frames.
usage: blender --factory-startup -b --python wk_dev.py -- <mode> <role> <G dir> <product dir> [samples]"""
import sys, os, json, math
argv = sys.argv[sys.argv.index("--") + 1:]
MODE, ROLE, G, PD = argv[0], int(argv[1]), argv[2], argv[3]
SAMPLES = int(argv[4]) if len(argv) > 4 else 128
sys.path.insert(0, G)
import bpy, bmesh
from mathutils import Vector
import wk_worker as WK, wk_scene as S, wk_outfit as WO

FONT = r"C:\Windows\Fonts\malgunbd.ttf"
PRINT = {2: u"\uc720\ub3c4\uc790", 3: u"\uc2e0\ud638\uc218"}
BUDGET = {"Jacket": 16000, "Trousers": 12000, "Vest": 12000, "Gloves": 7000, "Boots": 7000, "Body": 9000,
          "Hair": 1500, "Brows": 400, "Helmet": 4000, "Helmet_Harness": 400, "CargoPockets": 1500}

def back_print(role, rig):
    if role not in PRINT or not os.path.exists(FONT): return None
    cu = bpy.data.curves.new("Print", "FONT"); cu.body = PRINT[role]
    cu.font = bpy.data.fonts.load(FONT); cu.size = 0.046; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.0006
    ob = bpy.data.objects.new("BackPrint", cu); bpy.context.scene.collection.objects.link(ob)
    ob.location = (0.0, 0.25, 1.290); ob.rotation_euler = (math.radians(90), 0, math.radians(180))
    ob.data.materials.append(bpy.data.materials["WK_Print_Black"])
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
        bpy.ops.object.convert(target="MESH")
    ob = bpy.data.objects["BackPrint"]
    sw = ob.modifiers.new("Wrap", "SHRINKWRAP"); sw.target = bpy.data.objects["Vest"]; sw.wrap_method = "PROJECT"
    sw.use_project_z = True; sw.use_negative_direction = True; sw.use_positive_direction = True; sw.offset = 0.0012
    WO.bone_parent(ob, rig, "spine_03")
    return ob

def centre_feet(rig):
    """Insertion point: centre of the two boot soles at ground level."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    b = bpy.data.objects["Boots"]; e = b.evaluated_get(dg)
    P = [b.matrix_world @ v.co for v in e.data.vertices]
    zmin = min(p.z for p in P)
    sole = set(i for f in e.data.polygons if f.material_index == 1 for i in f.vertices)
    low = [b.matrix_world @ e.data.vertices[i].co for i in sole]       # the two boot soles
    cx = (min(p.x for p in low) + max(p.x for p in low)) / 2; cy = (min(p.y for p in low) + max(p.y for p in low)) / 2
    rig.location.x -= cx; rig.location.y -= cy; rig.location.z -= zmin
    bpy.context.view_layer.update()

def measures(rig):
    dg = bpy.context.evaluated_depsgraph_get(); out = {}
    def ext(name):
        o = bpy.data.objects[name]; e = o.evaluated_get(dg)
        P = [o.matrix_world @ v.co for v in e.data.vertices]
        return [min(p.x for p in P), min(p.y for p in P), min(p.z for p in P)], [max(p.x for p in P), max(p.y for p in P), max(p.z for p in P)]
    out["head_top_m"] = round(ext("Body")[1][2], 4)              # stature in boots (top of the head)
    out["helmet_top_m"] = round(ext("Helmet")[1][2], 4)
    mn = [9] * 3; mx = [-9] * 3
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name != "Floor":
            a, b = ext(o.name); mn = [min(x, y) for x, y in zip(mn, a)]; mx = [max(x, y) for x, y in zip(mx, b)]
    out["bbox_min"] = [round(x, 4) for x in mn]; out["bbox_max"] = [round(x, 4) for x in mx]
    body = bpy.data.objects["Body"]; e = body.evaluated_get(dg)
    ev = set(i for p in e.data.polygons if p.material_index in (1, 2) for i in p.vertices)
    zs = [(body.matrix_world @ e.data.vertices[i].co).z for i in ev]
    out["eye_height_m"] = round(sum(zs) / len(zs), 4)
    return out

def export_revit(path):
    """Decimated, triangulated evaluated meshes grouped by material, metres, world coordinates."""
    dg = bpy.context.evaluated_depsgraph_get()
    objs = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name == "Floor" or o.hide_render: continue
        for m in o.modifiers:
            if m.type == "SUBSURF": m.show_viewport = False
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        ntri = sum(len(p.vertices) - 2 for p in e.data.polygons)
        base = o.name.split(".")[0]
        bud = BUDGET.get(base, 1500)
        if ntri > bud:
            d = o.modifiers.new("Dec", "DECIMATE"); d.ratio = bud / float(ntri)
        dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg)
        me = e.to_mesh()
        bm = bmesh.new(); bm.from_mesh(me)
        bm.transform(o.matrix_world); mw_done = True
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0012)          # Revit drops edges under ~0.8 mm
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0012)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.verts.ensure_lookup_table()
        V = [list(map(lambda x: round(x, 5), v.co[:])) for v in bm.verts]
        groups = {}
        for f in bm.faces:
            mi = f.material_index if f.material_index < len(o.material_slots) else 0
            mat = o.material_slots[mi].material if o.material_slots else None
            groups.setdefault(mat.name if mat else "WK_Default", []).extend(v.index for v in f.verts)
        mats = {}
        for n in groups:
            m = bpy.data.materials.get(n)
            mats[n] = {"rgb": list(m["revit_rgb"]) if m and "revit_rgb" in m else [128, 128, 128]}
        objs.append({"name": o.name, "verts": V, "groups": groups, "mats": mats})
        bm.free(); e.to_mesh_clear()
        for m in o.modifiers:
            if m.type == "SUBSURF": m.show_viewport = True
            if m.type == "DECIMATE": o.modifiers.remove(m)
    json.dump({"role": ROLE, "objects": objs}, open(path, "w"))
    return sum(len(g) // 3 for ob in objs for g in ob["groups"].values())

def build():
    body, rig, M = WK.build_worker(os.path.join(G, "human.json"), ROLE)
    bp = back_print(ROLE, rig)
    centre_feet(rig)
    os.makedirs(os.path.join(PD, "blender"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PD, "blender", "ANSORI_Site_Worker_role%d.blend" % ROLE))
    info = measures(rig)
    info["print"] = bool(bp)
    os.makedirs(os.path.join(G, "mesh"), exist_ok=True)
    info["revit_triangles"] = export_revit(os.path.join(G, "mesh", "role_%d.json" % ROLE))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(PD, "blender", "ANSORI_Site_Worker_role%d.blend" % ROLE))
    json.dump(info, open(os.path.join(G, "mesh", "role_%d_info.json" % ROLE), "w"), indent=1)
    print("INFO", info)

def stills():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(PD, "blender", "ANSORI_Site_Worker_role%d.blend" % ROLE))
    cam = S.studio(samples=SAMPLES, res=(1200, 1800), gpu=True)
    out = os.path.join(G, "renders_raw"); os.makedirs(out, exist_ok=True)
    top = 2.45 if ROLE == 3 else 1.95
    for yaw in range(0, 360, 45):
        S.shoot(cam, os.path.join(out, "role%d_yaw%03d.png" % (ROLE, yaw)), yaw, target=(0, 0, top / 2), dist=8.0,
                height=top / 2 + 0.15, ortho=top * 1.12)
    S.shoot(cam, os.path.join(out, "role%d_face.png" % ROLE), 25, target=(0, -0.04, 1.68), dist=1.5, height=1.72, lens=85)
    if ROLE == 3:
        S.shoot(cam, os.path.join(out, "role3_baton.png" % ()), 30, target=(0.25, -0.05, 2.05), dist=1.6, height=2.1, lens=85)
    if ROLE == 2:
        S.shoot(cam, os.path.join(out, "role2_hand.png"), 15, target=(0.22, -0.05, 1.42), dist=1.5, height=1.45, lens=85)
        S.shoot(cam, os.path.join(out, "role2_print.png"), 180, target=(0, 0.1, 1.2), dist=2.2, height=1.3, lens=85)
    if ROLE == 1:
        S.shoot(cam, os.path.join(out, "role1_boots.png"), 35, target=(0, -0.05, 0.12), dist=1.6, height=0.45, lens=85)

def turntable(frames=72):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(PD, "blender", "ANSORI_Site_Worker_role%d.blend" % ROLE))
    cam = S.studio(samples=SAMPLES, res=(540, 810), gpu=True)
    out = os.path.join(G, "turn_raw", "role%d" % ROLE); os.makedirs(out, exist_ok=True)
    top = 2.45 if ROLE == 3 else 1.95
    rig = bpy.data.objects["Rig"]
    for i in range(frames):
        rig.rotation_euler.z = 2 * math.pi * i / frames
        bpy.context.view_layer.update()
        S.shoot(cam, os.path.join(out, "f%03d.png" % i), 15, target=(0, 0, top / 2), dist=8.0, height=top / 2 + 0.6, ortho=top * 1.12)

def lineup():
    """All three roles side by side (front, back, three-quarter), loaded from the role .blend files."""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    xs = {1: -1.45, 2: 0.1, 3: 1.35}
    for r in (1, 2, 3):
        p = os.path.join(PD, "blender", "ANSORI_Site_Worker_role%d.blend" % r)
        with bpy.data.libraries.load(p, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n not in ("Floor", "Cam", "Key", "Fill", "Rim", "Top")]
        for o in dst.objects:
            if o is None: continue
            bpy.context.scene.collection.objects.link(o)
            if o.type == "ARMATURE": o.location.x += xs[r]
    cam = S.studio(samples=SAMPLES, res=(2400, 1500), gpu=True)
    out = os.path.join(G, "renders_raw"); os.makedirs(out, exist_ok=True)
    for name, yaw in (("lineup_front", 0), ("lineup_back", 180), ("lineup_iso", 35)):
        S.shoot(cam, os.path.join(out, name + ".png"), yaw, target=(0, 0, 1.25), dist=12.0, height=1.4, ortho=4.4)

{"build": build, "stills": stills, "turn": turntable, "lineup": lineup}[MODE]()
print("DONE", MODE, ROLE)
