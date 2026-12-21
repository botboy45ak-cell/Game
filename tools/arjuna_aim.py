"""
Arjuna v10 Aim: one clip, "Aim", written to a NEW file assets/characters/arjuna_v10.glb.
arjuna_v9.glb is read only and is not changed.

Pose (held for the whole clip, frame 1 and the last frame are identical):
  - bow arm (character's left, +X): straight out in front at shoulder height, bow hand on the aim line.
  - string hand (character's right, -X): drawn back to the cheek, elbow out and down (two-bone solve).
  - head and neck turned a little toward the aim line.

Only the arm bones and the neck and head bones are keyed. Everything else (legs, torso root, spine,
clavicles, kilt and skirt bones) is never touched, so nothing else can fly out.

Clip: 24 fps, frames 1..30 = 1.21 s.
Renders: design/renders/arjuna_v10_aim_front.png and arjuna_v10_aim_side.png (side = the character's right).

Run: python tools/arjuna_aim.py   (headless Blender via bpy, run in CI).
"""
import math
import os
import sys
import traceback

import bpy
from mathutils import Matrix, Vector

SRC = "assets/characters/arjuna_v9.glb"      # read only
GLB = "assets/characters/arjuna_v10.glb"
OUT = "design/renders"
FPS = 24
HOLD = 29                                    # frame 1 .. frame 30 = 1.21 s
os.makedirs(OUT, exist_ok=True)


def log(*a):
    print("[arjuna-aim]", *a, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(SRC))
scene = bpy.context.scene
arm = next(o for o in scene.objects if o.type == "ARMATURE")
meshes = [o for o in scene.objects if o.type == "MESH"]
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
if arm.animation_data is not None:
    arm.animation_data.action = None
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
for pb in arm.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()


# ---- armour that is bound to the arms by the base rig: torso plate, sash and hip band. Their arm weights
# move to the pelvis, which the aim never moves, so they stay on the torso. The shoulder pads (GorgetBase,
# and the top of Gorget_trim), the body skin and the bow keep their arm weights.
FIX_TORSO = ("Gorget", "Gorget_trim")       # only the parts below the shoulder line
FIX_ALL = ("Sash", "KneeBand_-1")           # every arm-weighted vertex
BODY = "SuperHero_Male"                     # base body: its hip and trouser region picks up arm weight


def fix_armour_weights():
    rest = bn("pelvis")
    arm_names = set()
    for side in ("l", "r"):
        arm_names.update(ARM[side])
    for o in meshes:
        if o.name not in FIX_TORSO + FIX_ALL + (BODY,):
            continue
        g_rest = o.vertex_groups.get(rest) or o.vertex_groups.new(name=rest)
        moved = 0
        for v in o.data.vertices:
            arm_w = [(g.group, g.weight) for g in v.groups if o.vertex_groups[g.group].name in arm_names]
            if not arm_w:
                continue
            wp = o.matrix_world @ v.co
            if o.name in FIX_TORSO and abs(wp.x) > 0.20 and wp.z > 1.38:
                continue                              # shoulder pad region stays on the arm
            if o.name == BODY and not (wp.z < 1.36 and abs(wp.x) < 0.18):
                continue                              # body: only the hip and trouser region, not the arm skin
            total = sum(w for _, w in arm_w)
            for gi, _ in arm_w:
                o.vertex_groups[gi].remove([v.index])
            g_rest.add([v.index], min(1.0, total), "ADD")
            moved += 1
        log(f"armour {o.name}: {moved} vertices moved from the arms to {rest}")


def stats(objs):
    n = sum(len(o.data.vertices) for o in objs)
    return n


log("vertices before", stats(meshes), "meshes", len(meshes))


def bn(name):
    b = arm.data.bones.get(name)
    if b is not None:
        return b.name
    for b in arm.data.bones:
        if name.lower() in b.name.lower():
            return b.name
    raise SystemExit("missing bone " + name)


ARM = {side: (bn(f"upperarm_{side}"), bn(f"lowerarm_{side}"), bn(f"hand_{side}")) for side in ("l", "r")}
NECK, HEAD = bn("neck_01"), bn("Head")
ALL = list(ARM["l"]) + list(ARM["r"]) + [NECK, HEAD]
log("keyed bones", ALL)

# character's left is +X (bow side); the bow hand must be on +X
assert arm.data.bones[ARM["l"][0]].head_local.x > 0, "bow arm is not on +X"

fix_armour_weights()

