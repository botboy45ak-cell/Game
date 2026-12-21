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


try:
    add_aim()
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

# ---- re-import and check: one clip, the right name, the first and last pose equal, only aim bones keyed
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(GLB))
arm2 = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
meshes2 = [o for o in bpy.context.scene.objects if o.type == "MESH"]
log("vertices after", stats(meshes2), "meshes", len(meshes2))
acts = list(bpy.data.actions)
log("actions:", [(a.name, a.frame_start, a.frame_end) for a in acts])
for a in acts:
    keyed = set()
    worst = 0.0
    for fc in a.fcurves:
        keyed.add(fc.data_path.split('"')[1] if '"' in fc.data_path else fc.data_path)
        if len(fc.keyframe_points) >= 2:
            worst = max(worst, abs(fc.keyframe_points[0].co[1] - fc.keyframe_points[-1].co[1]))
    log(f"{a.name}: bones keyed {sorted(keyed)}")
    log(f"{a.name}: largest change between first and last key {worst:.6f} (0 = holds)")
    extra = sorted(keyed - set(ALL))
    log(f"{a.name}: keyed bones outside the aim set: {extra if extra else 'none'}")
log("DONE")
