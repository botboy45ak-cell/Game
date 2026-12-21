"""Drona v1 build module. Entry point: blender/build_drona.py.

Base body: Quaternius "Universal Base Characters" Standard kit (CC0), Superhero_Male_FullBody
(the only male body the Standard kit ships, the same mesh Arjuna and Krishna use; for Drona it
is broadened at the chest and shoulders instead of slimmed, and the whole figure is scaled up to
1.98 units at the end of the build).

Coordinates: meters, Z up, feet at z=0, character faces -Y (camera side).
Left of the character is +X, right is -X.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bmesh
import glob
import math
import traceback
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

VERSION = os.environ.get("BHISHMA_VERSION", "v1")
QUICK = os.environ.get("QUICK") == "1"
BASE_DIR = os.environ.get("BASE_DIR", "/tmp/qbase/extracted")
OUT = os.environ.get("RENDER_OUT", "design/renders")
GLB = os.environ.get("GLB_OUT", f"assets/characters/drona_{VERSION}.glb")
TARGET_HEIGHT = float(os.environ.get("TARGET_HEIGHT", "1.86"))
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(GLB) or ".", exist_ok=True)


def log(*a):
    print("[drona]", *a, flush=True)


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


def clamp01(t):
    return 0.0 if t < 0.0 else 1.0 if t > 1.0 else t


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
body = next(o for o in scene.objects if o.type == "MESH" and o.name.lower().startswith("superhero"))
eyebrows = next((o for o in scene.objects if o.type == "MESH" and "eyebrow" in o.name.lower()), None)
eyes = next((o for o in scene.objects if o.type == "MESH" and o.name.lower().startswith("eye")
             and o != eyebrows), None)
if eyebrows is None or eyes is None:
    raise SystemExit("base kit: expected separate Eyebrows and Eyes meshes")
bpy.data.objects.remove(eyebrows, do_unlink=True)   # our own white brows replace it
eyebrows = None
log("armature bones", len(arm.data.bones), "body verts", len(body.data.vertices), "eyes", eyes.name)

# fix the kit's normal-map filename typos (files exist with the plain names)
for img in bpy.data.images:
    if img.source == "FILE" and img.size[0] == 0:
        fixed = img.filepath.replace("_png.png", ".png")
        if os.path.exists(fixed):
            img.filepath = fixed
            img.reload()


# ---------------------------------------------------------------- broaden the build
def _laplacian(sel, iters, lam):
    """Relax the selected body vertices toward their neighbours: softens muscle cuts, keeps the outline."""
    me = body.data
    nb = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        nb[a].append(b)
        nb[b].append(a)
    idx = [i for i, v in enumerate(me.vertices) if sel(v.co)]
    for _ in range(iters):
        co = [v.co.copy() for v in me.vertices]
        for i in idx:
            if nb[i]:
                avg = sum((co[j] for j in nb[i]), Vector((0.0, 0.0, 0.0))) / len(nb[i])
                me.vertices[i].co = co[i] + (avg - co[i]) * lam
    me.update()


def broaden_body():
    """Drona: an older, softer build. Narrower shoulders, slimmer arms, a flatter chest plate for the
    heart guard, a softer chest with no muscle cuts, a slightly fuller waist. Legs lighter than the base."""
    verts = body.data.vertices
    front = sorted(v.co.y for v in verts if abs(v.co.x) < 0.17 and 1.12 < v.co.z < 1.36 and v.co.y < 0.0)
    y_plane = front[len(front) // 2] if front else 0.0
    for v in verts:
        x, y, z = v.co
        ax = abs(x)
        sx = 1.0 if x >= 0 else -1.0
        if z > 1.20:                                  # shoulders and chest
            w = clamp01((z - 1.20) / 0.12)
            x *= 1.0 - 0.10 * w                       # narrower shoulders
            if ax < 0.20 and z < 1.52:
                y *= 1.0 - 0.05 * w                   # shallower chest and back
            if z > 1.44 and ax < 0.080:               # slimmer neck
                k = clamp01((z - 1.44) / 0.06)
                x *= 1.0 - 0.05 * k
                y *= 1.0 - 0.04 * k
        elif 0.86 <= z <= 1.20:                       # waist: softer and a little fuller
            k = clamp01(1.0 - abs(z - 1.02) / 0.18)
            y += 0.020 * k
            x *= 1.0 - 0.02 * clamp01(1.0 - abs(z - 1.06) / 0.16)
        else:                                         # legs: lighter than the base
            cx = 0.114 * sx
            if ax > 0.02:
                x = cx + (x - cx) * 0.97
                y = 0.05 + (y - 0.05) * 0.97
        if abs(x) < 0.17 and 1.12 < z < 1.36 and y < 0.0:   # flat chest plate
            y = y_plane + (y - y_plane) * 0.35
        v.co = (x, y, z)
    for v in verts:                                   # slimmer arms: pull the surface toward the arm axis
        x, y, z = v.co
        if abs(x) > 0.16 and 0.90 < z < 1.40:
            sx = 1.0 if x >= 0 else -1.0
            t = clamp01((1.455 - z) / 0.491)
            axx = sx * (0.212 + 0.047 * t)
            axy = 0.065 + (0.052 - 0.065) * t
            if abs(x - axx) < 0.12:
                v.co = (axx + (x - axx) * 0.84, axy + (y - axy) * 0.84, z)
    body.data.update()
    _laplacian(lambda c: 1.00 < c.z < 1.42 and abs(c.x) < 0.22, 8, 0.5)   # soften the chest
    log("drona body: narrow shoulders, slim arms, soft chest")


step("broaden body", broaden_body)


# ---------------------------------------------------------------- pose, baked to rest
def pose_drona():
    """Left hand down at the side holding the longbow, right arm relaxed, straight back."""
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

    # slight stoop: the upper spine leans forward, the head comes with it
    turn(arm.pose.bones["spine_01"], (0.0, -0.20, 0.98))
    turn(arm.pose.bones["spine_02"], (0.0, -0.22, 0.975))
    bpy.context.view_layer.update()
    for side, sx in (("l", 1.0), ("r", -1.0)):
        if side == "l":
            # bow hand: straight arm hanging a little out from the body
            turn(arm.pose.bones["upperarm_l"], (0.145, 0.02, -0.989))
            turn(arm.pose.bones["lowerarm_l"], (0.045, -0.075, -0.996))
            turn(arm.pose.bones["hand_l"], (0.02, -0.055, -0.998))
        else:
            # free hand: relaxed, slightly away from the hip
            turn(arm.pose.bones["upperarm_r"], (-0.175, 0.02, -0.984))
            turn(arm.pose.bones["lowerarm_r"], (-0.045, -0.145, -0.988))
            turn(arm.pose.bones["hand_r"], (-0.02, -0.10, -0.995))
        bpy.context.view_layer.update()
        grip = side == "l"
        for f in ("index", "middle", "ring", "pinky"):
            c2 = (26, 32, 36, 40)[("index", "middle", "ring", "pinky").index(f)] if grip else 16
            c3 = (30, 36, 40, 44)[("index", "middle", "ring", "pinky").index(f)] if grip else 20
            for seg, ang in (("02", c2), ("03", c3)):
                pb = arm.pose.bones.get(f"{f}_{seg}_{side}")
                if pb is not None:
                    pb.rotation_mode = "XYZ"
                    pb.rotation_euler = (math.radians(ang), 0, 0)
        for seg, ang in (("02", 4 if grip else 8), ("03", 6 if grip else 10)):
            pb = arm.pose.bones.get(f"thumb_{seg}_{side}")
            if pb is not None:
                pb.rotation_mode = "XYZ"
                pb.rotation_euler = (math.radians(ang), 0, 0)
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
    log("pose baked")


step("pose", pose_drona)


# ---------------------------------------------------------------- face: calm and aged
def age_face():
    """A calm, level mouth and a face that has carried years; nothing monstrous."""
    for v in body.data.vertices:
        x, y, z = v.co
        # hollow the cheeks a little
        if 1.595 < z < 1.665 and 0.026 < abs(x) < 0.074 and y < -0.02:
            g = math.exp(-((z - 1.628) / 0.030) ** 2) * clamp01((abs(x) - 0.026) / 0.030)
            v.co.y += 0.0020 * g
        # a slightly heavier jaw and chin
        if 1.578 < z < 1.640 and abs(x) < 0.072 and y < 0.01:
            g = math.exp(-((z - 1.606) / 0.026) ** 2) * clamp01(1.0 - abs(x) / 0.072)
            v.co.x *= 1.0 + 0.030 * g
            if z < 1.600:
                v.co.z -= 0.0022 * g
        # a small, calm crease at the corners of the mouth
        if 1.606 < z < 1.630 and 0.020 < abs(x) < 0.040 and y < -0.06:
            g = math.exp(-((z - 1.618) / 0.008) ** 2) * math.exp(-((abs(x) - 0.030) / 0.012) ** 2)
            v.co.y += 0.0016 * g
        # soften the brow ridge so the face stays calm, not stern
        if 1.700 < z < 1.732 and abs(x) < 0.062 and y < -0.058:
            g = math.exp(-((z - 1.716) / 0.013) ** 2) * clamp01(1.0 - abs(x) / 0.062)
            v.co.y += 0.0014 * g
    body.data.update()
    log("face aged")


step("face", age_face)


# ---------------------------------------------------------------- weathered tan skin
def tan_skin():
    """Recolour the kit's skin map to weathered tan, keeping all its painted shading."""
    import numpy as np
    img = None
    for im in bpy.data.images:
        if "Superhero_Male_Dark" in im.name and im.size[0] > 0:
            img = im
            break
    if img is None:
        log("WARNING: skin texture not found")
        return
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h * w, 4)
    lum = 0.30 * px[:, 0] + 0.59 * px[:, 1] + 0.11 * px[:, 2]
    med = float(np.median(lum))
    log("skin texture", (w, h), "median luminance", round(med, 3))
    t = np.clip(lum / max(0.20, med * 1.15), 0.0, 1.20)
    out = np.empty_like(px)
    out[:, 0] = np.clip(0.62 * (0.45 + 0.55 * t) ** 1.25, 0.0, 1.0)
    out[:, 1] = np.clip(0.47 * (0.45 + 0.55 * t) ** 1.25, 0.0, 1.0)
    out[:, 2] = np.clip(0.36 * (0.45 + 0.55 * t) ** 1.20, 0.0, 1.0)
    out[:, 3] = px[:, 3]
    new = bpy.data.images.new("Drona_Skin_Tan", w, h, alpha=True)
    new.colorspace_settings.name = img.colorspace_settings.name
    new.pixels = out.reshape(-1).tolist()
    tmpdir = os.path.join(os.environ.get("TMPDIR", "/tmp"), "drona_tex")
    os.makedirs(tmpdir, exist_ok=True)
    path = os.path.join(tmpdir, "drona_skin_tan.png")
    new.filepath_raw = path
    new.file_format = "PNG"
    new.save()
    new.reload()
    mat = body.data.materials[0]
    swapped = 0
    for nd in mat.node_tree.nodes:
        if nd.type == "TEX_IMAGE" and nd.image == img:
            nd.image = new
            swapped += 1
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        try:
            bsdf.inputs["Roughness"].default_value = 0.62
        except Exception:
            pass
    log("tan skin applied, texture nodes swapped:", swapped, "->", path)


