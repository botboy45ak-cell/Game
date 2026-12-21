extends "res://scripts/kurukshetra.gd"

## Title screen for Kurukshetra.
## The same plain, framed on the chariot at dawn: Arjuna at the wheel, Krishna at
## the reins. The camera drifts in slowly, the title sits high over the field, and
## a tap starts chapter 0 or picks up at the saved chapter.
## Run with `-- --capture` to save a review frame into res://captures.

const STORY_SCENE := "res://scenes/story.tscn"

const CAM_START := Vector3(6.2, 2.05, 1.6)
const CAM_END := Vector3(4.5, 1.9, 3.6)
const CAM_LOOK := Vector3(0.3, 1.25, 8.45)

var drift := 0.0
var started := false
var hint: Label


func _ready() -> void:
	_build_sky_and_light()
	Terrain.build(self)
	Armies.build(self, Vector3(-30.0, 0, ARMY_Z), Color(0.18, 0.28, 0.52), Color(0.80, 0.64, 0.30), 12, 6, 1.6, 1.0)
	_build_banners()
	Chariot.build(self, Vector3(0, 0, 8.0), 8.0)
	_build_arjuna()
	_build_krishna()
	_build_camera()
	_build_title()
	if "--capture" in OS.get_cmdline_user_args():
		_capture()


func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 40.0
	cam.near = 0.1
	cam.far = 800.0
	add_child(cam)
	cam.current = true
	cam.position = CAM_END
	cam.look_at(CAM_LOOK)


func _build_title() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)

	var title := Label.new()
	title.text = "KURUKSHETRA"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 62)
	title.add_theme_color_override("font_color", Color(0.98, 0.94, 0.86))
	title.add_theme_color_override("font_outline_color", Color(0.08, 0.06, 0.04))
	title.add_theme_constant_override("outline_size", 10)
	title.anchor_left = 0.0
	title.anchor_right = 1.0
	title.anchor_top = 0.0
	title.anchor_bottom = 0.0
	title.offset_top = 50.0
	title.offset_bottom = 130.0
	layer.add_child(title)

	var sub := Label.new()
	sub.text = "The Bow and the Charioteer"
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub.add_theme_font_size_override("font_size", 26)
	sub.add_theme_color_override("font_color", Color(0.95, 0.87, 0.72))
	sub.add_theme_color_override("font_outline_color", Color(0.08, 0.06, 0.04))
	sub.add_theme_constant_override("outline_size", 8)
	sub.anchor_left = 0.0
	sub.anchor_right = 1.0
	sub.anchor_top = 0.0
	sub.anchor_bottom = 0.0
	sub.offset_top = 132.0
	sub.offset_bottom = 172.0
	layer.add_child(sub)

	hint = Label.new()
	hint.text = "tap to begin"
	var saved_chapter := _saved_chapter()
	if saved_chapter > 0:
		hint.text = "tap to continue from chapter %d" % saved_chapter
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.add_theme_font_size_override("font_size", 26)
	hint.add_theme_color_override("font_color", Color(0.97, 0.92, 0.82))
	hint.add_theme_color_override("font_outline_color", Color(0.08, 0.06, 0.04))
	hint.add_theme_constant_override("outline_size", 8)
	hint.anchor_left = 0.0
	hint.anchor_right = 1.0
	hint.anchor_top = 1.0
	hint.anchor_bottom = 1.0
	hint.offset_top = -76.0
	hint.offset_bottom = -26.0
	layer.add_child(hint)


# Where the player stopped last time, so the title can offer the way back in.
func _saved_chapter() -> int:
	var path := "user://progress.json"
	if not FileAccess.file_exists(path):
		return 0
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return 0
	var text := file.get_as_text()
	file.close()
	var parsed: Variant = JSON.parse_string(text)
	if parsed is Dictionary:
		return int(parsed.get("index", 0))
	return 0


func _process(delta: float) -> void:
	# Slow push-in on the chariot, and a breathing hint line.
	drift = min(drift + delta * 0.055, 1.0)
	cam.position = CAM_START.lerp(CAM_END, drift)
	cam.look_at(CAM_LOOK)
	if hint != null:
		hint.modulate.a = 0.55 + 0.45 * sin(Time.get_ticks_msec() / 420.0)


func _unhandled_input(event: InputEvent) -> void:
	if started or "--capture" in OS.get_cmdline_user_args():
		return
	var tapped := false
	if event is InputEventScreenTouch:
		tapped = event.pressed
	elif event is InputEventMouseButton:
		tapped = event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if not tapped:
		return
	started = true
	get_tree().change_scene_to_file(STORY_SCENE)


func _capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	await get_tree().create_timer(0.6).timeout
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var file := "%s/title_00.png" % dir
	img.save_png(file)
	print("CAPTURE saved ", file)
	get_tree().quit()
