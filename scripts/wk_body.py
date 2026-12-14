"""Blender: build the body mesh and game_engine armature from human.json (prep_human.py)."""
import bpy, bmesh, json, math
from mathutils import Vector, Matrix, Quaternion

def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.curves, bpy.data.images):
        for d in list(coll): coll.remove(d)

def build_body(path):
    H = json.load(open(path))
    verts = H["verts"]; faces = H["faces"]
    used = sorted({i for f in faces for i in f})
    remap = {o: n for n, o in enumerate(used)}
    me = bpy.data.meshes.new("Body")
    me.from_pydata([verts[i] for i in used], [], [[remap[i] for i in f] for f in faces])
    uvl = me.uv_layers.new(name="UVMap")
    k = 0
    for poly, fu in zip(me.polygons, H["face_uv"]):
        for li, t in zip(poly.loop_indices, fu):
            uvl.data[li].uv = H["uvs"][t]
    ob = bpy.data.objects.new("Body", me); bpy.context.scene.collection.objects.link(ob)
    # face part as an attribute (body / eyes)
    part = me.attributes.new("part", "INT", "FACE")
    for i, p in enumerate(H["face_part"]): part.data[i].value = 0 if p == "body" else 1
    me.shade_smooth()
    # armature
    ad = bpy.data.armatures.new("Rig"); rig = bpy.data.objects.new("Rig", ad)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for n, b in H["bones"].items():
        eb = ad.edit_bones.new(n); eb.head = b["head"]; eb.tail = b["tail"]; eb.roll = b["roll"]
    for n, b in H["bones"].items():
        if b["parent"]: ad.edit_bones[n].parent = ad.edit_bones[b["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in rig.pose.bones: pb.rotation_mode = "QUATERNION"
    # weights
    for bn, lst in H["weights"].items():
        vg = ob.vertex_groups.new(name=bn)
        for vi, w in lst:
            if vi in remap: vg.add([remap[vi]], w, "REPLACE")
    ob.parent = rig
    mod = ob.modifiers.new("Armature", "ARMATURE"); mod.object = rig
    return ob, rig, H

# ---------- posing helpers (armature space)
def aim(rig, bone, direction, twist=None):
    """Rotate pose bone so its head->tail points along `direction` (armature space). Optional twist (deg) about its own axis."""
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    cur = (pb.tail - pb.head).normalized()
    q = cur.rotation_difference(Vector(direction).normalized())
    rotate_world(rig, bone, q)
    if twist: rotate_world(rig, bone, Quaternion(Vector(direction).normalized(), math.radians(twist)))

def rotate_world(rig, bone, q):
    """Apply an armature-space rotation q to a pose bone (about its head)."""
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    M = pb.matrix.copy()
    R = q.to_matrix().to_4x4()
    loc = M.translation.copy()
    newM = R @ Matrix.Translation(-loc) @ M
    newM.translation = loc
    pb.matrix = newM
    bpy.context.view_layer.update()

def bend(rig, bone, axis_local, deg):
    """Rotate a bone about one of its own local axes (for fingers)."""
    pb = rig.pose.bones[bone]
    pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion(Vector(axis_local), math.radians(deg))
    bpy.context.view_layer.update()
