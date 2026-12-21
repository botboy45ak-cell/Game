extends "res://scripts/chapter3_spiral.gd"

## Chapter 3 with a body: Arjuna turns with your aim and leans into the draw,
## and he kicks back a little when the string is let go. Drona speaks a line as
## the opening starts and again when you hold it, and a thin bar shows the draw.
## The rigged clips in arjuna_v9 are not used: their poses break the arms and the
## armour, so he keeps the built in pose overlay until the clips are fixed.
## Everything else in the chapter comes from chapter3_spiral.gd.

var _hero_ref: Node3D
var _hero_home := Vector3.ZERO
var _line: Label
var _draw_bar: ColorRect
var _draw_bar_bg: ColorRect


const DRONA := "res://assets/characters/drona_v1.glb"


func _ready() -> void:
	super()
	_build_line()
	_build_draw_bar()
	_build_drona()
	_say("Drona:  The opening walks around the coil. Hold it.", 5.0)


# Drona stands at the centre of the coil, facing Arjuna. His opening line is the HUD line.
func _build_drona() -> void:
	var teacher := Characters.stand(self, DRONA, 1.86, CENTER, 0.0)
	if teacher == null:
		push_error("Drona model missing: " + DRONA)


func _build_arjuna() -> void:
	_hero_ref = Characters.stand(self, HERO, 1.82, PLAYER_SPOT, 180.0)
	if _hero_ref == null:
		push_error("Arjuna model missing: " + HERO)
		return
	_hero_home = _hero_ref.position


func _process(delta: float) -> void:
	super(delta)
	_pose_hero()
	_refresh_draw_bar()


# A thin bar under the view: it fills as the string comes back, so a full draw is clear.
func _build_draw_bar() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 6
	add_child(layer)
	_draw_bar_bg = ColorRect.new()
	_draw_bar_bg.color = Color(0.08, 0.06, 0.05, 0.55)
	_draw_bar_bg.anchor_left = 0.5
	_draw_bar_bg.anchor_right = 0.5
	_draw_bar_bg.anchor_top = 1.0
	_draw_bar_bg.anchor_bottom = 1.0
	_draw_bar_bg.offset_left = -150.0
	_draw_bar_bg.offset_right = 150.0
	_draw_bar_bg.offset_top = -58.0
	_draw_bar_bg.offset_bottom = -46.0
	_draw_bar_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_draw_bar_bg)
	_draw_bar = ColorRect.new()
	_draw_bar.color = Color(0.95, 0.78, 0.35)
	_draw_bar.anchor_left = 0.5
	_draw_bar.anchor_right = 0.5
	_draw_bar.anchor_top = 1.0
	_draw_bar.anchor_bottom = 1.0
	_draw_bar.offset_left = -150.0
	_draw_bar.offset_right = -150.0
	_draw_bar.offset_top = -58.0
	_draw_bar.offset_bottom = -46.0
	_draw_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_draw_bar)


func _refresh_draw_bar() -> void:
	if _draw_bar == null:
		return
	_draw_bar.offset_right = -150.0 + 300.0 * draw
	_draw_bar.color = Color(0.95, 0.78, 0.35).lerp(Color(1.0, 0.95, 0.85), draw)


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


# Same capture frames as the base chapter, but the chapter only closes the game
# when it runs on its own. Inside the story runner it leaves the tree alone, so
# the capture walk can go on to chapter 4.
func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	var gap := Armies.spiral_gap_point(CENTER, OUTER_RADIUS, GAP_ANGLE)
	var over := PLAYER_SPOT + Vector3(0.9, 2.7, 5.2)
	var over_look := Vector3(0.0, 1.3, -28.0)
	_advance(1.1)
	_loose(watch.gap_angle_at())
	await _shot(dir, "chapter3_00", over, over_look, 0.08)
	await _shot(dir, "chapter3_01", gap + Vector3(9.0, 3.5, 9.0), gap + Vector3(0, 1.0, 2.0), 0.45)
	_advance(1.4)
	await _shot(dir, "chapter3_02", Vector3(16.0, 2.2, -18.0), gap, 0.1)
	_advance(3.0)
	await _shot(dir, "chapter3_03", over, over_look, 0.1)
	await _shot(dir, "chapter3_04", Vector3(0.0, 52.0, -12.0), CENTER, 0.1)
	print("riders: spawned %d, through %d, stopped %d" % [watch.riders.size(), watch.through, watch.stopped])
	if get_parent() == get_tree().root:
		get_tree().quit()
