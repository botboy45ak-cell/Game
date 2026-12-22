"""
Karna v1: the Kaurava commander, built from the same CC0 rigged base body Arjuna uses.

Pipeline (headless Blender via bpy, run in CI and locally):
  1. arjuna_core imports the base body, slims it and bakes a relaxed pose.
  2. karna_core reshapes it into Karna: taller, broad chest and shoulders, deep
     brown skin, and two extra bones that carry the bow and the nocked arrow.
  3. karna_parts builds the kavacha: gold breastplate and backplate over red cloth,
     the sun disc on the chest, broad gold pauldrons, gold bracers and greaves, the
     gold crown with a small sun crest, the kundala earrings, the white dhoti with
     red bands, and Vijaya, his bow, with one arrow.
  4. karna_clips builds Idle, Aim, Shoot, Hit and Death as actions, one NLA track each.
  5. The figure is scaled to 1.90 m with the feet on z=0, packed under the triangle
     budget, reviewed in stills, and exported to assets/characters/karna_v1.glb.

Coordinates: meters, Z up, feet at z=0, character faces -Y (camera side).
The glTF exporter converts that to +Y up and +Z forward for the engine.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import karna_core as C
from karna_core import *  # noqa: F401,F403
NO_RENDER = os.environ.get("NO_RENDER") == "1"
import karna_parts  # noqa: F401
import karna_clips
from karna_export import (make_all_skinned, normalize_height, merge_by_material, lighten,
                          pack_for_phone, shrink_images, export_model, mesh_objects)

# ---------------------------------------------------------------- bind, size, clips
step("skinned", make_all_skinned)
step("height", normalize_height)
actions = karna_clips.build_clips()

# ---------------------------------------------------------------- lighting, world, camera
world = bpy.data.worlds.new("World")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.60, 0.50, 0.40, 1.0)
bg.inputs["Strength"].default_value = 0.80
scene.world = world

sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 3.6
sun_data.angle = math.radians(7)
sun_data.color = (1.0, 0.93, 0.82)
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(50), 0, math.radians(-38))
coll.objects.link(sun)

rim_data = bpy.data.lights.new("Rim", "AREA")
rim_data.energy = 320
rim_data.size = 2.5
rim_data.color = (1.0, 0.88, 0.72)
rim = bpy.data.objects.new("Rim", rim_data)
rim.location = (1.5, 2.3, 2.3)
rim.rotation_euler = (math.radians(-115), 0, math.radians(30))
coll.objects.link(rim)

fill_data = bpy.data.lights.new("Fill", "AREA")
fill_data.energy = 200
fill_data.size = 3.0
fill_data.color = (0.85, 0.88, 1.0)
fill = bpy.data.objects.new("Fill", fill_data)
fill.location = (-1.9, -2.3, 1.7)
fill.rotation_euler = (Vector((0, 0, 1.0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
coll.objects.link(fill)

cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
coll.objects.link(cam)
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 12 if QUICK else 64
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
    scene.render.filepath = os.path.abspath(os.path.join(OUT_DIR, name))
    bpy.ops.render.render(write_still=True)
    log("RENDERED", name)


gr = mesh_obj("GroundPlane", [(-6, -6, -0.012), (6, -6, -0.012), (6, 6, -0.012), (-6, 6, -0.012)],
              [(0, 1, 2, 3)], KM["ground"])

W, H = (360, 500) if QUICK else (720, 1000)
cz = TARGET_HEIGHT * 0.52
if NO_RENDER:
    bpy.data.objects.remove(gr, do_unlink=True)
    gr = None
else:
    karna_clips.show_clip(actions, "Idle", 1)
if not NO_RENDER:
    look((0, -3.45, cz + 0.08), (0, 0, cz), 52)
    render(f"karna_{VERSION}_front.png", W, H)
    look((2.15, -2.70, cz + 0.30), (0, 0, cz), 52)
    render(f"karna_{VERSION}_threequarter.png", W, H)
    look((0, 3.40, cz + 0.12), (0, 0, cz), 52)
    render(f"karna_{VERSION}_back.png", W, H)
    look((-3.40, -0.60, cz + 0.08), (0, 0, cz), 52)
    render(f"karna_{VERSION}_side.png", W, H)
    FW = 400 if QUICK else 760
    head_c = max(v.co.z for o in mesh_objects() for v in o.data.vertices)
    look((0.55, -1.20, head_c - 0.16), (0, -0.02, head_c - 0.20), 85)
    render(f"karna_{VERSION}_face.png", FW, FW)

    # clip stills, so the poses can be checked from the render alone
    for clip, frame, name in (("Aim", 13, "aim"), ("Shoot", 3, "shoot"),
                              ("Idle", 25, "idle"), ("Death", 34, "death")):
        karna_clips.show_clip(actions, clip, frame)
        if clip in ("Aim", "Shoot"):
            look((3.3, -1.6, cz + 0.30), (0, -0.20, cz + 0.05), 48)
        elif clip == "Death":
            look((2.3, -2.4, 1.15), (0, -0.30, 0.34), 45)
        else:
            look((1.6, -3.0, cz + 0.20), (0, -0.10, cz), 50)
        render(f"karna_{VERSION}_{name}.png", W, H)
        if clip == "Aim":
            look((1.30, -3.70, cz + 0.45), (0, -0.25, cz + 0.20), 45)
            render(f"karna_{VERSION}_{name}_front.png", W, H)
karna_clips.clear_clip()

# ---------------------------------------------------------------- export (no ground, no lights)
if gr is not None:
    bpy.data.objects.remove(gr, do_unlink=True)
for o in list(scene.objects):
    if o.type == "LIGHT" or o.type == "CAMERA":
        bpy.data.objects.remove(o, do_unlink=True)

karna_clips.to_nla(actions)
step("trims", lighten)
step("merge", merge_by_material)
step("pack", pack_for_phone)
step("textures", shrink_images)
step("export", export_model, GLB_FILE)
