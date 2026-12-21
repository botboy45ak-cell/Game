extends SceneTree

## Headless check for the chapter 5 duel rules.
## Run: godot --headless --path . --script tools/volley_check.gd
##
## Five cases: a perfect defence that wins in the opening, a defence that never
## shoots, a shot taken too early, the three wound loss, and missing the opening.

const Volley := preload("res://scripts/world/volley.gd")

var fails := 0


func _init() -> void:
	_case_perfect_defence()
	_case_never_shoots()
	_case_too_early()
	_case_three_wounds()
	_case_miss_the_opening()
	print("RESULT: ", "PASS" if fails == 0 else "FAIL (%d)" % fails)
	quit(0 if fails == 0 else 1)


func _check(name: String, ok: bool, detail: String = "") -> void:
	print(("ok   " if ok else "FAIL ") + name + ("  " + detail if detail != "" else ""))
	if not ok:
		fails += 1


func _case_perfect_defence() -> void:
	var v := Volley.new()
	var broke := 0
	while v.time < 60.5 and v.state == "play":
		v.tick(0.05)
		var t := v.target()
		if not t.is_empty():
			if v.shoot(int(t["id"])) == "broken":
				broke += 1
	_check("perfect defence: no wounds", v.wounds == 0, "wounds %d" % v.wounds)
	_check("perfect defence: arrows were broken", broke > 10, "broken %d" % broke)
	_check("opening is open at 60.5 s", v.opening_open, "time %.2f" % v.time)
	_check("shot at Karna in the opening wins", v.shoot_karna() == "won", v.state)
	v.tick(0.05)
	_check("win sticks", v.state == "won", v.state)


func _case_never_shoots() -> void:
	var v := Volley.new()
	for i in range(400):
		v.tick(0.05)
		if v.state != "play":
			break
	_check("never shoots: lost on wounds", v.state == "lost" and v.wounds == 3, "%s wounds %d" % [v.state, v.wounds])


func _case_too_early() -> void:
	var v := Volley.new()
	# Run to just after the first arrow leaves (4 s) and try to break it at once.
	while v.time < 4.3:
		v.tick(0.05)
	var a := v.in_air()
	_check("first arrow is in the air", a.size() == 1, "in air %d" % a.size())
	if a.size() == 1:
		var r := v.shoot(int(a[0]["id"]))
		_check("shot too early misses", r == "miss", r)
		_check("arrow still flying", String(a[0]["state"]) == Volley.AIR, String(a[0]["state"]))


func _case_three_wounds() -> void:
	var v := Volley.new()
	for i in range(900):
		v.tick(0.05)
		if v.state != "play":
			break
	_check("three wounds end the chapter", v.state == "lost" and v.wounds == 3, "%s wounds %d at %.2f s" % [v.state, v.wounds, v.time])


func _case_miss_the_opening() -> void:
	var v := Volley.new()
	# Defend every arrow, then let the opening pass without taking the shot.
	while v.time < 60.5 and v.state == "play":
		v.tick(0.05)
		var t := v.target()
		if not t.is_empty():
			v.shoot(int(t["id"]))
	_check("opening is open", v.opening_open, "time %.2f" % v.time)
	for i in range(100):
		v.tick(0.05)
	_check("opening closes and the chance is lost", v.state == "lost", v.state)
	_check("a late shot at Karna cannot win", v.shoot_karna() == "miss", v.state)
