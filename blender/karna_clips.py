"""Karna v1 animation clips: Idle, Aim, Shoot, Hit, Death.

Poses are set in world space (armature space) and then keyed, so the numbers read
like an animator's notes: where the hand is, where the bow points.
Each action becomes one NLA track, and the glTF exporter writes one animation per
track with the track's name.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from karna_core import *  # noqa: F401,F403

CLIPS = ("Idle", "Aim", "Shoot", "Hit", "Death")
FPS = 24
KEYED = ["root", "pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "Head",
         "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l",
         "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r",
         "thigh_l", "calf_l", "foot_l", "thigh_r", "calf_r", "foot_r", "prop_arrow"]

scene.render.fps = FPS


def wmat(name):
    return arm.matrix_world @ arm.pose.bones[name].matrix


def whead(name):
    bpy.context.view_layer.update()
    return wmat(name).translation.copy()


def reset_pose():
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def point_bone(name, direction):
    """Turn a bone so it points along a world direction (minimal twist)."""
    pb = arm.pose.bones[name]
    bpy.context.view_layer.update()
    cur = arm.matrix_world @ pb.matrix
    head = cur.translation.copy()
    cur_dir = (arm.matrix_world @ pb.tail) - (arm.matrix_world @ pb.head)
    if cur_dir.length < 1e-8:
        return
    rot = cur_dir.normalized().rotation_difference(Vector(direction).normalized())
    newm = Matrix.Translation(head) @ rot.to_matrix().to_4x4() @ Matrix.Translation(-head) @ cur
    pb.matrix = arm.matrix_world.inverted() @ newm
    bpy.context.view_layer.update()


def rotate_bone(name, axis, angle):
    pb = arm.pose.bones[name]
    bpy.context.view_layer.update()
    cur = arm.matrix_world @ pb.matrix
    head = cur.translation.copy()
    rot = Matrix.Rotation(angle, 4, Vector(axis).normalized())
    newm = Matrix.Translation(head) @ rot @ Matrix.Translation(-head) @ cur
    pb.matrix = arm.matrix_world.inverted() @ newm
    bpy.context.view_layer.update()


def shift_bone(name, delta):
    pb = arm.pose.bones[name]
    bpy.context.view_layer.update()
    m = arm.matrix_world @ pb.matrix
    m.translation = m.translation + Vector(delta)
    pb.matrix = arm.matrix_world.inverted() @ m
    bpy.context.view_layer.update()


def rotate_about(name, axis, angle, pivot):
    """Rotate a bone about a world pivot, not about its own head."""
    bpy.context.view_layer.update()
    head = (arm.matrix_world @ arm.pose.bones[name].matrix).translation.copy()
    R = Matrix.Rotation(angle, 3, Vector(axis).normalized())
    rotate_bone(name, axis, angle)
    p = Vector(pivot)
    shift_bone(name, (p - head) - R @ (p - head))


def lowest_z():
    """Lowest world vertex of the posed figure."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    lo = 1e9
    for o in scene.objects:
        if o.type != "MESH" or o.name == "GroundPlane":
            continue
        eo = o.evaluated_get(dg)
        me = eo.to_mesh()
        mw = eo.matrix_world
        for v in me.vertices:
            z = (mw @ v.co).z
            if z < lo:
                lo = z
        eo.to_mesh_clear()
    return lo


def ground_root(clear=0.006):
    """Set the root height so the lowest point of the body just touches the floor."""
    lo = lowest_z()
    shift_bone("root", (0.0, 0.0, clear - lo))


def ik_chain(b_upper, b_lower, target, pole):
    """Two-bone solve: put the hand at target, elbow toward pole."""
    S = whead(b_upper)
    L1 = arm.data.bones[b_upper].length
    L2 = arm.data.bones[b_lower].length
    d = Vector(target) - S
    dist = min(d.length, L1 + L2 - 0.004)
    dist = max(dist, abs(L1 - L2) + 0.004)
    u = d.normalized()
    a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(0.0, L1 * L1 - a * a))
    p = Vector(pole)
    p = p - u * p.dot(u)
    if p.length < 1e-6:
        p = u.cross(Vector((0, 1, 0)))
    p.normalize()
    elbow = S + u * a + p * h
    point_bone(b_upper, elbow - S)
    E = whead(b_lower)
    point_bone(b_lower, Vector(target) - E)
    bpy.context.view_layer.update()


