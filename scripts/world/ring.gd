extends RefCounted

## Chapter 6 rule: the ring of warriors around Abhimanyu, and the few seconds in
## which a way through it can be cut.
##
## The scene owns the drawing; this class owns the rules, so the whole ring can be
## run and checked without a viewport (see tools/ring_check.gd).
##
## Twelve spokes stand in a ring of `SPOKES` men round the middle of the field.
## A spoke takes two arrows to cut. The gap in the ring is the arc left open by
## the spokes already down, and the ring can be stepped through once the gap is
## as wide as `PASS_GAP`. The ring seals at `SEAL_AT`: after that, no arrow cuts
## anything and the chapter can only end one way.
## Every `HEAL_EVERY` seconds one half-cut spoke is put back up, so the player
## cannot simply plink one spoke at a time and wait.

const STANDING := "standing"
const CUT := "cut"

const SPOKES := 12
const SPOKE_HP := 2
const SEAL_AT := 40.0
const HEAL_EVERY := 9.0
const PASS_GAP := 2.4            # radians of clear arc to step through
const GAP_PER_SPOKE := 0.62      # radians opened by one cut spoke

var time := 0.0
var spokes: Array[Dictionary] = []
var state := "play"              # play, through, sealed, late
var lost_reason := ""

var _next_heal := HEAL_EVERY


func _init() -> void:
	reset()


func reset() -> void:
	time = 0.0
	state = "play"
	lost_reason = ""
	_next_heal = HEAL_EVERY
	spokes.clear()
	for i in range(SPOKES):
		spokes.append({"id": i, "hp": SPOKE_HP, "state": STANDING})


## Advance the clock. Returns the ids of the spokes put back up in this step, so
## the scene can show the ring closing a little.
func tick(delta: float) -> Array[int]:
	var healed: Array[int] = []
	if state != "play":
		return healed
	time += delta
	if time >= _next_heal and time < SEAL_AT:
		_next_heal += HEAL_EVERY
		var back := _half_cut_spoke()
		if back >= 0:
			spokes[back]["hp"] = SPOKE_HP
			spokes[back]["state"] = STANDING
			healed.append(back)
	if time >= SEAL_AT:
		seal()
	return healed


## One arrow into a spoke. Returns "cut" when that arrow opens the spoke,
## "hit" when the spoke is only weakened, "sealed" when the ring has closed.
func shoot(id: int) -> String:
	if state != "play":
		return "sealed"
	if id < 0 or id >= spokes.size():
		return "miss"
	var s: Dictionary = spokes[id]
	if String(s["state"]) == CUT:
		return "miss"
	s["hp"] = int(s["hp"]) - 1
	if int(s["hp"]) <= 0:
		s["state"] = CUT
		return "cut"
	return "hit"


## Clear arc in the ring right now, in radians.
func gap() -> float:
	var down := 0
	for s in spokes:
		if String(s["state"]) == CUT:
			down += 1
	return minf(GAP_PER_SPOKE * float(down), TAU)


func can_pass() -> bool:
	return state == "play" and gap() >= PASS_GAP


## The player steps through the gap. Only possible while it is wide enough.
func step_through() -> String:
	if state != "play":
		return state
	if not can_pass():
		return "blocked"
	state = "through"
	return state


## The ring closes. Whatever the gap was, it is gone.
func seal() -> void:
	if state != "play":
		return
	state = "sealed"
	lost_reason = "the ring closed"


## Broke through, but the middle of the ring is already empty.
func find() -> String:
	if state == "through":
		state = "late"
		lost_reason = "too late"
	return state


func _half_cut_spoke() -> int:
	for i in range(spokes.size()):
		var s: Dictionary = spokes[i]
		if String(s["state"]) == STANDING and int(s["hp"]) < SPOKE_HP:
			return i
	return -1
