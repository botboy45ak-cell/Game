extends Node3D

## Chapter 3, first playable piece: Drona's coil, the gap in it, and the riders
## coming out of the gap toward Arjuna. The gap walks around the coil, one rider at
## a time comes through, and the player drags to aim and lets go to shoot. A shot
## that lands while a rider is still in the opening stops him; three through and the
## gap is lost, six stopped and it holds.
## Run with `-- --capture` to save review frames into res://captures (used by CI).

const Terrain := preload("res://scripts/world/terrain.gd")
const Armies := preload("res://scripts/world/armies.gd")
const Characters := preload("res://scripts/world/characters.gd")
const GapWatch := preload("res://scripts/world/gap_watch.gd")

const CENTER := Vector3(0.0, 0.0, -58.0)
const OUTER_RADIUS := 30.0
const GAP_ANGLE := 90.0
const RIDER_PATH := "res://assets/characters/base_human_knight.glb"
const HERO := "res://assets/characters/arjuna_v8.glb"
const PLAYER_SPOT := Vector3(0.0, 0.0, -8.0)
const OUT_RUN := 14.0            # metres a rider covers before he is clear
const BREACH_LIMIT := 3          # riders through before the gap is lost
const HITS_TO_HOLD := 6          # stops that hold the gap
const AIM_DISTANCE := 20.0       # metres from Arjuna to the mouth of the gap
const HDRI := "res://assets/hdri/kiara_2_sunrise_1k.hdr"

var watch := GapWatch.new()
var cam: Camera3D
var hud: Label
var _rider_nodes := {}
var _down := {}
var aim_yaw := 0.0
var aim_marker: MeshInstance3D
var draw := 0.0
var drawing := false
var hits := 0
var ended := false
var end_card: Label


func _ready() -> void:
	_build_sky_and_light()
	Terrain.build(self)
	var placed := Armies.build_spiral(self, CENTER, Color(0.18, 0.28, 0.52), Color(0.80, 0.64, 0.30), 3.0, 6.0, OUTER_RADIUS, 2.6, GAP_ANGLE, watch.gap_width_deg)
	print("coil soldiers: ", placed)
	_build_arjuna()
	_build_gap_gate()
	_build_hud()
	_build_aim_marker()
	_build_camera()
	watch.reset()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()
	else:
		set_process(true)


func _process(delta: float) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if ended:
		return
	watch.tick(delta)
	_draw_riders()
	_draw_hud()
	_place_aim_marker()
	# Hold to draw, let go to shoot, the same hand as chapter 2.
	if Input.is_action_pressed("ui_accept") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		drawing = true
		draw = minf(1.0, draw + delta * 0.9)
	elif drawing:
		_release()
	if watch.through >= BREACH_LIMIT:
		_end("The gap is lost.")
	elif hits >= HITS_TO_HOLD:
		_end("The gap holds.")


func _unhandled_input(event: InputEvent) -> void:
	if ended:
		if event is InputEventScreenTouch and event.pressed:
			get_tree().change_scene_to_file("res://scenes/title.tscn")
		return
	if "--capture" in OS.get_cmdline_user_args():
		return
	var rel := Vector2.ZERO
	var dragged := false
	if event is InputEventScreenDrag:
		rel = event.relative
		dragged = true
	elif event is InputEventMouseMotion:
		rel = event.relative
		dragged = event.button_mask != 0
	if not dragged:
		return
	aim_yaw = clampf(aim_yaw - rel.x * 0.18, -40.0, 40.0)
	_place_aim_marker()


# Where the arrow would land, as an angle around the coil, from the player's yaw.
func _aim_angle() -> float:
	var lateral := AIM_DISTANCE * tan(deg_to_rad(aim_yaw))
	return GAP_ANGLE - rad_to_deg(atan2(lateral, OUTER_RADIUS))


func _release() -> void:
	drawing = false
	if draw < 0.2:
		draw = 0.0
		return
	draw = 0.0
	var result := watch.shoot(_aim_angle(), watch.gap_width_deg * 0.5)
	if result == "hit":
		hits += 1
	_draw_riders()
	_draw_hud()


func _build_aim_marker() -> void:
	aim_marker = MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = 0.0
	mesh.bottom_radius = 0.35
	mesh.height = 1.6
	mesh.radial_segments = 8
	aim_marker.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.98, 0.94, 0.72)
	mat.emission_enabled = true
	mat.emission = Color(0.95, 0.80, 0.35)
	aim_marker.material_override = mat
	add_child(aim_marker)
	_place_aim_marker()


