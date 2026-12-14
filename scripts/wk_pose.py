"""Poses for the three worker roles (armature space: worker faces -Y, +X is the worker's left)."""
import bpy, math
from mathutils import Vector, Quaternion, Matrix
from wk_body import aim, rotate_world, bend

palm_local_cache = {}
FINGERS = ["thumb", "index", "middle", "ring", "pinky"]

def reset(rig):
    for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
    bpy.context.view_layer.update()

def palm_local(rig, s):
    """Palm normal in hand-bone local coordinates, measured from the flexion of the middle finger at rest."""
    reset(rig)
    t0 = rig.pose.bones["middle_03_" + s].tail.copy()
    for n in ("middle_01_", "middle_02_", "middle_03_"): bend(rig, n + s, (1, 0, 0), 25)
    d = rig.pose.bones["middle_03_" + s].tail - t0
    reset(rig)
    hb = rig.pose.bones["hand_" + s]
    M = hb.matrix.to_3x3()
    ax = M.col[1].normalized()
    d = (d - ax * d.dot(ax)).normalized()
    return M.inverted() @ d

def set_hand(rig, s, direction, palm, palmL):
    """Aim the hand along `direction` and turn it so its palm faces `palm` (armature space).
    The turn is shared with the forearm (pronation) to avoid a twisted wrist."""
    aim(rig, "hand_" + s, direction)
    bpy.context.view_layer.update()
    hb = rig.pose.bones["hand_" + s]
    ax = (hb.tail - hb.head).normalized()
    cur = (hb.matrix.to_3x3() @ palmL); cur = (cur - ax * cur.dot(ax)).normalized()
    want = Vector(palm); want = (want - ax * want.dot(ax)).normalized()
    ang = math.atan2(cur.cross(want).dot(ax), cur.dot(want))
    fa = rig.pose.bones["lowerarm_" + s]
    fax = (fa.tail - fa.head).normalized()
    rotate_world(rig, "lowerarm_" + s, Quaternion(fax, ang * 0.6))
    # re-aim (forearm turn moved the hand) and finish the turn on the hand
    aim(rig, "hand_" + s, direction)
    hb = rig.pose.bones["hand_" + s]; ax = (hb.tail - hb.head).normalized()
    cur = (hb.matrix.to_3x3() @ palmL); cur = (cur - ax * cur.dot(ax)).normalized()
    ang = math.atan2(cur.cross(want).dot(ax), cur.dot(want))
    rotate_world(rig, "hand_" + s, Quaternion(ax, ang))

def fingers(rig, s, curl, spread=0.0, thumb=None):
    """curl: degrees per joint for index..pinky (list of 3 or a number); thumb: (j1, j2, j3) degrees."""
    c = curl if isinstance(curl, (list, tuple)) else (curl, curl * 1.1, curl * 0.8)
    for i, f in enumerate(FINGERS[1:]):
        for j in range(3):
            extra = (i * 4.0 if j == 0 and c[0] > 40 else 0.0)   # outer fingers curl a little more in a fist
            bend(rig, "%s_0%d_%s" % (f, j + 1, s), (1, 0, 0), c[j] + extra)
        if spread:
            bend(rig, "%s_01_%s" % (f, s), (0, 0, 1), (i - 1.5) * spread * (1 if s == "l" else -1))
    if thumb:
        for j in range(3): bend(rig, "thumb_0%d_%s" % (j + 1, s), (1, 0, 0), thumb[j])

def side(s, v):
    """Mirror an armature-space vector given for the LEFT side to side s."""
    return Vector(v) if s == "l" else Vector((-v[0], v[1], v[2]))

def leg(rig, s, thigh, calf, foot):
    aim(rig, "thigh_" + s, thigh); aim(rig, "calf_" + s, calf); aim(rig, "foot_" + s, foot)

def pose_role(rig, role):
    reset(rig)
    PL = {s: palm_local(rig, s) for s in "lr"}
    palm_local_cache.update(PL)
    sp = lambda n, q: rotate_world(rig, n, q)
    if role == 1:   # walking toward the viewer: right leg forward, left arm forward
        leg(rig, "r", (-0.02, -0.30, -0.95), (-0.01, -0.12, -0.99), (0.0, -0.80, -0.60))
        rotate_world(rig, "foot_r", Quaternion(Vector((1, 0, 0)), math.radians(-0)))
        leg(rig, "l", (0.015, 0.22, -0.97), (0.0, 0.55, -0.83), (0.0, -0.55, -0.83))
        aim(rig, "ball_l", (0.0, -0.98, 0.18))
        sp("spine_01", Quaternion(Vector((0, 0, 1)), math.radians(-4)))
        aim(rig, "upperarm_l", (0.17, -0.30, -0.94)); aim(rig, "lowerarm_l", (0.10, -0.55, -0.83))
        aim(rig, "upperarm_r", (-0.18, 0.28, -0.94)); aim(rig, "lowerarm_r", (-0.12, 0.05, -0.99))
        for s, d in (("l", (0.06, -0.6, -0.8)), ("r", (-0.06, 0.05, -1.0))):
            set_hand(rig, s, d, side(s, (-1, 0.0, 0.0)), PL[s])
            fingers(rig, s, (18, 22, 12), thumb=(5, 8, 6))
        sp("neck_01", Quaternion(Vector((1, 0, 0)), math.radians(4)))
    elif role == 2:  # guide: right arm straight out to the side, palm down; left hand raised, palm forward (stop)
        leg(rig, "l", (0.07, 0.0, -1.0), (0.03, 0.0, -1.0), (0.03, -0.89, -0.46))
        leg(rig, "r", (-0.07, 0.0, -1.0), (-0.03, 0.0, -1.0), (-0.03, -0.89, -0.46))
        aim(rig, "upperarm_r", (-1.0, -0.06, 0.02)); aim(rig, "lowerarm_r", (-1.0, -0.08, 0.02))
        set_hand(rig, "r", (-1.0, -0.08, -0.02), (0, 0, -1), PL["r"])
        fingers(rig, "r", (6, 8, 4), spread=2, thumb=(0, 4, 4))
        aim(rig, "upperarm_l", (0.42, -0.12, -0.90)); aim(rig, "lowerarm_l", (0.06, -0.22, 0.97))
        set_hand(rig, "l", (0.0, -0.05, 1.0), (0, -1, 0), PL["l"])
        rotate_world(rig, "hand_l", Quaternion(Vector((1, 0, 0)), math.radians(-12)))   # wrist slightly back
        fingers(rig, "l", (2, 3, 2), spread=4, thumb=(-8, 0, 0))
        sp("neck_01", Quaternion(Vector((0, 0, 1)), math.radians(0)))
    elif role == 3:  # signal person: both arms raised overhead, a light baton in each fist
        leg(rig, "l", (0.08, 0.0, -1.0), (0.04, 0.0, -1.0), (0.03, -0.89, -0.46))
        leg(rig, "r", (-0.08, 0.0, -1.0), (-0.04, 0.0, -1.0), (-0.03, -0.89, -0.46))
        for s in "lr":
            aim(rig, "clavicle_" + s, side(s, (0.95, 0.02, 0.30)))
            aim(rig, "upperarm_" + s, side(s, (0.42, -0.05, 0.91))); aim(rig, "lowerarm_" + s, side(s, (0.10, -0.12, 0.99)))
            set_hand(rig, s, side(s, (0.05, -0.12, 0.99)), side(s, (-1, 0.15, 0)), PL[s])
            fingers(rig, s, (75, 85, 60), thumb=(25, 30, 25))
    bpy.context.view_layer.update()
