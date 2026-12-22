extends RefCounted

## Puts a cut soldier into a real ground pose after his death clip has stopped.
##
## The knight model has no ground pose of its own, so its Death clip leaves the
## body on straight arms and legs, which reads as a rock. This helper sets the
## skeleton bones directly on one instance:
##   - the knees fold under the hips and the shins lie behind them,
##   - the spine bends so the chest turns down,
##   - the head turns so one cheek is near the ground,
##   - the arm on the open side falls out.
## Then it skins the posed mesh and moves the model down or up until the lowest
## point of the mesh rests exactly on the ground at y = 0.
##
## The side is "left" or "right": the side he falls onto. The arm on the other
## side is the one that falls out.

const GROUND_Y := 0.0
const AXIS_X := Vector3.RIGHT
const AXIS_Y := Vector3.UP
const AXIS_Z := Vector3.BACK


## Pose the skeleton of `node` and rest it on the ground.
## Returns the lowest mesh point before the model was moved, in meters.
static func lay_down(node: Node3D, side: String) -> float:
	if node == null:
		return 0.0
	var skel := _find_skeleton(node)
	var mesh := _find_mesh(node)
	if skel == null or mesh == null:
		return 0.0

	var left := side == "left"
	# Mirror the pose for the other side.
	var flip := 1.0 if left else -1.0

	# The chest turns down onto the ground.
	_bend(skel, "Abdomen", AXIS_X, deg_to_rad(4.0))
	_bend(skel, "Torso", AXIS_X, deg_to_rad(3.0))

	# One cheek rolls to the ground, and the neck keeps the helm from digging
	# into it, so the body rests on its chest and not on the head.
	_bend(skel, "Neck", AXIS_X, deg_to_rad(-12.0))
	_bend(skel, "Neck", AXIS_Y, deg_to_rad(10.0) * flip)
	_bend(skel, "Head", AXIS_Y, deg_to_rad(38.0) * flip)

	# The knees fold under the hips.
	_bend(skel, "UpperLeg.L", AXIS_X, deg_to_rad(28.0))
	_bend(skel, "UpperLeg.R", AXIS_X, deg_to_rad(20.0))

	# The arm on the open side falls out to the side.
	var free := "R" if left else "L"
	_bend(skel, "UpperArm." + free, AXIS_X, deg_to_rad(40.0))
	_bend(skel, "LowerArm." + free, AXIS_X, deg_to_rad(-10.0))

	if skel.has_method("force_update_all_bone_transforms"):
		skel.force_update_all_bone_transforms()

	# Move the model so the lowest vertex of the posed mesh sits on the ground.
	var low := lowest_y(mesh, skel)
	node.position.y -= low - GROUND_Y
	# The ring scene rewrites the node position every frame, so keep the height
	# where the pose put it.
	node.set_meta("fallen_y", node.position.y)
	var after := lowest_y(mesh, skel)
	print("FALLEN %s side %s lowest %.4f -> %.4f" % [node.name, side, low, after])
	return low


## World height of the lowest vertex of the mesh in its current pose.
## The vertices are skinned here, so the value follows the bones exactly.
static func lowest_y(mesh: MeshInstance3D, skel: Skeleton3D) -> float:
	if mesh == null or mesh.mesh == null:
		return 0.0
	var low := INF
	var xf := mesh.global_transform
	var pose_xf := _skin_transforms(mesh, skel)
	for s in range(mesh.mesh.get_surface_count()):
		var arrays := mesh.mesh.surface_get_arrays(s)
		if arrays.is_empty():
			continue
		var raw_v = arrays[Mesh.ARRAY_VERTEX]
		if raw_v == null:
			continue
		var verts: PackedVector3Array = raw_v
		var raw_b = arrays[Mesh.ARRAY_BONES] if arrays.size() > Mesh.ARRAY_BONES else null
		var raw_w = arrays[Mesh.ARRAY_WEIGHTS] if arrays.size() > Mesh.ARRAY_WEIGHTS else null
		if raw_b == null or raw_w == null or pose_xf.is_empty():
			for v in verts:
				low = minf(low, (xf * v).y)
			continue
		var bones: PackedInt32Array = raw_b
		var weights: PackedFloat32Array = raw_w
		for k in range(verts.size()):
			var p := Vector3.ZERO
			for j in range(4):
				var w := weights[k * 4 + j]
				if w <= 0.0:
					continue
				var bi := bones[k * 4 + j]
				if bi < 0 or bi >= pose_xf.size():
					continue
				p += (pose_xf[bi] * verts[k]) * w
			low = minf(low, (xf * p).y)
	return 0.0 if low == INF else low


## Skinning transform per joint: current pose times the inverse bind pose.
## The mesh's bone indices count the skin's joints, not the skeleton's bones,
## so the skin decides which bone each joint follows.
static func _skin_transforms(mesh: MeshInstance3D, skel: Skeleton3D) -> Array:
	if skel == null:
		return []
	var out := []
	var skin := mesh.skin
	if skin != null and skin.get_bind_count() > 0:
		for j in range(skin.get_bind_count()):
			var bone := skin.get_bind_bone(j)
			if bone < 0:
				bone = skel.find_bone(skin.get_bind_name(j))
			if bone < 0:
				out.append(Transform3D.IDENTITY)
			else:
				out.append(skel.get_bone_global_pose(bone) * skin.get_bind_pose(j))
		return out
	var rest := []
	for i in range(skel.get_bone_count()):
		var parent := skel.get_bone_parent(i)
		rest.append(skel.get_bone_rest(i) if parent < 0 else rest[parent] * skel.get_bone_rest(i))
	for i in range(skel.get_bone_count()):
		out.append(skel.get_bone_global_pose(i) * rest[i].affine_inverse())
	return out


## Turn one bone about one of its own axes, keeping the joint where it is.
## The rotation is relative to the bone's parent, so a child bone follows its
## parent the way a limb follows the body.
static func _bend(skel: Skeleton3D, bone: String, axis: Vector3, angle: float) -> void:
	var idx := skel.find_bone(bone)
	if idx < 0:
		return
	var pose := skel.get_bone_pose(idx)
	pose.basis = pose.basis * Basis(Quaternion(axis, angle))
	skel.set_bone_pose(idx, pose)


static func _find_skeleton(node: Node) -> Skeleton3D:
	if node is Skeleton3D:
		return node as Skeleton3D
	for child in node.get_children():
		var found := _find_skeleton(child)
		if found != null:
			return found
	return null


static func _find_mesh(node: Node) -> MeshInstance3D:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null and mi.mesh.get_surface_count() > 0:
			return mi
	for child in node.get_children():
		var found := _find_mesh(child)
		if found != null:
			return found
	return null