def hand_holds_bow(name, direction):
    """Point the hand along `direction` and roll it so the held bow stays upright."""
    pb = arm.pose.bones[name]
    bpy.context.view_layer.update()
    head = whead(name)
    bone = arm.data.bones[name]
    rest_mat = (arm.matrix_world @ bone.matrix_local).to_3x3()
    q0 = Vector(bone.y_axis).rotation_difference(Vector(direction).normalized())
    best, best_phi = -2.0, 0.0
    for i in range(72):
        phi = 2 * math.pi * i / 72
        R = Matrix.Rotation(phi, 3, Vector(direction).normalized()) @ q0.to_matrix()
        d = (R @ Vector((0, 0, 1))).dot(Vector((0, 0, 1)))
        if d > best:
            best, best_phi = d, phi
    R = Matrix.Rotation(best_phi, 3, Vector(direction).normalized()) @ q0.to_matrix()
    m = (R @ rest_mat).to_4x4()
    m.translation = head
    pb.matrix = arm.matrix_world.inverted() @ m
    bpy.context.view_layer.update()


def arrow(scale):
    arm.pose.bones["prop_arrow"].scale = (scale, scale, scale)
    bpy.context.view_layer.update()


def key_all(frame):
    for name in KEYED:
        pb = arm.pose.bones.get(name)
        if pb is None:
            continue
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)
        pb.keyframe_insert("scale", frame=frame)


# ---------------------------------------------------------------- named poses
def pose_idle(breath=0.0):
    spine = Vector((0.0, -0.045 - 0.02 * breath, 1.0))
    point_bone("spine_01", spine)
    point_bone("spine_02", Vector((0.0, -0.03 - 0.03 * breath, 1.0)))
    point_bone("spine_03", Vector((0.0, 0.02 - 0.02 * breath, 1.0)))
    point_bone("neck_01", Vector((0.0, 0.01, 1.0)))
    if breath:
        shift_bone("pelvis", (0.0, 0.0, 0.004 * breath))
    # arms hang with a slight, heavy bend
    for sx, side in ((1.0, "l"), (-1.0, "r")):
        point_bone("upperarm_" + side, Vector((sx * 0.20, -0.05, -1.0)))
        point_bone("lowerarm_" + side, Vector((sx * 0.10, -0.28, -0.96)))
        point_bone("hand_" + side, Vector((sx * 0.08, -0.30, -0.95)))


def aim_targets():
    """Bow hand out in front, string hand at the cheek."""
    hl = whead("upperarm_l")
    hand_l = hl + Vector((0.10, -0.54, 0.02))
    face = whead("Head")
    hand_r = Vector((-0.035, face.y - 0.10, face.z + 0.005))
    return hand_l, hand_r


def pose_aim(draw=1.0, settle=0.0):
    # torso opens to the left, the bow side, like a standing archer
    shift_bone("pelvis", (0.0, 0.0, -0.006))
    point_bone("spine_01", Vector((0.0, -0.10, 1.0)))
    point_bone("spine_02", Vector((0.06, -0.06, 1.0)))
    point_bone("spine_03", Vector((0.10, 0.02, 1.0)))
    point_bone("neck_01", Vector((0.02, -0.12, 1.0)))
    point_bone("Head", Vector((0.0, -0.20, 1.0)))

    hand_l, hand_r = aim_targets()
    ik_chain("upperarm_l", "lowerarm_l", hand_l, (0.35, 0.35, -1.0))
    hand_holds_bow("hand_l", Vector((0.05, -1.0, 0.0)))
    ik_chain("upperarm_r", "lowerarm_r", hand_r, (-1.0, 0.30, 0.55))
    point_bone("hand_r", Vector((-0.10, 0.55, 0.20)))
    arrow(1.0)


