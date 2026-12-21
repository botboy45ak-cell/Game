"""
Arjuna v9 clips: draw, release, walk. Adds three actions to the existing assets/characters/arjuna_v9.glb
without changing the model, armour or face. Re-exports the same GLB with the clips in it, then re-imports
the file to check the vertex count, bounds and clip names, and renders a mid-draw and a release frame.

Clips (24 fps, frames start at 1):
  draw     30 frames = 1.25 s   rest -> full draw. Left arm holds the bow out at shoulder height,
                                 right hand pulls the string back to the cheek.
  release  12 frames = 0.50 s   from full draw: the string hand snaps back and open, the bow arm kicks up,
                                 then both settle to rest.
  walk     48 frames = 2.00 s   four-step cycle (left forward, right forward, left forward, right forward),
                                 loops at frame 49. The bow arm stays up.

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


def stats(objs):
    n = sum(len(o.data.vertices) for o in objs)
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return n, [round(c, 4) for c in lo], [round(c, 4) for c in hi]


before = stats(meshes)
log("before: verts", before[0], "min", before[1], "max", before[2], "meshes", len(meshes))
log("bones", len(arm.data.bones), "animations already in file:", len(bpy.data.actions))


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


def turn(pb, direction):
    """Point a pose bone along a world direction, keeping its joint in place (same method as the builds)."""
    cur = arm.matrix_world @ pb.matrix
    head = cur.translation.copy()
    cur_dir = ((arm.matrix_world @ pb.tail) - (arm.matrix_world @ pb.head)).normalized()
    rot = cur_dir.rotation_difference(Vector(direction).normalized()).to_matrix().to_4x4()
    newm = Matrix.Translation(head) @ rot @ Matrix.Translation(-head) @ cur
    pb.matrix = arm.matrix_world.inverted() @ newm
    bpy.context.view_layer.update()


def set_pose(dirs):
    """Reset every clip bone to rest, then point the listed bones. Unlisted bones stay at rest."""
    for name in BONES:
        pb = arm.pose.bones[name]
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for name in BONES:
        if name in dirs:
            turn(arm.pose.bones[name], dirs[name])


# ---- poses (world directions; the character faces -Y, arms hang along -Z)
FULL_DRAW = {
    "upperarm_l": (0.25, -1.0, 0.05), "lowerarm_l": (0.20, -1.0, 0.00), "hand_l": (0.10, -1.0, 0.00),
    "upperarm_r": (-0.95, 0.20, 0.00), "lowerarm_r": (-0.35, 0.90, 0.10), "hand_r": (-0.05, 0.95, 0.00),
}
SNAP = {  # string hand snaps back and open, bow arm kicks up
    "upperarm_l": (0.25, -0.90, 0.35), "lowerarm_l": (0.20, -0.90, 0.30), "hand_l": (0.10, -0.90, 0.20),
    "upperarm_r": (-1.00, 0.60, -0.20), "lowerarm_r": (-0.90, 0.50, -0.30), "hand_r": (-0.80, 0.30, -0.50),
}
SETTLE = {
    "upperarm_l": (0.20, -0.60, 0.10), "lowerarm_l": (0.15, -0.60, 0.05), "hand_l": (0.10, -0.60, 0.05),
    "upperarm_r": (-0.50, 0.10, -0.70), "lowerarm_r": (-0.40, 0.10, -0.80), "hand_r": (-0.30, 0.00, -0.90),
}
BOW_ARM = {  # bow arm held at the walk
    "upperarm_l": (0.25, -1.0, 0.05), "lowerarm_l": (0.20, -1.0, 0.00), "hand_l": (0.10, -1.0, 0.00),
}
LEG_FWD = {"thigh_l": (0.0, -0.50, -0.87), "calf_l": (0.0, -0.10, -1.0),
           "thigh_r": (0.0, 0.45, -0.89), "calf_r": (0.0, 0.25, -0.97)}
LEG_BACK = {"thigh_r": (0.0, -0.50, -0.87), "calf_r": (0.0, -0.10, -1.0),
            "thigh_l": (0.0, 0.45, -0.89), "calf_l": (0.0, 0.25, -0.97)}
ARM_SWING_BACK = {"upperarm_r": (0.05, 0.20, -0.98), "lowerarm_r": (0.05, 0.15, -0.98)}
ARM_SWING_FWD = {"upperarm_r": (0.05, -0.20, -0.98), "lowerarm_r": (0.05, -0.25, -0.97)}


def walk_pose(k):
    """k = 0..7 (every 6 frames): 0 left forward, 2 right forward, 4 left forward, 6 right forward."""
    d = dict(BOW_ARM)
    if k % 2 == 1:
        d.update({"calf_l": (0.0, 0.2, -0.98), "calf_r": (0.0, 0.2, -0.98)})   # passing: knees soft
        return d
    if k in (0, 4):
        d.update(LEG_FWD)
        d.update(ARM_SWING_BACK)
    else:
        d.update(LEG_BACK)
        d.update(ARM_SWING_FWD)
    return d


def add_clip(name, keys, frames_per_key_list):
    """keys: list of (frame_offset, dirs). Builds one action called `name`."""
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
    bpy.ops.object.mode_set(mode="OBJECT")
    act.frame_start = 1
    act.frame_end = 1 + frames_per_key_list
    log(f"clip {name}: frames {act.frame_start:.0f}-{act.frame_end:.0f} = {(act.frame_end - act.frame_start) / FPS:.2f} s")
    return act


scene.render.fps = FPS
scene.frame_start = 1
try:
    add_clip("draw", [(0, {}), (30, FULL_DRAW)], 30)
    add_clip("release", [(0, FULL_DRAW), (3, SNAP), (8, SETTLE), (12, {})], 12)
    walk_keys = [(6 * k, walk_pose(k)) for k in range(8)] + [(48, walk_pose(0))]
    add_clip("walk", walk_keys, 48)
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
scene.cycles.samples = 12 if QUICK else 48
scene.cycles.use_denoising = not QUICK
try:
    scene.view_settings.view_transform = "AgX"
except Exception:
    pass
scene.render.image_settings.file_format = "PNG"


def look(loc, target, lens):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens


def render_frame(clip, frame, name):
    arm.animation_data.action = bpy.data.actions[clip]
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    scene.render.resolution_x, scene.render.resolution_y = (360, 500) if QUICK else (720, 1000)
    scene.render.filepath = os.path.abspath(os.path.join(OUT, name))
    bpy.ops.render.render(write_still=True)
    log("RENDERED", name, "clip", clip, "frame", frame)


look((1.9, -3.0, 1.20), (0, 0, 1.05), 50)
render_frame("draw", 1 + 15, "arjuna_v9_draw_midframe.png")       # halfway through the draw
render_frame("release", 1 + 3, "arjuna_v9_release_frame.png")     # the snap

# ---- export: same model, now with the three clips; no lights, no camera
for o in list(scene.objects):
    if o.type in ("LIGHT", "CAMERA"):
        bpy.data.objects.remove(o, do_unlink=True)
arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=os.path.abspath(GLB), export_format="GLB", export_skins=True,
                          export_morph=False, export_animations=True, export_animation_mode="ACTIONS")
log("EXPORTED", GLB)

# ---- check: re-import the file and compare
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(GLB))
arm2 = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
meshes2 = [o for o in bpy.context.scene.objects if o.type == "MESH"]
after = stats(meshes2)
log("after: verts", after[0], "min", after[1], "max", after[2], "meshes", len(meshes2))
log("geometry unchanged:", before[0] == after[0] and before[1] == after[1] and before[2] == after[2])
names = sorted(a.name for a in bpy.data.actions)
log("animations in GLB:", names)
for a in bpy.data.actions:
    log(f"  {a.name}: frames {a.frame_range[0]:.0f}-{a.frame_range[1]:.0f}")
