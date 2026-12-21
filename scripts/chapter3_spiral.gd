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
const Sfx := preload("res://scripts/world/sfx.gd")

const CENTER := Vector3(0.0, 0.0, -58.0)
const OUTER_RADIUS := 30.0
const GAP_ANGLE := 90.0
const RIDER_PATH := "res://assets/characters/base_human_knight.glb"
const HERO := "res://assets/characters/arjuna_v8.glb"
const DRONA := "res://assets/characters/drona_v1.glb"
const DRONA_LINE := "Drona: Hold the gap, Arjuna. Let them come to you."
const PLAYER_SPOT := Vector3(0.0, 0.0, -8.0)
const OUT_RUN := 14.0            # metres a rider covers before he is clear
const BREACH_LIMIT := 3          # riders through before the gap is lost
const HITS_TO_HOLD := 6          # stops that hold the gap
const AIM_DISTANCE := 20.0       # metres from Arjuna to the mouth of the gap
const HDRI := "res://assets/hdri/kiara_2_sunrise_1k.hdr"
const BOW_HAND := Vector3(0.3, 1.45, -0.4)  # where the arrow leaves Arjuna, relative to his feet
const ARROW_FLIGHT := 0.2        # seconds from the bow to the aim point
const RUN_SPEED := 7.0           # m/s a rider who got through keeps running at
const PASS_RADIUS := 66.0        # past this radius the runner is beyond the camera and is removed
const SLOW_SCALE := 0.25         # time scale for the chapter's winning stop
const SLOW_TIME := 0.6           # real seconds the winning stop plays in slow motion

var watch := GapWatch.new()
var cam: Camera3D
var hud: Label
var _rider_nodes := {}
var _down := {}
var aim_yaw := 0.0
var aim_marker: MeshInstance3D
var _marker_post: MeshInstance3D
var draw := 0.0
var drawing := false
var hits := 0
var ended := false
var end_card: Label
var _clock := 0.0                  # seconds since the chapter started (scaled by slow motion)
var _through_since := {}           # rider id -> _clock when he got through
var _closing := false              # the winning stop has landed; the end card is coming
var _flash_rect: ColorRect


func _ready() -> void:
	_build_sky_and_light()
	Terrain.build(self)
	var placed := Armies.build_spiral(self, CENTER, Color(0.18, 0.28, 0.52), Color(0.80, 0.64, 0.30), 3.0, 6.0, OUTER_RADIUS, 2.6, GAP_ANGLE, watch.gap_width_deg)
	print("coil soldiers: ", placed)
	_build_arjuna()
	_build_gap_gate()
	_build_hud()
	Characters.stand(self, DRONA, 1.86, CENTER, 0.0)
	_build_teacher_line()
	_build_aim_marker()
	_build_camera()
	_build_flash()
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
	_clock += delta
	_advance(delta)
	# Hold to draw, let go to shoot, the same hand as chapter 2.
	if not _closing:
		if Input.is_action_pressed("ui_accept") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
			drawing = true
			draw = minf(1.0, draw + delta * 0.9)
		elif drawing:
			_release()
	if watch.through >= BREACH_LIMIT and not _closing:
		_end("The gap is lost.")


# One step of the world: riders move, the coil is redrawn, the HUD and aim follow.
func _advance(delta: float) -> void:
	watch.tick(delta)
	_draw_riders()
	_draw_hud()
	_place_aim_marker()


func _unhandled_input(event: InputEvent) -> void:
	if ended:
		if event is InputEventScreenTouch and event.pressed:
			get_tree().change_scene_to_file("res://scenes/title.tscn")
		return
	if "--capture" in OS.get_cmdline_user_args() or _closing:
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
	_loose(_aim_angle())


