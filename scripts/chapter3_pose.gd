extends "res://scripts/chapter3_spiral.gd"

## Chapter 3 with a body: Arjuna turns with your aim and leans into the draw,
## and he kicks back a little when the string is let go. Drona speaks a line as
## the opening starts and again when you hold it. Everything else in the chapter
## comes from chapter3_spiral.gd. The scene uses this script.

var _hero_ref: Node3D
var _hero_home := Vector3.ZERO
var _line: Label


func _ready() -> void:
	super()
	_build_line()
	_say("Drona:  The opening walks around the coil. Hold it.", 5.0)


func _build_arjuna() -> void:
	_hero_ref = Characters.stand(self, HERO, 1.82, PLAYER_SPOT, 180.0)
	if _hero_ref == null:
		push_error("Arjuna model missing: " + HERO)
		return
	_hero_home = _hero_ref.position


func _process(delta: float) -> void:
	super(delta)
	_pose_hero()


# Drona talks over the field, the way the older chapters do.
func _build_line() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 5
	add_child(layer)
	_line = Label.new()
	_line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_line.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_line.add_theme_font_size_override("font_size", 32)
	_line.add_theme_color_override("font_color", Color(0.97, 0.94, 0.88))
	_line.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	_line.add_theme_constant_override("outline_size", 8)
	_line.anchor_left = 0.0
	_line.anchor_right = 1.0
	_line.anchor_top = 1.0
	_line.anchor_bottom = 1.0
	_line.offset_left = 70.0
	_line.offset_right = -70.0
	_line.offset_top = -160.0
	_line.offset_bottom = -80.0
	_line.modulate.a = 0.0
	layer.add_child(_line)


func _say(text: String, hold: float) -> void:
	if _line == null:
		return
	_line.text = text
	var tw := create_tween()
	tw.tween_property(_line, "modulate:a", 1.0, 0.35)
	tw.tween_interval(hold)
	tw.tween_property(_line, "modulate:a", 0.0, 0.6)


# The closing card keeps Drona's word for it.
func _end(text: String) -> void:
	if text == "The gap holds.":
		super("Drona:  You held it. The coil turns to you.")
	else:
		super(text)


# He turns with the aim and leans back into the draw, so the shot reads on the body.
func _pose_hero() -> void:
	if _hero_ref == null:
		return
	_hero_ref.rotation_degrees = Vector3(2.5 * draw, 180.0 + aim_yaw * 0.35, 0.0)


# A short kick back when the arrow leaves, then he settles on his feet.
func _release() -> void:
	var was_drawn := draw >= 0.2
	super()
	if not was_drawn or _hero_ref == null:
		return
	var tw := create_tween()
	tw.tween_property(_hero_ref, "position", _hero_home + Vector3(0.0, 0.0, 0.07), 0.06)
	tw.tween_property(_hero_ref, "position", _hero_home, 0.22)
