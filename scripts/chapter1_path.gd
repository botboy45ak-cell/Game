extends "res://scripts/chapter1_dialogue.gd"

## Chapter 1 with a closing line: when the talk ends, the card shows where your
## three answers took you, so the choice reads back to you before chapter 2.
## Everything else comes from chapter1_dialogue.gd. The scene uses this script.


func _advance() -> void:
	super()
	if stage != "end" or subtitle == null:
		return
	subtitle.text = subtitle.text + "\n\nPath:   Duty %d   Devotion %d   Knowledge %d" % [focus["duty"], focus["devotion"], focus["knowledge"]]
