extends Node3D

## Kurukshetra plain: the first real world scene for the game.
## Dawn light, dry earth, two armies facing each other, banners and a war chariot.
## Run with `-- --capture` to save review frames into res://captures (used by CI).

const FIELD_HALF := 90.0
const ARMY_Z := -55.0

var cam: Camera3D


func _ready() -> void:
	_build_sky_and_light()
	_build_ground()
	_build_hills()
	_build_grass()
	_build_armies()
	_build_banners()
	_build_chariot()
	_build_camera()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()


# ---------------------------------------------------------------- sky and light
func _build_sky_and_light() -> void:
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.09, 0.13, 0.30)
	sky_mat.sky_horizon_color = Color(0.96, 0.63, 0.38)
	sky_mat.sky_curve = 0.12
	sky_mat.ground_bottom_color = Color(0.20, 0.14, 0.10)
	sky_mat.ground_horizon_color = Color(0.82, 0.55, 0.34)
	sky_mat.sun_angle_max = 14.0
	sky_mat.sun_curve = 0.14
	var sky := Sky.new()
	sky.sky_material = sky_mat

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.9
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.05
	env.fog_enabled = true
	env.fog_light_color = Color(0.88, 0.64, 0.46)
	env.fog_density = 0.008
	env.fog_sky_affect = 0.25
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-14.0, 118.0, 0.0)
	sun.light_color = Color(1.0, 0.80, 0.58)
	sun.light_energy = 2.0
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 120.0
	add_child(sun)


# ---------------------------------------------------------------- ground
func _build_ground() -> void:
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(FIELD_HALF * 4.0, FIELD_HALF * 4.0)
	ground.mesh = plane
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.44, 0.35, 0.24)
	mat.roughness = 1.0
	ground.material_override = mat
	ground.position = Vector3(0, 0, 0)
	add_child(ground)

	# A worn track between the two armies.
	var track := MeshInstance3D.new()
	var track_plane := PlaneMesh.new()
	track_plane.size = Vector2(6.0, FIELD_HALF * 2.0)
	track.mesh = track_plane
	var track_mat := StandardMaterial3D.new()
	track_mat.albedo_color = Color(0.52, 0.40, 0.26)
	track_mat.roughness = 1.0
	track.material_override = track_mat
	track.position = Vector3(0, 0.02, -20.0)
	add_child(track)


# ---------------------------------------------------------------- far hills
func _build_hills() -> void:
	var hill_mat := StandardMaterial3D.new()
	hill_mat.albedo_color = Color(0.36, 0.31, 0.32)
	hill_mat.roughness = 1.0
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261220
	for i in range(14):
		var hill := MeshInstance3D.new()
		var cone := CylinderMesh.new()
		cone.top_radius = 0.0
		cone.bottom_radius = rng.randf_range(18.0, 38.0)
		cone.height = rng.randf_range(10.0, 26.0)
		cone.radial_segments = 6
		hill.mesh = cone
		hill.material_override = hill_mat
		var angle := rng.randf_range(0.0, TAU)
		var dist := rng.randf_range(120.0, 170.0)
		hill.position = Vector3(cos(angle) * dist, cone.height * 0.5 - 1.0, sin(angle) * dist)
		hill.rotation_degrees = Vector3(0, rng.randf_range(0.0, 360.0), 0)
		add_child(hill)


# ---------------------------------------------------------------- grass
func _build_grass() -> void:
	var tuft := CylinderMesh.new()
	tuft.top_radius = 0.0
	tuft.bottom_radius = 0.11
	tuft.height = 0.5
	tuft.radial_segments = 3
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.55, 0.45, 0.26)
	mat.roughness = 1.0
	tuft.material = mat

	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = tuft
	mm.instance_count = 1400
	var rng := RandomNumberGenerator.new()
	rng.seed = 771
	for i in range(mm.instance_count):
		var pos := Vector3(rng.randf_range(-70.0, 70.0), 0.0, rng.randf_range(-75.0, 30.0))
		var s := rng.randf_range(0.7, 1.6)
		var basis := Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3(s, s, s))
		mm.set_instance_transform(i, Transform3D(basis, pos))
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	add_child(node)


