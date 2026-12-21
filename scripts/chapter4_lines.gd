extends "res://scripts/chapter4_sunset.gd"

## Chapter 4 with its dialogue. Everything the chapter does stays in
## chapter4_sunset.gd; this only adds the lines from the beat sheet as the sun
## goes down, keeps Jayadratha out of reach while the cloud has the sun, and
## keeps the closing card clean of the aim readout.

var _beats: Array = []       # [{at, text, hold}]
var _beat_index := 0
var _beat_clock := 0.0


func _ready() -> void:
	super()
	if "--capture" in OS.get_cmdline_user_args():
		return
	_beats = [
		{"at": 5.0, "text": "Arjuna:  Eight arrows. Twelve men.", "hold": 3.0},
		{"at": 11.0, "text": "Krishna:  Choose the ones who matter.", "hold": 3.0},
		{"at": 20.0, "text": "Krishna:  He shows himself between them. Wait for it.", "hold": 3.5},
		{"at": 38.0, "text": "Arjuna:  The wall is thinner than the man behind it.", "hold": 3.0},
		{"at": 50.0, "text": "Krishna:  The sun is still with you. Not for long.", "hold": 3.0},
	]


## The lines run on their own clock, so the cloud beat can speak over them.
func _process(delta: float) -> void:
	super(delta)
	if state != "play" or _beat_index >= _beats.size():
		return
	_beat_clock += delta
	var beat: Dictionary = _beats[_beat_index]
	if _beat_clock >= float(beat["at"]):
		_say(String(beat["text"]), float(beat["hold"]))
		_beat_index += 1


## While the cloud has the sun he cannot be hit: the arrow is spent on the
## wall or on the ground, just as the beat sheet says.
func _resolve_shot(point: Vector3) -> void:
	var was_exposed: bool = wall.exposed
	if light != null and light.is_dark():
		wall.exposed = false
	super(point)
	if state == "play":
		wall.exposed = was_exposed


# The closing card belongs to the story close, so the aim readout goes with it.
func _end(result: String) -> void:
	super(result)
	if readout != null:
		readout.visible = false


## The capture also shows the win card, so the close of the chapter is checked
## and not only its middle. Same frames as chapter4_sunset.gd, then the card.
func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	light.set_time(0.15)
	await _save(dir, "chapter4_00")
	t = 30.0
	light.set_time(0.45)
	aim_yaw = -6.0
	_apply_aim()
	draw = 0.85
	_refresh_draw_bar()
	await _save(dir, "chapter4_01")
	# Two men down and Jayadratha out in the open.
	wall.hit_test(WALL_SPOT + Vector3(-1.0, 0.9, 0.0))
	wall.hit_test(WALL_SPOT + Vector3(2.9, 0.9, 0.0))
	if wall.jayadratha != null:
		wall.jayadratha.visible = true
		wall.exposed = true
	await get_tree().create_timer(0.5).timeout
	light.set_time(0.62)
	await _save(dir, "chapter4_02")
	light.set_time(0.9)
	light.cover(1.0)
	await _save(dir, "chapter4_03")
	# The win: the man behind the wall goes down, the card reads back.
	hits = 1
	arrows_left = 3
	_end("won")
	await get_tree().create_timer(0.4).timeout
	await _save(dir, "chapter4_04")
	if get_parent() == get_tree().root:
		get_tree().quit()
