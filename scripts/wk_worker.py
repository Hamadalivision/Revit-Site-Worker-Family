"""Assemble one worker (role 1 general, 2 guide, 3 signal person): body, outfit, equipment, pose, ground."""
import bpy, math
from mathutils import Vector, Matrix
import wk_body as WB, wk_pose as WP, wk_outfit as WO, wk_mats as WM

def build_worker(human_json, role, font=None):
    WB.clear()
    body, rig, H = WB.build_body(human_json)
    M = WM.materials(role)
    # body materials: skin + eyes (rest attribute for the eye shader)
    me = body.data
    r = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    for v in me.vertices: r.data[v.index].vector = v.co
    eL, eR = WO.eye_centres(body)
    me.materials.append(M["skin"]); me.materials.append(WM.eye_mat("WK_Eye_L", eL)); me.materials.append(WM.eye_mat("WK_Eye_R", eR))
    part = me.attributes["part"].data
    for p in me.polygons:
        if part[p.index].value == 1: p.material_index = 1 if p.center.x > 0 else 2
    sub = body.modifiers.new("Smooth", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
    cloth, _ = WO.build_outfit(body, rig, role, M)
    # remove the body under the clothes (no poke-through, fewer polygons): keep head, neck and wrists
    import bmesh
    names = {g.index: g.name for g in body.vertex_groups}
    bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active; pl = bm.faces.layers.int.get("part")
    def keepv(v):
        w = v[dl]; hw = sum(x for gi, x in w.items() if names[gi].startswith(("hand", "thumb", "index", "middle", "ring", "pinky")))
        nk = sum(x for gi, x in w.items() if names[gi].startswith(("neck", "head")))
        return v.co.z > 1.45 and nk > 0.45 and abs(v.co.x) < 0.07
    kill = [f for f in bm.faces if f[pl] == 0 and not any(keepv(v) for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(me); bm.free()
    # hide the body under the clothes (saves polygons, avoids poke-through): keep head, neck and hands
    head_top = max(v.co.z for v in me.vertices)
    eq = []
    eq += WO.hard_hat("Helmet", M["helmet"], head_top, (eL + eR) / 2, M)
    eq += WO.glasses("Glasses", (eL + eR) / 2, M["lens_clear"] if role == 1 else M["lens_dark"], M["frame"])
    for o in eq: WO.bone_parent(o, rig, "head")
    WP.pose_role(rig, role)
    batons = []
    if role == 3:
        for s in "lr":
            root, objs = WO.baton("Baton_" + s, M)
            hb = rig.pose.bones["hand_" + s]
            mid = rig.pose.bones["middle_01_" + s].head; idx = rig.pose.bones["index_01_" + s].head; pk = rig.pose.bones["pinky_01_" + s].head
            lat = (idx - pk).normalized(); fwd = (mid - hb.head).normalized()
            pal = (hb.matrix.to_3x3() @ WP.palm_local_cache[s]).normalized()
            grip = hb.head + fwd * 0.055 + pal * 0.030
            axis = (lat * 0.45 + Vector((0, 0, 1))).normalized()
            root.matrix_world = Matrix.Translation(grip) @ axis.to_track_quat("Z", "Y").to_matrix().to_4x4()
            WO.bone_parent(root, rig, "hand_" + s); batons += [root] + objs
    # stand on the ground: lowest point of the boots at z = 0
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    boots = bpy.data.objects["Boots"]
    e = boots.evaluated_get(dg); zmin = min((boots.matrix_world @ v.co).z for v in e.data.vertices)
    rig.location.z -= zmin
    bpy.context.view_layer.update()
    return body, rig, M