# ---------------------------------------------------------------- armies
func _build_armies() -> void:
	var body := CapsuleMesh.new()
	body.radius = 0.24
	body.height = 1.45
	_army(Vector3(-16.0, 0, ARMY_Z), Color(0.20, 0.30, 0.52), body, 10, 5, 1.7, 1.0)
	_army(Vector3(16.0, 0, ARMY_Z), Color(0.46, 0.16, 0.14), body, 10, 5, 1.7, -1.0)


func _army(origin: Vector3, color: Color, body: CapsuleMesh, cols: int, rows: int, spacing: float, side: float) -> void:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.8
	var mesh := body.duplicate()
	mesh.material = mat

	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = cols * rows
	var n := 0
	for r in range(rows):
		for c in range(cols):
			var pos := origin + Vector3(c * spacing * side, 0.72, -r * spacing)
			pos.x += sin(float(r) * 1.7 + float(c)) * 0.25
			mm.set_instance_transform(n, Transform3D(Basis(), pos))
			n += 1
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	add_child(node)


# ---------------------------------------------------------------- banners
func _build_banners() -> void:
	var spots := [
		[Vector3(-24.0, 0, ARMY_Z + 2.0), Color(0.18, 0.28, 0.55)],
		[Vector3(-9.0, 0, ARMY_Z + 3.0), Color(0.22, 0.34, 0.62)],
		[Vector3(9.0, 0, ARMY_Z + 3.0), Color(0.62, 0.18, 0.14)],
		[Vector3(24.0, 0, ARMY_Z + 2.0), Color(0.50, 0.12, 0.10)],
	]
	for spot in spots:
		_banner(spot[0], spot[1])


func _banner(base: Vector3, color: Color) -> void:
	var root := Node3D.new()
	root.position = base
	add_child(root)

	var pole := MeshInstance3D.new()
	var pole_mesh := CylinderMesh.new()
	pole_mesh.top_radius = 0.045
	pole_mesh.bottom_radius = 0.06
	pole_mesh.height = 4.4
	pole_mesh.radial_segments = 6
	pole.mesh = pole_mesh
	var pole_mat := StandardMaterial3D.new()
	pole_mat.albedo_color = Color(0.28, 0.20, 0.14)
	pole.material_override = pole_mat
	pole.position = Vector3(0, 2.2, 0)
	root.add_child(pole)

	var cloth := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(1.5, 1.0)
	cloth.mesh = quad
	var cloth_mat := StandardMaterial3D.new()
	cloth_mat.albedo_color = color
	cloth_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	cloth.material_override = cloth_mat
	cloth.position = Vector3(0.78, 3.6, 0)
	root.add_child(cloth)

	var finial := MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = 0.11
	ball.height = 0.22
	finial.mesh = ball
	var gold := StandardMaterial3D.new()
	gold.albedo_color = Color(0.85, 0.66, 0.28)
	gold.metallic = 0.6
	gold.roughness = 0.35
	finial.material_override = gold
	finial.position = Vector3(0, 4.5, 0)
	root.add_child(finial)


