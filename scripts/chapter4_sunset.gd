extends Node3D

## Chapter 4, "Before the Sun Sets": Jayadratha hides behind a wall of twelve
## men, the sun is going down, and Arjuna has eight arrows. The front rank takes
## a shot that lands on it, the gaps let one through to the second rank, and
## Jayadratha can only be hit while he stands out in the open. At sixty seconds
## a cloud takes the sun for six seconds, then the sun comes back for four, and
## one clean shot in that window ends the chapter.
## Run with `-- --capture` to save review frames into res://captures.

const Terrain := preload("res://scripts/world/terrain.gd")
const Characters := preload("res://scripts/world/characters.gd")
const DaylightScript := preload("res://scripts/world/daylight.gd")
const WallScript := preload("res://scripts/world/wall.gd")
const Sfx := preload("res://scripts/world/sfx.gd")

const HERO := "res://assets/characters/arjuna_v8.glb"
const EYE := Vector3(0.0, 1.7, 0.0)
const WALL_SPOT := Vector3(0.0, 0.0, -18.0)
const ARROWS := 8
const CHAPTER_SECONDS := 90.0
const CLOUD_AT := 60.0
const CLOUD_DIM := 1.5
const CLOUD_HOLD := 3.0
const CLOUD_BACK := 1.5
const WINDOW_AFTER_CLOUD := 4.0
const ARROW_FLIGHT := 0.22

var light: Node3D
var wall: Node3D
var cam: Camera3D
var arrow_root: Node3D

var arrows_left := ARROWS
var shots := 0
var hits := 0
var t := 0.0
var draw := 0.0
var drawing := false
var aim_yaw := 0.0
var aim_pitch := 0.0
var state := "play"          # play, won, lost
var cloud_done := false
var cloud_going := false
var window_open := false
var window_clock := 0.0

var reticle: Label
var draw_bar: ColorRect
var draw_bar_bg: ColorRect
var readout: Label
var line: Label
var end_card: Label


func _ready() -> void:
	Terrain.build(self)
	light = DaylightScript.new()
	add_child(light)
	light.build()
	light.set_time(0.0)

	Characters.stand(self, HERO, 1.82, Vector3(0.0, 0.0, 1.2), 180.0)
	wall = WallScript.new()
	add_child(wall)
	wall.build(WALL_SPOT)

	arrow_root = Node3D.new()
	add_child(arrow_root)
	_build_camera()
	_build_hud()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()
	else:
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
		_say("Arjuna:  The sun is going. His name goes with it.", 4.5)


