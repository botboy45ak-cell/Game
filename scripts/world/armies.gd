extends RefCounted

## Builds one army: soldiers with heads, helmets and spears, in ranks.


static func build(parent: Node3D, origin: Vector3, body_color: Color, metal: Color, cols: int, rows: int, spacing: float, side: float) -> void:
	var body := CapsuleMesh.new()
	body.radius = 0.22
	body.height = 1.1
	var head := SphereMesh.new()
	head.radius = 0.15
	head.height = 0.30
	var helmet := CylinderMesh.new()
	helmet.top_radius = 0.09
	helmet.bottom_radius = 0.19
	helmet.height = 0.22
	helmet.radial_segments = 8
	var spear := CylinderMesh.new()
	spear.top_radius = 0.02
	spear.bottom_radius = 0.03
	spear.height = 2.6
	spear.radial_segments = 5

	var body_mat := StandardMaterial3D.new()
	body_mat.albedo_color = body_color
	body_mat.roughness = 0.85
	var head_mat := StandardMaterial3D.new()
	head_mat.albedo_color = Color(0.45, 0.33, 0.26)
	head_mat.roughness = 0.9
	var metal_mat := StandardMaterial3D.new()
	metal_mat.albedo_color = metal
	metal_mat.metallic = 0.55
	metal_mat.roughness = 0.4

	var body_mesh := body.duplicate()
	body_mesh.material = body_mat
	var head_mesh := head.duplicate()
	head_mesh.material = head_mat
	var helmet_mesh := helmet.duplicate()
	helmet_mesh.material = metal_mat
	var spear_mesh := spear.duplicate()
	spear_mesh.material = metal_mat

	var count := cols * rows
	var bm := MultiMesh.new()
	var hm := MultiMesh.new()
	var km := MultiMesh.new()
	var sm := MultiMesh.new()
	for mm in [bm, hm, km, sm]:
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.instance_count = count
	bm.mesh = body_mesh
	hm.mesh = head_mesh
	km.mesh = helmet_mesh
	sm.mesh = spear_mesh

	var n := 0
	for r in range(rows):
		for c in range(cols):
			var pos := origin + Vector3(c * spacing * side, 0, -r * spacing)
			pos.x += sin(float(r) * 1.7 + float(c)) * 0.22
			pos.z += cos(float(c) * 1.3) * 0.15
			bm.set_instance_transform(n, Transform3D(Basis(), pos + Vector3(0, 0.7, 0)))
			hm.set_instance_transform(n, Transform3D(Basis(), pos + Vector3(0, 1.42, 0)))
			km.set_instance_transform(n, Transform3D(Basis(), pos + Vector3(0, 1.55, 0)))
			sm.set_instance_transform(n, Transform3D(Basis(Vector3.BACK, 0.06), pos + Vector3(0.30 * side, 1.30, 0)))
			n += 1

	for mm in [bm, hm, km, sm]:
		var node := MultiMeshInstance3D.new()
		node.multimesh = mm
		parent.add_child(node)
