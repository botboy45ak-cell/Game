extends RefCounted

## Chapter 3 timing gate: the gap in Drona's coil, the riders that come through it,
## and the rule that a shot only counts if it lands while a rider is still in the gap.
##
## The scene owns the drawing; this class owns the rules, so it can be run and
## checked without a viewport (see tools/gap_watch_check.gd).
##
## One rider leaves the gap every `spawn_period` seconds. A rider is in the gap for
## `clear_time` seconds: shoot inside that window and he is stopped, miss it and he
## is through, and the coil has been read wrong once.

const RUN := "run"
const STOPPED := "stopped"
const THROUGH := "through"

var gap_angle_deg := 90.0
var gap_speed_deg := 9.0        # the opening walks around the coil at this speed
var gap_width_deg := 18.0
var spawn_period := 2.4         # seconds between riders
var clear_time := 2.0           # seconds a rider needs to be out of the gap

var time := 0.0
var riders: Array[Dictionary] = []
var stopped := 0
var through := 0
var _next_id := 1
var _to_spawn := 0.0


## Where the opening points right now.
func gap_angle_at(t: float = -1.0) -> float:
	var when := time if t < 0.0 else t
	return fposmod(gap_angle_deg + gap_speed_deg * when, 360.0)


## Advance the clock. `spawning` off lets a scene hold the last wave while it talks.
func tick(delta: float, spawning: bool = true) -> void:
	time += delta
	# Age the riders already on the field first, then add the ones the clock owes,
	# each with the age it has already lived inside this step.
	for r in riders:
		if String(r["state"]) != RUN:
			continue
		r["age"] = float(r["age"]) + delta
		if float(r["age"]) >= clear_time:
			r["state"] = THROUGH
			through += 1
	if spawning:
		_to_spawn -= delta
		while _to_spawn <= 0.0:
			_spawn_rider(-_to_spawn)
			_to_spawn += spawn_period


## A shot aimed at `aim_deg` on the coil. Hits the oldest rider still in the gap,
## if the aim is inside half the gap width of the opening. Returns hit or miss.
func shoot(aim_deg: float, tolerance_deg: float = -1.0) -> String:
	var tol := gap_width_deg * 0.5 if tolerance_deg < 0.0 else tolerance_deg
	var off := absf(fposmod(aim_deg - gap_angle_at() + 180.0, 360.0) - 180.0)
	if off > tol:
		return "miss"
	for r in riders:
		if String(r["state"]) != RUN:
			continue
		r["state"] = STOPPED
		stopped += 1
		return "hit"
	return "miss"


## Riders still inside the gap, oldest first, as the aim angles where they sit.
func live_riders() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for r in riders:
		if String(r["state"]) == RUN:
			out.append(r)
	return out


func reset() -> void:
	time = 0.0
	riders.clear()
	stopped = 0
	through = 0
	_next_id = 1
	_to_spawn = 0.0


func _spawn_rider(age: float = 0.0) -> void:
	riders.append({
		"id": _next_id,
		"age": age,
		"state": RUN,
		# The angle of the opening when this rider came out, so he can be drawn
		# where he actually is and not on the moving opening.
		"angle": gap_angle_at(time - age),
	})
	_next_id += 1