# A real arrow: it leaves the bow and reaches the aim point in ARROW_FLIGHT seconds.
# The shot only counts when it lands, so a rider can still walk out of the gap in between.
func _loose(angle: float) -> void:
	Sfx.play("bow", self)
	var arrow := Node3D.new()
	add_child(arrow)
	var shaft := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = 0.02
	mesh.bottom_radius = 0.02
	mesh.height = 0.9
	shaft.mesh = mesh
	shaft.rotation_degrees = Vector3(90.0, 0.0, 0.0)
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.82, 0.74, 0.55)
	shaft.material_override = wood
	arrow.add_child(shaft)
	var start := PLAYER_SPOT + BOW_HAND
	var target := _aim_world(angle)
	arrow.position = start
	arrow.look_at(target, Vector3.UP)
	var tween := create_tween()
	tween.tween_property(arrow, "position", target, ARROW_FLIGHT).set_trans(Tween.TRANS_LINEAR)
	tween.tween_callback(_on_arrow_landed.bind(angle, arrow))


func _on_arrow_landed(angle: float, arrow: Node3D) -> void:
	arrow.queue_free()
	_resolve(angle)


func _resolve(angle: float) -> void:
	var result := watch.shoot(angle, watch.gap_width_deg * 0.5)
	if result == "hit":
		hits += 1
		Sfx.play("hit", self)
		_kick_camera()
		_flash()
		if hits >= HITS_TO_HOLD:
			_win_slowmo()
	_draw_riders()
	_draw_hud()


