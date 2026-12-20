extends Node3D

## Sarovar at dawn: the lake where the exile chapters open.
## Still water, a sand bank with reeds and boulders, low mist and far hills.
## Arjuna stands on the bank, facing the water.
## Run with `-- --capture` to save review frames into res://captures (used by CI).

const NATURE := "res://assets/nature/"
const HDRI := "res://assets/hdri/kiara_2_sunrise_1k.hdr"
const HERO := "res://assets/characters/arjuna_v8.glb"

var cam: Camera3D


func _ready() -> void:
	_build_sky_and_light()
	_build_water()
	_build_bank()
	_build_reeds()
	_build_rocks()
	_build_trees()
	_build_hills()
	_build_arjuna()
	_build_camera()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()


func _build_sky_and_light() -> void:
	var sky := Sky.new()
	if ResourceLoader.exists(HDRI):
		var pano := PanoramaSkyMaterial.new()
		pano.panorama = load(HDRI)
		sky.sky_material = pano
	else:
		var sky_mat := ProceduralSkyMaterial.new()
		sky_mat.sky_top_color = Color(0.16, 0.24, 0.44)
		sky_mat.sky_horizon_color = Color(0.96, 0.72, 0.52)
		sky_mat.ground_horizon_color = Color(0.60, 0.50, 0.40)
		sky.sky_material = sky_mat

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.sky_rotation = Vector3(0.0, deg_to_rad(200.0), 0.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.9
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 0.95
	env.fog_enabled = true
	env.fog_light_color = Color(0.92, 0.80, 0.66)
	env.fog_density = 0.0060
	env.fog_sky_affect = 0.5
	env.glow_enabled = true
	env.glow_intensity = 0.35
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-12.0, 26.0, 0.0)
	sun.light_color = Color(1.0, 0.84, 0.64)
	sun.light_energy = 1.7
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 160.0
	add_child(sun)

	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-30.0, -140.0, 0.0)
	fill.light_color = Color(0.50, 0.66, 0.95)
	fill.light_energy = 0.35
	add_child(fill)


func _build_water() -> void:
	var water := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(1200.0, 1200.0)
	plane.subdivide_width = 8
	plane.subdivide_depth = 8
	water.mesh = plane
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.13, 0.24, 0.28)
	mat.roughness = 0.06
	mat.metallic = 0.55
	mat.metallic_specular = 0.9
	water.material_override = mat
	water.position = Vector3(0, 0.0, 0)
	add_child(water)


func _build_bank() -> void:
	var bank := MeshInstance3D.new()
	var disc := CylinderMesh.new()
	disc.top_radius = 34.0
	disc.bottom_radius = 36.0
	disc.height = 2.6
	disc.radial_segments = 48
	bank.mesh = disc
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.42, 0.33, 0.20)
	mat.roughness = 1.0
	bank.material_override = mat
	bank.position = Vector3(0, -1.3, 30.0)
	add_child(bank)

	# Wet sand lip where the bank meets the water.
	var lip := MeshInstance3D.new()
	var ring := TorusMesh.new()
	ring.inner_radius = 30.0
	ring.outer_radius = 34.6
	ring.rings = 64
	ring.ring_segments = 6
	lip.mesh = ring
	var lip_mat := StandardMaterial3D.new()
	lip_mat.albedo_color = Color(0.30, 0.25, 0.17)
	lip_mat.roughness = 0.55
	lip.material_override = lip_mat
	lip.position = Vector3(0, 0.06, 30.0)
	add_child(lip)


func _build_reeds() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 4471
	var stem := StandardMaterial3D.new()
	stem.albedo_color = Color(0.34, 0.34, 0.16)
	stem.roughness = 0.9
	var tip := StandardMaterial3D.new()
	tip.albedo_color = Color(0.46, 0.36, 0.18)
	tip.roughness = 0.9

	for cluster in range(26):
		var angle := rng.randf_range(-1.15, 1.15)
		var radius := rng.randf_range(30.4, 33.6)
		var centre := Vector3(sin(angle) * radius, 0.05, 30.0 - cos(angle) * radius)
		var count := rng.randi_range(5, 11)
		for i in range(count):
			var h := rng.randf_range(0.7, 1.6)
			var stalk := MeshInstance3D.new()
			var mesh := CylinderMesh.new()
			mesh.top_radius = 0.012
			mesh.bottom_radius = 0.022
			mesh.height = h
			mesh.radial_segments = 4
			stalk.mesh = mesh
			stalk.material_override = stem
			stalk.position = centre + Vector3(rng.randf_range(-0.5, 0.5), h * 0.5, rng.randf_range(-0.5, 0.5))
			stalk.rotation_degrees = Vector3(rng.randf_range(-9.0, 9.0), rng.randf_range(0.0, 360.0), rng.randf_range(-9.0, 9.0))
			add_child(stalk)

			var head := MeshInstance3D.new()
			var head_mesh := CylinderMesh.new()
			head_mesh.top_radius = 0.02
			head_mesh.bottom_radius = 0.045
			head_mesh.height = 0.22
			head_mesh.radial_segments = 4
			head.mesh = head_mesh
			head.material_override = tip
			head.position = stalk.position + Vector3(0, h * 0.5 - 0.02, 0)
			add_child(head)


