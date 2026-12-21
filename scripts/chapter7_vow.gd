extends Node3D

## Chapter 7, "The Night of the Vow": the field after Abhimanyu's death, the pyre
## the only light. Arjuna swears to kill Jayadratha before the next sunset.
## Embers rise from the fire and the player keeps the vow alive by shooting them:
## one arrow per ember, five lives in the oath.
## Run with `-- --capture` to save review frames into res://captures.

const Terrain := preload("res://scripts/world/terrain.gd")
const Characters := preload("res://scripts/world/characters.gd")
const DaylightScript := preload("res://scripts/world/daylight.gd")
const Bursts := preload("res://scripts/world/bursts.gd")
const Sfx := preload("res://scripts/world/sfx.gd")

const HERO := "res://assets/characters/arjuna_v8.glb"
const KRISHNA := "res://assets/characters/krishna_v1.glb"

const EYE := Vector3(0.55, 1.35, -3.4)
const FIRE := Vector3(0.0, 0.0, -14.0)
const VOW_LIVES := 5
const EMBER_COUNT := 5
const EMBER_FIRST := 12.0
const EMBER_GAP := 5.5
const EMBER_FLIGHT := 2.6
const HIT_RADIUS := 0.9
const CHAPTER_SECONDS := 56.0

var light: Node3D
var cam: Camera3D
var fire_root: Node3D
var ember_root: Node3D
var embers: Array[Node3D] = []

var t := 0.0
var lives := VOW_LIVES
var spawned := 0
var shot := 0
var hit := 0
var state := "play"              # play, held, broken
var draw := 0.0
var drawing := false
var aim_yaw := 0.0
var aim_pitch := 0.0

var reticle: Label
var readout: Label
var line: Label
var end_card: Label
var draw_bar: ColorRect
var draw_bar_bg: ColorRect
var arrow_root: Node3D


func _ready() -> void:
	Terrain.build(self)
	light = DaylightScript.new()
	add_child(light)
	light.build()
	_night()
	fire_root = Node3D.new()
	fire_root.position = FIRE
	add_child(fire_root)
	_build_fire()
	build_people()
	ember_root = Node3D.new()
	add_child(ember_root)
	arrow_root = Node3D.new()
	add_child(arrow_root)
	_build_camera()
	_build_hud()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()
	else:
		_say("Krishna:  He was sixteen.", 4.5)


## The sun is gone; only a red seam is left on the horizon.
func _night() -> void:
	light.set_time(0.99)
	var env: Environment = light.env
	if env != null:
		env.ambient_light_energy = 0.22
		env.fog_density = 0.006
		env.fog_light_color = Color(0.30, 0.12, 0.08)
	if light.sky_mat != null:
		light.sky_mat.sky_top_color = Color(0.03, 0.04, 0.10)
		light.sky_mat.sky_horizon_color = Color(0.26, 0.10, 0.07)
		light.sky_mat.ground_horizon_color = Color(0.10, 0.05, 0.04)
	if light.sun != null:
		light.sun.light_energy = 0.22


## The pyre: a low mound of wood and a flame made of the same warm sparks.
func _build_fire() -> void:
	var mound := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = 1.5
	mesh.height = 1.1
	mound.mesh = mesh
	mound.scale = Vector3(1.6, 0.5, 1.2)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.16, 0.10, 0.07)
	mound.material_override = mat
	fire_root.add_child(mound)

	var glow := OmniLight3D.new()
	glow.light_color = Color(1.0, 0.56, 0.22)
	glow.light_energy = 6.0
	glow.omni_range = 22.0
	glow.position = Vector3(0.0, 1.4, 0.0)
	fire_root.add_child(glow)

	var flicker := create_tween().set_loops()
	flicker.tween_property(glow, "light_energy", 4.6, 0.28)
	flicker.tween_property(glow, "light_energy", 6.4, 0.34)


## Arjuna kneels before the fire; Krishna stands just behind him.
func build_people() -> void:
	var arjuna := Characters.stand(self, HERO, 1.82, Vector3(0.0, 0.0, -8.6), 180.0)
	if arjuna != null:
		arjuna.rotation_degrees = Vector3(-12.0, 180.0, 0.0)
	Characters.stand(self, KRISHNA, 1.80, Vector3(1.25, 0.0, -7.3), 200.0)


func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 50.0
	cam.near = 0.1
	cam.far = 800.0
	add_child(cam)
	cam.position = EYE
	cam.look_at(FIRE + Vector3(0.0, 1.2, 0.0), Vector3.UP)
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
	draw_bar.color = Color(0.96, 0.62, 0.30)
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
	readout.offset_right = 760.0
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
	line.offset_top = -80.0
	line.offset_bottom = -20.0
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
	end_card.offset_left = -480.0
	end_card.offset_right = 480.0
	end_card.offset_top = 120.0
	end_card.offset_bottom = 300.0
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
	readout.text = "vow %d   embers %d/%d   hit %d" % [lives, spawned, EMBER_COUNT, hit]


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
	var dir := (FIRE + Vector3(0.0, 1.2, 0.0) - cam.position).normalized()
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
	# The camera pushes in over the chapter, then rises at the close.
	var push := clampf(t / CHAPTER_SECONDS, 0.0, 1.0)
	var at := EYE.lerp(FIRE + Vector3(0.0, 1.05, 6.4), 0.45 * push)
	at.y += 1.6 * smoothstep(0.86, 1.0, push)
	cam.position = at
	if aim_yaw == 0.0 and aim_pitch == 0.0:
		cam.look_at(FIRE + Vector3(0.0, 1.2, 0.0), Vector3.UP)
	_spawn_due()
	_update_readout()
	_check_clock()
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
	draw_bar.color = Color(0.96, 0.62, 0.30) if draw < 0.85 else Color(0.95, 0.30, 0.18)


