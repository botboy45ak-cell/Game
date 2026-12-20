"""Arjuna v8 build module. Entry point: blender/build_arjuna.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bmesh
import glob
import math
import os
import traceback
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

VERSION = "v8"
QUICK = os.environ.get("QUICK") == "1"
BASE_DIR = os.environ.get("BASE_DIR", "/tmp/qbase/extracted")
OUT = os.environ.get("RENDER_OUT", "design/renders")
GLB = os.environ.get("GLB_OUT", f"assets/characters/arjuna_{VERSION}.glb")
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(GLB), exist_ok=True)


def log(*a):
    print("[arjuna]", *a, flush=True)


def step(name, fn, *args):
    try:
        return fn(*args)
    except Exception:
        log("STEP FAILED:", name)
        traceback.print_exc()
        return None


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
coll = scene.collection


# ---------------------------------------------------------------- base model import
def find_base_dir():
    cands = sorted(glob.glob(os.path.join(BASE_DIR, "**", "Superhero_Male_FullBody.gltf"), recursive=True))
    if not cands:
        raise SystemExit("no Superhero_Male_FullBody.gltf under " + BASE_DIR)
    return os.path.dirname(cands[0])


BASE = find_base_dir()
log("base dir", BASE)
bpy.ops.import_scene.gltf(filepath=os.path.join(BASE, "Superhero_Male_FullBody.gltf"))
arm = next(o for o in scene.objects if o.type == "ARMATURE")
for o in list(scene.objects):
    if o.type == "MESH" and o.name.lower().startswith("icosphere"):
        bpy.data.objects.remove(o, do_unlink=True)
body = next(o for o in scene.objects if o.type == "MESH" and "superhero" in o.name.lower())
base_eyebrows = next((o for o in scene.objects if o.type == "MESH" and "eyebrow" in o.name.lower()), None)
eyes = next((o for o in scene.objects if o.type == "MESH" and "eye" in o.name.lower() and o != base_eyebrows), None)
if base_eyebrows is not None:
    bpy.data.objects.remove(base_eyebrows, do_unlink=True)  # the kit's own Eyebrows_Regular replaces it
log("armature bones", len(arm.data.bones), "body verts", len(body.data.vertices))

# fix the kit's normal-map filename typos (files exist with the plain names)
for img in bpy.data.images:
    if img.source == "FILE" and img.size[0] == 0:
        fixed = img.filepath.replace("_png.png", ".png")
        if os.path.exists(fixed):
            img.filepath = fixed
            img.reload()

body_parent = body.parent


# ---------------------------------------------------------------- slim the body
def clamp01(t):
    return 0.0 if t < 0.0 else 1.0 if t > 1.0 else t


def slim_body():
    """Lean athletic build: narrow waist and hips, thinner arms, narrower shoulders."""
    for v in body.data.vertices:
        x, y, z = v.co
        ax = abs(x)
        sx = 1.0 if x >= 0 else -1.0
        if z > 1.30 and ax > 0.19:            # arms and deltoids (T-pose): thinner cross-section
            t = clamp01((ax - 0.19) / 0.05)
            f = 1.0 - 0.30 * t
            y = 0.068 + (y - 0.068) * f
            z = 1.42 + (z - 1.42) * f
            ax = 0.19 + (ax - 0.19) * 0.94
            x = sx * ax
        elif 0.84 <= z <= 1.62 and ax <= 0.22:  # torso, waist, hips, neck
            k_waist = clamp01(1.0 - abs(z - 1.09) / 0.13)
            k_hip = clamp01(1.0 - abs(z - 0.94) / 0.10)
            xf = 0.88 - 0.05 * k_waist - 0.02 * k_hip
            yf = 0.80 - 0.04 * k_waist - 0.03 * k_hip
            # narrow the shoulders: pull the outer upper chest toward the neck
            k_sh = clamp01((z - 1.34) / 0.12) * clamp01((ax - 0.07) / 0.09)
            xf *= 1.0 - 0.10 * k_sh
            x = sx * ax * xf
            y *= yf
        elif z < 0.84:                         # legs: slimmer
            cx = 0.114 * sx
            if ax > 0.02:
                x = cx + (x - cx) * 0.86
                y = 0.05 + (y - 0.05) * 0.86
        v.co = (x, y, z)
    body.data.update()


step("slim body", slim_body)


# ---------------------------------------------------------------- pose: relaxed arms, baked to rest
def pose_relaxed():
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")

    def turn(pb, direction):
        cur = arm.matrix_world @ pb.matrix
        head = cur.translation.copy()
        cur_dir = ((arm.matrix_world @ pb.tail) - (arm.matrix_world @ pb.head)).normalized()
        rot = cur_dir.rotation_difference(Vector(direction).normalized()).to_matrix().to_4x4()
        newm = Matrix.Translation(head) @ rot @ Matrix.Translation(-head) @ cur
        pb.matrix = arm.matrix_world.inverted() @ newm
        bpy.context.view_layer.update()

    for side, sx in (("l", 1.0), ("r", -1.0)):
        turn(arm.pose.bones["upperarm_" + side], (sx * 0.15, 0.03, -1.0))
        turn(arm.pose.bones["lowerarm_" + side], (sx * 0.05, -0.20, -0.98))
        turn(arm.pose.bones["hand_" + side], (sx * 0.02, -0.12, -0.99))
        # fingers curl slightly for a relaxed hand
        for f in ("index", "middle", "ring", "pinky"):
            for seg in ("02", "03"):
                pb = arm.pose.bones.get(f"{f}_{seg}_{side}")
                if pb is not None:
                    pb.rotation_mode = "XYZ"
                    pb.rotation_euler = (math.radians(18), 0, 0)
        bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode="OBJECT")

    # capture the deformed meshes, then make the pose the new rest pose
    dg = bpy.context.evaluated_depsgraph_get()
    caps = {}
    for o in scene.objects:
        if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers):
            ev = o.evaluated_get(dg)
            caps[o.name] = (bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg),
                            o.matrix_world.copy())
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    for name, (me, mw) in caps.items():
        o = bpy.data.objects[name]
        o.data = me
        o.matrix_world = mw
    log("relaxed pose baked")


step("pose", pose_relaxed)


def soften_face():
    """Lift the mouth corners a little for a calm, slight smile."""
    n = 0
    for v in body.data.vertices:
        x, y, z = v.co
        if y < -0.03 and 1.600 < z < 1.660 and 0.008 < abs(x) < 0.050:
            d = ((abs(x) - 0.029) / 0.013) ** 2 + ((z - 1.632) / 0.011) ** 2 + ((y + 0.088) / 0.035) ** 2
            w = math.exp(-d)
            if w > 0.05:
                v.co.z += 0.0042 * w
                v.co.x += 0.0016 * w * (1.0 if x > 0 else -1.0)
                v.co.y += 0.0014 * w
                n += 1
    body.data.update()
    log("smile verts", n)


step("smile", soften_face)


def bh(name):
    return arm.matrix_world @ arm.data.bones[name].head_local


def bt(name):
    return arm.matrix_world @ arm.data.bones[name].tail_local


UP = {1.0: bh("upperarm_l"), -1.0: bh("upperarm_r")}
EL = {1.0: bh("lowerarm_l"), -1.0: bh("lowerarm_r")}
WR = {1.0: bh("hand_l"), -1.0: bh("hand_r")}
HEND = {1.0: bt("hand_l"), -1.0: bt("hand_r")}
PELVIS_Z = bh("pelvis").z
NECK_Z = bh("neck_01").z if arm.data.bones.get("neck_01") else 1.52
HEAD_BONE = "Head" if arm.data.bones.get("Head") else "head"
SP3 = "spine_03"
SP2 = "spine_02"
PEL = "pelvis"
log("landmarks: pelvis", round(PELVIS_Z, 3), "neck", round(NECK_Z, 3),
    "arm_l", [round(v, 3) for v in UP[1.0]], [round(v, 3) for v in WR[1.0]])

# world-space BVH of the posed body for ray casts and nearest-surface queries
_body_verts = [v.co.copy() for v in body.data.vertices]
_bvh = BVHTree.FromPolygons(_body_verts, [tuple(p.vertices) for p in body.data.polygons])


def front_y(x, z):
    loc, _n, _i, _d = _bvh.ray_cast(Vector((x, -2.0, z)), Vector((0, 1, 0)))
    return loc.y if loc else -0.10


def back_y(x, z):
    loc, _n, _i, _d = _bvh.ray_cast(Vector((x, 2.0, z)), Vector((0, -1, 0)))
    return loc.y if loc else 0.10


def seg_info(c, p0, p1):
    """Return (t in 0..1 along segment, radial distance to the axis)."""
    d = p1 - p0
    length = d.length
    ax = d / length
    s = (c - p0).dot(ax)
    t = s / length
    radial = (c - (p0 + ax * s)).length
    return t, radial


def is_arm(c, margin=0.075):
    for sx in (1.0, -1.0):
        p0 = UP[sx]
        p1 = HEND[sx]
        t, radial = seg_info(c, p0, p1)
        if radial < margin and t > 0.05:
            return True
    return False


# ---------------------------------------------------------------- materials
def pr_mat(name, color, rough=0.5, metal=0.0, coat=0.0, bump=0.0, bump_scale=40.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    try:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    except Exception:
        pass
    if bump > 0:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.6
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        bmp.inputs["Distance"].default_value = 0.004
        nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
        # slight roughness variation so the lacquer is not flat
        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value = max(0.05, rough - 0.08)
        ramp.inputs["To Max"].default_value = min(1.0, rough + 0.10)
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        nt.links.new(ramp.outputs["Result"], b.inputs["Roughness"])
    return m


M = {
    "red": pr_mat("red_lacquer", (0.27, 0.010, 0.014), rough=0.33, coat=0.55, bump=0.10, bump_scale=38),
    "red_dark": pr_mat("red_lacquer_dark", (0.17, 0.007, 0.010), rough=0.38, coat=0.45, bump=0.10, bump_scale=38),
    "gold": pr_mat("steel_trim", (0.42, 0.44, 0.46), rough=0.42, metal=1.0, bump=0.035, bump_scale=45),
    "leather": pr_mat("leather", (0.105, 0.052, 0.030), rough=0.62, bump=0.30, bump_scale=35),
    "leather_dark": pr_mat("leather_dark", (0.055, 0.032, 0.020), rough=0.66, bump=0.30, bump_scale=35),
    "cloth": pr_mat("cloth_dark", (0.045, 0.038, 0.040), rough=0.90, bump=0.45, bump_scale=180),
    "crimson_cloth": pr_mat("cloth_crimson", (0.30, 0.020, 0.025), rough=0.85, bump=0.45, bump_scale=180),
    "hair": pr_mat("hair", (0.018, 0.012, 0.010), rough=0.50, bump=0.25, bump_scale=90),
    "brow": pr_mat("brow_hair", (0.030, 0.020, 0.015), rough=0.62, bump=0.25, bump_scale=90),
    "bow": pr_mat("bow_lacquer", (0.024, 0.020, 0.019), rough=0.34, coat=0.45, bump=0.12, bump_scale=55),
    "string": pr_mat("bow_string", (0.70, 0.66, 0.56), rough=0.65),
    "wood": pr_mat("arrow_wood", (0.28, 0.16, 0.07), rough=0.6),
    "fletch_red": pr_mat("fletch_red", (0.30, 0.030, 0.035), rough=0.78),
    "fletch_cream": pr_mat("fletch_dark", (0.13, 0.10, 0.085), rough=0.78),
    "sole": pr_mat("sandal_sole", (0.030, 0.024, 0.020), rough=0.85),
    "ground": pr_mat("ground", (0.38, 0.33, 0.27), rough=0.95),
}
R, RD, G = M["red"], M["red_dark"], M["gold"]
LEATHER, LEATHER_D, CLOTH = M["leather"], M["leather_dark"], M["cloth"]
HAIR, BOW, WOOD = M["hair"], M["bow"], M["wood"]

# weight transfer source (posed body)
_kd = None
try:
    from mathutils import kdtree
    _kd = kdtree.KDTree(len(body.data.vertices))
    for i, v in enumerate(body.data.vertices):
        _kd.insert(v.co, i)
    _kd.balance()
except Exception:
    traceback.print_exc()
