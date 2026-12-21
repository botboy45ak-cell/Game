extends SceneTree

## Headless check for Armies.spiral: places the coil, then measures it.
## Run: godot --headless --path . --script tools/spiral_check.gd
## Checks: every soldier sits on the coil, the gap is empty, and no two soldiers
## stand inside 0.5 m of each other.

const Armies := preload("res://scripts/world/armies.gd")

func _init() -> void:
	var root3d := Node3D.new()
	get_root().add_child(root3d)
	var center := Vector3(0, 0, -20)
	var placed := Armies.build_spiral(root3d, center, Color(0.35, 0.38, 0.62), Color(0.7, 0.72, 0.75))
	print("placed: ", placed)

	var positions: Array[Vector3] = []
	for child in root3d.get_children():
		positions.append((child as Node3D).position)
	print("nodes: ", positions.size())

	var bad_radius := 0
	var in_gap := 0
	var min_dist := 99.0
	for i in range(positions.size()):
		var p := positions[i]
		var d := p - center
		d.y = 0.0
		# radius_start 6 to radius_end 30, plus 0.12 m jitter and some slack
		if d.length() < 5.5 or d.length() > 30.5:
			bad_radius += 1
		var deg := fposmod(rad_to_deg(atan2(d.z, d.x)), 360.0)
		if absf(fposmod(deg + 180.0, 360.0) - 180.0) < 8.0:
			in_gap += 1
		for j in range(i + 1, positions.size()):
			var other := positions[j] - p
			other.y = 0.0
			min_dist = minf(min_dist, other.length())
	print("outside the coil: ", bad_radius)
	print("inside the gap: ", in_gap)
	print("closest pair: ", snappedf(min_dist, 0.01))

	var gap_point := Armies.spiral_gap_point(center, 30.0, 0.0)
	print("gap point at outer edge: ", gap_point)

	var ok := bad_radius == 0 and in_gap == 0 and min_dist > 0.5 and placed > 40
	print("RESULT: ", "PASS" if ok else "FAIL")
	quit(0 if ok else 1)
