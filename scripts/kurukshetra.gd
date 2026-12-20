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
	_build_scrub()
	_build_armies()
	_build_banners()
	_build_chariot()
	_build_camera()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()


# ---------------------------------------------------------------- sky and light
func _build_sky_and_light() -> void:
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.10, 0.16, 0.36)
	sky_mat.sky_horizon_color = Color(0.95, 0.60, 0.34)
	sky_mat.sky_curve = 0.10
	sky_mat.ground_bottom_color = Color(0.28, 0.20, 0.14)
	sky_mat.ground_horizon_color = Color(0.78, 0.52, 0.32)
	sky_mat.sun_angle_max = 16.0
	sky_mat.sun_curve = 0.10
	var sky := Sky.new()
	sky.sky_material = sky_mat

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.0
	env.fog_enabled = true
	env.fog_light_color = Color(0.90, 0.68, 0.48)
	env.fog_density = 0.0035
	env.fog_sky_affect = 0.15
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-11.0, 118.0, 0.0)
	sun.light_color = Color(1.0, 0.78, 0.55)
	sun.light_energy = 2.1
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 140.0
	add_child(sun)

	# The rising sun disc itself, low on the horizon.
	var disc := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 9.0
	sphere.height = 18.0
	disc.mesh = sphere
	var disc_mat := StandardMaterial3D.new()
	disc_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	disc_mat.albedo_color = Color(1.0, 0.88, 0.66)
	disc.material_override = disc_mat
	disc.position = Vector3(95.0, 20.0, -250.0)
	add_child(disc)


# ---------------------------------------------------------------- ground
func _build_ground() -> void:
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(2000.0, 2000.0)
	ground.mesh = plane
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.33, 0.29, 0.18)
	mat.roughness = 1.0
	ground.material_override = mat
	add_child(ground)

	# A worn track between the two armies.
	var track := MeshInstance3D.new()
	var track_plane := PlaneMesh.new()
	track_plane.size = Vector2(7.0, 220.0)
	track.mesh = track_plane
	var track_mat := StandardMaterial3D.new()
	track_mat.albedo_color = Color(0.44, 0.37, 0.25)
	track_mat.roughness = 1.0
	track.material_override = track_mat
	track.position = Vector3(0, 0.02, -30.0)
	add_child(track)


# ---------------------------------------------------------------- far hills
func _build_hills() -> void:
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
			add_child(hill)


# ---------------------------------------------------------------- scrub and rocks
func _build_scrub() -> void:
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
	mm.instance_count = 900
	var rng := RandomNumberGenerator.new()
	rng.seed = 771
	for i in range(mm.instance_count):
		var pos := Vector3(rng.randf_range(-70.0, 70.0), 0.0, rng.randf_range(-80.0, 25.0))
		var s := rng.randf_range(0.7, 1.5)
		var basis := Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3(s, s, s))
		mm.set_instance_transform(i, Transform3D(basis, pos))
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	add_child(node)

	# Dark dry bushes to break up the flat earth.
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
	bm.instance_count = 130
	var rng2 := RandomNumberGenerator.new()
	rng2.seed = 991
	for i in range(bm.instance_count):
		var pos := Vector3(rng2.randf_range(-65.0, 65.0), 0.15, rng2.randf_range(-80.0, 20.0))
		var s := rng2.randf_range(0.5, 1.2)
		bm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3(s, s * 0.7, s)), pos))
	var bush_node := MultiMeshInstance3D.new()
	bush_node.multimesh = bm
	add_child(bush_node)

	# Low green scrub patches to break the desert feel.
	var patch := SphereMesh.new()
	patch.radius = 1.0
	patch.height = 2.0
	var patch_mat := StandardMaterial3D.new()
	patch_mat.albedo_color = Color(0.27, 0.30, 0.15)
	patch_mat.roughness = 1.0
	patch.material = patch_mat
	var pm := MultiMesh.new()
	pm.transform_format = MultiMesh.TRANSFORM_3D
	pm.mesh = patch
	pm.instance_count = 70
	var rng3 := RandomNumberGenerator.new()
	rng3.seed = 1234
	for i in range(pm.instance_count):
		var pos := Vector3(rng3.randf_range(-75.0, 75.0), -0.05, rng3.randf_range(-90.0, 20.0))
		var w := rng3.randf_range(3.0, 8.0)
		var d := rng3.randf_range(2.0, 5.0)
		pm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3(w, 0.06, d)), pos))
	var patch_node := MultiMeshInstance3D.new()
	patch_node.multimesh = pm
	add_child(patch_node)


