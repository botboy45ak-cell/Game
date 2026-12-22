extends Node3D

## Chapter runner: plays chapter 0, then 1, 2, 3, 4, 5, 6, 7 and 8 without a reload.
## Each chapter is its own scene. The runner watches the chapter's own state
## and swaps the scene when that chapter ends. A short title card covers the swap,
## an end card closes the chapters with the path the player chose and
## leads back to the title, and the top left corner pauses.
## Progress is saved to user://progress.json, so a closed game offers Continue.
## Run with `-- --capture` to save one frame per chapter into res://captures.

const CHAPTERS := [
	{"scene": "res://scenes/chapter0.tscn", "title": "Chapter 0\nTHE FIELD BETWEEN ARMIES", "next_wait": 3.0},
	{"scene": "res://scenes/chapter1.tscn", "title": "Chapter 1\nTHE SONG OF DUTY", "next_wait": 3.0},
	{"scene": "res://scenes/chapter2.tscn", "title": "Chapter 2\nBHISHMA'S FALL", "next_wait": 0.0},
	{"scene": "res://scenes/chapter3.tscn", "title": "Chapter 3\nTHE TEACHER'S WALL", "next_wait": 0.0},
	{"scene": "res://scenes/chapter4.tscn", "title": "Chapter 4\nBEFORE THE SUN SETS", "next_wait": 0.0},
	{"scene": "res://scenes/chapter5.tscn", "title": "Chapter 5\nTHE MAN WHO NEVER MISSES", "next_wait": 0.0},
	{"scene": "res://scenes/chapter6.tscn", "title": "Chapter 6\nTHE BOY IN THE CIRCLE", "next_wait": 0.0},
	{"scene": "res://scenes/chapter7.tscn", "title": "Chapter 7\nTHE NIGHT OF THE VOW", "next_wait": 0.0},
	{"scene": "res://scenes/chapter8.tscn", "title": "Chapter 8\nTHE LAST SUNSET", "next_wait": 0.0},
]

const SAVE_PATH := "user://progress.json"

var index := -1
var current: Node3D
var title_card: Label
var fade: ColorRect
var card_time := 0.0
var card_holds := 2.4

var pause_panel: Control
var start_panel: Control
var paused := false
var at_end := false
var path_totals := {"duty": 0, "devotion": 0, "knowledge": 0}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_build_overlay()
	_build_pause()
	var saved := _read_save()
	var resume_at := int(saved.get("index", 0))
	if "path" in saved and saved["path"] is Dictionary:
		path_totals = saved["path"]
	if resume_at > 0 and resume_at < CHAPTERS.size() and not "--capture" in OS.get_cmdline_user_args():
		_build_start_choice(resume_at)
	else:
		_start(0)
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()


func _build_overlay() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 5
	add_child(layer)

	title_card = Label.new()
	title_card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title_card.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	title_card.add_theme_font_size_override("font_size", 44)
	title_card.add_theme_color_override("font_color", Color(0.97, 0.93, 0.84))
	title_card.add_theme_color_override("font_outline_color", Color(0.04, 0.03, 0.02))
	title_card.add_theme_constant_override("outline_size", 10)
	title_card.set_anchors_preset(Control.PRESET_FULL_RECT)
	title_card.visible = false
	layer.add_child(title_card)

	fade = ColorRect.new()
	fade.color = Color(0.03, 0.02, 0.02, 0.85)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade.visible = false
	layer.add_child(fade)
	layer.move_child(fade, 0)


func _build_pause() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	pause_panel = Control.new()
	pause_panel.process_mode = Node.PROCESS_MODE_ALWAYS
	pause_panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	pause_panel.visible = false
	layer.add_child(pause_panel)

	var dim := ColorRect.new()
	dim.color = Color(0.04, 0.03, 0.03, 0.72)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	pause_panel.add_child(dim)

	var box := VBoxContainer.new()
	box.set_anchors_preset(Control.PRESET_CENTER)
	box.offset_left = -200.0
	box.offset_right = 200.0
	box.offset_top = -140.0
	box.offset_bottom = 140.0
	box.add_theme_constant_override("separation", 18)
	pause_panel.add_child(box)

	var title := Label.new()
	title.text = "Paused"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 38)
	title.add_theme_color_override("font_color", Color(0.97, 0.93, 0.84))
	box.add_child(title)

	var resume := Button.new()
	resume.text = "Resume"
	resume.custom_minimum_size = Vector2(400.0, 64.0)
	resume.add_theme_font_size_override("font_size", 28)
	resume.pressed.connect(_toggle_pause)
	box.add_child(resume)

	var restart := Button.new()
	restart.text = "Start again"
	restart.custom_minimum_size = Vector2(400.0, 64.0)
	restart.add_theme_font_size_override("font_size", 28)
	restart.pressed.connect(_restart)
	box.add_child(restart)


