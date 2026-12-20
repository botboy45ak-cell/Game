"""Krishna v1 build module. Entry point: blender/build_krishna.py.

Base body: Quaternius "Universal Base Characters" Standard kit (CC0), Superhero_Male_FullBody
(the Standard kit has no Regular_Male; this is the only male body it ships, the same mesh
Arjuna uses, slimmed further toward Krishna's lean build).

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

VERSION = os.environ.get("KRISHNA_VERSION", "v1")
QUICK = os.environ.get("QUICK") == "1"
BASE_DIR = os.environ.get("BASE_DIR", "/tmp/qbase/extracted")
OUT = os.environ.get("RENDER_OUT", "design/renders")
GLB = os.environ.get("GLB_OUT", f"assets/characters/krishna_{VERSION}.glb")
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(GLB) or ".", exist_ok=True)


def log(*a):
    print("[krishna]", *a, flush=True)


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
body = next(o for o in scene.objects if o.type == "MESH" and o.name.lower().startswith("superhero"))
eyebrows = next((o for o in scene.objects if o.type == "MESH" and "eyebrow" in o.name.lower()), None)
eyes = next((o for o in scene.objects if o.type == "MESH" and o.name.lower().startswith("eye")
             and o != eyebrows), None)
if eyebrows is None or eyes is None:
    raise SystemExit("base kit: expected separate Eyebrows and Eyes meshes")
if eyebrows is not None:
    bpy.data.objects.remove(eyebrows, do_unlink=True)   # the kit's own Eyebrows_Regular replaces it
    eyebrows = None
log("armature bones", len(arm.data.bones), "body verts", len(body.data.vertices), "eyes", eyes.name)

# fix the kit's normal-map filename typos (files exist with the plain names)
for img in bpy.data.images:
    if img.source == "FILE" and img.size[0] == 0:
        fixed = img.filepath.replace("_png.png", ".png")
        if os.path.exists(fixed):
            img.filepath = fixed
            img.reload()

body_parent = body.parent


def clamp01(t):
    return 0.0 if t < 0.0 else 1.0 if t > 1.0 else t


# ---------------------------------------------------------------- slim the body
def slim_body():
    """Lean, graceful build: narrow shoulders and waist, slim arms and legs."""
    for v in body.data.vertices:
        x, y, z = v.co
        ax = abs(x)
        sx = 1.0 if x >= 0 else -1.0
        if z > 1.30 and ax > 0.19:            # arms and deltoids (T-pose): slimmer
            t = clamp01((ax - 0.19) / 0.05)
            f = 1.0 - 0.38 * t
            y = 0.068 + (y - 0.068) * f
            z = 1.42 + (z - 1.42) * f
            ax = 0.19 + (ax - 0.19) * 0.95
            x = sx * ax
        elif 0.84 <= z <= 1.62 and ax <= 0.22:  # torso, waist, hips, neck
            k_waist = clamp01(1.0 - abs(z - 1.09) / 0.13)
            k_hip = clamp01(1.0 - abs(z - 0.94) / 0.10)
            xf = 0.86 - 0.07 * k_waist - 0.03 * k_hip
            yf = 0.82 - 0.05 * k_waist - 0.035 * k_hip
            k_sh = clamp01((z - 1.34) / 0.12) * clamp01((ax - 0.07) / 0.09)
            xf *= 1.0 - 0.14 * k_sh
            x = sx * ax * xf
            y *= yf
        elif z < 0.84:                         # legs: slimmer
            cx = 0.114 * sx
            if ax > 0.02:
                x = cx + (x - cx) * 0.84
                y = 0.05 + (y - 0.05) * 0.84
        v.co = (x, y, z)
    body.data.update()


step("slim body", slim_body)


# ---------------------------------------------------------------- pose, baked to rest
def pose_krishna():
    """Right arm forward on the reins, left arm relaxed near the hip, then bake to rest."""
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
        if side == "r":
            # rein hand: elbow a little out, forearm forward and down, hand closed on the reins
            turn(arm.pose.bones["upperarm_r"], (-0.24, -0.06, -0.968))
            turn(arm.pose.bones["lowerarm_r"], (-0.12, -0.72, -0.68))
            turn(arm.pose.bones["hand_r"], (-0.08, -0.80, -0.59))
        else:
            # left arm hangs relaxed, slightly bent, hand beside the hip
            turn(arm.pose.bones["upperarm_l"], (0.13, 0.03, -0.99))
            turn(arm.pose.bones["lowerarm_l"], (0.02, -0.28, -0.96))
            turn(arm.pose.bones["hand_l"], (0.01, -0.24, -0.97))
        bpy.context.view_layer.update()
        grip = side == "r"
        for f in ("index", "middle", "ring", "pinky"):
            c2 = (22, 30, 34, 38)[("index", "middle", "ring", "pinky").index(f)] if grip else 18
            c3 = (28, 36, 40, 44)[("index", "middle", "ring", "pinky").index(f)] if grip else 22
            for seg, ang in (("02", c2), ("03", c3)):
                pb = arm.pose.bones.get(f"{f}_{seg}_{side}")
                if pb is not None:
                    pb.rotation_mode = "XYZ"
                    pb.rotation_euler = (math.radians(ang), 0, 0)
        for seg, ang in (("02", 3 if grip else 8), ("03", 4 if grip else 10)):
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


step("pose", pose_krishna)


# ---------------------------------------------------------------- face: calm gentle smile, bigger eyes
def soften_face():
    n = 0
    for v in body.data.vertices:
        x, y, z = v.co
        if y < -0.03 and 1.590 < z < 1.690 and abs(x) < 0.070:
            # lift the mouth corners (gentle closed smile)
            d = ((abs(x) - 0.030) / 0.015) ** 2 + ((z - 1.633) / 0.012) ** 2 + ((y + 0.088) / 0.035) ** 2
            w = math.exp(-d)
            if w > 0.03:
                v.co.z += 0.0078 * w
                v.co.x += 0.0030 * w * (1.0 if x > 0 else -1.0)
                v.co.y += 0.0018 * w
                n += 1
            # raise the cheeks a little (smiling cheeks)
            d2 = ((abs(x) - 0.046) / 0.018) ** 2 + ((z - 1.670) / 0.016) ** 2 + ((y + 0.078) / 0.035) ** 2
            w2 = math.exp(-d2)
            if w2 > 0.05:
                v.co.z += 0.0022 * w2
                v.co.y -= 0.0012 * w2
            # softer, fuller lower lip
            d3 = (x / 0.020) ** 2 + ((z - 1.611) / 0.010) ** 2 + ((y + 0.085) / 0.030) ** 2
            w3 = math.exp(-d3)
            if w3 > 0.05:
                v.co.y -= 0.0024 * w3
    # slimmer jaw and chin: a softer, younger face outline
    for v in body.data.vertices:
        x, y, z = v.co
        if 1.575 < z < 1.675 and abs(x) < 0.075 and y < 0.02:
            g = math.exp(-((z - 1.615) / 0.040) ** 2) * clamp01(1.0 - abs(x) / 0.075)
            v.co.x *= 1.0 - 0.115 * g
            if z < 1.605:
                v.co.z += 0.007 * g
    # slightly narrower nose
    for v in body.data.vertices:
        x, y, z = v.co
        if 1.630 < z < 1.705 and y < -0.070 and abs(x) < 0.034:
            k = clamp01((0.034 - abs(x)) / 0.030) * clamp01((-0.070 - y) / 0.030)
            v.co.x *= 1.0 - 0.10 * k
    body.data.update()
    log("smile verts", n)


step("smile", soften_face)


def enlarge_eyes(fx=1.06, fz=1.09, fy=1.03):
    """Make the eyes a little larger and more open (calm, expressive gaze)."""
    verts = eyes.data.vertices
    cx = {1.0: sum(v.co.x for v in verts if v.co.x > 0) / max(1, sum(1 for v in verts if v.co.x > 0)),
          -1.0: sum(v.co.x for v in verts if v.co.x < 0) / max(1, sum(1 for v in verts if v.co.x < 0))}
    cz = sum(v.co.z for v in verts) / len(verts)
    cy = sum(v.co.y for v in verts) / len(verts)
    for v in verts:
        sx = 1.0 if v.co.x >= 0 else -1.0
        v.co.x = cx[sx] + (v.co.x - cx[sx]) * fx
        v.co.z = cz + (v.co.z - cz) * fz
        v.co.y = cy + (v.co.y - cy) * fy
    eyes.data.update()
    log("eyes enlarged", round(fx, 2), round(fz, 2))


step("eyes", enlarge_eyes)


def blue_eyes():
    """Recolour the eye map: cool white sclera, dark brown iris, deep-blue lids."""
    import numpy as np
    img = None
    for im in bpy.data.images:
        if "Eye_Brown" in im.name and im.size[0] > 0:
            img = im
            break
    if img is None:
        log("WARNING: eye texture not found")
        return
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = 0.50 * w, 0.495 * h
    inside = ((xx - cx) / (0.295 * w)) ** 2 + ((yy - cy) / (0.150 * h)) ** 2
    rgb = px[:, :, :3]
    lum = rgb.mean(axis=2)
    sat = rgb[:, :, 0] - rgb[:, :, 2]
    out = rgb.copy()
    sclera = (inside <= 1.0) & (sat < 0.24)
    iris = (inside <= 1.0) & (sat >= 0.24)
    skin = inside > 1.0
    shade = np.clip(lum / 0.52, 0.35, 1.25)
    # sclera: soft cool white, keep the painted shading
    out[sclera] = np.stack([0.64 * shade, 0.69 * shade, 0.79 * shade], axis=-1)[sclera]
    # iris / pupil / lash: dark brown, highlight stays bright
    hi = (inside <= 1.0) & (lum > 0.80)
    dark = np.stack([0.135 * shade, 0.065 * shade, 0.042 * shade], axis=-1)
    out[iris] = dark[iris]
    out[hi] = rgb[hi]
    # lids / socket: blue skin
    blue = np.stack([0.150 * shade, 0.265 * shade, 0.560 * shade], axis=-1)
    out[skin] = blue[skin]
    new = bpy.data.images.new("Krishna_Eyes", w, h, alpha=True)
    new.colorspace_settings.name = img.colorspace_settings.name
    full = px.copy()
    full[:, :, :3] = np.clip(out, 0.0, 1.0)
    new.pixels = full.reshape(-1).tolist()
    tmpdir = os.path.join(os.environ.get("TMPDIR", "/tmp"), "krishna_tex")
    os.makedirs(tmpdir, exist_ok=True)
    path = os.path.join(tmpdir, "krishna_eyes.png")
    new.filepath_raw = path
    new.file_format = "PNG"
    new.save()
    new.reload()
    swapped = 0
    for mat in eyes.data.materials:
        for nd in mat.node_tree.nodes:
            if nd.type == "TEX_IMAGE" and nd.image == img:
                nd.image = new
                swapped += 1
    log("blue eyes applied, texture nodes swapped:", swapped)


step("blue eyes", blue_eyes)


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
    """Front surface y, pulling x toward the centre line if the ray misses."""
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
    """Height of the upper body surface at (x, y), for cloth that lies over the shoulder."""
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


# ---------------------------------------------------------------- deep blue skin texture
def blue_skin():
    """Recolour the kit's skin base-colour map to deep blue, keeping all its painted shading."""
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
    t = np.clip(lum / max(0.25, med * 1.20), 0.0, 1.15)
    out = np.empty_like(px)
    out[:, 0] = np.clip(0.150 * t ** 1.75 + 0.020 * t, 0.0, 1.0)   # R: dark in shadow
    out[:, 1] = np.clip(0.270 * t ** 1.25 + 0.030 * t, 0.0, 1.0)   # G
    out[:, 2] = np.clip(0.640 * (0.30 + 0.70 * t), 0.0, 1.0)       # B: stays blue
    out[:, 3] = px[:, 3]
    new = bpy.data.images.new("Krishna_Skin_Blue", w, h, alpha=True)
    new.colorspace_settings.name = img.colorspace_settings.name
    new.pixels = out.reshape(-1).tolist()
    tmpdir = os.path.join(os.environ.get("TMPDIR", "/tmp"), "krishna_tex")
    os.makedirs(tmpdir, exist_ok=True)
    path = os.path.join(tmpdir, "krishna_skin_blue.png")
    new.filepath_raw = path
    new.file_format = "PNG"
    new.save()
    new.reload()
    # point the body material's base-colour texture at the blue map
    mat = body.data.materials[0]
    swapped = 0
    for nd in mat.node_tree.nodes:
        if nd.type == "TEX_IMAGE" and nd.image == img:
            nd.image = new
            swapped += 1
    # slightly glossy skin
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        for key, val in (("Coat Weight", 0.12), ("Coat Roughness", 0.22)):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = val
    log("blue skin applied, texture nodes swapped:", swapped, "->", path)