# ---------------------------------------------------------------- chariot
func _build_chariot() -> void:
	var root := Node3D.new()
	root.position = Vector3(0, 0, 8.0)
	root.rotation_degrees = Vector3(0, 8.0, 0)
	add_child(root)

	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.28, 0.17, 0.10)
	wood.roughness = 0.7
	var gold := StandardMaterial3D.new()
	gold.albedo_color = Color(0.86, 0.66, 0.30)
	gold.metallic = 0.7
	gold.roughness = 0.32
	var horse_mat := StandardMaterial3D.new()
	horse_mat.albedo_color = Color(0.32, 0.24, 0.19)
	horse_mat.roughness = 0.85

	_box(root, Vector3(1.9, 0.35, 2.4), Vector3(0, 0.95, 0), wood)
	_box(root, Vector3(2.0, 0.55, 0.18), Vector3(0, 1.35, -1.15), wood)
	_box(root, Vector3(0.18, 0.55, 2.2), Vector3(-0.95, 1.30, 0), wood)
	_box(root, Vector3(0.18, 0.55, 2.2), Vector3(0.95, 1.30, 0), wood)
	_box(root, Vector3(2.05, 0.10, 0.22), Vector3(0, 1.68, -1.15), gold)

	for x in [-1.02, 1.02]:
		var wheel := MeshInstance3D.new()
		var cyl := CylinderMesh.new()
		cyl.top_radius = 0.58
		cyl.bottom_radius = 0.58
		cyl.height = 0.12
		cyl.radial_segments = 16
		wheel.mesh = cyl
		wheel.material_override = wood
		wheel.position = Vector3(x, 0.58, 0.15)
		wheel.rotation_degrees = Vector3(0, 0, 90)
		root.add_child(wheel)

	# Shaft toward the horses.
	_box(root, Vector3(0.14, 0.14, 3.4), Vector3(0, 0.95, -2.9), wood)

	# Two horses, in front of the chariot.
	_horse(root, Vector3(-0.62, 0, -4.6), horse_mat)
	_horse(root, Vector3(0.62, 0, -4.6), horse_mat)

	# Royal parasol over the chariot.
	var pole := MeshInstance3D.new()
	var pole_mesh := CylinderMesh.new()
	pole_mesh.top_radius = 0.04
	pole_mesh.bottom_radius = 0.05
	pole_mesh.height = 2.4
	pole.mesh = pole_mesh
	pole.material_override = gold
	pole.position = Vector3(-0.75, 2.4, 0.9)
	root.add_child(pole)

	var shade := MeshInstance3D.new()
	var shade_mesh := CylinderMesh.new()
	shade_mesh.top_radius = 0.05
	shade_mesh.bottom_radius = 1.0
	shade_mesh.height = 0.32
	shade_mesh.radial_segments = 12
	shade.mesh = shade_mesh
	shade.material_override = gold
	shade.position = Vector3(-0.75, 3.65, 0.9)
	root.add_child(shade)


func _horse(root: Node3D, pos: Vector3, mat: StandardMaterial3D) -> void:
	_box(root, Vector3(0.55, 0.60, 1.70), pos + Vector3(0, 1.20, 0), mat)
	_box(root, Vector3(0.34, 0.42, 0.75), pos + Vector3(0, 1.75, -0.75), mat)
	_box(root, Vector3(0.26, 0.28, 0.55), pos + Vector3(0, 1.95, -1.20), mat)
	_box(root, Vector3(0.10, 0.45, 0.10), pos + Vector3(-0.14, 2.05, -0.55), mat)
	_box(root, Vector3(0.10, 0.45, 0.10), pos + Vector3(0.14, 2.05, -0.55), mat)
	for dx in [-0.20, 0.20]:
		for dz in [-0.62, 0.62]:
			_box(root, Vector3(0.12, 0.95, 0.12), pos + Vector3(dx, 0.47, dz), mat)


func _box(root: Node3D, size: Vector3, pos: Vector3, mat: StandardMaterial3D) -> void:
	var node := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.material_override = mat
	node.position = pos
	root.add_child(node)


# ---------------------------------------------------------------- camera + capture
func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 48.0
	cam.near = 0.1
	cam.far = 500.0
	add_child(cam)
	cam.current = true
	cam.position = Vector3(0, 3.0, 26.0)
	cam.look_at(Vector3(0, 1.4, -20.0))


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	var shots := [
		[Vector3(0, 3.0, 26.0), Vector3(0, 1.6, -25.0)],   # wide over the field
		[Vector3(-16.0, 1.5, -12.0), Vector3(-26.0, 2.6, -52.0)],  # low angle, banners and left army
		[Vector3(6.0, 2.2, 17.0), Vector3(0, 1.2, 7.0)],   # the chariot
		[Vector3(-42.0, 4.0, 6.0), Vector3(6.0, 1.4, -48.0)],  # side view of both armies
		[Vector3(0, 20.0, 40.0), Vector3(0, 0.0, -30.0)],  # high establishing shot
		[Vector3(0, 1.8, -30.0), Vector3(-14.0, 1.6, -56.0)],  # close to the army line
	]
	for i in range(shots.size()):
		cam.position = shots[i][0]
		cam.look_at(shots[i][1])
		await get_tree().create_timer(0.5).timeout
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var file := "%s/world_%02d.png" % [dir, i]
		img.save_png(file)
		print("CAPTURE saved ", file)
	get_tree().quit()
