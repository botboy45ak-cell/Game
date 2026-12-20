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
	return node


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
