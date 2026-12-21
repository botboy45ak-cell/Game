"""
Arjuna v9 clips: draw, release, walk. Adds three actions to the existing assets/characters/arjuna_v9.glb
without changing the model, armour or face. Re-exports the same GLB with the clips, re-imports it to check
clip names and lengths, and renders proof frames at 0, 25, 50, 75 and 100 percent of draw and release
from the front and the side.

Arms use a two-bone solver: the hand goes to a target point, the elbow is placed by a pole direction.
Bone-attached props (bow, shoulder plates and any other part parented to a bone) are skinned 100% to
that bone, so they move with it in the exported clips.

Clips (24 fps, frames start at 1):
  draw     30 frames = 1.25 s   rest -> full draw: bow arm straight out at shoulder height, string hand
                                 drawn to the cheek.
  release  12 frames = 0.50 s   full draw -> string hand opens outward from the cheek, bow arm kicks up,
                                 settle to rest.
  walk     48 frames = 2.00 s   four-step cycle, loops at frame 49, bow arm carried low.

Run: python tools/arjuna_clips.py   (headless Blender via bpy, run in CI).
"""
import math
import os
import sys
import traceback

import bpy
from mathutils import Matrix, Vector

GLB = "assets/characters/arjuna_v9.glb"
OUT = "design/renders"
QUICK = os.environ.get("QUICK") == "1"
FPS = 24
os.makedirs(OUT, exist_ok=True)


def log(*a):
    print("[arjuna-clips]", *a, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(GLB))
scene = bpy.context.scene
arm = next(o for o in scene.objects if o.type == "ARMATURE")
meshes = [o for o in scene.objects if o.type == "MESH"]
for a in list(bpy.data.actions):          # clips from an earlier run must not be carried into the export
    bpy.data.actions.remove(a)


def stats(objs):
    n = sum(len(o.data.vertices) for o in objs)
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return n, [round(c, 4) for c in lo], [round(c, 4) for c in hi]


before = stats(meshes)
log("before: verts", before[0], "min", before[1], "max", before[2], "meshes", len(meshes))
log("armature world translation", [round(c, 4) for c in arm.matrix_world.translation])


def bn(name):
    b = arm.data.bones.get(name)
    if b is not None:
        return b.name
    for b in arm.data.bones:
        if name in b.name.lower():
            return b.name
    raise SystemExit("missing bone " + name)


BONES = [bn(n) for n in ("upperarm_l", "lowerarm_l", "hand_l", "upperarm_r", "lowerarm_r", "hand_r",
                         "thigh_l", "calf_l", "thigh_r", "calf_r")]
log("clip bones", BONES)


# ---- armour and props: give each piece 100% to its nearest arm/hand/leg bone, so the shoulder plates
# follow the arms and the bow follows the bow hand. The body, eyes, face, hair and head pieces keep
# their original weights.
def dist_point_segment(p, a, b):
    ab = b - a
    L2 = ab.length_squared
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, (p - a).dot(ab) / L2))
    return (p - (a + ab * t)).length


HEAD_LIKE = ("head", "neck", "hair", "beard", "brow")
BOW_LIKE = ("gandiva", "bowstring", "string", "arrow", "fletch", "bow")
SKIP_NAMES = ("superhero", "eye", "face", "icosphere")


def reweight_armour():
    segs = [(b.name, arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local) for b in arm.data.bones]
    done = []
    for o in list(scene.objects):
        if o.type != "MESH" or o.name.lower().startswith(SKIP_NAMES):
            continue
        if not any(m.type == "ARMATURE" for m in o.modifiers):
            continue
        # if most of the piece already sits on head/neck bones, leave it alone
        head_hits = 0
        for v in o.data.vertices:
            if v.groups:
                top = max(v.groups, key=lambda g: g.weight)
                if any(k in o.vertex_groups[top.group].name.lower() for k in HEAD_LIKE):
                    head_hits += 1
        if o.data.vertices and head_hits > 0.5 * len(o.data.vertices):
            continue
        for vg in list(o.vertex_groups):
            o.vertex_groups.remove(vg)
        mw = o.matrix_world
        if o.name.lower().startswith(BOW_LIKE) or any(k in o.name.lower() for k in BOW_LIKE):
            vg = o.vertex_groups.new(name=bn("hand_l"))
            vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
            done.append((o.name, "bow hand"))
            continue
        groups = {}
        for v in o.data.vertices:
            p = mw @ v.co
            best = min(((dist_point_segment(p, a, b), name) for name, a, b in segs), key=lambda t: t[0])
            groups.setdefault(best[1], []).append(v.index)
        for name, idx in groups.items():
            vg = o.vertex_groups.new(name=name)
            vg.add(idx, 1.0, "REPLACE")
        done.append((o.name, sorted(groups.keys())))
    for name, info in done:
        log("reweighted", name, "->", info if isinstance(info, str) else info[:3])
    log("armour pieces re-weighted:", len(done))


