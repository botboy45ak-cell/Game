"""
Bhishma v2: the old grandsire, chapter 2 boss, built on the same CC0 rigged base body as
Arjuna, Krishna, Drona and Jayadratha (Quaternius "Universal Base Characters" Standard kit,
fetched and checksum-verified by CI). Build helpers are the bhishma_*.py modules (unchanged);
this entry point rebuilds the faulty parts after they load.

v2 fixes, all made in this file:
  - white hair as one dome with a real hairline above the brows, no bare forehead, no side slabs
  - white eyebrows replaced by grey arched brows that follow the brow ridge
  - beard rebuilt as a joined patch: chin, cheeks and moustache in one piece
  - shoulder caps refitted to the shoulders and the gold neck ring refitted to the neck
  - close-up face render added

Outputs: design/renders/bhishma_v2_{front,threequarter,back,side,face,face_close}.png and
assets/characters/bhishma_v2.glb at 1.98 units tall.

Coordinates: meters, Z up, feet at z=0, character faces -Y (camera side).
"""
import os
import sys
os.environ.setdefault("BHISHMA_VERSION", "v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bhishma_core import *  # noqa: F401,F403
from bhishma_core import _bvh, _kd  # noqa: F401
from bhishma_kit import *  # noqa: F401,F403
from bhishma_fit import *  # noqa: F401,F403
from bhishma_parts import *  # noqa: F401,F403
from bhishma_export import finalize, merge_and_simplify, shrink_images, export_model  # noqa: F401

NO_RENDER = os.environ.get("NO_RENDER") == "1"


# ---------------------------------------------------------------- v2 rebuild of the head, beard, brows, shoulders and neck
from bhishma_core import _body_verts, front_y_or, HEAD_BONE, M as _M, pr_mat  # noqa: E402

BROW_GREY = pr_mat("brow_grey", (0.46, 0.44, 0.42), rough=0.60, bump=0.20, bump_scale=95)
REMOVE_PREFIXES = ("HairCap", "Beard", "Brows", "SideLock", "SideMass", "BackLock",
                   "Gorget", "Pauldron")


def v2_remove_faulty():
    n = 0
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.name.startswith(REMOVE_PREFIXES):
            bpy.data.objects.remove(o, do_unlink=True)
            n += 1
    log("v2: removed faulty head, beard, brow, shoulder and neck pieces:", n)


# ---------------------------------------------------------------- head: hair, beard and brows
# Copied from the Jayadratha head code (blender/jayadratha_parts.py); hair, beard and brows recoloured
# white-grey for Bhishma. The gold circlet from the Bhishma build is kept.
def _import_hair(key, name, mat, zsquash=1.0, zanchor="top"):
    cands = sorted(glob.glob(os.path.join(BASE_DIR, "**", f"{key}.gltf"), recursive=True))
    rig = [p for p in cands if "Rigged to Head Bone" in p]
    path = (rig or cands or [None])[0]
    if path is None:
        log("WARNING: missing hairstyle", key)
        return None
    bpy.ops.import_scene.gltf(filepath=path)
    new = list(bpy.context.selected_objects)
    mesh = next((o for o in new if o.type == "MESH" and key.split("_")[0].lower() in o.name.lower()), None)
    mesh = mesh or next((o for o in new if o.type == "MESH"), None)
    h_arm = next((o for o in new if o.type == "ARMATURE"), None)
    mw = mesh.matrix_world.copy()
    for m in list(mesh.modifiers):
        if m.type == "ARMATURE":
            mesh.modifiers.remove(m)
    mesh.parent = None
    mesh.matrix_world = mw
    if h_arm is not None:
        bpy.data.objects.remove(h_arm, do_unlink=True)
    # the kit files ship stray helper meshes (icospheres, a ground plane); drop them
    for o in list(bpy.context.selected_objects):
        if o.type in ("ARMATURE", "MESH") and o != mesh:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.name.lower().startswith("icosphere"):
            bpy.data.objects.remove(o, do_unlink=True)
    mesh.name = name
    mesh.data.materials.clear()
    mesh.data.materials.append(mat)
    smooth(mesh)
    if zsquash != 1.0:
        zs = [v.co.z for v in mesh.data.vertices]
        anchor = max(zs) if zanchor == "top" else min(zs)
        for v in mesh.data.vertices:
            v.co.z = anchor + (v.co.z - anchor) * zsquash
    attach(mesh, HEAD_BONE)
    return mesh


def bhishma_beard_and_brows():
    beard = _import_hair("Hair_Beard", "Beard", HAIR, zsquash=0.99, zanchor="top")
    if beard is not None:
        mwb = beard.matrix_world.copy()
        invb = mwb.inverted()
        cen = Vector((0.0, 0.0, 1.665))
        for v in beard.data.vertices:
            w = mwb @ v.co
            anchor = Vector((0.0, 0.0, 1.634))
            w = anchor + (w - anchor) * 0.950        # short beard, trimmed close to the jaw
            d = w - cen
            if d.length > 1e-6:
                w += d.normalized() * 0.0060
            v.co = invb @ w
        beard.data.update()
    brows = _import_hair("Eyebrows_Regular", "Brows", BROW, zsquash=0.86, zanchor="bottom")
    if brows is not None:
        mwb = brows.matrix_world.copy()
        invb = mwb.inverted()
        cen = Vector((0.0, 0.0, 1.716))
        for v in brows.data.vertices:
            w = mwb @ v.co
            # furrowed: inner ends pulled down and in, so the brows scowl
            w.z -= 0.0050 * clamp01(1.0 - abs(w.x) / 0.040)
            d = w - cen
            if d.length > 1e-6:
                w += d.normalized() * 0.0022
            v.co = invb @ w
        brows.data.update()



def bhishma_head():
    global BROW
    BROW = BROW_GREY
    hair = _import_hair("Hair_SimpleParted", "HairCap", HAIR)
    log("bhishma hair:", hair is not None)
    bhishma_beard_and_brows()


def v2_neck_ring():
    """Gold ring at the base of the neck, sized to the neck it sits on."""
    band = [p for p in _body_verts if 1.455 < p.z < 1.490 and abs(p.x) < 0.11]
    rx = max(abs(p.x) for p in band) + 0.004
    yf, yb = min(p.y for p in band), max(p.y for p in band)
    cy = 0.5 * (yf + yb)
    ry = 0.5 * (yb - yf) + 0.004
    ring_tube("Gorget", 0.0, cy, 1.472, rx, ry, 0.0075, G, bind="deform", nu=44, nv=8, squash_z=1.0)
    log("v2: neck ring rx", round(rx, 3), "ry", round(ry, 3))


def v2_shoulders():
    """Shoulder caps fitted to each shoulder: centred on the deltoid, sized to the body."""
    for sx in (1.0, -1.0):
        band = [p for p in _body_verts if sx * p.x > 0.14 and 1.36 < p.z < 1.58]
        xs = [sx * p.x for p in band]
        cx = sx * 0.5 * (max(xs) + min(xs))
        yf, yb = min(p.y for p in band), max(p.y for p in band)
        cy = 0.5 * (yf + yb)
        zt, zb = max(p.z for p in band), min(p.z for p in band)
        rx = 0.5 * (max(xs) - min(xs)) + 0.030
        ry = 0.5 * (yb - yf) + 0.026
        rz = 0.5 * (zt - zb) + 0.030
        cz = zt - 0.030
        C = Vector((cx, cy, cz))

        def pt(u, v, C=C, rx=rx, ry=ry, rz=rz):
            phi = 2 * math.pi * u
            th = 1.40 * v
            return Vector((C.x + rx * math.sin(th) * math.cos(phi),
                           C.y + ry * math.sin(th) * math.sin(phi),
                           C.z + rz * math.cos(th)))

        side = "R" if sx > 0 else "L"
        grid(f"Pauldron_{side}", pt, 40, 10, SIL, gap=0.0, thick=0.008, bind="deform", trim=True,
             trim_w=0.0045, trim_mat=G, trim_iters=1, boundary_smooth=8, axis_fn=lambda c, C=C: C)
        log("v2: shoulder", side, "centre", [round(x, 3) for x in C], "radii", round(rx, 3), round(ry, 3), round(rz, 3))


def v2_rebuild():
    v2_remove_faulty()
    step("bhishma head", bhishma_head)
    step("v2 neck ring", v2_neck_ring)
    step("v2 shoulders", v2_shoulders)


step("v2 rebuild", v2_rebuild)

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
look((0.23, -0.66, fz), (0, -0.02, fz), 85)
render(f"bhishma_{VERSION}_face_close.png", FW, FW)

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