# ---------------------------------------------------------------- armies
func _build_armies() -> void:
	var body := CapsuleMesh.new()
	body.radius = 0.22
	body.height = 1.1
	var head := SphereMesh.new()
	head.radius = 0.15
	head.height = 0.30
	var spear := CylinderMesh.new()
	spear.top_radius = 0.02
	spear.bottom_radius = 0.03
	spear.height = 2.6
	spear.radial_segments = 5

	_army(Vector3(-30.0, 0, ARMY_Z), Color(0.18, 0.28, 0.52), Color(0.80, 0.64, 0.30), body, head, spear, 12, 6, 1.6, 1.0)
	_army(Vector3(12.0, 0, ARMY_Z), Color(0.48, 0.15, 0.13), Color(0.55, 0.45, 0.42), body, head, spear, 12, 6, 1.6, -1.0)


func _army(origin: Vector3, body_color: Color, metal: Color, body: CapsuleMesh, head: SphereMesh, spear: CylinderMesh, cols: int, rows: int, spacing: float, side: float) -> void:
	var count := cols * rows
	var body_mat := StandardMaterial3D.new()
	body_mat.albedo_color = body_color
	body_mat.roughness = 0.85

	var head_mat := StandardMaterial3D.new()
	head_mat.albedo_color = Color(0.45, 0.33, 0.26)
	head_mat.roughness = 0.9

	var spear_mat := StandardMaterial3D.new()
	spear_mat.albedo_color = metal
	spear_mat.metallic = 0.5
	spear_mat.roughness = 0.45

	var body_mesh := body.duplicate()
	body_mesh.material = body_mat
	var head_mesh := head.duplicate()
	head_mesh.material = head_mat
	var spear_mesh := spear.duplicate()
	spear_mesh.material = spear_mat

	var bm := MultiMesh.new()
	bm.transform_format = MultiMesh.TRANSFORM_3D
	bm.mesh = body_mesh
	bm.instance_count = count
	var hm := MultiMesh.new()
	hm.transform_format = MultiMesh.TRANSFORM_3D
	hm.mesh = head_mesh
	hm.instance_count = count
	var sm := MultiMesh.new()
	sm.transform_format = MultiMesh.TRANSFORM_3D
	sm.mesh = spear_mesh
	sm.instance_count = count

	var n := 0
	for r in range(rows):
		for c in range(cols):
			var pos := origin + Vector3(c * spacing * side, 0, -r * spacing)
			pos.x += sin(float(r) * 1.7 + float(c)) * 0.22
			pos.z += cos(float(c) * 1.3) * 0.15
			bm.set_instance_transform(n, Transform3D(Basis(), pos + Vector3(0, 0.7, 0)))
			hm.set_instance_transform(n, Transform3D(Basis(), pos + Vector3(0, 1.42, 0)))
			sm.set_instance_transform(n, Transform3D(Basis(Vector3.BACK, 0.06), pos + Vector3(0.30 * side, 1.30, 0)))
			n += 1

	for mm in [bm, hm, sm]:
		var node := MultiMeshInstance3D.new()
		node.multimesh = mm
		add_child(node)