step("skin", tan_skin)


# ---------------------------------------------------------------- materials
def pr_mat(name, color, rough=0.5, metal=0.0, coat=0.0, bump=0.0, bump_scale=40.0,
           coat_rough=0.35, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    try:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = coat_rough
    except Exception:
        pass
    if emission > 0:
        try:
            b.inputs["Emission Color"].default_value = (color[0], color[1], color[2], 1.0)
            b.inputs["Emission Strength"].default_value = emission
        except Exception:
            pass
    if bump > 0:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 5.0
        noise.inputs["Roughness"].default_value = 0.6
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        bmp.inputs["Distance"].default_value = 0.003
        nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value = max(0.05, rough - 0.06)
        ramp.inputs["To Max"].default_value = min(1.0, rough + 0.08)
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        nt.links.new(ramp.outputs["Result"], b.inputs["Roughness"])
    return m


M = {
    "plate": pr_mat("silver_white_plate", (0.700, 0.715, 0.730), rough=0.45, metal=0.75, bump=0.035, bump_scale=45),
    "plate_dark": pr_mat("silver_white_plate_dark", (0.555, 0.570, 0.590), rough=0.50, metal=0.75, bump=0.10, bump_scale=60),
    "gold": pr_mat("gold_trim", (0.860, 0.620, 0.200), rough=0.30, metal=1.0),
    "cloth": pr_mat("cloth_white", (0.900, 0.880, 0.840), rough=0.80, bump=0.20, bump_scale=180),
    "cloth_pale": pr_mat("pale_gold_cloth", (0.800, 0.700, 0.480), rough=0.62, bump=0.18, bump_scale=160),
    "leather": pr_mat("leather_dark_brown", (0.260, 0.170, 0.115), rough=0.55, bump=0.30, bump_scale=45),
    "leather_dark": pr_mat("leather_dark_brown_deep", (0.170, 0.110, 0.075), rough=0.60, bump=0.30, bump_scale=45),
    "hair": pr_mat("hair_grey", (0.66, 0.65, 0.63), rough=0.55, bump=0.30, bump_scale=90),
    "hair_hi": pr_mat("hair_grey_highlight", (0.74, 0.73, 0.71), rough=0.50, bump=0.30, bump_scale=90),
    "brow": pr_mat("brow_white", (0.720, 0.710, 0.680), rough=0.58, bump=0.24, bump_scale=95),
    "wood": pr_mat("bow_dark_wood", (0.20, 0.130, 0.088), rough=0.48, coat=0.10, bump=0.22, bump_scale=70),
    "fletch": pr_mat("fletching_white", (0.93, 0.92, 0.89), rough=0.80, bump=0.25, bump_scale=200),
    "arrow": pr_mat("arrow_shaft", (0.42, 0.33, 0.22), rough=0.55),
    "boot": pr_mat("boot_leather", (0.200, 0.128, 0.086), rough=0.58, bump=0.30, bump_scale=45),
    "sole": pr_mat("boot_sole", (0.13, 0.09, 0.06), rough=0.80),
    "ground": pr_mat("ground", (0.38, 0.33, 0.27), rough=0.95),
}
SIL, SIL_D = M["plate"], M["plate_dark"]
G, G_B = M["gold"], M["gold"]
CLOTH, PALE = M["cloth"], M["cloth_pale"]
LEATH, LEATH_D = M["leather"], M["leather_dark"]
HAIR, BROW = M["hair"], M["brow"]

# ---------------------------------------------------------------- landmarks and surface queries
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
    "arm_r", [round(v, 3) for v in UP[-1.0]], [round(v, 3) for v in WR[-1.0]],
    "arm_l", [round(v, 3) for v in UP[1.0]], [round(v, 3) for v in WR[1.0]])

