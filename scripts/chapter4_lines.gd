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