func _place_aim_marker() -> void:
	if aim_marker == null:
		return
	var a := deg_to_rad(_aim_angle())
	aim_marker.position = CENTER + Vector3(cos(a), 0.0, sin(a)) * (OUTER_RADIUS + 2.0) + Vector3(0.0, 1.2, 0.0)
	aim_marker.rotation_degrees = Vector3(180.0, 0.0, 0.0)


func _end(text: String) -> void:
	ended = true
	if end_card == null:
		var layer := CanvasLayer.new()
		add_child(layer)
		end_card = Label.new()
		end_card.set_anchors_preset(Control.PRESET_FULL_RECT)
		end_card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		end_card.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		end_card.add_theme_font_size_override("font_size", 64)
		end_card.add_theme_color_override("font_color", Color(0.98, 0.95, 0.88))
		end_card.add_theme_color_override("font_outline_color", Color(0.10, 0.08, 0.06))
		end_card.add_theme_constant_override("outline_size", 12)
		layer.add_child(end_card)
	end_card.text = text + "\n\nStopped %d  |  Through %d\n\nTap to the title" % [watch.stopped, watch.through]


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
		if state == GapWatch.STOPPED and not _down.has(id):
			# He is down: lay him out once, so the line reads as broken.
			_down[id] = true
			node.rotation_degrees = Vector3(0.0, node.rotation_degrees.y, 78.0)
			node.position = pos + Vector3(0.0, 0.25, 0.0)


# Two tall banners at the mouth of the gap, so the opening reads at 20 m.
func _build_gap_gate() -> void:
	var cloth := StandardMaterial3D.new()
	cloth.albedo_color = Color(0.52, 0.10, 0.09)
	cloth.roughness = 0.85
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.28, 0.19, 0.12)
	wood.roughness = 0.9
	var half := watch.gap_width_deg * 0.5 + 2.5
	for sign_x in [-1.0, 1.0]:
		var a := deg_to_rad(GAP_ANGLE + sign_x * half)
		var foot := CENTER + Vector3(cos(a), 0.0, sin(a)) * (OUTER_RADIUS + 1.5)
		var pole := MeshInstance3D.new()
		var pole_mesh := CylinderMesh.new()
		pole_mesh.top_radius = 0.09
		pole_mesh.bottom_radius = 0.12
		pole_mesh.height = 6.4
		pole_mesh.radial_segments = 8
		pole.mesh = pole_mesh
		pole.material_override = wood
		pole.position = foot + Vector3(0.0, 3.2, 0.0)
		add_child(pole)
		var flag := MeshInstance3D.new()
		var flag_mesh := BoxMesh.new()
		flag_mesh.size = Vector3(0.06, 2.6, 1.1)
		flag.mesh = flag_mesh
		flag.material_override = cloth
		flag.position = foot + Vector3(0.0, 4.6, 0.0)
		add_child(flag)
		var tip := MeshInstance3D.new()
		var tip_mesh := SphereMesh.new()
		tip_mesh.radius = 0.14
		tip_mesh.height = 0.28
		tip.mesh = tip_mesh
		tip.material_override = cloth
		tip.position = foot + Vector3(0.0, 6.5, 0.0)
		add_child(tip)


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
	cam.position = PLAYER_SPOT + Vector3(0.9, 2.7, 5.2)
	cam.look_at(Vector3(0.0, 1.3, -28.0))


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	var gap := Armies.spiral_gap_point(CENTER, OUTER_RADIUS, GAP_ANGLE)
	var shots := [
		[PLAYER_SPOT + Vector3(0.9, 2.7, 5.2), Vector3(0.0, 1.3, -28.0)],   # over Arjuna's shoulder at the gap
		[Vector3(0.0, 52.0, -12.0), CENTER],                                # the whole coil
		[gap + Vector3(9.0, 3.5, 9.0), gap + Vector3(0, 1.0, 2.0)],         # riders coming out of the gap
		[Vector3(16.0, 2.2, -18.0), gap],                                   # from the side of the mouth
	]
	for i in range(shots.size()):
		# Let a rider appear so the frames show the mechanic, not an empty field.
		watch.tick(1.1)
		if i == 2:
			# One clean shot so the frame shows a rider down.
			watch.shoot(watch.gap_angle_at())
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
