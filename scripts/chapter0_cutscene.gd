extends "res://scripts/kurukshetra.gd"

## Chapter 0 cutscene: "The Field Between Armies".
## Uses the finished Kurukshetra world and plays nine camera beats from
## design/CHAPTERS_0-2.md with their spoken line on screen.
## A tap moves to the next beat; each beat also moves on by itself, and the
## camera keeps pushing in slowly so no frame is a frozen still.
## Run with `-- --capture` to save one review frame per beat into res://captures.

const SHOTS := [
	{"pos": Vector3(-10.0, 11.0, 20.0), "look": Vector3(-16.0, 2.0, -50.0), "line": "Two armies. One field. One family."},
	{"pos": Vector3(12.0, 1.2, -46.0), "look": Vector3(-26.0, 2.4, -56.0), "line": "On the other side stand the men who taught me to fight."},
	{"pos": Vector3(7.4, 1.9, 4.0), "look": Vector3(0.4, 1.4, 8.6), "line": "Krishna, take me between the lines."},
	{"pos": Vector3(0.0, 2.6, -8.0), "look": Vector3(0.0, 1.8, -52.0), "line": "No one has driven here before."},
	{"pos": Vector3(-64.0, 2.0, -55.0), "look": Vector3(-14.0, 1.8, -55.0), "line": "Bhishma. My grandsire. He held me as a child."},
	{"pos": Vector3(3.9, 1.8, 12.6), "look": Vector3(11.0, 1.7, -34.0), "line": "Drona. My teacher. He gave me the bow."},
	{"pos": Vector3(0.6, 2.3, 12.4), "look": Vector3(12.0, 2.2, -55.0), "line": "And there, my cousins. All of them mine."},
	{"pos": Vector3(1.95, 1.58, 8.35), "look": Vector3(1.45, 1.52, 10.35), "line": "I cannot do this."},
	{"pos": Vector3(-3.4, 1.9, 12.6), "look": Vector3(0.6, 1.5, 9.2), "line": "Then sit. And listen."},
]

var subtitle: Label
var hint: Label
var shot_index := 0
var shot_timer := 0.0
var shot_base := Vector3.ZERO
var shot_look := Vector3.ZERO
const SHOT_TIME := 3.0


func _ready() -> void:
	_build_sky_and_light()
	Terrain.build(self)
	Armies.build(self, Vector3(-30.0, 0, ARMY_Z), Color(0.18, 0.28, 0.52), Color(0.80, 0.64, 0.30), 12, 6, 1.6, 1.0)
	Armies.build(self, Vector3(12.0, 0, ARMY_Z), Color(0.48, 0.15, 0.13), Color(0.82, 0.78, 0.70), 12, 6, 1.6, -1.0)
	_build_banners()
	Camp.build(self, Vector3(-7.0, 0, 34.0), Color(0.72, 0.62, 0.46), 1.0)
	Camp.build(self, Vector3(15.0, 0, 33.0), Color(0.60, 0.29, 0.23), -1.0)
	Chariot.build(self, Vector3(0, 0, 8.0), 8.0)
	_build_arjuna()
	_build_krishna()
	_build_cutscene_camera()
	_build_subtitle()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()


func _build_krishna() -> void:
	# Krishna stands at the back of the car with the reins, facing the horses,
	# clear of the parasol pole on his left. Uses the shared helper from the world base.
	Characters.stand(self, KRISHNA, 1.86, Vector3(0.0, 0.84, 8.35), 188.0)


func _build_cutscene_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 40.0
	cam.near = 0.1
	cam.far = 800.0
	add_child(cam)
	cam.current = true
	_place_shot(0)


func _place_shot(index: int) -> void:
	var shot: Dictionary = SHOTS[index]
	shot_base = shot["pos"]
	shot_look = shot["look"]
	cam.position = shot_base
	cam.look_at(shot_look)
	if subtitle != null:
		subtitle.text = shot["line"]


func _build_subtitle() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	subtitle = Label.new()
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitle.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	subtitle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	subtitle.add_theme_font_size_override("font_size", 34)
	subtitle.add_theme_color_override("font_color", Color(0.97, 0.94, 0.88))
	subtitle.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	subtitle.add_theme_constant_override("outline_size", 8)
	subtitle.anchor_left = 0.0
	subtitle.anchor_right = 1.0
	subtitle.anchor_top = 1.0
	subtitle.anchor_bottom = 1.0
	subtitle.offset_left = 60.0
	subtitle.offset_right = -60.0
	subtitle.offset_top = -170.0
	subtitle.offset_bottom = -70.0
	layer.add_child(subtitle)

	hint = Label.new()
	hint.text = "tap to continue"
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	hint.add_theme_font_size_override("font_size", 20)
	hint.add_theme_color_override("font_color", Color(0.92, 0.86, 0.74, 0.8))
	hint.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	hint.add_theme_constant_override("outline_size", 6)
	hint.anchor_left = 1.0
	hint.anchor_right = 1.0
	hint.offset_left = -300.0
	hint.offset_right = -40.0
	hint.offset_top = 30.0
	hint.offset_bottom = 60.0
	layer.add_child(hint)


func _process(delta: float) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	shot_timer += delta
	# A slow push in on every beat, so the frame is never frozen.
	var t: float = clampf(shot_timer / SHOT_TIME, 0.0, 1.0)
	var toward := (shot_look - shot_base).normalized()
	cam.position = shot_base + toward * (0.9 * t)
	cam.look_at(shot_look)
	if shot_timer >= SHOT_TIME and shot_index < SHOTS.size() - 1:
		_next_shot()


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	var tapped := false
	if event is InputEventScreenTouch:
		tapped = event.pressed
	elif event is InputEventMouseButton:
		tapped = event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if tapped and shot_index < SHOTS.size() - 1:
		_next_shot()


func _next_shot() -> void:
	shot_index += 1
	shot_timer = 0.0
	_place_shot(shot_index)


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	for i in range(SHOTS.size()):
		shot_index = i
		_place_shot(i)
		await get_tree().create_timer(0.6).timeout
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var file := "%s/chapter0_%02d.png" % [dir, i]
		img.save_png(file)
		print("CAPTURE saved ", file)
	get_tree().quit()
