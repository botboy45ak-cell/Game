extends SceneTree

## Headless check of the chapter 6 ring rules (scripts/world/ring.gd).
## Run: godot --headless --path . --script tools/ring_check.gd
## Prints PASS or FAIL with the count, and sets the exit code.

const RingScript := preload("res://scripts/world/ring.gd")

var checks := 0
var fails := 0


func _init() -> void:
	_check_open_ring()
	_check_two_arrows_per_spoke()
	_check_gap_opens_with_cuts()
	_check_cannot_pass_early()
	_check_pass_when_wide()
	_check_heal_puts_a_spoke_back()
	_check_seal_stops_everything()
	_check_late_finds_nobody()
	if fails == 0:
		print("PASS  ring: %d checks" % checks)
		quit(0)
	else:
		print("FAIL  ring: %d of %d checks failed" % [fails, checks])
		quit(1)


func _ok(name: String, cond: bool) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("  FAILED: " + name)


func _check_open_ring() -> void:
	var r := RingScript.new()
	_ok("twelve spokes stand at the start", r.spokes.size() == 12)
	_ok("no gap at the start", is_zero_approx(r.gap()))
	_ok("play at the start", r.state == "play")


func _check_two_arrows_per_spoke() -> void:
	var r := RingScript.new()
	_ok("first arrow only weakens", r.shoot(0) == "hit")
	_ok("second arrow cuts", r.shoot(0) == "cut")
	_ok("a cut spoke takes no more", r.shoot(0) == "miss")


func _check_gap_opens_with_cuts() -> void:
	var r := RingScript.new()
	r.shoot(0)
	r.shoot(0)
	var one: float = r.gap()
	r.shoot(1)
	r.shoot(1)
	_ok("gap grows with each cut spoke", r.gap() > one)
	_ok("one spoke is not enough", one < RingScript.PASS_GAP)


func _check_cannot_pass_early() -> void:
	var r := RingScript.new()
	_ok("cannot pass a closed ring", r.step_through() == "blocked")


func _check_pass_when_wide() -> void:
	var r := RingScript.new()
	var need := int(ceil(RingScript.PASS_GAP / RingScript.GAP_PER_SPOKE))
	for i in range(need):
		r.shoot(i)
		r.shoot(i)
	_ok("gap wide enough after %d spokes" % need, r.can_pass())
	_ok("passing works", r.step_through() == "through")


func _check_heal_puts_a_spoke_back() -> void:
	var r := RingScript.new()
	r.shoot(3)
	var healed: Array = r.tick(RingScript.HEAL_EVERY + 0.1)
	_ok("a half-cut spoke is put back", not healed.is_empty())
	_ok("the healed spoke stands again", String(r.spokes[3]["state"]) == "standing")
	_ok("and it is whole again", int(r.spokes[3]["hp"]) == RingScript.SPOKE_HP)


func _check_seal_stops_everything() -> void:
	var r := RingScript.new()
	r.tick(RingScript.SEAL_AT + 0.1)
	_ok("the ring seals on time", r.state == "sealed")
	_ok("no shot after the seal", r.shoot(0) == "sealed")
	_ok("cannot pass after the seal", r.step_through() == "sealed")


func _check_late_finds_nobody() -> void:
	var r := RingScript.new()
	for i in range(4):
		r.shoot(i)
		r.shoot(i)
	r.step_through()
	_ok("breaking through ends late", r.find() == "late")
