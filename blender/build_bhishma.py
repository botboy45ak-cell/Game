"""
Bhishma v1: the old grandsire, chapter 2 boss, built on the same CC0 rigged base body as
Arjuna and Krishna (Quaternius "Universal Base Characters" Standard kit, fetched and
checksum-verified by CI).

Pipeline (headless Blender via bpy, run in CI and locally):
  1. Import the base body (mesh + humanoid armature), recolour the skin map to weathered tan.
  2. Broaden the build: wide shoulders, deeper chest, thick neck, solid legs, straight back.
  3. Pose: left arm down holding a long unstrung bow, right arm relaxed; bake the pose into
     the rest pose (no T-pose).
  4. Face: calm level mouth, hollow cheeks, heavier jaw and brow ridge; white brows.
  5. Costume that FITS the body surface: dull silver-white plate over chest and shoulders with
     thin gold trim, gorget, two-lame pauldrons, silver bracers and greaves, knee-high dark
     brown boots, white dhoti to mid-calf with a pale gold hem, pale sash across the chest,
     leather quiver strap, full quiver on the right hip with white fletching, long unstrung
     longbow in the left hand, white shoulder-length hair and a short white beard under a
     plain silver circlet.
  6. Merge meshes by material, shrink textures, render review images and export
     assets/characters/bhishma_v1.glb at 1.98 units tall.

Coordinates: meters, Z up, feet at z=0, character faces -Y (camera side).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bhishma_core import *  # noqa: F401,F403
from bhishma_core import _bvh, _kd  # noqa: F401
from bhishma_kit import *  # noqa: F401,F403
from bhishma_fit import *  # noqa: F401,F403
from bhishma_parts import *  # noqa: F401,F403
from bhishma_export import finalize, merge_and_simplify, shrink_images, export_model  # noqa: F401

NO_RENDER = os.environ.get("NO_RENDER") == "1"

# ---------------------------------------------------------------- finalize (skin bone-parented props)
step("finalize", finalize)

# ---------------------------------------------------------------- scale the whole figure to 1.98
top, bottom = measured_height()
log("height before scale", round(top, 3), "feet", round(bottom, 4))
if top > bottom:
    k = TARGET_HEIGHT / (top - bottom)
    step("scale", scale_character, k, -bottom * k)

# ---------------------------------------------------------------- lighting, world, camera
world = bpy.data.worlds.new("World")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.58, 0.55, 0.50, 1.0)
bg.inputs["Strength"].default_value = 0.55
scene.world = world

sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 2.1
sun_data.angle = math.radians(8)
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(52), 0, math.radians(-32))
coll.objects.link(sun)

rim_data = bpy.data.lights.new("Rim", "AREA")
rim_data.energy = 150
rim_data.size = 2.5
rim = bpy.data.objects.new("Rim", rim_data)
rim.location = (1.4, 2.2, 2.2)
rim.rotation_euler = (math.radians(-115), 0, math.radians(30))
coll.objects.link(rim)

fill_data = bpy.data.lights.new("Fill", "AREA")
fill_data.energy = 90
fill_data.size = 3.0
fill = bpy.data.objects.new("Fill", fill_data)
fill.location = (-1.8, -2.2, 1.6)
fill.rotation_euler = (Vector((0, 0, 1.0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
coll.objects.link(fill)

cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
coll.objects.link(cam)
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 12 if QUICK else int(os.environ.get("RENDER_SAMPLES", "64"))
scene.cycles.use_denoising = not QUICK
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scene.view_settings.exposure = -0.7
scene.render.image_settings.file_format = "PNG"


def look(loc, target, lens):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens


def render(name, w, h):
    if NO_RENDER:
        log("SKIP RENDER", name)
        return
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.filepath = os.path.abspath(os.path.join(OUT, name))
    bpy.ops.render.render(write_still=True)
    log("RENDERED", name)


# ground plane for the renders only (removed before export)
gr = mesh_obj("GroundPlane", [(-6, -6, -0.011), (6, -6, -0.011), (6, 6, -0.011), (-6, 6, -0.011)],
              [(0, 1, 2, 3)], M["ground"])

W, H = (360, 500) if QUICK else (720, 1000)
cz = TARGET_HEIGHT * 0.51
look((0, -3.46, cz + 0.06), (0, 0, cz), 52)
render(f"bhishma_{VERSION}_front.png", W, H)
look((2.18, -2.72, cz + 0.30), (0, 0, cz), 52)
render(f"bhishma_{VERSION}_threequarter.png", W, H)
look((0, 3.42, cz + 0.10), (0, 0, cz), 52)
render(f"bhishma_{VERSION}_back.png", W, H)
look((-3.42, -0.58, cz + 0.06), (0, 0, cz), 52)
render(f"bhishma_{VERSION}_side.png", W, H)
FW = 400 if QUICK else 760
fz = TARGET_HEIGHT * 0.933
look((0.42, -1.22, fz), (0, -0.02, fz), 85)
render(f"bhishma_{VERSION}_face.png", FW, FW)

# ---------------------------------------------------------------- export (without the ground plane)
bpy.data.objects.remove(gr, do_unlink=True)
for o in list(scene.objects):
    if o.type == "LIGHT" or o.type == "CAMERA":
        bpy.data.objects.remove(o, do_unlink=True)
step("merge", merge_and_simplify)
step("textures", shrink_images)
stats = step("export", export_model, GLB)
if isinstance(stats, dict):
    h = stats["height"]
    log("HEIGHT CHECK", round(h, 3), "in [1.92, 2.04]:", 1.92 <= h <= 2.04)
    if not (1.92 <= h <= 2.04):
        log("WARNING: exported height outside the target 1.92-2.04 range")
