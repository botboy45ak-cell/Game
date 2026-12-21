extends "res://scripts/kurukshetra.gd"

## Chapter 2 archery: aim, draw, wind, release.
## Bhishma stands on the field. The player drags to aim, holds to draw and
## releases. Wind pushes the arrow sideways, so the shot is read before it leaves
## the bow. Four clean hits and Bhishma goes down, with a line from him.
## Run with `-- --capture` to save review frames into res://captures.
## Arjuna's first-person bow and hands come with his arm rig; until then the aim
## readout and the reticle carry the shot.

const BASE_POS := Vector3(0.0, 0.0, -9.0)
const TARGET_POS := Vector3(0.0, 1.05, -9.0)
const BHISHMA := "res://assets/characters/bhishma_v2.glb"
const TARGET_RADIUS := 1.1
const HIT_RADIUS := 0.55
const WIND := 2.6
const HITS_TO_FALL := 4
const Sfx := preload("res://scripts/world/sfx.gd")

var arrow_root: Node3D
var draw := 0.0
var drawing := false
var shots := 0
var hits := 0

var reticle: Control
var draw_bar: ColorRect
var draw_bar_bg: ColorRect
var readout: Label
var wind_arrow: Label
var end_card: Label
var dummy: Node3D
var dummy_home := Vector3.ZERO
var finished := false
var aim_yaw := 0.0
var aim_pitch := 0.0
var aiming := false
var state := "aim"
var flash_rect: ColorRect


func _ready() -> void:
	_build_sky_and_light()
	Terrain.build(self)
	Armies.build(self, Vector3(-30.0, 0, ARMY_Z), Color(0.18, 0.28, 0.52), Color(0.80, 0.64, 0.30), 12, 6, 1.6, 1.0)
	_build_banners()
	_build_dummy()
	arrow_root = Node3D.new()
	add_child(arrow_root)
	_build_camera()
	_build_hud()
	_build_flash()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()
	else:
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)


func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 45.0
	cam.near = 0.1
	cam.far = 800.0
	add_child(cam)
	cam.current = true
	cam.position = Vector3(0.0, 1.7, 2.0)
	cam.look_at(TARGET_POS)


func _aim_direction() -> Vector3:
	# The camera's forward, turned by the player's drag.
	var dir := (TARGET_POS - cam.position).normalized()
	dir = dir.rotated(Vector3.UP, deg_to_rad(aim_yaw))
	dir = dir.rotated(cam.global_transform.basis.x.normalized(), deg_to_rad(aim_pitch))
	return dir


func _apply_aim() -> void:
	var dir := _aim_direction()
	cam.look_at(cam.position + dir, Vector3.UP)


func _build_dummy() -> void:
	# Bhishma himself, standing on the field and facing the player.
	dummy = Characters.stand(self, BHISHMA, 1.98, BASE_POS, 0.0)
	if dummy != null:
		dummy_home = dummy.position
		return
	# Fallback: a straw dummy on a post, if the model is missing.
	var post := MeshInstance3D.new()
	var post_mesh := CylinderMesh.new()
	post_mesh.top_radius = 0.10
	post_mesh.bottom_radius = 0.14
	post_mesh.height = 1.4
	post.mesh = post_mesh
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.34, 0.24, 0.16)
	wood.roughness = 1.0
	post.material_override = wood
	post.position = TARGET_POS + Vector3(0, -0.7, 0)
	add_child(post)

	var body := MeshInstance3D.new()
	var body_mesh := CapsuleMesh.new()
	body_mesh.radius = TARGET_RADIUS
	body_mesh.height = TARGET_RADIUS * 2.6
	body.mesh = body_mesh
	var straw := StandardMaterial3D.new()
	straw.albedo_color = Color(0.62, 0.50, 0.28)
	straw.roughness = 0.95
	body.material_override = straw
	body.position = TARGET_POS
	add_child(body)
	dummy = body
	dummy_home = body.position


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)

	reticle = Label.new()
	reticle.text = "+"
	reticle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	reticle.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	reticle.add_theme_font_size_override("font_size", 40)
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

	wind_arrow = Label.new()
	wind_arrow.text = "wind  >>"
	wind_arrow.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	wind_arrow.add_theme_font_size_override("font_size", 22)
	wind_arrow.add_theme_color_override("font_color", Color(0.90, 0.86, 0.76))
	wind_arrow.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	wind_arrow.add_theme_constant_override("outline_size", 6)
	wind_arrow.anchor_left = 0.5
	wind_arrow.anchor_right = 0.5
	wind_arrow.anchor_top = 0.0
	wind_arrow.anchor_bottom = 0.0
	wind_arrow.offset_left = -120.0
	wind_arrow.offset_right = 120.0
	wind_arrow.offset_top = 24.0
	wind_arrow.offset_bottom = 54.0
	layer.add_child(wind_arrow)

	readout = Label.new()
	readout.add_theme_font_size_override("font_size", 24)
	readout.add_theme_color_override("font_color", Color(0.95, 0.91, 0.82))
	readout.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	readout.add_theme_constant_override("outline_size", 6)
	readout.anchor_left = 0.0
	readout.anchor_top = 0.0
	readout.offset_left = 40.0
	readout.offset_top = 24.0
	readout.offset_right = 600.0
	readout.offset_bottom = 60.0
	layer.add_child(readout)

	end_card = Label.new()
	end_card.text = "Bhishma falls.\n\n\"Well struck, child. Take the field.\""
	end_card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	end_card.add_theme_font_size_override("font_size", 34)
	end_card.add_theme_color_override("font_color", Color(0.97, 0.93, 0.84))
	end_card.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	end_card.add_theme_constant_override("outline_size", 10)
	end_card.set_anchors_preset(Control.PRESET_CENTER_TOP)
	end_card.offset_left = -460.0
	end_card.offset_right = 460.0
	end_card.offset_top = 140.0
	end_card.offset_bottom = 300.0
	end_card.visible = false
	layer.add_child(end_card)
	_update_readout()


