extends "res://scripts/kurukshetra.gd"

## Chapter 1: "The Song of Duty".
## A playable conversation between Krishna and Arjuna over the finished field.
## Three exchanges, three answers each. Every answer moves one focus stat:
## duty, devotion or knowledge. A tap moves the talk on unless the answers are up.
## The camera cuts to whoever is speaking and opens out for the answers.
## Run with `-- --capture` to save review frames into res://captures.

const EXCHANGES := [
	{
		"krishna": "You grieve for those who do not need your grief.",
		"arjuna": "How can I kill my own blood?",
		"choices": [
			{"text": "It is my duty. The field is my work.", "focus": "duty"},
			{"text": "I cannot let go of them.", "focus": "devotion"},
			{"text": "Then tell me what I am.", "focus": "knowledge"},
		],
		"answers": {
			"duty": "The act is yours. The fruit is not.",
			"devotion": "Love them with a still heart, and do not bargain with fate.",
			"knowledge": "You are not the body that falls. Look closer at who you are.",
		},
	},
	{
		"krishna": "Do your work, and do it well.",
		"arjuna": "What if I fail?",
		"choices": [
			{"text": "Then I will stand and try again.", "focus": "duty"},
			{"text": "Then I will trust the path you show me.", "focus": "devotion"},
			{"text": "Then failure is only a result, not a verdict.", "focus": "knowledge"},
		],
		"answers": {
			"duty": "That is the warrior's way. Stand, and aim again.",
			"devotion": "Then nothing you do is wasted.",
			"knowledge": "You have begun to see. The result was never yours.",
		},
	},
	{
		"krishna": "The field will not wait for you.",
		"arjuna": "Then what do I do now?",
		"choices": [
			{"text": "I will stand on the side of what is right.", "focus": "duty"},
			{"text": "I will fight, and I will not hate them.", "focus": "devotion"},
			{"text": "I will fight, and I will see clearly.", "focus": "knowledge"},
		],
		"answers": {
			"duty": "Then stand for what is right. I will drive.",
			"devotion": "Then fight without hate. That is the harder war.",
			"knowledge": "Then see them clearly, and still raise the bow.",
		},
	},
]

const SHOT_TWO := [Vector3(7.6, 1.75, 9.6), Vector3(0.5, 1.45, 9.2)]
const SHOT_KRISHNA := [Vector3(3.4, 1.88, 4.6), Vector3(0.3, 1.52, 8.35)]
const SHOT_ARJUNA := [Vector3(0.5, 1.7, 13.9), Vector3(1.45, 1.5, 10.4)]

var focus := {"duty": 0, "devotion": 0, "knowledge": 0}
var focus_labels := {}
var exchange_index := 0
var stage := "krishna"  # krishna -> arjuna -> choice -> answer
var stage_timer := 0.0
const STAGE_TIME := 3.5

var subtitle: Label
var choice_box: VBoxContainer
var continue_hint: Label


func _ready() -> void:
	_build_sky_and_light()
	Terrain.build(self)
	Armies.build(self, Vector3(-30.0, 0, ARMY_Z), Color(0.18, 0.28, 0.52), Color(0.80, 0.64, 0.30), 12, 6, 1.6, 1.0)
	Armies.build(self, Vector3(12.0, 0, ARMY_Z), Color(0.48, 0.15, 0.13), Color(0.82, 0.78, 0.70), 12, 6, 1.6, -1.0)
	_build_banners()
	Chariot.build(self, Vector3(0, 0, 8.0), 8.0)
	_build_arjuna()
	_build_krishna()
	_build_camera()
	_build_ui()
	_show_exchange(0)
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()


func _build_krishna() -> void:
	# Krishna on the car at the reins, beside Arjuna, clear of the parasol pole.
	Characters.stand(self, KRISHNA, 1.86, Vector3(0.0, 0.84, 8.35), 188.0)


func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 42.0
	cam.near = 0.1
	cam.far = 800.0
	add_child(cam)
	cam.current = true
	_set_shot(SHOT_TWO)


func _set_shot(shot: Array) -> void:
	# Hard cut between the two-shot and a close on whoever is speaking.
	cam.position = shot[0]
	cam.look_at(shot[1])


