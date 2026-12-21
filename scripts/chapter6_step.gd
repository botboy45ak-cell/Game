extends "res://scripts/chapter6_ring.gd"

## Chapter 6 input, on top of the ring scene: a tap on the open gap steps through
## it. On a phone there is no key for it, and a shot with no pull on the string
## is a tap that does nothing, so that same tap is given to the gap.


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state == "play" and ring != null and ring.can_pass() and event is InputEventScreenTouch and event.pressed:
		_step_through()
		return
	super(event)