func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 50.0
	cam.near = 0.1
	cam.far = 800.0
	add_child(cam)
	cam.position = EYE + Vector3(0.0, 0.0, 1.2)
	cam.look_at(WALL_SPOT + Vector3(0.0, 1.2, 0.0), Vector3.UP)
	cam.current = true


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)

	reticle = Label.new()
	reticle.text = "+"
	reticle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	reticle.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	reticle.add_theme_font_size_override("font_size", 38)
	reticle.add_theme_color_override("font_color", Color(0.98, 0.95, 0.88, 0.95))
	reticle.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	reticle.add_theme_constant_override("outline_size", 6)
	reticle.set_anchors_preset(Control.PRESET_CENTER)
	reticle.offset_left = -30.0
	reticle.offset_right = 30.0
	reticle.offset_top = -30.0
	reticle.offset_bottom = 30.0
	layer.add_child(reticle)

	draw_bar_bg = ColorRect.new()
	draw_bar_bg.color = Color(0.06, 0.05, 0.04, 0.6)
	draw_bar_bg.anchor_left = 0.5
	draw_bar_bg.anchor_right = 0.5
	draw_bar_bg.anchor_top = 1.0
	draw_bar_bg.anchor_bottom = 1.0
	draw_bar_bg.offset_left = -160.0
	draw_bar_bg.offset_right = 160.0
	draw_bar_bg.offset_top = -96.0
	draw_bar_bg.offset_bottom = -78.0
	layer.add_child(draw_bar_bg)

	draw_bar = ColorRect.new()
	draw_bar.color = Color(0.94, 0.76, 0.40)
	draw_bar.anchor_left = 0.5
	draw_bar.anchor_right = 0.5
	draw_bar.anchor_top = 1.0
	draw_bar.anchor_bottom = 1.0
	draw_bar.offset_left = -160.0
	draw_bar.offset_right = -160.0
	draw_bar.offset_top = -96.0
	draw_bar.offset_bottom = -78.0
	layer.add_child(draw_bar)

	readout = Label.new()
	readout.add_theme_font_size_override("font_size", 26)
	readout.add_theme_color_override("font_color", Color(0.95, 0.91, 0.82))
	readout.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	readout.add_theme_constant_override("outline_size", 6)
	readout.anchor_left = 0.0
	readout.anchor_top = 0.0
	readout.offset_left = 40.0
	readout.offset_top = 22.0
	readout.offset_right = 700.0
	readout.offset_bottom = 60.0
	layer.add_child(readout)

	line = Label.new()
	line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	line.add_theme_font_size_override("font_size", 30)
	line.add_theme_color_override("font_color", Color(0.97, 0.94, 0.88))
	line.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	line.add_theme_constant_override("outline_size", 8)
	line.anchor_left = 0.0
	line.anchor_right = 1.0
	line.anchor_top = 1.0
	line.anchor_bottom = 1.0
	line.offset_left = 70.0
	line.offset_right = -70.0
	line.offset_top = -160.0
	line.offset_bottom = -80.0
	line.modulate.a = 0.0
	layer.add_child(line)

	end_card = Label.new()
	end_card.text = ""
	end_card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	end_card.add_theme_font_size_override("font_size", 34)
	end_card.add_theme_color_override("font_color", Color(0.97, 0.93, 0.84))
	end_card.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	end_card.add_theme_constant_override("outline_size", 10)
	end_card.set_anchors_preset(Control.PRESET_CENTER_TOP)
	end_card.offset_left = -460.0
	end_card.offset_right = 460.0
	end_card.offset_top = 150.0
	end_card.offset_bottom = 320.0
	end_card.visible = false
	layer.add_child(end_card)
	_update_readout()


func _say(text: String, hold: float) -> void:
	line.text = text
	var tw := create_tween()
	tw.tween_property(line, "modulate:a", 1.0, 0.35)
	tw.tween_interval(hold)
	tw.tween_property(line, "modulate:a", 0.0, 0.6)


func _update_readout() -> void:
	readout.text = "arrows %d   down %d   sun %d%%" % [arrows_left, hits, int(t / CHAPTER_SECONDS * 100.0)]


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state != "play":
		if event is InputEventScreenTouch and event.pressed:
			get_tree().change_scene_to_file("res://scenes/title.tscn")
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
	aim_yaw = clampf(aim_yaw - rel.x * 0.14, -26.0, 26.0)
	aim_pitch = clampf(aim_pitch - rel.y * 0.14, -14.0, 14.0)
	_apply_aim()


func _aim_direction() -> Vector3:
	var dir := (WALL_SPOT + Vector3(0.0, 1.2, 0.0) - cam.position).normalized()
	dir = dir.rotated(Vector3.UP, deg_to_rad(aim_yaw))
	dir = dir.rotated(cam.global_transform.basis.x.normalized(), deg_to_rad(aim_pitch))
	return dir


func _apply_aim() -> void:
	cam.look_at(cam.position + _aim_direction(), Vector3.UP)


func _process(delta: float) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state != "play":
		return
	t += delta
	light.set_time(clampf(t / CHAPTER_SECONDS, 0.0, 1.0))
	if not cloud_done and t >= CLOUD_AT and not cloud_going:
		_cloud_beat()
	if window_open:
		window_clock += delta
		if window_clock > WINDOW_AFTER_CLOUD and state == "play":
			_end("lost")
	wall.tick(delta)
	_update_readout()
	if Input.is_action_pressed("ui_accept") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		drawing = true
		draw = minf(1.0, draw + delta * 0.85)
	elif drawing:
		_release()
	if not drawing and draw > 0.0:
		draw = maxf(0.0, draw - delta * 1.6)
	_refresh_draw_bar()


func _refresh_draw_bar() -> void:
	draw_bar.offset_right = -160.0 + 320.0 * draw
	draw_bar.color = Color(0.94, 0.76, 0.40) if draw < 0.85 else Color(0.86, 0.35, 0.22)