reweight_armour()


def turn(pb, direction):
    cur = arm.matrix_world @ pb.matrix
    head = cur.translation.copy()
    cur_dir = ((arm.matrix_world @ pb.tail) - (arm.matrix_world @ pb.head)).normalized()
    rot = cur_dir.rotation_difference(Vector(direction).normalized()).to_matrix().to_4x4()
    newm = Matrix.Translation(head) @ rot @ Matrix.Translation(-head) @ cur
    pb.matrix = arm.matrix_world.inverted() @ newm
    bpy.context.view_layer.update()


def ik_arm(side, target, pole):
    """Two-bone solve in world space: returns {bone: world direction} for upper, lower and hand."""
    up, lo, hd = bn(f"upperarm_{side}"), bn(f"lowerarm_{side}"), bn(f"hand_{side}")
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
    return {up: upper, lo: lower, hd: lower}


def arms(tl, pl, tr, pr):
    d = {}
    d.update(ik_arm("l", tl, pl))
    d.update(ik_arm("r", tr, pr))
    return d


def set_pose(dirs):
    """Reset every clip bone to rest, then point the listed bones in order (parents first)."""
    for name in BONES:
        arm.pose.bones[name].matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for name in BONES:
        if name in dirs:
            turn(arm.pose.bones[name], dirs[name])


# ---- targets (world, metres). The character faces -Y; +X is the character's left.
# Bow arm (left): straight out in front, at shoulder height.
# String hand (right): drawn back to the cheek, elbow out and down.
POLE_L = (0.20, 0.0, -1.0)
POLE_R = (-1.0, 0.25, -0.60)
CHEEK = (-0.11, -0.10, 1.60)
BOW_OUT = (0.24, -0.46, 1.40)
SNAP_HAND = (-0.42, 0.02, 1.52)      # string hand opens outward from the cheek
SNAP_BOW = (0.27, -0.36, 1.50)       # bow arm kicks up
SETTLE_L = (0.26, -0.25, 1.25)
SETTLE_R = (-0.36, -0.02, 1.22)
WALK_BOW = (0.23, -0.40, 1.25)
WALK_R_BACK = (-0.24, 0.22, 1.12)
WALK_R_FWD = (-0.24, -0.30, 1.12)

FULL_DRAW = arms(BOW_OUT, POLE_L, CHEEK, POLE_R)
SNAP = arms(SNAP_BOW, POLE_L, SNAP_HAND, POLE_R)
SETTLE = arms(SETTLE_L, POLE_L, SETTLE_R, POLE_R)

LEG_FWD = {"thigh_l": (0.0, -0.50, -0.87), "calf_l": (0.0, -0.10, -1.0),
           "thigh_r": (0.0, 0.45, -0.89), "calf_r": (0.0, 0.25, -0.97)}
LEG_BACK = {"thigh_r": (0.0, -0.50, -0.87), "calf_r": (0.0, -0.10, -1.0),
            "thigh_l": (0.0, 0.45, -0.89), "calf_l": (0.0, 0.25, -0.97)}


