extends Node3D

## Chapter 8, "The Last Sunset": the war is over and one arrow is left on the
## string. The player holds the draw; the sun goes down while it is held. Letting
## go of the draw looses the arrow into the ground, and a tap on the lower third
## of the screen lowers the bow instead. Either way the chapter ends.
## Run with `-- --capture` to save review frames into res://captures.

const Terrain := preload("res://scripts/world/terrain.gd")
const Characters := preload("res://scripts/world/characters.gd")
const DaylightScript := preload("res://scripts/world/daylight.gd")
const Bursts := preload("res://scripts/world/bursts.gd")
const Sfx := preload("res://scripts/world/sfx.gd")

const HERO := "res://assets/characters/arjuna_v8.glb"
const KRISHNA := "res://assets/characters/krishna_v1.glb"

const EYE := Vector3(0.9, 1.5, -2.6)
const AIM := Vector3(0.0, 1.35, -9.0)
const CHAPTER_SECONDS := 40.0
const DRAW_TIME := 2.0
const SUN_START := 0.86
const SUN_END := 0.99

var light: Node3D
var cam: Camera3D
var arrow_root: Node3D
var shaft: MeshInstance3D

var t := 0.0
var draw := 0.0
var drawing := false
var state := "play"            # play, loosed, lowered
var said_ten := false
var said_eighteen := false
var said_thirty := false

var draw_bar: ColorRect
var draw_bar_bg: ColorRect
var line: Label
var end_card: Label


func _ready() -> void:
	Terrain.build(self)
	light = DaylightScript.new()
	add_child(light)
	light.build()
	light.set_time(SUN_START)
	build_people()
	arrow_root = Node3D.new()
	add_child(arrow_root)
	_build_camera()
	_build_hud()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()
	else:
		_say("Krishna:  It is over. Put it down.", 4.0)


func build_people() -> void:
	Characters.stand(self, HERO, 1.82, Vector3(0.0, 0.0, -9.0), 0.0)
	Characters.stand(self, KRISHNA, 1.80, Vector3(-1.35, 0.0, -9.4), 20.0)


func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 44.0
	cam.near = 0.1
	cam.far = 800.0
	add_child(cam)
	cam.position = EYE
	cam.look_at(AIM, Vector3.UP)
	cam.current = true


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)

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
	draw_bar.color = Color(0.96, 0.70, 0.34)
	draw_bar.anchor_left = 0.5
	draw_bar.anchor_right = 0.5
	draw_bar.anchor_top = 1.0
	draw_bar.anchor_bottom = 1.0
	draw_bar.offset_left = -160.0
	draw_bar.offset_right = -160.0
	draw_bar.offset_top = -96.0
	draw_bar.offset_bottom = -78.0
	layer.add_child(draw_bar)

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


func _say(text: String, hold: float) -> void:
	line.text = text
	var tw := create_tween()
	tw.tween_property(line, "modulate:a", 1.0, 0.35)
	tw.tween_interval(hold)
	tw.tween_property(line, "modulate:a", 0.0, 0.6)


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state != "play":
		if event is InputEventScreenTouch and event.pressed:
			get_tree().change_scene_to_file("res://scenes/title.tscn")
		return
	# A tap low on the screen while the draw is held puts the bow down.
	if event is InputEventScreenTouch and event.pressed and drawing and draw >= 0.9:
		var height: float = get_viewport().get_visible_rect().size.y
		if event.position.y > height * 0.66:
			_lower()


func _process(delta: float) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state != "play":
		return
	t += delta
	# The sun drops the whole way through the chapter.
	light.set_time(lerpf(SUN_START, SUN_END, clampf(t / CHAPTER_SECONDS, 0.0, 1.0)))
	# Camera pushes in slowly, then rises at the close.
	var k := clampf(t / CHAPTER_SECONDS, 0.0, 1.0)
	cam.position = EYE.lerp(Vector3(0.5, 1.75, -5.4), 0.6 * k)
	cam.position.y += 1.2 * smoothstep(0.88, 1.0, k)
	cam.look_at(AIM, Vector3.UP)
	_beat_lines()
	if Input.is_action_pressed("ui_accept") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		drawing = true
		draw = minf(1.0, draw + delta / DRAW_TIME)
	elif drawing:
		_loose()
		return
	draw_bar.offset_right = -160.0 + 320.0 * draw
	if t >= CHAPTER_SECONDS:
		_lower()


func _beat_lines() -> void:
	if not said_ten and t >= 10.0:
		said_ten = true
		_say("Arjuna:  One arrow is left.", 3.0)
	elif not said_eighteen and t >= 18.0:
		said_eighteen = true
		_say("Krishna:  Then choose what it is for.", 3.4)
	elif not said_thirty and t >= 30.0:
		said_thirty = true
		_say("The sun touches the hills.", 2.4)


## The draw is let go: the last arrow goes into the ground in front of him.
func _loose() -> void:
	if state != "play":
		return
	drawing = false
	if draw < 0.2:
		return
	state = "loosed"
	Sfx.play("bow", self)
	var tip := Vector3(0.0, 0.0, -5.2)
	_spawn_arrow(tip)
	Bursts.dust(self, tip, 10, 1.4, 0.09, 0.7)
	_end("loosed")


## The bow is put down with the arrow still on it.
func _lower() -> void:
	if state != "play":
		return
	state = "lowered"
	drawing = false
	_end("lowered")


func _spawn_arrow(tip: Vector3) -> void:
	shaft = MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = 0.02
	mesh.bottom_radius = 0.02
	mesh.height = 1.1
	shaft.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.82, 0.70, 0.48)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	shaft.material_override = mat
	shaft.position = cam.global_transform * Vector3(0.20, -0.12, -1.0)
	arrow_root.add_child(shaft)
	shaft.look_at(tip, Vector3.UP)
	shaft.rotate_object_local(Vector3.RIGHT, PI / 2.0)
	var tw := create_tween()
	tw.tween_property(shaft, "position", tip + Vector3(0.0, 0.35, 0.0), 0.22).set_trans(Tween.TRANS_LINEAR)


func _end(result: String) -> void:
	draw_bar.visible = false
	draw_bar_bg.visible = false
	end_card.visible = true
	if result == "loosed":
		end_card.text = "The last arrow stands in the ground.\n\nArjuna:  It is done.\n\ntap to go on"
	else:
		end_card.text = "The bow is lowered.\n\nKrishna:  There is nothing left to shoot.\n\ntap to go on"


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	await get_tree().create_timer(0.5).timeout
	await _save(dir, "chapter8_00")
	# The draw held, the sun low.
	draw = 1.0
	draw_bar.offset_right = 160.0
	light.set_time(0.93)
	_say("Arjuna:  One arrow is left.", 3.0)
	await get_tree().create_timer(0.6).timeout
	await _save(dir, "chapter8_01")
	# The card.
	state = "play"
	_end("lowered")
	await get_tree().create_timer(1.4).timeout
	await _save(dir, "chapter8_02")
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
