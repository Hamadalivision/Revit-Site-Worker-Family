"""Clothing and equipment fitted to the MakeHuman body. Garments are offset copies of body regions,
so they carry the body's bone weights and follow every pose exactly."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix

SOLE = 0.030     # boot sole thickness (m): the body is raised by this much

def weights(ob):
    n = len(ob.data.vertices)
    W = {g.name: np.zeros(n) for g in ob.vertex_groups}
    names = {g.index: g.name for g in ob.vertex_groups}
    for v in ob.data.vertices:
        for ge in v.groups: W[names[ge.group]][v.index] = ge.weight
    return W

def gsum(W, *prefixes):
    return sum((W[k] for k in W if any(k.startswith(p) for p in prefixes)), np.zeros(len(next(iter(W.values())))))

def _apply(ob, mod):
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier=mod.name)

def _vweights(ob):
    n = len(ob.data.vertices); names = {g.index: g.name for g in ob.vertex_groups}
    W = {g.name: np.zeros(n) for g in ob.vertex_groups}
    for v in ob.data.vertices:
        for ge in v.groups: W[names[ge.group]][v.index] = ge.weight
    return W

def make_garment(body, name, coarse, fine, offset, mat, thick=0.003, subdiv=1, refine=2, relax=0, rest_attr=True, edge_relax=25):
    """coarse(c, Wf) / fine(c, Wf): keep a face (c = rest centre, Wf = dict of bone weights at the face).
    The coarse region is subdivided `refine` times before the fine cut so hems and openings are smooth.
    offset(c, Wv) -> metres along the rest normal. relax = smoothing passes (removes anatomy under cloth)."""
    ob = body.copy(); ob.data = body.data.copy(); ob.name = ob.data.name = name
    bpy.context.scene.collection.objects.link(ob)
    for m in list(ob.modifiers): ob.modifiers.remove(m)
    def cut(test):
        W = _vweights(ob)
        bm = bmesh.new(); bm.from_mesh(ob.data)
        pl = bm.faces.layers.int.get("part")
        kill = []
        for f in bm.faces:
            idx = [v.index for v in f.verts]
            c = np.mean([v.co[:] for v in f.verts], 0)
            Wf = {k: float(W[k][idx].mean()) for k in W}
            Wf["_n"] = f.normal.copy()
            if (pl is not None and f[pl] != 0) or not test(c, Wf): kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(ob.data); bm.free()
    cut(coarse)
    if refine:
        m = ob.modifiers.new("R", "SUBSURF"); m.levels = refine; m.subdivision_type = "SIMPLE"; _apply(ob, m)
    cut(fine)
    # remove islands smaller than 2 % of the garment
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    seen = set(); islands = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; isl = []
        seen.add(v.index)
        while st:
            x = st.pop(); isl.append(x)
            for e in x.link_edges:
                o = e.other_vert(x)
                if o.index not in seen: seen.add(o.index); st.append(o)
        islands.append(isl)
    big = max(len(i) for i in islands)
    bmesh.ops.delete(bm, geom=[v for i in islands if len(i) < 0.02 * big for v in i], context="VERTS")
    # straighten the cut edges: relax every boundary vertex along its boundary neighbours
    bm.verts.ensure_lookup_table()
    for _ in range(edge_relax):
        newp = {}
        for v in bm.verts:
            if not v.is_boundary: continue
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2: newp[v] = v.co * 0.4 + (nb[0].co + nb[1].co) * 0.3
        for v, p in newp.items(): v.co = p
    bm.to_mesh(ob.data); bm.free()
    me = ob.data; me.update()
    W = _vweights(ob)
    co = np.array([v.co[:] for v in me.vertices]); nr = np.array([v.normal[:] for v in me.vertices])
    off = np.array([offset(co[i], {k: W[k][i] for k in W}) for i in range(len(co))])
    new = co + nr * off[:, None]
    for v in me.vertices: v.co = new[v.index]
    if relax:
        bm = bmesh.new(); bm.from_mesh(me)
        bnd = [v for v in bm.verts if v.is_boundary]
        inner = [v for v in bm.verts if not v.is_boundary]
        for _ in range(relax):
            bmesh.ops.smooth_vert(bm, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.to_mesh(me); bm.free()
    # second pass on the offset hem: uneven normals at the cut make it wavy
    bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(max(10, edge_relax // 2)):
        newp = {}
        for v in bm.verts:
            if not v.is_boundary: continue
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2: newp[v] = v.co * 0.4 + (nb[0].co + nb[1].co) * 0.3
        for v, p in newp.items(): v.co = p
        # pull the first inner ring along so the hem stays a smooth band
        for v in bm.verts:
            if v.is_boundary: continue
            bn = [e.other_vert(v) for e in v.link_edges if e.other_vert(v).is_boundary]
            if bn:
                inner = [e.other_vert(v) for e in v.link_edges]
                v.co = v.co * 0.5 + sum((x.co for x in inner), Vector()) * (0.5 / len(inner))
    bm.to_mesh(me); bm.free()
    if rest_attr:
        r = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
        for i in range(len(me.vertices)): r.data[i].vector = co[i]
    me.materials.clear(); me.materials.append(mat)
    if thick:
        s = ob.modifiers.new("Thickness", "SOLIDIFY"); s.thickness = thick; s.offset = -1; s.use_rim = True
    a = ob.modifiers.new("Armature", "ARMATURE"); a.object = body.modifiers["Armature"].object
    # armature first so the cloth thickness is not distorted
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_move_to_index(modifier="Armature", index=0)
    if subdiv:
        d = ob.modifiers.new("Smooth", "SUBSURF"); d.levels = subdiv; d.render_levels = subdiv
    me.shade_smooth()
    return ob

def smooth(x, a, b):
    t = min(max((x - a) / (b - a), 0.0), 1.0); return t * t * (3 - 2 * t)

def eye_centres(body):
    me = body.data; part = me.attributes["part"].data
    L, R = [], []
    for p in me.polygons:
        if part[p.index].value == 1:
            c = p.center; (L if c.x > 0 else R).append(c.copy())
    return sum(L, Vector()) / len(L), sum(R, Vector()) / len(R)

def build_outfit(body, rig, role, M):
    """M: material dict. Returns list of created objects."""
    out = []
    eL, eR = eye_centres(body)
    sm = smooth
    def W_(Wf, *pre): return sum(v for k, v in Wf.items() if k != '_n' and any(k.startswith(p) for p in pre))
    ARMS = ("upperarm", "lowerarm"); HANDS = ("hand", "thumb", "index", "middle", "ring", "pinky")
    # --- cargo work trousers: from over the boot top to above the waist; loose legs
    tr_c = lambda c, Wf: 0.08 < c[2] < 1.09 and W_(Wf, *HANDS, *ARMS) < 0.3
    tr_f = lambda c, Wf: 0.135 < c[2] < 1.035
    def tr_off(c, Wv):
        z = c[2]
        return 0.012 + 0.016 * sm(0.93 - z, 0.0, 0.30) + 0.016 * sm(0.30 - z, 0.0, 0.14)
    out.append(make_garment(body, "Trousers", tr_c, tr_f, tr_off, M["trousers"], thick=0.003, relax=6))
    # --- work jacket: hip to neck, sleeves to the wrist, low stand collar
    jk_c = lambda c, Wf: c[2] > 0.86 and W_(Wf, *HANDS) < 0.8 and Wf.get("head", 0) < 0.3
    def jk_f(c, Wf):
        if c[2] < 0.90 or W_(Wf, *HANDS) > 0.32: return False
        if W_(Wf, "neck", "head") > 0.45 and c[2] > 1.485: return False
        return True
    def jk_off(c, Wv):
        a = W_(Wv, *ARMS)
        o = 0.017 + 0.002 * a
        nk = W_(Wv, "neck", "head")
        return o * (1 - nk) + 0.013 * nk
    out.append(make_garment(body, "Jacket", jk_c, jk_f, jk_off, M["jacket"], thick=0.003, relax=6))
    # --- hi-vis vest: hip to shoulders, deep armholes, round back neck and V front
    vs_c = lambda c, Wf: c[2] > 0.88 and W_(Wf, *ARMS, *HANDS) < 0.5 and Wf.get("head", 0) < 0.1
    def vs_f(c, Wf):
        x, y, z = c
        if z < 0.925: return False
        if W_(Wf, *ARMS) > 0.30: return False
        if abs(x) > 0.168 - 0.040 * sm(z, 1.22, 1.42) and z > 1.15: return False      # armhole
        if z > 1.33 and (x / 0.074) ** 2 + ((y - 0.012) / 0.074) ** 2 < 1: return False   # neck opening
        if y < -0.03 and z > 1.23 and abs(x) < 0.075 * (z - 1.23) / (1.40 - 1.23): return False  # V front
        if W_(Wf, "neck", "head") > 0.5: return False
        return True
    out.append(make_garment(body, "Vest", vs_c, vs_f, lambda c, Wv: 0.034, M["vest"], thick=0.0025, relax=8, edge_relax=45))
    # --- gloves (over the jacket cuff)
    gl_c = lambda c, Wf: W_(Wf, *HANDS) > 0.05
    gl_f = lambda c, Wf: W_(Wf, *HANDS) > 0.16
    out.append(make_garment(body, "Gloves", gl_c, gl_f, lambda c, Wv: 0.0035 + 0.028 * max(0.0, 0.5 - W_(Wv, *HANDS)), M["glove"], thick=0.002, refine=1, relax=2))
    # --- safety boots: per foot, the convex hull of the foot and ankle (no toes), voxel-remeshed and rounded,
    #     with the bone weights of the nearest foot vertex, then a thick rubber sole
    out.append(boots(body, M))
    # --- cargo pockets on the outer thighs and chest pockets on the jacket (patches that follow the pose)
    def pk_f(c, Wf):
        x, y, z = c; n = Wf["_n"]
        return 0.50 < z < 0.69 and abs(n.x) > 0.80 and x * n.x > 0 and abs(y) < 0.05 and Wf.get("thigh_l", 0) + Wf.get("thigh_r", 0) > 0.5
    out.append(make_garment(body, "CargoPockets", lambda c, Wf: 0.45 < c[2] < 0.75, pk_f,
                            lambda c, Wv: tr_off(c, Wv) + 0.010, M["trousers"], thick=0.003, relax=6))
    # --- short hair (visible under the helmet) and brows
    def hr_f(c, Wf):
        x, y, z = c
        if Wf.get("head", 0) < 0.6: return False
        if abs(x) > 0.062 and z < 1.665 and y < 0.035: return False
        return (z > 1.668) or (y > 0.010 and z > 1.548) or (y > -0.030 and z > 1.628)
    out.append(make_garment(body, "Hair", lambda c, Wf: Wf.get("head", 0) > 0.4 and c[2] > 1.5, hr_f, lambda c, Wv: 0.004, M["hair"], thick=0.0, refine=1, relax=2))
    def br_f(c, Wf):
        for e in (eL, eR):
            dx = c[0] - e.x
            zc = e.z + 0.0185 + 0.004 * math.cos(min(abs(dx) / 0.024, 1.0) * math.pi / 2) - 0.002 * (dx * (1 if e.x > 0 else -1) > 0.012)
            if abs(dx) < 0.024 and abs(c[2] - zc) < 0.0042 and c[1] < e.y + 0.015: return True
        return False
    out.append(make_garment(body, "Brows", lambda c, Wf: Wf.get("head", 0) > 0.4 and c[2] > 1.55 and c[1] < -0.03, br_f, lambda c, Wv: 0.0015, M["hair"], thick=0.0, refine=2, relax=0))
    for o in out: o.parent = rig
    return out, (eL, eR)

def boots(body, M, top=0.195):
    from mathutils.kdtree import KDTree
    me = body.data
    names = {g.index: g.name for g in body.vertex_groups}
    part = me.attributes["part"].data
    feet = [v for v in me.vertices if v.co.z < top + 0.02]
    pieces = []
    for sgn in (1, -1):
        vs = [v for v in feet if v.co.x * sgn > 0]
        bm = bmesh.new()
        for v in vs: bm.verts.new(v.co + v.normal * 0.016)
        bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        m = bpy.data.meshes.new("Boot"); bm.to_mesh(m); bm.free()
        o = bpy.data.objects.new("Boot", m); bpy.context.scene.collection.objects.link(o)
        r = o.modifiers.new("Re", "REMESH"); r.mode = "VOXEL"; r.voxel_size = 0.005
        _apply(o, r)
        sm_ = o.modifiers.new("Sm", "SMOOTH"); sm_.factor = 0.8; sm_.iterations = 6; _apply(o, sm_)
        pieces.append(o)
    with bpy.context.temp_override(active_object=pieces[0], selected_editable_objects=pieces, selected_objects=pieces):
        bpy.ops.object.join()
    ob = pieces[0]; ob.name = ob.data.name = "Boots"
    bm = bmesh.new(); bm.from_mesh(ob.data)
    # open top (under the trousers), flat sole
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z > top for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    for v in bm.verts:
        if v.co.z < 0.004: v.co.z = -SOLE
        elif v.co.z < 0.012: v.co.z = -SOLE + (v.co.z - 0.004) / 0.008 * (0.012 + SOLE)
    bm.to_mesh(ob.data); bm.free()
    ob.data.materials.append(M["boot"]); ob.data.materials.append(M["sole"])
    for f in ob.data.polygons:
        if f.center.z < 0.006: f.material_index = 1
    # weights from the nearest foot vertex of the body
    kd = KDTree(len(feet))
    for i, v in enumerate(feet): kd.insert(v.co, i)
    kd.balance()
    groups = {}
    for v in ob.data.vertices:
        co, i, d = kd.find((v.co.x, v.co.y, max(v.co.z, 0.0)))
        for ge in feet[i].groups:
            n = names[ge.group]
            if n not in groups: groups[n] = ob.vertex_groups.new(name=n)
            groups[n].add([v.index], ge.weight, "REPLACE")
    s = ob.modifiers.new("Smooth", "SUBSURF"); s.levels = 1; s.render_levels = 1
    a = ob.modifiers.new("Armature", "ARMATURE"); a.object = body.modifiers["Armature"].object
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_move_to_index(modifier="Armature", index=0)
    ob.data.shade_smooth()
    return ob

# ---------------------------------------------------------------- rigid equipment
def bone_parent(ob, rig, bone):
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = mw

def hard_hat(name, mat, head_top, eye_c, M):
    """Type-1 style hard hat with a short front peak and a centre ridge. Built at rest, parent to 'head'."""
    bm = bmesh.new()
    seg, rings = 48, 16
    ax, ay, az = 0.112, 0.138, 0.118           # outer shell semi-axes
    base = Vector((0.0, eye_c.y + 0.065, 0.0))
    zb = head_top - 0.100                       # rim height at the shell centre
    rows = []
    for r in range(rings + 1):
        t = r / rings * (math.pi / 2)
        row = []
        for s in range(seg):
            a = s / seg * 2 * math.pi
            x = ax * math.cos(t) * math.sin(a); y = -ay * math.cos(t) * math.cos(a)
            ridge = 0.006 * math.exp(-(x / 0.012) ** 2) * math.sin(t) ** 0.5
            z = az * math.sin(t) + ridge
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for r in range(rings):
        for s in range(seg):
            bm.faces.new((rows[r][s], rows[r][(s + 1) % seg], rows[r + 1][(s + 1) % seg], rows[r + 1][s]))
    top = bm.verts.new((0, 0, az + 0.004)); [bm.faces.new((rows[-1][s], rows[-1][(s + 1) % seg], top)) for s in range(seg)]
    # brim: a narrow lip all round, a longer peak at the front
    brim = []
    for s in range(seg):
        a = s / seg * 2 * math.pi
        front = max(0.0, math.cos(a)) ** 3
        ext = 0.010 + 0.050 * front
        x = (ax + ext) * math.sin(a); y = -(ay + ext) * math.cos(a)
        brim.append(bm.verts.new((x, y, -0.008 - 0.004 * front)))
    for s in range(seg):
        bm.faces.new((brim[s], brim[(s + 1) % seg], rows[0][(s + 1) % seg], rows[0][s]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat); me.shade_smooth()
    s = ob.modifiers.new("Shell", "SOLIDIFY"); s.thickness = 0.004; s.offset = -1
    d = ob.modifiers.new("Smooth", "SUBSURF"); d.levels = 1; d.render_levels = 2
    ob.location = (0.0, base.y, zb)
    ob.rotation_euler = (math.radians(-6), 0, 0)      # tilted slightly forward like a worn hat
    # harness band inside (visible at the sides)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.098, minor_radius=0.006, location=(0, base.y + 0.004, zb + 0.012))
    band = bpy.context.object; band.name = name + "_Harness"; band.scale = (0.88, 1.06, 0.6)
    band.data.materials.append(M["strap"])
    return [ob, band]

def glasses(name, eye_c, lens_mat, frame_mat):
    """Wrap-around safety glasses: a curved lens band and two temples."""
    cy = eye_c.y + 0.085; r = 0.098
    bm = bmesh.new(); n = 28; prev = None
    rows = []
    for i in range(n + 1):
        a = math.radians(-68 + 136 * i / n)
        x = r * math.sin(a); y = cy - r * math.cos(a)
        h = 0.021 - 0.006 * abs(math.sin(a))
        rows.append((bm.verts.new((x, y, eye_c.z - h + 0.002)), bm.verts.new((x, y, eye_c.z + h * 0.95 + 0.004))))
    for i in range(n):
        bm.faces.new((rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    lens = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(lens)
    me.materials.append(lens_mat); me.shade_smooth()
    s = lens.modifiers.new("T", "SOLIDIFY"); s.thickness = 0.002
    objs = [lens]
    # temples: from the lens ends straight back along the side of the head to the ears
    for sgn in (1, -1):
        a = math.radians(68)
        p0 = Vector((sgn * r * math.sin(a), cy - r * math.cos(a), eye_c.z + 0.010))
        p1 = Vector((sgn * 0.079, eye_c.y + 0.100, eye_c.z + 0.004))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0022, depth=(p1 - p0).length, vertices=8, location=(p0 + p1) / 2)
        t = bpy.context.object; t.name = name + "_temple"
        t.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
        t.scale = (1.0, 2.5, 1.0); t.data.materials.append(frame_mat); objs.append(t)
    return objs

def baton(name, M):
    """Traffic light baton: black handle 0.13 m, glowing orange-red tube 0.36 m, along +Z from the grip centre."""
    objs = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=0.13, vertices=24, location=(0, 0, 0.0))
    h = bpy.context.object; h.name = name + "_handle"; h.data.materials.append(M["baton_handle"]); objs.append(h)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.016, depth=0.36, vertices=24, location=(0, 0, 0.065 + 0.18))
    t = bpy.context.object; t.name = name + "_light"; t.data.materials.append(M["baton_light"]); objs.append(t)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, segments=24, ring_count=8, location=(0, 0, 0.065 + 0.36))
    c = bpy.context.object; c.name = name + "_tip"; c.scale = (1, 1, 0.6); c.data.materials.append(M["baton_light"]); objs.append(c)
    for o in objs: o.data.shade_smooth()
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    for o in objs: o.parent = root
    return root, objs
