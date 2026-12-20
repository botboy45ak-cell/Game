extends RefCounted

## Builds one army in ranks.
## Soldiers are the rigged CC0 Quaternius base character (assets/characters/base_human_knight.glb),
## tinted in the team colour, with a spear and a shield. If that file is missing, the
## old primitive soldier is used instead.
## Both armies face each other across the field: side 1.0 looks toward -X, side -1.0 toward +X.

const SOLDIER_PATH := "res://assets/characters/base_human_knight.glb"
const SOLDIER_HEIGHT := 1.75


static func build(parent: Node3D, origin: Vector3, body_color: Color, metal: Color, cols: int, rows: int, spacing: float, side: float) -> void:
	if ResourceLoader.exists(SOLDIER_PATH):
		var packed := load(SOLDIER_PATH) as PackedScene
		if packed != null:
			_build_models(parent, packed, origin, body_color, metal, cols, rows, spacing, side)
			return
	_build_primitives(parent, origin, body_color, metal, cols, rows, spacing, side)


static func _build_models(parent: Node3D, packed: PackedScene, origin: Vector3, body_color: Color, metal: Color, cols: int, rows: int, spacing: float, side: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(absf(origin.x) * 17.0) + 7
	for r in range(rows):
		for c in range(cols):
			var soldier := packed.instantiate() as Node3D
			if soldier == null:
				continue
			parent.add_child(soldier)
			var scale_fit := _fit_scale(soldier)
			var pos := origin + Vector3(c * spacing * side, 0, -r * spacing)
			pos.x += sin(float(r) * 1.7 + float(c)) * 0.22
			pos.z += cos(float(c) * 1.3) * 0.15
			soldier.position = pos
			soldier.rotation_degrees = Vector3(0, -90.0 * side + rng.randf_range(-6.0, 6.0), 0)
			soldier.scale = Vector3.ONE * scale_fit * rng.randf_range(0.96, 1.04)
			_tint(soldier, body_color)
			_gear(soldier, metal, body_color)
			_animate(soldier, rng)


# Scales the model so it stands SOLDIER_HEIGHT tall, whatever the source units are.
static func _fit_scale(node: Node3D) -> float:
	var height := 0.0
	for mi in _mesh_instances(node):
		var box := mi.get_aabb()
		var top := mi.transform.origin.y + box.end.y
		var bottom := mi.transform.origin.y + box.position.y
		height = maxf(height, top - minf(bottom, 0.0))
	if height <= 0.01:
		return 1.0
	return SOLDIER_HEIGHT / height


static func _tint(node: Node3D, color: Color) -> void:
	for mi in _mesh_instances(node):
		if mi.mesh == null:
			continue
		for i in range(mi.mesh.get_surface_count()):
			var mat := mi.get_active_material(i) as StandardMaterial3D
			if mat == null:
				continue
			var mat_name := mat.resource_name.to_lower()
			if mat_name.contains("armor") or mat_name.contains("cloth") or mat_name.contains("metal"):
				var copy := mat.duplicate() as StandardMaterial3D
				copy.albedo_color = color
				copy.albedo_texture = null
				copy.metallic = 0.25
				copy.roughness = 0.65
				copy.resource_name = mat.resource_name
				mi.set_surface_override_material(i, copy)


# A spear in the right hand and a shield on the left arm.
static func _gear(soldier: Node3D, metal: Color, cloth: Color) -> void:
	var metal_mat := StandardMaterial3D.new()
	metal_mat.albedo_color = metal
	metal_mat.metallic = 0.6
	metal_mat.roughness = 0.35
	var cloth_mat := StandardMaterial3D.new()
	cloth_mat.albedo_color = cloth.darkened(0.25)
	cloth_mat.roughness = 0.8

	var shaft := MeshInstance3D.new()
	var shaft_mesh := CylinderMesh.new()
	shaft_mesh.top_radius = 0.022
	shaft_mesh.bottom_radius = 0.03
	shaft_mesh.height = 2.3
	shaft_mesh.radial_segments = 5
	shaft.mesh = shaft_mesh
	shaft.material_override = metal_mat
	shaft.position = Vector3(0.28, 1.15, 0.05)
	shaft.rotation_degrees = Vector3(6, 0, -3)
	soldier.add_child(shaft)

	var tip := MeshInstance3D.new()
	var tip_mesh := CylinderMesh.new()
	tip_mesh.top_radius = 0.0
	tip_mesh.bottom_radius = 0.05
	tip_mesh.height = 0.28
	tip_mesh.radial_segments = 5
	tip.mesh = tip_mesh
	tip.material_override = metal_mat
	tip.position = Vector3(0.30, 2.38, 0.11)
	soldier.add_child(tip)

	var shield := MeshInstance3D.new()
	var shield_mesh := BoxMesh.new()
	shield_mesh.size = Vector3(0.06, 0.62, 0.48)
	shield.mesh = shield_mesh
	shield.material_override = cloth_mat
	shield.position = Vector3(-0.32, 1.12, 0.10)
	shield.rotation_degrees = Vector3(0, 0, 8)
	soldier.add_child(shield)


static func _animate(soldier: Node3D, rng: RandomNumberGenerator) -> void:
	var ap := soldier.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap == null:
		return
	var names := ap.get_animation_list()
	var want := "Idle"
	for n in names:
		if String(n).to_lower().ends_with("idle"):
			want = n
			break
	if not ap.has_animation(want):
		return
	var anim := ap.get_animation(want)
	if anim != null:
		anim.loop_mode = Animation.LOOP_LINEAR
		ap.play(want)
		ap.seek(rng.randf() * anim.length, true)
		ap.speed_scale = rng.randf_range(0.85, 1.1)


static func _mesh_instances(node: Node) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	if node is MeshInstance3D:
		out.append(node as MeshInstance3D)
	for child in node.get_children():
		out.append_array(_mesh_instances(child))
	return out


# Old primitive soldier, used when the character file is missing.
static func _build_primitives(parent: Node3D, origin: Vector3, body_color: Color, metal: Color, cols: int, rows: int, spacing: float, side: float) -> void:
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
