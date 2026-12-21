extends Node3D

## Chapter 3, first playable piece: Drona's coil, the gap in it, and the riders
## coming out of the gap toward Arjuna. The gap walks around the coil and closes,
## one rider at a time comes through, and the run ends when enough get past.
## Shooting is not wired yet: this scene proves the field, the timing and the riders.
## Run with `-- --capture` to save review frames into res://captures (used by CI).

const Terrain := preload("res://scripts/world/terrain.gd")
const Armies := preload("res://scripts/world/armies.gd")
const Characters := preload("res://scripts/world/characters.gd")
const GapWatch := preload("res://scripts/world/gap_watch.gd")

const CENTER := Vector3(0.0, 0.0, -20.0)
const OUTER_RADIUS := 30.0
const GAP_ANGLE := 90.0
const RIDER_PATH := "res://assets/characters/base_human_knight.glb"
const HERO := "res://assets/characters/arjuna_v8.glb"
const PLAYER_SPOT := Vector3(0.0, 0.0, 14.0)
const OUT_RUN := 14.0            # metres a rider covers before he is clear
const BREACH_LIMIT := 3          # riders through before the gap is lost
const HDRI := "res://assets/hdri/kiara_2_sunrise_1k.hdr"

var watch := GapWatch.new()
var cam: Camera3D
var hud: Label
var _rider_nodes := {}


func _ready() -> void:
	_build_sky_and_light()
	Terrain.build(self)
	var placed := Armies.build_spiral(self, CENTER, Color(0.18, 0.28, 0.52), Color(0.80, 0.64, 0.30), 3.0, 6.0, OUTER_RADIUS, 2.6, GAP_ANGLE, watch.gap_width_deg)
	print("coil soldiers: ", placed)
	_build_arjuna()
	_build_hud()
	_build_camera()
	watch.reset()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()
	else:
		set_process(true)


func _process(delta: float) -> void:
	watch.tick(delta)
	_draw_riders()
	_draw_hud()


func _build_sky_and_light() -> void:
	var sky := Sky.new()
	if ResourceLoader.exists(HDRI):
		var pano := PanoramaSkyMaterial.new()
		pano.panorama = load(HDRI)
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


func _build_arjuna() -> void:
	var hero := Characters.stand(self, HERO, 1.82, PLAYER_SPOT, 180.0)
	if hero == null:
		push_error("Arjuna model missing: " + HERO)


# Where a rider stands at his age: out of the gap, along the line of the opening.
func _rider_position(rider: Dictionary) -> Vector3:
	var a := deg_to_rad(float(rider["angle"]))
	var t := clampf(float(rider["age"]) / maxf(watch.clear_time, 0.01), 0.0, 1.0)
	var out := OUTER_RADIUS + OUT_RUN * t
	return CENTER + Vector3(cos(a), 0.0, sin(a)) * out


func _draw_riders() -> void:
	for rider in watch.riders:
		var id := int(rider["id"])
		var state := String(rider["state"])
		if state == GapWatch.THROUGH:
			if _rider_nodes.has(id):
				(_rider_nodes[id] as Node3D).visible = false
			continue
		var pos := _rider_position(rider)
		var node: Node3D = _rider_nodes.get(id)
		if node == null:
			var to_player := PLAYER_SPOT - pos
			var yaw := rad_to_deg(atan2(to_player.x, to_player.z))
			node = Characters.stand(self, RIDER_PATH, 1.75, pos, yaw)
			if node == null:
				continue
			_rider_nodes[id] = node
		else:
			node.position = pos
		if state == GapWatch.STOPPED:
			# He is down: keep him short so the line reads as broken.
			node.scale = Vector3(node.scale.x, node.scale.y * 0.45, node.scale.z)
			node.rotation_degrees = Vector3(0.0, node.rotation_degrees.y, 78.0)


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = Label.new()
	hud.position = Vector2(28.0, 24.0)
	hud.add_theme_font_size_override("font_size", 34)
	hud.add_theme_color_override("font_color", Color(0.98, 0.95, 0.88))
	hud.add_theme_color_override("font_outline_color", Color(0.10, 0.08, 0.06))
	hud.add_theme_constant_override("outline_size", 8)
	layer.add_child(hud)
	_draw_hud()


func _draw_hud() -> void:
	if hud == null:
		return
	var left := maxi(BREACH_LIMIT - watch.through, 0)
	hud.text = "Hold the gap.  Riders through %d of %d  |  Stopped %d  |  Left %d" % [watch.through, BREACH_LIMIT, watch.stopped, left]


func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 52.0
	cam.near = 0.1
	cam.far = 900.0
	add_child(cam)
	cam.current = true
	cam.position = PLAYER_SPOT + Vector3(0.6, 2.4, 4.2)
	cam.look_at(Vector3(0.0, 1.4, -8.0))


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	var gap := Armies.spiral_gap_point(CENTER, OUTER_RADIUS, GAP_ANGLE)
	var shots := [
		[PLAYER_SPOT + Vector3(0.6, 2.4, 4.2), Vector3(0.0, 1.4, -8.0)],   # over Arjuna's shoulder at the gap
		[Vector3(0.0, 46.0, 36.0), CENTER],                                 # the whole coil
		[gap + Vector3(8.0, 3.0, 12.0), gap + Vector3(0, 1.0, 6.0)],        # riders coming out of the gap
		[Vector3(14.0, 2.0, 10.0), gap],                                    # from the side of the mouth
	]
	for i in range(shots.size()):
		# Let a few riders appear so the frames show the mechanic, not an empty field.
		if i < 2:
			watch.tick(1.2)
		else:
			watch.tick(4.0)
		_draw_riders()
		_draw_hud()
		cam.position = shots[i][0]
		cam.look_at(shots[i][1])
		await get_tree().create_timer(0.4).timeout
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var file := "%s/chapter3_%02d.png" % [dir, i]
		img.save_png(file)
		print("CAPTURE saved ", file)
	print("riders: spawned %d, through %d, stopped %d" % [watch.riders.size(), watch.through, watch.stopped])
	get_tree().quit()
