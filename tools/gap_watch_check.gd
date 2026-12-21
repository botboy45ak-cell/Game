extends SceneTree

## Headless check for the chapter 3 gap rules.
## Run: godot --headless --path . --script tools/gap_watch_check.gd
##
## Four cases: a clean defence, a defence that starts late, a shot wide of the gap,
## and the opening walking around the coil.

const GapWatch := preload("res://scripts/world/gap_watch.gd")

var fails := 0


func _init() -> void:
	_case_shoot_in_time()
	_case_miss_the_window()
	_case_aim_off_the_gap()
	_case_gap_walks()
	print("RESULT: ", "PASS" if fails == 0 else "FAIL (%d)" % fails)
	quit(0 if fails == 0 else 1)


func _check(name: String, ok: bool, detail: String = "") -> void:
	print(("ok   " if ok else "FAIL ") + name + ("  " + detail if detail != "" else ""))
	if not ok:
		fails += 1


# Shoot each rider the moment he appears: nobody gets through.
func _case_shoot_in_time() -> void:
	var w := GapWatch.new()
	w.spawn_period = 2.4
	w.clear_time = 2.0
	for i in range(4):
		_wait_for_rider(w)
		var r := w.shoot(w.gap_angle_at() + 3.0)
		_check("shot %d lands" % i, r == "hit", r)
		w.tick(2.3)
	_check("clean defence: none through", w.through == 0, "through %d" % w.through)
	_check("clean defence: four stopped", w.stopped == 4, "stopped %d" % w.stopped)


# Step the clock until a rider is out of the gap, like a scene waiting for one.
func _wait_for_rider(w) -> void:
	for i in range(200):
		if not w.live_riders().is_empty():
			return
		w.tick(0.05)


# Same, but the player only shoots after the rider is already out of the gap.
func _case_miss_the_window() -> void:
	var w := GapWatch.new()
	w.tick(0.1)
	w.tick(2.2)  # rider 1 is now through
	_check("late shot sees no live rider", w.live_riders().is_empty(), "live %d" % w.live_riders().size())
	_check("late defence: one through", w.through == 1, "through %d" % w.through)
	_check("late shot misses", w.shoot(w.gap_angle_at()) == "miss")


# A shot 60 degrees away from the opening must not count, live rider or not.
func _case_aim_off_the_gap() -> void:
	var w := GapWatch.new()
	w.tick(0.1)
	var r := w.shoot(w.gap_angle_at() + 60.0)
	_check("wide shot misses", r == "miss", r)
	_check("wide shot stops nobody", w.stopped == 0, "stopped %d" % w.stopped)


# The opening walks around the coil at gap_speed per second and wraps cleanly.
func _case_gap_walks() -> void:
	var w := GapWatch.new()
	w.gap_angle_deg = 90.0
	w.gap_speed_deg = 9.0
	_check("angle starts at 90", is_equal_approx(w.gap_angle_at(0.0), 90.0), str(w.gap_angle_at(0.0)))
	_check("angle after 10 s is 180", is_equal_approx(w.gap_angle_at(10.0), 180.0), str(w.gap_angle_at(10.0)))
	_check("angle wraps inside 0-360", w.gap_angle_at(100.0) >= 0.0 and w.gap_angle_at(100.0) < 360.0, str(w.gap_angle_at(100.0)))
