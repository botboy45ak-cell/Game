extends "res://scripts/title_screen.gd"

## The title frame, with Arjuna standing in the chariot beside Krishna instead of
## on the ground next to it. The camera stays where the title screen puts it.

const HERO_SPOT := Vector3(-0.20, 0.84, 7.60)
const HERO_YAW := 200.0


func _build_arjuna() -> void:
	Characters.stand(self, HERO, 1.82, HERO_SPOT, HERO_YAW)