func _cloud_beat() -> void:
	cloud_going = true
	cloud_done = true
	light.cloud_beat(CLOUD_DIM, CLOUD_HOLD, CLOUD_BACK)
	_say("Jayadratha:  The light is gone. The day is mine.", 3.0)
	var wait := CLOUD_DIM + CLOUD_HOLD + CLOUD_BACK
	await get_tree().create_timer(wait).timeout
	window_open = true
	window_clock = 0.0
	_say("Krishna:  Wait. The sky is not finished.", 2.5)


func _release() -> void:
	drawing = false
	if draw < 0.15 or arrows_left <= 0:
		draw = 0.0
		_refresh_draw_bar()
		return
	var shot_draw := draw
	arrows_left -= 1
	shots += 1
	_spawn_arrow(shot_draw)
	Sfx.play("bow", self)
	draw = 0.0
	_refresh_draw_bar()
	_update_readout()


func _aim_point(shot_draw: float) -> Vector3:
	var origin := cam.global_position
	var forward := -cam.global_transform.basis.z
	var dist := origin.distance_to(WALL_SPOT)
	var point := origin + forward * dist
	# A weak pull drops short of where the reticle sits.
	point += Vector3(0.0, (1.0 - shot_draw) * 1.6, 0.0)
	return point


func _resolve_shot(point: Vector3) -> void:
	if state != "play":
		return
	if wall.exposed and wall.hit_jayadratha(point):
		hits += 1
		Sfx.play("hit", self)
		window_open = false
		_end("won")
		return
	var r: Dictionary = wall.hit_test(point)
	if r["hit"]:
		hits += 1
		Sfx.play("hit", self)
		_update_readout()
	if arrows_left <= 0:
		_end("lost")


func _spawn_arrow(shot_draw: float) -> void:
	var arrow := MeshInstance3D.new()
	var shaft := CylinderMesh.new()
	shaft.top_radius = 0.015
	shaft.bottom_radius = 0.015
	shaft.height = 0.9
	arrow.mesh = shaft
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.82, 0.74, 0.55)
	arrow.material_override = mat
	var start := cam.global_transform * Vector3(0.24, -0.14, -1.0)
	var point := _aim_point(shot_draw)
	arrow.position = start
	arrow_root.add_child(arrow)
	arrow.look_at(point, Vector3.UP)
	var tw := create_tween()
	tw.tween_property(arrow, "position", point, ARROW_FLIGHT).set_trans(Tween.TRANS_LINEAR)
	tw.tween_callback(_resolve_shot.bind(point))
	var clear := create_tween()
	clear.tween_interval(1.4)
	clear.tween_callback(arrow.queue_free)


func _end(result: String) -> void:
	if state != "play":
		return
	state = result
	reticle.visible = false
	draw_bar.visible = false
	draw_bar_bg.visible = false
	end_card.visible = true
	if result == "won":
		Sfx.play("win", self)
		end_card.text = "Jayadratha falls before the sun.\n\n\"For Abhimanyu.\"\n\narrows left  %d     down  %d\n\ntap to return to the title" % [arrows_left, hits]
	else:
		end_card.text = "The sun is gone.\n\narrows left  0     down  %d\n\ntap to return to the title" % hits


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	light.set_time(0.15)
	await _save(dir, "chapter4_00")
	t = 30.0
	light.set_time(0.45)
	aim_yaw = -6.0
	_apply_aim()
	draw = 0.85
	_refresh_draw_bar()
	await _save(dir, "chapter4_01")
	# Two men down and Jayadratha out in the open.
	wall.hit_test(WALL_SPOT + Vector3(-1.0, 0.9, 0.0))
	wall.hit_test(WALL_SPOT + Vector3(2.9, 0.9, 0.0))
	if wall.jayadratha != null:
		wall.jayadratha.visible = true
		wall.exposed = true
	await get_tree().create_timer(0.5).timeout
	light.set_time(0.62)
	await _save(dir, "chapter4_02")
	light.set_time(0.9)
	light.cover(1.0)
	await _save(dir, "chapter4_03")
	print("wall: front standing %d, back %d" % [wall.standing_front(), wall.back.size()])
	# Only close the game when this chapter runs on its own, so the story
	# capture can walk on past it.
	if get_parent() == get_tree().root:
		get_tree().quit()


func _save(dir: String, name: String) -> void:
	await RenderingServer.frame_post_draw
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var file := dir.path_join(name + ".png")
	img.save_png(file)
	print("CAPTURE saved " + file)