## One ember per beat, up to the count of the chapter.
func _spawn_due() -> void:
	if spawned >= EMBER_COUNT:
		return
	if t < EMBER_FIRST + EMBER_GAP * float(spawned):
		return
	_spawn_ember()
	if spawned == 1:
		_say("Arjuna:  I will find him before the sun sets.", 3.0)
	elif spawned == EMBER_COUNT:
		_say("Krishna:  Then keep your word. The sun is watching.", 3.4)


func _spawn_ember() -> void:
	var ember := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = 0.20
	mesh.height = 0.40
	ember.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(1.0, 0.68, 0.26)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ember.material_override = mat
	var side := 1.0 if spawned % 2 == 0 else -1.0
	var drift := Vector3(side * (2.0 + 1.6 * float(spawned % 3)), 5.0 + 1.2 * float(spawned % 2), 1.5)
	ember.position = FIRE + Vector3(0.2 * side, 1.6, 0.0)
	ember_root.add_child(ember)
	embers.append(ember)
	spawned += 1
	var tw := create_tween()
	tw.tween_property(ember, "position", ember.position + drift, EMBER_FLIGHT).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(_ember_lost.bind(ember))


## An ember that reaches the dark is a life off the vow.
func _ember_lost(ember: Node3D) -> void:
	if not is_instance_valid(ember):
		return
	if bool(ember.get_meta("taken", false)):
		return
	ember.queue_free()
	embers.erase(ember)
	lives -= 1
	Sfx.play("hit", self)
	_update_readout()
	if lives <= 0:
		_end("broken")


func _release() -> void:
	drawing = false
	if draw < 0.15:
		draw = 0.0
		_refresh_draw_bar()
		return
	draw = 0.0
	_refresh_draw_bar()
	shot += 1
	Sfx.play("bow", self)
	var dir := _aim_direction()
	var best: Node3D = null
	var best_off := HIT_RADIUS
	for ember in embers:
		if not is_instance_valid(ember):
			continue
		var v: Vector3 = ember.position - cam.position
		var along: float = v.dot(dir)
		if along <= 0.0 or along > 60.0:
			continue
		var off: float = (v - dir * along).length()
		if off < best_off:
			best_off = off
			best = ember
	_spawn_arrow(cam.position + dir * minf(best_off + 8.0, 18.0))
	if best == null:
		Bursts.dust(self, cam.position + dir * 12.0, 6, 1.0, 0.08, 0.5)
		return
	best.set_meta("taken", true)
	Bursts.spark(self, best.position, 12, 2.0, 0.04, 0.5)
	Sfx.play("hit", self)
	embers.erase(best)
	best.queue_free()
	hit += 1
	_update_readout()


func _spawn_arrow(point: Vector3) -> void:
	var arrow := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = 0.03
	mesh.bottom_radius = 0.03
	mesh.height = 1.0
	arrow.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.80, 0.64, 0.42)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	arrow.material_override = mat
	arrow.position = cam.global_transform * Vector3(0.24, -0.16, -1.0)
	arrow_root.add_child(arrow)
	arrow.look_at(point, Vector3.UP)
	arrow.rotate_object_local(Vector3.RIGHT, PI / 2.0)
	var tw := create_tween()
	tw.tween_property(arrow, "position", point, 0.18).set_trans(Tween.TRANS_LINEAR)
	var clear := create_tween()
	clear.tween_interval(0.6)
	clear.tween_callback(arrow.queue_free)


## The clock and the last ember both end the chapter.
func _check_clock() -> void:
	if t < CHAPTER_SECONDS:
		return
	if lives > 0:
		_end("held")
	else:
		_end("broken")


func _end(result: String) -> void:
	if state != "play":
		return
	state = result
	reticle.visible = false
	draw_bar.visible = false
	draw_bar_bg.visible = false
	readout.visible = false
	end_card.visible = true
	if result == "held":
		end_card.text = "The vow holds.\n\nArjuna:  Before the sun sets, or I go into the fire.\n\ntap to go on"
	else:
		Sfx.play("hit", self)
		end_card.text = "The vow breaks in the dark.\n\nKrishna:  A vow is kept by the man who keeps it.\n\ntap to go on"


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	await get_tree().create_timer(0.5).timeout
	await _save(dir, "chapter7_00")
	# One ember up, one arrow away.
	_spawn_ember()
	await get_tree().create_timer(0.7).timeout
	await _save(dir, "chapter7_01")
	# Three embers in the air at once.
	_spawn_ember()
	_spawn_ember()
	await get_tree().create_timer(0.9).timeout
	await _save(dir, "chapter7_02")
	# The card.
	state = "play"
	_end("held")
	await get_tree().create_timer(1.6).timeout
	await _save(dir, "chapter7_03")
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