# ---- aim targets (metres, the same space as the v9 clips)
FWD = Vector((0.10, -1.0, 0.0)).normalized()  # in front of him (-Y), a little toward his left
CHEEK = (-0.10, -0.10, 1.60)                  # string hand at the cheek
POLE_R = (-1.0, 0.25, -0.60)                  # string elbow goes out, back and down
NECK_YAW = math.radians(4)                    # head turned toward the aim line (+X from facing -Y)
HEAD_YAW = math.radians(6)


def turn(pb, direction):
    cur = arm.matrix_world @ pb.matrix
    head = cur.translation.copy()
    cur_dir = ((arm.matrix_world @ pb.tail) - (arm.matrix_world @ pb.head)).normalized()
    rot = cur_dir.rotation_difference(Vector(direction).normalized()).to_matrix().to_4x4()
    newm = Matrix.Translation(head) @ rot @ Matrix.Translation(-head) @ cur
    pb.matrix = arm.matrix_world.inverted() @ newm
    bpy.context.view_layer.update()


def yaw(pb, angle):
    cur = arm.matrix_world @ pb.matrix
    head = cur.translation.copy()
    newm = Matrix.Translation(head) @ Matrix.Rotation(angle, 4, "Z") @ Matrix.Translation(-head) @ cur
    pb.matrix = arm.matrix_world.inverted() @ newm
    bpy.context.view_layer.update()


def ik_arm(side, target, pole):
    """Two-bone solve in world space: world directions for the upper arm, lower arm and hand."""
    up, lo, hd = ARM[side]
    B = arm.data.bones
    S = arm.matrix_world @ B[up].head_local
    L1 = (arm.matrix_world @ B[up].tail_local - S).length
    L2 = (arm.matrix_world @ B[lo].tail_local - arm.matrix_world @ B[lo].head_local).length
    d = Vector(target) - S
    D = min(d.length, (L1 + L2) * 0.999)
    u = d.normalized()
    T = S + u * D
    a = (L1 * L1 - L2 * L2 + D * D) / (2 * D)
    h = math.sqrt(max(L1 * L1 - a * a, 0.0))
    p = Vector(pole)
    pp = (p - p.dot(u) * u).normalized()
    E = S + u * a + pp * h
    upper = (E - S).normalized()
    lower = (T - E).normalized()
    log(f"ik {side}: shoulder {[round(c, 3) for c in S]} hand target {[round(c, 3) for c in T]} "
        f"reach {D:.3f} of {L1 + L2:.3f}")
    return {up: upper, lo: lower, hd: lower}


def apply_aim():
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    yaw(arm.pose.bones[NECK], NECK_YAW)
    yaw(arm.pose.bones[HEAD], HEAD_YAW)
    up, lo, hd = ARM["l"]
    dirs = {up: FWD, lo: FWD, hd: FWD}                       # bow arm: exactly straight, horizontal
    dirs.update(ik_arm("r", CHEEK, POLE_R))                  # string arm: to the cheek
    for name in list(ARM["l"]) + list(ARM["r"]):             # parents first in each chain
        turn(arm.pose.bones[name], dirs[name])


def add_aim():
    if arm.animation_data is None:
        arm.animation_data_create()
    act = bpy.data.actions.new("Aim")
    act.use_fake_user = True
    arm.animation_data.action = act
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    for name in ALL:
        arm.pose.bones[name].rotation_mode = "QUATERNION"
    for f in (1, 1 + HOLD):
        apply_aim()
        for name in ALL:
            arm.pose.bones[name].keyframe_insert("rotation_quaternion", frame=f)
    bpy.ops.object.mode_set(mode="OBJECT")
    act.frame_start = 1
    act.frame_end = 1 + HOLD
    log(f"clip Aim: frames {act.frame_start:.0f}-{act.frame_end:.0f} = {(HOLD + 1) / FPS:.2f} s")
    return act


def check_pose(tag):
    """Measure the aim pose (call after apply_aim)."""
    W = arm.matrix_world
    pbs = arm.pose.bones
    for side in ("l", "r"):
        up, lo, hd = ARM[side]
        S = W @ pbs[up].head
        E = W @ pbs[lo].head
        T = W @ pbs[hd].head
        ang = math.degrees((E - S).normalized().angle((T - E).normalized()))
        log(f"{tag} {side}: elbow bend {ang:.2f} deg (0 = straight), shoulder z {S.z:.3f}, "
            f"elbow {[round(c, 3) for c in E]}, wrist {[round(c, 3) for c in T]}")
    hr = W @ pbs[ARM["r"][2]].head
    log(f"{tag} string hand to cheek: {(hr - Vector(CHEEK)).length * 100:.1f} cm")
    hl = W @ pbs[ARM["l"][2]].head
    log(f"{tag} bow hand height {hl.z:.3f} vs shoulder {(W @ pbs[ARM['l'][0]].head).z:.3f}")
    hd = (W @ pbs[HEAD].tail - W @ pbs[HEAD].head).normalized()
    log(f"{tag} head facing (XY) yaw from -Y: {math.degrees(math.atan2(hd.x, -hd.y)):.1f} deg")
    moved = []
    for pb in arm.pose.bones:
        if pb.name in ALL:
            continue
        if pb.matrix_basis.to_translation().length > 1e-6 or pb.matrix_basis.to_quaternion().angle > 1e-6:
            moved.append(pb.name)
    log(f"{tag} bones outside the aim set that moved: {moved if moved else 'none'}")
    return moved


