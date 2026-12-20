extends RefCounted

## Procedural ground, far hills, scrub patches and rocks for the Kurukshetra plain.

const GROUND_TEX := "res://assets/textures/dry_mud_field_diff_1k.jpg"


static func build(parent: Node3D) -> void:
	_ground(parent)
	_hills(parent)
	_scrub(parent)
	_rocks(parent)


static func _ground(parent: Node3D) -> void:
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(2000.0, 2000.0)
	ground.mesh = plane
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(1.0, 1.0, 1.0)
	mat.roughness = 1.0
	if ResourceLoader.exists(GROUND_TEX):
		mat.albedo_texture = load(GROUND_TEX)
		mat.uv1_scale = Vector3(260.0, 260.0, 1.0)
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
	var rows := [
		[150.0, Color(0.33, 0.27, 0.26), 22.0, 30.0],
		[210.0, Color(0.42, 0.34, 0.31), 30.0, 40.0],
		[280.0, Color(0.54, 0.42, 0.36), 40.0, 52.0],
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
		for i in range(18):
			var hill := MeshInstance3D.new()
			var sphere := SphereMesh.new()
			sphere.radius = 1.0
			sphere.height = 2.0
			hill.mesh = sphere
			hill.material_override = mat
			var angle := rng.randf_range(0.0, TAU)
			var radius := dist + rng.randf_range(-25.0, 25.0)
			var h := hs * rng.randf_range(0.55, 1.0)
			var w := ws * rng.randf_range(0.6, 1.25)
			hill.scale = Vector3(w, h, w * 0.7)
			hill.position = Vector3(cos(angle) * radius, -h * 0.35, sin(angle) * radius)
			parent.add_child(hill)


static func _scrub(parent: Node3D) -> void:
	var tuft := CylinderMesh.new()
	tuft.top_radius = 0.0
	tuft.bottom_radius = 0.10
	tuft.height = 0.5
	tuft.radial_segments = 3
	var tuft_mat := StandardMaterial3D.new()
	tuft_mat.albedo_color = Color(0.55, 0.47, 0.27)
	tuft_mat.roughness = 1.0
	tuft.material = tuft_mat

	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = tuft
	mm.instance_count = 1500
	var rng := RandomNumberGenerator.new()
	rng.seed = 771
	for i in range(mm.instance_count):
		var pos := Vector3(rng.randf_range(-70.0, 70.0), 0.0, rng.randf_range(-80.0, 25.0))
		var s := rng.randf_range(0.7, 1.5)
		var basis := Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3(s, s, s))
		mm.set_instance_transform(i, Transform3D(basis, pos))
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	parent.add_child(node)

	var bush := SphereMesh.new()
	bush.radius = 0.6
	bush.height = 0.9
	var bush_mat := StandardMaterial3D.new()
	bush_mat.albedo_color = Color(0.30, 0.31, 0.19)
	bush_mat.roughness = 1.0
	bush.material = bush_mat
	var bm := MultiMesh.new()
	bm.transform_format = MultiMesh.TRANSFORM_3D
	bm.mesh = bush
	bm.instance_count = 160
	var rng2 := RandomNumberGenerator.new()
	rng2.seed = 991
	for i in range(bm.instance_count):
		var pos := Vector3(rng2.randf_range(-65.0, 65.0), 0.15, rng2.randf_range(-80.0, 20.0))
		var s := rng2.randf_range(0.5, 1.2)
		bm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3(s, s * 0.7, s)), pos))
	var bush_node := MultiMeshInstance3D.new()
	bush_node.multimesh = bm
	parent.add_child(bush_node)

	# Low dry-green scrub patches, the kind that cover the Kurukshetra plain.
	var patch := SphereMesh.new()
	patch.radius = 1.0
	patch.height = 2.0
	var patch_mat := StandardMaterial3D.new()
	patch_mat.albedo_color = Color(0.28, 0.31, 0.16)
	patch_mat.roughness = 1.0
	patch.material = patch_mat
	var pm := MultiMesh.new()
	pm.transform_format = MultiMesh.TRANSFORM_3D
	pm.mesh = patch
	pm.instance_count = 90
	var rng3 := RandomNumberGenerator.new()
	rng3.seed = 1234
	for i in range(pm.instance_count):
		var pos := Vector3(rng3.randf_range(-80.0, 80.0), -0.05, rng3.randf_range(-95.0, 20.0))
		var w := rng3.randf_range(3.0, 9.0)
		var d := rng3.randf_range(2.0, 6.0)
		pm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3(w, 0.05, d)), pos))
	var patch_node := MultiMeshInstance3D.new()
	patch_node.multimesh = pm
	parent.add_child(patch_node)


static func _rocks(parent: Node3D) -> void:
	var rock := SphereMesh.new()
	rock.radius = 0.5
	rock.height = 0.7
	rock.radial_segments = 5
	rock.rings = 3
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.40, 0.36, 0.30)
	mat.roughness = 1.0
	rock.material = mat
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = rock
	mm.instance_count = 220
	var rng := RandomNumberGenerator.new()
	rng.seed = 5531
	for i in range(mm.instance_count):
		var pos := Vector3(rng.randf_range(-70.0, 70.0), 0.05, rng.randf_range(-85.0, 22.0))
		var s := rng.randf_range(0.25, 0.8)
		var basis := Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3(s, s * 0.6, s))
		mm.set_instance_transform(i, Transform3D(basis, pos))
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	parent.add_child(node)