func _update_readout() -> void:
	readout.text = "shots  %d     hits  %d" % [shots, hits]


func _unhandled_input(event: InputEvent) -> void:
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
	# Drag to aim: the reticle stays in the middle, the world moves.
	aim_yaw = clamp(aim_yaw - rel.x * 0.15, -30.0, 30.0)
	aim_pitch = clamp(aim_pitch - rel.y * 0.15, -18.0, 18.0)
	_apply_aim()


func _process(delta: float) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if Input.is_action_pressed("ui_accept") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		drawing = true
		draw = min(1.0, draw + delta * 0.85)
	elif drawing:
		_release()
	if not drawing and draw > 0.0:
		draw = max(0.0, draw - delta * 1.6)
	_refresh_draw_bar()


func _refresh_draw_bar() -> void:
	draw_bar.offset_right = -160.0 + 320.0 * draw
	draw_bar.color = Color(0.94, 0.76, 0.40) if draw < 0.85 else Color(0.86, 0.35, 0.22)


func _release() -> void:
	drawing = false
	if draw < 0.15:
		draw = 0.0
		_refresh_draw_bar()
		return
	var shot_draw := draw
	shots += 1
	_spawn_arrow(shot_draw)
	Sfx.play("bow", self)
	draw = 0.0
	_refresh_draw_bar()
	_update_readout()


func _aim_point(shot_draw: float) -> Vector3:
	# Where the centre of the screen lands, plus the wind drift for this pull.
	var origin := cam.global_position
	var forward := -cam.global_transform.basis.z
	var dist := origin.distance_to(TARGET_POS)
	var point := origin + forward * dist
	point.x += WIND * (1.0 - shot_draw) * (dist / 16.0)
	return point


func _resolve_shot(shot_draw: float) -> void:
	var point := _aim_point(shot_draw)
	var on_target := Vector2(point.x - TARGET_POS.x, point.y - TARGET_POS.y).length() <= HIT_RADIUS
	if on_target:
		hits += 1
		Sfx.play("hit", self)
		_stagger()
		_kick_camera()
		_flash()
		if hits >= HITS_TO_FALL and not finished:
			_bhishma_falls()


func _stagger() -> void:
	# Every hit rocks him, so each arrow reads as a hit.
	if dummy == null or finished:
		return
	var rock := create_tween()
	rock.tween_property(dummy, "rotation_degrees", Vector3(0.0, 0.0, -6.0), 0.12)
	rock.tween_property(dummy, "rotation_degrees", Vector3.ZERO, 0.28)


