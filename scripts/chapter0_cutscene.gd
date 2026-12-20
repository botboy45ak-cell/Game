extends "res://scripts/kurukshetra.gd"

## Chapter 0 cutscene: "The Field Between Armies".
## Uses the finished Kurukshetra world and plays nine camera beats from
## design/CHAPTERS_0-2.md with their spoken line on screen.
## Run with `-- --capture` to save one review frame per beat into res://captures.

const SHOTS := [
	{"pos": Vector3(-30.0, 26.0, 30.0), "look": Vector3(-30.0, 2.0, -55.0), "line": "Two armies. One field. One family."},
	{"pos": Vector3(12.0, 1.2, -46.0), "look": Vector3(-26.0, 2.4, -56.0), "line": "On the other side stand the men who taught me to fight."},
	{"pos": Vector3(4.2, 2.2, 14.5), "look": Vector3(1.0, 1.4, 9.0), "line": "Krishna, take me between the lines."},
	{"pos": Vector3(0.0, 2.6, -8.0), "look": Vector3(0.0, 1.8, -52.0), "line": "No one has driven here before."},
	{"pos": Vector3(-14.0, 2.0, -44.0), "look": Vector3(-34.0, 2.4, -56.0), "line": "Bhishma. My grandsire. He held me as a child."},
	{"pos": Vector3(2.3, 1.7, 11.6), "look": Vector3(1.45, 1.5, 10.4), "line": "Drona. My teacher. He gave me the bow."},
	{"pos": Vector3(0.6, 2.3, 12.4), "look": Vector3(12.0, 2.2, -55.0), "line": "And there, my cousins. All of them mine."},
	{"pos": Vector3(2.4, 0.9, 11.4), "look": Vector3(1.5, 1.0, 10.4), "line": "I cannot do this."},
	{"pos": Vector3(-3.4, 1.9, 12.6), "look": Vector3(0.6, 1.5, 9.2), "line": "Then sit. And listen."},
]

var subtitle: Label
var shot_index := 0
var shot_timer := 0.0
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
	_build_cutscene_camera()
	_build_subtitle()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()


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
	cam.position = shot["pos"]
	cam.look_at(shot["look"])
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


func _process(delta: float) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	shot_timer += delta
	if shot_timer >= SHOT_TIME and shot_index < SHOTS.size() - 1:
		shot_timer = 0.0
		shot_index += 1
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
