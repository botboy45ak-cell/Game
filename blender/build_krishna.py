"""
Krishna v1: the divine charioteer, built on the same CC0 rigged base body as Arjuna
(Quaternius "Universal Base Characters" Standard kit, fetched and checksum-verified by CI).

Pipeline (headless Blender via bpy, run in CI and locally):
  1. Import the base body (mesh + humanoid armature), recolor the skin map to deep blue.
  2. Slim the Superhero body toward a lean, graceful build.
  3. Pose: right arm forward on the reins, left arm relaxed near the hip; bake the pose
     into the rest pose (no T-pose).
  4. Face: gentle closed smile, cheeks lifted, larger eyes, dark soft brows, thin tilak.
  5. Costume and ornament that FIT the body surface: saffron dhoti with pleated front and
     gold border, angavastram over the left shoulder hanging down the back, gold waist belt
     with green gem, bamboo flute at the sash, marigold garland (white and orange with
     leaves), gold necklace, armlets, bracelets, anklets, earrings, tall gold crown with a
     fan of six peacock feathers, long dark wavy hair, gold-strapped sandals.
  6. Merge meshes by material, shrink textures, render review images and export
     assets/characters/krishna_v1.glb.

Coordinates: meters, Z up, feet at z=0, character faces -Y (camera side).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from krishna_core import *  # noqa: F401,F403
from krishna_core import _bvh, _kd  # noqa: F401
from krishna_kit import *  # noqa: F401,F403
from krishna_fit import *  # noqa: F401,F403
from krishna_parts import *  # noqa: F401,F403
from krishna_export import finalize, merge_and_simplify, shrink_images, export_model  # noqa: F401

# ---------------------------------------------------------------- finalize (skin bone-parented props)
step("finalize", finalize)

# ---------------------------------------------------------------- lighting, world, camera
world = bpy.data.worlds.new("World")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.62, 0.55, 0.48, 1.0)
bg.inputs["Strength"].default_value = 0.85
scene.world = world

sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 3.2
sun_data.angle = math.radians(8)
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(52), 0, math.radians(-32))
coll.objects.link(sun)

rim_data = bpy.data.lights.new("Rim", "AREA")
rim_data.energy = 260
rim_data.size = 2.5
rim = bpy.data.objects.new("Rim", rim_data)
rim.location = (1.4, 2.2, 2.2)
rim.rotation_euler = (math.radians(-115), 0, math.radians(30))
coll.objects.link(rim)

fill_data = bpy.data.lights.new("Fill", "AREA")
fill_data.energy = 160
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
scene.cycles.samples = 10 if QUICK else 64
scene.cycles.use_denoising = not QUICK
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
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

NO_RENDER = os.environ.get("NO_RENDER") == "1"
W, H = (360, 500) if QUICK else (720, 1000)
cz = 1.01
look((0, -3.40, cz + 0.08), (0, 0, cz), 52)
render(f"krishna_{VERSION}_front.png", W, H)
look((2.15, -2.68, cz + 0.30), (0, 0, cz), 52)
render(f"krishna_{VERSION}_threequarter.png", W, H)
look((0, 3.36, cz + 0.12), (0, 0, cz), 52)
render(f"krishna_{VERSION}_back.png", W, H)
look((-3.36, -0.58, cz + 0.08), (0, 0, cz), 52)
render(f"krishna_{VERSION}_side.png", W, H)
FW = 400 if QUICK else 760
look((0.42, -1.22, 1.745), (0, -0.02, 1.745), 85)
render(f"krishna_{VERSION}_face.png", FW, FW)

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
    log("HEIGHT CHECK", round(h, 3), "in [1.90, 2.06]:", 1.90 <= h <= 2.06)
    if not (1.90 <= h <= 2.06):
        log("WARNING: exported height outside the target 1.9-2.0 m range")