# Two ways in: pick the story up where it stopped, or start it again.
func _build_start_choice(resume_at: int) -> void:
	var layer := CanvasLayer.new()
	layer.layer = 12
	add_child(layer)
	start_panel = Control.new()
	start_panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	layer.add_child(start_panel)

	var dim := ColorRect.new()
	dim.color = Color(0.04, 0.03, 0.03, 0.86)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	start_panel.add_child(dim)

	var box := VBoxContainer.new()
	box.set_anchors_preset(Control.PRESET_CENTER)
	box.offset_left = -220.0
	box.offset_right = 220.0
	box.offset_top = -150.0
	box.offset_bottom = 150.0
	box.add_theme_constant_override("separation", 16)
	start_panel.add_child(box)

	var head := Label.new()
	head.text = "KURUKSHETRA"
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	head.add_theme_font_size_override("font_size", 40)
	head.add_theme_color_override("font_color", Color(0.97, 0.93, 0.84))
	box.add_child(head)

	var where := Label.new()
	where.text = "You stopped at chapter %d" % resume_at
	where.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	where.add_theme_font_size_override("font_size", 26)
	where.add_theme_color_override("font_color", Color(0.92, 0.86, 0.72))
	box.add_child(where)

	var carry := Button.new()
	carry.text = "Continue"
	carry.custom_minimum_size = Vector2(440.0, 68.0)
	carry.add_theme_font_size_override("font_size", 28)
	carry.pressed.connect(_choose_continue.bind(resume_at))
	box.add_child(carry)

	var fresh := Button.new()
	fresh.text = "Start from the beginning"
	fresh.custom_minimum_size = Vector2(440.0, 68.0)
	fresh.add_theme_font_size_override("font_size", 26)
	fresh.pressed.connect(_choose_restart)
	box.add_child(fresh)


func _choose_continue(resume_at: int) -> void:
	_close_start_panel()
	_start(resume_at)


func _choose_restart() -> void:
	_close_start_panel()
	_clear_save()
	path_totals = {"duty": 0, "devotion": 0, "knowledge": 0}
	_start(0)


func _close_start_panel() -> void:
	if start_panel != null:
		start_panel.visible = false
		start_panel.queue_free()
		start_panel = null


# Where the story stands on this phone, so a closed game does not lose it.
func _write_save() -> void:
	var file := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if file == null:
		return
	file.store_string(JSON.stringify({"index": index, "path": path_totals}))
	file.close()


func _read_save() -> Dictionary:
	if not FileAccess.file_exists(SAVE_PATH):
		return {}
	var file := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if file == null:
		return {}
	var text := file.get_as_text()
	file.close()
	var parsed: Variant = JSON.parse_string(text)
	if parsed is Dictionary:
		return parsed
	return {}


func _clear_save() -> void:
	if FileAccess.file_exists(SAVE_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE_PATH))


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	var pos := Vector2.ZERO
	var tapped := false
	if event is InputEventScreenTouch:
		tapped = event.pressed
		pos = event.position
	elif event is InputEventMouseButton:
		tapped = event.pressed and event.button_index == MOUSE_BUTTON_LEFT
		pos = event.position
	if not tapped:
		return
	# The end card is the way back to the title.
	if at_end:
		get_tree().change_scene_to_file("res://scenes/title.tscn")
		return
	# The top left square is the pause control; a tap anywhere resumes.
	if (pos.x < 96.0 and pos.y < 96.0) or paused:
		_toggle_pause()


func _toggle_pause() -> void:
	paused = not paused
	pause_panel.visible = paused
	get_tree().paused = paused


func _restart() -> void:
	paused = false
	pause_panel.visible = false
	get_tree().paused = false
	_clear_save()
	path_totals = {"duty": 0, "devotion": 0, "knowledge": 0}
	_start(0)