_body_verts = [v.co.copy() for v in body.data.vertices]
_bvh = BVHTree.FromPolygons(_body_verts, [tuple(p.vertices) for p in body.data.polygons])


def front_y(x, z):
    loc, _n, _i, _d = _bvh.ray_cast(Vector((x, -2.0, z)), Vector((0, 1, 0)))
    return loc.y if loc else -0.10


def back_y(x, z):
    loc, _n, _i, _d = _bvh.ray_cast(Vector((x, 2.0, z)), Vector((0, -1, 0)))
    return loc.y if loc else 0.10


def front_y_or(x, z, default=-0.095):
    for k in (1.0, 0.9, 0.78, 0.62, 0.45):
        loc, _n, _i, _d = _bvh.ray_cast(Vector((x * k, -2.0, z)), Vector((0, 1, 0)))
        if loc:
            return loc.y
    return default


def back_y_or(x, z, default=0.095):
    for k in (1.0, 0.9, 0.78, 0.62, 0.45):
        loc, _n, _i, _d = _bvh.ray_cast(Vector((x * k, 2.0, z)), Vector((0, -1, 0)))
        if loc:
            return loc.y
    return default


def top_z(x, y):
    loc, _n, _i, _d = _bvh.ray_cast(Vector((x, y, 2.4)), Vector((0, 0, -1)))
    return loc.z if loc else None


def seg_info(c, p0, p1):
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


# ---------------------------------------------------------------- final scale to 1.98
def measured_height():
    top, bottom = -1e9, 1e9
    for o in scene.objects:
        if o.type != "MESH" or o.name == "GroundPlane":
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            z = (mw @ v.co).z
            top = max(top, z)
            bottom = min(bottom, z)
    return top, bottom


def scale_character(k, dz=0.0):
    """Bake a uniform scale (and a lift) into the armature bones and every mesh."""
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for eb in arm.data.edit_bones:
        eb.head = eb.head * k + Vector((0, 0, dz))
        eb.tail = eb.tail * k + Vector((0, 0, dz))
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in list(scene.objects):
        if o.type != "MESH" or o.name == "GroundPlane":
            continue
        mw = o.matrix_world.copy()
        for v in o.data.vertices:
            v.co = (mw @ v.co) * k + Vector((0, 0, dz))
        o.matrix_world = Matrix.Identity(4)
        o.data.update()
    top, bottom = measured_height()
    log("scaled by", round(k, 4), "lifted", round(dz, 4), "-> height", round(top - bottom, 3),
        "feet", round(bottom, 3))