step("blue skin", blue_skin)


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
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.6
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        bmp.inputs["Distance"].default_value = 0.004
        nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value = max(0.05, rough - 0.08)
        ramp.inputs["To Max"].default_value = min(1.0, rough + 0.10)
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        nt.links.new(ramp.outputs["Result"], b.inputs["Roughness"])
    return m


M = {
    "saffron": pr_mat("silk_saffron", (0.78, 0.36, 0.030), rough=0.46, coat=0.15, bump=0.22, bump_scale=150),
    "saffron_light": pr_mat("silk_saffron_light", (0.88, 0.46, 0.045), rough=0.44, coat=0.15, bump=0.22, bump_scale=150),
    "saffron_dark": pr_mat("silk_saffron_dark", (0.56, 0.22, 0.020), rough=0.55, bump=0.22, bump_scale=150),
    "gold": pr_mat("gold", (0.72, 0.48, 0.110), rough=0.30, metal=1.0),
    "gold_bright": pr_mat("gold_bright", (0.92, 0.66, 0.200), rough=0.20, metal=1.0),
    "gold_soft": pr_mat("gold_soft", (0.60, 0.40, 0.110), rough=0.42, metal=0.95),
    "hair": pr_mat("hair", (0.030, 0.023, 0.029), rough=0.36, coat=0.30, coat_rough=0.24, bump=0.32, bump_scale=85),
    "hair_hi": pr_mat("hair_highlight", (0.052, 0.040, 0.050), rough=0.33, coat=0.34, coat_rough=0.22, bump=0.32, bump_scale=85),
    "brow": pr_mat("brow_hair", (0.014, 0.011, 0.014), rough=0.55, bump=0.25, bump_scale=90),
    "gem_green": pr_mat("gem_green", (0.015, 0.42, 0.13), rough=0.06, coat=1.0, coat_rough=0.03),
    "gem_red": pr_mat("gem_red", (0.48, 0.020, 0.030), rough=0.07, coat=1.0, coat_rough=0.03),
    "peacock_green": pr_mat("peacock_green", (0.012, 0.29, 0.16), rough=0.32, metal=0.25, coat=0.35, bump=0.10, bump_scale=220),
    "peacock_blue": pr_mat("peacock_blue", (0.018, 0.16, 0.40), rough=0.32, metal=0.25, coat=0.35, bump=0.10, bump_scale=220),
    "peacock_gold": pr_mat("peacock_gold", (0.86, 0.56, 0.10), rough=0.34, metal=0.55),
    "peacock_deep": pr_mat("peacock_deep", (0.008, 0.025, 0.26), rough=0.22, coat=0.6),
    "stem": pr_mat("feather_stem", (0.45, 0.42, 0.20), rough=0.5),
    "marigold_white": pr_mat("marigold_white", (0.97, 0.89, 0.84), rough=0.82, bump=0.90, bump_scale=320),
    "marigold_orange": pr_mat("marigold_orange", (0.92, 0.25, 0.010), rough=0.82, bump=0.90, bump_scale=320),
    "leaf": pr_mat("garland_leaf", (0.030, 0.140, 0.035), rough=0.58, bump=0.30, bump_scale=120),
    "bamboo": pr_mat("bamboo", (0.60, 0.40, 0.15), rough=0.42, coat=0.12, bump=0.15, bump_scale=90),
    "bamboo_dark": pr_mat("bamboo_dark", (0.24, 0.14, 0.05), rough=0.55),
    "tilak": pr_mat("tilak_white", (0.96, 0.88, 0.58), rough=0.45),
    "tilak_red": pr_mat("tilak_red", (0.72, 0.04, 0.03), rough=0.45),
    "sandal": pr_mat("sandal_sole", (0.060, 0.038, 0.024), rough=0.80),
    "leather": pr_mat("leather", (0.11, 0.055, 0.030), rough=0.60, bump=0.30, bump_scale=35),
    "ground": pr_mat("ground", (0.38, 0.33, 0.27), rough=0.95),
}
SAF, SAF_L, SAF_D = M["saffron"], M["saffron_light"], M["saffron_dark"]
GOLD, GOLD_B, GOLD_S = M["gold"], M["gold_bright"], M["gold_soft"]
HAIR, BROW = M["hair"], M["brow"]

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