def pose_shoot_back():
    """Release: the string hand snaps back past the ear."""
    shift_bone("pelvis", (0.0, 0.006, -0.004))
    point_bone("spine_01", Vector((0.0, -0.04, 1.0)))
    point_bone("spine_02", Vector((0.02, 0.02, 1.0)))
    point_bone("spine_03", Vector((0.06, 0.06, 1.0)))
    point_bone("neck_01", Vector((0.0, -0.06, 1.0)))
    point_bone("Head", Vector((0.0, -0.14, 1.0)))

    hand_l, _ = aim_targets()
    hand_l = hand_l + Vector((0.0, 0.035, 0.015))
    ik_chain("upperarm_l", "lowerarm_l", hand_l, (0.35, 0.35, -1.0))
    hand_holds_bow("hand_l", Vector((0.05, -1.0, 0.0)))
    # right arm flung back and open
    sh = whead("upperarm_r")
    hand_r = sh + Vector((-0.10, 0.34, 0.10))
    ik_chain("upperarm_r", "lowerarm_r", hand_r, (-1.0, 0.1, 0.35))
    point_bone("hand_r", Vector((-0.25, 0.90, 0.20)))
    arrow(0.0)


def pose_hit(amount=1.0):
    point_bone("spine_01", Vector((0.0, 0.16 * amount, 1.0)))
    point_bone("spine_02", Vector((0.05 * amount, 0.20 * amount, 1.0)))
    point_bone("spine_03", Vector((0.04 * amount, 0.10 * amount, 1.0)))
    point_bone("neck_01", Vector((0.0, 0.10 * amount, 1.0)))
    point_bone("Head", Vector((0.0, 0.22 * amount, 1.0)))
    shift_bone("pelvis", (0.0, 0.035 * amount, -0.030 * amount))
    for sx, side in ((1.0, "l"), (-1.0, "r")):
        point_bone("upperarm_" + side, Vector((sx * 0.45, 0.30 * amount, -1.0)))
        point_bone("lowerarm_" + side, Vector((sx * 0.30, -0.45, -0.85)))
        point_bone("hand_" + side, Vector((sx * 0.20, -0.50, -0.80)))


def pose_death(step):
    """0..1 down the fall: stagger, knees fold and hips drop, then over onto his right
    side, torso horizontal on the floor with the bow arm out."""
    arrow(0.0)
    feet = (whead("foot_l"), whead("foot_r"))

    if step <= 0.30:
        # 1. stagger back, arms thrown out
        k = step / 0.30
        shift_bone("root", (0.0, 0.04 * k, -0.02 * k))
        point_bone("spine_01", Vector((0.0, 0.34 * k, 1.0)))
        point_bone("spine_02", Vector((0.03 * k, 0.30 * k, 1.0)))
        point_bone("spine_03", Vector((0.05 * k, 0.18 * k, 1.0)))
        point_bone("neck_01", Vector((0.0, 0.18 * k, 1.0)))
        point_bone("Head", Vector((0.0, 0.36 * k, 1.0)))
        for sx, side in ((1.0, "l"), (-1.0, "r")):
            point_bone("upperarm_" + side, Vector((sx * 0.70, 0.15, -0.55)))
            point_bone("lowerarm_" + side, Vector((sx * 0.55, -0.35, -0.65)))
            point_bone("hand_" + side, Vector((sx * 0.45, -0.55, -0.60)))
        ik_chain("thigh_l", "calf_l", feet[0], (0.5, -0.9, 0.2))
        ik_chain("thigh_r", "calf_r", feet[1], (-0.5, -0.9, 0.2))
        return

    if step <= 0.55:
        # 2. the knees give out: hips drop into a kneel, the chest folds forward
        k = (step - 0.30) / 0.25
        e = k * k * (3.0 - 2.0 * k)
        shift_bone("root", (0.0, 0.04 + 0.03 * e, -0.02 - 0.40 * e))
        point_bone("spine_01", Vector((0.0, 0.10 - 0.30 * e, 1.0)))
        point_bone("spine_02", Vector((0.0, 0.08 - 0.26 * e, 1.0)))
        point_bone("spine_03", Vector((0.02, 0.06 - 0.12 * e, 1.0)))
        point_bone("neck_01", Vector((0.0, 0.04 + 0.10 * e, 1.0)))
        point_bone("Head", Vector((0.0, -0.10 + 0.20 * e, 1.0)))
        for sx, side in ((1.0, "l"), (-1.0, "r")):
            point_bone("upperarm_" + side, Vector((sx * 0.62, -0.12, -0.78)))
            point_bone("lowerarm_" + side, Vector((sx * 0.30, -0.58, -0.76)))
            point_bone("hand_" + side, Vector((sx * 0.24, -0.70, -0.68)))
        ik_chain("thigh_l", "calf_l", feet[0], (0.45, -0.8, 0.3))
        ik_chain("thigh_r", "calf_r", feet[1], (-0.45, -0.8, 0.3))
        return

    # 3. pitch forward and roll onto the right side, limbs on the floor
    k = min(1.0, (step - 0.55) / 0.45)
    e = k * k * (3.0 - 2.0 * k)
    shift_bone("root", (0.0, 0.05, -0.02))
    rotate_bone("root", (1, 0, 0), math.radians(84) * e)
    rotate_about("root", (0, 1, 0), math.radians(-14) * e, (0.0, -0.85, 0.14))
    # bring the hips down to the floor, so the body rests instead of floating
    shift_bone("root", (0.0, 0.0, (0.33 - 0.13 * e) - whead("pelvis").z))
    # torso flat, head turned so one cheek is down
    point_bone("spine_01", Vector((0.0, -0.97, 0.08)))
    point_bone("spine_02", Vector((0.0, -0.98, 0.02)))
    point_bone("neck_01", Vector((0.12, -0.96, 0.02)))
    point_bone("Head", Vector((0.34, -0.94, 0.06)))
    # both arms fall out to the sides, the bow arm first
    for sx, side in ((1.0, "l"), (-1.0, "r")):
        point_bone("upperarm_" + side, Vector((sx * 0.84, -0.40, -0.36)))
        point_bone("lowerarm_" + side, Vector((sx * 0.66, -0.64, -0.40)))
        point_bone("hand_" + side, Vector((sx * 0.55, -0.80, -0.26)))
    # knees fold under the body, feet on the floor
    p = whead("pelvis")
    for sx, side in ((1.0, "l"), (-1.0, "r")):
        f = whead("foot_" + side)
        tgt = Vector((p.x + sx * 0.17, p.y + 0.42 * (f.y - p.y), 0.075))
        ik_chain("thigh_" + side, "calf_" + side, tgt, (sx * 0.7, 0.4, 0.7))
    ground_root(0.008)
    bpy.context.view_layer.update()