def clear_groups(o):
    for g in list(o.vertex_groups):
        o.vertex_groups.remove(g)


def bind_all_to(o, bone):
    """Rigid to one bone: every vertex 100% on that bone."""
    clear_groups(o)
    vg = o.vertex_groups.new(name=bone)
    vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")


def skin_to_arm(o):
    """Make o a skinned child of the armature (world placement kept), with an Armature modifier."""
    mw = o.matrix_world.copy()
    o.parent = None
    for v in o.data.vertices:
        v.co = mw @ v.co
    o.matrix_world = Matrix.Identity(4)
    o.parent = arm
    o.parent_type = "OBJECT"
    o.matrix_parent_inverse = arm.matrix_world.inverted()
    if not any(m.type == "ARMATURE" for m in o.modifiers):
        mod = o.modifiers.new("Armature", "ARMATURE")
        mod.object = arm


def bind_bow_to_left_hand():
    """Bow and string move with the left hand. Rest-pose vertices are placed so that, in the aim pose,
    the bow sits upright with its centre on the hand bone. Arrows and quiver stay on the back."""
    apply_aim()
    hb = arm.data.bones[ARM["l"][2]]
    P = arm.pose.bones[ARM["l"][2]].matrix.copy()     # hand, aim pose, armature space
    R = hb.matrix_local.copy()                        # hand, rest, armature space
    P_inv = P.inverted()
    hand_mid = (P @ Vector((0.0, 0.0, 0.0)) + P @ Vector((0.0, hb.length, 0.0))) * 0.5
    bows = [o for o in meshes if o.name in ("Gandiva", "BowString")]
    pts = [o.matrix_world @ v.co for o in bows for v in o.data.vertices]
    C0 = Vector(((min(p.x for p in pts) + max(p.x for p in pts)) / 2,
                 (min(p.y for p in pts) + max(p.y for p in pts)) / 2,
                 (min(p.z for p in pts) + max(p.z for p in pts)) / 2))
    dt = hand_mid - C0
    for o in bows:
        skin_to_arm(o)
        for v in o.data.vertices:
            v.co = R @ P_inv @ (v.co + dt)            # rest position that lands on v + dt in the aim pose
        bind_all_to(o, ARM["l"][2])
        o.data.update()
        log(f"bow: {o.name} bound 100% to {ARM['l'][2]}")
    apply_aim()
    dg = bpy.context.evaluated_depsgraph_get()
    ev_pts = []
    for o in bows:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        ev_pts += [(ev.matrix_world @ v.co).copy() for v in me.vertices]
        ev.to_mesh_clear()
    xs = [p.x for p in ev_pts]; ys = [p.y for p in ev_pts]; zs = [p.z for p in ev_pts]
    dims = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    cen = Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, (max(zs) + min(zs)) / 2))
    log(f"bow in the aim pose: size x {dims[0]:.3f} y {dims[1]:.3f} z {dims[2]:.3f} (upright if z is largest), "
        f"centre {[round(c, 3) for c in cen]}, hand centre {[round(c, 3) for c in hand_mid]}")


def rebind_props():
    sash = [o for o in meshes if o.name == "Sash"]
    for o in sash:
        bind_all_to(o, bn("pelvis"))
        log("Sash: all vertices bound 100% to pelvis (the wedge)")
    bind_bow_to_left_hand()


try:
    add_aim()
    rebind_props()
    apply_aim()
    moved_front = check_pose("pose")
except Exception:
    traceback.print_exc()
    sys.exit(1)

# ---- lights and camera for the stills (removed before export)
world = bpy.data.worlds.new("World")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.58, 0.55, 0.50, 1.0)
bg.inputs["Strength"].default_value = 0.55
scene.world = world
sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 2.1
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(52), 0, math.radians(-32))
bpy.context.collection.objects.link(sun)
rim_data = bpy.data.lights.new("Rim", "AREA")
rim_data.energy = 150
rim_data.size = 2.5
rim = bpy.data.objects.new("Rim", rim_data)
rim.location = (1.4, 2.2, 2.2)
rim.rotation_euler = (math.radians(-115), 0, math.radians(30))
bpy.context.collection.objects.link(rim)
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 48
scene.cycles.use_denoising = True
try:
    scene.view_settings.view_transform = "AgX"