def walk_pose(k):
    """k = 0..7 (every 6 frames): 0 and 4 left leg forward, 2 and 6 right leg forward, odd = passing."""
    if k % 2 == 1:
        d = arms(WALK_BOW, POLE_L, WALK_R_BACK, POLE_R)
        d.update({"calf_l": (0.0, 0.2, -0.98), "calf_r": (0.0, 0.2, -0.98)})
        return d
    if k in (0, 4):
        d = arms(WALK_BOW, POLE_L, WALK_R_BACK, POLE_R)
        d.update(LEG_FWD)
    else:
        d = arms(WALK_BOW, POLE_L, WALK_R_FWD, POLE_R)
        d.update(LEG_BACK)
    return d


def add_clip(name, keys, length):
    if arm.animation_data is None:
        arm.animation_data_create()
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    for off, dirs in keys:
        set_pose(dirs)
        f = 1 + off
        for bname in BONES:
            pb = arm.pose.bones[bname]
            pb.rotation_mode = "QUATERNION"
            pb.keyframe_insert("rotation_quaternion", frame=f)
            pb.keyframe_insert("location", frame=f)
        if name == "draw" and off == length:
            hr = arm.matrix_world @ arm.pose.bones[bn("hand_r")].tail
            hl = arm.matrix_world @ arm.pose.bones[bn("hand_l")].tail
            log("full draw: string hand", [round(c, 3) for c in hr], "target cheek", CHEEK)
            log("full draw: bow hand", [round(c, 3) for c in hl], "target", BOW_OUT)
    bpy.ops.object.mode_set(mode="OBJECT")
    act.frame_start = 1
    act.frame_end = 1 + length
    log(f"clip {name}: frames {act.frame_start:.0f}-{act.frame_end:.0f} = {length / FPS:.2f} s")
    return act


scene.render.fps = FPS
scene.frame_start = 1
try:
    add_clip("draw", [(0, {}), (30, FULL_DRAW)], 30)
    add_clip("release", [(0, FULL_DRAW), (3, SNAP), (8, SETTLE), (12, {})], 12)
    add_clip("walk", [(6 * k, walk_pose(k)) for k in range(8)] + [(48, walk_pose(0))], 48)
except Exception:
    traceback.print_exc()
    sys.exit(1)

# ---- lights and camera for the proof renders (removed before export)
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
scene.cycles.samples = 12 if QUICK else 24
scene.cycles.use_denoising = not QUICK
try:
    scene.view_settings.view_transform = "AgX"
except Exception:
    pass
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x, scene.render.resolution_y = (360, 500) if QUICK else (480, 660)


def look(loc, target, lens):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens


VIEWS = {"front": ((0.0, -3.6, 1.15), (0, 0, 1.10)), "side": ((-3.6, 0.0, 1.15), (0, 0, 1.10))}
PCT = {"draw": [(0, 1), (25, 9), (50, 16), (75, 24), (100, 31)],
       "release": [(0, 1), (25, 4), (50, 7), (75, 10), (100, 13)]}


def render_frame(clip, frame, name, view):
    arm.animation_data.action = bpy.data.actions[clip]
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    loc, tgt = VIEWS[view]
    look(loc, tgt, 50)
    scene.render.filepath = os.path.abspath(os.path.join(OUT, name))
    bpy.ops.render.render(write_still=True)
    log("RENDERED", name, "clip", clip, "frame", frame)


for clip in ("draw", "release"):
    for pct, frame in PCT[clip]:
        for view in VIEWS:
            render_frame(clip, frame, f"arjuna_v9_{clip}_p{pct:03d}_{view}.png", view)

# ---- export: same model, now with the clips; no lights, no camera
for o in list(scene.objects):
    if o.type in ("LIGHT", "CAMERA"):
        bpy.data.objects.remove(o, do_unlink=True)
arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=os.path.abspath(GLB), export_format="GLB", export_skins=True,
                          export_morph=False, export_animations=True, export_animation_mode="ACTIONS",
                          export_nla_strips=False)
log("EXPORTED", GLB)

# ---- check: re-import the exported file
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(GLB))
meshes2 = [o for o in bpy.context.scene.objects if o.type == "MESH"]
after = stats(meshes2)
log("after: verts", after[0], "min", after[1], "max", after[2], "meshes", len(meshes2))
for a in bpy.data.actions:
    log(f"animation {a.name}: frames {a.frame_range[0]:.0f}-{a.frame_range[1]:.0f}")
