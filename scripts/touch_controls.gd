class_name TouchControls
extends CanvasLayer

## On-screen controls for phones: a left-side joystick plus ATTACK and JUMP buttons.
## Keyboard and gamepad still work; these simply press the same input actions.

class Stick extends Control:
	signal stick_changed(v: Vector2)
	var vector := Vector2.ZERO
	var _active := false
	var _radius := 100.0

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventMouseButton:
			var mb := event as InputEventMouseButton
			if mb.button_index == MOUSE_BUTTON_LEFT:
				if mb.pressed:
					_active = true
					_set_from(mb.position)
				else:
					_active = false
					vector = Vector2.ZERO
					stick_changed.emit(vector)
					queue_redraw()
			accept_event()
		elif event is InputEventMouseMotion and _active:
			_set_from((event as InputEventMouseMotion).position)
			accept_event()

	func _set_from(p: Vector2) -> void:
		var center := size * 0.5
		var v := (p - center) / _radius
		if v.length() > 1.0:
			v = v.normalized()
		vector = v
		stick_changed.emit(vector)
		queue_redraw()

	func _draw() -> void:
		var c := size * 0.5
		draw_circle(c, _radius, Color(1, 1, 1, 0.15))
		draw_circle(c + vector * _radius, 42.0, Color(1, 1, 1, 0.45))


var stick: Stick
var attack_btn: Button
var jump_btn: Button


func _ready() -> void:
	stick = Stick.new()
	stick.size = Vector2(240, 240)
	add_child(stick)
	stick.stick_changed.connect(_on_stick)

	attack_btn = _make_button("ATTACK", Vector2(180, 120))
	attack_btn.button_down.connect(func() -> void: Input.action_press("attack"))
	attack_btn.button_up.connect(func() -> void: Input.action_release("attack"))

	jump_btn = _make_button("JUMP", Vector2(150, 100))
	jump_btn.button_down.connect(func() -> void: Input.action_press("jump"))
	jump_btn.button_up.connect(func() -> void: Input.action_release("jump"))

	_layout()
	get_viewport().size_changed.connect(_layout)


func _make_button(text: String, sz: Vector2) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = sz
	b.size = sz
	b.add_theme_font_size_override("font_size", 26)
	add_child(b)
	return b


func _layout() -> void:
	var vs := get_viewport().get_visible_rect().size
	stick.position = Vector2(40, vs.y - 280)
	attack_btn.position = Vector2(vs.x - 220, vs.y - 170)
	jump_btn.position = Vector2(vs.x - 400, vs.y - 130)


func _on_stick(v: Vector2) -> void:
	_set_action("move_left", -v.x)
	_set_action("move_right", v.x)
	_set_action("move_forward", -v.y)
	_set_action("move_back", v.y)


func _set_action(action: String, strength: float) -> void:
	if strength > 0.1:
		Input.action_press(action, strength)
	else:
		Input.action_release(action)