func _build_rocks() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 991
	var wet := StandardMaterial3D.new()
	wet.albedo_color = Color(0.30, 0.28, 0.25)
	wet.roughness = 0.4
	var dry := StandardMaterial3D.new()
	dry.albedo_color = Color(0.46, 0.40, 0.31)
	dry.roughness = 0.95

	for i in range(18):
		var angle := rng.randf_range(-1.3, 1.3)
		var radius := rng.randf_range(29.5, 34.0)
		var pos := Vector3(sin(angle) * radius, 0.0, 30.0 - cos(angle) * radius)
		var size := rng.randf_range(0.35, 1.5)
		var rock := MeshInstance3D.new()
		var mesh := SphereMesh.new()
		mesh.radius = size
		mesh.height = size * 1.35
		mesh.radial_segments = 6
		mesh.rings = 4
		rock.mesh = mesh
		rock.material_override = wet if radius < 31.0 else dry
		rock.position = pos + Vector3(0, size * 0.25, 0)
		rock.rotation_degrees = Vector3(rng.randf_range(-20.0, 20.0), rng.randf_range(0.0, 360.0), rng.randf_range(-20.0, 20.0))
		rock.scale = Vector3(1.0, rng.randf_range(0.5, 0.9), rng.randf_range(0.8, 1.2))
		add_child(rock)


func _build_trees() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1207
	var path := NATURE + "tree_simple.glb"
	if not ResourceLoader.exists(path):
		return
	var packed := load(path) as PackedScene
	if packed == null:
		return
	var leaves := StandardMaterial3D.new()
	leaves.albedo_color = Color(0.30, 0.38, 0.18)
	leaves.roughness = 0.9

	for i in range(9):
		var angle := rng.randf_range(-1.1, 1.1)
		var radius := rng.randf_range(32.0, 40.0)
		var tree := packed.instantiate() as Node3D
		if tree == null:
			continue
		tree.position = Vector3(sin(angle) * radius, 0.1, 30.0 - cos(angle) * radius)
		var s := rng.randf_range(1.6, 3.0)
		tree.scale = Vector3(s, s, s)
		tree.rotation_degrees = Vector3(0, rng.randf_range(0.0, 360.0), 0)
		add_child(tree)
		_paint(tree, leaves)


func _paint(node: Node, mat: StandardMaterial3D) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		var name_l := mi.name.to_lower()
		if "trunk" not in name_l and "bark" not in name_l:
			mi.material_override = mat
	for child in node.get_children():
		_paint(child, mat)


func _build_hills() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 553
	var hill_mat := StandardMaterial3D.new()
	hill_mat.albedo_color = Color(0.56, 0.47, 0.36)
	hill_mat.roughness = 1.0
	for i in range(7):
		var x := -260.0 + float(i) * 85.0 + rng.randf_range(-20.0, 20.0)
		var hill := MeshInstance3D.new()
		var mesh := SphereMesh.new()
		var r := rng.randf_range(70.0, 130.0)
		mesh.radius = r
		mesh.height = r * 2.0
		mesh.radial_segments = 12
		mesh.rings = 6
		hill.mesh = mesh
		hill.material_override = hill_mat
		hill.position = Vector3(x, -r * 0.86, -300.0 + rng.randf_range(-40.0, 40.0))
		hill.scale = Vector3(1.4, 0.75, 1.0)
		add_child(hill)


func _build_arjuna() -> void:
	if not ResourceLoader.exists(HERO):
		return
	var packed := load(HERO) as PackedScene
	if packed == null:
		return
	var hero := packed.instantiate() as Node3D
	if hero == null:
		return
	hero.position = Vector3(1.0, 0.10, 4.6)
	hero.rotation_degrees = Vector3(0, 200.0, 0)
	add_child(hero)


func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 42.0
	cam.near = 0.1
	cam.far = 900.0
	add_child(cam)
	cam.current = true
	cam.position = Vector3(4.0, 3.2, 14.0)
	cam.look_at(Vector3(0.0, 1.2, -30.0))


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	var shots := [
		[Vector3(2.0, 1.7, 9.0), Vector3(0.0, 1.3, 3.5)],      # Arjuna on the bank, back to camera
		[Vector3(-3.0, 0.6, 2.0), Vector3(30.0, 1.0, -40.0)],  # low over the water, into the sun
		[Vector3(26.0, 8.0, 30.0), Vector3(0.0, 0.5, -20.0)],  # wide of the whole shore
		[Vector3(6.0, 0.35, 1.6), Vector3(6.0, 0.6, -6.0)],    # just above the waterline, reeds
		[Vector3(0.0, 22.0, 40.0), Vector3(0.0, 0.0, -40.0)],  # high establishing
		[Vector3(-14.0, 1.2, -6.0), Vector3(2.0, 0.9, 6.0)],   # from the water toward the bank
	]
	for i in range(shots.size()):
		cam.position = shots[i][0]
		cam.look_at(shots[i][1])
		await get_tree().create_timer(0.5).timeout
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var file := "%s/sarovar_%02d.png" % [dir, i]
		img.save_png(file)
		print("CAPTURE saved ", file)
	get_tree().quit()