func _build_ui() -> void:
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
	subtitle.offset_left = 80.0
	subtitle.offset_right = -80.0
	subtitle.offset_top = -150.0
	subtitle.offset_bottom = -70.0
	layer.add_child(subtitle)

	choice_box = VBoxContainer.new()
	choice_box.anchor_left = 0.5
	choice_box.anchor_right = 0.5
	choice_box.anchor_top = 1.0
	choice_box.anchor_bottom = 1.0
	choice_box.offset_left = -420.0
	choice_box.offset_right = 420.0
	choice_box.offset_top = -300.0
	choice_box.offset_bottom = -170.0
	choice_box.add_theme_constant_override("separation", 12)
	layer.add_child(choice_box)

	continue_hint = Label.new()
	continue_hint.text = "tap to continue"
	continue_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	continue_hint.add_theme_font_size_override("font_size", 20)
	continue_hint.add_theme_color_override("font_color", Color(0.9, 0.82, 0.68, 0.85))
	continue_hint.anchor_left = 1.0
	continue_hint.anchor_right = 1.0
	continue_hint.anchor_top = 0.0
	continue_hint.anchor_bottom = 0.0
	continue_hint.offset_left = -300.0
	continue_hint.offset_right = -40.0
	continue_hint.offset_top = 30.0
	continue_hint.offset_bottom = 60.0
	layer.add_child(continue_hint)

	# Focus stats, top left.
	var bar := HBoxContainer.new()
	bar.anchor_left = 0.0
	bar.anchor_top = 0.0
	bar.offset_left = 40.0
	bar.offset_top = 26.0
	bar.add_theme_constant_override("separation", 22)
	layer.add_child(bar)
	for key in ["duty", "devotion", "knowledge"]:
		var chip := Label.new()
		chip.add_theme_font_size_override("font_size", 22)
		chip.add_theme_color_override("font_color", Color(0.95, 0.90, 0.80))
		chip.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
		chip.add_theme_constant_override("outline_size", 6)
		bar.add_child(chip)
		focus_labels[key] = chip
	_refresh_focus()


func _refresh_focus() -> void:
	for key in focus_labels:
		var chip: Label = focus_labels[key]
		chip.text = "%s  %d" % [String(key).capitalize(), focus[key]]


func _show_exchange(index: int) -> void:
	exchange_index = index
	stage = "krishna"
	stage_timer = 0.0
	_clear_choices()
	_set_shot(SHOT_KRISHNA)
	subtitle.text = "Krishna:  " + EXCHANGES[index]["krishna"]
	continue_hint.visible = true


func _clear_choices() -> void:
	for child in choice_box.get_children():
		choice_box.remove_child(child)
		child.queue_free()


func _show_choices() -> void:
	stage = "choice"
	_set_shot(SHOT_TWO)
	continue_hint.visible = false
	_clear_choices()
	var choices: Array = EXCHANGES[exchange_index]["choices"]
	for i in range(choices.size()):
		var button := Button.new()
		button.text = choices[i]["text"]
		button.custom_minimum_size = Vector2(840.0, 0.0)
		button.add_theme_font_size_override("font_size", 26)
		button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		button.pressed.connect(_choose.bind(i))
		choice_box.add_child(button)


func _choose(index: int) -> void:
	if stage != "choice":
		return
	var choice: Dictionary = EXCHANGES[exchange_index]["choices"][index]
	var key: String = choice["focus"]
	focus[key] += 1
	_refresh_focus()
	_clear_choices()
	stage = "answer"
	stage_timer = 0.0
	_set_shot(SHOT_KRISHNA)
	subtitle.text = "Krishna:  " + EXCHANGES[exchange_index]["answers"][key]
	continue_hint.visible = true


func _advance() -> void:
	if stage == "krishna":
		stage = "arjuna"
		stage_timer = 0.0
		_set_shot(SHOT_ARJUNA)
		subtitle.text = "Arjuna:  " + EXCHANGES[exchange_index]["arjuna"]
	elif stage == "arjuna":
		_show_choices()
	elif stage == "answer":
		if exchange_index < EXCHANGES.size() - 1:
			_show_exchange(exchange_index + 1)
		else:
			stage = "end"
			subtitle.text = "Krishna:  Then take up the bow, Arjuna."
			continue_hint.text = "chapter 2"


func _process(delta: float) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if stage == "choice" or stage == "end":
		return
	stage_timer += delta
	if stage_timer >= STAGE_TIME:
		_advance()


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	var tapped := false
	if event is InputEventScreenTouch:
		tapped = event.pressed
	elif event is InputEventMouseButton:
		tapped = event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if not tapped:
		return
	# A tap moves the talk on, unless the three answers are up.
	if stage != "choice":
		_advance()


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	# 1. Krishna's opening line, on his close-up.
	await get_tree().create_timer(0.5).timeout
	await _save(dir, "chapter1_00")
	# 2. The first choice card, on the two-shot.
	stage = "arjuna"
	_advance()
	await get_tree().create_timer(0.4).timeout
	await _save(dir, "chapter1_01")
	# 3. After picking duty, the answer and the focus chip changes.
	_choose(0)
	await get_tree().create_timer(0.4).timeout
	await _save(dir, "chapter1_02")
	# 4. Second exchange, choice card again, so the loop is checked twice.
	_show_exchange(1)
	stage = "arjuna"
	_advance()
	await get_tree().create_timer(0.4).timeout
	await _save(dir, "chapter1_03")
	# 5. Arjuna's close-up, the line that answers Krishna.
	_clear_choices()
	stage = "krishna"
	_advance()
	await get_tree().create_timer(0.3).timeout
	await _save(dir, "chapter1_04")
	get_tree().quit()


func _save(dir: String, name: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var file := "%s/%s.png" % [dir, name]
	img.save_png(file)
	print("CAPTURE saved ", file)
