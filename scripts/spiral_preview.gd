extends Node3D

## Chapter 3 preview: Drona's spiral, seen from the player's side of the field.
## Reuses the Kurukshetra plain and light, lays one army in a coil around the centre,
## and leaves one gap in the coil where chapter 3 will place the shot.
## Run with `-- --capture` to save review frames into res://captures (used by CI).

const Terrain := preload("res://scripts/world/terrain.gd")
const Armies := preload("res://scripts/world/armies.gd")

const CENTER := Vector3(0.0, 0.0, -20.0)
const OUTER_RADIUS := 30.0
const GAP_ANGLE := 90.0
const HDRI := "res://assets/hdri/kiara_2_sunrise_1k.hdr"

var cam: Camera3D


func _ready() -> void:
	_build_sky_and_light()
	Terrain.build(self)
	var placed := Armies.build_spiral(self, CENTER, Color(0.18, 0.28, 0.52), Color(0.80, 0.64, 0.30), 3.0, 6.0, OUTER_RADIUS, 2.6, GAP_ANGLE, 18.0)
	print("spiral soldiers: ", placed)
	_build_gap_marker()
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
		sky_mat.ground_horizon_color = Color(0.78, 0.52, 0.32)
		sky.sky_material = sky_mat

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.9
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.0
	env.fog_enabled = true
	env.fog_light_color = Color(0.92, 0.80, 0.66)
	env.fog_density = 0.003
	env.fog_sky_affect = 0.5
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)

	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.82, 0.62)
	sun.light_energy = 1.5
	sun.rotation_degrees = Vector3(-18.0, 118.0, 0.0)
	sun.shadow_enabled = true
	add_child(sun)


# A thin red post at the mouth of the gap, so a render shows where the shot goes.
func _build_gap_marker() -> void:
	var gap := Armies.spiral_gap_point(CENTER, OUTER_RADIUS, GAP_ANGLE)
	var post := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = Vector3(0.22, 2.2, 0.22)
	post.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.55, 0.09, 0.08)
	mat.roughness = 0.8
	post.material_override = mat
	post.position = gap + Vector3(0, 1.1, 0)
	add_child(post)
	print("gap marker at ", post.position)


func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 48.0
	cam.near = 0.1
	cam.far = 900.0
	add_child(cam)
	cam.current = true
	cam.position = Vector3(0.0, 12.0, 40.0)
	cam.look_at(CENTER + Vector3(0, 0, -1))


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	var gap := Armies.spiral_gap_point(CENTER, OUTER_RADIUS, GAP_ANGLE)
	var shots := [
		[Vector3(0.0, 40.0, 34.0), CENTER],                              # high, the whole coil
		[Vector3(0.0, 2.6, 42.0), gap + Vector3(0, 1.0, 0)],             # from Arjuna's mark at the gap
		[gap + Vector3(6.0, 2.0, 8.0), gap + Vector3(0, 1.2, 0)],        # the mouth of the gap, close
		[Vector3(-26.0, 6.0, 4.0), CENTER + Vector3(0, 1.0, 0)],         # across the coil at eye height
		[Vector3(0.0, 1.7, 46.0), CENTER + Vector3(0, 1.2, 0)],          # what the player sees first
	]
	for i in range(shots.size()):
		cam.position = shots[i][0]
		cam.look_at(shots[i][1])
		await get_tree().create_timer(0.5).timeout
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var file := "%s/spiral_%02d.png" % [dir, i]
		img.save_png(file)
		print("CAPTURE saved ", file)
	get_tree().quit()
