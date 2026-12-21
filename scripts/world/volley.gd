extends RefCounted

## Chapter 5 timing gate: Karna's arrows, the window where one can be shot down,
## the wounds Arjuna can take, and the opening when Karna's string snaps.
##
## The scene owns the drawing; this class owns the rules, so the whole duel can be
## run and checked without a viewport (see tools/volley_check.gd).
##
## An arrow flies for `FLIGHT` seconds. It can only be broken in the last `WINDOW`
## seconds, while it is close enough to read. One that reaches Arjuna takes a
## wound; three wounds and the chapter is lost. At `OPENING_AT` Karna's string
## snaps and he stands still for `OPENING_FOR`: one clean shot in that time wins.

const AIR := "air"
const BROKEN := "broken"
const REACHED := "reached"

const WOUNDS := 3
const FLIGHT := 1.1
const WINDOW := 0.6

const OPENING_AT := 60.0
const OPENING_FOR := 4.0
const LAST_VOLLEY := 64.0

var time := 0.0
var arrows: Array[Dictionary] = []
var broken := 0
var wounds := 0
var state := "play"       # play, won, lost
var opening_open := false

var _next_id := 1
var _schedule: Array[float] = []
var _next_in_schedule := 0


func _init() -> void:
	reset()


## Advance the clock by `delta`. Returns the ids of the arrows that reached
## Arjuna in this step, so the scene can shake once for each one.
func tick(delta: float) -> Array[int]:
	var landed: Array[int] = []
	time += delta
	_spawn_due()
	for a in arrows:
		if String(a["state"]) != AIR:
			continue
		if time - float(a["born"]) >= FLIGHT:
			a["state"] = REACHED
			wounds += 1
			landed.append(int(a["id"]))
	if wounds >= WOUNDS and state == "play":
		state = "lost"
	opening_open = state == "play" and time >= OPENING_AT and time < OPENING_AT + OPENING_FOR
	# Miss the opening and Karna shoots once more, then the chance is gone.
	if state == "play" and time >= LAST_VOLLEY:
		state = "lost"
	return landed


## An arrow can be shot only inside its window.
func can_break(a: Dictionary) -> bool:
	if String(a["state"]) != AIR:
		return false
	var age := time - float(a["born"])
	return age >= FLIGHT - WINDOW and age < FLIGHT


## The arrow nearest to Arjuna that is inside its window, or an empty dict.
func target() -> Dictionary:
	var best: Dictionary = {}
	var best_age := -1.0
	for a in arrows:
		if not can_break(a):
			continue
		var age := time - float(a["born"])
		if age > best_age:
			best_age = age
			best = a
	return best


## A shot at an arrow. `id` is the arrow the aim landed on, or -1 for nothing.
func shoot(id: int) -> String:
	for a in arrows:
		if int(a["id"]) != id:
			continue
		if can_break(a):
			a["state"] = BROKEN
			broken += 1
			return "broken"
		return "miss"
	return "miss"


## The shot at Karna himself. Only the opening counts.
func shoot_karna() -> String:
	if state != "play" or not opening_open:
		return "miss"
	state = "won"
	return "won"


func in_air() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for a in arrows:
		if String(a["state"]) == AIR:
			out.append(a)
	return out


func reset() -> void:
	time = 0.0
	arrows.clear()
	broken = 0
	wounds = 0
	state = "play"
	opening_open = false
	_next_id = 1
	_next_in_schedule = 0
	_schedule = _build_schedule()


# One arrow every 3.2 s at first, two at once from 20 s, three from 45 s, then
# nothing at all while Karna's string is snapped. The gaps are wide at the start
# so a player meeting the mechanic has time to read the first arrows.
func _build_schedule() -> Array[float]:
	var out: Array[float] = []
	var t := 4.0
	while t < OPENING_AT:
		if t < 20.0:
			out.append(t)
			t += 3.2
		elif t < 45.0:
			out.append(t)
			out.append(t + 0.3)
			t += 2.8
		else:
			out.append(t)
			out.append(t + 0.3)
			out.append(t + 0.6)
			t += 2.8
	return out


func _spawn_due() -> void:
	while _next_in_schedule < _schedule.size() and _schedule[_next_in_schedule] <= time:
		arrows.append({"id": _next_id, "born": _schedule[_next_in_schedule], "state": AIR})
		_next_id += 1
		_next_in_schedule += 1
