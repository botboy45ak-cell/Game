extends RefCounted

## Small hit bursts shared by the chapters: warm sparks when a man is struck,
## dull dust where an arrow lands on the ground. Each piece is a tiny ball moved
## by a tween and shrunk to nothing, so it is cheap and always reads at distance.

const SPARK_LIFE := 0.6
const DUST_LIFE := 0.7


## `size` and `life` are scaled up for far hits, so a spark still reads at 20 m.
static func spark(parent: Node3D, at: Vector3, amount: int = 14, speed: float = 2.6, size: float = 0.030, life: float = SPARK_LIFE) -> void:
	_burst(parent, at, Color(1.0, 0.82, 0.42), amount, speed, size, life, -1.5, true)


static func dust(parent: Node3D, at: Vector3, amount: int = 10, speed: float = 1.1, size: float = 0.050, life: float = DUST_LIFE) -> void:
	_burst(parent, at, Color(0.60, 0.50, 0.36), amount, speed, size, life, 2.0, false)


static func _burst(parent: Node3D, at: Vector3, colour: Color, amount: int, speed: float, size: float, life: float, lift: float, glow: bool) -> void:
	if parent == null or not parent.is_inside_tree():
		return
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
		parent.add_child(ball)
		ball.global_position = at + Vector3(rng.randf_range(-0.06, 0.06), rng.randf_range(-0.06, 0.06), 0.0)
		var dir := Vector3(rng.randf_range(-0.8, 0.8), rng.randf_range(0.0, 0.9), rng.randf_range(-0.2, 0.7)).normalized()
		var away := at + dir * speed * rng.randf_range(0.5, 1.0) * life + Vector3(0.0, lift * life * life, 0.0)
		var tween := parent.create_tween()
		tween.set_parallel(true)
		tween.tween_property(ball, "global_position", away, life).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tween.tween_property(ball, "scale", Vector3.ZERO, life).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tween.chain().tween_callback(ball.queue_free)
