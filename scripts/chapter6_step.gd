extends "res://scripts/chapter6_ring.gd"

## Chapter 6 input and the boy, on top of the ring scene.
##
## A tap on the open gap steps through it: on a phone there is no key for it, and
## a shot with no pull on the string is a tap that does nothing, so that same tap
## is given to the gap.
## The boy in the middle is laid on his own death clip and held there, so he lies
## like a man who fell and not like a rock.


func _ready() -> void:
	super()
	_lay_boy()


func _lay_boy() -> void:
	if boy == null:
		return
	for child in boy.find_children("*", "AnimationPlayer", true, false):
		var ap := child as AnimationPlayer
		if ap == null:
			continue
		for clip in ap.get_animation_list():
			if String(clip).contains("Death"):
				ap.play(clip)
				ap.seek(1.4, true)
				ap.pause()
				return


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state == "play" and ring != null and ring.can_pass() and event is InputEventScreenTouch and event.pressed:
		_step_through()
		return
	super(event)
