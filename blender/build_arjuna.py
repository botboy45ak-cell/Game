"""
Arjuna v7: archer prince built on a CC0 rigged base body
(Quaternius "Universal Base Characters" Standard kit, fetched and checksum-verified by CI).

Pipeline (headless Blender via bpy, run in CI and locally):
  1. Import the base body (mesh + humanoid armature + original face/skin textures).
  2. Slim the Superhero body toward a lean archer build.
  3. Pose the arms into a relaxed hanging pose and bake the pose into the rest pose,
     so the mesh and the skeleton are both relaxed (no T-pose).
  4. Build armor that FITS the real body surface: every plate is cut from a copy of
     the body mesh, pushed off the skin by a gap, solidified, and edged with a gold
     trim that follows the plate boundary. Weights are copied so the armor follows the rig.
  5. Add shaped pieces (kilt, tassets, tabard, bow, quiver, topknot, hair locks).
  6. Import the CC0 hair cap, beard and brows from the same kit.
  7. Render review images and export assets/characters/arjuna_v7.glb.

Coordinates: meters, Z up, feet at z=0, character faces -Y (camera side).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from arjuna_core import *  # noqa: F401,F403
from arjuna_core import _bvh, _kd  # noqa: F401
from arjuna_kit import *  # noqa: F401,F403
from arjuna_parts import *  # noqa: F401,F403
from arjuna_parts import build_torso, build_belt_and_kilt, build_legs, build_arms, build_back, build_head  # noqa: F401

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
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.filepath = os.path.abspath(os.path.join(OUT, name))
    bpy.ops.render.render(write_still=True)
    log("RENDERED", name)


# ground plane for the renders only (removed before export)
gr = mesh_obj("GroundPlane", [(-6, -6, -0.011), (6, -6, -0.011), (6, 6, -0.011), (-6, 6, -0.011)], [(0, 1, 2, 3)],
              M["ground"])

W, H = (360, 500) if QUICK else (720, 1000)
cz = 0.95
look((0, -3.9, cz + 0.10), (0, 0, cz), 52)
render(f"arjuna_{VERSION}_front.png", W, H)
look((2.4, -3.0, cz + 0.35), (0, 0, cz), 52)
render(f"arjuna_{VERSION}_threequarter.png", W, H)
look((0, 3.8, cz + 0.15), (0, 0, cz), 52)
render(f"arjuna_{VERSION}_back.png", W, H)
look((-3.8, -0.6, cz + 0.10), (0, 0, cz), 52)
render(f"arjuna_{VERSION}_side.png", W, H)
FW = 400 if QUICK else 760
head_c = max(v.co.z for v in body.data.vertices)
look((0.55, -1.15, head_c - 0.12), (0, -0.02, head_c - 0.15), 85)
render(f"arjuna_{VERSION}_face.png", FW, FW)

# ---------------------------------------------------------------- export (without the ground plane)
bpy.data.objects.remove(gr, do_unlink=True)
for o in list(scene.objects):
    if o.type == "LIGHT" or o.type == "CAMERA":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action="DESELECT")
for o in scene.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=os.path.abspath(GLB), export_format="GLB", use_selection=True,
                          export_morph=False, export_skins=True, export_animations=False,
                          export_image_format="AUTO")
log("EXPORTED", GLB)
