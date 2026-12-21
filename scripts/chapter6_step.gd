extends "res://scripts/chapter6_ring.gd"

## Chapter 6 input and the boy, on top of the ring scene.
##
## A tap on the open gap steps through it: on a phone there is no key for it, and
## a shot with no pull on the string is a tap that does nothing, so that same tap
## is given to the gap.
## The boy in the middle is laid down after the model has built its own skeleton:
## the death clip moves his root, so his own transform is set a frame later and
## left alone, and he stays down like a man who fell.


func _ready() -> void:
	super()
	lay_boy()


func lay_boy() -> void:
	if boy == null:
		return
	await get_tree().process_frame
	if boy == null:
		return
	boy.rotation_degrees = Vector3(-90.0, 40.0, 0.0)
	boy.position = MIDDLE + Vector3(0.0, 0.18, 0.0)


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state == "play" and ring != null and ring.can_pass() and event is InputEventScreenTouch and event.pressed:
		_step_through()
		return
	super(event)
