extends "res://scripts/chapter5_duel.gd"

## Chapter 5 dialogue, on top of the duel rule in chapter5_duel.gd.
## Karna speaks while he shoots, so the fight has a voice and the player hears
## how different his road was. His string snap is called out as it happens.
## This file also stops the chapter taking its own review frames when it plays
## inside the chapter runner, which already takes one frame per chapter.

const BEATS := [
	[4.4, "Karna:  You learned to shoot from a teacher. I learned from hunger."],
	[16.0, "Karna:  Every arrow I loose has your name on it."],
	[32.0, "Karna:  Stand still, son of Indra."],
	[47.0, "Krishna:  He is not slowing."],
	[60.4, "Karna:  My string..."],
]


func _ready() -> void:
	super()
	if "--capture" in OS.get_cmdline_user_args():
		return
	_run_beats()


func _run_beats() -> void:
	for beat in BEATS:
		await get_tree().create_timer(float(beat[0])).timeout
		if state != "play":
			return
		_say(String(beat[1]), 3.0)


## Frames for review only when this scene is the whole run, not a chapter in it.
func _run_capture() -> void:
	if get_parent() != get_tree().root:
		return
	await super._run_capture()
