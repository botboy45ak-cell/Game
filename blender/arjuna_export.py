"""Arjuna v8 export module: final proportions, mesh merge, texture shrink, GLB size report."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
import struct
import tempfile
import traceback
from arjuna_core import *  # noqa: F401,F403
from arjuna_core import _bvh, _kd  # noqa: F401
from arjuna_kit import *  # noqa: F401,F403

P0, P1 = 0.971, 1.50      # hip and shoulder heights before the leg lengthening
LEG_STRETCH = 1.06        # legs 6% longer
TORSO_SCALE = 0.985       # torso 1.5% shorter, so the total height stays close to v7
KEEP_UV = ("SuperHero_Male", "Eyes")


def zmap(z):
    """Stretch the legs, keep the torso close, leave head and props above the shoulders alone."""
    if z <= P0:
        return z * LEG_STRETCH
    z1 = P0 * LEG_STRETCH
    if z <= P1:
        return z1 + (z - P0) * TORSO_SCALE
    return z1 + (P1 - P0) * TORSO_SCALE + (z - P1)


def _apply_xf(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(False)


def _mesh_objects():
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name != "GroundPlane"]


def make_all_skinned():
    """Turn bone-parented props into armature-skinned meshes (weight 1 to their bone)."""
    for o in list(_mesh_objects()):
        if o.parent_type != "BONE":
            continue
        bone = o.parent_bone
        w = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = w
        _apply_xf(o)
        o.vertex_groups.clear()
        vg = o.vertex_groups.new(name=bone)
        vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
        o.parent = arm
        o.parent_type = "OBJECT"
        o.matrix_parent_inverse = Matrix.Identity(4)
        o.matrix_world = Matrix.Identity(4)
        for m in list(o.modifiers):
            if m.type == "ARMATURE":
                o.modifiers.remove(m)
        md = o.modifiers.new("Armature", "ARMATURE")
        md.object = arm


def lengthen_legs():
    """Longer legs: stretch everything below the hip and slightly shorten the torso."""
    for o in _mesh_objects():
        if (o.matrix_world - Matrix.Identity(4)).to_3x3().median_scale > 1e-6 or \
                o.matrix_world.translation.length > 1e-6:
            w = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = w
            _apply_xf(o)
            o.parent = arm
            o.matrix_world = Matrix.Identity(4)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for eb in arm.data.edit_bones:
        eb.head.z = zmap(eb.head.z)
        eb.tail.z = zmap(eb.tail.z)
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in _mesh_objects():
        for v in o.data.vertices:
            v.co.z = zmap(v.co.z)
        o.data.update()
    top = max(v.co.z for v in body.data.vertices)
    log("legs lengthened: body top", round(top, 3))


def finalize():
    make_all_skinned()
    lengthen_legs()


def strip_layers(o):
    """Drop the extra UV / colour layers the glTF importer adds beside the ones the material uses."""
    for name in ("UVMap.001", "Color.001"):
        uv = o.data.uv_layers.get(name)
        if uv is not None:
            o.data.uv_layers.remove(uv)
        col = o.data.color_attributes.get(name)
        if col is not None:
            o.data.color_attributes.remove(col)


def merge_and_simplify(ratio=0.5, min_verts=400):
    """Strip unused layers, merge meshes by material and decimate the heavier merged meshes."""
    meshes = _mesh_objects()
    for o in meshes:
        if o.name in KEEP_UV:
            strip_layers(o)
            continue
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        while o.data.color_attributes:
            o.data.color_attributes.remove(o.data.color_attributes[0])
    groups = {}
    for o in meshes:
        mats = [m for m in o.data.materials if m is not None]
        if o.name in KEEP_UV or len(mats) != 1:
            key = ("keep", o.name)
        else:
            key = ("mat", mats[0].name)
        groups.setdefault(key, []).append(o)
    before = sum(len(o.data.vertices) for o in meshes)
    merged = []
    for key, objs in groups.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        active = objs[0]
        bpy.context.view_layer.objects.active = active
        if len(objs) > 1:
            bpy.ops.object.join()
        merged.append(active)
    log("merged", len(meshes), "meshes into", len(merged), "objects")
    for o in merged:
        if o.name in KEEP_UV:
            continue
        n = len(o.data.vertices)
        if n < min_verts:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        mod = o.modifiers.new("dec", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = ratio
        bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        o.data.validate(verbose=False)
        log("decimate", o.name, n, "->", len(o.data.vertices))
    after = sum(len(o.data.vertices) for o in _mesh_objects())
    log("verts", before, "->", after)


def shrink_images(max_size=1024):
    """Downscale the big kit textures to max_size and save them as JPEG to cut the GLB size."""
    tmpdir = os.path.join(tempfile.gettempdir(), "arjuna_tex")
    os.makedirs(tmpdir, exist_ok=True)
    for img in list(bpy.data.images):
        if img.source != "FILE" or img.size[0] == 0 or max(img.size) <= max_size:
            continue
        w, h = img.size
        img.scale(max_size, max_size)
        stem = "".join(ch if ch.isalnum() or ch == "_" else "_" for ch in img.name)[:40]
        out = os.path.join(tmpdir, stem + ".jpg")
        ok = False
        try:
            img.filepath_raw = out
            img.file_format = "JPEG"
            img.save()
            ok = os.path.exists(out) and os.path.getsize(out) > 0
        except Exception:
            traceback.print_exc()
        if ok:
            img.filepath = out
            img.reload()
            log("texture", img.name, (w, h), "->", tuple(img.size), "jpeg", os.path.getsize(out))
        else:
            log("WARNING: texture shrink failed for", img.name, "size", tuple(img.size))


def glb_stats(path):
    with open(path, "rb") as f:
        f.read(12)
        clen, _ct = struct.unpack("<II", f.read(8))
        j = json.loads(f.read(clen))
        blen, _bt = struct.unpack("<II", f.read(8))
    acc = j.get("accessors", [])
    verts = 0
    for m in j.get("meshes", []):
        for pr in m.get("primitives", []):
            verts += acc[pr["attributes"]["POSITION"]]["count"]
    imgs = []
    for im in j.get("images", []):
        bv = j["bufferViews"][im["bufferView"]]
        imgs.append((im.get("name"), im.get("mimeType"), round(bv["byteLength"] / 1e6, 2)))
    total = (clen + blen + 28) / 1e6
    log("GLB size MB", round(total, 2), "| meshes", len(j.get("meshes", [])), "| verts", verts,
        "| materials", len(j.get("materials", [])), "| images", imgs)
    return total


def export_model(path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        if o.type in ("MESH", "ARMATURE"):
            o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path), export_format="GLB", use_selection=True,
                              export_morph=False, export_skins=True, export_animations=False,
                              export_image_format="AUTO", export_normals=True, export_tangents=False)
    log("EXPORTED", path)
    return glb_stats(path)