# Camera kick and screen flash, so a stopped rider reads as a hit.
func _kick_camera() -> void:
	if cam == null:
		return
	cam.v_offset = 0.09
	cam.h_offset = -0.03
	var tween := create_tween()
	tween.set_parallel(true)
	tween.tween_property(cam, "v_offset", 0.0, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(cam, "h_offset", 0.0, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _build_flash() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 20
	add_child(layer)
	_flash_rect = ColorRect.new()
	_flash_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_flash_rect.color = Color(1.0, 0.96, 0.85)
	_flash_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_flash_rect.modulate.a = 0.0
	layer.add_child(_flash_rect)


func _flash() -> void:
	if _flash_rect == null:
		return
	_flash_rect.modulate.a = 0.45
	var tween := create_tween()
	tween.tween_property(_flash_rect, "modulate:a", 0.0, 0.25)


# The stop that wins the chapter: 0.6 s of slow motion, then the card.
func _win_slowmo() -> void:
	_closing = true
	Engine.time_scale = SLOW_SCALE
	var timer := get_tree().create_timer(SLOW_TIME, true, false, true)
	timer.timeout.connect(_finish_win)


func _finish_win() -> void:
	Engine.time_scale = 1.0
	Sfx.play("win", self)
	_end("The gap holds.")


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _aim_world(angle: float) -> Vector3:
	var a := deg_to_rad(angle)
	return CENTER + Vector3(cos(a), 0.0, sin(a)) * (OUTER_RADIUS + 2.0) + Vector3(0.0, 1.2, 0.0)


# A ring on the ground where the arrow will land, and a thin post so it can be
# seen over the men in the way. It reads as a target, not a floating shape.
func _build_aim_marker() -> void:
	aim_marker = MeshInstance3D.new()
	var ring := TorusMesh.new()
	ring.inner_radius = 0.34
	ring.outer_radius = 0.46
	ring.rings = 24
	ring.ring_segments = 8
	aim_marker.mesh = ring
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.98, 0.83, 0.42)
	mat.emission_enabled = true
	mat.emission = Color(0.95, 0.66, 0.22)
	mat.emission_energy_multiplier = 1.6
	aim_marker.material_override = mat
	add_child(aim_marker)
	_marker_post = MeshInstance3D.new()
	var post := CylinderMesh.new()
	post.top_radius = 0.02
	post.bottom_radius = 0.02
	post.height = 1.5
	_marker_post.mesh = post
	_marker_post.material_override = mat
	add_child(_marker_post)
	_place_aim_marker()


func _place_aim_marker() -> void:
	if aim_marker == null:
		return
	var point := _aim_world(_aim_angle()) - Vector3(0.0, 1.2, 0.0)
	aim_marker.position = point + Vector3(0.0, 0.06, 0.0)
	if _marker_post != null:
		_marker_post.position = point + Vector3(0.0, 0.75, 0.0)
	# A slow pulse, so the eye finds the ring at 20 m.
	var t := 1.0 + 0.06 * sin(Time.get_ticks_msec() / 220.0)
	aim_marker.scale = Vector3(t, 1.0, t)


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
		var node: Node3D = _rider_nodes.get(id)
		if state == GapWatch.THROUGH:
			if not _through_since.has(id):
				_through_since[id] = _clock
			if node != null:
				_run_past(rider, node)
			continue
		if state == GapWatch.STOPPED and _down.has(id):
			continue  # already lying where he fell
		var pos := _rider_position(rider)
		if node == null:
			var to_player := PLAYER_SPOT - pos
			var yaw := rad_to_deg(atan2(to_player.x, to_player.z))
			node = Characters.stand(self, RIDER_PATH, 1.75, pos, yaw)
			if node == null:
				continue
			_rider_nodes[id] = node
		if state == GapWatch.STOPPED:
			# He is down: lay him flat on the ground where he stopped, and leave him there.
			_down[id] = pos
			_lay_down(node, pos)
		else:
			node.position = pos


# Flat on his back on the ground, feet turned to the rear.
func _lay_down(node: Node3D, pos: Vector3) -> void:
	var yaw := node.rotation_degrees.y
	node.rotation_degrees = Vector3(-90.0, yaw, 0.0)
	node.position = pos
	var box := Characters._aabb(node)
	node.position.y += 0.03 - box.position.y


# A rider who got through keeps running on along the line of the gap, past the camera, then is gone.
func _run_past(rider: Dictionary, node: Node3D) -> void:
	var id := int(rider["id"])
	var since := _clock - float(_through_since[id])
	var a := deg_to_rad(float(rider["angle"]))
	var outward := Vector3(cos(a), 0.0, sin(a))
	var side := Vector3(sin(a), 0.0, -cos(a))
	var run := maxf(0.0, since * RUN_SPEED)
	var r := OUTER_RADIUS + OUT_RUN + run
	if r > PASS_RADIUS:
		node.queue_free()
		_rider_nodes.erase(id)
		return
	var travel := (outward + side * 0.2).normalized()
	node.visible = true
	node.position = CENTER + outward * r + side * (run * 0.2)
	node.rotation_degrees = Vector3(0.0, rad_to_deg(atan2(travel.x, travel.z)), 0.0)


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


func _build_teacher_line() -> void:
	var line := Label.new()
	line.text = DRONA_LINE
	line.position = Vector2(28.0, 96.0)
	line.add_theme_font_size_override("font_size", 26)
	line.add_theme_color_override("font_color", Color(0.96, 0.86, 0.56))
	line.add_theme_color_override("font_outline_color", Color(0.10, 0.08, 0.06))
	line.add_theme_constant_override("outline_size", 6)
	layer.add_child(line)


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
	var over := PLAYER_SPOT + Vector3(0.9, 2.7, 5.2)
	var over_look := Vector3(0.0, 1.3, -28.0)
	# A rider is in the gap at 1.1 s: loose a real arrow at the opening.
	_advance(1.1)
	_loose(watch.gap_angle_at())
	await _shot(dir, "chapter3_00", over, over_look, 0.08)                 # arrow in flight
	await _shot(dir, "chapter3_01", gap + Vector3(9.0, 3.5, 9.0), gap + Vector3(0, 1.0, 2.0), 0.45)  # rider down
	_advance(1.4)
	await _shot(dir, "chapter3_02", Vector3(16.0, 2.2, -18.0), gap, 0.1)  # the next rider coming out
	_advance(3.0)
	await _shot(dir, "chapter3_03", over, over_look, 0.1)                 # the one who got through, running past
	await _shot(dir, "chapter3_04", Vector3(0.0, 52.0, -12.0), CENTER, 0.1)  # the whole coil
	print("riders: spawned %d, through %d, stopped %d" % [watch.riders.size(), watch.through, watch.stopped])
	get_tree().quit()


func _shot(dir: String, name: String, pos: Vector3, look: Vector3, wait: float) -> void:
	await get_tree().create_timer(wait).timeout
	cam.position = pos
	cam.look_at(look)
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var file := "%s/%s.png" % [dir, name]
	img.save_png(file)
	print("CAPTURE saved ", file)
