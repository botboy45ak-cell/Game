extends "res://scripts/chapter2_feel.gd"

## Chapter 2 impact, on top of the hit and miss feel.
##
## The sparks of a clean hit were too small to see on a phone, so a hit now also
## throws a short warm flash of light off the armour and a wider shower of sparks.
## A miss keeps its dust. The base already has a _flash() for the screen, so this
## one is called _hit_flash().

const FLASH_ENERGY := 5.5
const FLASH_LIFE := 0.16
const EXTRA_SPARKS := 10


func _resolve_shot(shot_draw: float) -> void:
	var point := _aim_point(shot_draw)
	var on_target := Vector2(point.x - TARGET_POS.x, point.y - TARGET_POS.y).length() <= HIT_RADIUS
	super(shot_draw)
	if not on_target:
		return
	_hit_flash(point)
	_burst(point, Color(1.0, 0.92, 0.66), EXTRA_SPARKS, 3.1, 0.045, SPARK_LIFE * 1.4, -1.2, true)


## A short warm flash where the arrow bites, so a hit is felt as well as seen.
func _hit_flash(at: Vector3) -> void:
	var lamp := OmniLight3D.new()
	lamp.light_color = Color(1.0, 0.78, 0.42)
	lamp.light_energy = FLASH_ENERGY
	lamp.omni_range = 4.5
	add_child(lamp)
	lamp.global_position = at + Vector3(0.0, 0.1, 0.6)
	var tw := create_tween()
	tw.tween_property(lamp, "light_energy", 0.0, FLASH_LIFE).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_callback(lamp.queue_free)
