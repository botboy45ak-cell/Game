extends "res://scripts/chapter2_bow.gd"

## Chapter 2, hit and miss feel. A clean hit throws a short burst of sparks off
## the armour, a miss kicks up dust where the arrow lands. Everything else comes
## from the scripts below (the bow, the aim, the draw, Bhishma).

const SPARK_LIFE := 0.6
const DUST_LIFE := 0.7


func _resolve_shot(shot_draw: float) -> void:
	var point := _aim_point(shot_draw)
	var on_target := Vector2(point.x - TARGET_POS.x, point.y - TARGET_POS.y).length() <= HIT_RADIUS
	super(shot_draw)
	if on_target:
		_burst(point, Color(1.0, 0.82, 0.42), 14, 2.6, 0.030, SPARK_LIFE, -1.5, true)
	else:
		_burst(point, Color(0.60, 0.50, 0.36), 10, 1.1, 0.050, DUST_LIFE, 2.0, false)


# One short burst of small balls at a point. They fly out, fall a little and
# shrink to nothing. Sparks glow warm (lift is negative, so they drift up);
# dust is dull and drops.
func _burst(at: Vector3, colour: Color, amount: int, speed: float, size: float, life: float, lift: float, glow: bool) -> void:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = colour
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if glow:
		mat.emission_enabled = true
		mat.emission = colour
		mat.emission_energy_multiplier = 2.4
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	for i in range(amount):
		var ball := MeshInstance3D.new()
		var mesh := SphereMesh.new()
		mesh.radius = size * rng.randf_range(0.6, 1.0)
		mesh.height = mesh.radius * 2.0
		mesh.radial_segments = 6
		mesh.rings = 3
		ball.mesh = mesh
		ball.material_override = mat
		add_child(ball)
		ball.global_position = at + Vector3(rng.randf_range(-0.05, 0.05), rng.randf_range(-0.05, 0.05), 0.0)
		var dir := Vector3(rng.randf_range(-0.8, 0.8), rng.randf_range(0.0, 0.9), rng.randf_range(-0.2, 0.7)).normalized()
		var away := at + dir * speed * rng.randf_range(0.5, 1.0) * life + Vector3(0.0, lift * life * life, 0.0)
		var tween := create_tween()
		tween.set_parallel(true)
		tween.tween_property(ball, "global_position", away, life).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tween.tween_property(ball, "scale", Vector3.ZERO, life).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tween.chain().tween_callback(ball.queue_free)
