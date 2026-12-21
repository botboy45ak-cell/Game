extends "res://scripts/chapter1_dialogue.gd"

## Chapter 1 with the hero where he belongs: Arjuna stands in the chariot in
## front of Krishna, not on the ground beside it, and the three camera shots are
## aimed at that pair. The closing card also shows the path your answers took.
## Everything else comes from chapter1_dialogue.gd. The scene uses this script.

const HERO_SPOT := Vector3(-0.25, 0.84, 7.15)
const HERO_YAW := 200.0


func _build_arjuna() -> void:
	Characters.stand(self, HERO, 1.82, HERO_SPOT, HERO_YAW)


# The base shots point at where Arjuna used to stand, so aim them at the car.
func _set_shot(shot: Array) -> void:
	if shot.size() < 2:
		return
	var look: Vector3 = shot[1]
	if look.distance_to(Vector3(1.45, 1.5, 10.4)) < 0.7:
		# Arjuna's close-up, taken from in front of the car.
		super([Vector3(0.95, 1.68, 4.55), Vector3(-0.15, 1.62, 7.15)])
	elif look.distance_to(Vector3(0.3, 1.52, 8.35)) < 0.7:
		# Krishna's close-up, from the right side so Arjuna does not block him.
		super([Vector3(2.75, 1.92, 6.2), Vector3(0.05, 1.6, 8.4)])
	elif look.distance_to(Vector3(0.5, 1.45, 9.2)) < 0.9:
		# The two-shot from the flank of the car.
		super([Vector3(7.4, 1.85, 9.4), Vector3(0.1, 1.55, 8.1)])
	else:
		super([shot[0], look])


func _advance() -> void:
	super()
	if stage != "end" or subtitle == null:
		return
	subtitle.text = subtitle.text + "\n\nPath:   Duty %d   Devotion %d   Knowledge %d" % [focus["duty"], focus["devotion"], focus["knowledge"]]