# A short kick and a warm flash, so the hit is felt in the hand.
func _kick_camera() -> void:
	if cam == null:
		return
	cam.v_offset = 0.07
	cam.h_offset = -0.025
	var tween := create_tween()
	tween.set_parallel(true)
	tween.tween_property(cam, "v_offset", 0.0, 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(cam, "h_offset", 0.0, 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _build_flash() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 20
	add_child(layer)
	flash_rect = ColorRect.new()
	flash_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	flash_rect.color = Color(1.0, 0.95, 0.80)
	flash_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	flash_rect.modulate.a = 0.0
	layer.add_child(flash_rect)


func _flash() -> void:
	if flash_rect == null:
		return
	flash_rect.modulate.a = 0.38
	var tween := create_tween()
	tween.tween_property(flash_rect, "modulate:a", 0.0, 0.26)


func _bhishma_falls() -> void:
	finished = true
	# The aim HUD goes with him; only his line stays.
	reticle.visible = false
	draw_bar.visible = false
	draw_bar_bg.visible = false
	wind_arrow.visible = false
	readout.visible = false
	end_card.visible = true
	Sfx.play("win", self)
	if dummy == null:
		return
	# He goes over sideways and settles on the ground.
	var fall := create_tween()
	fall.set_parallel(true)
	fall.tween_property(dummy, "rotation_degrees", Vector3(0.0, 0.0, -82.0), 1.5).set_trans(Tween.TRANS_QUAD)
	fall.tween_property(dummy, "position", dummy_home + Vector3(0.45, 0.0, 0.0), 1.5).set_trans(Tween.TRANS_QUAD)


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
	var start := cam.global_transform * Vector3(0.26, -0.12, -1.00)
	var point := _aim_point(shot_draw)
	arrow.position = start
	arrow_root.add_child(arrow)
	arrow.look_at(point, Vector3.UP)
	# The arrow flies, then the hit is counted where it lands.
	var flight_time := 0.28
	var tween := create_tween()
	tween.tween_property(arrow, "position", point, flight_time).set_trans(Tween.TRANS_LINEAR)
	tween.tween_callback(_resolve_shot.bind(shot_draw))
	tween.tween_callback(_update_readout)
	# The arrow stays where it landed for a moment, then the field clears.
	var clear := create_tween()
	clear.tween_interval(1.2)
	clear.tween_callback(arrow.queue_free)


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	# 1. Bhishma stands, bow at rest.
	await get_tree().create_timer(0.5).timeout
	await _save(dir, "chapter2_00")
	# 2. Half draw: the bar fills.
	draw = 0.45
	_refresh_draw_bar()
	await get_tree().create_timer(0.2).timeout
	await _save(dir, "chapter2_01")
	# 3. Full draw, from a little to the side.
	draw = 1.0
	_refresh_draw_bar()
	cam.position = Vector3(-2.4, 1.7, 2.0)
	cam.look_at(TARGET_POS)
	await get_tree().create_timer(0.2).timeout
	await _save(dir, "chapter2_02")
	# 4. Loose the arrow at full pull: catch it in the air, then where it lands.
	draw = 1.0
	cam.position = Vector3(0.0, 1.7, 2.0)
	cam.look_at(TARGET_POS)
	_release()
	await get_tree().create_timer(0.12).timeout
	await _save(dir, "chapter2_03")
	await get_tree().create_timer(0.4).timeout
	await _save(dir, "chapter2_04")
	# 5. Short pull: wind pushes it wide, a miss.
	draw = 0.5
	cam.position = Vector3(0.0, 1.7, 2.0)
	cam.look_at(TARGET_POS)
	_release()
	await get_tree().create_timer(0.45).timeout
	await _save(dir, "chapter2_05")
	# 6. Fourth hit: Bhishma goes down, with his line.
	hits = HITS_TO_FALL - 1
	draw = 1.0
	cam.position = Vector3(0.0, 1.7, 2.0)
	cam.look_at(TARGET_POS)
	_release()
	await get_tree().create_timer(1.7).timeout
	await _save(dir, "chapter2_06")
	# 7. Drag to aim: the same full pull now lands beside him.
	# Stand him back up first, so this frame shows a live target.
	hits = 0
	finished = false
	reticle.visible = true
	draw_bar.visible = true
	draw_bar_bg.visible = true
	wind_arrow.visible = true
	readout.visible = true
	end_card.visible = false
	dummy.rotation_degrees = Vector3.ZERO
	dummy.position = dummy_home
	_update_readout()
	aim_yaw = 7.0
	aim_pitch = 2.0
	_apply_aim()
	draw = 1.0
	_refresh_draw_bar()
	_release()
	await get_tree().create_timer(0.12).timeout
	await _save(dir, "chapter2_07")
	get_tree().quit()


func _save(dir: String, name: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var file := "%s/%s.png" % [dir, name]
	img.save_png(file)
	print("CAPTURE saved ", file)
