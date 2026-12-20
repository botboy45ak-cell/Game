extends Node3D

## Kurukshetra plain: the first real world scene for the game.
## Dawn light, dry earth, two armies facing each other, banners and war chariots,
## with Arjuna beside his chariot, Krishna at the reins, and the war camp behind
## the lines.
## Run with `-- --capture` to save review frames into res://captures (used by CI).

const Terrain := preload("res://scripts/world/terrain.gd")
const Armies := preload("res://scripts/world/armies.gd")
const Chariot := preload("res://scripts/world/chariot.gd")
const Camp := preload("res://scripts/world/camp.gd")
const Characters := preload("res://scripts/world/characters.gd")

const ARMY_Z := -55.0
const HDRI := "res://assets/hdri/kiara_2_sunrise_1k.hdr"
const HERO := "res://assets/characters/arjuna_v8.glb"
const KRISHNA := "res://assets/characters/krishna_v1.glb"

var cam: Camera3D


func _ready() -> void:
	_build_sky_and_light()
	Terrain.build(self)
	Armies.build(self, Vector3(-30.0, 0, ARMY_Z), Color(0.18, 0.28, 0.52), Color(0.80, 0.64, 0.30), 12, 6, 1.6, 1.0)
	Armies.build(self, Vector3(12.0, 0, ARMY_Z), Color(0.48, 0.15, 0.13), Color(0.82, 0.78, 0.70), 12, 6, 1.6, -1.0)
	_build_banners()
	Camp.build(self, Vector3(-7.0, 0, 34.0), Color(0.72, 0.62, 0.46), 1.0)
	Camp.build(self, Vector3(15.0, 0, 33.0), Color(0.60, 0.29, 0.23), -1.0)
	Chariot.build(self, Vector3(0, 0, 8.0), 8.0)
	Chariot.build(self, Vector3(-40.0, 0, -38.0), -20.0)
	_build_arjuna()
	_build_krishna()
	_build_camera()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()


func _build_sky_and_light() -> void:
	var sky := Sky.new()
	if ResourceLoader.exists(HDRI):
		var pano := PanoramaSkyMaterial.new()
		pano.panorama = load(HDRI)
		pano.energy_multiplier = 1.0
		sky.sky_material = pano
	else:
		var sky_mat := ProceduralSkyMaterial.new()
		sky_mat.sky_top_color = Color(0.10, 0.16, 0.36)
		sky_mat.sky_horizon_color = Color(0.95, 0.60, 0.34)
		sky_mat.sky_curve = 0.10
		sky_mat.ground_bottom_color = Color(0.28, 0.20, 0.14)
		sky_mat.ground_horizon_color = Color(0.78, 0.52, 0.32)
		sky_mat.sun_angle_max = 16.0
		sky_mat.sun_curve = 0.10
		sky.sky_material = sky_mat

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.sky_rotation = Vector3(0.0, deg_to_rad(140.0), 0.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.85
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 0.9
	env.fog_enabled = true
	env.fog_light_color = Color(0.88, 0.70, 0.52)
	env.fog_density = 0.0040
	env.fog_sky_affect = 0.55
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-10.0, 40.0, 0.0)
	sun.light_color = Color(1.0, 0.80, 0.58)
	sun.light_energy = 1.6
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 140.0
	add_child(sun)

	# Cool fill light from the opposite side, so the plain is not one flat orange.
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-35.0, -62.0, 0.0)
	fill.light_color = Color(0.52, 0.66, 0.95)
	fill.light_energy = 0.35
	fill.shadow_enabled = false
	add_child(fill)


# Arjuna standing beside his chariot, at game scale (the GLB is about 2 m tall).
func _build_arjuna() -> void:
	if not ResourceLoader.exists(HERO):
		return
	var packed := load(HERO) as PackedScene
	if packed == null:
		return
	var hero := packed.instantiate() as Node3D
	if hero == null:
		return
	hero.position = Vector3(1.45, 0, 10.4)
	hero.rotation_degrees = Vector3(0, 195.0, 0)
	add_child(hero)


# Krishna at the reins, on the car under the parasol.
func _build_krishna() -> void:
	Characters.stand(self, KRISHNA, 1.86, Vector3(0.0, 0.84, 8.35), 188.0)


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
		[Vector3(-2.0, 2.6, -14.0), Vector3(70.0, 14.0, -220.0)],  # toward the rising sun
		[Vector3(2.0, 1.6, -2.0), Vector3(0, 1.1, 7.0)],  # chariot from the horses' side
		[Vector3(3.4, 1.8, 12.9), Vector3(1.45, 1.15, 10.4)],  # Arjuna beside the chariot
		[Vector3(2.0, 6.5, 52.0), Vector3(2.0, 1.2, 33.0)],  # the war camp behind the lines
		[Vector3(4.2, 1.9, 3.4), Vector3(0.0, 1.15, 8.35)],  # Krishna at the reins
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