# ---------------------------------------------------------------- banners
func _build_banners() -> void:
	var spots := [
		[Vector3(-34.0, 0, ARMY_Z + 2.0), Color(0.18, 0.28, 0.58)],
		[Vector3(-18.0, 0, ARMY_Z + 3.0), Color(0.23, 0.35, 0.64)],
		[Vector3(20.0, 0, ARMY_Z + 3.0), Color(0.64, 0.18, 0.14)],
		[Vector3(36.0, 0, ARMY_Z + 2.0), Color(0.52, 0.12, 0.10)],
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
	pole_mesh.height = 5.2
	pole_mesh.radial_segments = 6
	pole.mesh = pole_mesh
	var pole_mat := StandardMaterial3D.new()
	pole_mat.albedo_color = Color(0.28, 0.20, 0.14)
	pole.material_override = pole_mat
	pole.position = Vector3(0, 2.6, 0)
	root.add_child(pole)

	var cloth := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(1.6, 1.1)
	cloth.mesh = quad
	var cloth_mat := StandardMaterial3D.new()
	cloth_mat.albedo_color = color
	cloth_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	cloth.material_override = cloth_mat
	cloth.position = Vector3(0.83, 4.35, 0)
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
	finial.position = Vector3(0, 5.3, 0)
	root.add_child(finial)


# ---------------------------------------------------------------- chariot
func _build_chariot() -> void:
	var root := Node3D.new()
	root.position = Vector3(0, 0, 8.0)
	root.rotation_degrees = Vector3(0, 8.0, 0)
	add_child(root)

	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.26, 0.16, 0.10)
	wood.roughness = 0.75
	var gold := StandardMaterial3D.new()
	gold.albedo_color = Color(0.86, 0.66, 0.30)
	gold.metallic = 0.7
	gold.roughness = 0.32
	var horse_mat := StandardMaterial3D.new()
	horse_mat.albedo_color = Color(0.35, 0.27, 0.21)
	horse_mat.roughness = 0.85

	_box(root, Vector3(1.9, 0.30, 2.4), Vector3(0, 0.95, 0), wood)
	_box(root, Vector3(2.0, 0.52, 0.16), Vector3(0, 1.32, -1.15), wood)
	_box(root, Vector3(0.16, 0.52, 2.2), Vector3(-0.95, 1.28, 0), wood)
	_box(root, Vector3(0.16, 0.52, 2.2), Vector3(0.95, 1.28, 0), wood)
	_box(root, Vector3(2.05, 0.08, 0.20), Vector3(0, 1.62, -1.15), gold)

	for x in [-1.02, 1.02]:
		var wheel := MeshInstance3D.new()
		var cyl := CylinderMesh.new()
		cyl.top_radius = 0.62
		cyl.bottom_radius = 0.62
		cyl.height = 0.12
		cyl.radial_segments = 18
		wheel.mesh = cyl
		wheel.material_override = wood
		wheel.position = Vector3(x, 0.62, 0.15)
		wheel.rotation_degrees = Vector3(0, 0, 90)
		root.add_child(wheel)
		var hub := MeshInstance3D.new()
		var hub_mesh := CylinderMesh.new()
		hub_mesh.top_radius = 0.14
		hub_mesh.bottom_radius = 0.14
		hub_mesh.height = 0.18
		hub_mesh.radial_segments = 8
		hub.mesh = hub_mesh
		hub.material_override = gold
		hub.position = Vector3(x, 0.62, 0.15)
		hub.rotation_degrees = Vector3(0, 0, 90)
		root.add_child(hub)

	# Shaft toward the horses.
	_box(root, Vector3(0.12, 0.12, 3.4), Vector3(0, 0.95, -2.9), wood)

	# Two horses, in front of the chariot.
	_horse(root, Vector3(-0.62, 0, -4.6), horse_mat)
	_horse(root, Vector3(0.62, 0, -4.6), horse_mat)

	# Royal parasol over the chariot.
	var pole := MeshInstance3D.new()
	var pole_mesh := CylinderMesh.new()
	pole_mesh.top_radius = 0.04
	pole_mesh.bottom_radius = 0.05
	pole_mesh.height = 2.6
	pole.mesh = pole_mesh
	pole.material_override = gold
	pole.position = Vector3(-0.72, 2.5, 0.85)
	root.add_child(pole)

	var shade := MeshInstance3D.new()
	var shade_mesh := CylinderMesh.new()
	shade_mesh.top_radius = 0.05
	shade_mesh.bottom_radius = 1.05
	shade_mesh.height = 0.30
	shade_mesh.radial_segments = 14
	shade.mesh = shade_mesh
	shade.material_override = gold
	shade.position = Vector3(-0.72, 3.85, 0.85)
	root.add_child(shade)


func _horse(root: Node3D, pos: Vector3, mat: StandardMaterial3D) -> void:
	_box(root, Vector3(0.55, 0.62, 1.75), pos + Vector3(0, 1.22, 0), mat)
	_box(root, Vector3(0.36, 0.44, 0.70), pos + Vector3(0, 1.80, -0.80), mat)
	_box(root, Vector3(0.26, 0.26, 0.58), pos + Vector3(0, 2.02, -1.28), mat)
	_box(root, Vector3(0.10, 0.42, 0.10), pos + Vector3(-0.13, 2.10, -0.62), mat)
	_box(root, Vector3(0.10, 0.42, 0.10), pos + Vector3(0.13, 2.10, -0.62), mat)
	for dx in [-0.20, 0.20]:
		for dz in [-0.65, 0.65]:
			_box(root, Vector3(0.12, 0.98, 0.12), pos + Vector3(dx, 0.49, dz), mat)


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
	cam.far = 800.0
	add_child(cam)
	cam.current = true
	cam.position = Vector3(0, 3.0, 26.0)
	cam.look_at(Vector3(0, 1.4, -20.0))


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	var shots := [
		[Vector3(0, 3.0, 26.0), Vector3(0, 1.6, -25.0)],   # wide over the field
		[Vector3(-16.0, 1.5, -12.0), Vector3(-30.0, 2.6, -52.0)],  # low angle, banners and left army
		[Vector3(6.0, 2.2, 17.0), Vector3(0, 1.2, 7.0)],   # the chariot
		[Vector3(-42.0, 4.0, 6.0), Vector3(6.0, 1.4, -48.0)],  # side view of both armies
		[Vector3(0, 20.0, 40.0), Vector3(0, 0.0, -30.0)],  # high establishing shot
		[Vector3(8.0, 1.7, -30.0), Vector3(-16.0, 1.6, -55.0)],  # close to the army line
		[Vector3(-6.0, 2.4, 6.0), Vector3(95.0, 20.0, -250.0)],  # toward the rising sun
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