except Exception:
    pass
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x, scene.render.resolution_y = 480, 660
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = 1 + HOLD


def look(loc, target, lens):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens


# the character's right side is -X
VIEWS = {"front": ((0.0, -3.6, 1.15), (0, 0, 1.10)), "side": ((-3.6, 0.0, 1.15), (0, 0, 1.10))}
# ---- diagnostic: how far each mesh moves from rest to the aim pose, and each mesh alone in the side view
def eval_positions():
    dg = bpy.context.evaluated_depsgraph_get()
    out = {}
    for o in meshes:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        out[o.name] = [(ev.matrix_world @ v.co).copy() for v in me.vertices]
        ev.to_mesh_clear()
    return out


for pb in arm.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
rest_pos = eval_positions()
apply_aim()
aim_pos = eval_positions()
rows = []
for o in meshes:
    a, b = rest_pos[o.name], aim_pos[o.name]
    if len(a) != len(b) or not a:
        continue
    d = [(x - y).length for x, y in zip(a, b)]
    rows.append((max(d), sum(1 for q in d if q > 0.10), o.name))
for mx, big, nm in sorted(rows, reverse=True):
    log(f"diag {nm}: max displacement {mx:.3f} m, vertices moved more than 10 cm: {big}")

DIAG = os.path.join(OUT, "arjuna_v10_diag")
os.makedirs(DIAG, exist_ok=True)
scene.render.resolution_x, scene.render.resolution_y = 240, 330
scene.cycles.samples = 8
look((-3.6, 0.0, 1.15), (0, 0, 1.10), 50)
for o in meshes:
    for m in meshes:
        m.hide_render = m is not o
    scene.frame_set(1)
    bpy.context.view_layer.update()
    safe = "".join(c if c.isalnum() else "_" for c in o.name)
    scene.render.filepath = os.path.abspath(os.path.join(DIAG, f"diag_{safe}_side.png"))
    bpy.ops.render.render(write_still=True)
for m in meshes:
    m.hide_render = False
scene.render.resolution_x, scene.render.resolution_y = 480, 660
scene.cycles.samples = 48
log("diag renders written to", DIAG)

scene.frame_set(1)
bpy.context.view_layer.update()
for view, (loc, tgt) in VIEWS.items():
    look(loc, tgt, 50)
    scene.render.filepath = os.path.abspath(os.path.join(OUT, f"arjuna_v10_aim_{view}.png"))
    bpy.ops.render.render(write_still=True)
    log("RENDERED", f"arjuna_v10_aim_{view}.png")

# ---- export: the same model with the Aim clip only
for o in list(scene.objects):
    if o.type in ("LIGHT", "CAMERA"):
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(GLB), export_format="GLB", export_skins=True,
                          export_morph=False, export_animations=True, export_animation_mode="ACTIONS",
                          export_nla_strips=False)
log("EXPORTED", GLB)

# ---- re-import and check: pose at frame 1 and at the last frame must match; other bones must not move
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(GLB))
sc2 = bpy.context.scene
arm2 = next(o for o in sc2.objects if o.type == "ARMATURE")
meshes2 = [o for o in sc2.objects if o.type == "MESH"]
log("vertices after", stats(meshes2), "meshes", len(meshes2))
acts = list(bpy.data.actions)
log("actions:", [(a.name, a.frame_start, a.frame_end) for a in acts])
arm2.animation_data_create()
arm2.animation_data.action = acts[0]


def pose_at(f):
    sc2.frame_set(f)
    bpy.context.view_layer.update()
    return {pb.name: pb.matrix_basis.copy() for pb in arm2.pose.bones}


p1, pmid, plast = pose_at(1), pose_at(15), pose_at(1 + HOLD)
hold = max((p1[n].translation - plast[n].translation).length + (p1[n].to_quaternion().rotation_difference(plast[n].to_quaternion())).angle
           for n in p1)
log(f"first vs last frame, largest difference {hold:.6f} (0 = holds)")
aim2 = set(ALL)
still = [n for n in pmid if n not in aim2 and (pmid[n].translation.length > 1e-5 or pmid[n].to_quaternion().angle > 1e-5)]
log("bones outside the aim set that move in the clip:", still if still else "none")
moving = [n for n in pmid if n in aim2 and pmid[n].to_quaternion().angle > 1e-4]
log("aim bones that move between first and middle frame:", len(moving))
log("DONE")
