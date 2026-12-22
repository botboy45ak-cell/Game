extends "res://scripts/chapter5_lines.gd"

## Chapter 5 with the real Karna.
##
## The duel was played against the stand-in knight. This puts the built Karna
## model on the same spot, keeping every rule, line and arrow of the chapter.

const KARNA_MODEL := "res://assets/characters/karna_v1.glb"


func _ready() -> void:
	super()
	_swap_karna()


func _swap_karna() -> void:
	if karna == null:
		return
	var at: Vector3 = karna.position
	var turn: float = karna.rotation_degrees.y
	karna.queue_free()
	var fresh := Characters.stand(self, KARNA_MODEL, 1.92, at, turn)
	if fresh == null:
		return
	karna = fresh
	for child in fresh.find_children("*", "AnimationPlayer", true, false):
		var ap := child as AnimationPlayer
		if ap == null:
			continue
		for clip in ap.get_animation_list():
			if String(clip) == "Idle":
				ap.play(clip)
				ap.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
				return
