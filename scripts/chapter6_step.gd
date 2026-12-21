extends "res://scripts/chapter6_ring.gd"

## Chapter 6 input and the boy, on top of the ring scene.
##
## A tap on the open gap steps through it: on a phone there is no key for it, and
## a shot with no pull on the string is a tap that does nothing, so that same tap
## is given to the gap.
## The boy in the middle is Abhimanyu, so he is put in the son's own model and
## propped on one elbow rather than laid flat, where a low model reads as a rock.
## A cut man of the ring goes down on his own death clip and stays down.
## The ring turns faster as the clock runs down, so the forty seconds can be felt.


func _ready() -> void:
	super()
	lay_boy()


func lay_boy() -> void:
	if boy != null:
		boy.queue_free()
		boy = null
	boy = Characters.stand(self, HERO, 1.72, MIDDLE, 90.0)
	if boy == null:
		return
	await get_tree().process_frame
	if boy == null:
		return
	boy.rotation_degrees = Vector3(-70.0, 40.0, 0.0)
	boy.position = MIDDLE + Vector3(0.0, 0.38, 0.0)


func _process(delta: float) -> void:
	super._process(delta)
	if state != "play" or t <= 0.0:
		return
	# The wheel winds up as the ring closes: up to three times the first speed.
	var hurry: float = 1.0 + 2.0 * clampf(t / RING_SECONDS, 0.0, 1.0)
	spin += SPIN * (hurry - 1.0) * delta


## No tip-over here: the death clip lays him down from the bones.
func _drop_spoke(id: int) -> void:
	if id < 0 or id >= spokes.size() or spokes[id] == null:
		return
	var node := spokes[id]
	node.set_meta("down", true)
	_play_fall(node)


func _play_fall(node: Node3D) -> void:
	for child in node.find_children("*", "AnimationPlayer", true, false):
		var ap := child as AnimationPlayer
		if ap == null:
			continue
		for clip in ap.get_animation_list():
			if String(clip).contains("Death"):
				ap.play(clip)
				ap.seek(1.4, true)
				ap.pause()
				node.rotation_degrees = Vector3(0.0, 0.0, 0.0)
				return


func _stand_spoke(id: int) -> void:
	if id < 0 or id >= spokes.size() or spokes[id] == null:
		return
	var node := spokes[id]
	if not node.has_meta("down"):
		return
	node.remove_meta("down")
	for child in node.find_children("*", "AnimationPlayer", true, false):
		var ap := child as AnimationPlayer
		if ap != null:
			ap.stop()
	node.rotation_degrees = Vector3(0.0, 0.0, 0.0)


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state == "play" and ring != null and ring.can_pass() and event is InputEventScreenTouch and event.pressed:
		_step_through()
		return
	super(event)
