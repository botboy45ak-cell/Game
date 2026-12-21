extends "res://scripts/chapter3_spiral.gd"

## Chapter 3 with a body: Arjuna turns with your aim and leans into the draw,
## and he kicks back a little when the string is let go. Everything else in the
## chapter comes from chapter3_spiral.gd. The scene uses this script.

var _hero_ref: Node3D
var _hero_home := Vector3.ZERO


func _build_arjuna() -> void:
	_hero_ref = Characters.stand(self, HERO, 1.82, PLAYER_SPOT, 180.0)
	if _hero_ref == null:
		push_error("Arjuna model missing: " + HERO)
		return
	_hero_home = _hero_ref.position


func _process(delta: float) -> void:
	super(delta)
	_pose_hero()


# He turns with the aim and leans back into the draw, so the shot reads on the body.
func _pose_hero() -> void:
	if _hero_ref == null:
		return
	_hero_ref.rotation_degrees = Vector3(2.5 * draw, 180.0 + aim_yaw * 0.35, 0.0)


# A short kick back when the arrow leaves, then he settles on his feet.
func _release() -> void:
	var was_drawn := draw >= 0.2
	super()
	if not was_drawn or _hero_ref == null:
		return
	var tw := create_tween()
	tw.tween_property(_hero_ref, "position", _hero_home + Vector3(0.0, 0.0, 0.07), 0.06)
	tw.tween_property(_hero_ref, "position", _hero_home, 0.22)