# ---------------------------------------------------------------- actions
def make_action(name, keys):
    ad = arm.animation_data or arm.animation_data_create()
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    ad.action = act
    for frame, fn in keys:
        scene.frame_set(int(frame))
        reset_pose()
        arrow(0.0)
        fn()
        key_all(int(frame))
    ad.action = None
    log("action", name, "frames", [k[0] for k in keys])
    return act


def build_clips():
    scene.frame_start = 1
    actions = {}
    actions["Idle"] = make_action("Idle", [
        (1, lambda: pose_idle(0.0)),
        (13, lambda: pose_idle(0.6)),
        (25, lambda: pose_idle(1.0)),
        (37, lambda: pose_idle(0.5)),
        (49, lambda: pose_idle(0.0)),
    ])
    actions["Aim"] = make_action("Aim", [
        (1, lambda: pose_aim()),
        (13, lambda: pose_aim(settle=1.0)),
        (25, lambda: pose_aim()),
    ])
    actions["Shoot"] = make_action("Shoot", [
        (1, lambda: pose_aim()),
        (3, lambda: pose_shoot_back()),
        (9, lambda: pose_shoot_back()),
        (15, lambda: pose_idle(0.2)),
    ])
    actions["Hit"] = make_action("Hit", [
        (1, lambda: pose_idle(0.0)),
        (3, lambda: pose_hit(1.0)),
        (8, lambda: pose_hit(0.35)),
        (15, lambda: pose_idle(0.0)),
    ])
    actions["Death"] = make_action("Death", [
        (1, lambda: pose_idle(0.0)),
        (4, lambda: pose_death(0.30)),
        (9, lambda: pose_death(0.55)),
        (16, lambda: pose_death(0.85)),
        (22, lambda: pose_death(1.0)),
        (56, lambda: pose_death(1.0)),
    ])
    scene.frame_end = 56
    return actions


def show_clip(actions, name, frame):
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = actions[name]
    scene.frame_set(int(frame))
    bpy.context.view_layer.update()


def clear_clip():
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = None
    reset_pose()


def to_nla(actions):
    """One NLA track per clip; the track name becomes the glTF animation name."""
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    for name in CLIPS:
        act = actions[name]
        track = ad.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, int(act.frame_range[0]), act)
        strip.name = name
        track.mute = False
    log("nla tracks", [t.name for t in ad.nla_tracks])
