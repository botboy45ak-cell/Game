extends RefCounted

## Puts a character model in a scene: scaled to a set height, centred on its
## own feet and turned to face a direction. Used for Arjuna and Krishna so both
## read at the same size in the world.


static func stand(parent: Node3D, path: String, height: float, base: Vector3, rot_deg: float) -> Node3D:
	if not ResourceLoader.exists(path):
		return null
	var packed := load(path) as PackedScene
	if packed == null:
		return null
	var node := packed.instantiate() as Node3D
	if node == null:
		return null
	node.position = Vector3.ZERO
	node.rotation_degrees = Vector3.ZERO
	parent.add_child(node)

	# Scale first, so the height is right, then find the feet.
	var box := _aabb(node)
	if box.size.y > 0.001:
		node.scale = Vector3.ONE * (height / box.size.y)
		box = _aabb(node)

	var centre := box.get_center()
	node.position = base + Vector3(-centre.x, -box.position.y, -centre.z)
	node.rotation_degrees = Vector3(0.0, rot_deg, 0.0)
	# The named characters breathe on their own; crowds stay still and cheap.
	if path.contains("arjuna") or path.contains("krishna") or path.contains("bhishma"):
		breathe(node, 0.0)
	return node


# A cheap idle: the whole model swells a little and settles, about 2 cm on a
# 1.9 m figure, so a standing character never looks frozen.
static func breathe(node: Node3D, phase: float = 0.0) -> void:
	if node == null:
		return
	var base_scale := node.scale
	var up := Vector3(base_scale.x, base_scale.y * 1.012, base_scale.z)
	var tween := node.create_tween()
	node.set_meta("idle_tween", tween)
	node.set_meta("idle_scale", base_scale)
	if phase > 0.0:
		tween.tween_interval(phase)
	tween.set_loops()
	tween.tween_property(node, "scale", up, 2.1).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(node, "scale", base_scale, 2.1).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


# Stops the idle and puts the model back at its real size, for a character who
# has fallen or left the field.
static func stop_idle(node: Node3D) -> void:
	if node == null:
		return
	if node.has_meta("idle_tween"):
		var tween = node.get_meta("idle_tween")
		if tween != null:
			tween.kill()
	if node.has_meta("idle_scale"):
		node.scale = node.get_meta("idle_scale")


static func _aabb(root: Node3D) -> AABB:
	var result := AABB()
	var first := true
	for mi in _meshes(root):
		var mesh_instance := mi as MeshInstance3D
		var box: AABB = mesh_instance.global_transform * mesh_instance.get_aabb()
		if first:
			result = box
			first = false
		else:
			result = result.merge(box)
	return result


static func _meshes(node: Node) -> Array:
	var found := []
	if node is MeshInstance3D:
		found.append(node)
	for child in node.get_children():
		found.append_array(_meshes(child))
	return found
