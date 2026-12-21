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


## Lays soldiers along a spiral around `center`, with one gap where the line is broken.
## Used by chapter 3, where Drona draws the armies into a coil and the player must
## shoot through the gap before it closes. Returns how many soldiers were placed.
## Soldiers are spaced by `spacing` metres along the coil, measured as real arc
## length, so the outer turns stay as dense as the inner ones.
## `gap_angle_deg` is where the gap sits, in degrees: 0 on +X, growing toward +Z.
## `gap_width_deg` is the full width of the opening, so 18 leaves an 18 degree hole.
static func spiral(parent: Node3D, packed: PackedScene, center: Vector3, body_color: Color, metal: Color, turns: float = 3.0, radius_start: float = 6.0, radius_end: float = 30.0, spacing: float = 2.6, gap_angle_deg: float = 90.0, gap_width_deg: float = 18.0) -> int:
	if packed == null:
		push_error("Soldier model missing: " + SOLDIER_PATH)
		return 0
	var rng := RandomNumberGenerator.new()
	rng.seed = int(absf(center.x) * 31.0) + int(absf(center.z) * 7.0) + 13
	var total := spiral_length(turns, radius_start, radius_end)
	var count := maxi(int(floor(total / maxf(spacing, 0.5))), 3)
	var placed := 0
	for i in range(count):
		var s := float(i) * spacing
		var angle := angle_at_length(s, turns, radius_start, radius_end)
		var t := clampf(angle / maxf(turns * TAU, 0.001), 0.0, 1.0)
		var deg := fposmod(rad_to_deg(angle), 360.0)
		# Shortest distance on the circle, so a gap at 350 degrees still holds at 10.
		var off := absf(fposmod(deg - gap_angle_deg + 180.0, 360.0) - 180.0)
		if off < gap_width_deg * 0.5:
			continue
		var radius := lerpf(radius_start, radius_end, t)
		var pos := center + Vector3(cos(angle), 0.0, sin(angle)) * radius
		pos += Vector3(rng.randf_range(-0.12, 0.12), 0.0, rng.randf_range(-0.12, 0.12))
		var soldier := packed.instantiate() as Node3D
		if soldier == null:
			continue
		parent.add_child(soldier)
		soldier.position = pos
		# Every soldier faces the centre of the coil.
		var to_centre := center - pos
		to_centre.y = 0.0
		if to_centre.length() > 0.01:
			soldier.rotation_degrees = Vector3(0, rad_to_deg(atan2(to_centre.x, to_centre.z)), 0)
		soldier.scale = Vector3.ONE * SOLDIER_SCALE * rng.randf_range(0.96, 1.04)
		_tint(soldier, body_color)
		_gear(soldier, metal, body_color)
		_animate(soldier, rng)
		placed += 1
	return placed


static func build_spiral(parent: Node3D, center: Vector3, body_color: Color, metal: Color, turns: float = 3.0, radius_start: float = 6.0, radius_end: float = 30.0, spacing: float = 2.6, gap_angle_deg: float = 90.0, gap_width_deg: float = 18.0) -> int:
	return spiral(parent, load(SOLDIER_PATH) as PackedScene, center, body_color, metal, turns, radius_start, radius_end, spacing, gap_angle_deg, gap_width_deg)


## Length of the coil in metres, walked in small steps so the growing radius counts.
static func spiral_length(turns: float, radius_start: float, radius_end: float, steps: int = 720) -> float:
	var total := 0.0
	var prev := _spiral_point(0.0, turns, radius_start, radius_end)
	for i in range(1, steps + 1):
		var t := float(i) / float(steps)
		var here := _spiral_point(t, turns, radius_start, radius_end)
		total += prev.distance_to(here)
		prev = here
	return total


## The angle (radians) reached after walking `length` metres along the coil.
static func angle_at_length(length: float, turns: float, radius_start: float, radius_end: float, steps: int = 720) -> float:
	var total := spiral_length(turns, radius_start, radius_end, steps)
	var want := clampf(length, 0.0, total)
	var walked := 0.0
	var prev := _spiral_point(0.0, turns, radius_start, radius_end)
	for i in range(1, steps + 1):
		var t := float(i) / float(steps)
		var here := _spiral_point(t, turns, radius_start, radius_end)
		var step := prev.distance_to(here)
		if walked + step >= want:
			var frac := 0.0 if step <= 0.0001 else (want - walked) / step
			return lerpf(t - 1.0 / float(steps), t, frac) * turns * TAU
		walked += step
		prev = here
	return turns * TAU


# Position on the coil for a fraction `t` of the turns, in metres from the centre.
static func _spiral_point(t: float, turns: float, radius_start: float, radius_end: float) -> Vector3:
	var angle := t * turns * TAU
	var radius := lerpf(radius_start, radius_end, t)
	return Vector3(cos(angle), 0.0, sin(angle)) * radius


## The point where a rider would come out of the gap, on the line of the opening.
static func spiral_gap_point(center: Vector3, radius: float, gap_angle_deg: float) -> Vector3:
	var a := deg_to_rad(gap_angle_deg)
	return center + Vector3(cos(a), 0.0, sin(a)) * radius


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