func _start(new_index: int) -> void:
	# Take the player's focus path from chapter 1 before it is dropped.
	if current != null and index == 1:
		var kept: Variant = current.get("focus")
		if kept is Dictionary:
			path_totals = kept
	index = new_index
	if current != null:
		current.queue_free()
		current = null
	var path: String = CHAPTERS[index]["scene"]
	if not ResourceLoader.exists(path):
		push_error("missing chapter scene " + path)
		return
	var packed := load(path) as PackedScene
	if packed == null:
		push_error("chapter scene will not load " + path)
		return
	current = packed.instantiate() as Node3D
	add_child(current)
	if not "--capture" in OS.get_cmdline_user_args():
		_write_save()
	card_time = 0.0
	title_card.text = CHAPTERS[index]["title"]
	title_card.visible = true
	fade.visible = true
	fade.color.a = 0.85


func _chapter_done() -> bool:
	if current == null:
		return false
	# Chapter 0: the last camera beat has played out.
	if index == 0:
		var shot_index: int = current.get("shot_index")
		var shot_timer: float = current.get("shot_timer")
		return shot_index >= 8 and shot_timer >= 3.0
	# Chapter 1: the Gita has ended.
	if index == 1:
		return String(current.get("stage")) == "end"
	# Chapter 2: Bhishma is down.
	if index == 2:
		return bool(current.get("finished"))
	# Chapter 3: the gap is held, or lost.
	if index == 3:
		return bool(current.get("ended"))
	# Chapter 6 walks in through the gap first, so it ends on its own card only.
	if index == 6:
		var now := String(current.get("state"))
		return now == "late" or now == "sealed"
	# Chapters 4, 5, 7 and 8 end on their own state: won or lost either way.
	return String(current.get("state")) != "play"


func _process(delta: float) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	# Title card fades out over the opening of every chapter.
	if card_time < card_holds:
		card_time += delta
		var t: float = clamp(card_time / card_holds, 0.0, 1.0)
		fade.color.a = 0.85 * (1.0 - t)
		title_card.modulate.a = 1.0 - t
		if card_time >= card_holds:
			fade.visible = false
			title_card.visible = false
		return
	if not _chapter_done():
		return
	if index < CHAPTERS.size() - 1:
		_start(index + 1)
	else:
		# Freeze the last chapter, so its own end card does not take the tap
		# that belongs to the closing card with the path on it.
		if current != null:
			current.process_mode = Node.PROCESS_MODE_DISABLED
		_finish_milestone()


func _finish_milestone() -> void:
	# End of the playable slice so far, with the path the player chose.
	index = CHAPTERS.size()
	_clear_save()
	title_card.text = "End of the first nine chapters\nMORE OF THE WAR IS COMING\n\n%s\n\ntap to return to the title" % _path_line()
	at_end = true
	title_card.visible = true
	fade.visible = true
	fade.color.a = 0.8
	card_time = 0.0


func _path_line() -> String:
	# The three answers the player kept giving, shown back at the close.
	if int(path_totals["duty"]) + int(path_totals["devotion"]) + int(path_totals["knowledge"]) == 0:
		return ""
	return "Duty %d    Devotion %d    Knowledge %d" % [
		int(path_totals["duty"]), int(path_totals["devotion"]), int(path_totals["knowledge"]),
	]


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	for i in range(CHAPTERS.size()):
		if i > 0:
			_start(i)
			card_time = card_holds
			fade.visible = false
			title_card.visible = false
		# Let the chapter build its world, then take the frame.
		await get_tree().create_timer(1.6).timeout
		await _save(dir, "story_%02d" % i)
	# Pause card on the last frame, so the control is checked too.
	paused = true
	pause_panel.visible = true
	await get_tree().create_timer(0.3).timeout
	await _save(dir, "story_pause")
	paused = false
	pause_panel.visible = false
	# End card, so the close of the slice is checked too. A three-answer path is
	# set here, because the capture never plays chapter 1 through.
	path_totals = {"duty": 2, "devotion": 1, "knowledge": 0}
	_finish_milestone()
	await get_tree().create_timer(0.3).timeout
	await _save(dir, "story_end")
	get_tree().quit()


func _save(dir: String, name: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var file := "%s/%s.png" % [dir, name]
	img.save_png(file)
	print("CAPTURE saved ", file)
