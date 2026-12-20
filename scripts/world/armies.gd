extends RefCounted

## Builds one army in ranks.
## Soldiers are the rigged CC0 Quaternius base character (assets/characters/base_human_knight.glb),
## tinted in the team colour, with a steel helmet, a spear and a shield, breathing on the Idle clip.
## The base model is about 4.3 units tall in its own space, so it is scaled to 1.75 m and the
## gear is placed in metres under a node that undoes that scale.
## Both armies face each other across the field: side 1.0 looks toward -X, side -1.0 toward +X.

const SOLDIER_PATH := "res://assets/characters/base_human_knight.glb"
const SOLDIER_SCALE := 0.407
const GEAR_SCALE := 1.0 / 0.407


static func build(parent: Node3D, origin: Vector3, body_color: Color, metal: Color, cols: int, rows: int, spacing: float, side: float) -> void:
	var packed := load(SOLDIER_PATH) as PackedScene
	if packed == null:
		push_error("Soldier model missing: " + SOLDIER_PATH)
		return
	_build_models(parent, packed, origin, body_color, metal, cols, rows, spacing, side)


static func _build_models(parent: Node3D, packed: PackedScene, origin: Vector3, body_color: Color, metal: Color, cols: int, rows: int, spacing: float, side: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(absf(origin.x) * 17.0) + 7
	for r in range(rows):
		for c in range(cols):
			var soldier := packed.instantiate() as Node3D
			if soldier == null:
				continue
			parent.add_child(soldier)
			var pos := origin + Vector3(c * spacing * side, 0, -r * spacing)
			pos.x += sin(float(r) * 1.7 + float(c)) * 0.22
			pos.z += cos(float(c) * 1.3) * 0.15
			soldier.position = pos
			soldier.rotation_degrees = Vector3(0, -90.0 * side + rng.randf_range(-6.0, 6.0), 0)
			soldier.scale = Vector3.ONE * SOLDIER_SCALE * rng.randf_range(0.96, 1.04)
			_tint(soldier, body_color)
			_gear(soldier, metal, body_color)
			_animate(soldier, rng)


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
			elif mat_name.contains("skin"):
				# The base head is very bright under the dawn sun; keep it a warm tan.
				var skin := mat.duplicate() as StandardMaterial3D
				skin.albedo_color = Color(0.40, 0.29, 0.20)
				skin.albedo_texture = null
				skin.roughness = 0.85
				mi.set_surface_override_material(i, skin)


# A steel helmet, a spear in the right hand and a shield on the left arm.
static func _gear(soldier: Node3D, metal: Color, cloth: Color) -> void:
	var gear_root := Node3D.new()
	gear_root.scale = Vector3.ONE * GEAR_SCALE
	soldier.add_child(gear_root)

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
	gear_root.add_child(shaft)

	var tip := MeshInstance3D.new()
	var tip_mesh := CylinderMesh.new()
	tip_mesh.top_radius = 0.0
	tip_mesh.bottom_radius = 0.05
	tip_mesh.height = 0.28
	tip_mesh.radial_segments = 5
	tip.mesh = tip_mesh
	tip.material_override = metal_mat
	tip.position = Vector3(0.30, 2.38, 0.11)
	gear_root.add_child(tip)

	# A steel helmet over the head, with a crest.
	var helmet := MeshInstance3D.new()
	var helmet_mesh := SphereMesh.new()
	helmet_mesh.radius = 0.19
	helmet_mesh.height = 0.36
	helmet_mesh.radial_segments = 10
	helmet_mesh.rings = 5
	helmet.mesh = helmet_mesh
	helmet.material_override = metal_mat
	helmet.position = Vector3(0, 1.66, 0.0)
	helmet.scale = Vector3(1.05, 0.9, 1.1)
	gear_root.add_child(helmet)

	var crest := MeshInstance3D.new()
	var crest_mesh := BoxMesh.new()
	crest_mesh.size = Vector3(0.05, 0.12, 0.30)
	crest.mesh = crest_mesh
	crest.material_override = cloth_mat
	crest.position = Vector3(0, 1.86, 0.0)
	gear_root.add_child(crest)

	var shield := MeshInstance3D.new()
	var shield_mesh := BoxMesh.new()
	shield_mesh.size = Vector3(0.06, 0.62, 0.48)
	shield.mesh = shield_mesh
	shield.material_override = cloth_mat
	shield.position = Vector3(-0.32, 1.12, 0.10)
	shield.rotation_degrees = Vector3(0, 0, 8)
	gear_root.add_child(shield)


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
