extends "res://scripts/chapter0_cutscene.gd"

## Chapter 0 with the hero in the chariot beside Krishna, and the two beats that
## look at him aimed at his new place. The rest of the beats are unchanged.

const HERO_SPOT := Vector3(-0.20, 0.84, 7.60)
const HERO_YAW := 200.0


func _build_arjuna() -> void:
	Characters.stand(self, HERO, 1.82, HERO_SPOT, HERO_YAW)


func _place_shot(index: int) -> void:
	var shot: Dictionary = SHOTS[index]
	var look: Vector3 = shot["look"]
	if look.distance_to(Vector3(1.45, 1.52, 10.35)) < 0.7:
		_aim(Vector3(0.85, 1.66, 5.0), Vector3(-0.15, 1.62, 7.6), shot["line"])
	elif look.distance_to(Vector3(0.6, 1.5, 9.2)) < 0.7:
		_aim(Vector3(-2.4, 1.85, 6.2), Vector3(0.0, 1.62, 8.4), shot["line"])
	else:
		super(index)


func _aim(pos: Vector3, look: Vector3, line: String) -> void:
	cam.position = pos
	cam.look_at(look)
	if subtitle != null:
		subtitle.text = line
