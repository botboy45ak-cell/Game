extends RefCounted

## Ground, hills, grass, rocks and trees for the Kurukshetra plain.
## Grass, rocks and trees use the CC0 Kenney Nature Kit models, copied into
## assets/nature by CI. If they are missing, simple primitives are used instead.
## The kit's own vertex colours come out pink and cyan in Godot, so every
## instance gets a flat colour material of its own.

const GROUND_TEX := "res://assets/textures/dry_mud_field_diff_1k.jpg"
const NATURE := "res://assets/nature/"


static func build(parent: Node3D) -> void:
	_ground(parent)
	_hills(parent)
	_grass(parent)
	_rocks(parent)
	_trees(parent)


static func _ground(parent: Node3D) -> void:
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(3000.0, 3000.0)
	ground.mesh = plane
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(1.0, 1.0, 1.0)
	mat.roughness = 1.0
	if ResourceLoader.exists(GROUND_TEX):
		mat.albedo_texture = load(GROUND_TEX)
		mat.uv1_scale = Vector3(390.0, 390.0, 1.0)
	else:
		mat.albedo_color = Color(0.33, 0.29, 0.18)
	ground.material_override = mat
	parent.add_child(ground)

	var track := MeshInstance3D.new()
	var track_plane := PlaneMesh.new()
	track_plane.size = Vector2(7.0, 220.0)
	track.mesh = track_plane
	var track_mat := StandardMaterial3D.new()
	track_mat.albedo_color = Color(1.0, 1.0, 1.0)
	track_mat.roughness = 1.0
	if ResourceLoader.exists(GROUND_TEX):
		track_mat.albedo_texture = load(GROUND_TEX)
		track_mat.uv1_scale = Vector3(3.0, 90.0, 1.0)
		track_mat.albedo_color = Color(1.12, 1.05, 0.92)
	else:
		track_mat.albedo_color = Color(0.44, 0.37, 0.25)
	track.material_override = track_mat
	track.position = Vector3(0, 0.02, -30.0)
	parent.add_child(track)


static func _hills(parent: Node3D) -> void:
	# Low dust hills, wide and flat, so the plain reads as a valley not a desert.
	var rows := [
		[150.0, Color(0.40, 0.34, 0.27), 9.0, 40.0],
		[215.0, Color(0.44, 0.38, 0.32), 14.0, 55.0],
	]
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261220
	for row in rows:
		var dist: float = row[0]
		var col: Color = row[1]
		var hs: float = row[2]
		var ws: float = row[3]
		var mat := StandardMaterial3D.new()
		mat.albedo_color = col
		mat.roughness = 1.0
		for i in range(16):
			var hill := MeshInstance3D.new()
			var sphere := SphereMesh.new()
			sphere.radius = 1.0
			sphere.height = 2.0
			hill.mesh = sphere
			hill.material_override = mat
			var angle := rng.randf_range(0.0, TAU)
			var radius := dist + rng.randf_range(-30.0, 30.0)
			var h := hs * rng.randf_range(0.55, 1.0)
			var w := ws * rng.randf_range(0.6, 1.25)
			hill.scale = Vector3(w, h, w * 0.6)
			hill.position = Vector3(cos(angle) * radius, -h * 0.5, sin(angle) * radius)
			parent.add_child(hill)


static func _grass(parent: Node3D) -> void:
	var big := _load_mesh(NATURE + "grass_large.glb")
	var small := _load_mesh(NATURE + "plant_bushSmall.glb")
	if big != null:
		_scatter(parent, big, 700, 70.0, 25.0, 0.6, 1.4, 0.0, 553, Color(0.42, 0.44, 0.22))
	if small != null:
		_scatter(parent, small, 260, 65.0, 20.0, 0.5, 1.2, 0.0, 887, Color(0.33, 0.36, 0.18))
	if big == null and small == null:
		var tuft := CylinderMesh.new()
		tuft.top_radius = 0.0
		tuft.bottom_radius = 0.10
		tuft.height = 0.5
		tuft.radial_segments = 3
		_scatter(parent, tuft, 900, 70.0, 25.0, 0.7, 1.4, 0.0, 771, Color(0.45, 0.42, 0.24))


static func _rocks(parent: Node3D) -> void:
	var names := ["rock_smallA.glb", "rock_smallB.glb", "rock_smallC.glb", "rock_smallD.glb", "rock_largeA.glb", "rock_largeB.glb"]
	var found := 0
	for i in range(names.size()):
		var mesh := _load_mesh(NATURE + String(names[i]))
		if mesh == null:
			continue
		found += 1
		var big: bool = String(names[i]).begins_with("rock_large")
		var count := 45 if big else 90
		var s0 := 0.8 if big else 0.4
		var s1 := 2.0 if big else 1.1
		var shade := Color(0.50, 0.45, 0.38) if big else Color(0.56, 0.51, 0.43)
		_scatter(parent, mesh, count, 68.0, 20.0, s0, s1, 0.0, 300 + i, shade)
	if found == 0:
		var rock := SphereMesh.new()
		rock.radius = 0.5
		rock.height = 0.7
		rock.radial_segments = 5
		rock.rings = 3
		_scatter(parent, rock, 220, 70.0, 22.0, 0.25, 0.8, 0.05, 5531, Color(0.42, 0.38, 0.32))


static func _trees(parent: Node3D) -> void:
	var mesh := _load_mesh(NATURE + "tree_simple.glb")
	if mesh == null:
		return
	_scatter(parent, mesh, 9, 55.0, 8.0, 1.4, 2.4, 0.0, 4242, Color(0.28, 0.33, 0.17), Vector2(-70.0, -30.0))


# Scatters `count` copies of a mesh over a rectangle. z_min/z_max narrow the band.
static func _scatter(parent: Node3D, mesh: Mesh, count: int, half_x: float, half_z: float, s0: float, s1: float, y: float, seed_value: int, tint: Color, z_band: Vector2 = Vector2(-80.0, 25.0)) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = count
	for i in range(count):
		var x := rng.randf_range(-half_x, half_x)
		var z := rng.randf_range(z_band.x, z_band.y)
		var s := rng.randf_range(s0, s1)
		var basis := Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3(s, s, s))
		mm.set_instance_transform(i, Transform3D(basis, Vector3(x, y, z)))
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	var mat := StandardMaterial3D.new()
	mat.albedo_color = tint
	mat.roughness = 1.0
	node.material_override = mat
	parent.add_child(node)


static func _load_mesh(path: String) -> Mesh:
	if not ResourceLoader.exists(path):
		return null
	var packed := load(path) as PackedScene
	if packed == null:
		return null
	var root := packed.instantiate()
	var found := _find_mesh(root)
	var mesh: Mesh = null
	if found != null:
		mesh = found.mesh
	root.queue_free()
	return mesh


static func _find_mesh(node: Node) -> MeshInstance3D:
	if node is MeshInstance3D:
		return node as MeshInstance3D
	for child in node.get_children():
		var hit := _find_mesh(child)
		if hit != null:
			return hit
	return null
