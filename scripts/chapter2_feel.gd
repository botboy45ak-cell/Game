extends "res://scripts/chapter2_bow.gd"

## Chapter 2, hit and miss feel. A clean hit throws a short burst of sparks off
## the armour, a miss kicks up dust where the arrow lands. Everything else comes
## from the scripts below (the bow, the aim, the draw, Bhishma).

const SPARK_LIFETIME := 0.85
const DUST_LIFETIME := 0.9


func _resolve_shot(shot_draw: float) -> void:
	var point := _aim_point(shot_draw)
	var on_target := Vector2(point.x - TARGET_POS.x, point.y - TARGET_POS.y).length() <= HIT_RADIUS
	super(shot_draw)
	if on_target:
		_burst(point, Color(1.0, 0.82, 0.42), 18, 3.2, 0.020, SPARK_LIFETIME, 0.35)
	else:
		_burst(point, Color(0.62, 0.52, 0.38), 14, 1.4, 0.035, DUST_LIFETIME, 9.8)


# One short burst of small pieces at a point. Sparks glow and fly flat; dust is
# bigger, dull and falls back down.
func _burst(at: Vector3, colour: Color, amount: int, speed: float, size: float, life: float, gravity: float) -> void:
	var parts := CPUParticles3D.new()
	parts.amount = amount
	parts.lifetime = life
	parts.one_shot = true
	parts.explosiveness = 0.95
	parts.direction = Vector3(0.0, 0.4, 1.0)
	parts.spread = 70.0
	parts.initial_velocity_min = speed * 0.4
	parts.initial_velocity_max = speed
	parts.gravity = Vector3(0.0, -gravity, 0.0)
	parts.scale_amount_min = size * 0.6
	parts.scale_amount_max = size
	parts.emitting = true

	var piece := QuadMesh.new()
	piece.size = Vector2.ONE
	var mat := StandardMaterial3D.new()
	mat.albedo_color = colour
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color.a = 0.95
	if gravity < 9.0:
		mat.emission_enabled = true
		mat.emission = colour
		mat.emission_energy_multiplier = 2.2
	piece.material = mat
	parts.mesh = piece

	add_child(parts)
	parts.global_position = at
	parts.emitting = true
	_clear_later(parts, life + 0.4)


func _clear_later(node: Node, wait: float) -> void:
	await get_tree().create_timer(wait).timeout
	if is_instance_valid(node):
		node.queue_free()
