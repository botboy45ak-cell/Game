class_name Hud
extends CanvasLayer

## On-screen health, score, power level, messages, and story text.

var health_bar: ProgressBar
var info_label: Label
var story_label: Label
var message_label: Label
var _message_time := 0.0
var _story_time := 0.0


func _ready() -> void:
	health_bar = ProgressBar.new()
	health_bar.position = Vector2(30, 24)
	health_bar.size = Vector2(320, 26)
	health_bar.show_percentage = false
	add_child(health_bar)

	info_label = _make_label(Vector2(30, 60), 22)
	story_label = _make_label(Vector2(30, 560), 20)
	story_label.size = Vector2(1000, 120)
	story_label.autowrap_mode = TextServer.AUTOWRAP_WORD
	story_label.visible = false

	message_label = _make_label(Vector2(0, 230), 40)
	message_label.size = Vector2(1280, 80)
	message_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	message_label.visible = false


func _make_label(pos: Vector2, font_size: int) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 6)
	add_child(l)
	return l


func _process(delta: float) -> void:
	if _message_time > 0.0:
		_message_time -= delta
		message_label.visible = _message_time > 0.0
	if _story_time > 0.0:
		_story_time -= delta
		story_label.visible = _story_time > 0.0


func set_health(current: int, maximum: int) -> void:
	health_bar.max_value = maximum
	health_bar.value = current


func set_info(score: int, power: int, orbs: int, total: int) -> void:
	info_label.text = "Power %d   Embers %d/%d   Score %d" % [power, orbs, total, score]


func show_message(text: String, seconds: float) -> void:
	message_label.text = text
	message_label.visible = true
	_message_time = seconds


func show_story(text: String, seconds: float) -> void:
	story_label.text = text
	story_label.visible = true
	_story_time = seconds
